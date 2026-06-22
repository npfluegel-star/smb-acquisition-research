# ANALYSIS (Phase 3) — Wisconsin SBA 7(a) Universe Deep-Dive

Run: `$SMB_PY analysis/wisconsin/analyze_wisconsin.py` (reads `$SMB_DATA_DIR/parquet/sba_7a.parquet`).
Deterministic CSV outputs reproduce byte-for-byte. All outputs regenerated from parquet on each run.

## Hypothesis (before running)

Wisconsin is a **low-charge-off market** — WI 10yr CIF ~8.1% vs national ~12.7% — driven by a
combination of (a) sector tilt toward manufacturing and agriculture (both below-average risk
nationally), (b) concentrated community/regional lenders who know local borrowers, and (c) a
genuine geographic effect from WI's diversified, export-oriented manufacturing economy that
provides a more stable revenue base than service-heavy metro markets.

## Disconfirming result

WI's low charge-off is **fully explained by sector mix**: once 2-digit NAICS is held fixed,
WI's residual over national peers is near zero, implying no true geographic effect — just
a favorable industry portfolio. Alternatively: the apparent lender concentration is dominated by
a few large national banks (Associated, US Bank, BMO) that happen to serve WI, not community
lenders with local knowledge; OR the WI acquisition cohort (FY2018+) charges off at rates
indistinguishable from or higher than the national acquisition rate, undermining WI as a
differentiated target for acquisition-led SMB roll-up.

## Method

- **Risk set**: event IN ('PIF','CHGOFF','CENSORED') AND t_months >= 0; month = int(round(t_months)).
- **Competing-risks CIF**: Aalen-Johansen, deterministic numpy estimator identical to
  `analysis/survival/km_competing_risks.py`:
  n(m) = #{t>=m}; h(m) = (d_chg+d_pif)/n; S(m) = cumprod(1-h); CIF_chg(m) = cumsum(S(m-1)*d_chg/n).
- **resolved_chargeoff_rate**: CHGOFF / (CHGOFF+PIF) on terminal-outcome loans only (point-in-time).
- **Sector analysis**: FY2000-2015 cohort (`PRIMARY_FY`) + `VALID_NAICS2` predicate (cohort.py),
  minimum 30 WI at-risk loans per sector.
- **Acquisition cohort**: businessage = 'Change of Ownership', FY2018+ only (pre-2018 businessage
  encodes firm-age buckets, not use-of-proceeds). Heavily right-censored; rates are PROVISIONAL.
- Filter: projectstate = 'WI' throughout (~43,956 total loans; 554 lenders; 72 counties).

## Outputs

- `wi_overview_by_fy.csv` — per approval FY: n_loans, n_resolved, n_chgoff,
  resolved_chargeoff_rate, total_jobs_supported, median_loan_amount.
- `wi_by_sector.csv` — per 2-digit NAICS (FY2000-2015): naics2, sector, n_atrisk,
  resolved_chargeoff_rate, cif_chgoff_5yr, cif_chgoff_10yr. Sorted by cif_chgoff_10yr desc.
- `wi_top_lenders.csv` — top 15 lenders by WI loan count: bankname, n_loans, n_resolved,
  resolved_chargeoff_rate. Sorted by n_loans desc.
- `wi_by_county.csv` — per county: county, n_loans, n_resolved, resolved_chargeoff_rate.
  Sorted by n_loans desc. Milwaukee is the highest-volume county.
- `wi_acquisitions.csv` — WI acquisition (Change of Ownership) FY2018+ cohort:
  summary row + by-FY breakdown with n, share_of_wi_fy2018plus, resolved_chargeoff_rate,
  censored_share, cif_chgoff_3yr, note (PROVISIONAL flag where censored_share > 30%).
- `summary.md` — WI vs national benchmark; entity-resolution target universe definition;
  strongest objections.
