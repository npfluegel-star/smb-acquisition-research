# Adjusted vs Raw Comparison: SBA 7(a) Charge-Off Hazard Model

## Key Numbers

| | Raw (unadjusted) | Adjusted HR (cloglog model) |
|--|--|--|
| WI charge-off rate | ~8.1% vs 12.7% national | HR = 0.74 [0.71, 0.78], p < 0.001 |
| Raw WI HR (approx) | ~0.60 | 0.74 after controls |
| Sector HR spread | ~2.3x (Health Care to Accommodation) | ~1.9x (21 Mining to 42 Wholesale) |
| Reference sector | -- | 62 Health Care, HR = 1.00 |
| Highest sector HR | Accommodation & Food (~2.3x raw) | 42 Wholesale: HR = 1.94 |
| Second highest | Real Estate | 53 Real Estate: HR = 1.93 |
| Lowest non-reference | Health Care | 21 Mining: HR = 1.07 (not sig.) |

## Wisconsin Advantage: Raw vs Adjusted

- **Raw**: WI loans charge off at ~8.1% vs ~12.7% nationally -- approximately 36% lower.
  Naive raw hazard ratio ~0.60.
- **Adjusted**: After controlling for approval year, loan size, term, collateral, revolving
  status, and NAICS sector, the adjusted HR = 0.740 [0.706, 0.776], z = -12.4, p < 0.001.
- **Interpretation**: About half the raw advantage (from 0.60 to 0.74) is explained by
  loan-mix differences -- Wisconsin borrowers may take shorter-term, smaller, or different-
  sector loans. But a robust ~26% adjusted advantage survives, consistent with a genuine
  state-level effect (underwriting norms, lender concentration, economic environment).
- **Verdict on H1**: Wisconsin advantage **survives** covariate adjustment.

## Sector Effects: Raw vs Adjusted

- **Raw**: The cumulative incidence spread across 2-digit NAICS sectors spans roughly 2.3x
  from Health Care (~8-9% 10yr CIF) to Accommodation & Food (~20%+ 10yr CIF).
- **Adjusted**: Sector HRs vs the Health Care reference (HR=1.0) range from 1.07 (Mining,
  not significant) to 1.94 (Wholesale Trade). The spread remains ~1.9x.
- **Unexpected finding**: After adjustment, the highest-risk sector is Wholesale Trade (42)
  at HR=1.94, followed closely by Real Estate (53) at HR=1.93. Accommodation (72) falls to
  HR=1.79. This suggests some of Accommodation's raw disadvantage reflects vintage composition.
- **Health Care** (reference, HR=1.0) remains among the lowest-risk sectors.
- **Verdict on H2 / Claim C1**: Sector effects **survive** vintage + loan-structure controls.

## Collateral and Size Effects

- **Collateral (TRUE vs FALSE)**: HR = 0.970, p = 0.078 -- weak negative direction
  (collateral slightly lowers hazard) but not significant at 5%.
- **Size quintile (vs Q1 = smallest)**: Non-monotonic. Q3 shows HR = 0.917 (lower hazard,
  p = 0.001), while Q5 (largest loans) shows HR = 1.138 (higher hazard, p < 0.001).

## Strongest Objections

1. **Proportionality assumption**: The cloglog model assumes proportional hazards across
   covariate levels at all periods. If the WI vs non-WI hazard ratio varies over loan age,
   the single `wi` coefficient is misspecified. A time-interaction `wi:C(p)` was not tested.

2. **Robust but not lender-clustered SEs**: HC1 robust SEs do not account for within-lender
   correlation of loan outcomes. Multiple loans from the same lender share underwriting culture.
   Lender-clustered SEs are a natural follow-up; the WI finding (z=-12.4) is unlikely to
   be overturned qualitatively but SEs could widen meaningfully.

3. **Cause-specific interpretation**: The model estimates cause-specific hazard of charge-off,
   treating PIF as censoring. This is NOT the same as a subdistribution HR (Fine-Gray).
   Sectors with fast PIF rates appear lower-risk here even if their conditional CHGOFF rate
   is similar to other sectors.

4. **Size quintile bucketing**: NTILE(5) on approval_amt assigns quintiles across the full
   risk set regardless of approval year. Since approval amounts trended up over time, size
   quintiles partially conflate loan size with vintage.

5. **projectstate = project location, not borrower residence**: The `projectstate` field
   records the project location. For multi-state operations, the relevant state may differ.
