# Result — SBA 7(a) acquisition loans vs other use-of-proceeds groups (FY2018+)

FY2018+ only; risk set = PIF + CHGOFF + CENSORED. Aalen-Johansen (competing-risks CIF).
Regenerable via `analyze_acquisition.py`. Groups: acquisition (Change of Ownership), existing,
startup_new (Startup / New Business).

## Key caveat up front: heavily right-censored; all numbers are provisional

**~70% of acquisition loans in this dataset are still open (CENSORED).** FY2024-2026 cohorts are
98-100% censored. Even the oldest cohort (FY2018, ~32% censored) has only ~7 years of follow-up
far shorter than a typical 10-25 year SBA loan term. The CIF numbers below are the best
available censoring-correct estimates, but they represent early-career charge-off, not lifetime
charge-off. Interpret all comparisons as provisional.

## 1. Group comparison (FY2018+)

| group | n at risk | censored | 1yr CIF | 3yr CIF | 5yr CIF |
|---|--:|--:|--:|--:|--:|
| acquisition | 42,994 | 70.3% | 0.0% | 0.5% | 1.9% |
| existing | 212,994 | 67.3% | 0.1% | 1.6% | 3.9% |
| startup_new | 116,503 | 72.0% | 0.0% | 2.0% | 4.9% |

The acquisition group shows lower CIF at every horizon (3yr: 0.5% vs 1.6% existing vs 2.0%
startup_new). This is directionally consistent with the hypothesis (going-concern acquisitions
are safer than cold-start lending), but the margin is modest and the censoring is heavy enough
that it cannot be considered settled evidence.

The startup_new group has slightly higher CIF than existing at 3yr and 5yr consistent with
the long-standing finding that early-stage loans carry more default risk but the gaps are
smaller than in mature cohorts (FY2000-2015) where ~14% of loans charged off over a decade.

## 2. Acquisition group by cohort year

| FY | n | censored | 3yr CIF |
|---|--:|--:|--:|
| 2018 | 3,938 | 31.7% | 0.9% |
| 2019 | 5,633 | 42.5% | 0.6% |
| 2020 | 4,944 | 49.8% | 0.2% |
| 2021 | 6,021 | 62.5% | 0.4% |
| 2022 | 4,586 | 76.1% | 0.7% |
| 2023 | 4,602 | 86.4% | 0.6% |
| 2024 | 5,338 | 95.0% | 0.0% |
| 2025 | 6,475 | 98.6% | 0.0% |
| 2026 | 1,457 | 99.9% | 0.0% |

FY2018 (most mature, ~32% censored) shows 0.9% 3yr charge-off incidence for acquisitions
roughly half the 3yr CIF of the existing group in the pooled comparison (1.6%). The COVID-era
FY2020 cohort shows a notably low 0.2% at 3yr, possibly reflecting PPP/stimulus support for
acquired businesses during the period. Later cohorts are too censored to interpret.

## 3. Interpretation

The acquisition-loan portfolio in the SBA 7(a) program (FY2018+) shows lower early-career
charge-off rates than both existing-business and startup/new-business loans at 1yr, 3yr, and
5yr. This is consistent with but does not prove the thesis that acquisitions of going
concerns represent lower credit risk. Alternative explanations include:

- Acquisition loans may be larger (lower LTV per dollar of EBITDA coverage), concentrating them
  in a segment of stronger borrowers.
- The observation window (max ~7 years from FY2018) may be too short to reveal acquisition-
  specific risks (e.g., post-acquisition integration failure, seller financing conflicts).
- COVID-era relief programs may have differentially supported going-concern businesses.

## Strongest objections

1. **Heavy right-censoring makes all numbers provisional.** 70% of acquisition loans (72% of
   startup_new, 67% of existing) are still open. The CIF captures only early-career charge-off.
   A 0.5% 3yr acquisition CIF could easily climb to 5-10%+ over the loan term as loans
   mature the FY2000-2015 mature cohort had a 12.7% lifetime 10yr CIF for all 7(a) loans.
   Do not interpret these numbers as lifetime estimates.

2. **The acquisition flag is FY2018+ only.** All pre-2018 analysis in this repo (FY1991-2017)
   uses the full 7(a) portfolio including acquisitions, with no way to isolate them.
   National 10-year findings (e.g., ~14% charge-off incidence for FY2000-2015) are
   all-7(a)-not-acquisition-specific. The history of SBA acquisition lending before 2018 is
   essentially unobservable from this data.

3. **Selection bias.** SBA lenders underwrite acquisition loans; the set of approved acquisitions
   is a selected, lower-risk subset of all acquisition deals. The comparison tells us about the
   credit performance of approved acquisition loans, not all SMB acquisitions.

4. **Charge-off != business closure.** An acquired business may remain operational while the
   loan charges off (e.g., refinanced, partial guarantee claim, workout). Conversely, a business
   may close with the loan paid in full. The CIF measures credit loss to SBA, not acquisition
   success/failure as a business outcome.

5. **Informative censoring.** Aalen-Johansen assumes censoring is non-informative. Loans still
   open in FY2024+ include many approved during the post-COVID rate surge; their future charge-
   off rate may differ systematically from the FY2018-2020 cohorts already resolving.

6. **Group definition ambiguity.** 'Existing or more than 2 years old' may include some firms
   expanding via acquisition without the formal COO classification; the groups are not perfectly
   mutually exclusive in economic terms.
