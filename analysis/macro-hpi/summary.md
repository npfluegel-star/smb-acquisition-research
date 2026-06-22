# Summary: HPI Shock Predicts Charge-Off, But Does NOT Explain Sector Crisis Amplification

> **CROSSCHECK CORRECTION (2026-06-22) — retract the "does NOT explain" conclusion.** A critic
> showed the absorption test is **under-specified**: a *scalar* state-level `hpi_chg_3yr` (with year
> FE absorbing the national HPI path) is nearly orthogonal *by construction* to a **sector-specific**
> `C(naics2):crisis` interaction, so the ~1.8% shrinkage is the mechanically-expected result
> **regardless** of whether house prices drive RE's amplification. The spec therefore **cannot**
> adjudicate "macro vs underwriting." What stands: (1) `hpi_chg_3yr` strongly predicts charge-off
> *levels* (coef −0.149, p<0.001; HPI<−20% → 38.5% charge-off, RE 48.7%) — solid; (2) the claim that
> the crisis amplification is "not a house-price story" is **NOT supported** and is withdrawn. The
> proper test (a follow-up) needs `hpi_chg_3yr × C(naics2)` and/or `× crisis` interactions, or a
> sand-state (AZ/FL/NV/CA) concentration analysis. Treat the body below as the levels result only.

## The Macro-vs-Underwriting Question

The `sector-vintage` analysis found that Real Estate (naics2=53) and Finance &
Insurance (naics2=52) have the largest positive crisis x sector interaction
coefficients (+0.144 and +0.131 respectively), meaning these sectors charged off
far more in FY2005-2009 cohorts than Health Care (the reference).  The open question
was: is this a **macro** story (GFC house-price collapse disproportionately hurting
RE/Finance borrowers) or a **sector-underwriting** story (lax origination standards
during 2005-2009 that were sector-specific)?

**Verdict: predominantly sector-underwriting (or demand-collapse), not macro HPI.**

## The HPI Gradient (H1: CONFIRMED)

Post-origination 3-year HPI change strongly predicts charge-off.  The gradient
is monotonic and large:

| HPI-change bin | N loans | Overall charge-off | RE (53) | Finance (52) |
|---|---|---|---|---|
| < -20% | 54,222 | 38.5% | 48.7% | 42.9% |
| -20% to -10% | 71,061 | 25.4% | 35.4% | 30.2% |
| -10% to 0% | 150,972 | 18.8% | 23.8% | 20.5% |
| 0% to +10% | 156,424 | 12.0% | 12.3% | 13.7% |
| +10% to +20% | 149,128 | 8.4% | 7.4% | 7.1% |
| > +20% | 208,939 | 8.3% | 7.6% | 7.6% |

The LPM coefficient on hpi_chg_3yr is **-0.149 (SE=0.015, p<0.001)** -- each 10 pp
decline in state-level HPI over the 3 years following loan origination is associated
with approximately **1.5 pp higher charge-off probability**, conditional on vintage FE,
sector, loan size, term, collateral, and revolving status.

Real Estate and Finance are steeper than the average (both exceed 40% charge-off
in the worst-HPI bin vs 38.5% overall), confirming that property-exposed sectors
amplify the HPI shock.

## HPI Does NOT Absorb the Sector Crisis Interaction (H2: DISCONFIRMED)

When hpi_chg_3yr is added to the crisis-interaction model, the RE and Finance
crisis x sector interaction coefficients barely move:

| Sector | M2_without_hpi | M2_with_hpi | Shrinkage |
|---|---|---|---|
| Real Estate (53) | +0.1439 | +0.1414 | **1.7%** |
| Finance & Insurance (52) | +0.1306 | +0.1281 | **1.9%** |
| Average | -- | -- | **1.8%** |

The hpi_chg_3yr coefficient in M2_with_hpi is **-0.147 (SE=0.015, p<0.001)** --
it enters significantly -- yet it absorbs essentially none of the sector x crisis
amplification.

**Interpretation:** The sector-crisis amplification identified in the sector-vintage
analysis is not operating through the house-price channel captured by state-level HPI.
The GFC-era excess charge-off in RE and Finance cohorts reflects something orthogonal
to the realized state HPI path: likely sector-specific origination quality (lax
underwriting of commercial RE and small-finance loans during 2005-2009) or
sector-specific demand collapse (commercial RE vacancy, credit market freeze for
Finance borrowers) that is not captured by residential HPI.

## Connection to sector-vintage Open Question

The `sector-vintage` analysis flagged the observational equivalence problem: the
sector x crisis interaction is consistent with either (a) macro GFC stress
disproportionately hitting RE/Finance, or (b) boom-era underwriting laxity that was
sector-specific.  This HPI analysis adjudicates: **the macro-HPI channel cannot
account for the amplification** (only 1.8% absorbed), pointing toward
sector-specific underwriting or demand-collapse as the primary driver.

This is NOT conclusive -- the state-level HPI may mismeasure the loan-level price
exposure -- but it is the sharpest available test with the data in hand.

## Strongest Objections

1. **State-level HPI mismeasures loan-level exposure.** Rural SBA borrowers in a
   state may have had very different local price dynamics than MSA borrowers; the
   state-level average conflates them.  MSA-level HPI (FHFA's MSA series) would
   provide a sharper test.  If the true loan-level HPI shock has greater variance
   than the state average, the 1.8% absorption figure understates the macro
   contribution.

2. **hpi_chg_3yr is the REALIZED forward shock -- a decomposition, not a causal
   estimate.** Including post-origination HPI changes conditions on a future
   variable correlated with the business cycle; it does not establish that ex-ante
   house-price expectations drove origination decisions.  The model partitions
   realized default into a component that co-moves with subsequent HPI and a
   residual -- but the residual could still be caused by the GFC through non-HPI
   channels (credit supply, employment, demand).

3. **LPM with vintage FE.** The linear probability model imposes additivity; logit
   would allow more flexible interaction of hpi_chg_3yr with sector.  The fy fixed
   effects absorb the average HPI path each year, so hpi_chg_3yr is identified
   from cross-state variation within a vintage -- a reasonably clean source of
   variation, but states that declined more may differ on unobservables.

4. **Resolved-only.** Active and cancelled loans are excluded.  If crisis-vintage
   RE/Finance loans have longer maturities (more not yet resolved), the sample
   is a selected subset -- though the direction of bias is unclear.

5. **State HPI is endogenous to local demand.** States where SBA borrowers
   had worse business outcomes (which causes defaults) may have also experienced
   house-price declines (because unemployment and demand weakness cause both).
   The coefficient on hpi_chg_3yr may partially reflect the local macro environment
   rather than a pure house-price transmission channel.
