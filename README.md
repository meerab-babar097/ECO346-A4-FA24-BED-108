# Foreign Remittances Across Pakistan's Districts

**ECO346 Data Visualization Techniques for Economists, Assignment 4 (Fall 2026)**
COMSATS University Islamabad, Lahore Campus | BS Economics with Data Science, Section B

Name: Meerab Babar | Registration number: FA24-BED-108 | Instructor: Dr. Rafi Amir-ud-Din

---

## Contents
1. [Overview](#overview)
2. [Repository structure](#repository-structure)
3. [Data and methods](#data-and-methods)
4. [How to reproduce](#how-to-reproduce)
5. [Question 1. District shares and the join](#question-1-district-shares-and-the-join)
6. [Question 2. When quantiles break down](#question-2-when-quantiles-break-down)
7. [Question 3. Province against district](#question-3-province-against-district)
8. [Question 4. Focus district: Kech/Turbat](#question-4-focus-district-kechturbat)
9. [Question 5. Critique and redesign](#question-5-critique-and-redesign)
10. [Limitations](#limitations)

---

## Overview

This project maps the share of households receiving foreign remittances across Pakistan's districts, using the PSLM 2019-20 household survey. It compares classification methods, contrasts district and province views, and reports on a focus district assigned by registration number.

**Focus district.** N = 108, so k = ((108 - 1) mod 126) + 1 = 108. The 108th district in `pslm2019_district_codes.csv` is **Kech/Turbat** (district code 412).

**Language:** Python (pandas, geopandas, mapclassify, matplotlib).

## Repository structure

```
ECO346-A4-FA24-BED-108/
├── README.md                       written answers, numbers and figures
├── requirements.txt                Python libraries
├── code/
│   ├── q1_district_shares.py       Q1: weighted district shares and map join
│   ├── q2_classification_maps.py   Q2: quantile breaks, custom classes, Fisher-Jenks maps
│   ├── q3_province_vs_district.py  Q3: provincial shares and common-scale maps
│   ├── q4_focus_district.py        Q4: focus district Kech/Turbat
│   └── q5_redesign.py              Q5: redesigned figure with 95% intervals
├── figures/
│   ├── q2_custom_vs_fisher_jenks.svg
│   ├── q3_province_vs_district.svg
│   └── q5_redesign_intervals.svg
└── output/                         tables written by the scripts (CSV)
```

## Data and methods

All files are read directly from the course repository (no local copies), under
`https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/`:

| File | Content |
|---|---|
| `geo/pak_districts_pslm2019.gpkg` | District boundaries matched to PSLM 2019-20 |
| `pslm_hh_subset.csv` | PSLM 2019-20 household records |
| `geo/pslm2019_district_codes.csv` | The 126 PSLM district codes, in order |

**Definition.** A household receives foreign remittances if `hh_inc_remit_for > 0`. The 19 households with a missing value are left out of every share.

**Survey-weighted share.** For a district (or province), the share is the sum of `hhweight` over remittance-receiving households divided by the sum of `hhweight` over all households with a non-missing value.

**Join.** District results are joined to the map on `dist_code`. Map units without a PSLM code (Gilgit-Baltistan, Azad Jammu and Kashmir, and five Balochistan districts) are shown in gray and labeled "not surveyed".

**Projection.** All maps use an Albers equal-area conic projection (standard parallels 25°N and 35°N, central meridian 70°E, WGS84). An equal-area projection suits choropleth maps because color area is comparable across regions.

**Provinces.** Provinces follow `pslm_prov`, with Islamabad grouped with Punjab. Provincial shares are recomputed from the household file, not averaged from district shares.

## How to reproduce

```bash
git clone https://github.com/meerab-babar097/ECO346-A4-FA24-BED-108.git
cd ECO346-A4-FA24-BED-108
python -m venv .venv
.venv\Scripts\activate            # Windows; on Mac/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python code/q1_district_shares.py
python code/q2_classification_maps.py
python code/q3_province_vs_district.py
python code/q4_focus_district.py
python code/q5_redesign.py
```

An internet connection is needed because the data are read from GitHub. Run all commands from the repository root.

---

## Question 1. District shares and the join

| Item | Result |
|---|---|
| PSLM districts with a computed share | 126 |
| Map units that receive a value | **126** (of 133 map units) |
| Districts with fewer than 50 households | **7** |
| Districts with a share of exactly zero | **43** |

Code: [`code/q1_district_shares.py`](code/q1_district_shares.py)

---

## Question 2. When quantiles break down

### 2.1 Five-class quantile breaks

| Class | Upper limit (% of households) | Districts |
|---|---|---|
| 1 | 0.000 | 43 |
| 2 | 0.771 | 8 |
| 3 | 3.619 | 25 |
| 4 | 9.570 | 25 |
| 5 | 37.683 | 25 |

**What goes wrong and why:**

Forty-three of the 126 districts, about a third, have a share of exactly zero. Quantile classes should hold about 25 districts each, but tied zeros cannot be split across classes. They all land in class 1, so the first break is 0.000. Class 1 then holds 43 districts and class 2 only 8. The legend looks balanced, but the classes are not.
> <!-- Prompts: How many districts have a share of exactly zero? How many should each quantile class hold? What happens to class 1 and class 2 when many values are tied at zero? What does the first break value tell you? -->

### 2.2 Two classifications, side by side

![Own classification vs Fisher-Jenks](figures/q2_custom_vs_fisher_jenks.svg)

*Figure 1. Share of households receiving foreign remittances by district, PSLM 2019-20. Gray = not surveyed. Red circle = fewer than 50 households. Projection: Albers equal-area conic.*

| Map | Class upper limits (%) | Districts per class |
|---|---|---|
| A. Own classification (zero as its own class) | 0, 2, 5, 12, 37.683 | 43, 21, 17, 25, 20 |
| B. Fisher-Jenks, 5 classes | 2.746, 8.390, 15.844, 25.892, 37.683 | 71, 28, 16, 6, 5 |

My own classification puts exactly-zero districts in their own class and splits the 83 positive shares at rounded quartiles (2, 5 and 12 percent). Both maps use the same five-color sequential palette.

### 2.3 Defence of my classification (max 80 words)

>Giving exactly-zero districts their own class lets readers separate districts with no reported remittances from those with a small positive share. Fisher–Jenks puts 71 districts, including all 43 zeros, into one class from 0 to 2.7 percent, which hides that difference. The cost is that my breaks at 2, 5 and 12 are rounded by hand, so they are less statistically optimal than Fisher–Jenks.
> <!-- Prompts: What does zero as its own class let a reader see? What does Fisher-Jenks class 1 (0 to 2.7%, 71 districts) lump together? What do you give up by choosing breaks by hand? -->

Code: [`code/q2_classification_maps.py`](code/q2_classification_maps.py)

---

## Question 3. Province against district

### 3.1 Provincial shares (survey-weighted)

| Province | Share (%) | Households in file |
|---|---|---|
| Khyber Pakhtunkhwa | 12.7 | 3,555 |
| Punjab (including Islamabad) | 5.6 | 9,588 |
| Sindh | 0.3 | 4,473 |
| Balochistan | 0.4 | 1,921 |

### 3.2 Province map beside the district map

![Province vs district](figures/q3_province_vs_district.svg)

*Figure 2. Share of households receiving foreign remittances, PSLM 2019-20. Both panels use one common square-root color scale. Gray = not surveyed. Projection: Albers equal-area conic.*

### 3.3 What the province map hides (max 80 words)

> One color per province hides large differences inside it. Khyber Pakhtunkhwa averages 12.7 percent, yet Hangu reaches 37.7 percent while Lakki Marwat has only 1.8 percent. Punjab's 5.6 percent average hides Gujrat at 29.1 percent. The averages are driven by large districts, so they misrepresent smaller, more extreme ones.
> <!-- Prompts: Look at output/district_gap_from_province.csv. Which districts sit far above or far below their province average? What does one color per province imply about differences inside it? -->

Code: [`code/q3_province_vs_district.py`](code/q3_province_vs_district.py)

---

## Question 4. Focus district: Kech/Turbat

| Item | Result |
|---|---|
| Registration number / k | FA24-BED-108 / k = 108 |
| Focus district | Kech/Turbat (code 412) |
| Share of households receiving foreign remittances | **0.0%** (exactly zero) |
| Households in the file | **89** |
| Fisher-Jenks class (1 = lowest) | **1** |

**Does a share of zero mean that no household there receives money from abroad? (max 80 words)**

> No. A zero means none of the 89 sampled households in Kech/Turbat reported foreign remittances, not that none exist in the district. With a small sample, a share of a few percent can easily be missed. The 95 percent interval runs from 0.0 to 7.1 percent, so the true share could be several percent. The zero should be read with caution.
> <!-- Prompts: Difference between "no sampled household reported it" and "no household in the district receives it". What does a sample of 89 households allow you to say? See the interval for Kech/Turbat in Question 5. -->

Code: [`code/q4_focus_district.py`](code/q4_focus_district.py)

---

## Question 5. Critique and redesign

### 5.1 Three weaknesses of my Fisher-Jenks map (Chapter 7 checklist)

> 1. Classification: Fisher–Jenks class 1 holds 71 districts, including all 43 zeros, so zero and low positive shares look identical.
2. Sample sizes: the 7 districts with fewer than 50 households are shaded like all the others, so unreliable values look just as certain.
3. No uncertainty is shown, and small districts are hard to see on a national map.
> <!-- Prompts: classification (class 1 holds 71 districts including all 43 zeros); sample sizes (7 districts under 50 households look as certain as the rest); a third from the checklist of your choice. Use the checklist's own wording. -->

### 5.2 Redesigned figure

![Redesign with intervals](figures/q5_redesign_intervals.svg)

*Figure 3. Districts ranked by estimated share, with 95% intervals. Dashed lines are the Fisher-Jenks class breaks from Figure 1, Map B. Red = fewer than 50 households.*

**Method.** Intervals use the Wilson method with the Kish effective sample size, n_eff = (Σw)² / Σw². Wilson intervals stay informative when the share is zero, where a simple normal interval collapses to zero width.

**Key numbers.**
- 116 of 126 districts have a 95% interval that crosses at least one Fisher-Jenks break.
- Kech/Turbat: share 0.0%, 95% interval 0.0 to 7.1%.

### 5.3 What the redesign shows, and what it gives up (max 150 words)

> The redesign ranks districts by share and draws a 95 percent interval for each, with the Fisher–Jenks breaks as dashed lines. It shows what the map hides: 116 of 126 intervals cross at least one break, so many class colors are unstable. It also shows that zero is a range, since Kech/Turbat runs from 0.0 to 7.1 percent. This was the most serious weakness because the map presents uncertain estimates as exact. What it gives up is geography: readers can no longer see where districts are or spot regional clusters.
> <!-- Prompts: What does the map hide that the interval plot shows (uncertainty, the meaning of zero, unstable class assignment)? What does the plot give up (where districts are, the geography)? Why was this the most serious weakness to fix? -->

Code: [`code/q5_redesign.py`](code/q5_redesign.py)

---

## Limitations

- Survey shares are estimates from samples, and district samples range from 26 to over 700 households.
- The Question 5 intervals use an effective sample size from the weights and ignore clustering of households within sampling units (PSUs), so true intervals are probably wider.
- The Fisher-Jenks and custom breaks depend on the 126 estimated shares, which themselves carry sampling error.
- Five Balochistan districts, Gilgit-Baltistan and Azad Jammu and Kashmir are not covered by the survey, so no estimate exists for them. Provincial Balochistan figures cover only the surveyed part.
