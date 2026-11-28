# CSPC — Computer Science for Physics and Chemistry

My coursework repository for the course.
Each practical lives under `PW<n>/Lab <X>/`.

## Setup

Create and activate the environment for a given lab:

```bash
conda env create -f "PW<n>/Lab <X>/environment.yml"
conda activate cspc


PW1 — Lab A: Reproducible Foundations & Radioactive Decay Simulation
What I built:

Configured the CSPC repository environment, developed a stochastic radioactive decay simulation in Python using both loops and NumPy, and implemented unit tests.

Speed Comparison Results:

Pure-Python loop time: 2.7887 seconds

NumPy vectorised time: 0.0003 seconds

Speed-up factor: ~9176.89x faster

Test Status:

pytest -v output: 3 passed in 0.12s

Conclusion:

Using NumPy's vectorised operations significantly outperforms pure-Python loops for simulating radioactive decay, reducing execution time drastically while maintaining accurate stochastic results.



PW1 — Lab B: Automated Workflows
Results & Analysis:

The observed decay data follows an exponential decrease over time. Based on the generated figure, the experimental data points closely match the theoretical analytical law, demonstrating the expected decay behavior.

Pipeline Automation:

The Snakemake pipeline automates the generation of figure.png from decay_observed.csv using plot.py, rebuilding the visualization only when input files are modified.


PW2 — Lab A: Numerical Differentiation & Integration
Mean Acceleration Measured: -8.58 m/s²

Why Acceleration is Noisy: Differentiating data compares adjacent points, which magnifies small measurement errors; taking two derivatives amplifies this noise significantly compared to the smooth position curve. Numerical differentiation acts as a high-pass filter that magnifies small, random noise present in the position data, causing double differentiation to severely swamp the acceleration values with noise.

Integration Results: Integrating back acts as a summation process that averages and cancels out random noise, successfully recovering the original position within 1 meter.




## PW2 --- Lab B: Optimization in Chemistry

- **Part 2 (Three routes to a minimum):** Compared gradient descent, Newton's method, and SLSQP on convex and complex functions. On convex functions, all methods reached the global minimum. On complex landscapes, starting points determined whether Newton's method found a local minimum or a maximum based on $g''(x)$ sign.
- **Part 3 (Kinetics):** Fitted the first-order reaction rate constant using SLSQP optimization. Resulting $k$ value is successfully verified via `kinetics.png`.
- **Part 4 (Chemical Equilibrium):** Solved equilibrium concentration for $H_2 + I_2 \rightleftharpoons 2HI$ using both Newton and SLSQP methods, yielding consistent results. Visualized via `equilibrium.png`.
- **Part 5 (Titration Equivalence Point):** Located the steepest pH change using `np.gradient`, identifying the equivalence point (`titration.png`).



#PW 3

PW3 - Data, Distributions, Testing, and Causation

1. Overview and Datasets
- Heart Disease (heart.csv): Cleveland heart disease dataset from UCI / Kaggle (303 rows, 14 columns). Analysed continuous columns: age, chol, trestbps, thalach. Categorical columns explored: target (0 = no heart disease, 1 = heart disease) and sex.
- Chemicals and Cancer (chemicals_cancer.csv): Synthetic dataset of 1000 patients containing blood levels of benzene and cadmium, pollution_index, age, and malignancy score.

2. Session 1: Distributions and Normality (heart.csv)

Shape of the four continuous variables:
- age (Mean: 54.4, Median: 56.0): Broad distribution centred mostly between 40 and 68 with multiple smaller peaks rather than one sharp peak.
- chol (Mean: 246.7, Median: 241.0): Right-skewed distribution (Mean > Median), mostly between 180 and 300, with a noticeable right tail reaching above 400 and up to 564.
- trestbps (Mean: 131.7, Median: 130.0): Centred around 120-140 with a tail extending toward 180-200 and slight clumping at round numbers.
- thalach (Mean: 149.6, Median: 153.0): Moderately left-skewed (Mean < Median), mostly between 120 and 180, with a lower tail extending down to 71.

Normality verdicts and reasoning (Shapiro-Wilk and Q-Q plots):
- age: Borderline / roughly linear in the middle but deviates at the upper tail (Shapiro-Wilk p = 0.00607).
- chol: Not normally distributed (Shapiro-Wilk p = 5.91e-09); strong upward deviation in the upper tail due to positive skew and high outliers.
- trestbps: Not normally distributed (Shapiro-Wilk p = 1.80e-06); shows step-like rounding and upward tail deviation.
- thalach: Not strictly normally distributed (Shapiro-Wilk p = 7.00e-05); roughly straight in the centre but curves downward at both ends (negative skew).

Because thalach departs from normality in the tails, I chose the non-parametric Mann-Whitney U test as the primary comparison in Session 2 (and also checked Welch's t-test for completeness).

3. Session 2: Hypothesis Testing, Correlation, and Causation

Task 4: Maximum heart rate (thalach) by heart disease status (target)
- Method and reasoning: Two-sided Mann-Whitney U test was chosen because thalach is not strictly normally distributed.
- Group means and 95% confidence intervals:
  * Healthy (target = 0, n = 164): mean = 158.4 bpm (+/- 3.0 95% CI)
  * Heart disease (target = 1, n = 139): mean = 139.3 bpm (+/- 3.8 95% CI)
- Conclusion: Heart disease patients reach a noticeably lower maximum heart rate than healthy patients. The error-bar plot with 95% confidence intervals agrees with this conclusion because the two intervals are clearly separated.

Task 5: age vs. thalach
- Relationship: Pearson r = -0.39 and Spearman rho = -0.39.
- Interpretation: age and thalach move in opposite directions with a moderate negative correlation. Older individuals tend to reach lower maximum heart rates.

Tasks 6-7: Chemical exposure and confounding (chemicals_cancer.csv)
- Naive analysis (Task 6): Across all 1000 patients without controlling for other variables, cadmium shows a very strong positive correlation with malignancy (Pearson r = +0.8800, Spearman rho = +0.8849), while benzene shows a weaker one (Pearson r = +0.3847, Spearman rho = +0.3765). pollution_index also correlates strongly with malignancy (Pearson r = +0.8951). Taken naively, cadmium appears to be the main cause.
- Controlling for pollution_index (Task 7): Restricting patients to a narrower pollution band (40 < pollution_index < 60) holds environmental pollution roughly constant:
  * benzene correlation increases to Pearson r = +0.7016 (p = 8.078e-31) and Spearman rho = +0.7093 (p = 9.726e-32).
  * cadmium correlation drops sharply to Pearson r = +0.3157 (p = 5.569e-06) and Spearman rho = +0.2972 (p = 2.016e-05).
- Causation conclusion: benzene is the true chemical driving malignancy. cadmium only appeared strongly associated in the full dataset because both cadmium and malignancy co-vary with pollution_index (a confounding variable). Once pollution_index is held fixed, benzene's strong association emerges and cadmium's apparent effect drops substantially.

4. Bonus: Categorical Predictability (heart.csv)
- target: Proportions are 0.5413 (target = 0, n = 164) and 0.4587 (target = 1, n = 139), giving a Shannon entropy of 0.9951 bits (out of a maximum of 1.0000 bit for two classes). Because the classes are nearly balanced, guessing target has high uncertainty.
- sex: Proportions are 0.6799 (sex = 1, n = 206) and 0.3201 (sex = 0, n = 97), giving a Shannon entropy of 0.9045 bits. It is more lopsided toward 1, making it slightly easier to predict than target.
