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
