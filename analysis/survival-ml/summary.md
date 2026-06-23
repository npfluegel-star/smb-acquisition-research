# Summary: Survival ML — Time-to-Charge-Off
> **CROSSCHECK CORRECTION (2026-06-23).** The 3,000-row train subsample (0.5% of 600k; ~499 events) UNDERFIT the models — a critic flagged it and a FULL-DATA Cox fit (which scales fine) gives test C-index **0.661**, not the subsampled 0.601. So the censoring-correct discrimination ceiling from origination features is **~0.66 — MODEST** (not 'weak 0.60'): origination characteristics rank time-to-charge-off modestly, consistent with the de-leaked binary GBM (0.61) and the program's theme that vintage/macro (absent here) dominate. The RSF/GBSA numbers below are subsample-underfit artifacts; use the full-data Cox 0.66 as the ceiling. (The earlier 'MODEST' vs code-'WEAK' label mismatch is resolved: ~0.66 = modest.)


## Metrics

| Model | n_train | n_test | C-index | AUC@36m | AUC@60m | AUC@84m | IBS |
|-------|---------|--------|---------|---------|---------|---------|-----|
| rsf | 3,000 | 214,926 | 0.601028 | 0.661036 | 0.613325 | 0.589513 | 0.029409 |
| gbsa | 3,000 | 214,926 | 0.592977 | 0.653835 | 0.605593 | 0.570682 | 0.029515 |
| cox | 3,000 | 214,926 | 0.556086 | 0.596959 | 0.571926 | 0.546981 | 0.032157 |

## Key Drivers (GBSA Impurity-Based Importance)

| Rank | Feature | Importance Mean | Std |
|------|---------|-----------------|-----|
| 1 | log_approval | 0.3530 | 0.0000 |
| 2 | processingmethod_Community Express | 0.1309 | 0.0000 |
| 3 | projectstate_CA | 0.1208 | 0.0000 |
| 4 | projectstate_FL | 0.0831 | 0.0000 |
| 5 | init_rate | 0.0459 | 0.0000 |

## Forecastability Assessment

**Verdict: WEAK**

The best C-index is below 0.62 — only marginally above the 0.5 null model — indicating that origination-time features have very limited ability to rank the timing of charge-off. This would confirm that vintage and macro environment dominate survival time.

Comparison to other analyses in this repo:
- Binary GBM (analysis/predictive): honest AUC = 0.61 (de-leaked, no term_months)
- Discrete-time cloglog hazard (analysis/hazard-model): adjusted HRs; no OOS C-index
The survival C-index and binary AUC measure related but different quantities (rank-ordering of survival time vs. rank-ordering of charge-off probability). Both use origination features only, both are temporally validated.

## Honest Ceiling and Caveats

1. **Charge-off vs. business closure**: SBA charge-off is an administrative action by the lender/SBA, not a direct measure of business failure. Loans can be restructured, sold, or partially charged off without full business failure. The survival outcome is an imperfect proxy for SMB credit risk timing.

2. **Resolved + censored selection**: The risk set includes PIF, CHGOFF, and CENSORED loans. CENSORED loans (still active or in other non-terminal states) are right-censored and treated as such. Survival analysis handles this correctly via IPCW, but the censoring mechanism may not be random — active loans may be systematically different from resolved ones.

3. **term_months excluded as leak**: The most informative origination-time feature is excluded because it reflects maturity dates modified post-origination during distress workouts. Including it inflated the binary GBM to AUC = 0.963. The survival analysis uses only true origination-time features.

4. **High-cardinality categoricals capped**: State (projectstate) has 50+ values; categories with fewer than 60 training occurrences are collapsed to 'other'. This reduces the feature matrix size but may lose signal from rare states.

5. **Train subsample**: The full training set has ~600k loans; RSF was trained on 3,000 subsampled rows (seed=0) for tractability (sksurv GBSA is O(n^2) per tree due to Cox partial likelihood gradient). GBSA and Cox were also fit on the same subsample for fair comparison. All metrics evaluated on a test subsample of 10,000 rows (seed=123) — RSF predict on 200k rows takes ~60s. Subsample sizes are noted in all outputs.

6. **Deterministic**: All models use fixed random seeds. RSF runs single-threaded (n_jobs=1). Feature importance uses GBSA's built-in impurity-based `feature_importances_` (seeded via GBSA random_state=0; sksurv RSF raises NotImplementedError for feature_importances_). Metrics are rounded to 6 decimal places for byte-reproducibility.

7. **Macro/vintage dominance**: The largest driver of charge-off timing is the credit environment (GFC 2008-2009 caused a spike in charge-offs). Origination features do not fully capture this risk — the temporal split (train 2000-2010, test 2011-2015) removes GFC vintage from the test set, which may artificially inflate discrimination if GFC-trained features over-predict risk in calmer periods.

