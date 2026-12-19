"""ECO346 A4 - Q5: redesign - district shares with 95% intervals, sorted, with the Fisher-Jenks breaks."""
import os
import numpy as np
import pandas as pd
import mapclassify as mc
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

os.makedirs("figures", exist_ok=True)
os.makedirs("output", exist_ok=True)
plt.rcParams["svg.fonttype"] = "none"

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
hh = pd.read_csv(BASE + "pslm_hh_subset.csv")
codes = pd.read_csv(BASE + "geo/pslm2019_district_codes.csv")

hh = hh.dropna(subset=["hh_inc_remit_for"]).copy()
hh["recv"] = (hh["hh_inc_remit_for"] > 0).astype(int)
hh["w_recv"] = hh["hhweight"] * hh["recv"]

g = hh.groupby("dist_code")
d = pd.DataFrame({
    "n_hh": g.size(),
    "sum_w": g["hhweight"].sum(),
    "sum_w2": g["hhweight"].apply(lambda w: (w ** 2).sum()),
    "share": g["w_recv"].sum() / g["hhweight"].sum(),
}).reset_index()
d = codes[["dist_code", "pslm_name"]].merge(d, on="dist_code")

# Wilson 95% interval, using Kish effective sample size n_eff = (sum w)^2 / sum w^2
z = 1.96
d["n_eff"] = d["sum_w"] ** 2 / d["sum_w2"]
p, n = d["share"], d["n_eff"]
centre = (p + z**2 / (2 * n)) / (1 + z**2 / n)
half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
d["lo"], d["hi"] = 100 * (centre - half).clip(lower=0), 100 * (centre + half)
d["share_pct"] = 100 * d["share"]

fj = mc.FisherJenks(d["share_pct"].to_numpy(), k=5)
breaks = [float(b) for b in fj.bins[:-1]]            # the four internal Fisher-Jenks breaks
d["crosses_break"] = [any(lo < b < hi for b in breaks) for lo, hi in zip(d.lo, d.hi)]
d = d.sort_values("share_pct").reset_index(drop=True)
d.to_csv("output/district_shares_with_intervals.csv", index=False)

print("Fisher-Jenks internal breaks (%):", np.round(breaks, 3))
print("Districts whose 95% interval crosses at least one break:", int(d.crosses_break.sum()), "of", len(d))
zero = d[d.share_pct == 0]
print("Zero-share districts:", len(zero), "| largest upper limit among them (%):", round(zero.hi.max(), 2))
focus = d[d.dist_code == 412].iloc[0]
print(f"Kech/Turbat: share {focus.share_pct:.1f}%, 95% interval {focus.lo:.1f} to {focus.hi:.1f}%, n = {int(focus.n_hh)}")

# ---- figure ----
fig, ax = plt.subplots(figsize=(12, 6.5))
x = np.arange(len(d))
small = d["n_hh"] < 50
col = np.where(small, "#d62728", "#1f5f8b")
ax.vlines(x, d.lo, d.hi, color=col, linewidth=1.2, alpha=0.65)
ax.scatter(x, d.share_pct, c=col, s=14, zorder=3)
for b in breaks:
    ax.axhline(b, color="#555555", linestyle="--", linewidth=0.7)
ax.text(len(d) - 1, breaks[0] + 0.5, "Fisher-Jenks class breaks", ha="right", fontsize=7, color="#555555")
fi = int(d.index[d.dist_code == 412][0])
ax.annotate("Kech/Turbat: 0.0%\n(n = 89)", (fi, 0), xytext=(fi + 10, 12), fontsize=8,
            arrowprops=dict(arrowstyle="->", color="black"))
ax.set_xlim(-2, len(d) + 1)
ax.set_xlabel("Districts, ranked from lowest to highest estimated share (126 PSLM districts)")
ax.set_ylabel("Households receiving foreign remittances (% of households)")
ax.set_title("District shares of households receiving foreign remittances with 95% intervals, Pakistan, PSLM 2019-20\n"
             "(source: PBS PSLM 2019-20, survey-weighted; intervals from Wilson method with Kish effective sample size)",
             fontsize=10, loc="left")
ax.legend(handles=[
    Line2D([0], [0], marker="o", color="#1f5f8b", label="District with 50 or more households"),
    Line2D([0], [0], marker="o", color="#d62728", label="District with fewer than 50 households"),
    Line2D([0], [0], color="#555555", linestyle="--", label="Fisher-Jenks break (Map B, Q2)")],
    loc="upper left", fontsize=8, frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig("figures/q5_redesign_intervals.svg")
print("Saved figures/q5_redesign_intervals.svg")
