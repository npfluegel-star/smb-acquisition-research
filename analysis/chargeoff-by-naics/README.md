# ANALYSIS — SBA 7(a) charge-off rates by NAICS (national)

**Backlog #2 (carve-out #1).** Run: `../../.venv/bin/python analyze_chargeoff.py`
(reads `../../data/raw/foia-7a-*.csv`; writes the three CSVs here). Reproducible — no
hand-edited numbers. See dataset card `../../data/cards/sba-7a-504-foia.md`.

## Hypothesis (stated before running)

Among **resolved** SBA 7(a) loans, charge-off rates vary substantially across 2-digit NAICS
sectors, with consumer-facing/discretionary sectors (Accommodation & Food Services 72,
Retail 44–45) materially **higher** than professional/health sectors (54, 62).

## Disconfirming result (stated before running)

If, once cohort vintage is held fixed, charge-off rates are roughly **flat** across 2-digit
NAICS (a narrow band), the "industry selection drives SMB loan survival" thesis is
unsupported — itself a finding worth logging.

## Method

- **7(a) only** (504 has a different CDC/second-lien structure).
- **Resolved-only:** status normalized (`P I F` → `PIF`); `chargeoff_rate = CHGOFF / (PIF +
  CHGOFF)`. Excludes never/partly-funded, still-active, and in-flight/ambiguous statuses
  (see dataset card for the full taxonomy and why the raw codes ≠ the data dictionary).
- **Primary NAICS cut: approval cohorts FY2000–2015** — old enough to be largely matured
  (only ~5% of FY2015 loans still `CURR`) while excluding the heavily right-censored
  FY2016+ vintages.
- **Cell n always reported;** 4-digit cells with `n_resolved < 100` flagged `thin_cell`.
- **`cohort_sensitivity.csv`** spans ALL fiscal years to expose the censoring + vintage
  effects rather than hide them.

## Outputs

- `chargeoff_by_naics2.csv` — charge-off rate by 2-digit sector (FY2000–2015, resolved-only).
- `chargeoff_by_naics4.csv` — by 4-digit NAICS, with `thin_cell` flag.
- `cohort_sensitivity.csv` — by approval FY: `n_resolved, n_chgoff, n_current,
  chargeoff_rate, pct_still_current`.
- `summary.md` — narrative result + the key objections.
