# Frailty Hazard Summary: Lender Random Effect Decomposition

## Headline (Range Framing)

Roughly **HALF TO TWO-THIRDS** (~52–64%, depending on the small-lender pseudo-count) of the raw cross-lender charge-off spread is borrower/loan **COMPOSITION**; a genuine **exposure-weighted** adjusted lender effect of **~3.1–3.4x** P10-P90 survives.

## Variance Components Table

| Component | Value | Notes |
|-----------|-------|-------|
| sigma_lender_raw | 0.7424 | Logit SD, period-baseline adjusted only |
| sigma_lender_adjusted (pc=0.5) | 0.4448 | Logit SD, full covariate adjusted |
| sigma_lender_adjusted (pc=1.0) | 0.4588 | Sensitivity |
| sigma_lender_adjusted (pc=2.0) | 0.4818 | Sensitivity |
| var_share_explained (pc=0.5) | 0.6410 | 64.1% from composition |
| var_share_explained (pc=1.0) | 0.5931 | 59.3% sensitivity |
| var_share_explained (pc=2.0) | 0.5213 | 52.1% sensitivity |
| P10-P90 OR (raw) | 6.705 | exp(2 × 1.2816 × sigma_raw) |
| P10-P90 OR (adjusted, pc=0.5) | 3.127 | exp(2 × 1.2816 × sigma_adj) |
| P10-P90 OR (adjusted, pc=1.0) | 3.242 | Sensitivity |
| P10-P90 OR (adjusted, pc=2.0) | 3.439 | Sensitivity |
| exposure_top1pct_share | 0.6479 | Top 1% lenders' share of total exposures |

## Interpretation

The raw P10-P90 lender spread is **6.7x** in charge-off odds. After adjusting for what each lender lends on (vintage cohort, 2-digit NAICS sector, loan size quintile, term structure, collateral, and revolver status), the spread shrinks to **~3.1–3.4x** (range across pseudo-count choices). **~52–64%** of the raw between-lender variance is explained by observed borrower/loan/vintage composition.

**Verdict: majority composition, residual genuine effect.** More than half of the raw lender spread is explained by borrower/loan mix across all pseudo-count choices, but a meaningful genuine lender effect remains (sigma_adj range: 0.4818–0.4448).

## Weighting Disclosure

The decomposition is **exposure-weighted** (person-period weighted). This is the appropriate estimand for a **loan-level question**: it measures the charge-off variance a typical *loan* faces. The top 1% of lenders by exposure size hold **64.8%** of all person-period exposures, so the result is large-lender-dominated. Under equal-**lender** weighting the MOM decomposition is unstable: the many tiny lenders' large sampling variance dominates and the raw between-lender variance truncates. This itself shows the exposure-weighted result reflects where loan *volume* concentrates — a feature for a loan-level question, but disclosed.

## Honest Ceiling on Interpretation

- A lender random intercept absorbs lender-specific **borrower selection** as well as underwriting skill — it **bounds** the lender effect but does **not identify skill**.
- `bankname` is the **current assignee**, not the originating lender; loan transfers attenuate the estimated lender RE toward zero.
- The result is **exposure-weighted** and **large-lender-dominated** (top 1% hold 64.8% of exposures).
- The composition share is **sensitive to pseudo-count**: pc=0.5 → 64.1%, pc=1.0 → 59.3%, pc=2.0 → 52.1%. Use the range.
- The analysis is **cause-specific** (charge-off hazard only; PIF and CENSORED are right-censored).
- Cohort: **resolved + censored**, FY2000 onwards with t_months ≥ 0.
- Engine: **variance-components MOM fallback** (not a full GLMM); the lender RE SD is estimated by subtracting Binomial sampling noise from observed logit variance (delta-method correction). Standard errors on sigma are not reported (bootstrap would be required for uncertainty quantification).
