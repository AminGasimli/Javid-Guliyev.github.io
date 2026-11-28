import matplotlib.pyplot as plt
import pandas as pd
from scipy import stats

df = pd.read_csv("heart.csv")
cont_cols = ["age", "chol", "trestbps", "thalach"]

fig, axes = plt.subplots(2, 2, figsize=(11, 8))

print("Normality check (Shapiro-Wilk & Skewness):")
print("-" * 60)
for ax, col in zip(axes.ravel(), cont_cols):
  data = df[col].dropna()
  w_stat, p_val = stats.shapiro(data)
  skew_val = stats.skew(data)
  print(
      f"{col:10s} | W = {w_stat:.4f} | p = {p_val:.4g} | skew = {skew_val:.3f}"
  )

  stats.probplot(data, dist="norm", plot=ax)
  ax.set_title(f"Q-Q Plot: {col} (p={p_val:.3g})")

plt.tight_layout()
plt.savefig("plots/qq_plots.png", dpi=150)
plt.close()
print("-" * 60)
print("graph is existed: plots/qq_plots.png")
