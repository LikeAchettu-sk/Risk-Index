import pandas as pd
import numpy as np

# ── Configuration ─────────────────────────────────────────────────────────────
INPUT_FILE  = "output_hazard_scaled.csv"
OUTPUT_FILE = "output_hazard_index.csv"

WHO_PM10  = 15.0    # µg/m³  WHO annual mean limit
WHO_O3    = 100.0   # µg/m³  WHO guideline

# ── Load data ─────────────────────────────────────────────────────────────────
df = pd.read_csv(INPUT_FILE)
print(f"Loaded {len(df):,} rows.\n")

# ── Helper: min-max scaler ────────────────────────────────────────────────────
def minmax_scale(series):
    s_min = series.min()
    s_max = series.max()
    if s_max == s_min:
        return series * 0 + 0.5   # constant column → 0.5
    return (series - s_min) / (s_max - s_min)

# ── 1. PM10 hazard: log((1 + raw) / limit) ───────────────────────────────────
df["h_pm10_raw"]    = np.log((1 + df["pm10_mean"]) / WHO_PM10)
df["h_pm10_scaled"] = minmax_scale(df["h_pm10_raw"])
print(f"PM10   hazard raw  — min: {df['h_pm10_raw'].min():.4f}, max: {df['h_pm10_raw'].max():.4f}")
print(f"PM10   hazard scaled — min: {df['h_pm10_scaled'].min():.4f}, max: {df['h_pm10_scaled'].max():.4f}\n")

# ── 2. O3 hazard: log((1 + raw) / limit) ─────────────────────────────────────
df["h_o3_raw"]    = np.log((1 + df["o3_mean"]) / WHO_O3)
df["h_o3_scaled"] = minmax_scale(df["h_o3_raw"])
print(f"O3     hazard raw  — min: {df['h_o3_raw'].min():.4f}, max: {df['h_o3_raw'].max():.4f}")
print(f"O3     hazard scaled — min: {df['h_o3_scaled'].min():.4f}, max: {df['h_o3_scaled'].max():.4f}\n")

# ── 3. Temperature hazard: (Temp - T_OPT)^2 / sigma^2_T ──────────────────────
T_OPT    = df["weekly_mean"].mean()       # optimal temperature = dataset mean
sigma2_T = df["weekly_mean"].var()        # variance across all observations

df["h_temp_raw"]    = (df["weekly_mean"] - T_OPT) ** 2 / sigma2_T
df["h_temp_scaled"] = minmax_scale(df["h_temp_raw"])
print(f"T_OPT  = {T_OPT:.4f} °C")
print(f"σ²_T   = {sigma2_T:.4f}")
print(f"Temp   hazard raw  — min: {df['h_temp_raw'].min():.4f}, max: {df['h_temp_raw'].max():.4f}")
print(f"Temp   hazard scaled — min: {df['h_temp_scaled'].min():.4f}, max: {df['h_temp_scaled'].max():.4f}\n")

# ── Summary ───────────────────────────────────────────────────────────────────
scaled_cols = ["h_pm10_scaled", "h_o3_scaled", "h_temp_scaled"]
print("Scaled hazard summary:")
print(df[scaled_cols].describe().round(4).to_string())
print()

# ── Save ──────────────────────────────────────────────────────────────────────
df.to_csv(OUTPUT_FILE, index=False)
print(f"Saved to: {OUTPUT_FILE}")
