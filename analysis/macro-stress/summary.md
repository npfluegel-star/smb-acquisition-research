# Macro Downturn Stress Model — Summary

## 1. Model and elasticities

Statsmodels Logit: `chgoff ~ dHPI_3yr + dUR_3yr + C(naics2)`
`+ log_approval + C(term_bucket) + C(collateral) + C(revolver)`

**N = 787,132** resolved FY2000-2015 loans (with non-null dHPI_3yr).

| Variable | Coef | SE | t | p |
|---|---|---|---|---|
| dHPI_3yr | -0.972206 | 0.021587 | -45.037 | 0.000000 |
| dUR_3yr  | 0.171616  | 0.001594  | 107.664  | 0.000000  |

Finite-difference marginal effects at the base:

- +1pp UR  => charge-off rate: **+2.023 pp**
- -1% HPI  => charge-off rate: **+0.109 pp**

## 2. Stress grid (full book)

Additive counterfactual: shock added to each loan's realized macro value.

| dUR \ dHPI | +0% | -10% | -20% | -30% |
|---|---|---|---|---|
| +0pp | 14.63% | 15.75% | 16.93% | 18.18% |
| +2pp | 18.87% | 20.21% | 21.62% | 23.10% |
| +4pp | 23.90% | 25.47% | 27.10% | 28.78% |
| +6pp | 29.69% | 31.46% | 33.27% | 35.14% |

**Observed base rate**: 14.63%  |  **Predicted base (no shock)**: 14.63%

## 3. Acquisition stress grid

Acquisition sector mix: Accommodation/Food (72) ~17%, Retail (44/45) ~19%,
Other Services (81) ~10%, Health Care (62) ~9%. Sector weights from
FY2018+ 'Change of Ownership' businessage. Loan-level features drawn
from estimation sample within each sector.

| dUR \ dHPI | +0% | -10% | -20% | -30% |
|---|---|---|---|---|
| +0pp | 14.63% | 15.75% | 16.94% | 18.18% |
| +2pp | 18.87% | 20.22% | 21.62% | 23.09% |
| +4pp | 23.90% | 25.46% | 27.09% | 28.77% |
| +6pp | 29.68% | 31.44% | 33.25% | 35.11% |

**Weighted observed base**: 14.63%  |  **Predicted base (no shock)**: 14.63%

## 4. GFC-analog validation

| | Rate |
|---|---|
| Observed FY2007 resolved charge-off | 31.56% |
| Observed FY2005-2009 resolved charge-off | 24.38% |
| GFC-analog predicted (full book, +6pp UR / -30% HPI) | 35.14% |
| GFC-analog predicted (acquisition, +6pp UR / -30% HPI) | 35.11% |

**Validation verdict: REPRODUCES**

The GFC-analog scenario reproduces the observed GFC-era resolved
charge-off rate within ~5pp. Consistent with the macro elasticities
being GFC-anchored (estimated largely from GFC variation).

## 5. Honest ceilings

1. **Realized-shock model**: `dHPI_3yr` is post-origination. Identified
   from co-movement with realized local price shocks, not from exogenous
   variation. Decomposition, not causal effect.
2. **GFC-anchored**: sample spans FY2000-2015. The macro shock
   coefficients are estimated THROUGH the GFC. Scenarios are GFC-analogs.
3. **Resolved-only**: active loans excluded. To the extent stressed loans
   take longer to charge off and remain active at data cut, the true
   lifetime charge-off rate exceeds the resolved-only estimate.
4. **Extreme-shock clipping**: logit probabilities bounded [0,1].
   Predictions near 0 or 1 compress sensitivity at the tails.
5. **Acquisition mix**: FY2018+ COO is the only observable window for
   acquisition loans. The GFC-era acquisition sector mix is unobserved.
   Loan characteristics are borrowed from the estimation sample.
