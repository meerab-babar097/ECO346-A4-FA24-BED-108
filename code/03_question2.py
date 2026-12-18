
import pandas as pd
import geopandas as gpd
import numpy as np
import matplotlib.pyplot as plt
import mapclassify
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import warnings

# ==========================================
# ECO346 ASSIGNMENT 4 - QUESTION 2
# Quantiles, Custom Classification, Fisher-Jenks
# Student: FA24-BED-108
# ==========================================

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"

# Read original course data directly from GitHub
df = pd.read_csv(BASE + "pslm_hh_subset.csv")
district_codes = pd.read_csv(BASE + "geo/pslm2019_district_codes.csv")
gdf = gpd.read_file(BASE + "geo/pak_districts_pslm2019.gpkg")

# ------------------------------------------
# 1. Calculate weighted district shares
# ------------------------------------------

valid = df.dropna(subset=["hh_inc_remit_for"]).copy()
valid["receives"] = (valid["hh_inc_remit_for"] > 0).astype(int)

shares = valid.groupby("dist_code").apply(
    lambda x: np.average(x["receives"], weights=x["hhweight"]),
    include_groups=False
).rename("share").reset_index()

counts = df.groupby("dist_code").size().rename("households").reset_index()

results = district_codes.merge(counts, on="dist_code", how="left")
results = results.merge(shares, on="dist_code", how="left")

gdf["dist_code"] = gdf["dist_code"].astype("Int64")
results["dist_code"] = results["dist_code"].astype("Int64")

joined = gdf.merge(results, on="dist_code", how="left")

# ------------------------------------------
# 2. Prepare surveyed observations
# ------------------------------------------

surveyed = joined.dropna(subset=["share"]).copy()
values = surveyed["share"].to_numpy()

positive = values[values > 0]

print("\n========== QUESTION 2 ==========")
print("Surveyed map units:", len(surveyed))
print("Zero-share districts:", (values == 0).sum())
print("Positive-share districts:", len(positive))

# ------------------------------------------
# 3. Five-class Quantile classification
# ------------------------------------------

print("\n========== FIVE-CLASS QUANTILES ==========")

with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    quantile = mapclassify.Quantiles(values, k=5)

print("Requested classes: 5")
print("Actual classes:", quantile.k)
print("Break values:", quantile.bins)

for warning in caught:
    print("Warning:", warning.message)

# ------------------------------------------
# 4. Custom classification
# Zero as its own class + four positive classes
# ------------------------------------------

positive_breaks = np.quantile(
    positive, [0.25, 0.50, 0.75, 1.00]
)

def custom_class(value):
    if value == 0:
        return "1: Zero"
    elif value <= positive_breaks[0]:
        return "2: Low positive"
    elif value <= positive_breaks[1]:
        return "3: Lower-middle"
    elif value <= positive_breaks[2]:
        return "4: Upper-middle"
    else:
        return "5: High positive"

joined["custom_class"] = joined["share"].apply(
    lambda x: custom_class(x) if pd.notna(x) else np.nan
)

custom_labels = [
    "1: Zero",
    "2: Low positive",
    "3: Lower-middle",
    "4: Upper-middle",
    "5: High positive"
]

joined["custom_class"] = pd.Categorical(
    joined["custom_class"],
    categories=custom_labels,
    ordered=True
)

print("\n========== CUSTOM CLASSIFICATION ==========")
print("Break values:", positive_breaks)
print("Class 1: Exactly zero")
print("Classes 2-5: Positive shares")

# ------------------------------------------
# 5. Fisher-Jenks classification
# ------------------------------------------

fisher = mapclassify.FisherJenks(values, k=5)

surveyed["fisher_class"] = fisher.yb + 1

joined["fisher_class"] = np.nan
joined.loc[surveyed.index, "fisher_class"] = (
    surveyed["fisher_class"].values
)

print("\n========== FISHER-JENKS ==========")
print("Number of classes:", fisher.k)
print("Break values:", fisher.bins)

# ------------------------------------------
# 6. Identify small sample districts
# ------------------------------------------

small = joined[
    joined["households"].notna()
    & (joined["households"] < 50)
].copy()

print("\n========== SMALL SAMPLE DISTRICTS ==========")
print("Number:", len(small))
print(small[["district", "households"]].to_string(index=False))

# Unmatched map units
unmatched = joined[joined["share"].isna()]

print("\n========== UNSURVEYED MAP UNITS ==========")
print(unmatched[["district", "province", "dist_code"]].to_string(index=False))

# ------------------------------------------
# 7. Create maps in Equal Earth projection
# ------------------------------------------

plot_gdf = joined.to_crs("EPSG:8857")
small_plot = plot_gdf[
    plot_gdf["households"].notna()
    & (plot_gdf["households"] < 50)
].copy()

fig, axes = plt.subplots(1, 2, figsize=(16, 10))

palette = "YlOrRd"

# Custom map
plot_gdf.plot(
    column="custom_class",
    ax=axes[0],
    categorical=True,
    cmap=palette,
    edgecolor="white",
    linewidth=0.25,
    missing_kwds={
        "color": "lightgrey",
        "edgecolor": "white",
        "label": "Not surveyed"
    },
    legend=True,
    legend_kwds={
        "title": "Weighted household share",
        "loc": "lower left",
        "fontsize": 7
    }
)

axes[0].set_title(
    "Custom classification\nZero as a separate class",
    fontsize=12
)

# Fisher-Jenks map
plot_gdf.plot(
    column="fisher_class",
    ax=axes[1],
    categorical=True,
    cmap=palette,
    edgecolor="white",
    linewidth=0.25,
    missing_kwds={
        "color": "lightgrey",
        "edgecolor": "white",
        "label": "Not surveyed"
    },
    legend=True,
    legend_kwds={
        "title": "Fisher-Jenks class",
        "loc": "lower left",
        "fontsize": 7
    }
)

axes[1].set_title(
    "Fisher-Jenks classification\nFive classes",
    fontsize=12
)

# Mark all districts with fewer than 50 households
for ax in axes:
    small_plot.plot(
        ax=ax,
        color="none",
        edgecolor="black",
        linewidth=1.1,
        hatch="///"
    )
    ax.set_axis_off()

fig.suptitle(
    "Foreign Remittance Shares Across Pakistan's Districts, 2019-20\n"
    "Source: PSLM 2019-20 | Projection: WGS 84 / Equal Earth (EPSG:8857)",
    fontsize=14
)

fig.text(
    0.5, 0.025,
    "Hatched districts: fewer than 50 households. "
    "Gray areas: not surveyed.",
    ha="center",
    fontsize=10
)

plt.tight_layout(rect=[0, 0.05, 1, 0.91])

plt.savefig(
    "figures/02_custom_vs_fisher_jenks.svg",
    format="svg",
    bbox_inches="tight"
)

plt.show()

print("\nMap saved: figures/02_custom_vs_fisher_jenks.svg")
print("\nQUESTION 2 COMPLETE")
