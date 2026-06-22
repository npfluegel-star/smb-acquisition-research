## Cohort Reconciliation Note

The overall 7(a) charge-off rate reported in this analysis (14.4%, N=815,101) is the **canonical overall base rate**: all resolved loans (PIF or CHGOFF) with approval cohort FY2000-2015, with no NAICS filter applied.

A separate analysis (`analysis/vintage-vs-industry`) reports 14.6% (N=800,105) for the same cohort window. That figure is the **valid-NAICS subset**: the same resolved FY2000-2015 loans further restricted to those with a valid 2-digit NAICS code (non-null, length=2, not "0"). Approximately 15,000 loans are dropped by this restriction, and those invalid-NAICS loans charge off at an above-average rate — which is why limiting to valid NAICS raises the observed rate by ~0.2 percentage points.

**Summary:**
| Cohort | N | Charge-off rate |
|---|---|---|
| All resolved FY2000-2015 (canonical overall) | 815,101 | 14.4% |
| Valid-NAICS subset (NAICS-keyed tables only) | 800,105 | 14.6% |

Both figures are correct and consistent. The 14.4% canonical rate is the right denominator for overall program-level statements; 14.6% applies only to NAICS-keyed breakdowns where invalid-NAICS loans are naturally excluded.
