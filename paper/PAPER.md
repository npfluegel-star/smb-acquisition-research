# The Risk and Required Return of SBA-Financed Micro-Acquisitions: Evidence from 1.9M Loans, a Multi-State Entity-Resolution Validation, and the Limits of Causal Identification

*Working paper — compiled from FINDINGS.md + /analysis. Every number traces to a reproducible script
and a tiered, adversarially-crosschecked FINDINGS entry. Status: draft.*

## Abstract
Using the full SBA 7(a)/504 FOIA loan universe (~1.95M 7(a) + 227K 504 loans, FY1991–present) we
characterize the credit risk, loss, and implied buyer required return of SBA-financed small-business
acquisitions; validate the central measurement assumption — that a loan's charge-off tracks the
underlying business's failure — by entity resolution across multiple states; and stress-test how much
of the result is causally identifiable rather than merely associational. **Descriptive results:** (C1)
sector is a **crisis amplifier**, not a stable predictor — the cross-sector charge-off spread is
2.8–3.9× wider in GFC-era vintages; (C2) **loan vintage dominates** sector ~12×, and that vintage
variance co-moves almost entirely with the realized local macro path (house prices + unemployment);
(C3) **frequency ≠ severity** — Real Estate defaults most often but loses least per dollar; (C4) **the
loan tracks the business** — charge-off↔entity-inactivity validated against the Florida registry at
scale (N≈17.5k matched, OR≈8.15, p≈0), corroborated directionally in Texas (OR 4.05), and benchmarked
at the market level against Census business-death rates; (C5) the implied buyer return clears a
public-equity benchmark in normal states but **falls below it under a GFC-analog shock**, and is an
assumption-bounded ceiling regardless. **On identification:** four independent clean-design attempts —
a $150K guarantee-threshold RDD, an ARRA-2009 difference-in-differences, double/debiased ML, and a
shift-share (Bartik) IV — all fail, collapse, or come back uninformative, and formal sensitivity bounds
(Oster δ; Cinelli–Hazlett robustness values) show the headline associations are only **moderately
robust** to unobserved confounding. The honest reading: this administrative universe supports rich
**description and bounded association** but **not clean causal identification** — the data's structure,
not the sophistication of the method, is binding.

## 1. Introduction
Buying a small business with an SBA loan sits in a gap between two literatures. Work on firm dynamics
measures aggregate entry, exit, and survival but says little about the return to an individual
acquirer; the search-fund / entrepreneurship-through-acquisition (ETA) literature advertises high IRRs
from a small, selected, well-coached slice of buyers. Neither tells an ordinary SBA-financed buyer what
risk they are taking on or what return compensates it. We treat the SBA 7(a)/504 loan book — ~1.9M
loans observed at loan level — as a laboratory for that question, and organize the paper around five
substantive claims (**C1–C5**, developed in §§3–6) together with an explicit assessment of how much of
the evidence is *causally identifiable* rather than merely descriptive (§7–§8). Three ceilings are
stated up front and carried throughout: (i) the data contain no equity or transaction returns, so the
buyer's realized return is **modeled, not measured** (§5); (ii) charge-off is a lender accounting
event, not a direct observation of business closure — a link we **validate by entity resolution** in
§6; and (iii) SBA-guaranteed borrowers are a selected, underwritten population, not a base rate for all
small businesses. A methodological through-line is that every result was run through an adversarial
reviewer+critic crosscheck, which corrected a real overclaim in 25 of 26 cases — so the paper's
contribution is as much *what cannot be concluded* from this data as what can.

## 2. Data
SBA 7(a)/504 FOIA loan-level records, snapshot asof-260331 (data/cards/sba-7a-504-foia.md). Per-file
sha256 in data/raw/MANIFEST.json; deterministic parquet pipeline (analysis/_ingest/to_parquet.py;
verify_determinism.sh re-runs all 37 analysis scripts twice and hashes outputs). **Data-quality notes
surfaced by adversarial review:** (a) raw status codes do NOT match the published data dictionary
(`P I F` etc.); (b) **`term_months` reflects the snapshot maturity date — modified during distress —
so it LEAKS the outcome and must be excluded from any origination-time model** (a contribution in its
own right: non-standard terms carry 14% charge-off vs 0.11% for standard, inflating a naive model to
AUC 0.96 vs an honest 0.61); (c) the 504 status codes required a program-specific event mapping.
Event-time construction (approval→charge-off/payoff), right-censoring at snapshot, and the
SBA-guaranteed selection caveat are carried throughout. Canonical cohort: resolved 7(a) FY2000–2015,
N=815,101, overall charge-off **14.4%** (reconciled to one definition across all scripts).

## 3. Survival of the loan
Kaplan–Meier + competing-risks (PIF vs CHGOFF; Aalen–Johansen, cross-checked vs lifelines) and a
discrete-time cloglog hazard (1.68M loans / 10.8M person-periods / 143K events, lender-clustered).
- Charge-offs land **early** (median ~4.3 yr to charge-off vs ~5.9 to payoff); CIF plateaus ~year 8.
- Censoring-correct lifetime charge-off **13.5%** (8.3% by 5yr, 12.7% by 10yr) — slightly below the
  resolved-only 14.4% (resolved-only modestly overstates).
- **C2 — vintage dominates:** approval-year explains ~12× the loan-level charge-off variance of
  2-digit sector (eta² 0.069 vs 0.006); GFC cohort (FY2005–09) 10-yr CIF **21.6%** vs ~5–7% calm.
  FY2007 cohort resolved charge-off **31.6%**.
- Covariate-adjusted hazard: Wisconsin HR 0.74 (survives controls); sector HRs 1.07–1.94 (survives);
  term dominates structure (>120mo HR 0.18).
- Lender effects: a ~10× spread across top lenders (Live Oak 2.7% — a young-book/censoring artifact —
  to Capital One/Popular ~31%); scale non-monotone; Wisconsin's advantage is **lender composition**
  (community/regional banks), not market concentration (WI HHI 0.039 < US median 0.064), and largely
  vanishes under lender FE (−3.9pp → −1.6pp NS). A multilevel **frailty** decomposition (lender random
  intercept) quantifies the broader lender story: of the raw ~6.7× P10–P90 cross-lender charge-off
  spread, **roughly half-to-two-thirds (~52–64%) is borrower/loan composition**, leaving a genuine but
  bounded ~3.1–3.4× lender effect (exposure-weighted, so dominated by the high-volume lenders, and it
  still bounds rather than identifies underwriting "skill" vs the borrowers a lender selects).
- **Competing risks beyond the cause-specific hazard (Fine-Gray):** an IPCW-reweighted subdistribution
  model sharpens the term reading. Loans >120 months look extremely safe per-period (cause-specific
  HR 0.18) but have only modestly lower **lifetime** charge-off probability (subdistribution sHR 0.81,
  p=0.03) — in the competing-risks world they cannot exit via early payoff, so long exposure keeps
  cumulative default high (the 4.6× sHR-vs-cause-specific gap is the genuine estimand difference, not a
  weighting artifact). Crisis-cohort subdistribution sHR 3.1. *Do not read a low per-period hazard as a
  low lifetime default probability for long-term loans.*
- **Nonlinear / time-varying robustness:** a random survival forest / gradient-boosted survival model
  (C-index ~0.66) does not beat the structured hazard — nonlinearity adds little and the term-leak
  exclusion holds. A time-varying-covariate hazard (macro entered at calendar time) shows local
  house-price decline raising the hazard (HR up to ~3.8), but the effect is confounded with the GFC
  calendar (the same collinearity as §7); on clean within-year variation it is ~3%.

## 4. Loss and lender economics
Dollar-weighted loss reshuffles the count ranking (**C3**): Retail is worst per dollar (10.2%) while
Real Estate — highest by count (18.8%) — is among the lowest per dollar because its failed loans are
small (median charged-off $35K vs $75K PIF). Guarantee-net decomposition: of charge-off dollars the
**taxpayer bears ~⅔, the lender ~⅓**; the guarantee fraction is flat across sectors (~0.59–0.70) so
it does not re-order them. Caveat: gross of recoveries (overstates net loss); this is lender/taxpayer
economics, NOT the buyer's equity loss (§5 must supply that from assumptions).

## 5. The required-return model (C5)
A transparent buyer equity-return model (probability-weighted expected IRR), benchmarked to a
public-equity PME (~9%, Kaplan–Schoar) and the Stanford GSB Search Fund study (~30–35%). **Macro-
conditioned** failure probability from the stress model (§7): expected IRR **48.7% at base p_fail
(0.083) → 31.6% at moderate stress → 5.2% at a GFC-analog p_fail (0.351), which FALLS BELOW PME.**
So the asset class is compensatory in normal/moderate states but **not robustly compensatory in a
severe downturn**. Crucially this is an **optimistic ceiling**: it omits taxes, capex, illiquidity
(~−10–20pp + −3–5pp) and assumes the entry SDE multiple (no transaction-multiple data). "Compensation
vs alpha" cannot be settled without realized equity/transaction returns.

## 6. Does the loan track the business? A multi-state entity-resolution + market validation
The wedge's load-bearing assumption (charge-off ≈ business failure) is tested by entity resolution
(Wisconsin pilot → Florida at scale → Texas replication) and a market-level Census benchmark.
- **Wisconsin pilot:** 9 borrowers matched to the WI DFI registry; CHGOFF 4/4 dissolved vs PIF 2/5 —
  directional (OR≈9) but **not significant (Fisher p=0.43, N=9)** — a feasibility demo only.
- **Florida at scale:** 21,887 recent (FY2010+) resolved FL 7(a) borrowers (2,765 charge-off + 19,122
  paid) matched to the Sunbiz corporate registry (12.6M entities; **17,458 matched, 79.8%**).
  **P(entity inactive | CHGOFF) = 80.3% vs
  P(inactive | PIF) = 33.3%; OR = 8.15, Fisher p ≈ 0** (T2 name+zip: OR 9.44). The WI directional
  signal is **confirmed at ~1,900× the sample with overwhelming significance — C4 validated.**
- Ceiling: Sunbiz covers corps/LLCs (not sole-props/DBAs), so the proxy is validated for the formal-
  entity subset; "administratively dissolved" often = failure-to-file not literal closure; registry
  status is current, not as-of-resolution; name-only match has error (T2 robustness mitigates).
- **Market-level benchmark (Census BDS):** aggregating SBA charge-off to state × year and matching to
  Census establishment-exit / firm-death rates gives the aggregate complement to the FL micro-match.
  The proxy co-moves with real business failure, but **modestly once the crisis is removed**: the
  within-state (state+year FE) coefficient on the local firm-death rate is +0.53 over the full sample
  but the GFC window (15% of years) supplies ~⅔ of that; **excluding the GFC it is +0.22 (p=0.004)**,
  and *within* the GFC alone it is ≈0 (p=0.84) — the crisis lifted charge-off everywhere rather than
  cross-state in proportion to local deaths. The GFC co-spike is also magnitude-asymmetric (SBA ×3.06
  vs BDS ×1.17), i.e. SBA's selected borrowers are far more cyclically sensitive than the business
  universe. So the proxy genuinely "sees" business failure, but as a modest non-crisis co-movement plus
  a shared (outsized) downturn spike — not strong proportional tracking. Ceiling: BDS = all firms vs
  SBA's selected subset; failure→charge-off lag; ecological (state-year) inference.
- **Second-state replication (Texas):** matching TX corporation borrowers to the TX active-franchise
  list, PIF borrowers are active filers at 12.2% vs charged-off at 3.3% (OR 4.05, p≈2.6e-58) — the
  charge-off↔inactivity proxy generalizes in **direction** to a second state with a different registry.
  But TX is active-only, so the magnitude is an **upper bound**: "absent" conflates death with
  size-driven non-filing (charged-off corps are smaller — median loan $150K vs $200K — and TX exempts
  small corps) and name-mismatch. Weaker corroboration than FL's full-status match, not independent
  validation; the FL OR (8.15) isn't directly comparable in level (different estimand).

## 7. Causal cuts and the macro-vs-underwriting decomposition
- **RDD at the $150K guarantee threshold — NULL (and invalid):** 9.7× round-number heaping (McCrary
  log-density −0.63, p=0.03), weak ~6pp first stage; discontinuity +2pp, insignificant. No credible
  guarantee-threshold effect; SBA loan amounts are too heaped to RDD. (An adversarial crosscheck
  caught and corrected an initial boundary mis-assignment that had flipped the sign.)
- **ARRA-2009 guarantee DiD — SUGGESTIVE, NOT IDENTIFIED:** treated standard-7(a) vs an SBA-Express
  control (flat 50% guarantee) around the FY2009–10 guarantee increase gives a +4.1pp treated×post
  charge-off coefficient (p=0.02) — but **parallel pre-trends fail**, so it is suggestive only. Like
  the RDD, clean guarantee-effect identification is defeated by the GFC calendar and by program-
  composition shifts into the higher-guarantee product.
- **Double-ML — collapses to the observational bound:** a DML attempt on the local house-price shock
  recovers the LPM coefficient (ATE −0.13), but under the program's byte-determinism requirement the
  flexible-ML nuisance and causal forest reduce to regularized-OLS partialling, so it is a robustness
  check, not new identification.
- **Shift-share (Bartik) IV — strong instrument, UNINFORMATIVE 2SLS:** instrumenting the local
  employment shock with (2003 industry mix × leave-one-out national sector growth) gives a *strong* first
  stage (F=50.5) but a 2SLS coefficient of −0.0006 whose CI ≈ [−0.12, +0.12] *contains both zero and the
  OLS −0.055* — the small state×year panel simply cannot adjudicate, and the shares are non-random (GPSS).
  **Four independent clean-identification attempts — RDD, ARRA DiD, Double-ML, Bartik IV — all fail,
  collapse, or come back uninformative; the realized-shock endogeneity survives even a strong instrument.**
- **Macro vs underwriting (C1 mechanism):** the crisis amplification is *observationally equivalent*
  between macro shock and boom-era underwriting. Entering county/MSA house-price + state-unemployment
  shocks at the sector-interaction order appears to absorb ~66% of the sector×crisis interaction — but
  this is mostly **mechanical between-year collinearity** (crisis vintages *are* when prices fell);
  on **clean within-year cross-locality** variation absorption is only ~3%. A triple-difference (with
  locality FE) finds a **genuine but modest** local-macro channel — harder-hit places amplified
  property defaults more (RE φ=−0.28, p<0.001; sand states AZ/FL/NV/CA +14.4pp) — that is **GFC-
  specific for Real Estate/Construction**, durable for Finance/Accommodation. Measured underwriting
  laxity (loan structure) absorbs ~0% beyond macro, so the residual is **unobserved** (selection/
  demand). **Verdict: both macro and underwriting matter, sector-heterogeneously; neither dominates
  on clean identification.** A downturn stress model (logit on the shocks) implies a +6pp-unemployment
  / −30%-HPI shock roughly doubles charge-off to ~35%.

## 8. Robustness & external validity
Censored vs resolved-only (CIF 13.5% vs 14.4%); lender clustering; thin-cell/Bonferroni; the
predictive-model data-leak audit; the macro collinearity/circularity corrections (§7). **External
validation:** our 14.4%/31.6%/13.5% reconcile with SBA's published record (Loss Report ~2–4% annual /
~12% FY2008; GAO/CBO purchase rate ~2.8%/yr; Glennon-Nigro year-2 default hazard) once definitions are
aligned (annual-%-of-UPB vs lifetime-cumulative; charge-off vs default vs purchase vs subsidy;
snapshot vs fully-seasoned; resolved vs censoring-correct). No authoritative figure contradicts ours.
**Formal sensitivity bounds (Oster 2019 δ; Cinelli–Hazlett 2020 robustness values)** quantify the
observational ceiling: the headline associations (the PPP-landmark link, the Real-Estate and Finance
crisis interactions) are statistically overwhelming (|t| 10–19) but only **moderately robust** — a
confounder explaining ~1–2% of the residual variance in *both* treatment and outcome would overturn
them, and Oster's δ exceeds 1 only under the optimistic Rmax = 1.3·R² (not under Rmax = 1.0). The
**Wisconsin** lender advantage is **fragile** (δ ≈ 0.04; insignificant under cluster-robust inference),
consistent with §3's finding that it vanishes under lender fixed effects. (With ~3,925 lender clusters
CRV1 inference is already valid, so a few-cluster wild bootstrap is unnecessary here.)

## 9. Discussion & limits
Honest ceilings: (i) no equity/transaction returns — §5 is a model, not an estimate; (ii) charge-off
is a lender accounting event (validated as a strong business-failure proxy for formal entities in §6,
not proof of closure); (iii) SBA-guaranteed-borrower selection — not a population base rate; (iv)
pre-FY2018 the acquisition use-of-proceeds is not cleanly isolated (the acquisition-only cut is FY2018+
and heavily censored); (v) the macro decomposition bounds, not eliminates, the underwriting residual
(realized-shock ceiling; GFC dominates the identifying variation). This last ceiling is now *measured*,
not merely asserted: four independent clean-identification attempts (RDD, ARRA-2009 DiD, Double-ML,
shift-share Bartik IV) all fail, collapse, or come back uninformative (§7), and formal sensitivity
analysis (§8) shows the
headline associations are only moderately robust to unobserved confounding (a ~1–2% partial-R² confounder
overturns them; Oster's δ < 1 at Rmax = 1.0). The honest reading is that this SBA universe supports rich
description and bounded association but not clean causal identification — the data's structure, not the
method, is binding. Methodologically, the program is fully reproducible and every substantive result
passed an adversarial reviewer+critic crosscheck — which caught and corrected a real overclaim in **25 of
26 cases**, a rate that is itself a caution about how readily observational results in this domain are
overstated.

## 10. References
[SBA 7(a)/504 FOIA; FHFA HPI; FRED; Florida Sunbiz. Kaplan & Meier 1958; Fine & Gray 1999; Allison
discrete-time hazard; Glennon & Nigro 2005; Kaplan & Schoar 2005; Stanford GSB Search Fund Study;
GAO/CBO 7(a) subsidy reports. See lit/ + docs/METHODS.md for verified citations.]
