# ANALYSIS — Industry vs vintage, and frequency vs severity (SBA 7(a))

**Extends** `../chargeoff-by-naics` by addressing its two biggest objections
(`OPEN_QUESTIONS` #1 vintage confound, #3 severity). Run:
`../../.venv/bin/python analyze.py`. Reproducible; deterministic ordering; no hand-edited
numbers. Same universe: 7(a), resolved-only (PIF/CHGOFF), approval FY2000–2015, valid
2-digit NAICS (N=800,105).

## Hypothesis (before running)
The industry charge-off **ranking is robust to vintage** (Health Care/Agriculture stay low,
Real Estate/Retail stay high within years), and **vintage explains more** loan-level
charge-off variance than sector.

## Disconfirming result (before running)
If the sector ranking scrambles year to year, or vintage-adjusted sector effects collapse to
zero, then "industry" is largely an artifact of which sectors borrowed in bad vintages.

## Method
- **eta² variance decomposition** for the binary charge-off outcome:
  `eta2_g = Σ_g n_g(p_g − p)² / (N·p·(1−p))`, computed for year-grouping vs sector-grouping.
- **Vintage-adjusted sector effect** = `Σ_y n_sy(rate_sy − rate_y) / Σ_y n_sy` (sector rate
  minus what its vintage mix predicts).
- **Rank stability**: Spearman of each year's sector ranking vs the pooled ranking
  (sector-year cells with n≥200; years with ≥8 comparable sectors).
- **Severity**: dollar-weighted charge-off `Σ chargeoff$ / Σ approval$`, and **median**
  loss-given-charge-off `chargeoff$/approval$` among CHGOFF loans.
  Median is used deliberately — the **mean** LGD is distorted by outliers (e.g. Retail had a
  record with charge-off ≈ 9,109× approval; ~2.4% of retail charge-offs exceed 100% of
  approval, inflating the mean to 1.32 while the median is a sensible 0.81).

## Outputs
- `sector_year_rates.csv` — charge-off rate by 2-digit NAICS × approval FY.
- `sector_vintage_adjusted.csv` — raw vs vintage-adjusted sector effect.
- `severity_by_sector.csv` — count rate, dollar-weighted charge-off, median LGD.
- `summary.md` — narrative + objections.
