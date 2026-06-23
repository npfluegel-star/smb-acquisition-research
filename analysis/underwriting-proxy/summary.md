# Underwriting Proxy Horse-Race — Summary

## Results

**N = 787,132 loans** (identical sample across all four models)

| Sector | M0 delta | M_macro % absorbed | M_lax % absorbed | M_both % absorbed |
|--------|----------|-------------------|-----------------|------------------|
| RE(53) | 0.144386 | 83.51% | 2.50% | 91.72% |
| Const(23) | 0.092199 | 66.58% | 2.51% | 72.99% |
| Fin(52) | 0.129972 | 51.14% | -3.77% | 57.83% |
| Accom(72) | 0.063653 | 68.70% | -5.37% | 56.21% |

**Average (key sectors): macro=67.48%, lax=-1.03%, both=69.69%**

## Context: Macro-Mechanism Crosscheck

The `analysis/macro-mechanism` analysis found only modest absorption
(~3% average on the MSA-primary specification) of the sector x crisis
interaction when conditioning on local price shocks (`C(naics2):dHPI_3yr`,
`C(naics2):dUR_3yr`). The large sector:crisis residual motivates this
underwriting-proxy test.

This analysis asks: does the residual reflect **sector-specific boom-era
underwriting laxity**? The laxity index captures observable loan-structure
looseness (approval size, term length, collateral, revolving status, rate)
at the sector x year level.

## Verdict

**The measured laxity proxy adds little beyond macro.** The sector:crisis
amplification is not well-explained by observable origination structure.
The residual likely reflects unobserved underwriting practices, borrower
selection endogenous to sector-specific demand, or structural factors
not captured by loan-level observables.

## Honest Ceiling on This Analysis

1. **Endogeneity**: The laxity index is computed from the same resolved
   cohort used in the LPMs (not all originations). Sectors with higher
   demand attract borrowers who also prefer revolving/longer-term loans,
   conflating supply laxity with demand mix.
2. **Coarse proxies**: Term length, collateral, revolving status, and
   approval size reflect both lender standards and borrower characteristics.
   They are not clean supply-side instruments.
3. **init_rate coverage**: ~50% of loans have missing initial rate data,
   reducing the signal from the rate component.
4. **Resolved-only**: Ignores censoring; active loans may differ
   systematically from resolved loans.
5. **LPM**: Binary outcome with OLS; nonlinear effects (logit/probit)
   could yield different absorption estimates.
6. **Observational**: No causal identification of laxity effect;
   sector x year cell averages absorb all within-cell variation.
