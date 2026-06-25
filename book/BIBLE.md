# BOOK BIBLE — the controlling spec for *What Are You Actually Buying?*

**Read this before writing any chapter.** It exists so 12 separately-written chapters stay consistent:
same voice, same recurring cast (with the *same* numbers each time), and a single sourced palette of
real figures. If a number isn't in the PALETTE below (or in FINDINGS.md), don't put it in the book.

---

## 1. What this book is

A full-depth, genuinely fun, narrative-driven book about the real risk, loss, and return of buying a
small business with an SBA loan — built from the full SBA 7(a)/504 FOIA loan universe (~1.9M loans).
Audience: smart, curious would-be buyers (and a few friends). **Not** an academic paper; it should read
like *The Big Short* meets a slightly unhinged finance newsletter.

## 2. Voice & style rules

- **Register:** Michael-Lewis narrative + punchy, edgy, snarky humor. Page-turner energy, emotional
  stakes, scenes and characters. Jokes, asides, riffs welcome. Swearing-adjacent attitude is fine;
  keep it clever, not crude.
- **THE ONE HARD RULE: every number is real and traceable.** Numbers come from the PALETTE (§5) or
  FINDINGS.md. You may round for readability ("about a third," "one in seven") but never invent or
  exaggerate a figure. The humor lives in the *connective tissue*, never in the data.
- **Honesty is the brand and half the jokes.** This is the anti-hype business book: every other book
  stops at the impressive number; we tell you why it's probably an upper bound. Lean into it.
- **POV:** narrator is **"we"** (the researchers). The reader is **"you"** (the would-be buyer).
- **Composites are labeled.** Any invented person/deal is flagged as illustrative at first mention
  ("a composite we'll call…", "stitched from the medians; no single real borrower"). Real, named,
  public-record entities (lenders, sectors, states, vintages) are used as themselves.
- **Length:** ~2,500–3,200 words/chapter. Total target ~30k+.
- **Each chapter:** cold-open hook → the question → the investigation (numbers as reveals) → a case
  study → the twist/caveat → a "so what do you DO" landing.

## 3. The recurring cast (use consistently; never change their attributes)

- **The narrator ("we")** — researchers who keep hunting for a clean, confident answer and keep getting
  humbled by the data and by the Critic. Curious, self-deprecating, a little obsessive.
- **The Critic** — our adversarial fact-checker (real: an independent red-team pass on every result).
  Recurring foil; keeps catching us overclaiming. **Caught and corrected a real overclaim in 25 of our
  26 checks.** Running gag *and* the book's credibility. Treat as a dry, merciless character.
- **The Data** — an unreliable narrator / charming con artist. Introduced via the `term_months` leak
  (Ch.2). It will happily make you feel like a genius right before it ruins you.
- **FY2007** — the recurring villain vintage. The worst year to have bought. **31.6% charged off.**
  Bring it back whenever a cohort/vintage point lands.
- **Dave Brennan** *(composite, illustrative)* — buys **"Gulfview Landscaping," a Tampa, FL landscaping
  company, in 2006**, at the top of the boom. SBA 7(a) loan **~$200K**, **10% down (~$20K of his own
  money + a HELOC)**, **~11.5% rate**, bought at **~3.0× SDE**, 25-year term, **personal guarantee on
  his house**. He is the vintage-villain's victim. Fixed attributes — same in every chapter.
- **Maria Reyes** *(composite, illustrative)* — buys the **same** Gulfview Landscaping (an identical
  twin business) in **2012**, in the calm after the crash. Same structure (~$200K, 10% down, ~11.5%,
  3.0× SDE). The lucky vintage. She rides the recovery. Same deal as Dave in every way *except the year
  she signed* — that's the whole point of Ch.4.
- Use one-off labeled composites sparingly elsewhere (e.g. a 2006 mortgage-broker buyer in Ch.5). Keep
  the core cast small: Dave & Maria are the spine.

## 4. Running gags / motifs (thread these for continuity)

- **"The data, undefeated."** Every fancy attempt to prove *causation* loses. Build it across the book;
  it pays off in Ch.10.
- **The Critic's body count** (25 of 26). Reappears whenever we're tempted to brag.
- **FY2007 as Freddy Krueger.** The vintage that keeps coming back.
- **"It's an upper bound."** Our catchphrase of honesty — deploy as a deadpan refrain.
- **Same deal, different year** (Dave vs Maria) — the cleanest dramatization of vintage dominance.

## 5. THE NUMBER PALETTE (every figure must trace here or to FINDINGS.md)

**Headline / cohort**
- Universe: ~1.95M 7(a) + ~227K 504 loans, FY1991–present. Canonical resolved cohort: 7(a) FY2000–2015,
  **N=815,101**, overall charge-off **14.4%**; censoring-correct lifetime **13.5%** (8.3% by 5yr,
  12.7% by 10yr).
- Survival timing: median **~51 months (~4.3 yr)** to charge-off vs **~70mo (5.9yr)** to payoff; CIF
  plateaus **~year 8**.

**Vintage (Ch.4) — the villain**
- Vintage explains **~12×** the loan-level charge-off variance of 2-digit sector (eta² 0.069 vs 0.006).
- **FY2007 cohort: 31.6%** resolved charge-off. GFC cohort (FY2005–09) 10-yr CIF **21.6%**; calm years
  **~5–7%**.

**Sector (Ch.5)**
- Cross-sector charge-off ranges **~8%→19%** (~2.3×). Highest: Real Estate 18.8%, Retail ~17%,
  Wholesale 17%, Construction 16%. Lowest: Health Care **8.0%**, Agriculture **7.6%**.
- **Restaurants (Accommodation & Food, NAICS 72) = 15.0% — average, not worst** (myth-buster).
- The real killers (4-digit): **mortgage/loan brokers — credit intermediation NAICS 5223 = 39%**;
  **Real-Estate agents NAICS 5312 = 29%**.
- Sector is a **crisis amplifier**: cross-sector spread **2.8–3.9× wider** in GFC-era vintages
  (0.209 crisis vs 0.074 calm). LPM crisis interactions: **Real Estate +14.4pp, Finance +13.1pp**
  (19 of 23 sectors significantly positive). Spearman rank-stability ρ≈0.85–0.92 in GFC vintages vs ~0
  in calm years.

**Loss / severity (Ch.6)**
- Dollar-weighted: **Retail worst per dollar (10.2%)**; Real Estate highest by *count* (18.8%) but among
  *lowest* per dollar (5.6%) — because its failed loans are **small** (median charged-off **$35K** vs
  **$75K** paid-in-full, ratio 0.47).
- Guarantee split: **taxpayer bears ~⅔, lender ~⅓** of charged-off dollars; guarantee fraction flat
  across sectors (~0.59–0.70). Recoveries ~30–50% (charge-off overstates net loss).
- The absurd outlier: **one retail record had a charge-off ≈9,109× its approval** (why we use medians).

**Required return / C5 (Ch.7)** — *a model, not a measurement*
- Base deal: **3.0× SDE entry, 10% equity, 11.5% rate, 10-yr term, 5-yr hold**.
- Macro-conditioned expected IRR: **base p_fail 0.083 → 48.7%**; **moderate stress 0.189 → 31.6%**
  (≈ the search-fund anchor); **GFC-analog 0.351 → 5.2%, BELOW the ~9% public-equity (PME) bar**.
- It's an **optimistic ceiling**: omits taxes/capex/illiquidity (~−10–20pp + −3–5pp), assumes the entry
  multiple. Benchmarks: Kaplan-Schoar PME ~9%; Stanford GSB search-fund ~30–35%.

**Validation / C4 (Ch.8)**
- Wisconsin pilot: CHGOFF 4/4 dissolved vs PIF 2/5, OR≈9, **but N=9, Fisher p=0.43 (not significant)** —
  a feasibility demo.
- **Florida at scale: 21,887 FL borrowers (FY2010+; 2,765 charged-off + 19,122 paid) matched to Sunbiz
  (12.6M entities); 17,458 matched (79.8%). P(inactive | charge-off) = 80.3% vs P(inactive | paid) =
  33.3%; OR 8.15, Fisher p ≈ 0** (name+zip tier OR 9.44). Holds within every vintage (FY2011 91% vs
  46%; FY2015 88% vs 34%). [Book may round to "nearly 22,000 borrowers / 17,458 matched". The figure
  "24,325" that appears in some older docs is WRONG — do not use it.]
- Texas: corp borrowers, P(active franchise filer | paid) 12.2% vs **| charge-off 3.3%; OR 4.05,
  p≈2.6e-58** — same direction, but an **upper bound** (active-only list; charged-off corps smaller —
  median $150K vs $200K — and small TX corps are exempt, so they file less even alive).
- Census BDS market benchmark: within-state, non-GFC firm-death→charge-off coefficient **+0.22
  (p=0.004)**; GFC co-spike asymmetric — SBA **×3.06** vs business-death **×1.17** (SBA borrowers far
  more cyclical).

**Lender (Ch.9)**
- **~10× spread** across top lenders. **Live Oak 2.7%** (but a young-book artifact — mean approval FY
  ~2020, so the low number is unproven, not skill). High end: **Capital One / Popular ~31%**, Bank of
  Hope ~30%. Scale is **non-monotone** — the highest-volume lenders (5000+ loans) are the *worst*
  (**16.6%**).
- Wisconsin: state 10-yr CIF **8.1% vs ~12.7% national**; conservative community banks (**Bank First
  3.4%**, Summit CU 4.0%); WI is *un*concentrated (HHI 0.039 < US median 0.064).
- Frailty decomposition: of the raw **~6.7× P10–P90** lender spread, **~52–64% is borrower/loan
  composition** (pseudo-count dependent), leaving a genuine but bounded **~3.1–3.4×** lender effect
  (exposure-weighted; top 1% of lenders hold ~65% of exposure). Wisconsin's edge largely **vanishes
  under lender fixed effects** (−3.9pp → −1.6pp, not significant).

**The data lies (Ch.2)**
- `term_months` leaks the outcome (snapshot maturity, modified in distress): non-standard terms carry
  **14% charge-off vs 0.11% for standard (84/120/300mo) — a 128× gap**; `is_non_standard_term` alone
  gives AUC **0.88**; including `term_months` inflates a model to a fake **AUC 0.96**, which **collapses
  to an honest 0.61** when removed. Raw status codes don't match SBA's own dictionary (`P I F`).

**Macro mechanism (Ch.4/10)**
- HPI <−20% → **38.5%** charge-off (RE 48.7%, Finance 42.9%); HPI >+20% → 8.3%. LPM dHPI coef **−0.149**.
  Sand states (AZ/FL/NV/CA) **+14.4pp**. Clean within-year cross-locality macro absorption only **~3%**.
- Stress tool (GFC-anchored, reduced-form): base 14.6% → **+6pp-unemployment / −30%-HPI ≈ 35%** charge-off.
- Survival-ML: full-data Cox test **C-index ~0.66** — only modest forecastability from origination
  features (vintage/macro, absent at origination, dominate).
- Fine-Gray: >120mo loans look safe per-period (cause-specific HR **0.18**) but lifetime subdistribution
  **sHR 0.81** — long loans aren't as safe as the annual rate implies. Crisis-cohort sHR 3.09.

**The four failed causal cuts (Ch.10)**
1. **RDD** at the $150K guarantee threshold — NULL & invalid (9.7× round-number heaping; the Critic
   caught a boundary mis-assignment that had flipped the sign to look "right").
2. **ARRA-2009 DiD** — treated×post **+4.1pp (p=0.024)**, moral-hazard direction, **but parallel trends
   fail** (pre-trend is ~89% of the effect). Suggestive, not identified.
3. **Double-ML** — collapses to regularized-OLS under our determinism rules; ATE **−0.13** just recovers
   the linear model "by construction." No new robustness.
4. **Shift-share (Bartik) IV** — **strong instrument (first-stage F=50.5)** but **2SLS uninformative**:
   coefficient −0.0006, CI ≈ [−0.12, +0.12] *contains both zero and the OLS −0.055*; Hausman p=0.33.
- Sensitivity bounds (Oster δ; Cinelli-Hazlett RV): headline associations only **moderately robust**
  (a confounder explaining ~1–2% of residual variance in both T and Y overturns them); Wisconsin edge
  **fragile**.

**PPP aside (optional, Ch.8 or 10)**
- PPP-matched borrowers charge off **2.5% vs 7.96%** unmatched — but ~⅓ is mechanical immortal-time and
  the rest is selection; **not** a causal PPP effect.

**504 aside (optional)**
- 504 charge-off **12.4%–15.7%** depending on how liquidation-payoffs are classified — comparable to
  7(a)'s 14.4%, not clearly lower.

## 6. Chapter blueprints

> Each worker gets a fuller brief; this is the through-line. ~2.5–3.2k words each.

- **00 — Intro: "What Are You Actually Buying?"** Cold open: a closing table; the moment Dave signs a
  personal guarantee on his house for Gulfview Landscaping. The wedge (firm-dynamics vs ETA hype). The
  promise: the honest, funny field guide. Meet the cast (we, the Critic, the Data, FY2007). Stakes.
- **01 — The asset class nobody priced.** Why this gap exists; the ~1.9M-loan laboratory; what we can
  see and the three ceilings (no equity returns; charge-off ≠ closure; SBA selection).
- **02 — How the data lies to you.** The `term_months` con (96%→61%; 14% vs 0.11%). Status-code mess.
  Charge-off ≠ death. Introduce **The Data** as con artist. Detective energy.
- **03 — How risky is it, really?** 14% / 13.5%; median ~51 months; fate by year 8; the long-loan
  illusion (Fine-Gray). Emotional stakes (you find out early whether you made a mistake).
- **04 — When you buy beats what you buy.** Vintage ~12×; **FY2007 31.6%**; vintage = the realized macro
  path. **Dave (2006) vs Maria (2012)** — same deal, different year, opposite fate.
- **05 — The restaurant myth (and other lies you believe).** Crisis amplifier; restaurants 15% (avg);
  mortgage brokers 39%; frequency≠severity teaser. Snarky myth-busting. One-off broker composite.
- **06 — What a default actually costs.** Severity ≠ frequency; Retail 10.2%/$; $35K vs $75K; taxpayer
  ⅔ / lender ⅓; the 9,109× outlier; the gut-punch — none of it is *your* equity.
- **07 — What return should you demand?** C5 model; 49% → 5% under GFC; the 9% bar; base deal; **it's a
  model, an upper bound** (catchphrase). Dave/Maria deal economics.
- **08 — Did the loan tell the truth?** WI pilot (N=9, not sig) → **Florida (OR 8.15, the payoff)** →
  Texas (OR 4.05, upper bound) → BDS market benchmark. A real arc; the Critic downgrades the weak ones.
- **09 — It's the lender, stupid (or is it?).** 10× spread; **Live Oak 2.7% too-good-to-be-true**;
  WI community banks; frailty reveal (~52–64% is composition; ~3× genuine). Scale is non-monotone.
- **10 — The data, undefeated.** The comedy of escalating ambition: RDD (sign-flip caught) → ARRA DiD →
  DML → Bartik (F=50 but uninformative). The Critic's 25-of-26. Honesty as the punchline; the
  intellectual climax. "We can describe and bound; we cannot prove cause."
- **11 — Reading a deal (Conclusion).** The checklist (weight vintage/macro; treat sector as amplifier;
  demand a downturn-surviving return; mind the lender; remember it's an upper bound). Honest send-off.

## 7. Hard rules the Critic will enforce on each chapter

1. **Every number traces** to this palette or FINDINGS.md (exact or honestly rounded). No invented stats.
2. **Composites labeled** illustrative at first mention; no real named individual/deal presented as
   something we actually observed.
3. **Caveats survive** the jokes — if a finding is "an upper bound / not causal / a model," the chapter
   says so (it can be funny about it).
4. **Voice & craft** — opens with a hook, reads as a page-turner, stays in the established voice, and
   the recurring cast keeps its fixed attributes.
