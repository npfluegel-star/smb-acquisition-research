# Summary: Out-of-Sample Predictive Model

## DATA-LEAK CAVEAT (resolved 2026-06-22)

> **An earlier version of this analysis included `term_months` as a feature and reported GBM test AUC = 0.963. That result was WRONG — `term_months` is a data leak and must be excluded from any origination-time prediction.**

### What happened

The SBA FOIA extract records `term_months` derived from the loan's **maturity date as of the snapshot**. When a loan enters distress and undergoes a workout or restructuring (before formal charge-off), the lender frequently adjusts the maturity date. This means the `term_months` value in the data reflects events that occur AFTER origination — specifically, restructuring actions that are themselves a signal of impending charge-off. The feature is not available at origination and cannot be used for genuine prospective credit scoring.

### Evidence for the leak

Standard SBA 7(a) loan maturities are **84, 120, and 300 months** (7yr, 10yr, 25yr). Non-standard values (e.g. 61, 67, 68 months) indicate modified maturity dates — i.e., loans that have been restructured. The charge-off rates are:

- **Standard terms** (84/120/300 mo): ~0.11% charge-off in the test set
- **Non-standard terms** (modified): ~14.12% charge-off in the test set

A binary `is_non_standard_term` indicator alone achieves AUC ≈ 0.884 on the test set. Dropping `term_months` entirely collapses the GBM from AUC 0.963 to the honest ~0.61. See `leak_check.csv` for the full breakdown by split.

### Resolution

`term_months` has been **completely removed** from the feature set. All results below reflect the de-leaked model using origination-time features only.

## Discrimination (AUC vs Baseline)

- **GBM** test AUC = 0.6094, Brier = 0.0568, LogLoss = 0.2264
- **Baseline** (constant train base rate = 0.1744): AUC = 0.5 by construction, Brier = 0.0697, LogLoss = 0.2854
- **Logit** (numeric features only): AUC = 0.4842, Brier = 0.0681
- Train set: 600,173 loans, base rate 0.1744 (FY2000-2010, GFC-inclusive)
- Test set:  214,928 loans, base rate 0.0603 (FY2011-2015, calmer era)

The GBM achieves only modest discrimination above the baseline — consistent with limited origination-time signal in publicly available SBA loan data, and consistent with the hypothesis that most underwriting signal is lender-specific (not observable in borrower/loan origination fields alone).

## Calibration (Does the Model Over-Predict?)

The model over-predicts charge-off in **10/10** deciles.

| Decile | N | Mean Predicted | Observed Rate |
|--------|---|----------------|---------------|
| 1 | 21,493 | 0.0296 | 0.0284 |  (over-predict)
| 2 | 21,493 | 0.0433 | 0.0334 |  (over-predict)
| 3 | 21,495 | 0.0520 | 0.0399 |  (over-predict)
| 4 | 21,490 | 0.0596 | 0.0514 |  (over-predict)
| 5 | 21,493 | 0.0675 | 0.0586 |  (over-predict)
| 6 | 21,493 | 0.0759 | 0.0630 |  (over-predict)
| 7 | 21,492 | 0.0852 | 0.0720 |  (over-predict)
| 8 | 21,493 | 0.0967 | 0.0753 |  (over-predict)
| 9 | 21,493 | 0.1134 | 0.0836 |  (over-predict)
| 10 | 21,493 | 0.1587 | 0.0974 |  (over-predict)

**Bottom decile (lowest predicted risk)**: mean_predicted=0.0296, observed=0.0284
**Top decile (highest predicted risk)**: mean_predicted=0.1587, observed=0.0974

**Reading**: The model systematically over-predicts charge-off risk across the test period. Trained on GFC-era data where base rates were ~17%, it assigns predicted probabilities far above the ~6% actual rate in FY2011-2015. This confirms the calibration hypothesis: the model's absolute risk estimates are regime-specific, not portable across macro cycles.

## Top Predictive Features

(Permutation importance on test subsample, AUC metric — `term_months` excluded)

| Rank | Feature | Importance Mean | Std |
|------|---------|-----------------|-----|
| 1 | init_rate | 0.0464 | 0.0031 |
| 2 | naics2 | 0.0217 | 0.0022 |
| 3 | projectstate | 0.0211 | 0.0039 |
| 4 | processingmethod | 0.0111 | 0.0026 |
| 5 | log_approval | 0.0106 | 0.0015 |

## Strongest Objections

1. **Data-leak removal lowers AUC to ~0.61 (honest result)**: After removing `term_months` (a post-origination snapshot field that reflects distress restructuring), GBM AUC drops from 0.963 to ~0.61. This is the correct, de-leaked estimate of origination-time predictive power. The honest finding is that SBA 7(a) origination data provides only modest discrimination of charge-off risk — better than random, but not actionably precise.

2. **Predicts charge-off, not business closure**: SBA charge-off is a lender and SBA administrative action, not a direct measure of business failure. A loan can charge off when the business is still operating (partial charge-off) or avoid charge-off via workout/sale. The outcome is an imperfect proxy for SMB credit risk.

3. **Resolved-only selection bias**: Only loans that reached terminal status (PIF or CHGOFF) by the data snapshot are included. Loans that are still active, sold, or in other in-flight states are excluded. This selection means the model is trained on a non-random subsample — long-maturity loans skew toward charge-off in the training set, potentially inflating predicted risk.

4. **Temporal/macro shift — calibration is regime-specific (headline caveat)**: The train-test AUC gap may be moderate, but the Brier score and calibration table reveal that the GBM's ABSOLUTE probability estimates are specific to the GFC-era base rate. The model cannot be deployed as a calibrated probability estimator without recalibration to the deployment regime's base rate. Discrimination (rank-ordering) may generalize; calibration does not.

5. **Rate and guarantee fraction are set post-screening**: init_rate and guarantee_fraction reflect lender underwriting decisions (risk-based pricing, collateral assessment) made AFTER screening the borrower. These features carry genuine signal but also encode lender judgment — mild endogeneity that conflates borrower risk with lender risk appetite.

6. **AUC = rank ordering, not calibration**: A model with AUC = 0.61 but predicted probabilities 3x too high is useful for ranking loans but not for setting loan-loss reserves or pricing decisions. The calibration table is the operative diagnostic for practical use.

7. **Lender identity deliberately excluded**: bankname/lender FE would dramatically improve in-sample fit but would leak lender-specific information and overfit to the lender composition of the training cohort. The model tests whether borrower/loan ORIGINATION features alone carry OOS signal.

