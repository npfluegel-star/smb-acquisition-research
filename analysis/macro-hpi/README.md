# Analysis: Macro HPI vs Sector Crisis Amplification

## Hypotheses (stated before running)

**H1-HPI-GRADIENT** Post-origination house-price declines (hpi_chg_3yr < 0)
strongly predict SBA 7(a) charge-off.  The charge-off rate rises monotonically as
the 3-year HPI change falls below zero, with the gradient steepest for
property-exposed sectors: Real Estate (naics2=53), Construction (23), Finance (52).

**H2-HPI-ABSORBS** The Real Estate and Finance sector×crisis interaction
coefficients (from the sector-vintage analysis) shrink substantially when
hpi_chg_3yr is added to the model — supporting MACRO (house-price collapse) over
SECTOR-UNDERWRITING as the primary mechanism.

**Disconfirming scenarios (stated upfront):**
- **(D1)** If hpi_chg_3yr is weak or insignificant, house-price declines are not
  the operative charge-off mechanism and the underwriting / sector-selection channel
  dominates.
- **(D2)** If adding hpi_chg_3yr barely shrinks the RE(53) and Finance(52) crisis
  interactions, the 'crisis amplifier' is not primarily a house-price mechanism.

## Results

**H1 is CONFIRMED; H2 is DISCONFIRMED.**

House-price declines strongly and significantly predict charge-off (coef=-0.149,
p<0.001), with a monotonic gradient from 38.5% charge-off (HPI change <-20%) down
to 8.3% (HPI change >+20%).  The gradient is steepest for Real Estate and Finance.

However, controlling for hpi_chg_3yr barely shrinks the RE(53) and Finance(52)
crisis×interaction coefficients: RE shrinks by only 1.7% (0.1439 → 0.1414) and
Finance by 1.9% (0.1306 → 0.1281).  The sector 'crisis amplification' identified
in sector-vintage analysis is NOT primarily a house-price-collapse mechanism.
Something else — sector-specific underwriting laxity, demand collapse, or credit
standards — drives the differential amplification.

## Method

Linear probability model (OLS via pyfixest) on resolved SBA 7(a) loans,
FY2000-2015, valid 2-digit NAICS, non-null bankname, project state with HPI
coverage for both approval year and approval year + 3.

**HPI merge:** FHFA all-transactions state HPI aggregated to annual means (mean of
4 quarterly observations).  hpi_chg_3yr = mean_hpi[state, fy+3] / mean_hpi[state, fy] - 1.
crisis = 1 if approval FY in 2005-2009.  SEs: CRV1 clustered by lender.

**Models:**
- M1: `chgoff ~ hpi_chg_3yr + C(naics2) + log_approval + C(term_bucket) + C(collateral) + C(revolver) | fy`
- M2_without_hpi: `chgoff ~ C(naics2)*crisis + log_approval + ...controls... | fy`
- M2_with_hpi: same + `hpi_chg_3yr`

**Determinism:** coef/SE rounded to 6 dp; t = coef/SE and p recomputed from those
rounded values (suppresses pyfixest's iterative-demeaner floating-point jitter).

## Outputs

| File | Description |
|------|-------------|
| `chargeoff_by_hpi_change.csv` | Charge-off rate by HPI-change bin (overall + RE/Construction/Finance) |
| `hpi_regressions.csv` | Coefficient table: M1, M2_without_hpi, M2_with_hpi |
| `model_summary.txt` | N, key coefficients, shrinkage headline |
| `summary.md` | Full narrative (HPI gradient, macro-vs-underwriting verdict, objections) |
