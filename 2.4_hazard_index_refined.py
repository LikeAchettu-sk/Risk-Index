import pandas as pd
import numpy as np

INPUT_FILE  = "output_hazard.csv"
OUTPUT_FILE = "output_hazard_refined.csv"

WHO_PM10 = 15.0
WHO_O3   = 100.0

# ── Load ──────────────────────────────────────────────────────────────────────
df = pd.read_csv(INPUT_FILE)
print(f"Loaded {len(df):,} rows.\n")

# ── Helper: min-max scaler ────────────────────────────────────────────────────
def minmax_scale(series):
    s_min = series.min()
    s_max = series.max()
    if s_max == s_min:
        return series * 0 + 0.5
    return (series - s_min) / (s_max - s_min)

# ── Step 1: PM10 hazard (unchanged) ──────────────────────────────────────────
df["h_pm10_raw"]    = np.log((1 + df["pm10_mean"]) / WHO_PM10)
df["h_pm10_scaled"] = minmax_scale(df["h_pm10_raw"])
print(f"PM10  raw  — min: {df['h_pm10_raw'].min():.4f}, max: {df['h_pm10_raw'].max():.4f}")
print(f"PM10  scaled — min: {df['h_pm10_scaled'].min():.4f}, max: {df['h_pm10_scaled'].max():.4f}\n")

# ── Step 2: O3 hazard — CORRECTED: use o3_max_8h instead of o3_mean ──────────
# Formula: log((1 + o3_max_8h) / 100)
df["h_o3_raw"]    = np.log((1 + df["o3_max_8h"]) / WHO_O3)
df["h_o3_scaled"] = minmax_scale(df["h_o3_raw"])
print(f"O3    raw  — min: {df['h_o3_raw'].min():.4f}, max: {df['h_o3_raw'].max():.4f}")
print(f"O3    scaled — min: {df['h_o3_scaled'].min():.4f}, max: {df['h_o3_scaled'].max():.4f}\n")

# ── Step 3: Temperature hazard (unchanged) ────────────────────────────────────
T_OPT    = df["weekly_mean"].mean()
sigma2_T = df["weekly_mean"].var()
df["h_temp_raw"]    = (df["weekly_mean"] - T_OPT) ** 2 / sigma2_T
df["h_temp_scaled"] = minmax_scale(df["h_temp_raw"])
print(f"T_OPT = {T_OPT:.4f} °C  |  σ²_T = {sigma2_T:.4f}")
print(f"Temp  raw  — min: {df['h_temp_raw'].min():.4f}, max: {df['h_temp_raw'].max():.4f}")
print(f"Temp  scaled — min: {df['h_temp_scaled'].min():.4f}, max: {df['h_temp_scaled'].max():.4f}\n")

# ── Step 4: Sort before applying lags ─────────────────────────────────────────
# Critical: data must be in chronological order within each polygon
df = df.sort_values(["IdSensore", "Anno", "study_week"]).reset_index(drop=True)

# ── Step 5: Apply Lag 1 for O3 and Temperature within each polygon ────────────
# Lag 1 = previous week's value for the same IdSensore
df["h_o3_scaled_lag1"]  = df.groupby("IdSensore")["h_o3_scaled"].shift(1)
df["h_temp_scaled_lag1"] = df.groupby("IdSensore")["h_temp_scaled"].shift(1)

print("Lag check — NaN introduced by shift (expected: one per polygon):")
print(f"  h_o3_scaled_lag1  NaNs: {df['h_o3_scaled_lag1'].isna().sum()}")
print(f"  h_temp_scaled_lag1 NaNs: {df['h_temp_scaled_lag1'].isna().sum()}\n")

# ── Step 6: Hazard Index = average of current PM10, lagged O3, lagged Temp ───
# NaN propagates automatically if any component is NaN
df["Hazard_Index"] = (
    df["h_pm10_scaled"] +
    df["h_o3_scaled_lag1"] +
    df["h_temp_scaled_lag1"]
) / 3

print("Hazard_Index summary:")
print(df["Hazard_Index"].describe().round(4).to_string())
print(f"\nRows with NaN in Hazard_Index: {df['Hazard_Index'].isna().sum()}\n")

# ── Save ──────────────────────────────────────────────────────────────────────
df.to_csv(OUTPUT_FILE, index=False)
print(f"Saved to: {OUTPUT_FILE}")
