# Summary: Sector Differences ARE Crisis-Amplified in SBA 7(a) Lending

## Key Finding

The C1 crisis-amplifier hypothesis is **strongly confirmed**.  The cross-sector spread
of SBA 7(a) charge-off rates is nearly 3x wider in crisis vintages (FY 2005-2009) than in
calm vintages, and 19 of 23 two-digit NAICS sectors show statistically significant positive
crisis-interaction coefficients — most surviving Bonferroni correction.

## Cross-Sector Spread: Crisis vs Calm

| Regime | Max-min spread | SD across sectors |
|--------|---------------|------------------|
| Calm (FY 2000-2004 / 2010-2015) | 0.0738 | 0.0172 |
| Crisis (FY 2005-2009) | 0.2093 | 0.0528 |

The crisis-vintage spread is **2.8x wider** (max-min: 0.209 vs 0.074) and the sector SD
is **3.1x larger** (0.053 vs 0.017).  This is confirmed both model-free (raw per-sector
charge-off rates) and in the LPM with controls for vintage fixed effects, loan size, term,
collateral and revolving status.

In absolute terms: Health Care (naics2=62) charged off at 13.8% in crisis vintages vs 4.7%
in calm; Real Estate (53) at 32.4% vs 6.6%; Finance & Insurance (52) at 29.5% vs 6.1%.
Every sector amplified, but some amplified far more.

## The 3 Most Amplifying Sectors

| Rank | Sector | Crisis interaction coef | SE | t | p | Implied crisis effect vs Health Care |
|------|--------|------------------------|------|------|-------|--------------------------------------|
| 1 | 53 Real Estate & Rental/Leasing | +0.1443 | 0.0146 | 9.87 | <0.001 | +0.163 |
| 2 | 52 Finance & Insurance | +0.1308 | 0.0069 | 18.85 | <0.001 | +0.138 |
| 3 | 55 Mgmt of Companies | +0.1095 | 0.0579 | 1.89 | 0.059 | +0.115 |

Real Estate and Finance & Insurance are the canonical GFC epicentres and top the ranking.
The Mgmt of Companies sector (naics2=55) has only 260 resolved loans and misses p<0.05
(just barely; t=1.89, p=0.059).

**19 of 23 sectors** have significant positive crisis interactions (p < 0.05).  After
Bonferroni correction (alpha ~ 0.0022 for 23 tests), 19 of 23 **still** survive — the
effect is large and not a multiple-testing artefact.

Only two sectors show negative crisis interactions: Agriculture (naics2=11, p=0.162, not
significant) and Mining/Oil & Gas (naics2=21, p=0.021, weakly significant negative).  Both
are commodity-driven and less directly exposed to the credit-cycle boom.

## Connection to the Prior Spearman Rank-Stability Finding

The `vintage-vs-industry` analysis found Spearman rank correlation between each vintage-year's
sector ranking and the pooled ranking was approximately rho ~ 0.9 in GFC vintages and ~ 0
in calm vintages.  That finding is now interpretable through the crisis-amplifier lens:

- In **crisis vintages**, sector differences are large and internally consistent (high rho)
  because the GFC hit cyclical/credit-sensitive sectors hard and uniformly; the ranking is
  stable because the signal is strong.
- In **calm vintages**, sector differences are small (the 0.074 max-min spread is modest)
  and the ranking is noisy (rho ~ 0) precisely because there is little cross-sector
  differentiation to rank stably.

The C1 crisis-amplifier framing unifies both findings: sector is a *dormant* risk factor in
calm vintages (small absolute differences, unstable ranking) and an *activated* risk factor
in crisis vintages (large differences, stable ranking).

## Reframing C1

The prior claim "sector is a stable predictor" should be restated as:

> **Sector is a crisis-conditional predictor.**  In calm conditions, NAICS2 explains
> little charge-off variance and the ranking is noisy (rho ~ 0).  Under GFC-style stress,
> sector becomes a dominant predictor (3x wider spread, 19/23 sectors significantly
> amplified), with Real Estate and Finance & Insurance amplifying most strongly.

## Strongest Objections

1. **LPM, not hazard.**  The LPM imposes linear treatment of a bounded binary outcome and
   does not account for censoring.  The hazard model in `analysis/hazard-model` is the
   censoring-correct complement; sector hazard ratios there (1.07-1.94 in calm periods)
   are likely understated for crisis vintages.

2. **'crisis' = approval-FY 2005-2009 conflates two regimes.**  Loans approved 2005-2007
   were originated into the credit boom -- many had not yet defaulted at cycle peak and
   benefited from strong collateral valuations.  Loans approved 2008-2009 faced immediate
   GFC headwinds.  The crisis dummy is a proxy for cohort-level GFC exposure, not a clean
   instrument; a year-by-year interaction (or a post-2007 sub-sample) would sharpen this.
   **[Crosscheck 2026-06-22 — the deeper identification limit:** the `sector×crisis`
   interaction is observationally equivalent under (a) *macro* GFC stress amplifying sector
   risk differentially, and (b) *boom-era underwriting laxity that was sector-specific* (looser
   2005-2009 origination standards, more so for Real Estate/Finance than Health Care).  Both
   produce the same positive interaction; the `fy` FE removes year averages but cannot separate
   them.  So this is rigorous evidence that sector differences are **far larger among
   crisis-vintage cohorts** — but it does NOT establish a *macro* mechanism over a
   sector-specific-underwriting one.  Read the "amplification" as a cohort fact, not a causal
   macro claim.  (Robustness, same crosscheck: excluding small sectors (n_crisis<500) the
   max-min spread *widens* to ~3.85×, so the 2.8× headline is conservative, not artifact-driven;
   and every sector — incl. Ag/Mining — amplifies in *absolute* terms, the negative interactions
   being only *relative to the Health Care reference*.)**]**

3. **Lender-clustered SEs but resolved-only ignores censoring.**  Excluding active loans
   biases estimates if crisis-vintage loans have differential censoring by sector (e.g.,
   some sectors have longer maturities and fewer resolved loans).  The amplification
   estimates should be read as lower bounds for sectors with higher active-loan shares.

4. **Multiple testing.**  23 sectors tested simultaneously.  Nominal alpha=0.05 would
   expect ~1 false positive; we find 19 positives, so the multiple-testing concern is minor
   here, but note that naics2=55 (Mgmt of Companies, p=0.059) and naics2=92 (Public
   Administration, p=0.346) do not survive even nominal correction.

5. **bankname is the current assignee**, not the originating lender.  Post-GFC loan sales
   and SBA purchase of defaulted guaranteed portions may shift bankname in ways correlated
   with charge-off; lender-clustered SEs may not capture origination-lender risk.
