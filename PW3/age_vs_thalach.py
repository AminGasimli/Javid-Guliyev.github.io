import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

df = pd.read_csv("heart.csv").dropna(subset=["age", "thalach"])

r_pear, p_pear = stats.pearsonr(df["age"], df["thalach"])
rho_spear, p_spear = stats.spearmanr(df["age"], df["thalach"])

print(f"Pearson r  = {r_pear:.4f} (p = {p_pear:.4g})")
print(f"Spearman ρ = {rho_spear:.4f} (p = {p_spear:.4g})")

fig, ax = plt.subplots(figsize=(6.8, 5))
ax.scatter(
    df["age"], df["thalach"], alpha=0.65, color="#4C72B0", edgecolors="none"
)

slope, intercept = np.polyfit(df["age"], df["thalach"], 1)
x_vals = np.linspace(df["age"].min(), df["age"].max(), 200)
ax.plot(
    x_vals,
    slope * x_vals + intercept,
    color="crimson",
    linewidth=2,
    label="Linear fit",
)

ax.set_xlabel("age (years)")
ax.set_ylabel("thalach (max heart rate)")
ax.set_title(
    f"Age vs. thalach (Pearson r = {r_pear:.2f}, Spearman ρ = {rho_spear:.2f})"
)
ax.legend()

plt.tight_layout()
plt.savefig("plots/age_vs_thalach.png", dpi=150)
plt.close()
print("Graph is existed: plots/age_vs_thalach.png")
