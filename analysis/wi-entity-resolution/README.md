# ANALYSIS (Phase 3 / C4) — does the loan outcome track the business? (WI entity resolution)

The wedge's load-bearing assumption (THESIS claim **C4**): a charged-off loan ≈ a *closed business*
and a paid-in-full loan ≈ a *surviving* one. We test it by linking sampled WI SBA borrowers to the
WI DFI corporate registry and comparing entity **status** (active vs dissolved) across loan outcomes.

## Pipeline (run order)
1. `select_sample.py` → `data/raw/wi/sample.csv` (gitignored). Deterministic, outcome-stratified
   WI borrower sample (500 CHGOFF + 500 PIF, FY2005–2015 mature cohorts), interleaved.
2. `scrape_dfi.py [N]` → `data/raw/wi/dfi_status.csv` (gitignored). **Network ingest** — polite,
   self-identifying, 2.5s rate-limited, resumable lookup of WI DFI's public corporate search;
   best name-match → active/inactive classification. NOT in `verify_determinism.sh`.
3. `analyze_c4.py` → `c4_validation.csv` (aggregate, name-free, committed) + console 2×2 + odds ratio.

## Hypothesis / disconfirming
Hypothesis (C4): among matched entities, CHGOFF associates with **dissolved/inactive** status and
PIF with **active** status (odds ratio ≫ 1). Disconfirming: charged-off borrowers are still active
as often as paid-in-full ones (OR ≈ 1) — the loan record would then NOT track the business.

## Result so far — PRELIMINARY / DIRECTIONAL ONLY (pilot of 120 lookups)
- **The scrape does not scale.** WI DFI returned **HTTP 403 after ~30 requests** (88/120 blocked).
  Only **32 successful** lookups (16 per outcome). A robust validation needs the **bulk DFI file**
  (see `data/cards/wisconsin-entity-sources.md`), not scraping.
- Among the 9 matched entities: **CHGOFF 4/4 dissolved (100%)**, **PIF 2 dissolved / 2 active / 1
  unknown** → Haldane odds ratio ≈ **9.0**, but **Fisher exact p = 0.43 — NOT statistically
  significant**; at N=9 the data are consistent with no association (OR=1). So this is a
  *feasibility demonstration*, not even a significant hint. (Also: "Administratively Dissolved"
  usually = failure-to-file an annual report, not closure — the proxy direction itself is uncertain.)
- **Name matching is lossy:** only ~25–31% of *successful* lookups matched a registered entity —
  many SBA borrowers are sole proprietors / DBAs / registered under a different legal name. The
  validation can only ever speak to the matchable (more-formal-entity) subset.

## What a real validation needs (next)
Bulk DFI registry file → deterministic name+city match over all ~44k WI borrowers (or the full 1k
sample) → status comparison with CIs; ideally registration/dissolution *dates* to align dissolution
timing with charge-off timing. Until then, C4 is **assumed**, with this pilot as a weak supporting hint.
