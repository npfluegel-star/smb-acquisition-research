# DML Heterogeneous Effects of Local House-Price Shock on Charge-Off

## Hypothesis

After ML-partialling of confounders (loan size, guarantee fraction,
interest rate, NAICS sector, term, collateral, fiscal year), the
**DML ATE of dHPI_3yr on charge-off is negative and significant**:
larger house-price declines (more negative dHPI_3yr) predict higher
charge-off rates. This should be close to the LPM coefficient from
`analysis/macro-hpi` (~-0.149) and `analysis/macro-mechanism` (~-0.041).

Heterogeneous effects (CATE) should be **largest in magnitude for
property-exposed sectors**: Real Estate (53) and Construction (23),
with Finance (52) and Accommodation (72) also above-average.
Larger loans may show stronger sensitivity due to collateral leverage.

## Disconfirming Evidence

**DISCONFIRM** = DML ATE near zero or positive:
the LPM coefficient was a linearity artifact or omitted-variable bias,
and Ridge (penalized-linear, NOT Ridge (penalized-linear, NOT flexible ML)) nuisance reveals no conditional association between
local house-price shocks and charge-off probability.

**ALSO DISCONFIRM** = flat CATEs across sectors: the sector x HPI
heterogeneity in the LPM was absorbing sector fixed-effects in the
nuisance, not genuine heterogeneous price sensitivity.

## Honest Framing: Conditional Association, Not Causal Effect

`dHPI_3yr` is the **realized 3-year forward house-price change**
post-origination — not a randomized or exogenous shock. The DML
estimator is consistent under **unconfoundedness** (no unmeasured
confounders). This assumption is strong here:

- Local economic downturns that cause defaults also depress house prices
  (mutual causation, not pure treatment effect).
- Only **resolved** loans (PIF or CHGOFF) — censored loans excluded.
- **Selection**: SBA 7(a) borrowers are a selected subsample.
- **Subsample**: 200,000 loans from ~787k (seeded).

All estimates should be read as **conditional associations under
unconfoundedness**, not as causal estimates.

## Method

- **T** = `dHPI_3yr` (continuous local house-price shock, 3yr forward)
- **Y** = `chgoff` (0/1 binary outcome)
- **X** (heterogeneity) = NAICS2 one-hot + loan-size quartile
- **W** (controls) = log_approval, guarantee_fraction, init_rate,
  term_bucket, collateral, revolver, fy (all one-hot encoded)

LinearDML(`model_y=Ridge`, `model_t=Ridge`,
`random_state=0`, `cv=1`) for ATE with cv=1 plug-in inference (NOT cross-fitted DML; with Ridge nuisance ~= regularized-OLS partialling).

Heterogeneous CATEs computed via LinearDML subgroup-average inference
(`LinearDML.ate_inference(X=X_sub)`) for each NAICS2 sector and
loan-size quartile. The LinearDML final stage is a linear regression on X,
so CATE = X @ beta; subgroup averages are computed analytically.

**Determinism notes**: cv=1 (no cross-fitting) is used because Ridge.fit()
on fold subsets is non-deterministic on macOS ARM via Accelerate BLAS.
CausalForestDML is not used because GRF Cython code is non-deterministic
on macOS ARM even with n_jobs=1 and random_state=0.

## Data

- SBA 7(a) resolved loans, FY2000-2015, valid 2-digit NAICS
- Geo: `geo_crosswalk.parquet` (projectstate x projectcounty -> fips5)
- Macro: `macro_panel.parquet` (fips5, year -> dHPI_3yr)
- Subsample: 200,000 loans, `random_state=42`, stratified by chgoff

## Outputs

- `dml_ate.csv` — DML ATE with SE, CI, p-value
- `cate_by_group.csv` — Heterogeneous CATE by NAICS2 sector + loan-size
- `model_summary.txt` — Narrative vs LPM; heterogeneity summary
- `summary.md` — ATE + CATE with honest caveats
