# BDS Benchmark: Market-Level External Validation of SBA Charge-Off Proxy

## Hypothesis

The SBA 7(a) annual charge-off rate (state × calendar year) co-moves with
Census Business Dynamics Statistics (BDS) firm-death and establishment-exit
rates at the state-year level — especially the 2008-2010 GFC spike when
business deaths surged nationwide.

If confirmed: the SBA charge-off proxy captures genuine business failure at
the market level, not SBA-specific administrative noise.

**DISCONFIRM**: near-zero or negative correlation between SBA charge-off
rate and BDS firm-death rate, or no GFC alignment — which would indicate
the proxy reflects SBA-specific dynamics (portfolio management changes,
program-level policy, lender behavior) rather than real business failure.

## Design

- **BDS source**: Census Bureau Business Dynamics Statistics, state × year
  panel 2000-2019 (ESTAB, ESTABS_EXIT, FIRM, FIRMDEATH_FIRMS).
- **SBA rate**: annual charge-off flow rate by state × calendar year of
  charge-off (primary timing, best match to contemporaneous business deaths).
  Denominator = loans in the FY2000-2015 approval cohort that were active
  during the calendar year.
- **Join**: inner join on (state, year). BDS covers 50 states + DC.
  Territories (PR, GU, VI) in SBA data are excluded by the join.
- **Panel regression**: pyfixest `feols(sba_chargeoff_rate ~
  bds_firm_death_rate | state + year)`, CRV1 clustered by state.

## Files

| File | Description |
|------|-------------|
| `fetch_bds.py` | Pull BDS from Census API (cache-first) → `bds_panel.csv` |
| `fit_bds_benchmark.py` | Join SBA + BDS; regression; write outputs |
| `bds_panel.csv` | Raw BDS panel (51 states × 20 years) |
| `bds_sba_correlation.csv` | State × year joint panel with both rates |
| `bds_sba_stats.csv` | Summary statistics (correlations, panel coef, GFC) |
| `model_summary.txt` | Prose verdict |
| `summary.md` | Structured summary |

## Caveats

- BDS covers all establishments; SBA covers a selected, credit-constrained
  subset (higher baseline failure rate than the economy-wide BDS benchmark).
- Timing lag: formal charge-off typically lags business failure by 6-18 months.
- Ecological correlation at state-year level may inflate pooled estimates.
- BDS place-of-establishment vs SBA project state — mostly aligned.
