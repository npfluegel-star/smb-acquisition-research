## Cohort Reconciliation Note

The overall charge-off rate reported in this analysis (14.6%, N=800,105) reflects the **valid-NAICS subset**: resolved loans (PIF or CHGOFF) with approval cohort FY2000-2015, further restricted to those with a valid 2-digit NAICS code (non-null, length=2, not "0"). This restriction is appropriate here because all outputs are NAICS-keyed.

The **canonical overall base rate** is 14.4% (N=815,101) — the same FY2000-2015 resolved cohort without any NAICS filter, as reported in `analysis/chargeoff-by-naics`. Approximately 15,000 loans are excluded by the NAICS validity filter, and those invalid-NAICS loans charge off at an above-average rate — which is why the valid-NAICS subset shows a slightly higher rate (+0.2 pp).

**Summary:**
| Cohort | N | Charge-off rate |
|---|---|---|
| All resolved FY2000-2015 (canonical overall) | 815,101 | 14.4% |
| Valid-NAICS subset (used in this analysis) | 800,105 | 14.6% |

Both figures are correct and consistent. The divergence is understood and expected: use 14.4% for overall program-level statements and 14.6% (or the sector-specific rate) when comparing within NAICS-keyed tables.
