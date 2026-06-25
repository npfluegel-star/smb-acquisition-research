# BDS Benchmark Summary

## Correlation and Panel Results

| Measure | Value | Significance |
|---------|-------|-------------|
| Pooled r(SBA, BDS firm_death) | +0.2514 | p<0.001 *** |
| Pooled r(SBA, BDS estab_exit) | +0.1786 | p<0.001 *** |
| Within-state panel coef (firm_death), FULL | +0.5336 | p<0.001 *** |
| — same, EXCLUDING GFC 2008-2010 (defensible) | +0.2180 | p<0.01 ** |
| — same, GFC-window ONLY | +0.0590 | p=0.844 (not significant) |
| Within-state panel coef (estab_exit) | +0.4463 | p<0.001 *** |
| State-year observations | 1020 | |

**The full-sample +0.53 is GFC-dominated** (an adversarial crosscheck found 2008-2010
supplies ~2/3 of the identifying variation). The defensible clean effect EXCLUDING the
GFC is **+0.218** (p<0.01 **) — modest but real; within the GFC alone the
cross-state effect is ~0 (the crisis lifted charge-off everywhere, not in proportion to
local business deaths). Read this as modest non-crisis co-movement plus a shared GFC spike.

Within-state panel: `feols(sba_chargeoff_rate ~ bds_firm_death_rate | state + year)`;
CRV1 SEs clustered by state. Two-way FE absorbs state-level mean differences and
macro year effects; coefficient identifies whether *within-state, within-year*
variation in firm deaths predicts SBA charge-off.

## GFC Alignment (2008-2010)

| | GFC (2008-2010) | Non-GFC | Ratio |
|---|---|---|---|
| SBA chargeoff rate | 0.0373 | 0.0122 | 3.06x |
| BDS firm_death rate | 0.0869 | 0.0742 | 1.17x |

GFC alignment: **YES — both SBA and BDS spike in 2008-2010**.

## Honest Ceiling

- **Selection**: BDS = all US businesses; SBA = a selected, credit-constrained
  subset with a higher baseline failure rate than the economy as a whole.
  The *level* of SBA charge-off (often 5-15%) far exceeds the BDS firm-death
  rate (typically 8-11%), but what matters here is **co-movement**, not levels.
- **Timing lag**: business failure → lender workout → formal SBA charge-off
  typically takes 6-18 months. The SBA series may lag BDS by 1-2 years.
- **Geography**: BDS = place-of-establishment; SBA = project state. Mostly
  aligned, but multi-state firms may introduce measurement mismatch.
- **Ecological inference**: state-year aggregation can amplify apparent
  co-movement relative to what would be found in loan-level data.
- **Cohort restriction**: SBA denominator uses only the FY2000-2015 approval
  cohort. This creates an aging-portfolio effect: early years (2000-2003)
  have few at-risk loans, so rates are noisy.
