# Macro-Variance Decomposition: Mechanism for 'Vintage Dominates'

## Hypothesis

**`analysis/vintage-vs-industry`** established that approval-year vintage fixed
effects explain ~12x as much loan-level charge-off variance as 2-digit NAICS
sector (eta^2: 0.069 vs 0.006). This analysis asks: **why?**

If 'vintage dominates' reflects a measurable macro transmission mechanism —
local house-price shocks, state unemployment, and state GDP co-varying with
charge-off across cohorts — then measured macro covariates should account for
a **substantial share** (>40%) of the variance that raw vintage FEs explain.

**Confirmation:** (R2(M3) - R2(M1)) / (R2(M2) - R2(M1)) >= 0.40

## Disconfirming Evidence

**DISCONFIRM** = measured macro explains **little** (<40%) of the vintage-FE variance.

This would indicate that the vintage effect is carrying a large **non-macro**
component: SBA policy shifts across program years, national (not local) credit-
condition cycles, cohort-level borrower-quality selection driven by regulatory
changes, secular trends in guarantee utilization, or crisis dynamics not captured
by county/MSA HPI + state UR + state GDP.

Importantly, the three macro covariates are only a **subset** of what approval-year
FEs absorb. Even a correctly-specified macro model will show a residual vintage
component (R2(M4) - R2(M3) > 0), because vintage FEs also absorb:
- National credit-condition cycles (federal funds rate, credit spreads)
- SBA policy changes (guarantee percentages, fee structures, eligibility rules)
- Secular trends in lender underwriting standards and borrower quality

## Method

Linear probability model (OLS) via **pyfixest**. Four nested models on the
**identical sample** (dHPI_3yr + gdp_state non-null, FY2000-2015):

| Model | Formula | Description |
|-------|---------|-------------|
| M1 | `chgoff ~ controls + C(naics2)` | Baseline |
| M2 | `M1 + C(fy)` | + vintage FE (ceiling) |
| M3 | `M1 + macro + C(naics2):macro` | + measured macro, no FE |
| M4 | `M3 + C(fy)` | + residual vintage FE |

Controls: `log_approval + C(term_bucket) + C(collateral) + C(revolver) + C(naics2)`

Macro covariates: `dHPI_3yr` (county/MSA 3-yr forward HPI change),
`dUR_3yr` (state 3-yr forward UR change), `gdp_state` (state GDP level),
plus sector interactions `C(naics2):dHPI_3yr` and `C(naics2):dUR_3yr`.

**R^2**: overall OLS R^2 (1 - SS_res/SS_tot, using pyfixest fitted values
including FE contributions for M2 and M4). Deterministic — rounded to 8dp.

## Data

- SBA 7(a) resolved loans, FY2000-2015, valid 2-digit NAICS
- Geo: `geo_crosswalk.parquet` (projectstate x projectcounty -> fips5)
- Macro: `macro_panel.parquet` (fips5, year -> dHPI_3yr, dUR_3yr, ur_state, gdp_state)
- Same join pattern as `analysis/macro-mechanism/fit_macro_mechanism.py`

## Outputs

- `variance_decomp.csv` — R^2 ladder (M1-M4)
- `macro_vs_vintageFE.csv` — headline ratio: macro share of vintage variance
- `model_summary.txt` — ladder + ratio + verdict
- `summary.md` — narrative with caveats
