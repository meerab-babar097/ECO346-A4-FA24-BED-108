# ECO346 Assignment 4 (Fall 2026) - FA24-BED-108

Language: Python (pandas, geopandas). All data is read directly from the course repository.

## Question 1. District shares and the join

- Variable: share of households receiving foreign remittances (`hh_inc_remit_for > 0`), survey-weighted with `hhweight`. Households with a missing value are excluded (19 households).
- Join key: `dist_code`.

| Item | Result |
|---|---|
| PSLM districts with a computed share | 126 |
| Map units that receive a value | 126 (of 133 units in the map file) |
| Districts with fewer than 50 households | 7 |
| Districts with a share of exactly zero | 43 |

Code: `code/q1_district_shares.py`
