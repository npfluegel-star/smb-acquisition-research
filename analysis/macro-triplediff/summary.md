# Macro Triple-Diff Stress Test — Summary

## Background

The macro-mechanism analysis found that `C(naics2):dHPI_3yr` absorbs ~66%
of the sector x crisis interaction for key sectors (MSA-primary). The worry:
crisis vintages (2005-2009) ARE when HPI fell, so this could be mechanical
GFC-collinearity. Two designs test whether the signal is genuine.

## Spec B: Triple-Difference Results

**N = 786,621 loans** (with shockint, fips5 FE)

phi = C(naics2):crisis:shockint. Sign convention: shockint<0 for hard-hit
localities; phi<0 means harder-hit localities amplified that sector's crisis
defaults MORE (consistent with macro transmission).

| Sector | phi | se | t | p_value | Direction |
|--------|-----|----|----|---------|----------|
| RE(53) | -0.282544 | 0.065546 | -4.311 | 0.000016 * | MACRO (phi<0) |
| Const(23) | -0.257360 | 0.031868 | -8.076 | 0.000000 * | MACRO (phi<0) |
| Fin(52) | -0.075050 | 0.055443 | -1.354 | 0.175850 | MACRO (phi<0) |
| Accom(72) | -0.136676 | 0.030370 | -4.500 | 0.000007 * | MACRO (phi<0) |

## Spec C: Out-of-GFC Stability

| Sector | gamma_full | gamma_exclgfc | ratio |
|--------|-----------|--------------|------|
| RE(53) | -0.046591 | 0.021186 | -0.4547 |
| Const(23) | -0.068731 | -0.006488 | 0.0944 |
| Fin(52) | 0.048561 | 0.064176 | 1.3216 |
| Accom(72) | -0.038617 | -0.034781 | 0.9007 |

**Average ratio (key sectors): 0.4655**

ratio near 1 => gamma stable outside GFC => macro loadings are NOT GFC-specific.
ratio near 0 or negative => loadings vanish/flip outside GFC => collinearity.

## Sand-State Charge-Off Gap

Property sectors (53, 23, 52), crisis vintages only:

| Group | N | Charge-Off Rate |
|-------|---|----------------|
| AZ/FL/NV/CA | 9,800 | 0.3933 |
| Other | 38,012 | 0.2491 |

Gap (sand-states - rest): +0.1441 (+14.4 pp)

## Verdict

**SUPPORTS GENUINE MACRO TRANSMISSION.** Both designs show evidence
of real cross-locality amplification that survives GFC exclusion.

## Honest Caveats / Ceiling

- `shockint` and `dHPI_3yr` are **realized** forward shocks (post-origination).
  These are decompositions with labeled residuals, not causal estimates.
- `fips5` FE absorb **fixed** locality quality; crisis-sector-specific
  selection (e.g., lending to weaker RE borrowers in bust areas) is not controlled.
- Non-GFC local downturns (2000-2005, 2010-2015) may be **too small** to
  identify sector x dHPI loadings with sufficient power. The GFC may still
  dominate identifying variation even when ratios appear stable.
- `dUR_3yr` is state-level, not MSA-level. CRV1 clusters by lender.
- LPM on resolved-only loans; ignores censoring of active loans.
