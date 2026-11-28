import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

df = pd.read_csv("heart.csv")

g0 = df.loc[df["target"] == 0, "thalach"].dropna()
g1 = df.loc[df["target"] == 1, "thalach"].dropna()

# (SEM və 95% CI)
mean0, sd0 = g0.mean(), g0.std(ddof=1)
sem0 = sd0 / np.sqrt(len(g0))
ci0 = stats.t.ppf(0.975, df=len(g0) - 1) * sem0

mean1, sd1 = g1.mean(), g1.std(ddof=1)
sem1 = sd1 / np.sqrt(len(g1))
ci1 = stats.t.ppf(0.975, df=len(g1) - 1) * sem1

# Statistic Tests
u_stat, u_p = stats.mannwhitneyu(g0, g1, alternative="two-sided")
t_stat, t_p = stats.ttest_ind(g0, g1, equal_var=False)

print("=== Group Summary (thalach) ===")
print(
    f"Healthy (target=0)      | n={len(g0):3d} | Mean={mean0:.2f} | SD={sd0:.2f}"
    f" | SEM={sem0:.2f} | 95% CI=[{mean0-ci0:.2f}, {mean0+ci0:.2f}]"
)
print(
    f"Heart Disease (target=1)| n={len(g1):3d} | Mean={mean1:.2f} | SD={sd1:.2f}"
    f" | SEM={sem1:.2f} | 95% CI=[{mean1-ci1:.2f}, {mean1+ci1:.2f}]"
)
print("\n=== Statistical Tests ===")
print(f"Mann-Whitney U test : U = {u_stat:.1f}, p = {u_p:.4g}")
print(f"Welch's t-test      : t = {t_stat:.4f}, p = {t_p:.4g}")

# Graph(Means ± 95% CI)
fig, ax = plt.subplots(figsize=(6.5, 5))
labels = ["Healthy (target = 0)", "Heart Disease (target = 1)"]
means = [mean0, mean1]
cis = [ci0, ci1]

bars = ax.bar(
    labels,
    means,
    yerr=cis,
    capsize=8,
    color=["#4C72B0", "#DD8452"],
    edgecolor="black",
    alpha=0.85,
)
ax.set_ylabel("Mean Maximum Heart Rate — thalach (bpm)")
ax.set_title("Mean thalach by Heart Disease Status (± 95% CI)")
ax.set_ylim(0, max(means) + 30)

for bar, m, c in zip(bars, means, cis):
  ax.text(
      bar.get_x() + bar.get_width() / 2,
      m + c + 2,
      f"{m:.1f} ± {c:.1f}",
      ha="center",
      va="bottom",
      fontweight="bold",
  )

plt.tight_layout()
plt.savefig("plots/thalach_by_target.png", dpi=150)
plt.close()
print("\Graph is existed: plots/thalach_by_target.png")
