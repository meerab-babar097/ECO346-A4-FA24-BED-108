
import pandas as pd
import geopandas as gpd
import numpy as np

# ==========================================
# ECO346 ASSIGNMENT 4 - QUESTION 1
# District Shares and Map Join
# Student: FA24-BED-108
# ==========================================

BASE_URL = (
    "https://raw.githubusercontent.com/"
    "rafi-amiruddin/DVTE/main/data/"
)

# Read original data directly from repository
df = pd.read_csv(BASE_URL + "pslm_hh_subset.csv")

district_codes = pd.read_csv(
    BASE_URL + "geo/pslm2019_district_codes.csv"
)

gdf = gpd.read_file(
    BASE_URL + "geo/pak_districts_pslm2019.gpkg"
)

# ------------------------------------------
# 1. Prepare household data
# ------------------------------------------

# Exclude missing remittance values from shares
valid = df.dropna(subset=["hh_inc_remit_for"]).copy()

# Receiving foreign remittances = value greater than zero
valid["receives_remit"] = (
    valid["hh_inc_remit_for"] > 0
).astype(int)

# Calculate weighted district shares
weighted = valid.groupby("dist_code").apply(
    lambda x: pd.Series({
        "weighted_share": np.average(
            x["receives_remit"],
            weights=x["hhweight"]
        ),
        "valid_households": len(x)
    }),
    include_groups=False
).reset_index()

# Count all households in the original file
total = (
    df.groupby("dist_code")
    .size()
    .reset_index(name="households")
)

# Combine district counts and shares
results = district_codes.merge(
    total,
    on="dist_code",
    how="left"
)

results = results.merge(
    weighted,
    on="dist_code",
    how="left"
)

results["households"] = (
    results["households"].fillna(0).astype(int)
)

results["valid_households"] = (
    results["valid_households"].fillna(0).astype(int)
)

# ------------------------------------------
# 2. Join to geographic map
# ------------------------------------------

results["dist_code"] = results["dist_code"].astype("Int64")
gdf["dist_code"] = gdf["dist_code"].astype("Int64")

joined = gdf.merge(
    results,
    on="dist_code",
    how="left"
)

# ------------------------------------------
# 3. Report required results
# ------------------------------------------

print("\n========== QUESTION 1 RESULTS ==========")

print("\nTOTAL HOUSEHOLDS:", len(df))

print("VALID REMITTANCE OBSERVATIONS:", len(valid))

print("MISSING REMITTANCE OBSERVATIONS:",
      df["hh_inc_remit_for"].isna().sum())

print("\nDISTRICT SUMMARY")
print("PSLM districts:", len(district_codes))

print("Districts with household observations:",
      (results["households"] > 0).sum())

print("\nMAP JOIN")
print("Total map units:", len(joined))

print("Map units receiving a value:",
      joined["weighted_share"].notna().sum())

print("\nDISTRICTS WITH FEWER THAN 50 HOUSEHOLDS")

small = results[results["households"] < 50]

print("Number of districts:", len(small))
print(small[["dist_code", "pslm_name", "households"]]
      .to_string(index=False))

print("\nDISTRICTS WITH EXACTLY ZERO SHARE")

zero = results[
    results["weighted_share"].notna()
    & (results["weighted_share"] == 0)
]

print("Number of districts:", len(zero))

print(zero[
    ["dist_code", "pslm_name", "households", "weighted_share"]
].to_string(index=False))

print("\nALL 126 DISTRICT SHARES")

print(results[
    ["dist_code", "pslm_name", "households",
     "valid_households", "weighted_share"]
].to_string(index=False))

print("\nQUESTION 1 COMPLETE")
