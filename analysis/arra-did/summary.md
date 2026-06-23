# ARRA DiD Summary

> **CROSSCHECK CORRECTION (2026-06-23) — downgraded from causal to SUGGESTIVE.** The critic showed the parallel-trends assumption FAILS: the FY2007 pre-trend (-0.032, p=0.037) is ~89% of the post-period DiD magnitude, so the pre-existing standard-7a-vs-Express divergence nearly fully accounts for the +4.1pp without any guarantee effect; and the Express control collapses ~5.7:1 post-period in resolved-only data, biasing the DiD upward. The strong first stage (+7.5pp guarantee jump) stands, but the charge-off result is **associational, not credibly causal** — consistent with standard-7a's differential GFC exposure. Even this 'clean' design cannot identify the guarantee effect (echoing the $150k RDD null). Read the body as suggestive only.

## 2x2 Table

| Group | Pre (FY2006-2008) | Post (FY2009-2010) | Change |
|-------|------------------|--------------------|--------|
| Control (Express) | 0.2310 | 0.0684 | -0.1625 |
| Treated (std 7a)  | 0.1674 | 0.0844 | -0.0831 |
| **DiD**           |             |                    | **+0.0795** |

## DiD Regression

- **DiD coef (treated:post):** 0.041217 (+4.12 pp)
- SE = 0.018271, t = 2.256, p = 0.0241
- Controls: NAICS2 FE, log(approval amount), term bucket; vintage FE absorbed
- Clustering: CRV1 by lender (2,585 clusters)
- N = 324,505

## First Stage

- **Guarantee jump (treated:post):** 0.075499 (+7.55 pp)
- SE = 0.001420, t = 53.168, p = 0.0000
- Confirms ARRA raised guarantee in treated arm relative to control.

## Event Study (chgoff)

| Year | Rel | coef | se | ci_low | ci_high | p |
|------|-----|------|----|--------|---------|---|
| 2006 | -2 | -0.030547 | 0.015980 | -0.061868 | 0.000774 | 0.0559 |
| 2007 | -1 | -0.031616 | 0.015173 | -0.061355 | -0.001877 | 0.0372 |
| 2008 | +0 | 0.000000 | — | — | — | — |
| 2009 | +1 | 0.034143 | 0.022597 | -0.010147 | 0.078433 | 0.1308 |
| 2010 | +2 | 0.035320 | 0.022346 | -0.008478 | 0.079118 | 0.1140 |
| 2011 | +3 | 0.026753 | 0.021653 | -0.015687 | 0.069193 | 0.2166 |
| 2012 | +4 | 0.024802 | 0.021519 | -0.017375 | 0.066979 | 0.2491 |

## Honest Ceilings

1. **Bundling:** Treatment = guarantee increase + ARRA fee waiver + composition shift. No fee field available to disentangle. Any estimated DiD reflects the combined package, not the guarantee mechanism alone.

2. **Recession demand shock:** The GFC recession is the dominant macro force 2008-2010. DiD differences it out only if Express and standard-7a lenders were hit identically. Large-loan standard-7a borrowers may have faced different recession exposure than small-loan Express borrowers, biasing the DiD.

3. **Level differences:** SBA Express borrowers (max $350k, 50% guarantee) are systematically smaller and potentially different risk profiles from standard-7a borrowers. DiD requires parallel TRENDS, not equal levels, but large level differences in charge-off warn of heterogeneous population dynamics.

4. **Resolved-only:** Loans approved 2011-2012 may not yet have resolved by the data as-of date. The cohort is mature for 2006-2010 but right-censoring affects the later years.

5. **Composition shift:** ARRA eligibility rules and fee waivers may have attracted a different mix of borrowers/lenders 2009-2010 vs pre-period, confounding the guarantee level effect with a selection effect.
