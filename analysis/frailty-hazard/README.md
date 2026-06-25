# Frailty / Shared-Lender-Effect Hazard Analysis

## Hypothesis

The ~10x raw cross-lender charge-off spread observed in `analysis/lenders` is **partly genuine lender heterogeneity** (underwriting skill, portfolio strategy, pricing discipline) and **partly borrower/loan/geography composition** (which businesses a lender serves and what it lends on). After adjusting for vintage cohort, NAICS2 sector, loan size, term, collateral, and revolver status, a **meaningful lender random effect survives but shrinks materially**.

## Disconfirming Conditions

- **(D1) Adjusted sigma ≈ 0**: The covariate-adjusted lender random effect is near zero — the entire observed spread is explained by composition; genuine underwriting quality differences are negligible.
- **(D2) Adjusted sigma ≈ raw sigma**: Covariates explain almost nothing of the raw lender spread — the observed 10x is entirely genuine skill/strategy, not composition.

## Engine

**Variance-Components / Empirical-Bayes MOM Fallback** (documented fallback per brief). `BinomialBayesMixedGLM` was evaluated but is infeasible: it requires individual 0/1 observations, and the ~10.8M person-period expansion × 5,339 lenders × full covariate set makes the VB solver take hours and produce non-deterministic results.

The MOM approach:
1. Fits two fixed-effects logit GLMs on aggregated cells (no lender)
2. Computes per-lender observed vs expected charge-off rates
3. Estimates between-lender logit variance by subtracting Binomial sampling noise (delta-method correction)

## Headline (Range Framing)

Roughly **HALF TO TWO-THIRDS** (~52–64%, depending on the small-lender pseudo-count) of the raw cross-lender charge-off spread is borrower/loan **COMPOSITION**; a genuine exposure-weighted adjusted lender effect of **~3.1–3.4x** P10-P90 survives.

## Key Results

| Metric | Value |
|--------|-------|
| sigma_lender (raw) | 0.7424 |
| sigma_lender (adjusted, pc=0.5) | 0.4448 |
| Variance explained by composition (pc=0.5) | 64.1% |
| Variance explained by composition (pc=1.0) | 59.3% |
| Variance explained by composition (pc=2.0) | 52.1% |
| P10-P90 OR (raw) | 6.71x |
| P10-P90 OR (adjusted, pc=0.5) | 3.13x |
| P10-P90 OR (adjusted, pc=1.0) | 3.24x |
| P10-P90 OR (adjusted, pc=2.0) | 3.44x |
| Top-1%-lender exposure share | 64.8% |

## Outputs

- `frailty_variance.csv` — variance components table
- `model_summary.txt` — full model details and interpretation
- `summary.md` — plain-language summary

## Honest Caveats

- `bankname` is the **current loan assignee**, not necessarily the originating lender. Transfer noise attenuates the lender RE toward zero.
- The lender random intercept absorbs both **underwriting skill** AND **borrower selection** (which businesses a lender serves). It bounds the lender effect but does not identify skill.
- The decomposition is **exposure-weighted** (person-period weighted) — the right estimand for a loan-level question, but dominated by the largest lenders: the top 1% of lenders hold **64.8%** of total exposures. Under equal-lender weighting the MOM decomposition is unstable (small-lender sampling noise dominates).
- The composition share is **sensitive to the Haldane-Anscombe pseudo-count**: pc=0.5 → 64.1%, pc=1.0 → 59.3%, pc=2.0 → 52.1%. Use the range, not a single point.
- Cause-specific: charge-off only (PIF and CENSORED are right-censored).
- Resolved and censored cohort: FY2000 onwards, t_months ≥ 0.
