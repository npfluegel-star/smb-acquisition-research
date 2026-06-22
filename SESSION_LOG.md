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
