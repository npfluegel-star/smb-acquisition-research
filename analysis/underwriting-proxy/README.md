# Underwriting Proxy Horse-Race

## Hypothesis

A measured boom-era underwriting-laxity index (derived from ORIGINATION
STRUCTURE ONLY — no outcomes) absorbs a **meaningful share** of the
sector x crisis interaction BEYOND the local macro shock. If Real Estate
(53), Construction (23), Finance (52), and Accommodation (72) sectors
systematically loosened lending standards during the 2005–2009 boom —
longer terms, missing collateral, revolving structures, larger approvals,
lower rates — that laxity should predict crisis-era charge-offs above and
beyond the local price-shock channel.

**M_lax** (`M0 + lax + C(naics2):lax`) should absorb more of the
sector:crisis interaction than **M_macro** alone, and **M_both** should
show additive absorption if both channels are operative.

## Disconfirming Evidence

**DISCONFIRM** = `lax` adds ~nothing beyond macro — `pct_absorbed` under
`M_lax` is close to `M0`, or `M_both` is not materially larger than
`M_macro`. This would indicate that the observational laxity proxy
(loan-structure averages by sector x year) is insufficient to explain
the crisis amplification. Loan-structure proxies are coarse; the laxity
index is partly **endogenous** to demand/borrower mix (sectors in boom
attract riskier borrowers who also demand revolving/longer-term loans).

## Method

### Laxity Index

Per `(naics2, fy)`, using origination structure ONLY (no outcomes):

- `mean_log_approval`: mean log approval amount
- `share_term_gt120`: share with term > 120 months
- `share_collateral_none`: share with collateral missing or FALSE
- `share_revolving`: share with revolving status TRUE
- `mean_init_rate`: mean initial interest rate (NaN-safe)

Scalar `lax_{s,t}` = z-score average of looseness components
(sign-oriented: higher lax = looser; low rate = loose => negate).
Final `lax` is re-standardised to zero mean, unit std.

### Models (IDENTICAL sample across all four)

- **M0**: `chgoff ~ C(naics2)*crisis + X | fy`
- **M_macro**: `M0 + C(naics2):dHPI_3yr + C(naics2):dUR_3yr + dHPI_3yr + dUR_3yr`
- **M_lax**: `M0 + lax + C(naics2):lax`
- **M_both**: `M0 + macro terms + lax terms`

Controls `X = log_approval + C(term_bucket) + C(collateral) + C(revolver)`

- Fixed effects: approval FY (absorbs crisis main effect)
- SE: CRV1 clustered by lender (`bankname`)
- Deterministic: round coef/SE to 6dp before deriving t/p

## Data

- SBA 7(a) resolved loans, FY2000–2015, valid 2-digit NAICS, non-null bankname
- Geo: `geo_crosswalk.parquet` → fips5; Macro: `macro_panel.parquet` → dHPI_3yr, dUR_3yr
- Identical sample to `analysis/macro-mechanism` (dHPI_3yr non-null)

## Outputs

- `laxity_index.csv` — sector x fy underwriting-laxity summary
- `horserace_absorption.csv` — per-sector per-model sector:crisis absorption
- `model_summary.txt` — horse-race verdict
- `summary.md` — results + honest ceiling
