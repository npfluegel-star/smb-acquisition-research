# ANALYSIS (Phase 1) — SBA 7(a) loan survival: KM + competing risks

Run: `../../.venv/bin/python km_competing_risks.py` (reads `../../data/parquet/sba_7a.parquet`;
regenerate parquet via `../_ingest/to_parquet.py`). Deterministic CSV outputs reproduce
byte-for-byte. Method spec: `../../docs/METHODS.md`. The first analysis to use the **true event
dates** and treat still-open loans as **right-censored** rather than dropping them.

## Hypothesis (before running)
(a) Charge-off incidence accumulates in loan-years ~2–6 then plateaus by ~year 8;
(b) for mature cohorts (FY2000–2015) the censoring-correct lifetime charge-off incidence is
close to the resolved-only 14.4% (validates the earlier method);
(c) the sector ordering (Health Care low; Retail/Real Estate high) survives censoring correction.

## Disconfirming result
CIF rises ~linearly with no plateau; OR mature-cohort CIF diverges sharply from 14.4%; OR the
sector ordering scrambles under censoring correction.

## Method
Risk set = PIF/CHGOFF + CENSORED (drop never/partly funded). Duration = `t_months` (integer).
Competing risks CHGOFF vs PIF; nonparametric cause-specific cumulative incidence
(Aalen-Johansen) computed deterministically in numpy and **cross-checked against
`lifelines.AalenJohansenFitter`** (sector 62: manual 0.0758 = lifelines 0.0758).

## Outputs
- `time_to_event_summary.csv` — months to event (p25/median/p75) for CHGOFF and PIF.
- `cif_chargeoff_by_cohort.csv` — charge-off CIF at 5/10yr + final, by approval-cohort group.
- `cif_chargeoff_by_naics2.csv` — charge-off CIF at 5/10yr by 2-digit NAICS (FY2000–2015).
- `cif_chargeoff_by_sector.png` — CIF curves for Health Care / Prof / Accommodation / Retail / Real Estate.
- `summary.md` — narrative + objections.
