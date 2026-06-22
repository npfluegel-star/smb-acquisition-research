# ANALYSIS — SBA 7(a) acquisition loans: survival vs other use-of-proceeds groups

Run: `../../.venv/bin/python analyze_acquisition.py` (reads `../../data/parquet/sba_7a.parquet`).
Deterministic CSV outputs reproduce byte-for-byte. Restricted to FY2018+ (the only years where
`businessage='Change of Ownership'` distinguishes acquisition loans from other use-of-proceeds).

## Hypothesis (before running)
Acquisitions of going concerns (`businessage = 'Change of Ownership'`) charge off **less** than
startups/new businesses and **comparably-or-less** than existing-business expansions — because
buyers acquire a proven revenue stream, operational infrastructure, and customer base, whereas
startups launch into cold markets with no operational history.

## Disconfirming result
**The hypothesis is provisionally NOT disconfirmed — acquisition CIF is lower than both existing
and startup/new at every horizon — but the heavy right-censoring (70% of acquisition loans are
still open) makes this provisional.** At 3 years:
- acquisition 0.5% vs existing 1.6% vs startup_new 2.0%
These differences could narrow or reverse as loans mature; the FY2018 cohort (~32% censored) is
the most informative and shows acquisition 0.9% vs the pooled groups, consistent with a modest
advantage. No strong signal either way given the short observation window.

## Data note: FY2018+ restriction is critical
Before FY2018, the `businessage` field encodes **firm-age buckets** (e.g. "Existing, 5 or more
years"), NOT use-of-proceeds. The `Change of Ownership` category exists ONLY in FY2018+. All
pre-2018 national 7(a) findings in this repo are all-loans, not acquisition-specific.

## Groups (FY2018+ only)
| group | businessage values |
|---|---|
| acquisition | 'Change of Ownership' |
| existing | 'Existing or more than 2 years old' |
| startup_new | 'Startup, Loan Funds will Open Business' OR 'New Business or 2 years or less' |

Rows with other/blank businessage values are excluded from the grouped comparison.

## Method
Risk set: `event IN ('PIF','CHGOFF','CENSORED') AND t_months >= 0`. Duration = `t_months`
rounded to integer months. Competing risks: CHGOFF vs PIF. Nonparametric cause-specific
cumulative incidence (Aalen-Johansen), computed deterministically in numpy — identical
implementation to `analysis/survival/km_competing_risks.py`:

```
n(m) = #{loans with duration >= m}   (via cumulative exits)
h(m) = (d_chg(m) + d_pif(m)) / n(m)
S(m) = cumprod(1 - h)
CIF_chg(m) = cumsum(S(m-1) * d_chg(m) / n(m))
```

The CIF (Aalen-Johansen) is the appropriate estimator for these heavily-censored cohorts.
Simple resolved-only charge-off rates would drop 67-72% of observations and be severely biased.

## Outputs
- `acquisition_vs_other_cif.csv` — one row per group; n_atrisk, n_resolved, censored_share,
  CIF at 1/3/5 years.
- `by_cohort_year.csv` — acquisition group only; one row per FY (2018–latest); n_atrisk,
  n_resolved, censored_share, CIF at 3 years.
- `README.md` — this file.
- `summary.md` — results narrative and strongest objections.
