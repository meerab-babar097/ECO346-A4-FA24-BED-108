
import pandas as pd
import geopandas as gpd

# ==========================================
# ECO346 ASSIGNMENT 4 - DATA CHECK
# Student: FA24-BED-108
# Language: Python
# ==========================================

BASE_URL = (
    "https://raw.githubusercontent.com/"
    "rafi-amiruddin/DVTE/main/data/"
)

HOUSEHOLD_URL = BASE_URL + "pslm_hh_subset.csv"

DISTRICT_CODES_URL = (
    BASE_URL + "geo/pslm2019_district_codes.csv"
)

MAP_URL = BASE_URL + "geo/pak_districts_pslm2019.gpkg"


print("\n========== DATASET 1: HOUSEHOLDS ==========")

# Read directly from course repository
df = pd.read_csv(HOUSEHOLD_URL)

print("Rows:", len(df))
print("Columns:", len(df.columns))
print("\nColumn names:")
print(df.columns.tolist())

print("\nFirst five observations:")
print(df.head())

# Check required variables
required_columns = [
    "hh_inc_remit_for",
    "hhweight",
    "dist_code"
]

print("\nRequired column validation:")

for col in required_columns:
    if col in df.columns:
        print(f"{col}: FOUND")
    else:
        print(f"{col}: MISSING")

print("\nMissing values in required columns:")
print(df[required_columns].isna().sum())


print("\n========== DATASET 2: DISTRICT CODES ==========")

districts = pd.read_csv(DISTRICT_CODES_URL)

print("Number of districts:", len(districts))
print("\nFirst five districts:")
print(districts.head())

# Focus district calculation
N = 108
k = ((N - 1) % 126) + 1

focus_district = districts.iloc[k - 1]

print("\n========== FOCUS DISTRICT ==========")
print("Registration number: FA24-BED-108")
print("Calculated position:", k)
print("District name:", focus_district["pslm_name"])
print("District code:", focus_district["dist_code"])
print("Reference households:", focus_district["n_households"])


print("\n========== DATASET 3: DISTRICT MAP ==========")

# Read GeoPackage directly from course repository
try:
    gdf = gpd.read_file(MAP_URL, engine="pyogrio")
except Exception:
    gdf = gpd.read_file("/vsicurl/" + MAP_URL)

print("Map units:", len(gdf))
print("\nMap columns:")
print(gdf.columns.tolist())

print("\nCoordinate Reference System:")
print(gdf.crs)

print("\nFirst five map records:")
print(gdf.head())

print("\n========== DATA CHECK COMPLETE ==========")
