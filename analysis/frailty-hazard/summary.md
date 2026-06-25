# Frailty Hazard Summary: Lender Random Effect Decomposition

## Variance Components Table

| Component | Value | Notes |
|-----------|-------|-------|
| sigma_lender_raw | 0.7424 | Logit SD, period-baseline adjusted only |
| sigma_lender_adjusted | 0.4448 | Logit SD, full covariate adjusted |
| var_share_explained | 0.6410 | Fraction from composition |
| P10-P90 OR (raw) | 6.705 | exp(2 × 1.2816 × sigma_raw) |
| P10-P90 OR (adjusted) | 3.127 | exp(2 × 1.2816 × sigma_adj) |

## Interpretation

The raw P10-P90 lender spread is **6.7x** in charge-off odds. After adjusting for what each lender lends on (vintage cohort, 2-digit NAICS sector, loan size quintile, term structure, collateral, and revolver status), the spread shrinks to **3.1x**. **64.1%** of the raw between-lender variance is explained by observed borrower/loan/vintage composition.

**Verdict: majority composition, residual genuine effect.** More than half of the raw lender spread is explained by borrower/loan mix, but a meaningful genuine lender effect remains (sigma_adj = 0.4448).

## Honest Ceiling on Interpretation

- A lender random intercept absorbs lender-specific **borrower selection** as well as underwriting skill — it **bounds** the lender effect but does **not identify skill**.
- `bankname` is the **current assignee**, not the originating lender; loan transfers attenuate the estimated lender RE toward zero.
- The analysis is **cause-specific** (charge-off hazard only; PIF and CENSORED are right-censored).
- Cohort: **resolved + censored**, FY2000 onwards with t_months ≥ 0.
- Engine: **variance-components MOM fallback** (not a full GLMM); the lender RE SD is estimated by subtracting Binomial sampling noise from observed logit variance (delta-method correction). Standard errors on sigma are not reported (bootstrap would be required for uncertainty quantification).
