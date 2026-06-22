# METHODS — shared econometric spec

> Every `/analysis` script should cite this file for its method and inference choices.
> Methods ranked by tractability on loan-level data with vintage + NAICS + geography +
> loan terms but **no post-acquisition financials**. Citations tagged `[VERIFIED]` were
> confirmed this session; `[UNVERIFIED]` must be checked before they enter a finding.

## Outcome & time definitions (SBA 7(a) primary)
- **Event time `t`** = months from `approvaldate` to the terminal event date:
  `chargeoffdate` (event = CHARGE-OFF) or `paidinfulldate` (event = PAID-IN-FULL).
- **Censoring:** loans without a terminal date (`CURR`, `DELINQ`, `PSTDUE`, `DEFERD`,
  `LIQUID`, `PURCH(NOT C/O)`, `CLSLN`, `SOLD*`) are right-censored at `asofdate`.
  Never/partly-funded (`CANCLD`, `COMMIT`) are dropped (no loan at risk).
- Status whitespace-normalized (`P I F` → `PIF`); see `data/cards/sba-7a-504-foia.md`
  for the full taxonomy and the data-dictionary mismatch.

## Method ladder
1. **Kaplan-Meier** survival S(t) by cohort / NAICS / geography; uses censored loans
   correctly. Pitfall: censoring is *informative* (boom-era `CURR` ≠ bust-era `CURR`)
   → always stratify/condition on approval vintage. *[VERIFIED] Kaplan & Meier 1958, JASA.*
2. **Competing risks** — CHARGE-OFF vs PAID-IN-FULL are distinct exits; report
   cumulative incidence functions (CIF), not naive 1−KM, so payoff isn't treated as
   censoring. *[VERIFIED] Fine & Gray 1999, JASA; Putter, Fiocco & Geskus 2007.*
3. **Discrete-time hazard (complementary log-log)** — the scalable workhorse for 1.95M
   loans: aggregate to sufficient statistics (counts by months/years-since-approval ×
   covariate cell), GLM with cloglog link. Natural for cohort-year admin data.
   *[VERIFIED] Allison 1982, Sociological Methodology; Prentice & Gloeckler 1978, Biometrika.*
4. **Cox proportional hazards** with covariates (loan size, term, collateral, revolver,
   guarantee %), lender + vintage handling. Test PH with **Schoenfeld residuals**;
   the GFC effect is transient, so expect PH to fail on vintage → stratify on vintage.
   *[VERIFIED] Cox 1972, JRSS-B; Therneau & Grambsch 2000.*
5. **Returns / required-return model** (Phase 2): lender loss & IRR proxy from
   `initialinterestrate`, `terminmonths`, guarantee split, LGD; buyer-return model
   benchmarked to **PME**. Honest ceiling: NOT an equity-IRR estimate (see THESIS).
   *[VERIFIED] Kaplan & Schoar 2005, J. Finance; Harris, Jenkinson & Kaplan 2014, J. Finance;
   size premium Asness, Frazzini & Pedersen 2018 (QMJ), RAST.*
6. **Causal (Phase 4):** RDD on SBA guarantee-tier thresholds (e.g. the $150k step;
   verify current rule) with **McCrary** density test for manipulation; DiD around
   GFC / COVID-PPP / Recovery-Act fee changes; 7(a) vs 504 program comparison.
   *[VERIFIED] Imbens & Lemieux 2008, J. Econometrics; Chodorow-Reich, Darmouni, Luck &
   Plosser 2022, JFE; Keeton 2000, FRB-KC Econ Review.*

## Inference conventions (apply everywhere)
- **Cluster SE on lender** (a lender's loans aren't independent); secondary cluster on
  borrower state for regional shocks; two-way where both enter. *[VERIFIED] Cameron &
  Miller 2015, J. Human Resources.*
- **Vintage fixed effects / stratification in every model** — vintage dominates
  (eta² ~12× sector); omitting it biases everything.
- **Report resolved-only vs censored-inclusive side by side**; divergence = informative
  censoring (it is). *[VERIFIED] Breslow & Crowley 1974, JASA.*
- **Thin cells:** n≥100 in main tables, n≥50 in appendix, flag below.
- **Placebo / falsification:** sample-split sector effect; in WI, reported-NAICS vs
  registry-NAICS noise check (measurement error attenuates sector effects).
- **Reproducibility:** duckdb views over parquet; deterministic `COPY ... TO` CSVs
  (stable ORDER BY incl. tiebreakers); re-run-twice hash check; model fits seeded;
  figures regenerated from scripts. No hand-edited numbers.

## Anchor & constraint literature
- **Anchor (adopt + extend covariate set):** *[VERIFIED] Glennon & Nigro 2005,
  "Measuring the Default Risk of SBA Loans," J. Small Business Management 43(4):373–388.*
- **Constraints on any value-creation story (firm dynamics):**
  *[VERIFIED] Haltiwanger, Jarmin & Miranda 2013, REStat 95(2):347–361 (young not small
  firms create jobs); Decker, Haltiwanger, Jarmin & Miranda 2016 (declining dynamism);
  Foster, Haltiwanger & Syverson 2016, JPE 124(6):1472–1527 (rising productivity dispersion).*
- **To verify before use `[UNVERIFIED]`:** any published RDD on SBA thresholds; PPP×SBA
  performance work; SBA fee/guarantee policy papers as IVs; Eisfeldt-Papanikolaou org
  capital for the owner-dependence angle.

## Tooling
`duckdb` (data layer, parquet, SQL), `lifelines` (KM/Cox/competing-risks),
`statsmodels` (cloglog GLM), `pyfixest` (high-dimensional FE), `scipy`/`numpy`/`pandas`,
`matplotlib` (figures). venv on **Python 3.11** (3.14 lacked wheels for the stack).
