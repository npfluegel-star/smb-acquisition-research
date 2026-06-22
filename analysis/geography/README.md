# ANALYSIS (Phase 3 setup) — SBA 7(a) charge-off base rates by geography

Run: `../../.venv/bin/python analyze_geography.py` (reads `../../data/parquet/sba_7a.parquet`;
regenerate parquet via `../_ingest/to_parquet.py`). Deterministic CSV outputs reproduce
byte-for-byte. Method spec: `../../docs/METHODS.md`.

## Hypothesis (before running)

Wisconsin (WI) will have a charge-off rate near the national average for mature cohorts
(FY2000-2015). Rural/low-urbanization states will show modestly **higher** charge-off rates
than high-urbanization states, reflecting thinner secondary markets and fewer diversified
local lenders.

## Disconfirming result

WI charge-off rate (CIF 10yr = 8.1%) is **materially below** the national average (12.6%
across all states with valid projectstate), making it a favorable benchmark. The
rural-proxy group has **lower** charge-off rates than the urban-proxy group (7.2% vs 12.9%
10yr CIF) — the opposite of the hypothesis, likely reflecting a composition effect (rural
states skew toward Agriculture/Construction, which are lower-risk NAICS sectors in this data).

## Method

- Risk set = PIF/CHGOFF + CENSORED (drop never/partly funded, i.e., CANCLD/COMMIT);
  FY2000–2015; t_months >= 0; exclude rows with null or blank projectstate.
- `resolved_only_chargeoff_rate` = CHGOFF / (CHGOFF + PIF) within each state's resolved loans.
- `cif_chgoff_5yr` / `cif_chgoff_10yr` = Aalen-Johansen cumulative incidence at month 60 / 120,
  same deterministic numpy estimator as `analysis/survival/km_competing_risks.py`:
  n(m) = #{t >= m}; h(m) = (d_chg + d_pif) / n; S(m) = prod(1 - h); CIF(m) = sum S(m-1) * d_chg / n.
- `thin_cell = 1` for states with n_atrisk < 100 (results unreliable; GU, AS, etc.).
- **Metro proxy (provisional):** No CBSA crosswalk is available in this repo. A hardcoded set of
  predominantly-rural state codes is used as a coarse proxy (WY, MT, ND, SD, VT, AK, ME, WV, MS,
  AR). All conclusions about "metro vs nonmetro" are provisional; a Phase-5 CBSA/Census join will
  replace this with loan-level census-tract metro status. See `summary.md` for caveats.

## Outputs

- `state_base_rates.csv` — one row per state: state, n_atrisk, n_chgoff,
  resolved_only_chargeoff_rate, cif_chgoff_5yr, cif_chgoff_10yr, thin_cell. Sorted by state
  (alphabetical, deterministic). Wisconsin (WI) is row index ~53 in the 59-state list.
- `metro_vs_nonmetro.csv` — two-row cut: low-urbanization (rural proxy) vs
  high-urbanization (metro proxy); columns group, n_atrisk, n_chgoff,
  resolved_only_chargeoff_rate, cif_chgoff_10yr. **PROVISIONAL proxy; see summary.md.**
- `README.md` (this file)
- `summary.md` — narrative + WI benchmarking + strongest objections.
