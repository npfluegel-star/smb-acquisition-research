# CLAUDE.md — SMB Acquisition & Lower-Middle-Market Research Program

> Drop this file in the repo root. Claude Code reads it automatically at the
> start of every session. It defines the mission, the source stack, the rules
> that keep a multi-month research program honest, and the standing backlog.
> Edit it as the program evolves — it is the single source of truth.

---

## 0. Mission

Become the person who actually understands the economics of small-business
acquisition — survival, succession, transaction markets, returns — at a level
the existing literature does not currently deliver. The asset-class angle
(acquisition returns, transaction-market frictions, succession economics,
fragmented-industry consolidation) is under-studied relative to public equities.
The firm-dynamics literature (Census microdata) is rigorous but answers
different questions. We live in the gap between them.

This is a long-horizon expertise project, not a deliverable. Every session adds
to a permanent, verifiable knowledge base. We optimize for *true and durable*,
not *fast and impressive*.

### Committed wedge (decided 2026-06-22)

**SBA-financed micro-acquisition as an asset class.** *Treat the SBA-financed
micro-acquisition as a leveraged, illiquid, owner-dependent, credit-like asset;
estimate its survival and loss empirically at national scale, validate the
"loan outcome ≈ business outcome" assumption in an entity-resolved **Wisconsin**
laboratory, and translate that into the required return a buyer should demand.*

- **Geography:** Wisconsin is the deep, entity-resolved laboratory; the nation is
  the benchmark / base-rate backbone. (Federal-bulk layer first; WI entity joins
  are the deliberately-last hard work — principle #4.)
- **Outputs:** one living knowledge base that compiles into TWO artifacts — an
  academic-style working **paper** (`/paper`) and a practitioner **book/guide**
  (`/book`). Both are *compiled from* FINDINGS + `/analysis`, never the primary
  store of numbers.
- **Econometrics:** descriptive + robustness first, then causal (RDD/DiD/IV). The
  shared method spec lives in `/docs/METHODS.md`; the wedge + falsifiable claims +
  honest ceilings live in `/THESIS.md`.
- **Honest ceiling:** SBA data yields *loan/credit* outcomes, not *equity* returns.
  "Required return" is an explicit, assumption-driven model benchmarked to PME —
  never a measured IRR.

## 1. Operating principles (read every session)

1. **Cite or flag — never fabricate.** The single worst failure mode for an
   LLM-driven literature program is inventing plausible citations. Every paper,
   author, year, journal, and statistic MUST be verified against a primary or
   reputable secondary source before it enters the knowledge base. If a citation
   cannot be verified this session, write `[UNVERIFIED]` next to it. Never
   convert an unverified claim into a clean one without checking.
2. **Tag every claim by evidence tier.** Mark each substantive claim as:
   `[PRIMARY]` (peer-reviewed / official statistical agency / SEC / regulatory),
   `[PRACTITIONER]` (consultancy, broker, advocacy nonprofit, trade group),
   or `[INFERRED]` (our own computation or reasoning). Practitioner numbers on
   succession and multiples are everywhere and are often advocacy-shaped — never
   launder them into primary facts.
3. **Distrust round numbers about the "silver tsunami."** $5T, 6M businesses,
   92/5/3 closure splits — these recur across sources that share weak underlying
   methods. Trace every one back to its actual estimation method. Disagreement
   between sources is itself a finding worth logging.
4. **Entity resolution is the hard 80%.** Tying a registry entity to a property
   to a license to an SBA loan record has no shared key. Build the clean
   federal-bulk layer first; add states one at a time; save cross-source entity
   resolution for last. Do not start with the hardest join.
5. **Watch suppression in thin geographies.** Census CBP suppresses/noise-infuses
   small NAICS×geography cells. Rural/small-town cells are exactly where this
   bites. Validate any imputation against a county we can ground-truth before
   trusting rural numbers.
6. **Reproducibility.** Every dataset pull logs source URL, retrieval date, and
   file hash. Every computed number is regenerable from a script in `/analysis`.
   No hand-edited numbers in the findings ledger.

## 2. Verified source stack (primary, pipeline-able)

> All URLs verified live as of program start. Re-verify on first use each session.

- **SBA 7(a)/504 FOIA loan data** — borrower, lender, amount, NAICS, geography,
  jobs, and *loan status* (paid-in-full / charged-off / current). CSVs segmented
  by decade, with data dictionary, updated quarterly. The backbone for survival
  and return base rates and for recent-transaction signal.
  `https://data.sba.gov/dataset/7-a-504-foia`
- **Census County Business Patterns (CBP) + ZIP Code Business Patterns (ZBP)** —
  annual establishment counts, employment, payroll by 2–6 digit NAICS down to
  county and ZIP, via API. Market-structure backbone. Mind cell suppression.
  `https://www.census.gov/data/developers/data-sets/cbp-zbp/cbp-api.html`
- **Census Business Dynamics Statistics (BDS)** — firm age/size, entry, exit,
  job creation/destruction time series. The lens for the Haltiwanger tension.
- **BLS Quarterly Census of Employment and Wages (QCEW)** — near-complete
  county×NAICS employment and wages (UI-based). Trend and seasonality.
- **Census Annual Business Survey (ABS)** — owner demographics (age, etc.),
  aggregated and noise-infused in public form. Fine-grained owner age by small
  geography requires FSRDC restricted-data access (later upgrade, needs an
  approved project + institutional sponsor via CMC faculty).
- **IRS SOI county-to-county migration** — population/AGI flows; demand-growth
  signal for a target geography.
- **USASpending** — government-contract revenue lines to verify.
- **State Secretary of State business registries** — entity name, registration
  date (age proxy), status, agent, officers. ~12+ states offer bulk downloads;
  rest require scraping. No national API.
- **UCC filings (via SOS)** — liens on equipment/receivables → existing debt
  structure and lender relationships before any financials.
- **County assessor/recorder** — real property ownership, assessed value,
  mortgages. Critical when the business owns its building (common in trades).
- **State professional licensing boards** — near-census of legitimate operators
  in licensed trades (contractor/electrical/plumbing/HVAC), often with issue
  date and disciplinary history. The target universe for a licensed-trade thesis.
- **BizBuySell / BizQuest / broker networks** — listing data + BizBuySell
  quarterly Insight Report (median multiples/SDE by sector/region). Treat listing
  financials as seller-marketed, not diligence.

## 3. Literature bodies to master (with the standing question each opens)

- **Firm dynamics (rigorous core).** Haltiwanger–Jarmin–Miranda (2013);
  Decker–Haltiwanger–Jarmin–Miranda (dynamism decline); Foster–Haltiwanger–
  Syverson. → *If small old firms don't organically grow, where does ETA value
  creation actually come from?*
- **Search funds / ETA (thin, practitioner-dominated).** Stanford GSB Search
  Fund Study (Kelly & Heston, biennial since 1996; 2024 ed. through YE2023);
  IESE international; Ruback & Yudkoff. → *Is the reported IRR alpha, or fair
  compensation for leverage + illiquidity + size + selection + key-person risk?*
- **Succession / "silver tsunami" (advocacy-soft).** McKinsey, Project Equity,
  Gallup, Cerulli; academic side thin (Wiklund et al. 2013 note the gap). →
  *What are the real closure-vs-sale-vs-transfer rates by NAICS × geography from
  administrative data?*
- **Information economics of sale markets (theory-rich, empirically empty).**
  Akerlof lemons; Diamond–Mortensen–Pissarides search/matching (via housing
  adaptations). → *Is the brokered SMB market structurally adversely selected,
  and what do matching frictions do to price and time-on-market?*
- **Org capital / owner-dependence.** Eisfeldt–Papanikolaou; Prescott–Visscher.
  → *Does measurable owner-dependence predict post-acquisition survival?*
- **Valuation / size premium.** Fama–French SMB; Asness et al. (2018);
  Damodaran private-company valuation. → *What's the right required return for a
  micro-cap private acquisition?*
- **PE returns methodology (transferable).** Kaplan–Schoar PME; Harris–Jenkinson–
  Kaplan; Phalippou. → *Apply PME + factor decomposition down-market.*
- **Relationship lending.** Petersen–Rajan; Berger–Udell. → *Lender behavior and
  default in the SBA-financed acquisition channel.*
- **Geography of entrepreneurship.** Glaeser–Chatterji–Kerr; Moretti. → *Does ETA
  behave differently in thin mid-size/rural markets than in metros?*

## 4. Session taxonomy

Run one session type at a time; name the session for its type and target.

- **INGEST** — pull/refresh a dataset into `/data/raw`, document schema, log
  source + date + hash. No analysis. Output: a dataset card in `/data/cards`.
- **LITREVIEW** — take ONE literature body. Produce an annotated bibliography in
  `/lit/<body>.md`: every entry verified, evidence-tiered, with the core claim,
  method, sample, and the limitation that opens a gap. Verify each citation
  exists this session.
- **ANALYSIS** — one specific empirical cut, scripted and reproducible, output to
  `/analysis/<question>/`. Always state the hypothesis and the disconfirming
  result before running.
- **SYNTHESIS** — integrate across the above (often handed to Cowork). Updates
  `/FINDINGS.md` and `/OPEN_QUESTIONS.md`. No new data pulled here.

## 5. Repo layout

```
/data/raw         # immutable pulls, never edited
/data/cards       # one card per dataset: source, date, hash, schema, caveats
/lit              # one annotated-bibliography file per literature body
/analysis         # one folder per empirical question; scripts + outputs
/FINDINGS.md      # append-only, dated ledger of verified findings (tiered)
/OPEN_QUESTIONS.md# live backlog of questions, ranked
/SESSION_LOG.md   # one dated line per session: type, target, what shipped
```

## 6. Findings ledger discipline

`/FINDINGS.md` is append-only and dated. Each entry: the claim, its evidence
tier, the supporting source(s) with verified citation, the method/sample, and
the strongest objection to it. A finding with no stated objection is not done.

## 7. Phased roadmap (wedge-focused; phases overlap, LITREVIEW threads throughout)

> Done so far: INGEST SBA 7(a)/504 FOIA (dataset card + manifest); ANALYSIS
> charge-off by NAICS; ANALYSIS vintage-vs-industry + severity. See `SESSION_LOG.md`.

- **Phase 0 — Re-architect.** Wedge into `CLAUDE.md`; `THESIS.md`; `docs/METHODS.md`;
  econometrics tooling; SBA→parquet; `/paper` + `/book` + `/lit` skeletons.
- **Phase 1 — National risk spine (survival + robustness).** `/analysis/survival`:
  Kaplan-Meier + competing-risks (PIF vs CHGOFF), discrete-time cloglog hazard,
  Cox PH (lender-clustered SE, vintage strat, Schoenfeld). Uses the true event
  dates so censored `CURR` loans count. Supersedes the point-in-time rates.
- **Phase 2 — Severity, lender economics & the required-return model.**
  Guarantee-net LGD, dollar-weighted loss, lender-IRR proxy; assumption-driven
  buyer-return model + PME benchmark + size-premium decomposition with sensitivity.
- **Phase 3 — Wisconsin laboratory & entity resolution (centerpiece).** INGEST WI
  DFI registry + UCC, WI DSPS licensing, WI assessor/parcel; resolve loan→registry→
  license→property; VALIDATE charge-off≈dissolution / PIF≈still-active; owner-age &
  real-estate-backing proxies; WI-vs-national.
- **Phase 4 — Causal identification.** RDD on SBA guarantee-tier thresholds (McCrary
  first); DiD around GFC / COVID-PPP / fee changes; 7(a) vs 504.
- **Phase 5 — Context layers.** LITREVIEW (firm-dynamics, ETA, PE-returns,
  relationship-lending, SBA-default); CBP/BDS/QCEW market-structure + fragmentation
  (HHI) national & WI; ABS owner-age; BizBuySell pricing to calibrate returns.
- **Phase 6 — Compile & audit.** Assemble `/paper` + `/book` from FINDINGS +
  `/analysis`; robustness/citation audit; OPEN_QUESTIONS triage. Repeat the cycle.

## 8. Honest scope flags

- Fine-grained owner demographics need FSRDC restricted access — scope public-
  data work first; treat RDC as a later upgrade pursued through CMC faculty.
- Listing-site financials are marketing, not diligence — sourcing/sentiment only.
- Roll-up value-creation claims are largely untested academically; treat current
  consolidation theses (HVAC/home-services/vet/dental) as hypotheses, not facts.
