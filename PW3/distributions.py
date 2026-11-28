from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

Path("plots").mkdir(exist_ok=True)

df = pd.read_csv("heart.csv")
cont_cols = ["age", "chol", "trestbps", "thalach"]

fig, axes = plt.subplots(2, 2, figsize=(11, 8))

for ax, col in zip(axes.ravel(), cont_cols):
  data = df[col].dropna()
  ax.hist(data, bins=20, edgecolor="black", alpha=0.75)
  ax.axvline(
      data.mean(),
      color="red",
      linestyle="--",
      linewidth=1.5,
      label=f"Mean: {data.mean():.1f}",
  )
  ax.axvline(
      data.median(),
      color="green",
      linestyle=":",
      linewidth=1.8,
      label=f"Median: {data.median():.1f}",
  )
  ax.set_title(f"Distribution of {col}")
  ax.set_xlabel(col)
  ax.set_ylabel("Count")
  ax.legend(fontsize=8)

plt.tight_layout()
plt.savefig("plots/distributions.png", dpi=150)
plt.close()
print("Graph is existed: plots/distributions.png")