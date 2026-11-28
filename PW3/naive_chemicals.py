
import pandas as pd
from scipy import stats

chem = pd.read_csv("chemicals_cancer.csv")
print("Shape:", chem.shape)
print("Columns:", list(chem.columns))
print("\nFirst 5 rows:")
print(chem.head())

# Malignancy sütununu avtomatik tap
y_col = [c for c in chem.columns if "malign" in c.lower()][0]
print(f"\nTarget column: '{y_col}'")
print("-" * 60)

for col in ["benzene", "cadmium", "pollution_index", "age"]:
    if col in chem.columns:
        r, p = stats.pearsonr(chem[col], chem[y_col])
        rho, sp = stats.spearmanr(chem[col], chem[y_col])
        print(f"{col:16s} | Pearson r = {r:+.4f} (p = {p:.4g}) | Spearman ρ = {rho:+.4f} (p = {sp:.4g})")
        
    