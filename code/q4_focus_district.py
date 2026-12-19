"""ECO346 A4 - Q4: focus district chosen by registration number (FA24-BED-108)."""
import pandas as pd
import mapclassify as mc

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
hh = pd.read_csv(BASE + "pslm_hh_subset.csv")
codes = pd.read_csv(BASE + "geo/pslm2019_district_codes.csv")

# focus district: k = ((N - 1) mod 126) + 1, N = last three digits of the registration number
N = 108
k = ((N - 1) % 126) + 1
focus = codes.iloc[k - 1]
print(f"N = {N}, k = {k}, focus district = {focus.pslm_name} (dist_code {focus.dist_code})")

# district shares (same method as Q1/Q2)
hh = hh.dropna(subset=["hh_inc_remit_for"]).copy()
hh["w_recv"] = hh["hhweight"] * (hh["hh_inc_remit_for"] > 0)
g = hh.groupby("dist_code")
dist = pd.DataFrame({"n_hh": g.size(), "share": 100 * g["w_recv"].sum() / g["hhweight"].sum()}).reset_index()
dist = codes[["dist_code", "pslm_name"]].merge(dist, on="dist_code", how="left")

# Fisher-Jenks, 5 classes (same as Q2), class 1 = lowest
fj = mc.FisherJenks(dist["share"].to_numpy(), k=5)
dist["fj_class"] = fj.yb + 1

row = dist[dist["dist_code"] == focus.dist_code].iloc[0]
n_recv_unweighted = int((hh[hh.dist_code == focus.dist_code]["hh_inc_remit_for"] > 0).sum())
print(f"Share (weighted): {row.share:.3f}%")
print(f"Households in the file: {int(row.n_hh)}")
print(f"Fisher-Jenks class (1 = lowest): {int(row.fj_class)}")
print(f"Sampled households reporting foreign remittances (unweighted count): {n_recv_unweighted}")
print(f"Fisher-Jenks class 1 covers shares from 0 to {fj.bins[0]:.3f}%")
