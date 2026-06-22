# Lender FE Robustness: Summary and Comparison to Hazard Model

## Findings vs. Hazard Model

### Wisconsin Advantage

| Model | Estimate | Clustered SE | t | p | Interpretation |
|-------|----------|--------------|---|---|----------------|
| Hazard (cloglog, HC1) | HR = 0.74 (coef -0.301) | HC1 (not lender-clustered) | z = -8.2 | <0.001 | WI advantage survives covariate adjustment |
| M1 (LPM, cluster SEs) | coef = -0.0387 pp | 0.0102 | -3.80 | 0.0001 | WI charge-off rate ~3.9 pp lower; survives lender clustering |
| M2 (LPM, + lender FE) | coef = -0.0155 pp | 0.0110 | -1.41 | 0.157 | WI NOT significant after lender FE |

The hazard model (without lender clustering) found a large WI advantage (HR 0.74, p < 0.001). Under
M1 (lender-clustered SEs but no lender FE), the LPM finds a 3.9 pp lower charge-off rate for WI,
still significant (p = 0.0001). Under M2 (lender FE), the WI coefficient shrinks to -1.5 pp and
becomes insignificant (p = 0.16).

**Interpretation:** The Wisconsin advantage is largely a lender-composition effect. Lenders who
predominantly serve WI markets have lower charge-off rates across the board. Within the same lender
(identified from 17,992 WI loans at 238 multi-state lenders), the WI advantage is attenuated and
no longer statistically detectable. This does NOT rule out a real geographic effect -- it may be
that WI-focused lenders have developed superior local underwriting, which is a lender-level
manifestation of a geographic advantage.

### NAICS2 Sector Effects

| Model | Sector coef range (ref = 62 Health Care) | Significant sectors |
|-------|------------------------------------------|---------------------|
| Hazard (HR equiv.) | HR 1.07 (NAICS 33) to 1.94 (NAICS 53) | Most sectors p < 0.001 |
| M1 (LPM, cluster SEs) | -0.0188 to +0.0796 pp | 20/23 sectors p < 0.05 |
| M2 (LPM, + lender FE) | 0.0000 to +0.0801 pp | 20/23 sectors p < 0.05 |

Sector effects are highly robust for the MAJOR sectors. The spread barely narrows from M1 to M2,
and the *count* of significant sectors is identical (20/23) — though the SET shifts slightly:
**[Crosscheck 2026-06-22:** Mining (NAICS 21, a small sector) sign-flips from significantly
protective in M1 (−0.019 pp, p=0.026) to ~0 / insignificant in M2 (p=0.84) — i.e. its apparent
protection was itself a lender-composition artifact — while Mgmt-of-Companies (55) enters. So
"sector survives lender FE" holds robustly for the high-volume sectors (Real Estate 53, Retail
44/45, Accommodation 72 all stay highly significant) but NOT for every small sector.**]** Under
lender FE, sectors still explain substantial within-lender variation in charge-off rates. The hazard-model HR spread (1.07-1.94) corresponds
to absolute differences in charge-off probability ranging from ~1 pp to ~8 pp, consistent with
the LPM M1 sector range of 8.0 pp.

The sector with the highest charge-off premium is consistently NAICS 53 (Real Estate and Rental):
M1 coef +0.080 pp, M2 coef +0.080 pp -- virtually unchanged by lender FE, implying that the
Real Estate sector risk is genuine and not driven by specialist lender portfolios.

## Comparison to Resolved-Rate Analysis

The Wisconsin raw charge-off rate of ~8.1% vs. ~12.7% national (from the geography and Wisconsin
analyses) translates to a ~4.6 pp raw gap. The M1 lender-clustered estimate of -3.9 pp is close
to the raw gap, suggesting vintage, sector, and loan-structure controls explain little of the WI
advantage. The M2 estimate (-1.5 pp, insignificant) suggests the remaining effect is absorbed by
lender identity.

The resolved-rate analysis ignores censoring (active loans, in-flight outcomes) -- the hazard model
is the censoring-correct complement and finds a larger WI effect (HR 0.74). The LPM analyses here
(resolved-only) likely understate the WI advantage because WI loans may also resolve more quickly
(skewing toward PIF vs. long-lived CHGOFF), but this is an upper bound; the censoring adjustment
should be interpreted from the hazard model.

## Strongest Objections

1. **Linear probability model, not logit:** The LPM coefficients are percentage-point differences
   in charge-off probability, NOT hazard ratios. For rare outcomes (14.4% base rate), the LPM
   is a reasonable approximation but can predict probabilities outside [0,1] for extreme covariate
   combinations and may understate effects in the tails. The hazard model (cloglog) is preferred
   for the primary inference; M1/M2 here are robustness checks for lender clustering.

2. **WI under lender FE identified only from multi-state lenders:** M2's WI effect is estimated
   from 17,992 WI loans at 238 lenders who also lent outside WI. These may not represent the
   full WI market (large national banks vs. community banks differ substantially in underwriting
   culture). If WI community banks drive the advantage, it will not appear in M2.

3. **Resolved-only sample ignores censoring:** The analysis excludes active/in-flight loans.
   Cohort FY 2000-2015 are largely seasoned, but censoring bias can still arise. The discrete-
   time hazard model in analysis/hazard-model/ is the appropriate censoring-correct complement.

4. **bankname is current assignee, not originator:** SBA 7(a) loans are frequently sold and
   assigned. The bankname column reflects the current servicer/assignee as of the data extract,
   not the originator who underwrote the credit risk. Lender FE therefore controls for the
   current holder's portfolio composition, not the underwriting decision. If WI advantage stems
   from origination quality, M2 may over-absorb it via the assignee lender effect.
