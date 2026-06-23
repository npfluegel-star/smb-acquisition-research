# External validation — our SBA 7(a) charge-off estimates vs the published record

**Question (OPEN_QUESTIONS #8):** do our FOIA-derived figures match SBA's own published statistics
and the academic literature? **Answer: yes, once the DEFINITIONS are aligned** — the apparent gaps
are all definitional (annual-%-of-UPB vs lifetime-cumulative; charge-off vs default vs purchase vs
subsidy; snapshot vs fully-seasoned cohort; resolved-only vs censoring-corrected).

## Our estimates (see our_estimates.csv, regenerated from the FOIA parquet)
- Overall resolved charge-off, FY2000–2015: **14.4%** (lifetime cumulative, resolved-only).
- Vintage curve (resolved): FY2000 5.2% → FY2003 10.0% → FY2005 19.0% → FY2006 26.5% →
  **FY2007 31.6% (peak)** → FY2008 26.1% → FY2009 12.2% → FY2010 7.5%.
- Censoring-correct lifetime CIF (Aalen-Johansen): pooled **13.5%**; GFC cohort (2005–09) **22.5%**
  (10yr 21.6%); calm cohorts 5–9%; 1991–99 1.6%.

## Reconciliation table

| Our metric | Our value | Published benchmark | Source (tier) | Definitional alignment |
|---|---|---|---|---|
| Overall lifetime resolved charge-off | **14.4%** | "1 in 6" (~16.7%) SBA loans failed 2006–2015 | trade/commercial *(indicative)* | Same ballpark; both lifetime-cumulative over a crisis-inclusive window. |
| Annual charge-off (NOT our metric) | — | **2–4%/yr** normal; **~12%** FY2008 (% of UPB) | SBA Loss Report *(authoritative)* | Our 14.4% is **lifetime cumulative**, not annual — the single biggest reconciliation point; not directly comparable. |
| SBA "purchase rate" | — | **~2.8%/yr** of outstanding (2016–22) | CBO/Fed *(authoritative)* | Purchase = guarantee honored that year; a different, annual, flow metric. |
| FY2007 cohort, fully seasoned | **31.6%** | **15–20% by 2012** (5-yr snapshot) | trade *(indicative)*; SBA $2.04B peak charge-off FY2010 *(authoritative, dollar)* | Ours is 15+ yrs seasoned; published is a 5-yr snapshot → ours higher as expected. |
| Time-to-default shape | median ~4.3 yr; CIF plateaus ~yr 8 | default hazard **peaks ~year 2**, then declines | Glennon & Nigro 2005 *(academic)* | Consistent: early-concentrated default; our charge-off lags default by the liquidation lag. |
| Risk level vs other lending | sector 8–19%; vintage-dominated | 7(a) default "comparable to a large % of loans at larger banks" | Glennon & Nigro 2005 *(academic)* | Consistent order of magnitude. |
| Sector pattern | RE/Finance/Construction high; restaurants ~avg | restaurants 12–15%, construction 7–10%, 504/RE-secured 2–4% | trade *(indicative)* | Directionally consistent; note our restaurant finding (≈average, not worst) is a genuine departure from the folk figure. |
| Recovery (implied) | charge-off ≠ full loss | overall recovery 30–50%; RE collateral 60–80% | trade/SBA *(mixed)* | Consistent with our severity caveat (charge-off overstates net loss). |

## The four definitional gaps (the crux)
1. **Annual vs lifetime-cumulative.** SBA's headline 2–4% is an *annual* charge-off as % of UPB; ours
   is the *lifetime* share of a cohort that ever charges off. These differ by ~an order of magnitude
   by construction — comparing them directly is the most common error.
2. **Charge-off vs default vs purchase vs subsidy.** SBA/CBO track *default* (60+ dpd, larger pool),
   *purchase* (guarantee claim paid), *charge-off* (written off post-liquidation), and *subsidy*
   (budgetary). Ours is charge-off. Purchase (~2.8%/yr) ≠ our lifetime charge-off.
3. **Snapshot vs fully-seasoned.** Published crisis figures (15–20% by 2012) are 5-yr snapshots;
   our 31.6% FY2007 is 15+ yrs seasoned, so ours is necessarily higher and is the *ultimate* figure.
4. **Resolved-only vs censoring-corrected.** Our resolved-only 14.4% is slightly above the
   censoring-correct lifetime CIF (13.5%) — the expected small upward bias from dropping still-open
   loans (we report both and lead with the CIF where it matters).

## Verdict
Our estimates are **credible and consistent with the public record.** No published figure
contradicts ours once aligned on definition; the authoritative anchors (SBA dollar charge-offs
peaking FY2010, ~12% FY2008 annual, Glennon-Nigro's year-2 hazard peak, ~2.8% annual purchase rate)
all corroborate the *shape and magnitude* of our cohort/vintage story. **Source-tier caveat:** the
SBA Loss Report, GAO, CBO, and Glennon-Nigro (2005) are authoritative; the "1 in 6", "15–20% by
2012", and sector percentages come from commercial/trade write-ups and are treated as *indicative*
corroboration only, not load-bearing.

## Sources
- SBA Loan Program Performance Report / SBA Loss Report (sba.gov); SBA 7(a)/504 Activity Reports (data.sba.gov).
- GAO-01-1095R, GAO-04-9, GAO-07-769, GAO-20-618 (7(a) subsidy/performance); CBO Federal Credit estimates.
- Glennon, D. & Nigro, P. (2005), "Measuring the Default Risk of Small Business Loans: A Survival
  Analysis Approach," *J. Money, Credit & Banking* 37(5):923–947.
- Indicative (commercial/press): Crestmont Capital, Wilary Winn, CNN (2009). Treated as non-authoritative.
