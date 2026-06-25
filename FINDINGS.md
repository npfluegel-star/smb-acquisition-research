# FINDINGS — append-only, dated, evidence-tiered

Discipline (CLAUDE.md §6): each entry states the claim, its evidence tier (`[PRIMARY]` /
`[PRACTITIONER]` / `[INFERRED]`), the supporting source(s) with verified citation, the
method/sample, and the **strongest objection**. A finding with no stated objection is not done.

---

## 2026-06-22 — SBA 7(a) charge-off rates: industry matters ~2.3×, but loan vintage dominates; restaurants are not the death trap

**Claim.** Among resolved SBA 7(a) loans approved FY2000–2015 (n=815,101; overall charge-off
rate **14.4%**), charge-off rates vary across 2-digit NAICS by roughly **8%→19% (~2.3×)** —
highest in Real Estate (18.8%), Retail (~17%), Wholesale (17%), Construction (16%); lowest in
Health Care (8.0%) and Agriculture (7.6%). **Accommodation & Food Services (restaurants) is
average at 15.0%**, contradicting the folk belief that it is the riskiest sector. The genuine
high-loss pockets are finance/real-estate intermediaries (credit-intermediation / loan-broker
activities NAICS 5223: **39%**; Real-Estate Agents 5312: 29%). Separately, **loan vintage dominates industry**:
resolved charge-off rate by approval year runs ~1% (early-1990s) → **31.6% (FY2007, GFC peak)**
→ ~5.5% (FY2012–13) — a ~10× spread, far larger than the cross-industry spread.

**Evidence tier.** `[PRIMARY]` source data (SBA official FOIA loan-level records) +
`[INFERRED]` (our computation).

**Source (verified live 2026-06-22).** SBA 7(a)/504 FOIA loan data,
https://data.sba.gov/dataset/7-a-504-foia , snapshot `asof-260331`. Per-file sha256 in
`data/raw/MANIFEST.json`. Dataset card: `data/cards/sba-7a-504-foia.md`.

**Method/sample.** 7(a) only; resolved-only (`chargeoff_rate = CHGOFF/(PIF+CHGOFF)`, status
whitespace-normalized — raw paid-in-full code is `P I F`, and raw status codes do NOT match
the published data dictionary). Primary cut restricted to approval FY2000–2015 to limit
right-censoring (FY2016+ loans are heavily still-`CURR`: up to 98% for FY2025). Fully
reproducible: `analysis/chargeoff-by-naics/analyze_chargeoff.py`; outputs
`chargeoff_by_naics2.csv`, `chargeoff_by_naics4.csv`, `cohort_sensitivity.csv`; narrative in
that folder's `summary.md`.

**Strongest objection.** (1) *Selection* — these are SBA-guaranteed borrowers who passed
lender + SBA underwriting, not all SMBs; charge-off ≠ population failure rate. (2) *Charge-off
≠ business closure* — it is a lender/SBA accounting event. (3) *Vintage confound* — the
high-charge-off sectors (mortgage/RE brokers) are concentrated in the 2005–2007 boom, so the
industry signal is partly GFC-vintage composition; a clean industry estimate needs vintage
controls. (4) *Use of proceeds unseparated* — acquisition vs startup vs working capital are
mixed (`businessage` only collected from FY2018), so this is not yet an *acquisition*-risk
estimate.

---

## 2026-06-22 — Loan vintage dominates industry ~12×; the industry ranking is a crisis phenomenon; and frequency ≠ severity (Real Estate flips)

**Claim.** On the same 7(a) resolved FY2000–2015 universe (N=800,105): (a) **Loan vintage
explains ~12× as much loan-level charge-off variance as 2-digit sector** (eta²: year 0.0691
vs sector 0.0057). (b) The sector charge-off **ranking is not stable across vintages** — it is
strongly imposed in GFC-era cohorts (Spearman ρ≈0.85–0.92 for 2004–2009) but weak/negative in
calm years (ρ −0.22 to 0.25 in 2000–01, 2013, 2015); median ρ=0.45. Industry mainly
differentiates sectors when a downturn hits. (c) **Frequency ≠ severity:** ranking sectors by
*dollar-weighted* loss reshuffles them — **Retail (45) is worst** (10.2% of dollars lost; its
failed loans are nearly as large as its successful ones, size ratio 0.90), while **Real Estate
(53)**, which has the *highest count default rate (18.8%)*, has one of the *lowest*
dollar-weighted losses (5.6%) — not from collateral (median loss-given-charge-off is the
highest, 0.90) but because **the RE loans that fail are small** (median charged-off $35K vs
paid-in-full $75K, ratio 0.47). Health Care is safest on every lens.

**Evidence tier.** `[PRIMARY]` (SBA FOIA loan-level data) + `[INFERRED]` (our computation).

**Source.** As above — SBA 7(a)/504 FOIA, snapshot `asof-260331`,
https://data.sba.gov/dataset/7-a-504-foia ; `data/raw/MANIFEST.json`.

**Method/sample.** eta² variance decomposition for the binary charge-off outcome by year vs
sector; vintage-adjusted sector effect `Σ_y n_sy(rate_sy−rate_y)/Σ_y n_sy`; Spearman of
yearly vs pooled sector rankings; dollar-weighted charge-off `Σchargeoff$/Σapproval$` and
**median** loss-given-charge-off (mean is outlier-distorted — one retail record had charge-off
≈9,109× approval). Reproducible: `analysis/vintage-vs-industry/analyze.py` (+ 3 CSVs, summary).

**Strongest objection.** eta² is descriptive (bounds how much sector *alone* explains; ignores
loan-level covariates and any sector×vintage interaction, which the crisis-concentrated rank
stability shows is large). Dollar-weighted loss ≠ lender economics (ignores the SBA guarantee
split, recovery timing, fees; `grosschargeoffamount` includes accrued interest). Selection,
charge-off≠closure, and use-of-proceeds caveats carry over from the prior finding.

---

## 2026-06-22 — Survival view: charge-offs hit early (median 51 months); censoring-correct lifetime charge-off is 13.5% (FY2000–15), slightly below the resolved-only 14.4%; vintage & sector orderings hold

**Claim.** Using true event dates and treating still-open loans as right-censored (competing
risks, charge-off vs paid-in-full): (a) **charge-offs occur earlier than payoffs** — median 51
months to charge-off (IQR 35–75) vs 70 to payoff — and the charge-off cumulative incidence
plateaus by ~year 8. (b) **Pooled FY2000–2015 lifetime charge-off incidence is 13.5%** (8.3% by
5yr, 12.7% by 10yr) — close to and **slightly below** the resolved-only point estimate of
14.4%, because resolved-only drops still-current survivors and thereby modestly *overstates*
charge-off. (c) The **vintage effect** is stark in incidence terms: GFC-cohort (FY2005–09) 10-yr
charge-off CIF is **21.6%** vs ~5–7% for calm cohorts. (d) The **sector ordering survives**
censoring correction: Real Estate 16.9% / Finance 15.4% / Information 15.7% (high) vs Health
Care 6.7% / Agriculture 5.8% (low), 10-yr CIF.

**Evidence tier.** `[PRIMARY]` (SBA FOIA event-level data) + `[INFERRED]` (our computation).

**Source.** SBA 7(a) FOIA, snapshot `asof-260331`, https://data.sba.gov/dataset/7-a-504-foia ;
`data/raw/MANIFEST.json`, parquet `data/parquet/MANIFEST_parquet.json`.

**Method/sample.** Nonparametric cause-specific cumulative incidence (Aalen-Johansen) on the
risk set (PIF + CHGOFF + CENSORED; never/partly-funded dropped); duration = approval→terminal
date (`%m/%d/%Y`). Deterministic numpy estimator **cross-checked against
`lifelines.AalenJohansenFitter`** (sector 62: 0.0758 = 0.0758). Reproducible:
`analysis/survival/km_competing_risks.py` (+ 3 CSVs + figure + summary). *[VERIFIED] Kaplan &
Meier 1958; Fine & Gray 1999; see docs/METHODS.md.*

**Strongest objection.** Aalen-Johansen assumes non-informative censoring within the cut, but
boom- vs bust-era `CURR` loans differ (mitigated by vintage stratification; covariate models
next). 10-yr CIF right-truncates lifetime charge-off for long-term real-estate-secured loans.
t=0 is approval, not disbursement (`firstdisbursementdate` often missing). Selection and
charge-off≠closure ceilings persist — the Wisconsin entity-resolution phase (C4) is what
actually tests the proxy.

---

## 2026-06-22 — Geographic base rates: Wisconsin is a low-charge-off state (10yr CIF 8.1% vs ~12.7% national), well below Midwest peer Illinois (16.3%)

**Claim.** SBA 7(a) charge-off cumulative incidence (FY2000–2015 risk set, by borrower
`projectstate`) varies widely across states. **Wisconsin: 10-yr charge-off CIF 8.1%**
(resolved-only rate 9.3%, n=21,422) — roughly **36% below the ~12.7% national** 10-yr CIF and
below Midwest peers (Minnesota 8.6%, Mississippi 10.3%, **Illinois 16.3%**). A provisional
rural-vs-urban proxy shows rural **lower** (7.2%) than urban (12.9%), the *opposite* of the
thin-market hypothesis — almost certainly a NAICS/vintage composition artifact (rural states
skew to lower-charge-off Agriculture), not a true urbanization effect.

**Evidence tier.** `[PRIMARY]` (SBA FOIA) + `[INFERRED]` (our Aalen-Johansen computation).

**Source.** SBA 7(a) FOIA, snapshot `asof-260331`; `data/raw/MANIFEST.json`. Reproducible:
`analysis/geography/analyze_geography.py` (state_base_rates.csv, metro_vs_nonmetro.csv).
Built via the cub `/cub-do` loop (job `geo-base-rates-001`, reviewer done @0.93).

**Method/sample.** Same risk set + deterministic Aalen-Johansen estimator as
`analysis/survival`; resolved-only rate = CHGOFF/(CHGOFF+PIF) per state; thin-cell flag n<100.

**Strongest objection.** `projectstate` is *project location*, not the buyer's residence or the
lending market; the rural/urban split is a **coarse hardcoded state-group proxy** (no CBSA
crosswalk yet — Phase 5). State differences are **not** vintage- or industry-adjusted, so WI's
low rate may reflect its sector mix (less GFC-exposed real-estate/finance lending) rather than
geography per se — a covariate-adjusted (Cox/cloglog) state effect is the honest next step.
This is an **all-7(a)** base rate, not acquisition-specific (see the acquisition-subset cut).

---

## 2026-06-22 — SCOPE CORRECTION + acquisition cut: acquisitions ("change of ownership") charge off LESS than startups/existing — but FY2018+ only and ~70% censored (provisional)

**Scope correction (applies to ALL earlier findings):** the use-of-proceeds flag that
identifies an acquisition (`businessage = 'Change of Ownership'`) exists **only from FY2018**;
pre-2018 `businessage` is firm-age buckets, not use-of-proceeds. Therefore every earlier finding
on FY2000–2015 cohorts is an **all-7(a) base rate** (acquisition + startup + working-capital
mixed), NOT acquisition-specific. The wedge's acquisition angle is established here (provisionally)
and, definitively, only by the Wisconsin entity-resolution phase (C4).

**Claim.** Among FY2018+ 7(a) loans, charge-off cumulative incidence (Aalen-Johansen,
censoring-aware) is **lowest for acquisitions** at every horizon: 3-yr CIF **acquisition 0.5%**
vs **existing 1.6%** vs **startup/new 2.0%** (5-yr: 1.9% / 3.9% / 4.9%). The most-mature cohort
(FY2018, 32% censored) shows acquisitions ~0.9% at 3yr, ~half the existing rate. Directionally
**supports** the hypothesis that buying a going concern is safer than a startup.

**Evidence tier.** `[PRIMARY]` (SBA FOIA) + `[INFERRED]` (our computation).

**Source.** SBA 7(a) FOIA `asof-260331`; reproducible `analysis/acquisition-subset/analyze_acquisition.py`
(acquisition_vs_other_cif.csv, by_cohort_year.csv). Built via `/cub-do` job `acq-subset-001`
(reviewer done @0.97).

**Method/sample.** Groups by `businessage` (acquisition='Change of Ownership'; existing;
startup_new); FY2018+ risk set; same deterministic Aalen-Johansen estimator as
`analysis/survival`. Censored share reported per group.

**Strongest objection.** **~70% censoring** — these cohorts are young; a 0.5% 3-yr acquisition
CIF could climb materially as loans season, and the ranking could narrow. Numbers are
**provisional**, not lifetime. Also: post-2018 is a single (calm, pre/post-COVID) macro regime,
so this says nothing about acquisition performance through a downturn; selection and
charge-off≠closure ceilings persist; acquisitions may self-select better borrowers/collateral
(the lower rate may be borrower quality, not the acquisition structure).

---

## 2026-06-22 — Guarantee-net severity: lender bears only ~⅓ of charge-off dollars (taxpayer ~⅔), and the guarantee does NOT re-order sectors

**Claim.** Decomposing gross dollar-weighted charge-off via the SBA guarantee split (FY2000–2015
resolved 7(a), by 2-digit NAICS): the lender bears only **~⅓** of charged-off dollars and the
**taxpayer (SBA guarantee) ~⅔**. E.g. Retail-45 gross 10.2% → **lender 3.1% / taxpayer 7.1%**;
Real Estate-53 5.6% → 1.9% / 3.7%; Health Care-62 4.4% → 1.2% / 3.2%. Because the mean guarantee
fraction is **roughly flat across sectors (0.58–0.70)**, the lender-borne sector ranking is
**nearly identical to the gross ranking** — the guarantee compresses every sector ~proportionally
rather than re-ordering them (the stated disconfirming result *holds*). The guarantee fraction is
policy-driven over time: ~0.70 (FY2000–02), dipping to ~0.59 (FY2006–07 SBA-Express boom),
rebounding to ~0.70 (FY2009–10 Recovery Act 90% guarantees), ~0.63 (FY2011–15).

**Evidence tier.** `[PRIMARY]` (SBA FOIA) + `[INFERRED]` (our computation).

**Source.** SBA 7(a) FOIA `asof-260331`; reproducible `analysis/severity/analyze_severity.py`
(severity_by_sector_net.csv, guarantee_fraction_by_era.csv). Built via `/cub-do` job
`severity-net-001` (reviewer done @0.97; arithmetic verified gross ≈ lender + taxpayer).

**Method/sample.** g = sba_guar_amt/approval_amt clamped [0,1]; taxpayer = Σ g·chargeoff_amt /
Σ approval_amt, lender = Σ (1−g)·chargeoff_amt / Σ approval_amt; FY2000–2015, status PIF/CHGOFF.

**Strongest objection.** **Approximation** — applies the approval-time guarantee % to the
charged-off balance (the true purchase is the guaranteed share of the *outstanding* balance at
default) and ignores **recoveries** (no recovery data → overstates realized net loss for both
parties). Most importantly, this is **lender/taxpayer economics, NOT the buyer's**: the
acquirer's equity loss on a failed deal is entirely unobserved in SBA data — the required-return
model (Phase 2) must supply that from assumptions, not from this table.

---

## 2026-06-22 — RECONCILIATION (integrity fix): the canonical overall 7(a) FY2000–2015 charge-off rate is 14.4% (N=815,101); the earlier 14.6% is the valid-NAICS subset

**Claim.** The two earlier figures are both correct but measure different denominators:
**14.4%** (N=815,101) is ALL resolved FY2000–2015 7(a) loans; **14.6%** (N=800,105) is the same
set restricted to valid 2-digit NAICS. The ~15,000 dropped invalid/blank-NAICS loans charge off
at a *higher* rate, which is why excluding them raised the figure. **The canonical overall base
rate is 14.4%**; the 14.6% should always be labeled "valid-NAICS subset." A single shared cohort
definition now enforces this.

**Evidence tier.** `[INFERRED]` (reconciliation of our own prior computations).

**Source / method.** Canonical predicates centralized in `analysis/_lib/cohort.py` (RESOLVED,
PRIMARY_FY, VALID_NAICS2), imported by both `analysis/chargeoff-by-naics/analyze_chargeoff.py`
and `analysis/vintage-vs-industry/analyze.py`; asserted by `analysis/_lib/cohort_check.py`
(n_resolved=815,101, rate=0.1443). Output-preserving refactor — all prior CSVs byte-identical.
Built via `/cub-do` job `cohort-reconcile-001` (reviewer done @0.93). See the per-folder
`RECONCILIATION.md`.

**Strongest objection.** Choosing all-resolved as "canonical" is a convention; for sector-level
work the valid-NAICS subset is the right denominator, so both numbers remain in use — the fix is
that they are now *labeled* and *defined in one place*, not silently divergent.

---

## 2026-06-22 — Claim C1 reframed to "crisis amplifier" (conditionally confirmed)

**Claim.** C1 in THESIS.md is reframed: sector is not a stable across-the-board survival predictor but a **crisis amplifier**. Evidence (from analysis/vintage-vs-industry): loan vintage explains ~12x the loan-level charge-off variance of sector (eta-squared 0.069 vs 0.006); the sector ranking is stable only in GFC-era vintages (Spearman rho ~0.85-0.92 for 2004-2009) and weak/negative in calm years (median rho 0.45). So sector matters mainly when a downturn hits.

**Evidence tier.** [INFERRED] (reframing of an existing finding; underlying evidence [PRIMARY]+[INFERRED]).

**Strongest objection.** This is a framing change, not new evidence; the additive vintage-adjustment that motivated it has no sector-by-vintage interaction term, so 'crisis amplifier' is descriptive — a fitted interaction model (Phase 1 Cox/cloglog) is the rigorous test.

---

## 2026-06-22 — Phase 2 required-return model: the levered buyer return is dominated by ASSUMPTIONS, not by the one empirical input; "compensation vs alpha" can't be settled from SBA data

**Claim.** A transparent, deterministic buyer equity-return model — combining the *empirical*
default risk (all-7(a) charge-off CIF: 5yr 8.3%) with stated deal-economics assumptions — gives,
at base assumptions (3.0× SDE entry, 10% equity, 11.5% rate, 10-yr term, 0.5×SDE operator
salary, 3% growth, 5-yr hold, no multiple expansion): **survive-IRR ~62%, expected-IRR ~48.7%**
(probability-weighted per-path: (1−p)·survive_irr + p·(−100%)), MOIC-if-survive ~8×, breakeven
exit multiple ~1.25× SDE. **The headline is NOT that number** — it is that the result is dominated
by *assumptions we cannot measure* (entry multiple ~86pp, operator salary ~56pp, SDE growth ~37pp,
horizon/exit ~28–31pp). **[CORRECTED 2026-06-22 via adversarial crosscheck:** the prior version
reported expected-IRR as `(E[MOIC])^(1/H)−1`, which overstates the probability-weighted return at
high p_fail, and wrongly concluded "p_fail barely moves it (~6pp)." With the corrected metric
**p_fail is a major driver — ~31pp range (57% at 3% → 26.5% at the GFC-vintage 22%)** — so failure
risk matters a lot, and the apparent "alpha" collapses toward the benchmark under a downturn
failure rate.**]** The model is an optimistic **ceiling** (omits taxes/capex; treats failure as
only −100% despite SBA personal guarantees; uses seller-marketed multiples; no illiquidity premium).

**Evidence tier.** `[INFERRED]` (a labeled model) built on one `[PRIMARY]`/`[INFERRED]` input
(the survival CIF). **Not a measured or expected return.**

**Source / method.** `analysis/required-return/required_return_model.py` (base_case.csv,
sensitivity_oneway.csv; deterministic, reproduces byte-for-byte). Built via `/cub-do` job
`required-return-001` (reviewer done @0.92; arithmetic independently checked). Method spec +
all assumptions in that folder's README; benchmark = 9% public equity. *[VERIFIED] Kaplan-Schoar
2005 (PME); Asness et al. 2018 (size/quality) — see lit/pe-returns-methodology.md.*

**Strongest objection / honest ceiling.** Claim **C5 (compensation vs alpha) is DISCONFIRMED in
the raw arithmetic** (expected IRR 49% ≫ 9% benchmark) — but that apparent alpha is almost
entirely an artifact of the optimistic omissions (taxes/capex ≈ −10–20pp; no illiquidity premium
≈ −3–5pp; rosy multiples/growth). The honest conclusion is that **C5 cannot be resolved without
calibrated multiples, tax rates, and an SDE time series** — none of which the SBA file contains.
That calibration (BizBuySell + tax/capex modeling) is Phase 5; until then the level is a ceiling,
not an estimate. Also: p_fail is all-7(a), not acquisition-specific.

---

## 2026-06-22 — Phase 3 (WI layer): Wisconsin charge-off runs below national EVEN WITHIN SECTOR — not just a sector-mix story; community/regional lenders dominate and charge off least

**Claim.** The WI SBA 7(a) universe (43,956 loans; 554 lenders; all 72 counties) charges off far
below the nation: **WI 10-yr charge-off CIF 8.1% vs ~12.7% national** (resolved rate 7.1% vs
canonical 14.4%). Crucially this is **not only a sector-mix effect** — WI's largest sectors each
charge off *below their national peers*: Accommodation & Food 9.6% (vs 12.4%), Retail 9.7% (vs
14.4%), Construction 9.7% (vs 14.7%) — pointing to a genuine within-sector geographic/lender
effect. Lending is concentrated in regional/community banks (top 3 — Associated, U.S. Bank, BMO —
≈28% of WI loans, ~6–7% charge-off), and the lowest-charge-off lenders are WI community banks
(Bank First 3.4%, Summit CU 4.0%, Bank Five Nine 5.1%) vs higher rates for some multistate lenders
(UMB 12.0%, Byline 11.7%). WI acquisitions (FY2018+ change-of-ownership) = 1,315 loans (16.6% of
WI FY2018+), 4.7% resolved charge-off but **71% censored → provisional**. Volume concentrates in
Milwaukee (5,504), Waukesha (4,452), Dane (4,211).

**Evidence tier.** `[PRIMARY]` (SBA FOIA) + `[INFERRED]` (our computation).

**Source / method.** `analysis/wisconsin/analyze_wisconsin.py` (5 CSVs; deterministic;
Aalen-Johansen reused from analysis/survival; cohort.py predicates). Built via `/cub-do` job
`wisconsin-overview-002` (reviewer done @0.93).

**Strongest objection.** `projectstate='WI'` is *project location*, not borrower residence or the
lending market; the within-sector gap is **descriptive, not covariate-adjusted** (vintage, loan
size, term, collateral, and lender identity are all confounded — the community-bank concentration
could itself drive the low rate). Selection (SBA-guaranteed only). And the load-bearing one:
**charge-off ≠ business closure** — whether WI's low charge-off reflects genuinely durable
businesses is exactly what the next step (entity resolution to WI registry/parcels) must test.
This analysis defines that target universe (≈44k WI borrowers keyed by borrname+borrcity+county).

---

## 2026-06-22 — Covariate-adjusted hazard model: BOTH the Wisconsin advantage and the sector effect SURVIVE controls (they are not confounds)

**Claim.** A discrete-time complementary-log-log charge-off hazard model (cause-specific; N=1,684,943
loans, 10,790,827 person-periods, 143,075 events; McFadden pseudo-R² 0.635), controlling for
baseline hazard by loan-year, vintage (5-yr buckets), 2-digit NAICS, approval-size quintile, term
bucket, collateral, and revolver: (a) **Wisconsin survives adjustment — adjusted HR 0.74**
[0.71, 0.78], p<0.001 (vs raw ~0.60), so roughly half the WI advantage is loan-mix and **half is a
genuine WI/lender effect**. (b) **The sector effect survives — adjusted HRs (vs Health Care
baseline) span ~1.07 (Mining, ns) to ~1.94 (Wholesale 42) / 1.93 (Real Estate 53) / 1.80
(Accommodation 72)**; the raw ~2.3× spread compresses to ~1.9× but remains large and highly
significant — supporting **C1** net of vintage and structure. (c) **Loan term dominates loan
structure**: HR 0.35 (85–120mo) and **0.18 (>120mo)** vs ≤84mo — long-term (real-estate-secured)
loans are far safer; the largest loans are mildly riskier (Q5 HR 1.13); collateral is weak/ns
(HR 0.97, p=0.098); revolving lines slightly safer (HR 0.86).

**Evidence tier.** `[PRIMARY]` (SBA FOIA) + `[INFERRED]` (our estimation).

**Source / method.** `analysis/hazard-model/fit_hazard.py` (statsmodels GLM Binomial/cloglog on
duckdb-aggregated person-period cells; HC1 robust SE; reference levels documented in
model_summary.txt). Deterministic (NTILE tie + term=0 fixes). Built via `/cub-do` job
`hazard-model-001` (reviewer done @0.88; methodology independently checked). *[VERIFIED] Allison
1982; Prentice & Gloeckler 1978 — see docs/METHODS.md.*

**Strongest objection.** SEs are HC1-robust but **NOT lender-clustered** (a lender's loans aren't
independent → SEs likely understated; clustered/mixed-effects is the follow-up). cloglog assumes a
proportional discrete hazard (the GFC vintage effect is plausibly non-proportional — a
sector×vintage interaction is untested here). Cause-specific (PIF treated as censoring), so HRs are
charge-off-specific, not all-exit. `projectstate='WI'` is project location, not borrower residence,
and lender identity is uncontrolled. Size-quintile is collinear with term/sector. **[Crosscheck
2026-06-22:** a critic argued the WI significance could be an artifact of lender clustering if WI
loans were concentrated in a few lenders — but our `analysis/lenders` result refutes that premise:
**WI has 554 distinct lenders and is *less* concentrated than the national median (HHI 0.039)**, so
clustering would modestly widen the WI SE, not erase a 26%-lower-hazard effect (z=−12.4 survives
even a 3× SE inflation). The clustered-SE computation remains the rigorous follow-up; the *direction
and magnitude* are robust.**]**

---

## 2026-06-22 — C4 (proxy validation): preliminary WI evidence that charge-off ↔ dissolved entity — directionally consistent, but NOT yet validated (scrape blocked; tiny N)

**Claim.** A pilot linkage of sampled WI SBA borrowers to the WI DFI corporate registry gives a
**directional** signal supporting claim C4 (loan outcome tracks business outcome): among the 9
borrowers we could match to a registered entity, **charged-off borrowers were dissolved 4/4 (100%)**
while **paid-in-full borrowers were 2 dissolved / 2 active** (Haldane odds ratio ≈ **9.0** for
charge-off → dissolved). **This is NOT even a statistically significant hint: Fisher exact
p = 0.43** (two-sided) — at N=9 the data are fully consistent with *no association* (OR=1).
**[Added 2026-06-22 via adversarial crosscheck.]** Treat the OR as descriptive only. Moreover,
WI "Administratively Dissolved" usually means *failure to file an annual report*, not business
closure, so even the *direction* of the proxy is uncertain. **This is at most a feasibility
demonstration, not evidence for C4.**

**Evidence tier.** `[PRIMARY]` (WI DFI public registry) + `[INFERRED]` (our match/computation),
but **preliminary**.

**Source / method.** `analysis/wi-entity-resolution/` (select_sample → scrape_dfi → analyze_c4;
`c4_validation.csv`). Sample = 500 CHGOFF + 500 PIF WI borrowers, FY2005–2015; pilot of 120 lookups.

**Strongest objection (why this is NOT yet a validation).** (1) **The scrape does not scale** — WI
DFI returned **HTTP 403 after ~30 requests** (88 of 120 blocked), so only 32 lookups succeeded and
just **9 matched** — far too small for inference. A real validation needs the **bulk DFI file**
(`data/cards/wisconsin-entity-sources.md`), not scraping. (2) **Name matching is lossy** (~25–31%
match rate even among successful lookups): sole proprietors / DBAs / differently-named entities
don't match, so this can only speak to the more-formal-entity subset. (3) "Administratively
Dissolved" can reflect a benign failure-to-file, not a true closure, and we have not yet aligned
**dissolution timing** with charge-off timing. **Net: C4 remains an assumption**; this pilot is a
supporting hint and a proof that the pipeline works — the definitive test awaits the bulk registry.

---

## 2026-06-22 — Lender effects: it's the LENDER, not scale or concentration — a ~10× spread across major lenders; WI's advantage is NOT a concentration story

**Claim.** Lender identity dominates, but neither simple scale nor market concentration explains it.
(a) **Lender scale is non-monotone**: resolved charge-off by lender total-volume bin runs 9.9%
(<50 loans) → 8.8% → 8.5% (500–4999) → **16.6% (5000+)** — the highest-volume lenders are the
*worst*, not the best, so the "scale = experience = safety" story is **disconfirmed**. (b) **Huge
lender heterogeneity**: among the top-30 by volume, 10-yr charge-off CIF spans **Live Oak 2.7% /
Regions 4.2% / Eastern 5.4%** at the low end to **Popular 31.8% / Capital One 30.9% / Bank of Hope
29.8%** at the high end — a ~10× range, consistent with lender-specific underwriting/specialization
(Live Oak is a dedicated SBA lender). (c) **Wisconsin's advantage is NOT a concentration artifact**:
WI is *less* concentrated than the typical state (HHI 0.039, top-5 share 36% vs national median HHI
0.064) — a fragmented 554-lender market — yet has a low 9.3% charge-off. The community-bank-
concentration hypothesis is **disconfirmed**.

**Evidence tier.** `[PRIMARY]` (SBA FOIA) + `[INFERRED]` (our computation).

**Source / method.** `analysis/lenders/analyze_lenders.py` (top_lenders_national.csv, lender_scale.csv,
state_concentration.csv; deterministic; AJ reused). Built via `/cub-do` job `lender-effects-001`
(reviewer done @0.93). Relationship-lending lit: `lit/sba-default-lending.md` (Petersen-Rajan,
Berger-Udell — to verify).

**Strongest objection.** **Descriptive, not causal** — lender mix is confounded with borrower mix,
vintage, geography, and loan structure (the hazard model is the adjusted test; a lender fixed
effect / clustered model is the rigorous follow-up). `bankname` is the *current* assignee, not
necessarily the originator, and secondary-market sales muddy attribution. HHI is computed on loan
*counts*, not dollars. So "it's the lender" is a strong descriptive pattern whose causal share
(lender underwriting vs the borrowers they select) is not identified here. **[Added 2026-06-22 via
adversarial crosscheck:** the *low* anchor is partly a **censoring/young-book artifact** —
Live Oak's mean approval FY is **2020** (only ~1,651 of 17,477 loans are pre-2013, i.e. old enough
to reach the 10-yr horizon), so its 2.7% 10-yr CIF is estimated off a small early cohort and is
**not** established as genuine underwriting skill. The same vintage/censoring skepticism the writeup
applied to the *high* anchors (Capital One/Popular, GFC-era) must apply symmetrically at the low end;
a mature-cohort-only lender comparison is the fix.**]**

---

## 2026-06-22 — Lender FE / clustered SE: the Wisconsin advantage is LARGELY LENDER COMPOSITION (insignificant under lender FE); the sector effect is a robust WITHIN-lender effect

**Claim.** Loan-level linear-probability charge-off regressions (resolved 7(a) FY2000–2015;
N=800,080; 3,925 lender clusters), SEs clustered by lender: **(a) The Wisconsin advantage survives
lender clustering but NOT lender fixed effects.** M1 (vintage FE, no lender FE): WI = **−3.9pp,
p=0.0001**. M2 (+ lender FE): WI = **−1.6pp, p=0.16 (insignificant)** — a ~60% attenuation with the
SE barely changing (so it's real attenuation, not lost power; ~94% power). **Once you control for
*which lender* originated the loan, Wisconsin itself adds little** — WI's low charge-off is
substantially a **lender-composition** effect (it is served by conservative community/regional
banks), not a pure geographic one. (Note this is *composition*, consistent with — not contradicted
by — the earlier finding that WI is *un*concentrated: HHI 0.039.) **(b) The 2-digit-NAICS sector
effect survives BOTH** clustering and lender FE: the spread barely narrows (M1 9.8pp → M2 8.0pp) and
the high-volume sectors stay highly significant (Real Estate 53 +8pp, Retail 44/45, Accommodation 72
all p<0.001 in M2). So sector is a genuine **within-lender** effect, strongly supporting **C1**.

**Evidence tier.** `[PRIMARY]` (SBA FOIA) + `[INFERRED]` (our estimation).

**Source / method.** `analysis/lender-fe/fit_lender_fe.py` (pyfixest LPM; vintage FE [M1] and
vintage+lender FE [M2]; CRV1 cluster on bankname; coefficients.csv, model_summary.txt).
Built via `/cub-do` job `lender-fe-001` (reviewer done @0.97; **adversarial crosscheck run**).

**Strongest objection.** **LPM, not logit** — coefficients are percentage-point differences in
charge-off probability, not hazard ratios; a logit/cloglog could differ at the tails (the
censoring-correct complement is the hazard model). **"Largely lender composition" is partly an
absence-of-evidence read** (p=0.16): the within-lender WI effect is small and imprecise, identified
only from the **238 multi-state lenders** (17,992 of 19,810 WI loans), so it bounds rather than
zeroes the geographic effect. **Resolved-only ignores censoring.** And per the crosscheck, the
"sector survives" claim holds for the **major** sectors but not every small one — **Mining (21)
sign-flips to insignificant under lender FE** (its apparent protection was itself a lender-mix
artifact). `bankname` is the current assignee, not necessarily the originator.

---

## 2026-06-22 — Crisis-amplifier (C1, precise form): the cross-sector charge-off spread is ~2.8–3.9× WIDER among crisis-vintage cohorts, driven by Real Estate/Finance/Construction

**Claim.** Sector matters far more in downturn cohorts. (a) **Model-free:** the cross-sector
charge-off spread (max−min of per-sector resolved rates) is **0.209 for crisis-vintage (approval
FY2005–2009) loans vs 0.074 for calm vintages — ~2.8× wider** (SD 3.1× larger); excluding small
sectors it *widens* to ~3.9× (so the headline is conservative). E.g. Real Estate 6.6%→**32.4%**,
Finance 6.1%→29.5%, Construction 7.7%→26.4%, vs Health Care 4.7%→13.8%. (b) **LPM with
`sector×crisis` interactions + lender-clustered SEs:** **19 of 23 sectors** have a significant
positive crisis interaction (all survive Bonferroni); Real Estate (+14.4pp) and Finance (+13.1pp)
amplify most (p<0.001). **Every sector amplifies in absolute terms**; Agriculture (+5pp) and Mining
(+5pp) amplify *less than the Health-Care reference*, hence their *negative* interaction coefficient
(commodity cycle partly decoupled from the GFC). This is the rigorous, properly-inferred form of
the **C1 "crisis amplifier"** reframe and matches the earlier Spearman result (sector-rank
stability ρ≈0.9 in GFC vintages vs ~0 in calm years).

**Evidence tier.** `[PRIMARY]` (SBA FOIA) + `[INFERRED]` (our estimation).

**Source / method.** `analysis/sector-vintage/fit_sector_vintage.py` (pyfixest LPM,
`chgoff ~ C(naics2)*crisis + controls | fy`, CRV1 cluster on lender; + model-free
sector_spread_by_vintage.csv). N=800,080; 3,925 lender clusters. Built via `/cub-do` job
`sector-vintage-001`; **adversarial crosscheck run** (post-merge).

**Strongest objection (the identification limit, per crosscheck).** The `sector×crisis`
interaction is **observationally equivalent** under (a) *macro* GFC stress amplifying sector risk
and (b) **boom-era underwriting laxity that was sector-specific** (looser 2005–2009 origination,
more so in Real Estate/Finance). Both yield the same coefficient; the `fy` FE removes year
averages but cannot separate them. So this establishes that sector differences are **far larger in
crisis-vintage cohorts** — a *cohort* fact — but **not** a *macro* mechanism over a
sector-specific-underwriting one. Also: LPM (pp, not hazard); `crisis`=approval-FY proxy; resolved-
only (censoring); the negative Ag/Mining interactions are *relative to* Health Care, not absolute
declines.

---

## 2026-06-22 — Causal (Phase 4) NULL: the SBA $150k guarantee-threshold RDD is INVALID (round-number heaping); no credible guarantee effect on charge-off

**Claim.** The cleanest available causal design — a regression discontinuity at the $150,000 SBA
7(a) loan-size threshold, where the guarantee steps 85%→75% — **does not work on SBA data.** (a)
**Manipulation/heaping:** the [$150k,$155k) bin holds **38,671 loans vs ~3,986 in adjacent $5k bins
(9.7× heap)**; McCrary log-density discontinuity −0.63 (p=0.03). $150k is an extreme round-number
focal point, so the RDD smooth-density assumption is decisively violated. (b) **Weak first stage:**
the guarantee only steps ~6pp (not the theoretical 10pp) in the cleanest window (FY2001–2008), since
lenders routinely choose sub-maximum guarantee fractions. (c) **No credible discontinuity:** with the
correct boundary (loans AT $150k get the 85% control rate; treatment = `x>0`) and a donut spec that
drops the heap, the charge-off discontinuity is **+2pp and insignificant** (p=0.15–0.22), robust
across bandwidths and donut. **Net: no identifiable causal effect of the guarantee rate on charge-off
here; SBA loan amounts are too heaped to RDD.** (A useful methodological result that bounds future
causal claims on this data.)

**Evidence tier.** `[PRIMARY]` (SBA FOIA) + `[INFERRED]` (our estimation). An honest NULL/invalid.

**Source / method.** `analysis/rdd-guarantee/fit_rdd.py` (guarantee_by_bin, density_bins,
rdd_estimates [spec=full/donut2.5k]; local-linear WLS, triangular kernel, HC1 SE; McCrary log-density).
Built via `/cub-do` job `rdd-guarantee-001`; **adversarial crosscheck (post-merge)**.

**Strongest objection / correction.** **[Crosscheck 2026-06-22:** the original run mis-assigned the
exact-$150k heap to the treatment side, producing a spurious *negative* "in-the-hypothesized-direction"
estimate (−1.1pp); fixing the boundary (`D=x>0`) + a donut flips it to **positive and insignificant**,
confirming there's nothing there. The conclusion (RDD invalid) was unchanged, but the reported sign was
wrong — caught only by the adversarial critic.**]** Other caveats: multiple nearby SBA thresholds
($350k/$500k/$1M/$5M); guarantee-rule changes over time (Recovery-Act years excluded); loan amount is
endogenous to borrower risk; charge-off ≠ lender loss; resolved-only ignores censoring.

---

## 2026-06-22 — Prediction & a DATA LEAK: SBA charge-off is only MODESTLY predictable from origination features (test AUC 0.61), a GFC-trained model is miscalibrated in calm years — and `term_months` LEAKS the outcome

**Claim (two findings).** (1) **Honest predictive ceiling:** a gradient-boosted model trained on
approval FY2000–2010 and tested out-of-sample on FY2011–2015, using only *origination-time*
features (loan size, guarantee %, interest rate, jobs, NAICS, state, business type, collateral,
revolver, processing method), achieves a **test AUC of just 0.61** (Brier 0.057 vs 0.070 baseline)
— modest discrimination; origination characteristics do **not** sharply forecast which SBA loans
charge off. And the model is **miscalibrated out-of-sample**: trained through the GFC (base rate
~17%), it **over-predicts in every decile** in the calmer FY2011–2015 era (~6% actual) — you cannot
carry a charge-off model across macro regimes, reinforcing vintage dominance. (2) **Data-quality
finding — `term_months` leaks the outcome:** in the SBA FOIA extract, `term_months` reflects the
loan's maturity date *as of the snapshot*, which is **modified during distress/workout** before
formal charge-off. So non-standard term values (61/67/68 mo) carry **~14% charge-off vs 0.11% for
standard terms (84/120/300 mo)** — a 128× gap; `is_non_standard_term` alone gives AUC 0.88, and
including `term_months` inflates the model to a spurious **AUC 0.96** (it collapses to 0.61 when
removed). **Anyone modeling SBA FOIA charge-off MUST exclude `term_months`** (and audit other
snapshot-derived fields). This was caught only by the adversarial crosscheck.

**Evidence tier.** `[PRIMARY]` (SBA FOIA) + `[INFERRED]` (our estimation).

**Source / method.** `analysis/predictive/fit_predictive.py` (sklearn HistGradientBoosting; temporal
split; metrics.csv, calibration.csv, feature_importance.csv, leak_check.csv). Built via `/cub-do`
job `predictive-001`; the `term_months` leak found + proven by the **adversarial cub-critic** (the
first version reported AUC 0.96 and would have shipped a false headline under reviewer-only checks).

**Strongest objection.** Predicts **charge-off, not business closure**; trained/tested on the
**resolved** set (selection on having resolved by the snapshot); the de-leaked AUC 0.61 is still
in-sample to the SBA-guaranteed population; some remaining features (interest rate, guarantee %)
are set by the lender *post-screening* (mild endogeneity, though checked clean for missingness
leakage); lender identity deliberately excluded; a further audit of every snapshot-derived field
for residual leakage is warranted before any production use.

---

## 2026-06-22 — Macro layer: post-origination house-price shocks strongly predict charge-off LEVELS (coef -0.149); the sector "crisis amplification" cannot be adjudicated as macro-vs-underwriting with this spec (crosscheck)

**Claim.** Merging FHFA state HPI onto 7(a) loans (hpi_chg_3yr = the realized 3-year-forward
state house-price change), charge-off rises sharply and monotonically as local house prices fall:
HPI<-20% -> 38.5% charge-off (Real Estate 48.7%, Finance 42.9%); HPI>+20% -> 8.3%. LPM (lender-
clustered, year FE): hpi_chg_3yr coef = -0.149 (SE 0.015, p<0.001) — each 10pp house-price decline
~ +1.5pp charge-off probability. **This is a strong realized-shock predictor of charge-off levels.**
N=790,746 (FY2000-2015, valid state HPI both years).

**Evidence tier.** `[PRIMARY]` (SBA FOIA + FHFA HPI) + `[INFERRED]`.

**Source / method.** `analysis/macro-hpi/fit_macro_hpi.py` (chargeoff_by_hpi_change, hpi_regressions;
FHFA `hpi_at_state.csv`, see data/cards/fhfa-hpi.md). Built via `/cub-do` job `macro-hpi-001`;
adversarial crosscheck.

**Strongest objection / correction.** **[Crosscheck 2026-06-22:** the original write-up claimed the
HPI shock "does NOT explain the sector crisis amplification" (because adding scalar hpi_chg_3yr
shrank the RE/Finance C(naics2):crisis interactions by only ~1.8%). That inference is WITHDRAWN —
the test is under-specified: a scalar state-level HPI term (with year FE absorbing the national HPI
path) is nearly orthogonal *by construction* to a sector-specific crisis interaction, so ~1.8%
shrinkage is mechanically expected whether or not house prices drive RE's amplification. The
macro-vs-underwriting question remains OPEN; the proper test needs hpi_chg_3yr x sector / x crisis
interactions or a sand-state concentration analysis.**]** Also: STATE-level HPI (rural/MSA
mismeasured); hpi_chg_3yr is the *realized* forward shock (a decomposition, partly mechanical/
endogenous — a loan that charged off is in a place/time where prices fell), not an ex-ante
predictor; LPM; resolved-only.

---

## 2026-06-22 — SBA 504 vs 7(a): COMPARABLE charge-off (~12-16% vs 14.4%), not clearly lower — the ranking flips on how liquidation-payoffs are classified (crosscheck)

**Claim.** Bringing the 504 program (real-estate-secured, CDC second lien) in as a comparison asset
class: 504 FY2000-2015 resolved charge-off is **12.4% (if PAIDINFULL(LIQ)=PIF) to 15.7% (if
PAIDINFULL(LIQ)=CHGOFF)**, BRACKETING 7(a)'s 14.4% — so **504 is comparable to, not clearly lower
than, 7(a)**. The more robust sub-results: 504 amplified somewhat LESS in the GFC (2005-09 cohort
CIF ~17.6% vs 7(a) 21.6% under LIQ=PIF), and 504 is materially lower in capital-intensive,
collateral-heavy sectors (Transportation/Warehousing, Wholesale: 7-9pp lower). Also surfaced a
data-pipeline bug.

**Evidence tier.** `[PRIMARY]` (SBA FOIA 504) + `[INFERRED]`.

**Source / method.** `analysis/program-504/analyze_504.py` (cif_504_vs_7a, sector_504_vs_7a;
Aalen-Johansen). Built via `/cub-do` job `program-504-001`; adversarial crosscheck.

**Strongest objection / correction.** **[Crosscheck 2026-06-22:** the original "504 is lower (12.4
vs 14.4%)" headline is NOT robust — it depends entirely on treating PAIDINFULL(LIQ) (a liquidation
workout; 167 carry a charge-off date) as a clean payoff. Reclassifying those 2,813 loans as
charge-offs raises 504 to 15.7%, ABOVE 7(a). Reframed to "comparable, sensitive to the LIQ
definition."**]** Plus a real **data bug found**: `analysis/_ingest/to_parquet.py` mis-maps 504
status codes (504 uses CHARGED-OFF/PAIDINFULL/PREPAIDINFULL, not 7(a)'s CHGOFF/PIF), so the 504
`event`/`t_months` columns in the parquet are wrong (all DROP/CENSORED); analyze_504.py re-derives
events from status_norm+dates as a workaround. **to_parquet.py should be fixed for 504** (logged in
OPEN_QUESTIONS). Other caveats: different borrower/use mix (owner-occupied RE/equipment); guarantee
is on the CDC second lien (different loss structure); smaller N; censoring.

---

## 2026-06-22 — PPP↔7(a) COVID linkage: matched borrowers charge off far less (2.5% vs 8.0%), but ~1/3 is mechanical (immortal-time) and the rest is selection — NOT a causal PPP effect

**Claim.** Linking 7(a) borrowers to the 11.47M PPP loans by normalized name+state: **25.8% of all
7(a) borrowers match, rising to 55% for the 2016-2019 vintage** (loans still active when PPP
launched). In the "alive into COVID" cohort (approved FY2010-2019, not resolved before 2020-03;
N=318,531), **PPP-matched borrowers charge off at 2.51% vs 7.96% unmatched** (raw −5.46pp;
LPM controlled for sector/size/vintage −6.7pp, p<0.001, lender-clustered). **This is NOT evidence
PPP caused survival.** Two biases, both pushing the same way: (1) **immortal-time** — firms that
charged off *during* the PPP window (Apr-2020→May-2021) couldn't apply, mechanically loading the
unmatched arm (~32% of the gap, 1.76pp); (2) **selection** — non-recipients are disproportionately
ineligible / sole-prop / already-distressed. After removing the mechanical component the residual
gap is ≈ −3.7pp; the sign is robust but the magnitude and any causal reading are not.

**Evidence tier.** `[PRIMARY]` (SBA 7(a) + PPP FOIA) + `[INFERRED]`.

**Source / method.** `analysis/ppp-linkage/fit_ppp_linkage.py` (ppp_match_summary, ppp_covid_outcome;
PPP normalized to data/parquet/ppp_borrowers.parquet, see data/cards/ppp-foia.md). Built via
`/cub-do` job `ppp-linkage-001`; adversarial crosscheck.

**Strongest objection / correction.** **[Crosscheck 2026-06-22:** the original framing labeled the
whole gap "selection (pre-COVID health)"; the critic showed a distinct **immortal-time / reverse-
causation** component (failing→couldn't-get-PPP) accounts for ~32% (1.76pp of 5.46pp) — a mechanical
artifact, not confounding. Documented; proper fix is a landmark design surviving past 2021-06-01.**]**
Other objections: name-only match (false negatives via DBA/variant names contaminate the unmatched
arm with real recipients; common-name false positives); charge-off ≠ closure; 7(a) snapshot
asof-260331 partially right-censors post-2020 outcomes. **Even fully cleaned this is observational**
(PPP take-up was near-universal among eligible firms) — no instrument, so no causal claim.

---

## 2026-06-23 — Macro-vs-underwriting (the central open question), decomposed: local house-price/unemployment shocks DO drive sector crisis-amplification, but modestly on clean identification — BOTH macro and underwriting matter, sector-heterogeneously

**Claim.** Bringing a county/MSA-level local macro panel (FHFA HPI cascade + FRED state UR, joined
by FIPS×approval-year) onto the loan spine to adjudicate whether the sector "crisis amplification"
(C1: cross-sector charge-off spread 2.8–3.9× wider in GFC vintages) is MACRO (local shock) or
UNDERWRITING (boom-era sector-specific laxity). **Result is nuanced and honest:** (1) local shocks
are **strong predictors of charge-off LEVELS** — dHPI_3yr coef −0.039 and dUR_3yr +0.014 (both
p<0.001); HPI<−20% → 38.5% charge-off. (2) Entered at the sector-interaction order
(`C(naics2):dHPI`), they appear to absorb ~66% of the sector×crisis dummy — **BUT a crosscheck
showed that is mostly mechanical between-year collinearity** (crisis vintages *are* when HPI fell
nationally); on **clean within-year cross-locality** variation the absorption is only **~3%** (≈ the
rejected scalar's 1.8%). (3) The triple-difference (locality FE) nonetheless finds a **genuine but
modest** local-macro channel: harder-hit places amplified property-sector defaults more (RE
φ=−0.28, Construction −0.26, Accommodation −0.14, all p<0.001; **sand states AZ/FL/NV/CA +14.4pp**),
and it is **GFC-specific for Real Estate/Construction** (out-of-GFC loadings vanish: ratios −0.46 /
0.09) but durable for Finance/Accommodation. **Verdict: neither macro nor underwriting dominates on
clean identification — both contribute, sector-heterogeneously.** Macro is a real, significant
predictor of charge-off levels; it explains only a modest share of the *sector-specific* crisis
amplification, leaving a large sector residual consistent with underwriting/demand.

**Evidence tier.** `[PRIMARY]` (SBA FOIA + FHFA HPI + FRED) + `[INFERRED]`.

**Source / method.** `analysis/macro-mechanism/fit_macro_mechanism.py` (Spec A absorption; N full
787k / MSA 754k), `analysis/macro-triplediff/fit_macro_triplediff.py` (Spec B triple-diff + Spec C
out-of-GFC + sand-state). Macro panel: `analysis/_ingest/build_{geo_crosswalk,macro_panel}.py`
(see data/cards/{geo-crosswalk,macro-panel}.md). Built via `/cub-do` jobs `macro-mechanism-001`,
`macro-triplediff-001`; adversarial crosscheck.

**Strongest objection / correction.** **[Crosscheck 2026-06-23:** the macro-mechanism's
headline "~66% absorption ⇒ largely MACRO" was OVERSTATED — it is mostly between-year collinearity
(`sector:dHPI` proxying `sector:crisis`; fy FE removes only ~2.4% of the between-year dHPI signal).
Clean within-year cross-locality absorption is ~3%. Retracted to "modest macro share; both channels
matter." The triple-diff + out-of-GFC + sand-state evidence is the clean basis.**]** Other ceilings:
forward shocks are **realized** (decomposition with a labeled residual, not causal identification);
fips5 FE absorb fixed but not crisis-sector-specific selection; dUR is state-level; county/MSA HPI
sparse in rural areas (MSA-primary subsample used); the GFC still dominates the identifying
variation (non-GFC local downturns are small), so RE/Construction macro loadings cannot be
distinguished from GFC-specific underwriting; resolved-only; LPM.

---

## 2026-06-23 — Macro layer (cont'd): vintage variance co-moves with the realized local-macro path; observable underwriting structure adds nothing; a GFC-anchored downturn stress tool

**Claim (three results, all honestly bounded).** (1) **Vintage ≈ macro path (descriptive).** In an
R² ladder, measured macro covariates (county/MSA dHPI + state UR + GDP, sector-interacted) account
for ~all of the charge-off variance that raw approval-year fixed effects explain (M2 +vintage-FE R²
+0.057; M3 +measured-macro R² +0.062). So "vintage dominates" (C2) **co-moves almost entirely with
the realized local-macro path each cohort/place experienced** — though, since the shocks are
realized-forward (vintage×place by construction), this is a descriptive re-encoding, not a causal
mechanism. (2) **Observable underwriting structure is NOT the residual.** A boom-era sector laxity
index built from loan structure (term, collateral, revolving, size, rate) absorbs ~0% of the
sector×crisis interaction beyond the macro shock — so the sector amplification residual is
**unobserved** (borrower selection / demand / unrecorded underwriting), not visible loan structure.
(3) **Downturn stress tool.** A logit charge-off model on dHPI/dUR (both p<0.001) gives a usable
GFC-anchored sensitivity: base 14.6% → a +6pp-unemployment / −30%-HPI stress ≈ 35% charge-off (UR
elasticity ~+2pp per +1pp; acquisition portfolio ≈ full book).

**Evidence tier.** `[PRIMARY]` (SBA FOIA + FHFA + FRED) + `[INFERRED]`.

**Source / method.** `analysis/macro-variance/`, `analysis/underwriting-proxy/`,
`analysis/macro-stress/` (built via `/cub-do` jobs macro-variance-001, underwriting-proxy-001,
macro-stress-001; all crosschecked).

**Strongest objection / correction.** **[Crosscheck 2026-06-23, both reframed:** (1) the variance
"108% ⇒ vintage IS macro" overclaim is withdrawn — the realized-forward shocks re-encode
(vintage×place) and capture extra within-vintage geographic variance, so it's descriptive
co-movement, not causal mechanism (clean test needs ex-ante macro or year+geo FE). (3) the stress
model's "GFC-analog VALIDATION" is withdrawn — it's circular (fit on GFC-inclusive data; additive
shocks double-count for already-shocked FY2007 loans, overshooting 35% vs 31.6%); it is a
GFC-anchored reduced-form sensitivity, not an out-of-sample forecast.**]** (2) laxity index is
coarse + endogenous to demand. All resolved-only, LPM/logit, realized-shock ceilings carry over.

---

## 2026-06-23 — C5 (buyer required return), macro-conditioned: compensatory in normal/moderate states but FALLS BELOW public equity under a GFC-analog shock; base case is an optimistic ceiling

**Claim.** Conditioning the buyer required-return model's failure probability on the macro-stress
grid (instead of a single number) and bracketing the modeled expected-IRR against FREE benchmarks
(Stanford GSB Search Fund ~32% IRR upper anchor; Kaplan-Schoar public-equity PME ~9% lower anchor):
the modeled buyer **expected-IRR is macro-state-dependent** — base p_fail 0.083 → 48.7% (clears PME
by +39.7pp); moderate-stress p_fail 0.189 → 31.6% (clears PME, ≈ the search-fund anchor); **GFC-analog
p_fail 0.351 → 5.2%, which falls BELOW PME by −3.8pp.** So the asset class is **compensatory in
normal/moderate states but NOT robustly compensatory in a severe downturn** — the disconfirm
condition (expected return < public equity under stress) triggers at GFC-magnitude p_fail. This links
C5 to the macro layer: the required return is conditional on the macro state the book is exposed to.

**Evidence tier.** `[INFERRED]` (transparent model) on `[PRIMARY]`/`[INFERRED]` inputs (survival CIF
+ macro-stress p_fail). NOT a measured return.

**Source / method.** `analysis/required-return/c5_benchmark.py` (+ c5_benchmark.csv); p_fail from
`analysis/macro-stress/`; IRR logic reused from required_return_model.py (the crosscheck-corrected
probability-weighted expected_irr). Built via `/cub-do` job `c5-benchmark-001`. THESIS.md C5 updated.

**Strongest objection.** The model is an **optimistic CEILING**: it omits taxes, capex, illiquidity
(~−10–20pp + −3–5pp), assumes the entry SDE multiple (no transaction-multiple data — that's the
deferred paid-data option), and uses a single survive-IRR. So even "clears PME at base" is an upper
bound, and "compensation vs alpha" cannot be settled without realized equity/transaction-return data.
The macro-conditioned p_fail itself rests on the realized-shock stress model (GFC-anchored). What the
exercise *does* establish: under the program's own assumptions, the return is **fragile to macro
state** — a useful, honest qualification of the earlier "clears PME" headline.

---

## 2026-06-23 — External validation: our charge-off estimates reconcile with the published SBA / academic record once definitions are aligned

**Claim.** Our FOIA-derived figures are credible and consistent with the public record. Overall
lifetime resolved charge-off **14.4%** (FY2000–2015), FY2007-cohort peak **31.6%**, censoring-correct
lifetime CIF **13.5%** — none contradicted by any authoritative published figure once aligned on
definition. The apparent gaps vs SBA's headline "2–4%" are purely definitional: SBA reports an
*annual* charge-off as % of UPB (and a ~2.8%/yr *purchase* rate), whereas ours is the *lifetime
cumulative* share of a cohort — different metrics by an order of magnitude by construction.
Authoritative anchors corroborate the SHAPE and MAGNITUDE: SBA's own dollar charge-offs peak in
FY2010 and its annual failure rate hit ~12% in FY2008 (our FY2007–08 cohorts are the worst);
Glennon-Nigro (2005) find the 7(a) default hazard peaks in year ~2 (our charge-off CIF is
early-concentrated, plateauing ~year 8 after the liquidation lag) and that 7(a) risk is "comparable
to a large percentage of loans at larger banks"; and the trade "1 in 6 SBA loans failed 2006–2015"
(~16.7%) brackets our pooled crisis-inclusive figures.

**Evidence tier.** `[PRIMARY]` (our FOIA estimates) reconciled against `[PRACTITIONER]`/`[INFERRED]`
published benchmarks (SBA Loss Report, GAO, CBO, Glennon-Nigro = authoritative; trade/press = indicative).

**Source / method.** `analysis/external-validation/validate.py` (emits our_estimates.csv) +
`reconciliation.md` (the comparison table, the four definitional gaps, sources with tier flags).
Benchmarks gathered via web research (cited, source-tiered).

**Strongest objection.** Several convenient comparison figures (the "1 in 6", "15–20% by 2012",
sector rates like restaurants 12–15%) come from **commercial/press write-ups, not authoritative
primary sources** — they are treated as indicative corroboration only, not load-bearing. A fully
rigorous reconciliation would compare cohort-by-cohort against SBA's own loss tables and the CBO
re-estimate documents (some not machine-readable); and SBA's published rates use UPB-weighting
(dollar) while ours are loan-count, a further (smaller) definitional difference. The core claim —
that our estimates are not anomalous and align with the public record once definitions match — is
robust to these.

---

## 2026-06-23 — C4 VALIDATED AT SCALE: an SBA 7(a) charge-off strongly tracks the borrower's business going inactive (Florida, OR≈8, p≈0, N=17.5k)

**Claim.** The wedge's load-bearing assumption — that a loan charge-off proxies business failure —
holds. Matching recent (approval FY≥2010) resolved Florida 7(a) borrowers to the Florida Sunbiz
corporate registry (12.6M entities) by normalized name: **P(entity inactive | CHGOFF) = 80.3% vs
P(inactive | PIF) = 33.3%; odds ratio 8.15, Fisher exact p ≈ 0, N = 17,458 matched (79.8% match
rate)**; the higher-confidence name+zip tier gives OR 9.44. This **confirms the Wisconsin pilot's
directional signal (OR≈9) — which was not significant at N=9 (Fisher p=0.43) — at ~1,900× the sample
with overwhelming power.** Robustness: the gap holds **within every approval vintage** (FY2011 91% vs
46%; FY2015 88% vs 34%; FY2019 76% vs 28%), so it is NOT a loan-age/timing artifact — and charged-off
loans are if anything *newer* (mean FY 2017.2 vs 2016.3), so timing works against the finding.

**Evidence tier.** `[PRIMARY]` (SBA 7(a) FOIA + FL Sunbiz registry) + `[INFERRED]`.

**Source / method.** `analysis/entity-resolution-fl/fit_fl_c4.py` (fl_c4_validation.csv); FL registry
ingested by `analysis/_ingest/fl_cordata_to_parquet.py` (Deflate64 zip decoded via the inflate64
codec; data/cards/state-registries.md). Built via `/cub-do` job `entity-resolution-fl-001`;
adversarial crosscheck.

**Strongest objection.** (1) **Selection to formal entities** — Sunbiz covers corporations/LLCs, not
sole proprietors/DBAs, and only 79.8% matched, so C4 is validated for the *formally-registered matched
subset*, not literally every borrower. (2) **"Inactive" ≠ closure** — administrative dissolution often
means a missed annual filing, not that the business stopped operating; so the registry status is a
strong proxy, not proof of closure. (3) **Current-vs-resolution timing** — registry status is as of
2026, not loan resolution; mitigated by the within-vintage robustness above (the gap is not explained
by elapsed time). (4) **Name-match error** — false positives would attenuate toward OR=1, yet the
stricter name+zip tier gives a *higher* OR (9.44), arguing against false-positive dilution. The
direction and magnitude are robust; the claim is "charge-off is a strong, validated proxy for business
inactivity among formal entities," not "every charge-off is a closure."

---

## 2026-06-23 — Causal (ARRA-2009 guarantee DiD): a strong first stage but the guarantee→charge-off effect is NOT cleanly identified — suggestive of moral hazard, confounded by failed parallel trends

**Claim.** Exploiting the 2009 Recovery Act, which raised the standard-7(a) guarantee (~+7.5pp, t=53,
p≈0; SBA Express stayed flat at 50% = the control), a difference-in-differences finds treated×post
charge-off **+4.1pp (p=0.024)** — the moral-hazard direction (higher guarantee → less lender
screening → more default). **BUT the design does not cleanly identify this causally:** (a)
**parallel trends fail** — the FY2007 pre-trend coefficient (−0.032, p=0.037) is ~89% of the
post-period DiD magnitude, so a linear extrapolation of the pre-existing standard-7a-vs-Express
divergence nearly fully explains the result; (b) **asymmetric censoring** — the Express control
collapses ~5.7:1 post-period in the resolved-only sample (vs treated 3:1), mechanically suppressing
Express post charge-off and biasing the DiD upward; (c) **bundling/composition** — treatment mixes
the guarantee increase with the ARRA fee waiver (no fee field) and a volume/composition surge.
**Honest verdict: SUGGESTIVE of moral hazard, not causal.** Echoing the $150k RDD null, **SBA
guarantee effects are hard to identify in this data** — a useful methodological result that bounds
causal claims about the guarantee.

**Evidence tier.** `[PRIMARY]` (SBA FOIA) + `[INFERRED]`. A suggestive/inconclusive causal cut.

**Source / method.** `analysis/arra-did/fit_arra_did.py` (did_estimate, event_study; pyfixest DiD +
event-study, lender-clustered). Built via `/cub-do` job `arra-did-001`; adversarial crosscheck FAIL
(downgraded the causal claim).

**Strongest objection.** Stated above and the crux: the pre-existing trend + differential GFC
exposure of large standard-7(a) loans vs small Express working-capital lines means parallel trends
is implausible at this product split; the +4.1pp is consistent with the credit crunch hitting
standard-7(a) harder regardless of the guarantee. The first stage is solid; the second stage is not
identified. (A future cleaner test would need group-specific trends, a censoring-balanced cohort, or
a within-standard-7(a) discontinuity.)

---

## 2026-06-23 — Advanced survival/ML: time-to-charge-off is only MODESTLY forecastable from origination features (full-data Cox C-index ~0.66), censoring-correct — vintage/macro (absent at origination) dominate

**Claim.** Censoring-correct survival ML (scikit-survival Random Survival Forest, Gradient-Boosted
survival, Cox) on SBA 7(a) time-to-charge-off, temporal train (FY2000-2010) / test (FY2011-2015),
ORIGINATION-time features only (term_months EXCLUDED as a snapshot leak): a **full-data Cox reaches
test C-index ≈ 0.661** — MODEST discrimination, the censoring-correct analog of the de-leaked binary
GBM (AUC 0.61). Origination characteristics rank which loans charge off only modestly; the dominant
drivers (vintage, the realized local macro path) are not in the origination feature set. Confirms,
with proper censoring handling, that SBA charge-off is not sharply forecastable at origination.

**Evidence tier.** `[PRIMARY]` (SBA FOIA) + `[INFERRED]`.

**Source / method.** `analysis/survival-ml/fit_survival_ml.py` (sksurv RSF/GBSA/Cox; C-index +
time-dependent AUC). Built via `/cub-do` job `survival-ml-001`; adversarial crosscheck.

**Strongest objection / correction.** **[Crosscheck 2026-06-23:** the worker trained on a 3,000-row
subsample (GBSA's Cox loss is O(n·events)) and reported RSF C-index 0.601 — an UNDERFIT artifact, and
mislabeled "weak" vs "modest". A FULL-DATA Cox (which scales) gives **0.661**, the corrected ceiling.
Conclusion (modest discrimination) holds; the specific 0.60 was subsample-underfit.**]** Predicts
charge-off not closure; resolved+censored selection; high-cardinality categoricals one-hot'd;
term_months correctly excluded.

---

## 2026-06-23 — Dynamic hazard (time-varying macro): charge-off hazard rises when local house prices fall — but the headline magnitude is inflated by the GFC calendar (no calendar FE)

**Claim.** A discrete-time cloglog hazard with TIME-VARYING macro covariates (the local annual HPI
change / unemployment joined at calendar year = approval + loan-age, over 1.68M loans / 10.8M
person-periods / 143K events) shows charge-off hazard is **elevated in person-periods coinciding with
local house-price decline** (reported HR up to 3.83 for severe declines, p<0.001; TVC cuts deviance
26%). The dynamic-shock channel is real. **BUT the magnitude is overstated:** the model lacks
calendar-year/vintage fixed effects, so the time-varying dHPI conflates within-county variation with
the national GFC time path — the SAME collinearity the macro-mechanism analysis quantified (clean
within-year cross-locality HPI absorption is ~3%, not the headline). So the genuine *local dynamic*
effect is **real but modest**; the HR mostly re-encodes "this period falls in the GFC."

**Evidence tier.** `[PRIMARY]` (SBA FOIA + macro panel) + `[INFERRED]`.

**Source / method.** `analysis/hazard-tvc/fit_hazard_tvc.py` (person-period cloglog + time-varying
macro). Built via `/cub-do` job `hazard-tvc-001`; adversarial crosscheck.

**Strongest objection / correction.** **[Crosscheck 2026-06-23:** no calendar/vintage FE → the dHPI
HR 3.83 is dominated by the national GFC calendar, not clean cross-locality identification; the UR
"Simpson reversal" confirms the calendar confound; the 26% deviance drop is time-in-GFC absorption.
The proper version (calendar/vintage FE) is deferred; per macro-mechanism the clean cross-locality
dynamic is modest (~3%).**]** Realized-shock endogeneity; annual macro granularity; person-period
aggregation; cloglog discrete-time; resolved+censored.

---

## 2026-06-24 — Double-ML (methods/null): under byte-reproducible determinism, "DML" collapses to regularized-OLS partialling — the local-HPI ATE (−0.13) just recovers the LPM by construction, no new robustness

**Claim.** An econml Double-ML estimate of the local house-price shock (dHPI_3yr) on charge-off gives
ATE = **−0.134** (se 0.005), essentially the macro-hpi LPM coef (−0.149). **But this adds little, and
the "DML/flexible ML" framing is withdrawn:** the program's byte-determinism requirement (and macOS-ARM
BLAS/GRF nondeterminism) forced the flexible-ML nuisance to **Ridge** (penalized-linear), cross-fitting
to **cv=1** (none), and the causal forest to **linear subgroup ATEs**. With Ridge nuisance + no
cross-fitting, LinearDML ≈ Frisch-Waugh OLS partialling — the **same linear family** as the LPM — so
recovering −0.13 is expected *by construction*, NOT evidence of robustness to nonlinear confounding.
The CATE is linear sector interactions (Construction −0.21; the most extreme are small-n Agriculture
−0.31 / Mining −0.27, likely noise). **Honest methodological result: proper DML (GBM nuisance +
cross-fitting + causal forests) is not achievable under this program's determinism discipline on this
platform; the "DML" reduces to regularized OLS and confirms nothing the LPM didn't already.**

**Evidence tier.** `[INFERRED]` (a methods/limits result, not a new substantive finding).

**Source / method.** `analysis/dml-hetfx/fit_dml.py` (econml LinearDML, Ridge nuisance, cv=1). Built
via `/cub-do` job `dml-hetfx-001`; adversarial crosscheck FAIL (downgraded the framing).

**Strongest objection.** Exactly the above (the critic's): Ridge is not flexible ML; cv=1 violates the
cross-fitting requirement (Chernozhukov 2018); the "valid semi-parametric inference" label was
overclaimed; the CATE is OLS sector interactions relabeled. The value is the honest lesson about the
determinism-vs-stochastic-ML tension, not the (mechanical) ATE.

---

## 2026-06-24 — Competing risks (Fine-Gray): long-term loans are far safer on the cause-specific hazard than for LIFETIME charge-off probability — the portfolio-loss-relevant distinction

**Claim.** A covariate subdistribution-hazard model (Fine-Gray, implemented as IPCW-reweighted
discrete-time cloglog with the correct G(K_pif)/G(p) censoring weights) gives the effect of loan
characteristics on the **cumulative incidence (lifetime probability)** of charge-off, in the presence
of the competing risk (payoff). The key result is the **term contrast**: loans >120 months have a
cause-specific hazard ratio of just 0.18 (they look extremely safe period-by-period) but a
**subdistribution sHR of 0.81 (p=0.029)** — only ~19% lower lifetime charge-off probability. The
4.6× gap between the two estimands is genuine competing-risks dynamics: long-term loans cannot
"escape" charge-off via early payoff, so their long exposure keeps their lifetime default probability
much higher than the per-period hazard suggests. The **crisis cohort sHR is 3.09** (cause-specific
HR 2.85) — the GFC excess *lifetime* default, the quantity that drives portfolio expected loss. Larger
loans have lower lifetime charge-off probability (sHR 0.55); sector spread sHR 0.52–2.23.

**Evidence tier.** `[PRIMARY]` (SBA FOIA) + `[INFERRED]`.

**Source / method.** `analysis/fine-gray/fit_fine_gray.py` (IPCW-cloglog = person-period Fine-Gray;
N=1.68M loans, 143K events). Built via `/cub-do` (jobs `fine-gray-001` + `fine-gray-fix-001`);
adversarial crosscheck caught an IPCW-weight bug (1/G(p) → corrected to G(K_pif)/G(p)); the corrected
sHRs shift only ~1–2% (and the >120mo result becomes significant), and the headline distinction holds.

**Strongest objection.** IPCW assumes a correctly-specified censoring distribution (KM here);
discrete-time/cell aggregation approximates continuous Fine-Gray; the >120mo sHR/csHR=4.6× ratio is
the genuine estimand difference (subdistribution vs cause-specific), not a residual weighting error,
but a reader must not conflate the two hazards; resolved+censored selection carries over. The practical
upshot — *do not read low per-period hazard as low lifetime default for long-term loans* — is robust.

---

## 2026-06-24 — Sensitivity bounds: the observational headlines are statistically overwhelming but only MODERATELY robust to confounding; the Wisconsin lender edge is fragile

**Claim.** Oster (2019) δ coefficient-stability bounds + Cinelli-Hazlett (2020) robustness values (RV)
on the program's headline observational results. The PPP-landmark link, the Real-Estate crisis
interaction, and the Finance crisis interaction are all statistically overwhelming (|t| 10–19) yet only
**moderately robust**: their RV is ~1–2% (a confounder explaining ~1–2% of residual variance in BOTH
treatment and outcome would drive the estimate to zero), and Oster's δ exceeds 1 only under the
optimistic Rmax=1.3·R² — at the conservative Rmax=1.0, δ falls below 1 (0.37–0.60, and −0.45 for PPP).
So none qualifies as plainly "robust"; all three are **moderately fragile**. The **Wisconsin** lender
charge-off advantage is outright **fragile** (t=−1.41, cluster-robust p=0.157; Oster δ≈0.04) —
consistent with §3's finding that it largely vanishes under lender FE.

**Evidence tier.** `[INFERRED]` (sensitivity bounds on the existing observational estimates).

**Source / method.** `analysis/sensitivity/fit_sensitivity.py` (Oster δ + Cinelli-Hazlett RV
implemented manually; sensemakr unavailable on Py3.11). Built via `/cub-do` job `sensitivity-001`;
crosscheck-corrected (a degenerate wild-cluster bootstrap returning p=0.0 was dropped — with ~3,925
lender clusters CRV1 is already valid, so few-cluster correction is unnecessary; the verdict labels
were also made honest about Oster's Rmax-sensitivity).

**Strongest objection.** Oster's Rmax choice is a judgment call (we report both Rmax=1.0 and 1.3·R²);
RV assumes linear confounding; with N in the millions the RV is mechanically small (it is a proportion
of residual variance), so "1–2%" must be read as proportion-of-variance, not implausibly tiny — but
1–2% of residual confounding is entirely plausible, which is exactly why these observational results
are a measured ceiling, not proof. The bounds quantify, but do not eliminate, confounding.

---

## 2026-06-24 — Market-level validation (Census BDS): SBA charge-off co-moves with real local business deaths — but the clean (non-GFC) effect is modest (+0.22); the rest is the shared GFC spike

**Claim.** Aggregating SBA 7(a) charge-off to state × year and matching to Census Business Dynamics
Statistics (BDS), the charge-off proxy co-moves with REAL local business failure — but a crosscheck
showed the headline was GFC-dominated, so the honest reading is more modest. The full-sample
within-state (state + year FE, clustered) coef is +0.534, but the 2008–10 window (15% of rows)
supplies ~2/3 of the identifying variation: **EXCLUDING the GFC the within-state effect is +0.218
(p=0.004) — modest but real**, while WITHIN the GFC alone it is +0.059 (p=0.84, ~zero), i.e. the
crisis lifted charge-off everywhere rather than cross-state in proportion to local business deaths.
Pooled r=+0.25. The GFC co-spike is also **magnitude-asymmetric** — SBA charge-off ×3.06 in 2008–10
vs BDS firm-death ×1.17 — i.e. SBA's selected, higher-risk borrowers are far more cyclically sensitive
than the business universe. So: a **modest non-crisis cross-market co-movement plus a shared
(disproportionate) GFC spike** — the aggregate complement to the Florida micro entity-match (§6 / C4),
but not strong proportional tracking.

**Evidence tier.** `[PRIMARY]` (SBA FOIA + Census BDS) + `[INFERRED]`.

**Source / method.** `analysis/bds-benchmark/{fetch_bds,fit_bds_benchmark}.py` (Census BDS API,
cache-first so the determinism guard runs offline; charge-off-calendar-year timing). Built via
`/cub-do` job `bds-benchmark-001`.

**Strongest objection (crosscheck-driven, now quantified).** The full-sample within-state +0.534 is
GFC-dominated — an adversarial crosscheck showed the 2008–10 window (15% of rows) supplies ~66% of the
TWFE identifying variation; dropping it the coef falls to +0.218 and within the GFC alone it is ~0
(p=0.84). So the headline must be the **defensible non-GFC +0.218**, not +0.534. Beyond that: BDS
covers ALL establishments while SBA borrowers are a selected, higher-risk subset; there is a
failure→charge-off timing lag; the analysis is ecological (state-year aggregates), which can inflate
co-movement; pooled r is only moderate. Verdict: a **modest but real** market-level external validation
(non-crisis co-movement +0.22) plus a shared, disproportionate GFC spike — the proxy "sees" genuine
business failure, but the strong-tracking reading was an artifact of the crisis and is withdrawn.

---

## 2026-06-25 — Lender frailty (multilevel hazard): roughly HALF TO TWO-THIRDS of the cross-lender charge-off spread is borrower/loan COMPOSITION; a genuine ~3× lender effect survives (an upper bound on "skill")

**Claim.** A shared-frailty discrete-time charge-off hazard with a LENDER random intercept partitions the
cross-lender charge-off variation. The raw (unconditional) lender random-effect SD is **σ=0.742** on the
logit scale — an implied P10–P90 lender odds ratio of **~6.7×**. After adjusting for borrower/loan
composition (vintage, 2-digit NAICS, size quintile, term bucket, collateral, revolver), the lender SD
falls to ~**σ=0.45** (implied P10–P90 OR **~3.1–3.4×**), so **roughly 52–64% of the raw between-lender
variance is explained by what lenders lend on, not the lender per se** — the share is **pseudo-count
dependent** (64% at pc=0.5, 59% at pc=1.0, 52% at pc=2.0). A material lender random effect nonetheless
survives adjustment — the "it's the lender" pattern is *substantially* composition, but not entirely.

**Evidence tier.** `[PRIMARY]` (SBA FOIA) + `[INFERRED]`.

**Source / method.** `analysis/frailty-hazard/fit_frailty.py`. The full GLMM
(`BinomialBayesMixedGLM` over ~5,300 lenders × millions of person-periods) was infeasible/non-deterministic,
so a **variance-components / method-of-moments** decomposition was used: between-lender variance net of
within-lender binomial sampling variance, with a Haldane-Anscombe 0.5 pseudo-count to stabilize the many
zero-event small lenders (median ~12 loans/lender), exposure-weighted. Built via `/cub-do` job
`frailty-hazard-001`.

**Strongest objection (crosscheck-driven).** Two sensitivities, both now reported: (1) the composition
share is **pseudo-count dependent** (52–64% over pc∈{2.0,0.5}); (2) the decomposition is **exposure
(person-period) weighted** and therefore dominated by the largest lenders — the top 1% of lenders hold
~**65%** of total exposure, and under equal-*lender* weighting the MOM decomposition is unstable (tiny
lenders' sampling variance dominates and the raw variance truncates). Exposure-weighting is the *correct*
estimand for a loan-level question (the charge-off variance a typical **loan** faces), but it means the
headline reflects where loan **volume** concentrates (the big lenders), which is disclosed. Beyond that,
a lender random intercept absorbs lender-specific **borrower selection** as well as underwriting skill,
so the surviving ~3.1–3.4× **upper-bounds** the causal "skill" effect; `bankname` is the current assignee,
not the originator; the MOM approximates the (infeasible) GLMM; cause-specific; resolved+censored. The
robust core — *roughly half-to-two-thirds of the raw lender spread is composition, but a real lender
effect remains* — survives these.

---

## 2026-06-25 — Shift-share (Bartik) IV: a STRONG instrument (first-stage F=50) still leaves the 2SLS UNINFORMATIVE (CI spans zero and the OLS) — the local employment shock is NOT cleanly identified for charge-off (a fourth failed clean-cut)

**Claim.** A shift-share instrument (2003 state industry mix × leave-one-out national sector employment
growth; Goldsmith-Pinkham-Sorkin-Swift 2020) for the local employment shock, with the SBA charge-off
rate by state × year as the outcome (linearmodels IV2SLS, year FE, state-clustered SE). The instrument
is **strong — first-stage F=50.5** (it robustly predicts actual state employment). Yet the **2SLS
coefficient is −0.0006 (SE 0.060, p=0.99)** versus a significant **OLS −0.055 (p<0.01)**. Critically the
2SLS is **UNINFORMATIVE, not a clean null**: its 95% CI ≈ [−0.12, +0.12] *contains both zero and the OLS
−0.055*, and a Hausman test of OLS-vs-2SLS consistency is **χ²(1)=0.94, p=0.33** (fails to reject) — the
IV simply lacks the precision to confirm or refute the OLS effect (the state×year panel is small). It holds the sign but stays insignificant excluding the GFC (−0.019, p=0.66; F=56).
Identification is driven by Manufacturing (37.7% Rotemberg weight), Health Care (19.5%), Construction
(18.1%).

**Evidence tier.** `[PRIMARY]` (SBA FOIA + Census CBP) + `[INFERRED]`. An honest NULL/identification result.

**Source / method.** `analysis/bartik-iv/{fetch_cbp,fit_bartik.py}` (Census CBP state×sector employment,
cache-first; IV2SLS). Built via `/cub-do` job `bartik-iv-001`.

**Strongest objection / honest ceiling.** The honest statement is **"uninformative," not "the OLS is
endogenous"** — because the 2SLS CI contains the OLS estimate, the data are consistent with *both* a null
and the OLS effect; the design simply cannot adjudicate (a small state×year panel; the GFC-excluded
subsample even more so). Beyond power, this is **identification under share-exogeneity, not proof**: the
2003 sector shares are NOT random (the GPSS critique — states heavy in Construction in 2003 were
simultaneously accumulating SBA real-estate loans), and the exclusion restriction is strong (national
sector trends plausibly hit SBA borrowers directly via the credit channel, not only through local
employment). **Net: this is a FOURTH independent clean-identification attempt (after the RDD, the
ARRA-2009 DiD, and Double-ML) that fails to pin the local-shock→charge-off effect — a strong instrument
still leaves the effect unidentified. The data support association and bounded decomposition, not clean
causal identification.**

---

## 2026-06-25 — Multi-state C4 (Texas): charge-off DIRECTIONALLY corroborates entity-inactivity in a second state — but the active-only instrument makes the magnitude an UPPER BOUND (size-confounded)

**Claim.** Replicating the Florida C4 proxy test in Texas: among TX SBA 7(a) CORPORATION borrowers
(FY2010+, resolved), matched by normalized name to the TX "Active Franchise Tax Permit Holders" list,
PIF borrowers appear as active franchise filers at **12.2%** vs charged-off borrowers at **3.3%** —
odds ratio **4.05**, Fisher p=**2.55e-58**. The DIRECTION corroborates C4 (charge-off ↔ business gone)
in a second state with a different registry. **But the magnitude is an UPPER BOUND, not a clean
estimate:** the active-only list means "absent" conflates (1) true business death, (2) **size-driven
non-filing** — TX franchise tax exempts small corps (~$2.47M-revenue no-tax-due threshold), and
charged-off firms are systematically smaller (median gross approval $150K vs $200K; mean $308K vs
$533K), so they file *less even when alive* — and (3) name-match false negatives. Only ~11% of the
cohort matches the active list at all.

**Evidence tier.** `[PRIMARY]` (SBA FOIA + TX Comptroller franchise list) + `[INFERRED]`.

**Source / method.** `analysis/entity-resolution-tx/fit_tx_c4.py` (duckdb name-match; Fisher exact;
size-confound comparison). Built via `/cub-do` job `entity-tx-001`; merged past cub's integrity gate
with human review (it touches verify_determinism.sh).

**Strongest objection (crosscheck-driven).** The OR conflates death with a firm-SIZE confound (the
prior write-up wrongly assumed non-filing hit both groups equally; it does not — CHGOFF corps are
smaller, hence lower baseline filer rates). So 4.05 over-states the death-attributable effect; only the
DIRECTION + significance are robust (the critic concedes a moderate size gap cannot flip OR below 1).
The FL OR (8.15) is NOT directly comparable in level — FL measures P(inactive|·) on explicit A/I
status, TX measures P(in-active-list|·) on an active-only list. Net: TX is **weaker corroboration, not
independent validation** — the charge-off↔inactivity proxy generalizes in DIRECTION to a second state,
but TX's active-only registry cannot clean-estimate the effect the way FL's full-status Sunbiz did.
