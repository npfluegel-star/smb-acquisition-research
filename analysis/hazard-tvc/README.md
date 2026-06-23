# Hazard TVC: Time-Varying Macro Covariates

## Hypothesis

Charge-off hazard in any given person-period (loan-age year) is elevated when
the contemporaneous LOCAL macro environment is deteriorating: a negative `dHPI_1yr`
(house-price decline in the county/MSA that fiscal year) raises the discrete-time
hazard, and a positive `dUR_1yr` (unemployment spike) also raises hazard.

The key novelty vs the static hazard model: each period gets the macro shock
experienced in **that calendar year** (`approval_fy + p - 1`), not the origination-time
value.  A loan approved in 2005 gets 2005's local macro in period 1, 2006's in period 2.

## Disconfirming Scenario

**(D-TVC)** The time-varying macro adds nothing beyond static vintage/sector controls.
dHPI and dUR hazard ratios are near 1.0 or statistically insignificant, and the
deviance improvement over the static-covariate model is negligible (<1%). This would
indicate that `C(fy_bucket)` already absorbs aggregate macro timing, and that annual
state/county granularity is insufficient to detect within-loan variation in hazard.

**(D-ENDOGENEITY)** Even if the TVC macro coefficients are significant, they reflect
realized-shock endogeneity: loans that survive to later periods are a selected sample
of better credits. Contemporaneous macro co-movement is mechanistic, not causal.

## Method

- Discrete-time cause-specific cloglog hazard (Binomial GLM, HC1 robust SEs)
- Risk set: PIF + CHGOFF + CENSORED, t_months ≥ 0; K = min(12, ceil(t_months/12)) periods
- **TVC join**: `loan -> geo_crosswalk (fips5) -> macro_panel` on `(fips5, year=calendar_year)`
  - `dHPI_1yr`: 1-year % change in county/MSA HPI
  - `dUR_1yr`: 1-year pp change in state UR
  - Missing geo/macro: median-imputed + `macro_miss` flag
- Cell aggregation in DuckDB (never materializes full person-period table)
- Static-only model on the same cells for direct deviance comparison

## Key Findings

See `model_summary.txt` for full results and `hazard_tvc_ratios.csv` for all HRs.

| Metric | TVC Model | Static Model |
|--------|-----------|--------------|
| Deviance | 111387.5 | 150241.7 |
| Pseudo-R2 | 0.6350 | 0.5077 |
| Deviance improvement | 38854.3 (25.86%) | — |

## Files

- `fit_hazard_tvc.py` — analysis script
- `hazard_tvc_ratios.csv` — hazard ratios for all TVC + static covariates + fit stats
- `model_summary.txt` — interpretation and fit comparison
- `README.md` — this file
- `summary.md` — concise findings for the paper

## Data

- `data/parquet/sba_7a.parquet` — 1,684,943 loans in risk set
- `data/parquet/geo_crosswalk.parquet` — county -> fips5 mapping
- `data/parquet/macro_panel.parquet` — fips5/year panel: dHPI_1yr, dUR_1yr
