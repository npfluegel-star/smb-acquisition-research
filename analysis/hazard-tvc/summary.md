# Summary: Time-Varying Macro Hazard (Spec E / Dynamic Hazard)

> **CROSSCHECK CORRECTION (2026-06-23) — the HR 3.83 is inflated by the GFC calendar.** The model has loan-age dummies C(p) but **no calendar-year / vintage fixed effects**, so the time-varying dHPI effect conflates within-county variation with the national GFC time path (2008-10 dominates the price-decline cells AND the charge-offs). This is the SAME collinearity the macro-mechanism analysis quantified — clean WITHIN-year cross-locality HPI absorption is ~3%, not the headline magnitude. So the dynamic local-price effect is **real but modest**; the HR 3.83 mostly re-encodes 'this period falls in the GFC'. The UR Simpson reversal confirms the calendar confound. Proper version adds calendar/vintage FE (deferred). Read the HRs below as upper bounds dominated by the national path.

## Dynamic-Hazard Result

Discrete-time cloglog hazard with **contemporaneous** local macro shocks.
For each loan-age year (person-period), the macro covariates (`dHPI_1yr`,
`dUR_1yr`) reflect the LOCAL shock in the **calendar year that period occurs**,
not the origination-year snapshot.

**House-price channel**: severe HPI decline (<-10%) HR = 3.827 (p=0.0000) vs stable-growth reference.

**Unemployment channel**: large UR spike (>+2pp) HR = 0.765 (p=0.0000) vs stable-UR reference.

## Fit Comparison vs Static Hazard

| Model | Deviance | Pseudo-R2 |
|-------|----------|-----------|
| TVC (macro bins + static) | 111387.46 | 0.6350 |
| Static (no macro bins)    | 150241.73 | 0.5077 |
| Improvement               | 38854.26 (25.86%) | 0.1273 |

Cohort / cell N: 1,684,943 loans; 10,790,827 person-periods;
143,075 charge-off events; 88,631 aggregated cells.

## Honest Ceiling

- **Macro granularity**: annual + state/county. Year-to-year variation within
  a single loan's life is coarse; sub-annual or MSA-level shocks are averaged away.
- **Person-period aggregation**: cells aggregate heterogeneous loans; fine-grained
  heterogeneity not captured.
- **Realized-shock endogeneity**: loans surviving to later periods are a selected
  sample of better credits. Contemporaneous macro association is mechanistic
  co-movement, not causal identification.
- **Cloglog discrete-time**: approximates continuous-time hazard; annual intervals
  are wide relative to the default timing process.
- **Right-censoring**: CENSORED loans contribute risk time but not events; hazard
  estimates are cause-specific for charge-off.
- **Missing macro**: ~1,144,108
  person-periods with no geo/macro match are median-imputed + flagged.
