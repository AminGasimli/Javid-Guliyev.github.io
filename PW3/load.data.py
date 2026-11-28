import pandas as pd

df = pd.read_csv("heart.csv")
print("Shape:", df.shape)
print("\nFirst 5 rows:")
print(df.head())

cont_cols = ["age", "chol", "trestbps", "thalach"]
print("\nContinuous columns summary:")
print(df[cont_cols].describe())