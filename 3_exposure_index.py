import pandas as pd
import numpy as np

INPUT_FILE = "output_hazard_refined.csv"
OUTPUT_FILE = "output_exposure_index.csv"

# ── Load ──────────────────────────────────────────────────────────────────────
df = pd.read_csv(INPUT_FILE)

print(f"Loaded {len(df):,} rows from {INPUT_FILE}.\n")

# ── Check that needed columns exist ───────────────────────────────────────────
required_cols = ["urban_pct", "agriculture_pct", "forest_pct", "Hazard_Index"]
missing = [c for c in required_cols if c not in df.columns]
if missing:
    raise ValueError(f"Missing required columns in {INPUT_FILE}: {missing}")

# ── Check for NaNs in land use columns ───────────────────────────────────────
for col in ["urban_pct", "agriculture_pct", "forest_pct"]:
    n_missing = df[col].isna().sum()
    print(f" {col}: {n_missing} missing values")
print()

# ── Step 1: divide percentages by 100 ────────────────────────────────────────
urban_frac = df["urban_pct"] / 100
agri_frac = df["agriculture_pct"] / 100
forest_frac = df["forest_pct"] / 100

# ── Step 2: Land Use modulation factor ───────────────────────────────────────
# LU = (urban * 1.4) + (agriculture * 1.15) + (forest * 0.75)
df["LU"] = (urban_frac * 1.4) + (agri_frac * 1.15) + (forest_frac * 0.75)

print("LU summary:")
print(df["LU"].describe().round(4).to_string())
print()

# ── Step 3: Exposure_Index = Hazard_Index * LU ───────────────────────────────
df["Exposure_Index"] = df["Hazard_Index"] * df["LU"]

print("Exposure_Index summary:")
print(df["Exposure_Index"].describe().round(4).to_string())
print()

# ── Check NaN rows ────────────────────────────────────────────────────────────
n_nan = df["Exposure_Index"].isna().sum()
print(f"Rows with NaN in Exposure_Index: {n_nan}\n")

# ── Save ──────────────────────────────────────────────────────────────────────
df.to_csv(OUTPUT_FILE, index=False)
print(f"Saved to: {OUTPUT_FILE}")