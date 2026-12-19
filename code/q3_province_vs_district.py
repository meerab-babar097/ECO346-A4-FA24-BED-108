"""ECO346 A4 - Q3: provincial shares vs district shares on one common color scale."""
import io, os, urllib.request
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import PowerNorm
from matplotlib.cm import ScalarMappable
from matplotlib.patches import Patch

os.makedirs("output", exist_ok=True)
os.makedirs("figures", exist_ok=True)
plt.rcParams["svg.fonttype"] = "none"

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
hh = pd.read_csv(BASE + "pslm_hh_subset.csv")
codes = pd.read_csv(BASE + "geo/pslm2019_district_codes.csv")
with urllib.request.urlopen(BASE + "geo/pak_districts_pslm2019.gpkg") as r:
    gdf = gpd.read_file(io.BytesIO(r.read()))

# ---- shares (missing remittance values dropped, weights = hhweight) ----
hh = hh.dropna(subset=["hh_inc_remit_for"]).copy()
hh["w_recv"] = hh["hhweight"] * (hh["hh_inc_remit_for"] > 0)

# 3.1 provincial shares from the household file; prov_code equals pslm_prov (Islamabad sits in Punjab = 2)
gp = hh.groupby("prov_code")
prov = pd.DataFrame({"n_hh": gp.size(), "share": 100 * gp["w_recv"].sum() / gp["hhweight"].sum()}).reset_index()
names = {1: "Khyber Pakhtunkhwa", 2: "Punjab (incl. Islamabad)", 3: "Sindh", 4: "Balochistan"}
prov["province"] = prov["prov_code"].map(names)
print("Provincial shares (%), one decimal:")
for _, r in prov.iterrows():
    print(f"  {r.province}: {r.share:.1f}  (n = {int(r.n_hh)})")
prov.to_csv("output/province_shares.csv", index=False)

# district shares
gd = hh.groupby("dist_code")
dist = pd.DataFrame({"n_hh": gd.size(), "share": 100 * gd["w_recv"].sum() / gd["hhweight"].sum()}).reset_index()
dist = codes[["dist_code", "pslm_name"]].merge(dist, on="dist_code", how="left")

# helper for 3.3: how far each district sits from its province average
tmp = dist.merge(gdf[["dist_code", "pslm_prov"]], on="dist_code")
tmp["prov_share"] = tmp["pslm_prov"].map(prov.set_index("prov_code")["share"])
tmp["gap_pp"] = tmp["share"] - tmp["prov_share"]
tmp.sort_values("gap_pp").to_csv("output/district_gap_from_province.csv", index=False)

# ---- maps ----
PROJ = "+proj=aea +lat_1=25 +lat_2=35 +lat_0=30 +lon_0=70 +datum=WGS84 +units=m +no_defs"
md = gdf.merge(dist, on="dist_code", how="left").to_crs(PROJ)
md["surveyed"] = md["share"].notna()
# province polygons = surveyed districts dissolved by pslm_prov (the 5 unsurveyed Balochistan districts stay gray)
mp = md[md["surveyed"]].dissolve(by="pslm_prov").reset_index()
mp = mp.merge(prov[["prov_code", "share", "province"]].rename(columns={"share": "pshare", "province": "prov_name"}),
              left_on="pslm_prov", right_on="prov_code")

cmap = plt.get_cmap("YlGnBu")
norm = PowerNorm(gamma=0.5, vmin=0, vmax=float(dist["share"].max()))   # ONE scale for both maps
GRAY = "#bdbdbd"

fig, axes = plt.subplots(1, 2, figsize=(13, 7.5))
for ax in axes:
    md[~md["surveyed"]].plot(ax=ax, color=GRAY, edgecolor="white", linewidth=0.3)
    for _, r in md[~md["surveyed"]].iterrows():
        p = r.geometry.representative_point()
        ax.annotate("not surveyed", (p.x, p.y), ha="center", fontsize=5.5, color="#222222")
    ax.set_axis_off()
md[md["surveyed"]].plot(ax=axes[0], color=[cmap(norm(v)) for v in md.loc[md["surveyed"], "share"]],
                        edgecolor="white", linewidth=0.3)
mp.plot(ax=axes[1], color=[cmap(norm(v)) for v in mp["pshare"]], edgecolor="white", linewidth=0.8)
for _, r in mp.iterrows():
    p = r.geometry.representative_point()
    axes[1].annotate(f"{r.prov_name}\n{r.pshare:.1f}%", (p.x, p.y), ha="center", fontsize=7, color="black",
                     bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.75))
axes[0].set_title("A. By district (126 districts)", fontsize=9, loc="left")
axes[1].set_title("B. By province (4 provinces, Islamabad grouped with Punjab)", fontsize=9, loc="left")

sm = ScalarMappable(norm=norm, cmap=cmap)
cb = fig.colorbar(sm, ax=axes, orientation="horizontal", fraction=0.04, pad=0.02, shrink=0.5)
cb.set_ticks([0, 1, 5, 10, 20, 30, 37.7])
cb.set_ticklabels(["0", "1", "5", "10", "20", "30", "37.7"])
cb.set_label("Households receiving foreign remittances (% of households; square-root color scale, same in both maps)", fontsize=8)
cb.ax.tick_params(labelsize=7)
fig.legend(handles=[Patch(facecolor=GRAY, edgecolor="#888888", label="Not surveyed (no data)")],
           loc="lower left", fontsize=7, frameon=False, bbox_to_anchor=(0.02, 0.03))
fig.suptitle("Share of households receiving foreign remittances, Pakistan, PSLM 2019-20 "
             "(source: PBS PSLM 2019-20, survey-weighted)", fontsize=10.5, x=0.02, ha="left")
fig.text(0.02, 0.005, "Projection: Albers equal-area conic (standard parallels 25N and 35N, central meridian 70E, WGS84).",
         fontsize=7.5)
fig.savefig("figures/q3_province_vs_district.svg", bbox_inches="tight")
print("Saved figures/q3_province_vs_district.svg")
