# Practical Work 4 (PW4) — Supervised and Unsupervised Machine Learning

This report presents the full workflow, tables, figures, and interpretations for **Session A** (Concrete Compressive Strength) and **Session B** (Wine Recognition dataset), automated via **Snakemake**.

---

## Session A: Concrete Compressive Strength (Supervised Learning)

### A1. Dataset and Variables
Source: UCI Machine Learning Repository (`id=165`, Yeh, 1998; 1,030 instances, 8 inputs, 1 target, no missing values). Downloaded via `fetch_concrete.py` into `data/concrete.csv`.

| Variable | Role | Unit |
| :--- | :--- | :--- |
| `cement` | Feature | `kg/m^3` |
| `slag` (Blast Furnace Slag) | Feature | `kg/m^3` |
| `ash` (Fly Ash) | Feature | `kg/m^3` |
| `water` | Feature | `kg/m^3` |
| `superplastic` (Superplasticizer) | Feature | `kg/m^3` |
| `coarse_agg` (Coarse Aggregate) | Feature | `kg/m^3` |
| `fine_agg` (Fine Aggregate) | Feature | `kg/m^3` |
| `age` | Feature | `day` |
| `strength` (Concrete compressive strength) | Target | `MPa` |

### A2 & A3. Cleaning, Scale Inspection, and Train/Test Split
* **Duplicates & missing values:** Out of 1,030 rows, **25** exact duplicate rows were found and removed (`0` missing values across all columns), leaving **1,005** unique rows.
* **Why duplicates cause leakage across a split:** If identical rows appear in both `X_train` and `X_test`, the model can memorise training examples and evaluate on near-identical test points, giving an overly optimistic estimate of generalisation error.
* **Numerical scale differences:** Aggregate masses (`coarse_agg` ~801–1,145 `kg/m^3`, `fine_agg` ~594–992.6 `kg/m^3`) and `cement` (102–540 `kg/m^3`) have much larger magnitudes than `superplastic` (0–32.2 `kg/m^3`) or `age` (1–365 `day`). Distance-based models (`KNN`) and unscaled polynomial features are strongly affected by these scale differences.
* **Relationships (`plots/a2_strength_relations.png`):** Strength generally increases with higher `cement` content and increases steeply during early curing `age` before levelling off at later ages.
* **Split (`test_size=0.2`, `random_state=42`):** `X_train` has shape `(804, 8)` and `X_test` has shape `(201, 8)`.

### A4. Linear Regression
Fitted equation (`strength` in `MPa`, ingredients in `kg/m^3`, `age` in `day`):

$$\hat{y} = -23.3893 + 0.116667\,\text{cement} + 0.098066\,\text{slag} + 0.084585\,\text{ash} - 0.131391\,\text{water} + 0.331480\,\text{superplastic} + 0.015522\,\text{coarse\_agg} + 0.020649\,\text{fine\_agg} + 0.110642\,\text{age}$$

| Train RMSE (MPa) | Test RMSE (MPa) | Test MAE (MPa) | Train $R^2$ | Train Adjusted $R^2$ | Test $R^2$ |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 10.0018 | 11.1913 | 8.8953 | 0.6099 | 0.6059 | 0.5802 |

* **Residuals vs. log(age) (`plots/a4_residuals_vs_age.png`):** Residuals show a curved/systematic pattern across curing age rather than random zero-mean scatter—strength grows nonlinearly (roughly logarithmically) with age, which a purely linear term in `age` cannot capture. A systematic residual pattern indicates model misspecification (missing nonlinear / interaction structure).

### A5. Polynomial Regression (`degree` 1 to 4)

| Degree | Features ($p$) | Train RMSE | Test RMSE | Train $R^2$ | Train Adjusted $R^2$ | Test $R^2$ |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | 8 | 10.0018 | 11.1913 | 0.6099 | 0.6059 | 0.5802 |
| 2 | 44 | 6.9892 | 8.3080 | 0.8095 | 0.7984 | 0.7686 |
| 3 | 164 | 4.3961 | 5.9515 | 0.9246 | 0.9053 | 0.8813 |
| 4 | 494 | 2.3339 | 39.4096 | 0.9788 | 0.9448 | -4.2061 |

* **Choice & overfitting at degree 4:** **Degree 3** gives the strongest test performance (`Test R^2 = 0.8813`, `Test RMSE = 5.9515 MPa`), whereas **degree 4** expands to `p = 494` features for `n = 804` training rows, causing severe overfitting (`Train R^2 = 0.9788`, `Test R^2 = -4.2061`).
* **Does Adjusted $R^2$ protect you?** No—Adjusted $R^2$ is computed on the **training** set (`0.9448` at degree 4) and only penalises feature count relative to training fit; it does not measure out-of-sample generalisation on unseen test data.

### A6. Classification (`strength >= 40 MPa`): KNN and Decision Tree
Class distribution (`y_class`): `0` (`< 40 MPa`): `0.6418`, `1` (`>= 40 MPa`): `0.3582` (stratified split).

* **KNN sweep (`plots/a6_knn_sweep.png`):** Across $K \in \{1, 3, 5, 7, 15, 25, 51, 101\}$, small $K$ overfits training data (`0.9975` at $K=1$) and large $K$ underfits (`0.7363` test accuracy at $K=101$). **$K=7$** is chosen (`train_acc = 0.8930`, `test_acc = 0.8358`).
  * **Scaled vs. unscaled at $K=7$:** With `StandardScaler`, test accuracy is `0.8358` vs. `0.8209` without scaling.
  * **5 splits (`random_state` 0..4):** `[0.8010, 0.8507, 0.8209, 0.8358, 0.8060]` — mean `0.8229`, std `0.0185`, spread (`max - min`) `0.0498`. Because split-to-split spread is ~`0.050`, small differences (~`0.015`) should be interpreted cautiously.
* **Decision Tree sweep (`plots/a6_tree_sweep.png`):** As `max_depth` increases from `1` to `None` (actual depth `11`, `80` leaves), `train_acc` rises to `0.9975` while `test_acc` reaches `0.8806` at `max_depth=None` and `0.8259` (`16` leaves) at **`max_depth=4`**.
  * Choosing `max_depth=4` trades a bit of peak test accuracy against much better interpretability and reduced overfitting compared to an unrestricted tree (`80` leaves).
  * **Root question & top levels:** The root split is `age <= 42.00`, followed by `cement <= 257.70` (for `age <= 42.00`) and `superplastic <= 0.95` / `6.45` (for `age > 42.00`). This is physically sensible because concrete hydration and strength gain depend strongly on curing time (`age`), binder/cement content, and water-reducing admixtures (`superplastic`).

### A7. Classification Metrics and Thresholds (`results/A_metrics.csv`)

| Model | Threshold | TP | FP | FN | TN | Accuracy | Precision | Recall | F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `KNN(K=7, scaled)` | `0.5` | 54 | 15 | 18 | 114 | 0.8358 | 0.7826 | 0.7500 | 0.7660 |
| `DecisionTree(max_depth=4)` | `0.5` | 58 | 21 | 14 | 108 | 0.8259 | 0.7342 | 0.8056 | 0.7682 |

Threshold sweep on `DecisionTree(max_depth=4)`:

| Threshold | TP | FP | FN | TN | Accuracy | Precision | Recall | F1 |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `0.3` | 63 | 33 | 9 | 96 | 0.7910 | 0.6562 | 0.8750 | 0.7500 |
| `0.5` | 60 | 22 | 12 | 107 | 0.8308 | 0.7317 | 0.8333 | 0.7792 |
| `0.7` | 28 | 5 | 44 | 124 | 0.7562 | 0.8485 | 0.3889 | 0.5333 |
| `0.9` | 26 | 3 | 46 | 126 | 0.7562 | 0.8966 | 0.3611 | 0.5149 |

* **Construction-site risk & threshold trade-off:** On a construction site, predicting a mix is strong when it is actually weak (or misclassifying strength grade depending on how class `1` is treated in structural safety checks) carries serious safety/structural risk; if class `1` (`>= 40 MPa`) is the required structural grade and forms are stripped or loaded based on predictions, **False Negatives (`FN`)** (missing true `>= 40 MPa` mixes, controlled by **Recall**) or **False Positives (`FP`)** (assuming `>= 40 MPa` when below `40 MPa`, controlled by **Precision**) matter depending on the operational decision. Raising the threshold (`0.7`, `0.9`) increases **Precision** (`0.8485`, `0.8966`) and lowers `FP`, but sharply lowers **Recall** (`0.3889`, `0.3611`) and increases `FN`. Threshold **`0.5`** balances precision (`0.7317`) and recall (`0.8333`) with the highest F1 (`0.7792`) and accuracy (`0.8308`).

### A8 & Bonus. Feature Importance and Domain Knowledge (`plots/a8_feature_importance.png`)

| Feature | Raw Coef | Std Coef | Tree Importance | Perm Imp (KNN) | Perm Imp (Tree) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `cement` | 0.11667 | 12.1188 | 0.2895 | 0.1646 | 0.1932 |
| `slag` | 0.09807 | 8.4373 | 0.0199 | 0.0552 | 0.0000 |
| `ash` | 0.08458 | 5.4395 | 0.0000 | 0.0159 | 0.0000 |
| `water` | -0.13139 | -2.8279 | 0.0371 | 0.0680 | 0.0098 |
| `superplastic` | 0.33148 | 1.9708 | 0.1929 | 0.0663 | 0.1706 |
| `coarse_agg` | 0.01552 | 1.1990 | 0.0080 | 0.0384 | 0.0000 |
| `fine_agg` | 0.02065 | 1.6699 | 0.0861 | 0.0808 | 0.0663 |
| `age` | 0.11064 | 6.8945 | 0.3666 | 0.1757 | 0.1338 |

* **Raw vs. standardised coefficients:** In raw units, `superplastic` appears largest (`+0.33148`) because a `1 kg/m^3` change is a relatively big shift on its narrow scale, whereas `cement` (`+0.11667`) and `age` (`+0.11064`) have wider spreads; once standardised per 1 SD, `cement` (`+12.1188`), `slag` (`+8.4373`), and `age` (`+6.8945`) dominate.
* **Agreement & physical link:** `cement`, `age`, and `superplastic` consistently rank near the top across methods, aligning with concrete engineering where curing time (`age`) and binder/water balance control strength. However, observational feature importance shows **association**, not causal guarantee (just as in PW3, observational correlations/importances do not prove causation without controlled intervention).
* **Bonus (`log(age)` and `w/b`):** Plain `LinearRegression` with 8 features improves from `Test R^2 = 0.5802` (`RMSE = 11.1913`) to **`0.8037`** (`RMSE = 7.6518`) when replacing `age` with `log(age)`, and **`0.8064`** (`RMSE = 7.6003`) when also using water-to-binder ratio `w/b`—achieving strong explanatory power with just 8 features rather than hundreds of polynomial terms.

---

## Session B: Wine Chemistry (Unsupervised Learning)

### B1 & B2. Dataset, Scale Spread, and Unscaled PCA
Source: UCI Wine dataset (`load_wine`, Forina et al.; 178 chemical analyses of Italian wines across 13 features and 3 cultivars, no missing values).
* **Scale spread:** `proline` (`min=278.0`, `max=1680.0`, `std=314.9075`, `range=1402.0`) and `magnesium` (`std=14.2825`, `range=92.0`) dominate numerical scales compared to features like `nonflavanoid_phenols` (`std=0.1245`, `range=0.53`) or `hue` (`std=0.2286`, `range=1.23`).
* **Raw PCA:** `PC1` explains **`0.9981`** of variance with `proline` loading **`0.9998`**. This is an artefact of unscaled units—`proline`'s huge variance swamps all other chemical measurements—so it should not be accepted as the true main chemical difference between wines.

### B3. Scaled PCA (`plots/b3_scree_plot.png`, `plots/b3_pca_scatter_unlabelled.png`)
After `StandardScaler` (`mean ~ 0`, `std = 1`):
* **>= 90% variance:** Requires **8** components (`cumulative_ratio` reaches `0.9202` at `PC8`; `PC7` is `0.8934`).
* **PC1–PC2 plane:** Captures **`0.5541`** of variance (`PC1 = 0.3620`, `PC2 = 0.1921`).
* **Loadings interpretation:** On `PC1`, positive loadings (`flavanoids` `0.4229`, `total_phenols` `0.3947`, `od280/od315_of_diluted_wines` `0.3762`) contrast against negative loadings (`nonflavanoid_phenols` `-0.2985`, `malic_acid` `-0.2452`, `alcalinity_of_ash` `-0.2393`). On `PC2`, `color_intensity` (`0.5300`), `alcohol` (`0.4837`), and `proline` (`0.3649`) push positively. By eye on the PC1–PC2 scatter, **3** broad groups are visible.

### B4 & B5. K-Means Clustering (`plots/b4_elbow_curve.png`, `plots/b5_pca_clusters.png`)
* **Random starts (`k=3, n_init=1`, `random_state` 0..7):** Inertia varies slightly (`1277.9285` to `1282.4635`) depending on initial centroid placement; `n_init=10` runs multiple starts and keeps the lowest-inertia solution.
* **Elbow & why not just minimise inertia:** Inertia decreases monotonically as `k` increases (reaching `0` at `k=N` with one cluster per point), so minimising inertia alone would always pick `k=178` without grouping data; **`k=3`** matches the clear elbow on the curve.
* **Clusters at `k=3` (`counts = [65, 51, 62]`):** Largest centre separations in scaled units occur in `flavanoids` (`2.193`), `od280/od315_of_diluted_wines` (`2.072`), `proline` (`1.879`), `total_phenols` (`1.865`), and `color_intensity` (`1.843`):
  * `cluster_0` (65): Moderate alcohol (`12.251`) and proline (`510.169`) with moderate phenolics/flavanoids (`2.050`).
  * `cluster_1` (51): Higher `color_intensity` (`7.235`) and `malic_acid` (`3.307`) with low `flavanoids` (`0.819`) and `od280/od315` (`1.697`).
  * `cluster_2` (62): High `proline` (`1100.226`), `alcohol` (`13.677`), `flavanoids` (`3.003`), and `od280/od315` (`3.163`).

### B6 & Bonus. Cultivar Agreement (`results/B_agreement.csv`)

| Version | `k` | Agreement |
| :--- | :---: | :---: |
| `scaled_all_features` | 3 | `0.9663` |
| `raw_unscaled` | 3 | `0.7022` |
| `scaled_pc1_pc2` | 3 | `0.9663` |

* **Why scores differ & what high agreement means:** Scaling prevents `proline` from dominating distances, boosting agreement from `0.7022` (raw) to `0.9663` (scaled), and `PC1–PC2` retains the main cultivar-separating structure (`0.9663`). Achieving `0.9663` without labels shows that the three grape cultivars have distinct, well-separated chemical profiles.
* **Bonus (Supervised `KNN(5)`, `test_size=0.25`, `random_state=42`, stratified):** Both `StandardScaler + KNN(5)` and `StandardScaler + PCA(2) + KNN(5)` achieve **`0.9333`** test accuracy. Comparing unsupervised training/full-data clustering agreement (`0.9663` on 178 wines) with supervised hold-out test accuracy (`0.9333` on a 45-sample test split) is not completely fair because they evaluate different tasks, sample sets, and label availability.

---

## B7. Snakemake Automation
* **Single command to reproduce all of PW4:** `snakemake --cores 1`
* **Dry run (`snakemake -n`):** Shows the planned execution order without running commands (`session_b`, `fetch`, `session_a`, `all`) when outputs are missing.
* **After deleting `data/` and `results/`:** Running `snakemake --cores 1` rebuilds all missing targets in dependency order.
* **Running `snakemake --cores 1` a second time:** Nothing is rerun because all outputs exist and are up to date relative to their inputs.
* **Changing a hyperparameter in `sessionA.py` (e.g., `K`):** `session_a` (and `all`) reruns because `sessionA.py` is newer than `results/A_metrics.csv`; `session_b` does not rerun, and **`fetch` does not rerun** because `data/concrete.csv` already exists and `fetch_concrete.py` / `data/concrete.csv` did not change.
