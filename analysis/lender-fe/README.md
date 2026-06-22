# Lender Fixed-Effects Robustness: WI and Sector Effects

## Hypothesis

The Wisconsin charge-off advantage (HR ~0.74, coef ~-0.039 pp) and the NAICS2 sector spread survive two
lender-robustness checks applied to the loan-level resolved cohort:

1. **Clustered SEs (M1):** Standard errors clustered by lender inflate modestly, but WI remains
   negative and significant (p < 0.05), and most sectors remain jointly significant.

2. **Lender FE (M2):** Absorbing lender fixed effects removes the cross-lender variation, so WI and
   sector effects are identified *within* multi-state lenders.  If WI and sector persist with p < 0.05,
   the effects have a genuine within-lender component (borrower- or market-level), not purely a
   lender-portfolio composition artefact.

## Disconfirming

- **(D1-WI)** WI coefficient -> ~0 or insignificant under lender FE (M2) => the Wisconsin advantage is
  a lender-composition effect: WI-focused lenders happened to be lower-risk originators.  The geographic
  advantage disappears once we control for *which* lender issued the loan.

- **(D2-SECTOR)** Sector coefficients -> ~0 under lender FE => sector clustering is a lender-selection
  effect (specialist lenders in safe sectors are better underwriters), not an industry-specific credit
  risk phenomenon.

## Method

**Sample:** Resolved SBA 7(a) loans (status_norm IN ('PIF','CHGOFF')), FY 2000-2015 approval cohorts,
valid 2-digit NAICS, non-null/non-blank bankname.  N = 800,080 loans, 3,925 lenders.

**Outcome:** `chgoff` = 1 if CHGOFF, else 0 (linear probability model).

**Covariates:**
- `wi` = 1 if projectstate = 'WI'
- `C(naics2)` = 2-digit NAICS sector dummies (ref = '62' Health Care)
- `log_approval` = ln(approval_amt)
- `C(term_bucket)` in {<=84, 85-120, >120, unk} (ref = '<=84')
- `C(collateral)` = collateralind coerced to string (null -> 'unk')
- `C(revolver)` = revolverstatus coerced to string (null -> 'unk')

**Fixed effects:**
- M1: vintage year (`fy`) FE only; SEs clustered by `lender` (bankname)
- M2: vintage year + `lender` FE; SEs clustered by `lender`

**Estimator:** OLS linear probability model via `pyfixest.feols`.
SEs: CRV1 (one-way cluster-robust) clustered by bankname.
Singletons dropped from M2 (pyfixest default).

**WI identification in M2:** Under lender FE, the WI coefficient is identified only from loans at
multi-state lenders (lenders with loans in both WI and at least one other state): 17,992 of 19,810
WI loans (90.8%).

**Outputs:**
- `coefficients.csv` — model, term, coef, std_err, t, p_value, ci_low, ci_high for M1 and M2
- `model_summary.txt` — headline results
- `fit_lender_fe.py` — deterministic script (byte-for-byte reproducible)
