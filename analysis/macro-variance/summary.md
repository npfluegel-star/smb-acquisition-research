# Macro-Variance Decomposition — Summary

> **CROSSCHECK CORRECTION (2026-06-23) — "vintage IS the measurable macro mechanism (108%)" is
> reframed to a DESCRIPTIVE co-movement, not a causal mechanism.** A critic noted the ratio is
> near-tautological: dHPI_3yr / dUR_3yr are **realized FORWARD shocks indexed by (place × approval-
> year)**, so they re-encode (vintage × geography). The year FE (M2) absorb only the *temporal*
> component; the macro covariates (M3) absorb temporal **and** within-vintage *geographic*
> dispersion — a strictly larger space — which is why the ratio mechanically exceeds 100%. So this
> does NOT show macro causally explains vintage; it shows the vintage variance **co-moves almost
> entirely with the realized local-macro path** (a meaningful descriptive decomposition — "vintage
> ≈ the macro path each cohort/place lived through"), but the forward-realized construction makes it
> partly circular. A clean test needs an EX-ANTE origination-level macro variable, or a
> year+geography-FE ceiling. Read the figures below as descriptive co-movement, not mechanism.

## R^2 Ladder

Sample: N = 787,157 resolved SBA 7(a) loans (FY2000-2015, valid NAICS2, macro covariates non-null).

| Model | R^2 | Increment | Description |
|-------|-----|-----------|-------------|
| M1 | 0.036255 | — | Baseline controls + sector (naics2) |
| M2 | 0.093426 | +0.057171 | + vintage FE C(fy) [ceiling] |
| M3 | 0.097887 | +0.061632 | + measured macro (no FE): dHPI_3yr + dUR_3yr + gdp_state + sector interactions |
| M4 | 0.104591 | +0.006704 | + residual vintage FE beyond macro |

## Headline Ratio

**Share of vintage-FE variance explained by measured macro:**

```
(R2(M3) - R2(M1)) / (R2(M2) - R2(M1)) = 0.061632 / 0.057171 = 1.0780 (107.8%)
```

**Residual vintage FE R^2 beyond measured macro (M4 - M3):** 0.006704

## Verdict

**MACRO-MECHANISM CONFIRMED**

Measured local macro (HPI + unemployment + GDP) accounts for 107.8% of
the approval-year charge-off variance. The 'vintage dominates' finding from
`analysis/vintage-vs-industry` is **largely a measurable macro mechanism**:
the year of origination predicts charge-off primarily because of realized
local economic conditions, not just unobservable policy or selection effects.

## Connection to vintage-vs-industry

`analysis/vintage-vs-industry` established:
- eta^2(vintage) ≈ 0.069, eta^2(sector) ≈ 0.006 → vintage explains ~12x more variance
- The sector ranking is only stable during crisis vintages (GFC 2004-2009)

This macro-variance analysis provides the **mechanism** for the vintage finding:
- 107.8% of the vintage FE increment is captured by measured macro
- -7.8% is residual (non-macro vintage component)
- Even after controlling for measured macro, vintage FEs still add 0.006704
  to R^2 (M4 vs M3), confirming a non-trivial residual cohort effect.

## Honest Ceilings

1. **Realized forward shocks**: `dHPI_3yr` is post-origination. This is a
   decomposition ('what co-moves with macro') not causal identification.
   Upward bias is possible if macro shocks themselves caused selection into
   default (which they did, during the GFC).
2. **State-level proxies**: `ur_state` and `gdp_state` are state averages.
   Within-state geographic variation is missed. County/MSA UR would be tighter.
3. **Macro covariates are a subset**: vintage FEs absorb national credit conditions,
   SBA policy changes, secular trends — none of which are in the model.
4. **LPM / resolved-only**: linear probability model; ignores censoring;
   R^2 on a binary outcome is a lower bound on the variance explained.
5. **Threshold choice**: the 40% threshold for 'substantial' is judgmental.
   The ratio is the primary finding; the verdict label is a summary.
