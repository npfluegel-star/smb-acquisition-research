# Sector x Crisis Interaction: Does the GFC Amplify Sector Risk Differences?

## Hypothesis

**C1 (Crisis-Amplifier form):** Sector differences in SBA 7(a) charge-off probability
are *larger* for crisis-vintage loans (approved FY 2005-2009) than for calm-vintage loans
(approved FY 2000-2004 or FY 2010-2015).  Cyclical and discretionary sectors —
Accommodation & Food Services, Retail Trade, Real Estate & Rental/Leasing, Construction —
are expected to exhibit significantly positive crisis-interaction coefficients in a linear
probability model that absorbs vintage fixed effects.  The cross-sector spread of
charge-off rates (max-minus-min and SD across 2-digit NAICS sectors) is expected to be
visibly wider in crisis vintages than in calm vintages.

**Prediction (confirmable):**
- `crisis_interaction_coef > 0` and statistically significant (p < 0.05) for several
  cyclical sectors.
- The model-free cross-sector spread (max-min of per-sector charge-off rates) is wider in
  crisis vintages than calm vintages.

**Disconfirming result:**
- Interaction coefficients are ~0 across all sectors: sector risk is *stable* and not
  crisis-amplified.  Sector ranking is a durable predictor regardless of macro timing,
  consistent with the Spearman rank-stability finding (rho ~ 0.9 in GFC vintages and
  also in calm vintages from `vintage-vs-industry`).
- Cross-sector spread is not materially wider in crisis vintages: any interaction found in
  the model is an artefact of controlling for collateral/term composition that differs by
  sector and vintage.

## Method

**Data:** SBA 7(a) loans, resolved (PIF or CHGOFF), approved FY 2000-2015, valid 2-digit
NAICS, non-null lender (bankname).  Built via DuckDB from `sba_7a.parquet`.

**Outcome:** `chgoff = 1` if status_norm = 'CHGOFF', else 0.

**Crisis indicator:** `crisis = 1` if approval FY in 2005-2009, else 0.  This is a
*proxy* for GFC exposure — it conflates origination into the credit boom (2005-2007) with
origination at the GFC onset (2008-2009).

**LPM specification:**
```
chgoff ~ C(naics2)*crisis + log_approval + C(term_bucket) + C(collateral) + C(revolver) | fy
```
- `| fy` = vintage fixed effects (absorbed via within-transformation in pyfixest).
- `fy` FE absorbs the crisis *main* effect (crisis is a deterministic function of fy).
- The `C(naics2):crisis` interaction terms are identified within-fy across-sector variation.
- Reference sector: naics2 = '62' (Health Care & Social Assistance).
- Standard errors: CRV1 clustered by lender.
- Fitted with pyfixest `feols()`.

**Determinism:** coef and std_err rounded to 6 decimal places; t = coef/se and
p = 2 * scipy.stats.norm.sf(|t|) derived from rounded values (suppresses pyfixest's
iterative-demeaner floating-point jitter).

**Model-free check:** Per-sector charge-off rates computed separately for crisis vs calm
vintages, without any model covariates.  The cross-sector spread (max-min and SD) is
compared across regimes.

## Outputs

| File | Description |
|------|-------------|
| `interaction_coefficients.csv` | One row per non-reference sector: base coef (calm vs Health Care), crisis interaction coef/SE/t/p, implied crisis effect. Sorted by crisis_interaction_coef desc. |
| `sector_spread_by_vintage.csv` | Model-free per-sector rates for crisis vs calm vintages, with amplification = rate_crisis - rate_calm. Sorted by naics2. |
| `model_summary.txt` | N obs/lenders, cross-sector spread stats, top amplifiers, caveats. |
| `summary.md` | Narrative findings, connection to prior Spearman finding, objections. |

## Limitations

1. **LPM, not hazard:** Coefficients are percentage-point differences in charge-off
   probability, not hazard ratios.  The hazard model in `analysis/hazard-model` is the
   censoring-correct complement.
2. **crisis = approval-FY 2005-2009:** A proxy for GFC exposure.  Loans approved 2005-2007
   were originated into the credit boom and many had not yet defaulted by cycle peak;
   loans approved 2008-2009 faced immediate GFC headwinds.  This cohort definition
   conflates the two.
3. **Resolved-only:** Active and in-flight loans are excluded; ignores right-censoring.
4. **Multiple testing:** ~23 sectors are tested simultaneously.  Bonferroni-adjusted alpha
   ~0.002; interpret nominally-significant interactions cautiously.
5. **bankname = current assignee**, not necessarily the originating lender.
