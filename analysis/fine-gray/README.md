# Fine-Gray Subdistribution Hazard Model of SBA 7(a) Charge-Off

## Hypothesis (pre-specified)

Subdistribution sector and structural effects broadly track the cause-specific
hazard but **attenuate or shift** because covariates that accelerate payoff (PIF)
directly lower the charge-off cumulative incidence function (CIF).

- **H-FG1**: Sectors with fast payoff will show *larger* attenuation in sHR
  vs cause-specific HR than sectors that charge off quickly.
- **H-FG2**: The crisis cohort (2005-09) retains a large subdistribution HR >= 1.3
  because GFC-era charge-off was a genuine increase in LIFETIME probability.

## Disconfirming Results (would indicate a problem)

- **D1 (no distinction)**: sHR identical to cause-specific HR for all covariates
  -- would indicate IPCW reweighting has no effect (unlikely: ~55% PIF rate).
- **D2 (implementation bug)**: sHR wildly different (> 3x) from cause-specific
  for most terms -- would indicate a bug in IPCW construction or GLM weighting.

## Method

**Discrete-time Fine-Gray via IPCW-weighted cloglog GLM**
(the person-period equivalent of Fine-Gray 1999).

### Fine-Gray Subdistribution Risk Set

| Event | Period range | y | Weight |
|-------|-------------|---|--------|
| CHGOFF | 1..K | 1 at period K | 1.0 |
| PIF (competing) | 1..12 (extended) | 0 always | 1.0 for p<=K_pif; G(K_pif)/G(p) for p>K_pif |
| CENSORED | 1..K (removed) | 0 always | 1.0 |

G(t) = Kaplan-Meier estimate of the censoring survival function,
estimated by reverse KM (treating CENSORED as the event).
Each PIF loan uses its OWN K_pif in the numerator G(K_pif) (Fine-Gray 1999, eq. 3).

### Aggregation

Person-period rows are aggregated to weighted cells by
(p, naics2, fy_bucket, term_bucket, collateral, revolver, crisis),
computing SUM(ipcw) as weighted exposures and SUM(y*ipcw) as weighted events.
Full expansion done in numpy (vectorized); aggregation in DuckDB in-memory.

### Model

GLM Binomial / CLogLog, bivariate response
`w_events + I(w_exposures - w_events)`, HC1 robust SEs.

**Covariates**: `C(p)`, `C(naics2)`, `log_approval`, `C(term_bucket)`,
`C(collateral)`, `C(revolver)`, `crisis` (1 if fy 2005-2009).

## Outputs

| File | Description |
|------|-------------|
| `fit_fine_gray.py` | Reproducible implementation |
| `fine_gray_coefs.csv` | sHR per covariate: se/z/p/CI + cause-specific HR |
| `model_summary.txt` | Narrative interpretation |
| `README.md` | This file |
| `summary.md` | sHR table + cause-specific comparison |

## Reproducibility

Run `analysis/verify_determinism.sh` from repo root.
All outputs are deterministic from `sba_7a.parquet`: no random seeds,
no sampling, stable ORDER BY throughout.
