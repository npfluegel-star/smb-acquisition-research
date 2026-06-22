# SBA 7(a) Charge-Off Severity — Lender vs Taxpayer Decomposition

## Hypothesis and Disconfirming Result

**Hypothesis (directional, stated before running):** The SBA guarantee fraction varies enough
across sectors that the sector ranking by *lender-borne* dollar-weighted charge-off differs
meaningfully from the gross ranking. Sectors concentrated in high-guarantee programs (Recovery
Act 2009-2010 pushed guarantees toward 90%) should shift downward in the lender-severity
ranking relative to their gross position, because the SBA absorbs more of the loss.

**Disconfirming result:** The guarantee fraction is effectively flat across 2-digit NAICS
sectors — mean g ranges from about 0.57 (Construction 23) to 0.70 (Agriculture 11) — a
13 pp spread, not the 30+ pp dispersion that would substantially re-order sectors. As a
result, the lender-borne ranking mirrors the gross ranking almost exactly. The SBA guarantee
reduces lender exposure in *absolute* terms (lender-borne severity is roughly 30% of gross
for most sectors) but does not meaningfully change *which* sectors are riskier for lenders.

The era shift IS real: the Recovery Act bumped mean guarantee from ~0.59 (2005-2007) to ~0.70
(2009-2010), reducing the lender's share of charged-off dollars in those cohorts. But this is
a *vintage* effect, not a sector-differentiated one.

---

## Method

- **Data:** SBA 7(a) FOIA disclosure via `sba_7a.parquet` (see `analysis/_lib/paths.py`).
- **Scope:** Resolved loans only — `status_norm IN ('PIF','CHGOFF')` — approval FY 2000-2015.
  Excludes null/blank/`'0'` 2-digit NAICS; excludes null or zero `approval_amt`; excludes
  rows with null `sba_guar_amt`.
- **Guarantee fraction:** `g = LEAST(1.0, GREATEST(0.0, sba_guar_amt / approval_amt))`.
  Clamped to [0,1] to handle any rounding artifacts; no values exceed 1.0 in practice.
- **Loss decomposition (approximation):**
  - On charge-off the SBA pays its guaranteed share of the outstanding balance:
    - Taxpayer-borne ≈ `g × chargeoff_amt`
    - Lender-borne ≈ `(1 − g) × chargeoff_amt`
  - This applies the guarantee *fraction* (originally computed on the approved principal) to
    the *charged-off balance*. The true legal calculation depends on the outstanding balance at
    charge-off, not the original approval, so this is an approximation.
- **Dollar-weighted severity metrics (by sector):**
  - `dollar_wtd_chargeoff_gross    = sum(chargeoff_amt) / sum(approval_amt)`
  - `dollar_wtd_chargeoff_lender   = sum((1-g) × chargeoff_amt) / sum(approval_amt)`
  - `dollar_wtd_chargeoff_taxpayer = sum(g × chargeoff_amt) / sum(approval_amt)`
  - `mean_guarantee_frac           = avg(g)`
- **Outputs:**
  - `severity_by_sector_net.csv` — one row per 2-digit NAICS, ordered by gross severity desc.
  - `guarantee_fraction_by_era.csv` — mean/median g by approval FY, showing the Recovery Act
    bump (2009-2010) back to the pre-2003 guarantee level.
- **Determinism:** All CSV outputs written via `COPY (... ORDER BY ...) TO`; byte-for-byte
  reproducible across runs.

---

## Key Findings

### Lender-borne severity ranking mirrors gross ranking

The top sectors by lender-borne dollar-weighted charge-off are the same as the gross ranking:
Construction (23), Retail (45/44), Admin/Support (56). Health Care (62) remains lowest.
The guarantee's near-uniformity across sectors means it functions as a proportional subsidy
rather than a sector-differentiated risk transfer.

### Era shift: Recovery Act 2009-2010

Mean guarantee fraction shifted sharply by approval cohort:
- 2005-2007 (boom era): mean g ≈ 0.59-0.61, median 0.50 (most loans at 75% cap but many at 50%)
- 2009-2010 (Recovery Act): mean g ≈ 0.70-0.71, median 0.75 (temporary 90% guarantee for many loans)
- Post-2011: reverted to mean g ≈ 0.62-0.67

This era effect is concentrated in *vintage*, not sector — it does not differentially benefit
one industry over another.

### The gross figures from prior analysis are confirmed, not revised

The gross `dollar_wtd_chargeoff` values here match `analysis/vintage-vs-industry/severity_by_sector.csv`
(minor rounding differences from the 6-decimal precision here vs 4-decimal there). The
decomposition adds new information about *who bears the loss* but does not change the
sector-level gross severity picture.

---

## Caveats and Limitations

1. **Approximation:** The guarantee fraction `g` is applied to the charged-off balance, but
   `g` was set at origination (as `sba_guar_amt / approval_amt`). If the outstanding balance
   at charge-off differs from the original approval (partial paydowns, draws on revolvers),
   the actual taxpayer payment differs from `g × chargeoff_amt`.
2. **No recovery data:** The SBA recovers some amounts post-charge-off through collateral
   liquidation and sales. The `chargeoff_amt` is gross of recoveries; realized (net) loss is
   lower. All severity figures here overstate the final realized loss.
3. **Buyer equity loss unobserved:** For acquisition-financed loans, the equity the buyer
   put into the business is entirely unobserved in SBA data. The metrics here represent
   lender/taxpayer economics only, not the total economic loss in an SMB failure. A buyer
   who put down 20% equity on a $500k acquisition has a loss that SBA data cannot capture.
