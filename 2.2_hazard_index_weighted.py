import pandas as pd
import numpy as np

INPUT_FILE  = "output_hazard_index.csv"
OUTPUT_FILE = "output_hazard_index_weighted.csv"

# ── Weights (must sum to 1) ───────────────────────────────────────────────────
W_PM10 = 1/3
W_O3   = 1/3
W_TEMP = 1/3

# ── Load ──────────────────────────────────────────────────────────────────────
df = pd.read_csv(INPUT_FILE)
print(f"Loaded {len(df):,} rows.\n")

# ── Check for NaNs before calculating ────────────────────────────────────────
for col in ["h_pm10_scaled", "h_o3_scaled", "h_temp_scaled"]:
    n_missing = df[col].isna().sum()
    print(f"  {col}: {n_missing} missing values")

print()

# ── Weighted sum — NaN propagates automatically if any component is NaN ───────
df["Hazard_Index"] = (
    W_PM10 * df["h_pm10_scaled"] +
    W_O3   * df["h_o3_scaled"]   +
    W_TEMP * df["h_temp_scaled"]
)

# ── Confirm NaN rows ──────────────────────────────────────────────────────────
n_nan = df["Hazard_Index"].isna().sum()
print(f"Rows with NaN in Hazard_Index: {n_nan}")
print()

# ── Summary ───────────────────────────────────────────────────────────────────
print("Hazard_Index summary:")
print(df["Hazard_Index"].describe().round(4).to_string())
print()

# ── Save ──────────────────────────────────────────────────────────────────────
df.to_csv(OUTPUT_FILE, index=False)
print(f"Saved to: {OUTPUT_FILE}")
