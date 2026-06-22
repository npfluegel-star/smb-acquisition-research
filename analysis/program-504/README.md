# SBA 504 vs 7(a) — Real-Estate-Secured Program Comparison

## Hypothesis

The SBA 504 program provides long-term, fixed-rate financing for owner-occupied commercial
real estate and equipment through Certified Development Companies (CDCs). The structure —
typically 50% bank first lien + 40% SBA-guaranteed CDC second lien + 10% borrower equity —
gives 504 loans stronger collateral than most 7(a) loans, which are often unsecured or lightly
secured working-capital or business-acquisition loans.

**Prior expectation:** 504 should exhibit LOWER overall charge-off rates than 7(a) because
the real-estate collateral provides a recovery backstop. However, because 504 is heavily
concentrated in commercial real estate, its 2005–2009 GFC cohort should be at least as
amplified as 7(a) — commercial real estate prices collapsed during the GFC and the longer
loan terms (typically 20 years) meant many 504 loans were still outstanding through the trough.

**Disconfirming signal:** If 504 charge-off rates are NOT lower than 7(a) overall, the
collateral backstop is less protective than the program structure implies — possibly because
the SBA's loss exposure is on the junior (second-lien) position, which absorbs losses first
after equity. Alternatively, if the 2005–2009 GFC cohort amplification for 504 is LESS than
7(a), the real-estate backing was more protective than expected during the downturn.

## Method

- **Data:** `data/parquet/sba_504.parquet` and `sba_7a.parquet` (via `analysis/_lib/paths.py`).
- **Event re-derivation (504 only):** The 504 raw data uses `CHARGED-OFF`, `PREPAIDINFULL`,
  and `PAIDINFULL` instead of the 7(a) `CHGOFF`/`PIF` codes. The ingest script therefore
  mapped all 504 rows to `CENSORED`. This script re-derives events from `status_norm` and
  the actual `chargeoff_date`/`paidinfull_date` columns.
- **Primary cohort:** FY2000–2015 (resolved and matured; limits right-censoring bias).
- **Risk set:** events `{CHGOFF, PIF, CENSORED}`, `t_months >= 0`. `CANCELED`/`NOTFUNDED`
  are excluded (never-funded = DROP).
- **CIF estimator:** Deterministic Aalen-Johansen (identical to `analysis/survival/
  km_competing_risks.py`): `CIF(m) = cumsum(S(m-1) * d_chg(m)/n(m))`.
- **Sector breakdown:** Valid 2-digit NAICS (`naics2 IS NOT NULL AND length(naics2) = 2 AND naics2 <> '0'`), FY2000–2015.
- **Cohort bands:** 1991-99, 2000-04, 2005-09 (GFC), 2010-14, 2015-19.

## Outputs

| File | Description |
|------|-------------|
| `cif_504_vs_7a.csv` | Program x cut (overall + cohort bands): n, resolved rate, CIF 5yr/10yr |
| `sector_504_vs_7a.csv` | Per 2-digit NAICS: n and resolved charge-off rate for each program |
| `model_summary.txt` | Headline numbers, GFC amplification, top sector differences |
| `summary.md` | Narrative findings + strongest objections |

## Caveats / Disconfirming Considerations

1. **Different borrower and use mix.** 504 is restricted to owner-occupied commercial real
   estate and equipment — not apples-to-apples with 7(a)'s broader use-of-proceeds universe
   (working capital, acquisitions, lines of credit).
2. **Smaller N.** 504 has ~120k total loans vs 7(a)'s ~1.9M; sector-level comparisons are
   noisier.
3. **Junior lien exposure.** SBA's guarantee covers the CDC *second* lien; losses land first
   on the SBA position after equity is exhausted but before the bank's first lien. This is a
   different loss structure than 7(a)'s direct guaranty.
4. **Right-censoring.** 504 loans have 20-year terms; many FY2010+ loans are still
   outstanding and censored — the 10yr CIF underestimates final lifetime charge-off for
   recent cohorts.
5. **Missing 7(a) fields.** 504 lacks `bankname`, `revolverstatus`, and `sba_guar_amt` —
   lender-fixed-effects and guarantee-amount analyses are not possible for 504.
