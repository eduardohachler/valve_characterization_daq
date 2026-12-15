import sys
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

csv_path = sys.argv[1] if len(sys.argv) > 1 else "data/valve_characterization_data.csv"
df = pd.read_csv(csv_path)

for col in df.columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")
df = df.dropna()

# Filter initial startup transient at 110 deg
df = df[df["Opening(deg)"] <= 108]

avg_df = df.groupby("Opening(deg)").mean().reset_index()
avg_df["DeltaP_bar"] = np.maximum(avg_df["DeltaP(kPa)"] / 100.0, 1e-4)
avg_df["Kv"] = (avg_df["Flow(L/min)"] * 0.06) / np.sqrt(avg_df["DeltaP_bar"])

fig, axes = plt.subplots(2, 2, figsize=(13, 9))
fig.suptitle("Hydraulic Valve Static Characterization (GIMSCOP — UFRGS)", fontsize=14, fontweight="bold")

axes[0, 0].plot(avg_df["Opening(deg)"], avg_df["Flow(L/min)"], marker="o", markersize=4, color="#2980b9", linewidth=2)
axes[0, 0].set_title("Installed Curve: Flow Rate vs. Angle")
axes[0, 0].set_ylabel("Flow Rate (L/min)")

axes[0, 1].plot(avg_df["Opening(deg)"], avg_df["Kv"], marker="s", markersize=4, color="#27ae60", linewidth=2)
axes[0, 1].set_title("Inherent Curve: Flow Coefficient ($K_v$) vs. Angle")
axes[0, 1].set_ylabel(r"$K_v$ ($\mathrm{m^3/h \cdot bar^{-0.5}}$)")

axes[1, 0].plot(avg_df["Opening(deg)"], avg_df["Pressure(kPa)"], marker="^", markersize=4, color="#8e44ad", linewidth=2)
axes[1, 0].set_title("Upstream Line Pressure vs. Angle")
axes[1, 0].set_ylabel("Line Pressure (kPa)")

axes[1, 1].plot(avg_df["Opening(deg)"], avg_df["DeltaP(kPa)"], marker="d", markersize=4, color="#e74c3c", linewidth=2)
axes[1, 1].set_title("Differential Pressure ($\\Delta P$) vs. Angle")
axes[1, 1].set_ylabel("Differential Pressure (kPa)")

for ax in axes.flat:
    ax.set_xlabel("Servo Angle (°)")
    ax.grid(True, linestyle="--", alpha=0.65)

plt.tight_layout()
plt.show()
