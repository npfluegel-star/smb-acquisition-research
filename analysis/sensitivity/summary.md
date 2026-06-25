# Sensitivity Bounds: Summary

## Bounds Table

| result | coef | t | oster_delta (Rmax=1.3*R2) | oster_delta (Rmax=1.0) | RV | WCB p | CRV1 p | verdict |
|--------|------|---|---------------------------|------------------------|-----|-------|--------|--------|
| ppp_landmark | -0.053581 | -11.909535 | -22.4072 | -0.4547 | 0.022549 | NA | 0.0 | moderately_fragile |
| sector_crisis_RE | 0.14434 | 9.870077 | 11.7936 | 0.3702 | 0.010974 | NA | 0.0 | moderately_fragile |
| sector_crisis_finance | 0.130816 | 18.852284 | 19.1761 | 0.602 | 0.020856 | NA | 0.0 | moderately_fragile |
| wisconsin_lenderFE | -0.015493 | -1.414498 | 0.8936 | 0.0406 | 0.001581 | NA | 0.157216 | fragile |

**Wild-cluster bootstrap omitted**: with ~3,925 lender clusters, CRV1 cluster-robust
inference is already valid; few-cluster correction is unnecessary here.

## Interpretation

### ppp_landmark: **MODERATELY_FRAGILE**

- CRV1 p = 0.0000 (significant (p < 0.05)).
- Oster delta (Rmax=1.3*R2) = -22.4072 (exceeds 1 => survives optimistic Rmax): selection on unobservables must be 22.41x observables to nullify.
- Oster delta (Rmax=1.0) = -0.4547 (<= 1 => FAILS conservative ceiling).
- RV = 0.0225: a confounder must explain >= 0.0225 of residual variance
  in both T and Y to overturn. With large N, ~1-2% confounding is plausible.

### sector_crisis_RE: **MODERATELY_FRAGILE**

- CRV1 p = 0.0000 (significant (p < 0.05)).
- Oster delta (Rmax=1.3*R2) = 11.7936 (exceeds 1 => survives optimistic Rmax): selection on unobservables must be 11.79x observables to nullify.
- Oster delta (Rmax=1.0) = 0.3702 (<= 1 => FAILS conservative ceiling).
- RV = 0.0110: a confounder must explain >= 0.0110 of residual variance
  in both T and Y to overturn. With large N, ~1-2% confounding is plausible.

### sector_crisis_finance: **MODERATELY_FRAGILE**

- CRV1 p = 0.0000 (significant (p < 0.05)).
- Oster delta (Rmax=1.3*R2) = 19.1761 (exceeds 1 => survives optimistic Rmax): selection on unobservables must be 19.18x observables to nullify.
- Oster delta (Rmax=1.0) = 0.6020 (<= 1 => FAILS conservative ceiling).
- RV = 0.0209: a confounder must explain >= 0.0209 of residual variance
  in both T and Y to overturn. With large N, ~1-2% confounding is plausible.

### wisconsin_lenderFE: **FRAGILE**

- CRV1 p = 0.1572 (NOT significant (p >= 0.05)).
- Oster delta (Rmax=1.3*R2) = 0.8936 (<= 1 => fragile at optimistic Rmax): selection on unobservables must be 0.89x observables to nullify.
- Oster delta (Rmax=1.0) = 0.0406 (<= 1 => FAILS conservative ceiling).
- RV = 0.0016: a confounder must explain >= 0.0016 of residual variance
  in both T and Y to overturn. With large N, ~1-2% confounding is plausible.

## Honest Assessment

The headline observational associations are **statistically strong** (large t, small CRV1 p)
but only **moderately robust** to unobserved confounding:

- A confounder with partial-R2 ~1-2% in both treatment and outcome (the RV) would
  overturn the statistically significant estimates.
- Oster's delta exceeds 1 only under the optimistic Rmax=1.3*R2, not under the
  conservative Rmax=1.0. None of the four results clears both Oster thresholds.
- This is consistent with these being observational LPMs: rich controls, but
  plausible unmeasured confounders (business quality, local conditions, lender
  strategy) could explain 1-2% of residual variation in both T and Y.

## Honest Ceilings

These bounds **constrain but do not eliminate** confounding:

- **Oster Rmax is a judgment call.** Rmax = 1.3*R2_full is a standard heuristic
  (Oster 2019). We also report Rmax = 1.0. True Rmax is unknown; deltas can
  differ markedly between the two columns — examine both.

- **Cinelli-Hazlett RV assumes linear (additive) confounding.** Nonlinear
  selection, interactive confounders, or measurement error are not captured.

- **Wild-cluster bootstrap omitted**: with ~3,925 lender clusters, CRV1 is
  already valid; few-cluster correction is unnecessary here.

- **PPP landmark association is selection-confounded by design** (PPP recipients
  were healthier businesses pre-COVID). High Oster delta or RV does NOT make
  it causal. These bounds only address unobserved selection strength.

*References*:
Oster (2019 JBES); Cinelli & Hazlett (2020 JRSS-B);
Cameron, Gelbach & Miller (2008 REStat).
