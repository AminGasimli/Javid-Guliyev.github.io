
import pandas as pd
import numpy as np

df = pd.read_csv("heart.csv")

for col in ["target", "sex"]:
    if col in df.columns:
        counts = df[col].value_counts()
        probs = df[col].value_counts(normalize=True)
        entropy_bits = -np.sum(probs * np.log2(probs))
        max_entropy = np.log2(len(probs))
        print(f"=== Column: '{col}' ===")
        print("Counts:\n", counts.to_string())
        print("\nProportions:\n", probs.round(4).to_string())
        print(f"\nShannon Entropy = {entropy_bits:.4f} bits (max possible = {max_entropy:.4f} bits)\n")
        
