# Bartik IV Summary: Local Employment Shock -> SBA Charge-Off

## Estimates

| Estimate | Value | SE | Detail |
|----------|-------|----|--------|
| OLS coef (A_st) | -0.0551 | 0.0208 | p<0.01 ** |
| 2SLS coef (A_st) | -0.0006 | 0.0601 | p=0.992 (ns) |
| First-stage coef (bartik) | +2.2879 | 0.3221 | p<0.001 *** |
| First-stage F | 50.45 | — | F>=10 STRONG |
| 2SLS excl. GFC | -0.0186 | 0.0418 | p=0.656 (ns) |
| N state-years | 459 | — | 51 states × 9 years |

**Interpretation**: The endogenous variable A_st is the employment index
(A_st = 1 means state employment unchanged from 2003). A NEGATIVE coefficient
means employment GROWTH reduces charge-off (expected sign). A POSITIVE coefficient
is the wrong sign.

## Top Identification Sectors (Rotemberg Weights)

| Sector | Rotemberg Weight | Avg Base Share (2003) |
|--------|------------------|-----------------------|
| 31-33 | 0.3774 | 0.1225 |
| 62 | 0.1954 | 0.1434 |
| 23 | 0.1809 | 0.0579 |
| 44-45 | 0.0568 | 0.1382 |
| 56 | 0.0512 | 0.0657 |
| 72 | 0.0432 | 0.1011 |
| 21 | 0.0284 | 0.0073 |
| 52 | 0.0185 | 0.0550 |

Sectors with high Rotemberg weights drive the Bartik identification.
If these sectors have suspect exclusion restrictions (e.g., the top sector's
national trends affect SBA borrowers through channels OTHER than local employment),
the 2SLS causal interpretation is compromised.

## Honest Ceiling: Shift-Share Validity Caveats

**The critical caveat is share endogeneity (GPSS 2020)**:

SBA borrowers' sector mix is NOT random — it reflects lender selection,
borrower industry, and the SBA program's sectoral focus. States with higher
construction/real-estate employment shares in 2003 may have been accumulating
SBA real-estate loans in that same period. This means:
- The 2003 sector shares predict both the Bartik instrument (through national
  sector growth) AND SBA charge-off risk (through lender/borrower selection),
  directly violating the exclusion restriction.
- Rothstein (2010) / GPSS-type pre-trend tests would be needed to validate
  the design, but we lack pre-2003 SBA data at state×sector resolution.

**Additional caveats:**

- Exclusion restriction: national sector trends → charge-off ONLY through
  local employment. Likely violated (credit channel, SBA policy, input costs).
- State-level (not county): large geographic aggregation smooths
  within-state variation that would strengthen identification.
- Small panel: 51 states × 9 years ≈ 400 obs; year FE consumes 8 dof;
  effectively ~43 within-year observations identify the effect.
- GFC likely dominates: even with year FE, the cross-state variation in
  employment declines during 2008-2010 is the primary identifying variation.

**Identification UNDER ASSUMPTIONS, not proof.**
