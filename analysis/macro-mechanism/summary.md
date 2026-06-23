# Macro Mechanism Test — Summary

> **CROSSCHECK CORRECTION (2026-06-23) — the "~66% = largely MACRO" headline is OVERSTATED.** A
> critic showed the absorption is mostly **mechanical between-year collinearity**: crisis vintages
> (2005–09) *are* when HPI fell nationally, so `C(naics2):dHPI_3yr` proxies `C(naics2):crisis` (the
> fy FE removes only ~2.4% of the between-year dHPI signal). On **clean within-year cross-locality**
> variation the absorption collapses to **~3%** (≈ the rejected scalar's 1.8%). The companion
> `analysis/macro-triplediff` confirms the nuance: a genuine local-macro channel **does** exist
> (triple-diff with locality FE: harder-hit places amplified property defaults more — RE φ=−0.28,
> Construction −0.26, Accommodation −0.14, all p<0.001; sand states AZ/FL/NV/CA **+14.4pp**), but it
> explains a **modest** share, and the cross-time loadings are **GFC-specific for Real Estate /
> Construction** (out-of-GFC ratios −0.46 / 0.09) while durable for Finance/Accommodation. **Honest
> verdict: macro local shocks contribute materially but do NOT dominate the sector crisis-
> amplification on clean identification — both macro and underwriting/demand matter, sector-
> heterogeneously.** The 66% figures below are inflated by collinearity; read with this correction.

## Headline: Absorption Results

### MSA-Primary (geo_res='msa')

**N = 754,402 loans** (MSA-covered, dHPI_3yr non-null)

| Sector | delta_A0 | delta_A1 | % Absorbed |
|--------|----------|----------|------------|
| RE (53) | 0.148298 | 0.029231 | 80.29% |
| Construction (23) | 0.095625 | 0.033720 | 64.74% |
| Finance (52) | 0.131458 | 0.065890 | 49.88% |
| Accommodation (72) | 0.066226 | 0.021187 | 68.01% |

**Average absorption (MSA): 65.73%**

Joint Wald p on sector:crisis in A1 (MSA): 0.000000

### Full Sample

**N = 787,132 loans** (all geo with dHPI_3yr non-null)

| Sector | delta_A0 | delta_A1 | % Absorbed |
|--------|----------|----------|------------|
| RE (53) | 0.144386 | 0.023803 | 83.51% |
| Construction (23) | 0.092199 | 0.030815 | 66.58% |
| Finance (52) | 0.129972 | 0.063506 | 51.14% |
| Accommodation (72) | 0.063653 | 0.019922 | 68.70% |

**Average absorption (full): 67.48%**

## Macro Coefficients (A1)

| Variable | Sample | Coef | SE | t | p |
|----------|--------|------|----|---|---|
| dHPI_3yr | full | -0.040538 | 0.010750 | -3.771 | 0.000163 |
| dUR_3yr | full | 0.014329 | 0.002932 | 4.887 | 0.000001 |
| dHPI_3yr | msa | -0.039269 | 0.011030 | -3.560 | 0.000371 |
| dUR_3yr | msa | 0.014388 | 0.002997 | 4.801 | 0.000002 |

## Context and Caveats

**Comparison with prior analyses:**
- `analysis/sector-vintage`: established the sector x crisis interaction
  (RE, Finance, Construction amplify in crisis vintage).
- `analysis/macro-hpi`: state-scalar HPI absorbed ~1.8% of the interaction
  (disconfirmed — scalar shock orthogonal to sector-specific interaction by construction).
- This analysis: sector x county/MSA HPI shock, same interaction order.

**Honest ceiling on absorption estimates:**

1. `dHPI_3yr` is a REALIZED post-origination shock (not ex-ante). Including
   it decomposes the outcome into 'what co-moved with local price shocks'
   vs 'residual', not a causal effect. This is a DECOMPOSITION WITH A
   LABELED RESIDUAL.
2. `dUR_3yr` is state-level, not MSA-level — imprecise for within-state variation.
3. dHPI coverage: ~90% overall; MSA subsample has better coverage by
   construction (MSA-assigned loans have FHFA HPI).
4. LPM on resolved-only loans; ignores censoring.
5. Sector-specific confounders (underwriting standards, borrower quality,
   demand shifts) are not fully controlled.

## Verdict (MSA-primary): MACRO TRANSMISSION

The sector x local-shock interaction absorbs a substantial fraction of
the sector x crisis dummy, consistent with macro (house-price) transmission.
