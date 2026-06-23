# Survival ML: Time-to-Charge-Off on SBA 7(a) Loans

## Hypothesis

Random Survival Forest and Gradient-Boosted Survival Analysis trained on origination-time features (FY2000-2010, subsampled for tractability) will achieve **modest** discrimination on held-out FY2011-2015 test loans — Harrell's C-index approximately 0.62-0.70. Origination features carry real signal about the timing of charge-off (loan size, rate, guarantee fraction, sector), but discrimination is modest because macro and vintage conditions dominate survival time: *when* a loan charges off depends heavily on credit environment, not just borrower quality at origination.

## Disconfirming Evidence Would Be

- **(D1) High C-index (>0.75)**: If origination features alone rank survival time with C-index > 0.75, time-to-charge-off would be strongly predictable from origination data — more so than the binary GBM AUC = 0.61 suggests. This is the **expected-disconfirm**: the hypothesis predicts C-index < 0.70 from origination features.
- **(D2) Near-zero importance for rate/guarantee**: If init_rate and guarantee_fraction have near-zero permutation importance, the result would suggest lender pricing/structuring decisions do not rank survival time, and the model would effectively just be capturing cross-sectional sector/state variation.

## Method

**Risk set**: `status_norm IN ('PIF','CHGOFF','CENSORED')`, FY2000-2015. PIF and CENSORED are right-censored for the charge-off hazard.

**Target**: `y = Surv.from_arrays(event=(event=='CHGOFF'), time=t_months)`

**Features** (origination-time only):
- *Numeric*: log(approval_amt), guarantee_fraction clamped [0,1], init_rate, jobssupported (int)
- *Categorical (one-hot)*: naics2, projectstate, businesstype, collateralind, revolverstatus, processingmethod (categories with <60 training occurrences collapsed)
- **Excluded**: `term_months` — DATA LEAK (see analysis/predictive/summary.md)

**Temporal split**: train = FY2000-2010 (subsampled to 3,000, seed=0), test = FY2011-2015 (n=214,926; metrics on subsample of 10,000, seed=123)

**Models**:
1. **RSF**: `RandomSurvivalForest` (n_estimators=25, max_depth=5, min_samples_leaf=50, n_jobs=1 for determinism)
2. **GBSA**: `GradientBoostingSurvivalAnalysis` (n_estimators=25, lr=0.1)
3. **Cox**: `CoxPHSurvivalAnalysis` (ridge alpha=0.1, efron ties)

**Evaluation**: Harrell's C-index, time-dependent AUC at 36/60/84 months (cumulative/dynamic, IPCW), integrated Brier score over [6, 84] months.

**Feature importance**: GBSA built-in impurity-based importance (`feature_importances_`, sums to 1.0, seeded via random_state=0). Deterministic. `term_months` confirmed absent. Note: sksurv RSF does not implement `feature_importances_`; GBSA's is used as the impurity-based importance proxy.

## Output Files

| File | Contents |
|------|----------|
| `survival_ml_metrics.csv` | C-index, time-dep AUC at 36/60/84m, IBS per model |
| `feature_importance.csv` | RSF impurity-based feature importance (mean/std) |
| `model_summary.txt` | C-index table, top features, forecastability verdict |
| `README.md` | This file |
| `summary.md` | Metrics, drivers, caveats, honest ceiling |

## Key Results

| Model | C-index (test) | AUC@36m | AUC@60m | AUC@84m | IBS |
|-------|----------------|---------|---------|---------|-----|
| rsf | 0.601028 | 0.661036 | 0.613325 | 0.589513 | 0.029409 |
| gbsa | 0.592977 | 0.653835 | 0.605593 | 0.570682 | 0.029515 |
| cox | 0.556086 | 0.596959 | 0.571926 | 0.546981 | 0.032157 |

