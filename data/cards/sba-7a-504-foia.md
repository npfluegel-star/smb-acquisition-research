# Dataset Card — SBA 7(a)/504 FOIA Loan Data

- **Source page:** https://data.sba.gov/dataset/7-a-504-foia (U.S. Small Business
  Administration Open Data) — verified **live 2026-06-22**; page last updated 2026-04-28.
- **Snapshot:** `asof-260331` (data as of 2026-03-31; dataset refreshes quarterly).
- **Retrieved (UTC):** 2026-06-22 (see `data/raw/MANIFEST.json` for exact timestamp + per-file sha256).
- **License:** U.S. federal public-domain (FOIA disclosure).
- **Pull script:** `analysis/_ingest/download_sba.py` (stdlib; re-run regenerates raw files + manifest).
- **Schema probe:** `analysis/_ingest/probe_schema.py` (dumps dictionary + DISTINCT status values).

## Files (raw CSVs are .gitignored; manifest is committed)

| name | rows | bytes | sha256 (first 16) |
|---|--:|--:|---|
| 7(a) FY1991–1999 | 337,033 | 125,879,784 | bfa3a31bd0b6f32c |
| 7(a) FY2000–2009 | 690,334 | 281,943,053 | e67adc45d58048ad |
| 7(a) FY2010–2019 | 545,753 | 222,986,650 | 120f4a60d6d10144 |
| 7(a) FY2020–present | 373,984 | 150,849,775 | c6e7145a008f922f |
| 504 FY1991–2009 | 111,059 | 48,391,510 | 4ad277049020e5f6 |
| 504 FY2010–present | 116,345 | 55,816,280 | 4756aae9c01b1018 |
| data dictionary (.xlsx) | — | 24,539 | 6d04bfb317296937 |

7(a) total ≈ **1.947M** loans (FY1991–present); 504 total ≈ **227K**. Loans approved since 1991-01-01.

## Schema (7(a), 43 columns — identical across all four files)

`asofdate, program, locationid, borrname, borrstreet, borrcity, borrstate, borrzip,
bankname, bankfdicnumber, bankncuanumber, bankstreet, bankcity, bankstate, bankzip,
grossapproval, sbaguaranteedapproval, approvaldate, approvalfy, firstdisbursementdate,
processingmethod, subprogram, initialinterestrate, fixedorvariableinterestind, terminmonths,
naicscode, naicsdescription, franchisecode, franchisename, projectcounty, projectstate,
sbadistrictoffice, congressionaldistrict, businesstype, businessage, loanstatus,
paidinfulldate, chargeoffdate, grosschargeoffamount, revolverstatus, jobssupported,
collateralind, soldsecmrktind`

Key fields for our work: `grossapproval` (loan amount), `sbaguaranteedapproval`, `naicscode`/
`naicsdescription`, `borrstate`/`projectstate`/`projectcounty`, `approvaldate`/`approvalfy`,
`jobssupported`, `terminmonths`, `businessage` (collected only from FY2018), `loanstatus`,
`grosschargeoffamount`. **504** drops bank/revolver/secondary-market fields and adds
`cdc_*` and `thirdpartylender_*` (CDC + third-party first-lien structure).

## Loan-status taxonomy — IMPORTANT: the data does NOT match the dictionary

The data dictionary (`.xlsx`) documents only five 7(a) codes: `COMMIT, PIF, CHGOFF, CANCLD,
EXEMPT`. The **actual CSV values differ** and are richer/legacy-coded. DISTINCT `loanstatus`
across all four 7(a) files (counts, full history):

| raw value | count | meaning (our reading) | terminal? |
|---|--:|---|---|
| `P I F` | 1,169,782 | Paid in full (**note the spaces** — not `PIF`) | yes (good) |
| `CURR` | 262,021 | Current / active | no (censored) |
| `CANCLD` | 238,349 | Cancelled (never funded) | n/a (exclude) |
| `CHGOFF` | 143,101 | Charged off | yes (loss) |
| `CLSLN` | 75,735 | Closed loan (disbursed, no terminal outcome recorded) | ambiguous |
| `COMMIT` | 23,773 | Undisbursed / committed | n/a (exclude) |
| `PURCH(NOT C/O)` | 14,444 | SBA purchased guaranty, not yet charged off | in-flight |
| `LIQUID` | 8,554 | In liquidation | in-flight (→ likely loss) |
| `DELINQ` | 5,530 | Delinquent | no (active) |
| `PSTDUE` | 2,678 | Past due | no (active) |
| `SOLDNC` | 2,087 | Sold, not charged off | ambiguous |
| `DEFERD` | 733 | Deferred | no (active) |
| `SOLDCO` | 311 | Sold, charged off | in-flight (loss) |

`EXEMPT` and `PIF` (no spaces) — the dictionary's terms — **do not appear** in the data.
Treat the dictionary as out of sync with the FOIA extract; the codes above are authoritative
(printed directly from the files).

## Coding changes / caveats over time (verified from `cohort_sensitivity.csv`)

- **Status coding is consistent across all 35 years** (no era switches `P I F` → `PIF` /
  `EXEMPT`). But the *composition* shifts mechanically with loan age.
- **Right-censoring is severe for recent cohorts.** Share of disbursed loans still `CURR`
  rises from ~0% (pre-2010 approvals) to **35% (FY2020), 55% (2021), 69% (2022), 81% (2023),
  91% (2024), 98% (2025)**. Charge-off rates computed on recent cohorts are meaningless.
- **Strong vintage effect.** Resolved charge-off rate by approval FY peaks at **31.6% for
  FY2007** (GFC) vs ~1% for early-1990s cohorts and ~5.5% for FY2012–2013.
- **`businessage` only from FY2018** — cannot separate acquisition / startup / existing-firm
  loans before then (limits the "acquisition-only" cut to recent, still-censored cohorts).
- **Self-reported `jobssupported`** — SBA does not audit; good-faith lender estimates only.
- **Selection.** This universe is SBA-*guaranteed* borrowers (lender + SBA underwriting),
  not all SMBs. Outcomes here are not population SMB survival rates.
- **504 ≠ 7(a).** 504 is a CDC/third-party-lender second-lien structure with different risk;
  analyze separately. (504 status uses `NOT FUNDED` instead of `COMMIT` per its dictionary.)

## Recommended "resolved" definition (used in analysis)

`resolved = loanstatus normalized ∈ {PIF, CHGOFF}` (normalize by stripping spaces so
`P I F` → `PIF`). `chargeoff_rate = CHGOFF / (PIF + CHGOFF)`. Excludes never/partly-funded
(`CANCLD`, `COMMIT`), still-active (`CURR`, `DELINQ`, `PSTDUE`, `DEFERD`), and in-flight/
ambiguous (`LIQUID`, `PURCH(NOT C/O)`, `CLSLN`, `SOLD*`). This is conservative: counting
in-liquidation/purchased loans as losses would raise the rate.
