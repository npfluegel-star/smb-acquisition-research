# Macro Triple-Diff Stress Test

## Hypothesis

The macro-mechanism analysis (`analysis/macro-mechanism`) found that sector x
local-shock interactions (`C(naics2):dHPI_3yr`) absorb approximately 66% of
the sector x crisis dummy interaction. **Genuine MACRO transmission** predicts:

**(B) Triple-diff:** Within crisis years, *harder-hit localities* should amplify
property/cyclical sector defaults MORE. Specifically, the triple interaction
`C(naics2):crisis:shockint` (phi) should be **negative** for RE(53)/Construction(23)/
Finance(52) — since `shockint` is negative for hard-hit places, phi<0 means
'harder local shock => more sector amplification.' With `fips5` FE absorbing
fixed locality quality, this is **within-crisis cross-locality identification**.

**(C) Out-of-GFC stability:** The sector x dHPI loadings (gamma_s) estimated
on **non-GFC years** (dropping fy 2006-2009) should be similar to full-sample
loadings. `ratio = gamma_exclgfc / gamma_full` near 1 means the loadings
reflect stable cross-time co-movement, not GFC-specific variation.

## Disconfirming Evidence

**DISCONFIRM = GFC-collinearity:** The ~66% absorption is a re-parameterization
artifact because crisis years ARE when HPI fell, not genuine cross-locality signal.

Signs of disconfirmation:
- **(B)** phi ~ 0 for property/cyclical sectors (no within-crisis locality gradient)
- **(C)** gamma ratios << 0.5 for key sectors (loadings vanish outside GFC)

Either would support interpreting the macro-mechanism finding as GFC-collinearity.

## Method

### SPEC B (Triple Difference)

```
shockint per fips5 = min(dHPI_3yr) over approval years 2006-2010
sand_state = 1 if projectstate in {AZ, FL, NV, CA}
chgoff ~ C(naics2)*crisis + C(naics2):crisis:shockint
       + C(naics2):shockint + crisis:shockint + X | fips5
```

- `fips5` FE absorb time-invariant locality quality
- **Sign convention:** shockint < 0 for hard-hit places; phi < 0 means
  harder-hit localities amplified that sector more (MACRO signal)

### SPEC C (Out-of-GFC Stability)

```
chgoff ~ C(naics2)*crisis + C(naics2):dHPI_3yr + C(naics2):dUR_3yr
       + dHPI_3yr + dUR_3yr + X | fy
```

Fit on (i) full sample (fy 2000-2015), (ii) GFC-excluded (drop fy 2006-2009).
`ratio = gamma_exclgfc / gamma_full`.

- Controls X: `log_approval + C(term_bucket) + C(collateral) + C(revolver)`
- SE: CRV1 clustered by lender
- Deterministic: round coef/SE to 6dp before deriving t/p

## Outputs

- `triple_diff_coefs.csv` — phi (sector x crisis x shockint) for all sectors
- `nongfc_stability.csv` — gamma_full / gamma_exclgfc / ratio per sector
- `sand_state.csv` — charge-off rates sand-states vs rest (property sectors, crisis)
- `model_summary.txt` — verdict: genuine macro vs GFC-collinearity
- `summary.md` — narrative results with caveats
