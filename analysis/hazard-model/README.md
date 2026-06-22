# Covariate-Adjusted Discrete-Time Cloglog Hazard Model of SBA 7(a) Charge-Off

## Research Questions

1. **Does the Wisconsin charge-off advantage survive covariate adjustment?**
   Raw: WI ~8.1% charge-off rate vs ~12.7% national (~0.64 raw HR). Does this attenuate
   once we control for loan vintage, size, term, collateral, revolving status, and sector?

2. **Does the 2-digit NAICS sector effect survive vintage + loan structure controls? (Claim C1)**
   Raw data show a ~2.3x spread in charge-off rates across sectors (Health Care lowest,
   Accommodation/Real Estate highest). Are these sector effects independent of loan mix?

## Hypothesis (pre-specified)

**H1-WI**: Wisconsin's advantage partially attenuates under covariate adjustment but survives
as a statistically significant HR < 1. The state may have genuinely different underwriting
culture, lender concentration, or small-business environment that lowers charge-off risk
beyond what loan characteristics can explain.

**H2-NAICS**: The ~2.3x sector spread in raw charge-off rates largely survives vintage +
loan-structure controls, confirming that industry sector is an independent credit-risk driver.
Health Care stays near the lowest; Real Estate and Accommodation stay elevated.

## Disconfirming Results

**D1**: WI HR ~ 1.0 after adjustment (not significant). If this occurs, the WI advantage
is an artifact of loan-mix differences — smaller loans, shorter terms, different sector
composition — rather than a true geographic effect.

**D2**: All sector HRs ~ 1.0 after adjustment. If this occurs, the raw sector rate
differences were driven entirely by which vintage cohorts happened to dominate each sector,
not by industry-specific credit risk.

## Findings

**H1-WI: Wisconsin advantage SURVIVES adjustment (confirms hypothesis).**
- Adjusted HR = 0.74 [95% CI: 0.71, 0.78], z = -12.4, p < 0.001
- Attenuation from raw HR ~0.60 to adjusted 0.74 suggests some loan-mix effect,
  but a robust 26% lower hazard remains after full covariate control.

**H2-NAICS: Sector effects SURVIVE adjustment (confirms claim C1).**
- Sector HR range vs Health Care reference (HR=1.0): 1.07 to 1.94
- Raw ~2.3x spread compressed to ~1.9x but remains large and highly significant.
- Highest risk after adjustment: Wholesale Trade (42) HR=1.94, Real Estate (53) HR=1.93
- Lowest risk (near reference): Mining/Oil&Gas (21) HR=1.07 (not significant)
- Sector effects confirm C1: industry sector is an independent charge-off risk driver.

## Method

**Design**: Discrete-time cause-specific cloglog hazard model.

**Risk set**: Loans with event in {PIF, CHGOFF, CENSORED} and t_months >= 0. DROP loans
excluded (never/partly funded). Cause-specific hazard for CHGOFF: PIF and CENSORED are
treated as right-censored.

**Person-period expansion**: For each loan, K = LEAST(12, GREATEST(1, CEIL(t_months/12))).
Emit p = 1..K period rows. Outcome y = 1 only when p = K and event = 'CHGOFF'.
This caps observation at 12 annual periods (12+ years).

**Aggregation**: Person-period rows are aggregated to sufficient-statistic cells by
(p, fy_bucket, naics2, size_q, term_bucket, collateral, revolver, wi), yielding
~100k cells with exposures (count) and events (sum of y). Aggregation is done in DuckDB;
only the ~100k cells are pulled into pandas (never the full ~10.8M person-period table).

**Model**: GLM with Binomial family and cloglog link, fitted on the bivariate response
`events + I(exposures - events)`. Robust HC1 standard errors.

**Covariates**:
- `C(p)`: baseline hazard by annual period (captures loan aging shape)
- `C(fy_bucket)`: 5-year vintage buckets (1991-99, 2000-04, 2005-09, 2010-14, 2015-19, 2020+)
- `C(naics2)`: 2-digit NAICS sector (invalid/blank -> 'XX')
- `C(size_q)`: NTILE(5) of approval_amt (loan-level, before expansion)
- `C(term_bucket)`: loan term in months (<=84, 85-120, >120, unk for 0/null)
- `C(collateral)`: collateralind value (TRUE/FALSE/unk for null)
- `C(revolver)`: revolverstatus value (TRUE/FALSE)
- `wi`: 1 if projectstate='WI', else 0

**Reference levels**:
- p: 1 (first year); fy_bucket: 2010-14 (post-GFC, well-seasoned);
- naics2: 62 (Health Care — empirically lowest raw rate);
- size_q: 1 (smallest loans); term_bucket: <=84 (short term);
- collateral: FALSE; revolver: FALSE

## Outputs

| File | Description |
|------|-------------|
| `fit_hazard.py` | Reproduces all outputs deterministically from `sba_7a.parquet` |
| `hazard_ratios.csv` | One row per model term: coef, hazard_ratio, std_err, z, p_value, ci_low, ci_high |
| `model_summary.txt` | N loans/periods/events, fit stats, headline adjusted effects |
| `README.md` | This file |
| `summary.md` | Adjusted vs raw comparison, strongest objections |

## Reproducibility

Run `analysis/verify_determinism.sh` from repo root (set `SMB_DATA_DIR` and `SMB_PY`).
All outputs are generated deterministically from `sba_7a.parquet` with no random seed
dependence, no sampling.
