import sys
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

csv_path = sys.argv[1] if len(sys.argv) > 1 else "valve_data.csv"
df = pd.read_csv(csv_path)

df = df[df["Time(ms)"] != "Time(ms)"]
for col in df.columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")
df = df.dropna()

# Group steady-state samples per opening angle
avg_df = df.groupby("Opening(deg)").mean().reset_index()

# Compute inherent flow coefficient Kv = Q [m^3/h] / sqrt(DeltaP [bar])
avg_df["DeltaP_bar"] = np.maximum(avg_df["DeltaP(kPa)"] / 100.0, 1e-4)
avg_df["Kv"] = (avg_df["Flow(L/min)"] * 0.06) / np.sqrt(avg_df["DeltaP_bar"])

plt.figure(figsize=(14, 10))
plt.suptitle("Static Hydraulic Valve Characterization (GIMSCOP)", fontsize=14, fontweight="bold")

plt.subplot(2, 2, 1)
plt.plot(avg_df["Opening(deg)"], avg_df["Flow(L/min)"], marker="o", color="#2980b9", linewidth=2)
plt.title("Installed Curve: Flow Rate vs. Opening Angle")
plt.xlabel("Opening Angle (°)")
plt.ylabel("Flow Rate (L/min)")
plt.grid(True, linestyle="--", alpha=0.7)

plt.subplot(2, 2, 2)
plt.plot(avg_df["Opening(deg)"], avg_df["Kv"], marker="s", color="#27ae60", linewidth=2)
plt.title("Inherent Curve: $K_v$ vs. Opening Angle")
plt.xlabel("Opening Angle (°)")
plt.ylabel("Flow Coefficient $K_v$ (m³/h · bar⁻⁰·⁵)")
plt.grid(True, linestyle="--", alpha=0.7)

plt.subplot(2, 2, 3)
plt.plot(avg_df["Opening(deg)"], avg_df["Pressure(kPa)"], marker="^", color="#8e44ad", linewidth=2)
plt.title("Upstream Line Pressure vs. Opening Angle")
plt.xlabel("Opening Angle (°)")
plt.ylabel("Pressure (kPa)")
plt.grid(True, linestyle="--", alpha=0.7)

plt.subplot(2, 2, 4)
plt.plot(avg_df["Opening(deg)"], avg_df["DeltaP(kPa)"], marker="d", color="#e74c3c", linewidth=2)
plt.title("Differential Pressure ($\\Delta P$) vs. Opening Angle")
plt.xlabel("Opening Angle (°)")
plt.ylabel("Differential Pressure (kPa)")
plt.grid(True, linestyle="--", alpha=0.7)

plt.tight_layout()
plt.show()
