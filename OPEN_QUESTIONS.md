# OPEN QUESTIONS — live backlog, ranked

> Questions raised by the work so far. Promote to an ANALYSIS/LITREVIEW/INGEST session when picked up.

## Addressed
1. ~~**Disentangle industry from vintage.**~~ DONE 2026-06-22 — `analysis/vintage-vs-industry/`.
   Vintage explains ~12× the variance of sector; the sector ranking is stable only in GFC
   vintages and weak in calm years. *Follow-up:* estimate the sector×vintage interaction
   explicitly (the additive adjustment is insufficient).
3. ~~**Severity, not just frequency.**~~ DONE 2026-06-22 — same folder. Dollar-weighted loss
   reshuffles sectors (Retail worst; Real Estate high-frequency but low $-loss). *Follow-ups
   below.*

## Addressed (cont.)
2. ~~**Acquisition-only subset.**~~ DONE 2026-06-22 — `analysis/acquisition-subset/` (via /cub-do).
   Acquisition flag is FY2018+ only; acquisitions charge off less than existing/startup (3yr CIF
   0.5/1.6/2.0%) but ~70% censored → provisional. *Follow-up:* re-run as cohorts mature; the WI
   lab (C4) is the definitive acquisition validation.
2b. **Why do small Real Estate loans fail and large ones survive?** The RE size-gap (failed
   $35K vs PIF $75K) is the largest of any sector — is this a within-RE subindustry mix
   (e.g. lessors vs agents/brokers), a collateral/term effect, or a vintage artifact?
3b. ~~**Lender economics, not gross charge-off.**~~ DONE 2026-06-22 — `analysis/severity/`
   (via /cub-do). Lender bears ~⅓, taxpayer ~⅔; guarantee flat across sectors (no re-ordering).
   *Follow-up:* recovery data + outstanding-balance-at-default would sharpen realized net loss;
   accrued-interest vs principal split still open.

## Addressed (cont.)
4. ~~**Geography cut.**~~ DONE 2026-06-22 — `analysis/geography/` (via /cub-do). WI 10yr CIF
   8.1% vs ~12.7% national; rural<urban (composition artifact, not thin-market). *Follow-up:*
   vintage/NAICS-adjusted state effect (Cox/cloglog) + real CBSA crosswalk (Phase 5).

## Medium priority
5. **504 comparison.** Repeat for 504 (different status code `NOT FUNDED`, CDC structure).
   Are real-estate-secured 504 loans systematically lower-charge-off than 7(a)?
6. **Lender concentration.** Do a few high-volume lenders (`bankname`) drive sector charge-off
   differences (relationship-lending / Petersen–Rajan angle)?
7. **Term & collateral controls.** `terminmonths`, `collateralind`, `revolverstatus` — how
   much of the sector spread is just loan-structure differences?

## Methodological / data
8. **Survival-curve framing.** Replace point-in-time resolved rate with a cohort hazard /
   Kaplan–Meier by NAICS to use the censored loans properly instead of dropping them.
9. **Reconcile with published SBA loss rates.** Do our 14.4% (FY2000–2015) and the FY2007
   31.6% peak match SBA's own published guarantee-purchase / loss statistics?
10. **Dictionary drift.** Report the data-dictionary-vs-actual-codes mismatch to SBA Open Data;
    track whether future snapshots fix it.

## Opened 2026-06-22 (from the parallel-expansion crosschecks)
- **to_parquet.py 504 event mis-mapping (BUG).** 504 status codes (CHARGED-OFF/PAIDINFULL/
  PREPAIDINFULL/PAIDINFULL(LIQ)) are not mapped to event/t_months — all 504 rows become DROP/
  CENSORED. `analysis/program-504/analyze_504.py` re-derives them as a workaround; fix to_parquet.py
  so the 504 parquet has correct event columns (and decide the PAIDINFULL(LIQ) → PIF vs CHGOFF
  convention — report both; lean to a separate "liquidation" category).
- **Macro-vs-underwriting, done right.** Re-test whether the sector GFC crisis-amplification is
  house-price-driven with `hpi_chg_3yr × C(naics2)` and `× crisis` interactions (and/or a sand-state
  AZ/FL/NV/CA concentration analysis) — the scalar HPI control in analysis/macro-hpi could not
  identify this. Needs MSA/county HPI ideally (state HPI too coarse).
- **PPP linkage + multi-state C4** — data verified/in-progress (see docs/EXPANSION.md, data/cards).

- **OPEN_QUESTIONS #8 CLOSED (2026-06-23):** external validation done -> analysis/external-validation/. Our 14.4%/31.6%/13.5% reconcile with SBA Loss Report + GAO/CBO + Glennon-Nigro once definitions aligned.
