
import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt

chem = pd.read_csv("chemicals_cancer.csv")
y_col = [c for c in chem.columns if "malign" in c.lower()][0]

# pollution_index-i dar aralıqda sabitləşdiririk (40 < pollution_index < 60)
sub = chem[(chem["pollution_index"] > 40) & (chem["pollution_index"] < 60)]
print(f"Restricted subset (40 < pollution_index < 60): n = {len(sub)}")
print("-" * 65)

for col in ["benzene", "cadmium"]:
    r_sub, p_sub = stats.pearsonr(sub[col], sub[y_col])
    rho_sub, sp_sub = stats.spearmanr(sub[col], sub[y_col])
    print(f"{col:12s} | Pearson r = {r_sub:+.4f} (p = {p_sub:.4g}) | Spearman ρ = {rho_sub:+.4f} (p = {sp_sub:.4g})")

# Vizual müqayisə qrafiki
fig, axes = plt.subplots(1, 2, figsize=(11, 4.8))
for ax, col in zip(axes, ["benzene", "cadmium"]):
    ax.scatter(chem[col], chem[y_col], alpha=0.2, color="gray", label="All patients")
    ax.scatter(sub[col], sub[y_col], alpha=0.75, color="darkorange", label="40 < pollution_index < 60")
    ax.set_xlabel(col)
    ax.set_ylabel(y_col)
    ax.set_title(f"{col} vs. {y_col}")
    ax.legend(fontsize=8)

plt.tight_layout()
plt.savefig("plots/chemicals_confounding.png", dpi=150)
plt.close()
print("\n Graph is existed: plots/chemicals_confounding.png")