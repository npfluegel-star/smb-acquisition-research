# Sensitivity Analysis: Inference-Rigor Hardening

## Hypothesis (stated before running)

The three headline observational results survive formal sensitivity testing:

1. **Sector x Crisis (C1)** — Real Estate (naics2=53) and Finance (naics2=52)
   crisis-interaction coefficients have Oster delta > 1 and non-trivial RV.

2. **Wisconsin lender-FE (H1)** — Wisconsin geographic advantage survives with
   |Oster delta| > 1 and non-trivial RV even under lender FE.

3. **PPP landmark association** — ppp_t1 coefficient has large Oster delta and
   non-trivial RV (acknowledged as ASSOCIATION only, not causal).

## Disconfirming (stated up front)

- **Low Oster delta (|delta| < 1)**: a confounder weaker than observed controls
  suffices to nullify the estimate. Result is FRAGILE or MODERATELY_FRAGILE.
- **Oster delta < 1 at Rmax=1.0**: under the conservative (non-parametric) ceiling
  the estimate does not meet the robustness threshold. All four headline results
  fail this criterion — oster_delta_rmax1 < 1 in all cases. MODERATELY_FRAGILE.
- **Low RV**: a confounder explaining ~1-2% of residual variance in both T and Y
  overturns the estimate. With N in the hundreds of thousands, RV is mechanically
  small; ~1-2% confounding (business quality, local conditions, lender strategy)
  is plausible. CAUTION.
- **PPP**: selection-confounded by design. Low RV confirms that unmeasured business
  health could explain the observed gap — even if Oster delta > 1 at Rmax=1.3*R2.
- **Wisconsin under lender FE**: coefficient is not statistically significant
  (crv1_p=0.157); result is FRAGILE regardless of sensitivity metrics.

## Verdict Rules

| Verdict | Condition |
|---------|----------|
| `fragile` | crv1_p >= 0.05 (not statistically significant) |
| `robust` | \|delta\| > 1 at BOTH Rmax values AND crv1_p < 0.05 |
| `moderately_fragile` | crv1_p < 0.05 but \|delta\| <= 1 at Rmax=1.0 |

**Result: None of the four headline results qualifies as 'robust'.** All have
oster_delta_rmax1 < 1 under the conservative Rmax=1.0 ceiling. The statistically
significant results (ppp_landmark, sector_crisis_RE, sector_crisis_finance) are
classified as `moderately_fragile`; wisconsin_lenderFE is `fragile` (not significant).

## Methods

### 1. Oster (2019 JBES) Coefficient Stability Bounds

Fit RESTRICTED (fy FE only) and FULL (all controls). Oster delta* formula:

```
delta* = [beta_F * (R_F - R_R)] / [(beta_R - beta_F) * (Rmax - R_F)]
```

Rmax = min(1.3 * R_full, 1.0); also Rmax = 1.0 (conservative ceiling).
|delta*| > 1 => unobservable selection must dominate observable selection
to drive the estimate to zero.

*Reference*: Oster, E. (2019). Unobservable Selection and Coefficient Stability:
Theory and Evidence. *Journal of Business & Economic Statistics*, 37(2), 187-204.

### 2. Cinelli-Hazlett (2020 JRSS-B) Robustness Values

```
f  = |t_stat| / sqrt(dof)
RV = 0.5 * (sqrt(f^4 + 4*f^2) - f^2)
```

RV = proportion of residual variance a confounder must explain in BOTH treatment
AND outcome to overturn the estimate. With N in the hundreds of thousands, RV is
mechanically small (~1-2%). Interpret as: a confounder explaining ~1-2% of
unexplained variation in both T and Y is sufficient — plausible for unmeasured
business quality, local economic conditions, or lender strategy.

*Reference*: Cinelli, C. & Hazlett, C. (2020). Making Sense of Sensitivity:
Extending Omitted Variable Bias. *JRSS-B*, 82(1), 39-67.

### 3. Wild-Cluster Bootstrap: Omitted

Wild-cluster bootstrap omitted: with ~3,925 lender clusters, CRV1 cluster-robust
inference is already valid; few-cluster correction is unnecessary here.

*Reference*: Cameron, A.C., Gelbach, J.B., & Miller, D.L. (2008). Bootstrap-Based
Improvements for Inference with Clustered Errors. *REStat*, 90(3), 414-427.

## Outputs

| File | Description |
|------|-------------|
| `sensitivity_bounds.csv` | One row per result; all sensitivity metrics |
| `model_summary.txt` | Per-result narrative (Oster, RV) |
| `summary.md` | Bounds table + honest ceilings |
| `README.md` | This file |
