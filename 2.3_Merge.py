import pandas as pd

ORIG_FILE = "FINAL_polygon_environment_health_panel_population_age.csv"
HAZARD_INDEX_FILE = "output_hazard_index_weighted.csv"
OUTPUT_FILE = "output_hazard.csv"

# Load
df_orig = pd.read_csv(ORIG_FILE)
df_hidx = pd.read_csv(HAZARD_INDEX_FILE)

# Merge Hazard_Index into full original dataset
df = df_orig.merge(
    df_hidx[["IdSensore", "Anno", "study_week", "h_pm10_raw", "h_pm10_scaled",
             "h_o3_raw", "h_o3_scaled", "h_temp_raw", "h_temp_scaled", "Hazard_Index"]],
    on=["IdSensore", "Anno", "study_week"],
    how="left"
)

# Any additional refinements (lags, etc.) stay here
# Example if you already have lag code:
# df["h_o3_scaled_lag1"] = df.groupby("IdSensore")["h_o3_scaled"].shift(1)
# df["h_temp_scaled_lag1"] = df.groupby("IdSensore")["h_temp_scaled"].shift(1)

df.to_csv(OUTPUT_FILE, index=False)
print(f"Saved to: {OUTPUT_FILE}")