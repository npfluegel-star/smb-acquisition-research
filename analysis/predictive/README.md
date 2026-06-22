# Out-of-Sample Predictive Charge-Off Model

> **DATA-LEAK RESOLVED (2026-06-22)**: An earlier version of this analysis included `term_months` as a feature, yielding AUC = 0.963. `term_months` is NOT a clean origination-time variable — the SBA FOIA extract records the maturity date as of the snapshot, and loans modified during distress workouts (before formal charge-off) have their maturity date adjusted, making `term_months` a post-origination leaker. After removing it, the honest de-leaked GBM AUC is ~0.61. See DATA-LEAK CAVEAT in summary.md.

## Hypothesis

A gradient-boosted classifier trained on SBA 7(a) loans approved FY2000-2010 (spanning the Global Financial Crisis) achieves modest discrimination on held-out FY2011-2015 test loans (AUC ~0.60-0.65).  The model can rank loans by charge-off risk somewhat better than a naive baseline, because origination-time features (loan size, rate, sector, guarantee fraction, state, business type) carry genuine credit-risk signal — but discrimination is modest because the most informative origination features are noisy proxies for borrower quality.

The model is also expected to be **miscalibrated out-of-sample**: trained during a period when charge-off rates peaked near 17-20%, the model should **over-predict** charge-off probability in the calmer FY2011-2015 cohorts where the true rate is ~6%.  The decile calibration table should show mean_predicted >> observed across all or most deciles.

**Key question**: Does a charge-off model trained through the GFC stay calibrated in the calmer test era?

## Disconfirming Evidence Would Be

- **(D1) Well-calibrated OOS**: If mean_predicted ≈ observed_rate across deciles, the model is well-calibrated despite the macro regime shift. This would imply charge-off risk is stably predictable from origination features alone across economic regimes.
- **(D2) No discrimination**: If AUC ≈ 0.5, origination-time features carry little rank-order signal, and SBA underwriting data is not useful for loan-level credit scoring.  AUC near 0.61 — only modest lift above baseline — partially confirms this concern: origination features have limited predictive power.

## Method

**Data**: SBA 7(a) resolved loans (PIF or CHGOFF), FY2000-2015. Temporal split: train = FY2000-2010, test = FY2011-2015. No vintage overlap.

**Features** (origination-time only, no leakage):
- *Numeric*: log(approval_amt), guarantee_fraction = sba_guar_amt/approval_amt [clamped 0-1], init_rate, jobssupported
- *Categorical*: naics2 (2-digit NAICS), projectstate, businesstype, collateralind, revolverstatus, processingmethod
- **Excluded**: `term_months` — excluded as a data leak (see DATA-LEAK CAVEAT in summary.md); also excluded: chargeoffdate/amount, paidinfulldate, loanstatus/status_norm, event, t_months, t_days, lender identity (bankname).

**Models**:
1. **GBM**: `HistGradientBoostingClassifier` (sklearn, random_state=0, early_stopping=False, native categorical support, NaN-tolerant)
2. **Baseline**: train base rate as a constant prediction (AUC=0.5 by construction)
3. **Logit**: LogisticRegression on numeric features only (standardized, median-imputed), as a linear reference model

**Calibration**: 10 deciles of GBM predicted probability on test set; reports n, mean_predicted, observed_rate per decile.

**Permutation importance**: permutation_importance on a random subsample of up to 50,000 test loans (seed=42), n_repeats=5, scoring=AUC.

## Output Files

| File | Contents |
|------|----------|
| `metrics.csv` | AUC, Brier, log-loss for GBM, baseline, logit |
| `calibration.csv` | Decile calibration table (GBM, test set) |
| `feature_importance.csv` | Permutation importance (mean, std) |
| `leak_check.csv` | Charge-off rate by term_months group (standard/non-standard/missing), train and test — substantiates the data-leak finding |
| `README.md` | This file |
| `summary.md` | Findings and interpretation |

