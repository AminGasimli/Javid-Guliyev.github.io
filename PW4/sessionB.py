import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.datasets import load_wine
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline

os.makedirs("plots", exist_ok=True)
os.makedirs("results", exist_ok=True)


# ==========================================
# B1. Load and hide the labels
# ==========================================
wine = load_wine(as_frame=True)
X = wine.data.copy()
cultivar = wine.target.copy()

print("=== B1: WINE DATASET DESCRIPTION ===")
print(wine.DESCR)

print("\n=== B1: FEATURE SUMMARY (X.describe()) ===")
desc = X.describe().T[["min", "max", "mean", "std"]]
desc["range"] = desc["max"] - desc["min"]
print(desc.round(4).to_string())


# ==========================================
# B2. PCA on the raw data
# ==========================================
pca_raw = PCA()
pca_raw.fit(X)

pc1_ratio_raw = float(pca_raw.explained_variance_ratio_[0])
pc1_loadings_raw = pd.Series(pca_raw.components_[0], index=X.columns).sort_values(
    key=np.abs, ascending=False
)

print("\n=== B2: PCA ON RAW DATA ===")
print(f"PC1 explained variance ratio (raw): {pc1_ratio_raw:.4f}")
print("\nPC1 loadings (sorted by |loading|):")
print(pc1_loadings_raw.round(4).to_string())


# ==========================================
# B3. Scale, then PCA again
# ==========================================
scaler = StandardScaler()
Z = scaler.fit_transform(X)

print("\n=== B3: SCALED DATA CHECK ===")
print("Z column means (max abs):", np.max(np.abs(Z.mean(axis=0))))
print("Z column stds  (min/max):", Z.std(axis=0).min().round(4), Z.std(axis=0).max().round(4))

pca_scaled = PCA()
scores_scaled = pca_scaled.fit_transform(Z)

evr = pca_scaled.explained_variance_ratio_
cum_evr = np.cumsum(evr)

b3_var_df = pd.DataFrame({
    "PC": [f"PC{i+1}" for i in range(len(evr))],
    "explained_variance_ratio": np.round(evr, 4),
    "cumulative_ratio": np.round(cum_evr, 4),
})
print("\n=== B3: SCALED PCA VARIANCE TABLE ===")
print(b3_var_df.to_string(index=False))

n_comp_90 = int(np.searchsorted(cum_evr, 0.90) + 1)
pc12_var = float(cum_evr[1])
print(f"\nComponents needed for >=90% variance: {n_comp_90}")
print(f"Variance kept in PC1-PC2 plane: {pc12_var:.4f}")

loadings_12 = pd.DataFrame({
    "PC1_loading": pca_scaled.components_[0],
    "PC2_loading": pca_scaled.components_[1],
}, index=X.columns).sort_values("PC1_loading", ascending=False)
print("\nPC1 & PC2 loadings (sorted by PC1_loading):")
print(loadings_12.round(4).to_string())

# Scree plot
fig, ax = plt.subplots(figsize=(7.5, 4.4))
x_idx = np.arange(1, len(evr) + 1)
ax.bar(x_idx, evr, alpha=0.75, label="Individual EVR")
ax.plot(x_idx, cum_evr, marker="o", label="Cumulative EVR")
ax.axhline(0.90, linestyle="--", linewidth=1.2, label="90% threshold")
ax.set_xticks(x_idx)
ax.set_xticklabels([f"PC{i}" for i in x_idx], rotation=45)
ax.set_xlabel("Principal Component")
ax.set_ylabel("Explained Variance Ratio")
ax.set_title("Scree Plot (Scaled Wine Data)")
ax.legend()
plt.tight_layout()
plt.savefig("plots/b3_scree_plot.png", dpi=150)
plt.close()

# Unlabelled scatter on PC1-PC2
fig, ax = plt.subplots(figsize=(6.5, 4.5))
ax.scatter(scores_scaled[:, 0], scores_scaled[:, 1], alpha=0.7, s=24)
ax.set_xlabel(f"PC1 ({evr[0]*100:.1f}% var)")
ax.set_ylabel(f"PC2 ({evr[1]*100:.1f}% var)")
ax.set_title("Wine Samples on PC1-PC2 Plane (Unlabelled)")
plt.tight_layout()
plt.savefig("plots/b3_pca_scatter_unlabelled.png", dpi=150)
plt.close()


# ==========================================
# B4. K-Means
# ==========================================
print("\n=== B4(a): K=3, n_init=1 ACROSS random_state 0..7 ===")
for rs in range(8):
    km_single = KMeans(n_clusters=3, init="k-means++", n_init=1, max_iter=300, random_state=rs)
    km_single.fit(Z)
    print(f"  random_state={rs}: inertia={km_single.inertia_:.4f}, n_iter={km_single.n_iter_}")

inertias_k = []
k_range = list(range(1, 11))
for k in k_range:
    km_k = KMeans(n_clusters=k, init="k-means++", n_init=10, max_iter=300, random_state=0)
    km_k.fit(Z)
    inertias_k.append(float(km_k.inertia_))

print("\n=== B4(b): INERTIA FOR k=1..10 (n_init=10, random_state=0) ===")
for k, ine in zip(k_range, inertias_k):
    print(f"  k={k:2d}: inertia={ine:.4f}")

fig, ax = plt.subplots(figsize=(6.8, 4.2))
ax.plot(k_range, inertias_k, marker="o")
ax.set_xticks(k_range)
ax.set_xlabel("Number of clusters (k)")
ax.set_ylabel("Inertia")
ax.set_title("K-Means Elbow Curve (Scaled Wine Data)")
plt.tight_layout()
plt.savefig("plots/b4_elbow_curve.png", dpi=150)
plt.close()


# ==========================================
# B5. What are the clusters?
# ==========================================
chosen_k = 3
km = KMeans(n_clusters=chosen_k, init="k-means++", n_init=10, max_iter=300, random_state=0)
km.fit(Z)

print("\n=== B5: CLUSTER SIZES & CENTRES (ORIGINAL UNITS) ===")
print("Cluster counts (np.bincount):", np.bincount(km.labels_))

centers_orig = pd.DataFrame(
    scaler.inverse_transform(km.cluster_centers_),
    columns=X.columns,
    index=[f"cluster_{i}" for i in range(chosen_k)],
)
print("\nCluster centres in original units:\n", centers_orig.round(3).to_string())

# Features with largest spread across cluster centres (z-space)
z_centers_spread = pd.Series(
    km.cluster_centers_.max(axis=0) - km.cluster_centers_.min(axis=0),
    index=X.columns,
).sort_values(ascending=False)
print("\nLargest cluster centre spread (in scaled units):\n", z_centers_spread.round(3).to_string())

fig, ax = plt.subplots(figsize=(6.8, 4.6))
sc = ax.scatter(scores_scaled[:, 0], scores_scaled[:, 1], c=km.labels_, alpha=0.8, s=26)
ax.set_xlabel(f"PC1 ({evr[0]*100:.1f}% var)")
ax.set_ylabel(f"PC2 ({evr[1]*100:.1f}% var)")
ax.set_title("Wine Samples on PC1-PC2 Coloured by K-Means Cluster (k=3)")
plt.colorbar(sc, ax=ax, label="Cluster")
plt.tight_layout()
plt.savefig("plots/b5_pca_clusters.png", dpi=150)
plt.close()


# ==========================================
# B6. The reveal (compare with cultivar)
# ==========================================
def agreement_score(y_true, labels) -> tuple[float, pd.DataFrame]:
    ct = pd.crosstab(y_true, labels)
    score = float(ct.max(axis=0).sum() / len(y_true))
    return score, ct


# (i) Scaled data
agr_scaled, ct_scaled = agreement_score(cultivar, km.labels_)

# (ii) Raw unscaled data
km_raw = KMeans(n_clusters=3, init="k-means++", n_init=10, max_iter=300, random_state=0)
km_raw.fit(X)
agr_raw, ct_raw = agreement_score(cultivar, km_raw.labels_)

# (iii) First two PCs of scaled data only
Z_pc12 = scores_scaled[:, :2]
km_pc12 = KMeans(n_clusters=3, init="k-means++", n_init=10, max_iter=300, random_state=0)
km_pc12.fit(Z_pc12)
agr_pc12, ct_pc12 = agreement_score(cultivar, km_pc12.labels_)

print("\n=== B6: CROSSTABS & AGREEMENT ===")
print("Crosstab (i) Scaled data:\n", ct_scaled.to_string())
print("\nCrosstab (ii) Raw unscaled data:\n", ct_raw.to_string())
print("\nCrosstab (iii) Scaled PC1-PC2 only:\n", ct_pc12.to_string())

agreement_df = pd.DataFrame([
    {"version": "scaled_all_features", "k": 3, "agreement": round(agr_scaled, 4)},
    {"version": "raw_unscaled", "k": 3, "agreement": round(agr_raw, 4)},
    {"version": "scaled_pc1_pc2", "k": 3, "agreement": round(agr_pc12, 4)},
])
print("\nAgreement Table:\n", agreement_df.to_string(index=False))
agreement_df.to_csv("results/B_agreement.csv", index=False)
print("Saved results/B_agreement.csv")


# ==========================================
# Bonus: Supervised KNN with labels
# ==========================================
Xw_train, Xw_test, cw_train, cw_test = train_test_split(
    X, cultivar, test_size=0.25, random_state=42, stratify=cultivar
)

knn_all_feats = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=5))
knn_all_feats.fit(Xw_train, cw_train)
acc_all = float(knn_all_feats.score(Xw_test, cw_test))

knn_pca2_feats = make_pipeline(
    StandardScaler(), PCA(n_components=2), KNeighborsClassifier(n_neighbors=5)
)
knn_pca2_feats.fit(Xw_train, cw_train)
acc_pca2 = float(knn_pca2_feats.score(Xw_test, cw_test))

print("\n=== BONUS: SUPERVISED KNN ON WINE ===")
print(f"Scaled + KNN(5) test accuracy     : {acc_all:.4f}")
print(f"Scaled + PCA(2) + KNN(5) test acc : {acc_pca2:.4f}")
