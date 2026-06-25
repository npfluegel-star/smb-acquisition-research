# Bartik (Shift-Share) IV: Does Local Employment Shock Causally Raise SBA Charge-Off?

## Hypothesis

Local employment declines **causally** raise SBA 7(a) charge-off rates.
The Bartik instrument — a linear combination of base-year (2003) state sector
employment shares weighted by national (leave-one-out) sector employment growth
— provides plausibly exogenous variation in local employment conditions.
2SLS identifies the causal effect **under share-exogeneity**
(Goldsmith-Pinkham-Sorkin-Swift 2020).

The expected pattern:
- **First stage F > 10**: Bartik predicts local employment well
  (states with more manufacturing/construction employment in 2003 were
  harder-hit by national sector employment declines 2004-2012).
- **2SLS near OLS**: if endogeneity is modest, 2SLS and OLS should be similar.
- **Survives GFC exclusion**: the causal relationship persists outside 2008-2010,
  not purely a crisis artifact.

## Disconfirming Evidence (checked up front)

- **D1 — Weak first stage** (F < 10): 2SLS estimates are unreliable.
- **D2 — GFC collapse**: 2SLS effect vanishes or reverses when excluding 2008-2010,
  meaning identification comes entirely from the GFC — not a general causal relationship.
- **D3 — Wrong sign**: employment growth raises charge-off (contradicts macro-stress).
- **D4 — Share endogeneity (GPSS critique)**: 2003 sector shares are correlated
  with SBA borrower risk in ways that violate the exclusion restriction.
  States with more construction/real-estate employment in 2003 may have had
  more SBA real-estate loans accumulating — share-exogeneity fails.

## Method

### Bartik Instrument Construction

```
share_sk = emp_sk,2003 / emp_s,2003          (base-year sector share)
g_k(-s),t = (nat_emp_k,t - emp_sk,t) / (nat_emp_k,2003 - emp_sk,2003)  (LOO growth)
B_st = sum_k[ share_sk * g_k(-s),t ]         (Bartik instrument)
```

Leave-one-out growth excludes state s from the national total when computing
g_k(-s),t — this prevents mechanical correlation between the instrument and
the outcome through state s's own employment (Borusyak-Hull-Jaravel 2022).

### 2SLS Specification

```
OLS:  sba_chargeoff_rate_st ~ A_st + year_FE  [clustered by state]
2SLS: sba_chargeoff_rate_st ~ [A_st ~ B_st] + year_FE  [clustered by state]
First stage: A_st ~ B_st + year_FE
```

- `A_st` = `emp_s,t / emp_s,2003` (state total employment index relative to 2003)
- SBA charge-off rate: at-risk denominator panel (approval FY2000-2015, calendar-year
  charge-off date), same construction as `analysis/bds-benchmark/`.
- SE: clustered by state (51 clusters).

### Rotemberg Weights

Sector k's contribution to cross-state Bartik variance:
`alpha_k = sum_s(share_sk^2 * Var_t[g_k(-s),t])`
Normalized Rotemberg weights reveal which sectors drive identification
(GPSS 2020 Appendix B). Sectors with high weights are the 'movers'
that should be scrutinized for exclusion restriction violations.

## Identification Caveats (HONEST)

1. **Share endogeneity**: 2003 sector shares predate the analysis but are
   NOT random. States with more construction/real-estate employment in 2003
   may have had more SBA real-estate-exposed lending. The GPSS critique
   applies directly: if SBA lenders were already expanding construction
   lending in 2003, shares predict future SBA risk directly, violating
   exclusion.
2. **Exclusion restriction**: National sector employment trends affect SBA
   charge-off only through local employment (not through input costs,
   credit supply, or SBA program changes). Unlikely to hold perfectly.
3. **State-level aggregation**: 51 states is a small panel; year FE absorbs
   aggregate trends. Clustering by state is appropriate but reduces power.
4. **GFC dominance**: 2008-2010 likely supplies most identifying variation.
   The GFC was a national shock, not driven by pre-existing sector mix —
   but this is exactly when the exclusion restriction is most strained
   (many national factors hit simultaneously).
5. **NAICS vintage mismatch**: CBP uses NAICS2002/2007/2012 depending on
   year. Sector definitions shift slightly across vintages; the 19-sector
   aggregation largely harmonizes these differences.

## Files

| File | Description |
|------|-------------|
| `fetch_cbp.py` | Pull CBP state×sector EMP for 2003-2012 (cache-first) |
| `fit_bartik.py` | Construct instrument; estimate 2SLS; write outputs |
| `bartik_iv_estimates.csv` | Main IV/OLS/first-stage estimates |
| `rotemberg_weights.csv` | Sector identification weights |
| `model_summary.txt` | Honest identification verdict |
| `summary.md` | Estimates + GPSS caveats |
