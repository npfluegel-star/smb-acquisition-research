# Macro Downturn Stress Model

## Hypothesis

Local macro shocks (dHPI_3yr, dUR_3yr) are strong predictors of
SBA 7(a) charge-off levels (dHPI_3yr coef ~-0.039, dUR_3yr ~+0.014,
p<0.001 from the macro-mechanism analysis). A logit model fit on these
shocks can translate a grid of policy-style unemployment x house-price
shocks into predicted portfolio charge-off rates.

**Predicted charge-off rises materially under stress.** A GFC-analog
(+6pp UR / -30% HPI) should roughly reproduce the observed GFC-era
charge-off rate (~22% CIF for 2005-2009 cohorts, ~31% for FY2007
resolved loans) as a GFC-ANCHORED VALIDATION.

## Disconfirming

**DISCONFIRM = the stress grid DOES NOT reproduce GFC-era charge-off.**

If the GFC-analog scenario cannot reproduce the observed GFC-era outcome
within ~5pp, the macro elasticities do not extrapolate to crisis
magnitudes. This would indicate that: (a) the shock specification is
inadequate; (b) nonlinear amplification not captured by the logit;
or (c) selection/censoring bias in the resolved-only sample.

## Method

1. **Logit model**: `chgoff ~ dHPI_3yr + dUR_3yr + C(naics2)`
   `+ log_approval + C(term_bucket) + C(collateral) + C(revolver)`
   Fit on resolved SBA 7(a) FY2000-2015 loans with non-null dHPI_3yr
   (identical loan-geo-macro join to `analysis/macro-mechanism`).
   No FY fixed effects — removed so macro shocks carry identification.

2. **Stress grid**: additive counterfactual — each loan's realized
   `dHPI_3yr` and `dUR_3yr` are shifted by the shock amount. This means
   each cell asks: 'what if every county had its actual 3yr macro
   outcome shifted by X pp?' Predicted portfolio charge-off = mean
   predicted probability across all estimation-sample loans.

3. **Acquisition portfolio**: same model applied to a reweighted
   subsample matching the FY2018+ 'Change of Ownership' sector mix.
   Acquisition loans concentrate in Accommodation/Food (72), Retail
   (44/45), Other Services (81) — different from the full book.

## Outputs

- `stress_grid.csv` — full-book predicted charge-off by UR x HPI shock
- `acquisition_stress.csv` — acquisition-mix predicted charge-off grid
- `model_summary.txt` — base-case vs GFC-analog; elasticities; verdict
- `summary.md` — grids, validation, caveats

## Honest ceilings

- **Realized-shock model**: elasticities are co-movement, not causal.
- **GFC-anchored**: estimated THROUGH the GFC; scenarios are analogs.
- **Resolved-only**: excludes active loans (censoring bias).
- **Acquisition mix**: FY2018+ COO only; pre-2018 mix unobservable.
- **Extreme-shock clipping**: logit bounded [0,1]; tail behavior
  may not extrapolate beyond GFC magnitudes.
