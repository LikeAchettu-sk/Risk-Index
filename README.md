[Readme.py](https://github.com/user-attachments/files/29159294/Readme.py)
# Heat–Air Pollution Risk Pipeline

This repository implements a reproducible pipeline to compute **hazard**, **exposure**, and **vulnerability** indices from a weekly polygon-level panel of environmental and demographic variables.

The workflow is organized as a sequence of Python scripts, each reading one input CSV and writing one enriched output CSV, so the full chain can be run step-by-step.

## Data

### Input data

- `FINAL_polygon_environment_health_panel_population_age.csv`
  Weekly panel dataset with:
  - Spatial ID and time: `IdSensore`, `Anno`, `study_week`
  - Meteorology: `weekly_mean`, `weekly_std`, `weekly_max`, `weekly_min`, `hot_days_27`, `hot_days_30`, `cold_days_10`, `cold_days_0`, `very_cold_days`
  - Air quality: `pm10_mean`, `pm10_std`, `pm10_max`, `pm10_min`, `pm10_exceed_days`, `o3_mean`, `o3_std`, `o3_max_8h`, `o3_min`, `o3_exceed_days`
  - Land use: `urban_pct`, `agriculture_pct`, `forest_pct`, `wetland_pct`, `water_pct`
  - Health outcomes: `SindromiResp_Tot`, `Polmoniti_Tot`, `ILI_Tot`, age-specific respiratory syndrome shares
  - Demography: `population`, `child_pct`, `elderly_pct`, and related counts.

This file is **not** modified in place. All new variables are written to derived CSVs.

## Workflow overview

Run the scripts in this order:

1. `1_log_ratio_scaling.py` → `output_hazard_scaled.csv`
2. `2.1_hazard_index-2.py` → `output_hazard_index.csv`
3. `2.2_hazard_index_weighted-3.py` → `output_hazard_index_weighted.csv`
4. `2.3_Merge-4.py` → `output_hazard.csv`
5. `2.4_hazard_index_refined-5.py` → `output_hazard_refined.csv`
6. `3_exposure_index-6.py` → `output_exposure_index.csv`
7. `4_vulnerability_index-7.py` → `output_vulnerability_index.csv`

Each step is described below.

## Step 1 – Log‑ratio scaling

**Script:** `1_log_ratio_scaling.py`
**Input:** `FINAL_polygon_environment_health_panel_population_age.csv`
**Output:** `output_hazard_scaled.csv`

This script:

- Applies WHO guideline values to selected variables:
  - `pm10_mean`: 15 µg/m³
  - `o3_mean`: 100 µg/m³
  - `weekly_mean`: 15 (used as a reference threshold; adjust if needed).

- For each available variable, computes a log‑ratio:
  - `col_log_ratio = log(value / limit)` with small positive clipping to avoid log of zero/negative.

- Scales each log‑ratio to [0,1] via min–max scaling:
  - `col_scaled` for every `*_log_ratio` column.
  - Constant columns are assigned 0.5.

The enriched dataset (original variables + `_log_ratio` + `_scaled`) is saved as `output_hazard_scaled.csv`.

## Step 2 – Base hazard components

**Script:** `2.1_hazard_index-2.py`
**Input:** `output_hazard_scaled.csv`
**Output:** `output_hazard_index.csv`

This script constructs baseline hazard components for PM10, O3, and temperature:

- Recomputes hazard “raw” scores directly in physical units:
  - PM10: `h_pm10_raw = log((1 + pm10_mean) / 15)`
  - O3: `h_o3_raw = log((1 + o3_mean) / 100)`
  - Temperature: `h_temp_raw = (weekly_mean - T_OPT)**2 / sigma2_T`, where `T_OPT` is the mean `weekly_mean` and `sigma2_T` its variance.

- Scales each hazard channel to [0,1] with a simple min–max transform:
  - `h_pm10_scaled`, `h_o3_scaled`, `h_temp_scaled`.

- Writes `output_hazard_index.csv` with the original columns plus the three raw and scaled hazard variables.

## Step 3 – Weighted composite hazard

**Script:** `2.2_hazard_index_weighted-3.py`
**Input:** `output_hazard_index.csv`
**Output:** `output_hazard_index_weighted.csv`

This script combines the three scaled hazard components into a single hazard index:

- Uses equal weights (modifiable):
  - `W_PM10 = 1/3`, `W_O3 = 1/3`, `W_TEMP = 1/3`.

- Computes:
  - `Hazard_Index = W_PM10 * h_pm10_scaled + W_O3 * h_o3_scaled + W_TEMP * h_temp_scaled`.

- Prints missing counts and summary statistics for diagnostics, then saves the result to `output_hazard_index_weighted.csv` (same columns as `output_hazard_index.csv` plus `Hazard_Index`).

## Step 4 – Merge back to full panel

**Script:** `2.3_Merge-4.py`
**Input:** `FINAL_polygon_environment_health_panel_population_age.csv`, `output_hazard_index_weighted.csv`
**Output:** `output_hazard.csv`

This script merges the hazard information back into the full panel:

- Reads both datasets and merges on `IdSensore`, `Anno`, `study_week`.
- Brings in the hazard components:
  - `h_pm10_raw`, `h_pm10_scaled`, `h_o3_raw`, `h_o3_scaled`, `h_temp_raw`, `h_temp_scaled`, `Hazard_Index`.

- Writes `output_hazard.csv`, which now contains:
  - All original variables from the panel.
  - All hazard component variables and the composite `Hazard_Index`.

This file is the master hazard panel used in subsequent refinement and index calculations.

## Step 5 – Refined hazard index with lags

**Script:** `2.4_hazard_index_refined-5.py`
**Input:** `output_hazard.csv`
**Output:** `output_hazard_refined.csv`

This script recalculates and refines the hazard index using corrected definitions and temporal lags:

- Recomputes hazard channels consistently on the merged panel:
  - PM10: `h_pm10_raw = log((1 + pm10_mean) / 15)` and `h_pm10_scaled` via internal min–max scaling.
  - O3: uses `o3_max_8h` (8‑hour maximum): `h_o3_raw = log((1 + o3_max_8h) / 100)` and `h_o3_scaled` via min–max.
  - Temperature: same quadratic distance from optimal temperature as in Step 2.

- Sorts the data by `IdSensore`, `Anno`, `study_week` and computes within‑polygon lags:
  - `h_o3_scaled_lag1` and `h_temp_scaled_lag1` are 1‑week lags per `IdSensore`.

- Defines a refined hazard index as:
  - `Hazard_Index = (h_pm10_scaled + h_o3_scaled_lag1 + h_temp_scaled_lag1) / 3`.

- Writes `output_hazard_refined.csv` which includes:
  - All original panel variables.
  - Updated hazard components and lag variables.
  - The final refined `Hazard_Index`.

## Step 6 – Exposure index (hazard × land use)

**Script:** `3_exposure_index-6.py`
**Input:** `output_hazard_refined.csv`
**Output:** `output_exposure_index.csv`

This script builds an exposure index by modulating hazard with local land use:

- Requires: `urban_pct`, `agriculture_pct`, `forest_pct`, `Hazard_Index`.

- Converts land‑use percentages to fractions:
  - `urban_frac = urban_pct / 100`, `agri_frac = agriculture_pct / 100`, `forest_frac = forest_pct / 100`.

- Defines a land‑use modulation factor:
  - `LU = (urban_frac * 1.4) + (agri_frac * 1.15) + (forest_frac * 0.75)`.

- Exposure index:
  - `Exposure_Index = Hazard_Index * LU`.

- Writes `output_exposure_index.csv` with all existing columns plus `LU` and `Exposure_Index`.

## Step 7 – Vulnerability index

**Script:** `4_vulnerability_index-7.py`
**Input:** `output_exposure_index.csv`
**Output:** `output_vulnerability_index.csv`

This script constructs a vulnerability index based on demographic structure and population:

- Requires: `child_pct`, `elderly_pct`, `population`.

- Demographic vulnerability:
  - `V_demo_raw = child_pct + elderly_pct`.

- Population‑based scaling (density proxy):
  - `max_density = max(population)`.
  - `V_dens_scaled = log(population + 1) / log(max_density)`.

- Composite vulnerability index:
  - `Vulnerability_Index = (V_demo_raw * 0.6) + (V_dens_scaled * 0.4)`.

- Writes `output_vulnerability_index.csv` with all previous columns plus `V_demo_raw`, `V_dens_scaled`, and `Vulnerability_Index`.

## Running the pipeline

Create a virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install pandas numpy
```

Then run the scripts in order from the repository root:

```bash
python 1_log_ratio_scaling.py
python 2.1_hazard_index-2.py
python 2.2_hazard_index_weighted-3.py
python 2.3_Merge-4.py
python 2.4_hazard_index_refined-5.py
python 3_exposure_index-6.py
python 4_vulnerability_index-7.py
```

Each step prints basic diagnostics (missing values, distribution summaries) and saves a new CSV in the same directory.

## Customisation

- WHO limits and thresholds can be changed in `1_log_ratio_scaling.py` and `2.4_hazard_index_refined-5.py`.
- Hazard weights can be adjusted in `2.2_hazard_index_weighted-3.py`.
- Land‑use weights can be tuned in `3_exposure_index-6.py`.
- Vulnerability weights between age structure and population can be modified in `4_vulnerability_index-7.py`.
