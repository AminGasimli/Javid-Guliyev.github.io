import os
import pandas as pd
from ucimlrepo import fetch_ucirepo

os.makedirs("data", exist_ok=True)

concrete = fetch_ucirepo(id=165)
X = concrete.data.features.copy()
y = concrete.data.targets.iloc[:, 0].rename("strength")

print("=== METADATA ===")
for k, v in concrete.metadata.items():
    print(f"{k}: {v}")

print("\n=== VARIABLES ===")
print(concrete.variables.to_string())

expected_cols = [
    "cement", "slag", "ash", "water",
    "superplastic", "coarse_agg", "fine_agg", "age"
]
X.columns = expected_cols

df = X.assign(strength=y)
df.to_csv("data/concrete.csv", index=False)
print("\nSaved data/concrete.csv with shape:", df.shape)
