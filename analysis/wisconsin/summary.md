# Wisconsin SBA 7(a) — Summary & Entity-Resolution Target Universe

## WI vs National Benchmark

| Metric | Wisconsin | National |
|---|---|---|
| Total loans (all FY) | ~43,956 | ~1.1M+ |
| Unique lenders | 554 | — |
| Counties covered | 72 | — |
| Overall resolved charge-off rate | ~7.1% | ~14.4% (canonical, FY2000-2015) |
| 10yr Aalen-Johansen CIF (FY2000-2015) | **8.1%** | **~12.7%** (national all-7a) |

Wisconsin's 10yr charge-off CIF of 8.1% sits roughly **4.6 percentage points below the
national all-7(a) CIF of ~12.7%** and well below the canonical resolved-only rate of 14.4%.
This is a persistent, material gap — not noise.

**Benchmark sources**: national 10yr CIF from `analysis/survival/cif_chargeoff_by_cohort.csv`
(2000-04 cohort = 12.4%, 2005-09 cohort = 14.0%); WI 10yr CIF from
`analysis/geography/state_base_rates.csv` row WI (8.1178%); national resolved-only 14.4% from
`analysis/_lib/cohort.py` docstring.

## Entity-Resolution Target Universe

**This analysis defines the Phase-3 entity-resolution target universe:**

~44,000 WI SBA 7(a) borrowers, keyed by:
- `borrname` (borrower legal name)
- `borrcity` (borrower city)
- `projectcounty` (project/collateral county)

These ~44k records are to be linked to:
1. **WI DFI business registry** — entity formation/dissolution dates, registered agent, type
2. **WI statewide parcel data** — property ownership cross-reference
3. **DSPS licensing database** — professional/regulated business licensing in WI

The SBA record is the anchor; entity resolution tests whether the borrower (borrname + location)
maps to an active/dissolved WI entity, enabling survival-outcome triangulation beyond
the SBA charge-off signal alone.

## Strongest Objections

1. **projectstate = project location, not borrower residence.** A WI-project loan could be for
   a Milwaukee franchise of an IL-headquartered firm. Entity resolution against WI DFI registry
   is what tests this — mismatches flag non-WI-domiciled borrowers.

2. **SBA-guaranteed only.** The ~44k WI loans are the SBA-guaranteed slice; conventional
   commercial real estate and C&I loans are not included. Charge-off rates may not generalize
   to the full WI SMB credit universe.

3. **Charge-off != closure.** A loan paid in full may still be for a business that subsequently
   closed (or vice versa). Entity resolution against WI DFI (dissolution dates) and DSPS
   (license status) is precisely what tests this divergence — that is the value-add of Phase 3.

4. **jobssupported is self-reported** on SBA loan applications. Total jobs estimates are
   directionally informative but not audited; use for magnitude and trend only.

5. **WI's low CIF may be fully explained by sector mix.** WI has a tilt toward lower-risk
   NAICS (manufacturing 33, health care 62, agriculture 11) relative to the national mix.
   A formal sector-standardized rate (not computed here) would isolate the geographic residual.
   If the residual collapses to zero, WI has no true geographic advantage — just a favorable
   industry portfolio.
