# 504 vs 7(a) — Findings Summary

## Headline Numbers (FY2000-2015 primary cohort)

| Program | N (risk set) | Resolved charge-off rate | CIF 5yr | CIF 10yr |
|---------|-------------|--------------------------|---------|----------|
| 504     | 101,481 | 12.4% | 3.5% | 9.2% |
| 7(a)    | 874,275 | 14.4% | 8.3% | 12.7% |

**Finding:** 504 charge-off rate is lower
than 7(a) (2.0% percentage-point difference).
This is consistent with the collateral-backstop hypothesis.

## GFC Cohort Amplification (FY2005-2009)

| Program | N | Resolved rate | CIF 5yr | CIF 10yr |
|---------|---|---------------|---------|----------|
| 504     | 37,737 | 21.2% | 7.3% | 17.6% |
| 7(a)    | 357,542 | 24.4% | 15.6% | 21.6% |

504 amplifies LESS than 7(a) in the GFC cohort — real-estate collateral may have provided more protection than expected, or 504 borrowers / CDC underwriting were more conservative during the bubble years.

## Full Cohort Band Comparison

| Cohort | 504 n | 504 rate | 504 10yr CIF | 7(a) n | 7(a) rate | 7(a) 10yr CIF |
|--------|-------|----------|--------------|--------|-----------|---------------|
| 1991-99 | 30,061 | 4.6% | 2.9% | 293,359 | 1.8% | 1.2% |
| 2000-04 | 25,420 | 10.7% | 7.8% | 250,509 | 9.2% | 7.4% |
| 2005-09(GFC) | 37,737 | 21.2% | 17.6% | 357,542 | 24.4% | 21.6% |
| 2010-14 | 33,440 | 2.9% | 1.8% | 210,804 | 6.1% | 5.4% |
| 2015-19 | 25,446 | 1.9% | 0.8% | 268,147 | 8.4% | 7.4% |

## Sector Contrasts (largest 504 vs 7(a) charge-off rate difference)

| NAICS2 | 504 rate | 7(a) rate | Abs diff |
|--------|----------|-----------|----------|
| 49 | 5.9% | 14.9% | 9.0% |
| 42 | 8.0% | 17.0% | 8.9% |
| 48 | 8.9% | 16.0% | 7.1% |

## Strongest Objections

1. **Different borrower/use mix (not apples-to-apples).** 504 finances owner-occupied
   commercial real estate and equipment; 7(a) spans working capital, acquisitions, and lines
   of credit. Lower 504 charge-off rates (if observed) may reflect the use-of-proceeds
   restriction rather than the collateral structure per se.

2. **Smaller N.** 504 has roughly 101,481 loans in the FY2000-2015 risk set vs
   874,275 for 7(a). Sector-level 504 estimates have wide confidence intervals.

3. **Junior lien / different loss structure.** SBA's guarantee covers the CDC's *second-lien*
   debenture — the SBA absorbs losses only after borrower equity is exhausted but before the
   bank's first-lien position. This is structurally different from 7(a)'s direct guaranty;
   charge-off rates may not be comparable on a dollar-for-dollar basis.

4. **Censoring.** 504 loans run 10–20 years; many post-2010 loans remain censored at the
   as-of date. The 10yr CIF underestimates final lifetime charge-off for more recent cohorts.

5. **Missing lender / revolver fields.** 504 lacks `bankname`, `revolverstatus`, and
   `sba_guar_amt`, ruling out lender-fixed-effects or guarantee-amount sub-analyses.
