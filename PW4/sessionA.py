import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.inspection import permutation_importance
from sklearn.metrics import (
    mean_squared_error,
    mean_absolute_error,
    r2_score,
    confusion_matrix,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
)

os.makedirs("plots", exist_ok=True)
os.makedirs("results", exist_ok=True)


def adjusted_r2(r2: float, n: int, p: int) -> float:
    return 1.0 - (1.0 - r2) * (n - 1) / (n - p - 1)


# A2. Clean and look
df_raw = pd.read_csv("data/concrete.csv")
print("=== A2: CLEANING & SUMMARY ===")
print("Initial shape:", df_raw.shape)
print("Duplicate rows:", int(df_raw.duplicated().sum()))
print("Missing values per column:\n", df_raw.isna().sum().to_string())

df = df_raw.drop_duplicates().reset_index(drop=True)
print("Cleaned shape:", df.shape)

feature_cols = [
    "cement", "slag", "ash", "water",
    "superplastic", "coarse_agg", "fine_agg", "age"
]
X = df[feature_cols].copy()
y = df["strength"].copy()

print("\nDescribe (cleaned df):\n", df.describe().round(3).to_string())

fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
axes[0].scatter(df["cement"], df["strength"], alpha=0.5, s=18)
axes[0].set_xlabel("cement (kg/m^3)")
axes[0].set_ylabel("strength (MPa)")
axes[0].set_title("Strength vs. Cement")

axes[1].scatter(df["age"], df["strength"], alpha=0.5, s=18)
axes[1].set_xlabel("age (days)")
axes[1].set_ylabel("strength (MPa)")
axes[1].set_title("Strength vs. Age")

plt.tight_layout()
plt.savefig("plots/a2_strength_relations.png", dpi=150)
plt.close()

# A3. Split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
print("\n=== A3: SPLIT SIZES ===")
print(f"X_train: {X_train.shape}, X_test: {X_test.shape}")
print(f"y_train: {y_train.shape}, y_test: {y_test.shape}")

# A4. Linear regression
lin = LinearRegression(fit_intercept=True)
lin.fit(X_train, y_train)

y_train_pred = lin.predict(X_train)
y_test_pred = lin.predict(X_test)

n_train, p_lin = X_train.shape
train_rmse = float(np.sqrt(mean_squared_error(y_train, y_train_pred)))
test_rmse = float(np.sqrt(mean_squared_error(y_test, y_test_pred)))
test_mae = float(mean_absolute_error(y_test, y_test_pred))
train_r2 = float(r2_score(y_train, y_train_pred))
train_adj_r2 = float(adjusted_r2(train_r2, n_train, p_lin))
test_r2 = float(r2_score(y_test, y_test_pred))

print("\n=== A4: LINEAR REGRESSION ===")
print(f"Intercept (beta_0): {lin.intercept_:.4f} MPa")
for name, coef in zip(feature_cols, lin.coef_):
    unit = "MPa / day" if name == "age" else "MPa / (kg/m^3)"
    print(f"  {name:14s}: {coef:+.6f}  [{unit}]")

a4_table = pd.DataFrame([{
    "train_RMSE_MPa": round(train_rmse, 4),
    "test_RMSE_MPa": round(test_rmse, 4),
    "test_MAE_MPa": round(test_mae, 4),
    "train_R2": round(train_r2, 4),
    "train_adj_R2": round(train_adj_r2, 4),
    "test_R2": round(test_r2, 4),
}])
print("\nA4 Metrics Table:\n", a4_table.to_string(index=False))

residuals_test = y_test - y_test_pred
fig, ax = plt.subplots(figsize=(6.5, 4.2))
ax.scatter(X_test["age"], residuals_test, alpha=0.6, s=22)
ax.axhline(0.0, linestyle="--", linewidth=1)
ax.set_xscale("log")
ax.set_xlabel("age (days, log scale)")
ax.set_ylabel("Residual: true - predicted (MPa)")
ax.set_title("Test Residuals vs. Age (Linear Regression)")
plt.tight_layout()
plt.savefig("plots/a4_residuals_vs_age.png", dpi=150)
plt.close()

# A5. Polynomial regression
poly_rows = []
for deg in [1, 2, 3, 4]:
    pipe = make_pipeline(
        PolynomialFeatures(degree=deg, include_bias=False),
        StandardScaler(),
        LinearRegression(),
    )
    pipe.fit(X_train, y_train)
    p_feat = int(pipe[0].n_output_features_)

    tr_pred = pipe.predict(X_train)
    te_pred = pipe.predict(X_test)

    tr_rmse = float(np.sqrt(mean_squared_error(y_train, tr_pred)))
    te_rmse = float(np.sqrt(mean_squared_error(y_test, te_pred)))
    tr_r2 = float(r2_score(y_train, tr_pred))
    tr_adj_r2 = float(adjusted_r2(tr_r2, n_train, p_feat))
    te_r2 = float(r2_score(y_test, te_pred))

    poly_rows.append({
        "degree": deg,
        "p_features": p_feat,
        "train_RMSE": round(tr_rmse, 4),
        "test_RMSE": round(te_rmse, 4),
        "train_R2": round(tr_r2, 4),
        "train_adj_R2": round(tr_adj_r2, 4),
        "test_R2": round(te_r2, 4),
    })

poly_df = pd.DataFrame(poly_rows)
print("\n=== A5: POLYNOMIAL REGRESSION SWEEP ===")
print(poly_df.to_string(index=False))

# A6. Classification: KNN and Decision Tree
y_class = (df["strength"] >= 40).astype(int)
print("\n=== A6: CLASSIFICATION TARGET (>= 40 MPa) ===")
print("Class proportions:\n", y_class.value_counts(normalize=True).round(4).to_string())

Xc_train, Xc_test, c_train, c_test = train_test_split(
    X, y_class, test_size=0.2, random_state=42, stratify=y_class
)

k_values = [1, 3, 5, 7, 15, 25, 51, 101]
knn_rows = []
for k in k_values:
    knn_pipe = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=k))
    knn_pipe.fit(Xc_train, c_train)
    knn_rows.append({
        "K": k,
        "train_acc": round(float(knn_pipe.score(Xc_train, c_train)), 4),
        "test_acc": round(float(knn_pipe.score(Xc_test, c_test)), 4),
    })

knn_df = pd.DataFrame(knn_rows)
print("\nKNN K-sweep (scaled):\n", knn_df.to_string(index=False))

fig, ax = plt.subplots(figsize=(6.5, 4.2))
ax.plot(knn_df["K"], knn_df["train_acc"], marker="o", label="Train accuracy")
ax.plot(knn_df["K"], knn_df["test_acc"], marker="s", label="Test accuracy")
ax.set_xscale("log")
ax.set_xticks(k_values)
ax.get_xaxis().set_major_formatter(plt.ScalarFormatter())
ax.set_xlabel("K (n_neighbors, log scale)")
ax.set_ylabel("Accuracy")
ax.set_title("KNN Accuracy vs. K (Scaled)")
ax.legend()
plt.tight_layout()
plt.savefig("plots/a6_knn_sweep.png", dpi=150)
plt.close()

chosen_k = 7
knn_scaled = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=chosen_k))
knn_scaled.fit(Xc_train, c_train)
acc_scaled = float(knn_scaled.score(Xc_test, c_test))

knn_unscaled = KNeighborsClassifier(n_neighbors=chosen_k)
knn_unscaled.fit(Xc_train, c_train)
acc_unscaled = float(knn_unscaled.score(Xc_test, c_test))
print(f"\nAt K={chosen_k}: test accuracy with scaler = {acc_scaled:.4f}, without scaler = {acc_unscaled:.4f}")

split_accs = []
for seed in [0, 1, 2, 3, 4]:
    Xtr_s, Xte_s, ytr_s, yte_s = train_test_split(
        X, y_class, test_size=0.2, random_state=seed, stratify=y_class
    )
    m_s = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=chosen_k))
    m_s.fit(Xtr_s, ytr_s)
    split_accs.append(float(m_s.score(Xte_s, yte_s)))

spread_accs = max(split_accs) - min(split_accs)
print("5-split test accuracies (seeds 0..4):", [round(a, 4) for a in split_accs])
print(f"Mean = {np.mean(split_accs):.4f}, Std = {np.std(split_accs):.4f}, Spread (max-min) = {spread_accs:.4f}")

depths = [1, 2, 3, 4, 5, 6, 8, None]
tree_rows = []
for d in depths:
    clf = DecisionTreeClassifier(criterion="entropy", max_depth=d, random_state=0)
    clf.fit(Xc_train, c_train)
    tree_rows.append({
        "max_depth": "None" if d is None else d,
        "actual_depth": int(clf.get_depth()),
        "n_leaves": int(clf.get_n_leaves()),
        "train_acc": round(float(clf.score(Xc_train, c_train)), 4),
        "test_acc": round(float(clf.score(Xc_test, c_test)), 4),
    })

tree_df = pd.DataFrame(tree_rows)
print("\nDecision Tree max_depth sweep:\n", tree_df.to_string(index=False))

fig, ax = plt.subplots(figsize=(6.5, 4.2))
x_labels = [str(d) for d in depths]
x_pos = np.arange(len(depths))
ax.plot(x_pos, tree_df["train_acc"], marker="o", label="Train accuracy")
ax.plot(x_pos, tree_df["test_acc"], marker="s", label="Test accuracy")
ax.set_xticks(x_pos)
ax.set_xticklabels(x_labels)
ax.set_xlabel("max_depth")
ax.set_ylabel("Accuracy")
ax.set_title("Decision Tree Accuracy vs. max_depth")
ax.legend()
plt.tight_layout()
plt.savefig("plots/a6_tree_sweep.png", dpi=150)
plt.close()

chosen_depth = 4
tree_model = DecisionTreeClassifier(criterion="entropy", max_depth=chosen_depth, random_state=0)
tree_model.fit(Xc_train, c_train)
print(f"\nTop 2 levels of Decision Tree (max_depth={chosen_depth}):")
print(export_text(tree_model, feature_names=feature_cols, max_depth=2))

# A7. The metrics that matter
def clf_metrics_row(model_name: str, threshold_label: str, y_true, y_pred) -> dict:
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
    return {
        "model": model_name,
        "threshold": threshold_label,
        "TP": int(tp),
        "FP": int(fp),
        "FN": int(fn),
        "TN": int(tn),
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "f1": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
    }


knn_pred = knn_scaled.predict(Xc_test)
tree_pred = tree_model.predict(Xc_test)

a7_main_df = pd.DataFrame([
    clf_metrics_row(f"KNN(K={chosen_k}, scaled)", "0.5 (default)", c_test, knn_pred),
    clf_metrics_row(f"DecisionTree(max_depth={chosen_depth})", "0.5 (default)", c_test, tree_pred),
])
print("\n=== A7: CHOSEN MODELS METRICS (THRESHOLD 0.5) ===")
print(a7_main_df.to_string(index=False))

proba_tree = tree_model.predict_proba(Xc_test)[:, 1]
thresh_rows = []
for t in [0.3, 0.5, 0.7, 0.9]:
    pred_t = (proba_tree >= t).astype(int)
    thresh_rows.append(clf_metrics_row(f"DecisionTree(max_depth={chosen_depth})", str(t), c_test, pred_t))

thresh_df = pd.DataFrame(thresh_rows)
print("\nThreshold sweep on Decision Tree:\n", thresh_df.to_string(index=False))

final_metrics_df = pd.concat([a7_main_df, thresh_df], ignore_index=True)
final_metrics_df.to_csv("results/A_metrics.csv", index=False)
print("\nSaved results/A_metrics.csv")

# A8. Feature importance
std_pipe = make_pipeline(StandardScaler(), LinearRegression())
std_pipe.fit(X_train, y_train)
std_coefs = std_pipe[-1].coef_

perm_knn = permutation_importance(
    knn_scaled, Xc_test, c_test, scoring="f1", n_repeats=20, random_state=0
)
perm_tree = permutation_importance(
    tree_model, Xc_test, c_test, scoring="f1", n_repeats=20, random_state=0
)

imp_df = pd.DataFrame({
    "feature": feature_cols,
    "raw_coef": np.round(lin.coef_, 5),
    "std_coef": np.round(std_coefs, 4),
    "tree_importance": np.round(tree_model.feature_importances_, 4),
    "perm_imp_knn_mean": np.round(perm_knn.importances_mean, 4),
    "perm_imp_tree_mean": np.round(perm_tree.importances_mean, 4),
})
print("\n=== A8: FEATURE IMPORTANCE TABLE ===")
print(imp_df.to_string(index=False))

fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.2))
axes[0].barh(imp_df["feature"], imp_df["std_coef"])
axes[0].set_title("Standardised Coef (Linear)")
axes[0].set_xlabel("MPa per 1 SD")

axes[1].barh(imp_df["feature"], imp_df["tree_importance"])
axes[1].set_title("Tree Feature Importance")
axes[1].set_xlabel("Normalized Entropy Gain")

axes[2].barh(imp_df["feature"], imp_df["perm_imp_tree_mean"])
axes[2].set_title("Permutation Importance (Tree, F1)")
axes[2].set_xlabel("Mean F1 Drop")

plt.tight_layout()
plt.savefig("plots/a8_feature_importance.png", dpi=150)
plt.close()

# Bonus: Domain features
X_log_age = X.copy()
X_log_age["age"] = np.log(X_log_age["age"])
Xtr_la, Xte_la, ytr_la, yte_la = train_test_split(X_log_age, y, test_size=0.2, random_state=42)
m_la = LinearRegression().fit(Xtr_la, ytr_la)
r2_la = float(r2_score(yte_la, m_la.predict(Xte_la)))
rmse_la = float(np.sqrt(mean_squared_error(yte_la, m_la.predict(Xte_la))))

binder = df["cement"] + df["slag"] + df["ash"]
w_b = np.where(binder > 0, df["water"] / binder, 0.0)
X_phys = X.copy()
X_phys["age"] = np.log(X_phys["age"])
X_phys["water"] = w_b
X_phys = X_phys.rename(columns={"water": "w_to_b"})

Xtr_ph, Xte_ph, ytr_ph, yte_ph = train_test_split(X_phys, y, test_size=0.2, random_state=42)
m_ph = LinearRegression().fit(Xtr_ph, ytr_ph)
r2_ph = float(r2_score(yte_ph, m_ph.predict(Xte_ph)))
rmse_ph = float(np.sqrt(mean_squared_error(yte_ph, m_ph.predict(Xte_ph))))

print("\n=== BONUS: DOMAIN FEATURES ===")
print(f"Baseline Linear (8 feats) : test_R2={test_r2:.4f}, test_RMSE={test_rmse:.4f}")
print(f"+ log(age)      (8 feats) : test_R2={r2_la:.4f}, test_RMSE={rmse_la:.4f}")
print(f"+ log(age), w/b (8 feats) : test_R2={r2_ph:.4f}, test_RMSE={rmse_ph:.4f}")
