"""ECO346 A4 - Q1: district shares of households receiving foreign remittances + join."""
import io
import urllib.request
import pandas as pd
import geopandas as gpd
import os
os.makedirs("output", exist_ok=True)

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
hh = pd.read_csv(BASE + "pslm_hh_subset.csv")
codes = pd.read_csv(BASE + "geo/pslm2019_district_codes.csv")
# Read the map straight from the repository link (downloaded into memory, no local copy)
with urllib.request.urlopen(BASE + "geo/pak_districts_pslm2019.gpkg") as r:
    gdf = gpd.read_file(io.BytesIO(r.read()))

# Receiving foreign remittances: hh_inc_remit_for > 0. Missing values are left out.
hh = hh.dropna(subset=["hh_inc_remit_for"]).copy()
hh["recv"] = (hh["hh_inc_remit_for"] > 0).astype(int)
hh["w_recv"] = hh["hhweight"] * hh["recv"]

g = hh.groupby("dist_code")
dist = pd.DataFrame({
    "n_hh": g.size(),                                   # households in the file (non-missing)
    "share": g["w_recv"].sum() / g["hhweight"].sum(),   # survey-weighted share
}).reset_index()

# Keep all 126 PSLM districts, in the order of the codes file
dist = codes[["dist_code", "pslm_name"]].merge(dist, on="dist_code", how="left")
dist.to_csv("output/district_shares.csv", index=False)

# Join to the map on dist_code
merged = gdf.merge(dist, on="dist_code", how="left")
merged.to_file("output/districts_with_shares.gpkg", driver="GPKG")

print("Districts computed:", len(dist))
print("Map units in file:", len(gdf))
print("Map units that receive a value:", int(merged["share"].notna().sum()))
print("Districts with < 50 households:", int((dist["n_hh"] < 50).sum()))
print("Districts with share exactly 0:", int((dist["share"] == 0).sum()))
