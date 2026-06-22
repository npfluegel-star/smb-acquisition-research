# Result — SBA 7(a) loan survival (KM + competing risks)

7(a), risk set = PIF + CHGOFF + CENSORED (n at risk varies by cut). Regenerable via
`km_competing_risks.py`. Cross-validated against lifelines Aalen-Johansen (exact match).

## 1. Bad loans go bad early
Time from approval to terminal event:

| event | n | p25 | median | p75 (months) |
|---|--:|--:|--:|--:|
| CHARGE-OFF | 143,075 | 34.9 | **51.3** | 74.7 |
| PAID-IN-FULL | 1,169,775 | 42.2 | 70.4 | 102.7 |

Charge-offs land **earlier** than payoffs (median ~4.3 vs ~5.9 years) and the charge-off CIF
plateaus by ~year 8 — loans season then de-risk. **Hypothesis (a) confirmed.**

## 2. Censoring-correct lifetime charge-off ≈ resolved-only, slightly lower
Pooled FY2000–2015: cumulative charge-off incidence **8.3% by 5yr, 12.7% by 10yr, 13.5% final**
— vs the resolved-only point estimate of **14.4%**. They agree closely, **validating the
earlier method (hypothesis b)**, and the ~0.9pp gap is informative: the resolved-only estimator
**modestly overstates** charge-off because it drops still-current survivors (who mostly pay in
full). Using the censored loans corrects this.

## 3. Vintage effect, now censoring-correct
Charge-off CIF by approval-cohort group:

| cohort | n at risk | 5yr | 10yr |
|---|--:|--:|--:|
| 1991–99 | 293,359 | 0.5% | 1.2% |
| 2000–04 | 250,509 | 3.3% | 7.4% |
| **2005–09 (GFC)** | 357,542 | **15.6%** | **21.6%** |
| 2010–14 | 210,804 | 3.0% | 5.4% |
| 2015–19 | 268,147 | 4.0% | 7.4% |
| 2020–26 | 304,582 | 3.8% | 5.3%* |

The GFC vintage's ~21.6% 10-year charge-off incidence dwarfs the ~5–7% of calm cohorts — the
vintage dominance from the earlier eta² result, now as proper lifetime incidence. *2020–26 is
still young/heavily censored; read as provisional.

## 4. Sector ordering survives censoring correction (hypothesis c confirmed)
Charge-off CIF by 2-digit NAICS (FY2000–2015), 10-year:

| highest | 10yr | | lowest | 10yr |
|---|--:|---|---|--:|
| Real Estate (53) | 16.9% | | Health Care (62) | 6.7% |
| Information (51) | 15.7% | | Mining (21) | 7.1% |
| Finance & Insurance (52) | 15.4% | | Mgmt of Cos (55) | 8.6% |
| | | | Agriculture (11) | 5.8% |

Same ordering as the point-in-time cut (Real Estate/Finance high, Health Care/Agriculture low),
confirming it is not an artifact of how we treated unresolved loans. See
`cif_chargeoff_by_sector.png`.

## Strongest objections
1. **Informative censoring.** Aalen-Johansen assumes censoring is non-informative given the
   cut; but boom-era `CURR` loans differ from bust-era ones. We mitigate by stratifying on
   vintage (the cohort table); the Cox/discrete-time step (next) adds covariates.
2. **CIF horizon truncation.** 10-yr CIF understates lifetime charge-off for long-term
   (real-estate-secured) loans that can run 25 years; "final" CIF is at the longest *observed*
   duration, still right-truncated for recent cohorts.
3. **Selection / proxy ceilings** (carried from THESIS): SBA-guaranteed borrowers only;
   charge-off ≠ business closure (the WI validation, Phase 3, tests this directly).
4. **t=0 = approval, not disbursement** (`firstdisbursementdate` often missing); a small timing
   error for loans with long approval-to-disbursement gaps.
