# SESSION LOG — one dated line per session: type, target, what shipped

- **2026-06-22 — INGEST — SBA 7(a)/504 FOIA.** Pulled all 6 segmented CSVs + data dictionary
  (≈1.95M 7(a) + 227K 504 loans) → `data/raw/` with `MANIFEST.json` (URL/date/sha256/rows).
  Built dataset card `data/cards/sba-7a-504-foia.md`. Key catch: raw `loanstatus` codes
  (`P I F`, `CURR`, `CLSLN`, …) do NOT match the published data dictionary (`PIF`/`EXEMPT`);
  documented the real taxonomy + right-censoring by cohort. Scripts: `analysis/_ingest/`.
- **2026-06-22 — ANALYSIS — charge-off rate by NAICS (carve-out #1).** 7(a) resolved-only,
  approval FY2000–2015. Shipped `analysis/chargeoff-by-naics/` (script + 3 CSVs + summary).
  Finding: overall 14.4%; industry spread ~2.3× (Health Care 8% ↔ Real Estate 19%);
  restaurants average (15%), not the death trap; mortgage/RE brokers worst (39%/29%);
  loan vintage (~1%→31.6% GFC) dominates industry. Logged in `FINDINGS.md`.
- **2026-06-22 — ANALYSIS — industry vs vintage + severity (OPEN_Q #1, #3).** Shipped
  `analysis/vintage-vs-industry/` (script + 3 CSVs + summary). Findings: vintage explains
  ~12× the loan-level charge-off variance of sector (eta² 0.069 vs 0.006); the sector ranking
  is stable only in GFC vintages (Spearman ρ≈0.9 for 2004–09) and weak/negative in calm years;
  dollar-weighted loss reshuffles sectors (Retail worst at 10.2%; Real Estate highest count
  rate but lowest $-loss because failed RE loans are small, $35K vs $75K). Logged in `FINDINGS.md`.
- **2026-06-22 — PHASE 0 — re-architect to the committed wedge.** Chose wedge (SBA-financed
  micro-acquisition as an asset class), WI-deep + national-benchmark, paper+book outputs,
  descriptive→causal econometrics. Added `THESIS.md`, `docs/METHODS.md` (verified method/citation
  spec), `paper/` + `book/` outlines, seeded `lit/` (firm-dynamics, sba-default, pe-returns).
  Rebuilt venv on **Python 3.11** (3.14 lacked wheels) with lifelines/statsmodels/pyfixest/
  pyarrow; added `to_parquet.py` → analysis-ready parquet with survival event/time fields
  (PIF 1.17M, CHGOFF 143K, CENSORED 372K, DROP 262K). `CLAUDE.md` backlog → phased roadmap.
- **2026-06-22 — PHASE 1 (start) — ANALYSIS survival (KM + competing risks).** Shipped
  `analysis/survival/` (deterministic CIF estimator cross-checked vs lifelines Aalen-Johansen).
  Findings: charge-offs hit early (median 51 mo vs 70 for payoff); censoring-correct lifetime
  charge-off 13.5% (FY2000–15) just below resolved-only 14.4% (validates prior method); GFC
  cohort 10-yr CIF 21.6% vs ~5–7% calm; sector ordering (RE/Finance high, Health/Ag low) holds.
  Logged in `FINDINGS.md`.
- **2026-06-22 — RE-EVAL + cub bootstrap.** Independent audit → prioritized fixes/redirections
  (reframe C1 to crisis-amplifier; relabel national results as all-7(a) base rates + run
  acquisition-only cut; guarantee-net severity; reconcile 14.4/14.6; geography base rates).
  Adopted `cub` as the `/cub-do` harness: added `analysis/_lib/paths.py` (SMB_DATA_DIR data
  resolution so worktree jobs reach the data), `analysis/verify_determinism.sh` (re-run-twice
  hash guard, passes), `cub.env.example`; gitignored `cub.db`/`cub.env`. Refactor preserved all
  CSV outputs byte-for-byte. cub session-state initialized via CLI. Plugin install pending (user).
- **2026-06-22 — R3 geography base rates — via /cub-do (first full loop).** cub job
  `geo-base-rates-001`: brief → baseline-guard → worktree → cub-worker → check → cub-reviewer
  (done @0.93) → advance-target merge. Shipped `analysis/geography/` (state + metro/nonmetro
  charge-off base rates). Finding: WI 10yr CIF 8.1% vs ~12.7% national, below Midwest peers
  (IL 16.3%); rural<urban (composition artifact). Validated the cub worktree+SMB_DATA_DIR loop.
- **2026-06-22 — R2 acquisition-only cut — via /cub-do (job acq-subset-001, reviewer done @0.97).**
  Shipped `analysis/acquisition-subset/`. Scope correction: acquisition flag ('Change of
  Ownership') is FY2018+ only → prior FY2000-2015 findings are all-7(a). Finding: acquisitions
  charge off less than existing/startup at every horizon (3yr CIF 0.5% vs 1.6% vs 2.0%) but
  ~70% censored → provisional. Merged to main; OPEN_Q #2 closed.
- **2026-06-22 — R4 guarantee-net severity — via /cub-do (job severity-net-001, done @0.97).**
  Shipped `analysis/severity/`. Lender bears ~⅓ of charge-off dollars, taxpayer ~⅔
  (Retail-45 gross 10.2% → lender 3.1% / taxpayer 7.1%). Guarantee ~flat across sectors → does
  NOT re-order them; policy-driven over time (Recovery Act bump). Opens Phase 2; OPEN_Q #3b closed.
- **2026-06-22 — F1 canonical-cohort reconcile — via /cub-do (job cohort-reconcile-001, done @0.93).**
  Added `analysis/_lib/cohort.py` (+ cohort_check.py) imported by both chargeoff/vintage scripts;
  output-preserving (CSVs byte-identical, independently verified). Canonical overall = 14.4%
  (N=815,101); 14.6% = valid-NAICS subset. Per-folder RECONCILIATION.md.
- **2026-06-22 — R1 reframe C1 — via /cub-do (job reframe-c1-001, done @0.95).** THESIS.md C1
  reframed to "crisis amplifier / conditionally confirmed" (sector predicts in downturn vintages,
  not calm years; vintage dominates); FINDINGS note added. Doc-only. ALL audit fixes (R1-R4, F1)
  now complete; cub metrics: 5/5 jobs passed.
- **2026-06-22 — PHASE 2 — required-return model — via /cub-do (job required-return-001, done @0.92).**
  Shipped `analysis/required-return/` (deterministic buyer equity-return model: empirical p_fail
  × assumed deal economics; PME/size-premium benchmark; one-way sensitivity). Base: survive-IRR
  ~62%, expected-IRR ~49%, breakeven exit 1.25× SDE — but framed as an optimistic CEILING:
  assumptions dominate, the only empirical input (p_fail) barely moves it; C5 unresolvable without
  calibration (Phase 5). Independently verified arithmetic + honest framing before merge.
- **2026-06-22 — /cub-review (human) + PHASE 3 step 1 — Wisconsin deep-dive.** Ran /cub-review:
  user confirmed all 6 prior passes; discarded an interrupted WI job and rebuilt cleanly. Shipped
  `analysis/wisconsin/` via /cub-do (job wisconsin-overview-002, done @0.93): WI 10yr CIF 8.1% vs
  ~12.7% national, below national peers EVEN within sector (real WI/lender effect, not just mix);
  community banks lowest charge-off; acquisitions provisional. Verified WI entity sources →
  `data/cards/wisconsin-entity-sources.md` (DFI registry $5/mo, free statewide parcels) for the
  entity-resolution step. Defines the ≈44k WI target universe.
- **2026-06-22 — Phase 1 deepening — covariate hazard model — via /cub-do (job hazard-model-001, done @0.88).**
  Shipped `analysis/hazard-model/` (discrete-time cloglog; 1.68M loans / 10.8M person-periods /
  143K events). BOTH the WI advantage (adjusted HR 0.74) and the sector effect (HRs 1.07–1.94 vs
  Health Care; ~1.9× spread) SURVIVE controls → not confounds. Term dominates structure (>120mo HR
  0.18). Caveat: robust but not lender-clustered SEs. Fixed a prose p-value typo post-merge.
- **2026-06-22 — Phase 3 / C4 pilot — WI entity-status validation (network ingest).** Built+ran
  `analysis/wi-entity-resolution/` (sample → polite DFI scrape → analyze_c4). Pilot 120 lookups:
  WI DFI 403-blocked after ~30 (88/120 blocked), 9 matched. Directional: CHGOFF 4/4 dissolved vs
  PIF 2/5 (OR≈9) — consistent with C4 but tiny-N, NOT a validation; scrape doesn't scale → needs
  the bulk DFI file. Name-match ~25-31%. Logged honestly in FINDINGS as preliminary.
- **2026-06-22 — Lender effects — via /cub-do (job lender-effects-001, done @0.93).** Shipped
  `analysis/lenders/`. Disconfirms simple hypotheses: lender scale non-monotone (5000+ lenders
  WORST at 16.6%); ~10× spread across top-30 lenders (Live Oak 2.7% .. Popular 31.8% CIF); WI is
  LESS concentrated than median (HHI 0.039) so its advantage is NOT a concentration story.
  Descriptive (lender vs borrower selection unidentified). cub: 9/10 jobs passed.
- **2026-06-22 — /cub-crosscheck (adversarial) on 4 artifacts + FIXES.** Ran reviewer+critic
  independently on required-return, hazard, lenders, C4. **4/4 DIVERGED** (reviewer pass, critic
  fail) — each critic found a real issue the reviewer-only checks missed. Fixes: (1) required-return
  Expected_IRR was E[MOIC]^(1/H)-1 (overstates at high p_fail) → replaced with prob-weighted
  per-path return; p_fail now a ~31pp driver (not "6pp"), base 48.7%, stress(p=.22) 26.5%.
  (2) C4: added Fisher p=0.43 (NOT significant) + dissolved≠closure → demoted to feasibility demo.
  (3) lenders: symmetric censoring caveat — Live Oak 2.7% is a young-book artifact (mean FY 2020).
  (4) hazard: clustering caveat — critic's premise refuted (WI has 554 lenders/HHI 0.039), effect
  robust; clustered-SE still the follow-up. All FINDINGS/READMEs corrected; determinism holds.
- **2026-06-22 — Lender FE / clustered SE robustness — via /cub-do + crosscheck (job lender-fe-001).**
  Shipped `analysis/lender-fe/` (pyfixest LPM; N=800,080; 3,925 lender clusters). KEY: the WI
  advantage survives lender clustering (M1 -3.9pp p=0.0001) but NOT lender FE (M2 -1.6pp p=0.16) ->
  WI is LARGELY LENDER COMPOSITION, not pure geography (revises the WI story). Sector survives BOTH
  (major sectors robust within-lender; Mining(21) flips - noted). Ran reviewer+critic crosscheck
  (divergence: minor sector-set nuance, folded in). cub: 10/11 jobs passed.
- **2026-06-22 — Sector×vintage crisis-amplifier — via /cub-do + crosscheck (job sector-vintage-001).**
  Shipped `analysis/sector-vintage/` (pyfixest LPM sector*crisis interactions + lender-clustered SE;
  model-free spread cut). Cross-sector charge-off spread ~2.8x wider in crisis vintages (3.9x excl
  small sectors); 19/23 sectors significant positive crisis interaction (Bonferroni-robust); RE/
  Finance amplify most; Ag/Mining counter-cyclical vs Health Care. Rigorous C1 crisis-amplifier.
  Crosscheck: initial critic false-negative (pre-merge path); re-ran post-merge -> VALID caveat
  (interaction can't separate macro GFC from boom-era sector underwriting laxity), folded in.
  Lesson: run crosschecks POST-merge or point agents at the worktree.
- **2026-06-22 — Phase 4 causal RDD ($150k guarantee threshold) — via /cub-do + crosscheck (job rdd-guarantee-001).**
  Honest NULL: RDD INVALID (9.7x round-number heaping at $150k; McCrary disc -0.63 p=0.03; weak ~6pp
  first stage). Crosscheck (post-merge) caught a MATERIAL bug: exact-$150k heap mis-assigned to
  treatment -> spurious negative discontinuity; fixed (D=x>0 + donut spec) -> flips to +2pp
  insignificant. No credible guarantee effect on charge-off. 6/6 substantive crosschecks have found
  real issues -> adversarial critic is now standard.
- **2026-06-22 — HIGHER LEVEL: OOS predictive charge-off model — via /cub-do + crosscheck (job predictive-001).**
  Shipped `analysis/predictive/` (sklearn GBM; temporal train FY2000-10 / test FY2011-15; AUC/Brier/
  calibration/permutation importance). The crosscheck CRITIC caught a FATAL LEAK: term_months reflects
  the snapshot maturity date (modified during distress) -> spurious AUC 0.96. De-leaked (term_months
  removed): honest AUC 0.61, miscalibrated across the GFC->calm regime shift (over-predicts).
  term_months-leak documented as a data-quality finding (standard 0.11% vs non-standard 14% chgoff).
  7/7 crosschecks find real issues; this one prevented a flat-wrong headline. Added scikit-learn.
- **2026-06-22 — SCOPE EXPANSION recon (3 scouts) -> docs/EXPANSION.md.** Mapped the frontier as
  LAYERS on the loan spine: (A) macro/local-economy covariates — FHFA HPI [VERIFIED pullable now,
  keyless], FRED/BLS/Census [free keys] — to replace vintage FE with measured shocks (attacks the
  sector-vintage macro-vs-underwriting gap); (B) SBA-family — 504 [in hand], PPP ~11M [COVID
  natural experiment], EIDL; (C) multi-state free SoS registries + USASpending -> C4 at scale
  (beyond WI/N=9); (D) BizBuySell/DealStats/Search-Fund -> calibrate the required-return model (C5).
  Zero-dependency next moves: FHFA-HPI macro merge + the 504 analysis.
- **2026-06-22 — 4 LAYERS IN PARALLEL (macro-HPI + 504 done; PPP + registries verified).** macro-HPI:
  house-price shock strongly predicts charge-off LEVELS (coef -0.149) but the absorption test was
  under-specified (crosscheck withdrew the 'not house-price driven' claim; macro-vs-underwriting
  OPEN). 504: comparable to 7(a) (~12-16% vs 14.4%, flips on PAIDINFULL(LIQ) classification; crosscheck
  reframed 'lower' -> 'comparable'); surfaced a to_parquet.py 504 event mis-map bug. PPP verified (13
  CSVs ~5.4GB, names present <$150k) + downloading; registries verified (FL/TX/OH free bulk; TX in hand).
  Crosschecks now 8/9 substantive catches real. Next: PPP match analysis + multi-state C4.
- **2026-06-22 — PPP↔7(a) COVID linkage (job ppp-linkage-001).** 25.8% match (55% for 2016-19
  vintage). COVID cohort: PPP-matched charge-off 2.51% vs 7.96% unmatched. Crosscheck found
  IMMORTAL-TIME bias (failing-during-PPP-window -> couldn't apply) = ~32% of the gap mechanical;
  selection = rest; residual ~-3.7pp, sign robust, NOT causal. Documented + landmark fix logged.
  PPP ingest -> data/parquet/ppp_borrowers.parquet (11.47M). Next: multi-state C4 (TX/FL/OH).
- **2026-06-23 — MACRO LAYER (centerpiece): geo-crosswalk + macro panel + macro-mechanism + triplediff.**
  Built geo_crosswalk (county->FIPS->CBSA, 96.5%) + macro_panel (HPI county/MSA/state cascade, FRED
  state UR/GDP; dHPI_3yr 90%, GFC-correct). macro-mechanism (Spec A): sector x local-shock appears to
  absorb ~66% of sector x crisis -- but crosscheck caught this is mostly between-year collinearity;
  clean within-year ~3%. macro-triplediff (Spec B+C): genuine but MODEST local-macro signal (RE/Const/
  Accom phi<0 sig; sand-state +14.4pp), GFC-specific for RE/Const. Honest verdict: BOTH macro &
  underwriting, sector-heterogeneous; macro is a strong predictor of charge-off LEVELS (dHPI/dUR
  p<0.001). Also fixed 504 event-mapping bug at source. 10/11 crosschecks find real issues.
- **2026-06-23 — macro layer cont'd: macro-variance + underwriting-proxy + macro-stress (+ crosschecks).**
  Variance: measured macro co-moves with ~all vintage-FE variance (but realized-forward => descriptive,
  not mechanism - crosscheck reframed). Underwriting-proxy: observable loan-structure laxity absorbs ~0
  beyond macro -> sector residual is UNOBSERVED. Macro-stress: GFC-anchored sensitivity (base 14.6% ->
  +6pp UR/-30% HPI ~35%; crosscheck withdrew the circular 'validation' framing). 12/13 crosschecks find
  real issues. Macro layer (mechanism + variance + stress) complete; remaining: PPP landmark, FL C4, compile.
- **2026-06-23 — C5 close on free benchmarks (job c5-benchmark-001).** Macro-conditioned p_fail
  (from macro-stress) + free benchmarks (Stanford ETA ~32%, PME ~9%): expected-IRR 48.7% (base) ->
  31.6% (moderate) -> 5.2% (GFC-analog, FALLS BELOW PME). Compensatory in normal states, NOT robust
  under severe stress; base case an optimistic ceiling. THESIS C5 updated. PPP landmark also merged.
  Remaining: FL C4 (download resuming ~900MB/1745), compile.
- **2026-06-23 — External validation (OPEN_QUESTIONS #8).** Reconciled our 14.4% resolved / 31.6%
  FY2007 / 13.5% CIF against SBA Loss Report + GAO/CBO + Glennon-Nigro. Verdict: credible & consistent
  once definitions aligned (annual-UPB vs lifetime-cumulative; charge-off vs default vs purchase vs
  subsidy; snapshot vs seasoned; resolved vs censoring-correct). analysis/external-validation/ (web
  benchmarks source-tiered: SBA/GAO/CBO/academic authoritative; trade indicative). Done while awaiting
  the FL download for C4.
- **2026-06-23 — FL C4 validation at scale (job entity-resolution-fl-001) + COMPILE.** Florida Sunbiz
  zip (Deflate64, cracked via inflate64) -> 12.6M-entity parquet -> matched 24k recent FL 7(a)
  borrowers (79.8%): P(inactive|CHGOFF) 80.3% vs P(inactive|PIF) 33.3%, OR 8.15, p~0 (T2 zip OR 9.44);
  holds within every vintage (timing confound defused). C4 VALIDATED at scale (vs WI pilot N=9 p=0.43).
  Then COMPILED paper/PAPER.md (10 sections) + book/BOOK.md (8 chapters) from the knowledge base.
- **FL C4 crosscheck PASSED (2026-06-23):** critic found no sustaining objection; timing confound inverted -> OR conservative. First clean crosscheck (13/14 prior found real issues).
- **2026-06-23 — Frontier 1+2 (causal + advanced survival/ML).** ARRA-2009 guarantee DiD (downgraded to
  suggestive: parallel trends fail, censoring-asymmetric control; SBA guarantee effects hard to identify,
  echoes RDD null). survival-ML (sksurv RSF/GBSA/Cox): time-to-charge-off MODESTLY forecastable, full-data
  Cox C-index 0.66 (subsampled 0.60 underfit, corrected). hazard-tvc: local house-price declines raise
  charge-off hazard contemporaneously, but HR inflated by GFC calendar (no calendar FE; clean dynamic
  modest per macro-mechanism). Installed sksurv/econml/linearmodels/doubleml/wildboottest. 15/17
  crosschecks find real issues (incl 3 this batch).
- **2026-06-24 — Frontier 2 advanced survival/ML complete (4 methods).** survival-ML (C-index 0.66
  modest), hazard-TVC (local price decline -> 2.4-3.8x hazard, GFC-calendar-confounded), Fine-Gray
  (subdistribution: long-term loans NOT safe for lifetime CIF, sHR 0.81 vs cs 0.18; IPCW bug found+fixed),
  DML (collapsed to regularized-OLS under determinism -> ATE -0.13 recovers LPM by construction, framing
  downgraded). All 4 had crosscheck FAILs corrected. Meta: method sophistication doesn't overcome the
  data's structural limits. ~17/21 crosschecks find real issues.
