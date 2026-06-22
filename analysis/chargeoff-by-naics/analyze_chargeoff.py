#!/usr/bin/env python3
"""
ANALYSIS: SBA 7(a) charge-off / paid-in-full rates by NAICS, national.

Hypothesis (directional, stated before running):
  Among RESOLVED SBA 7(a) loans, charge-off rates vary substantially across
  2-digit NAICS sectors, with consumer-facing/discretionary sectors
  (Accommodation & Food Services 72, Retail 44-45) materially higher than
  professional/health sectors (54, 62).

Disconfirming result:
  If, once cohort vintage is held fixed, charge-off rates are roughly flat
  across 2-digit NAICS (narrow band), the "industry selection drives SMB loan
  survival" thesis is unsupported. That null is itself a finding.

Method:
  - 7(a) program only (504 has a different CDC second-lien structure).
  - Loan status normalized by stripping spaces (paid-in-full is coded 'P I F'
    in the raw data, NOT 'PIF' as the data dictionary claims; see dataset card).
  - RESOLVED = terminal outcome known: PIF (paid in full) or CHGOFF (charged off).
    Everything else excluded: CANCLD/COMMIT (never/partly funded), CURR/DELINQ/
    PSTDUE/DEFERD (still active), LIQUID/PURCH(NOT C/O)/SOLD* (in-flight toward an
    outcome not yet realized). chargeoff_rate = CHGOFF / (CHGOFF + PIF).
  - Primary NAICS cut restricted to approval cohorts FY2000-2015 to limit
    right-censoring (recent loans are mostly still 'CURR') while keeping enough
    matured loans. A separate cohort_sensitivity table shows the censoring +
    vintage effect across ALL fiscal years for transparency.
  - Cell n always emitted; 4-digit cells with n_resolved < 100 flagged thin.

All outputs are regenerated from the raw CSVs; no hand-edited numbers.
"""
import glob
import os
import duckdb

HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
from paths import raw_dir
from cohort import RESOLVED, PRIMARY_FY, VALID_NAICS2
RAW = raw_dir()
GLOB = os.path.join(RAW, "foia-7a-*.csv")
PRIMARY_MIN_FY, PRIMARY_MAX_FY = 2000, 2015
THIN_N = 100

SECTOR2 = {
    "11": "Agriculture, Forestry, Fishing & Hunting", "21": "Mining/Oil & Gas",
    "22": "Utilities", "23": "Construction",
    "31": "Manufacturing", "32": "Manufacturing", "33": "Manufacturing",
    "42": "Wholesale Trade", "44": "Retail Trade", "45": "Retail Trade",
    "48": "Transportation & Warehousing", "49": "Transportation & Warehousing",
    "51": "Information", "52": "Finance & Insurance",
    "53": "Real Estate & Rental/Leasing", "54": "Professional/Scientific/Technical",
    "55": "Mgmt of Companies", "56": "Admin/Support & Waste Mgmt",
    "61": "Educational Services", "62": "Health Care & Social Assistance",
    "71": "Arts, Entertainment & Recreation", "72": "Accommodation & Food Services",
    "81": "Other Services", "92": "Public Administration",
}

con = duckdb.connect()
# Base view: typed projection over all four 7(a) files.
con.execute(f"""
CREATE VIEW loans AS
SELECT
    upper(replace(trim(loanstatus), ' ', '')) AS status_norm,
    TRY_CAST(approvalfy AS INTEGER)           AS fy,
    substr(trim(naicscode), 1, 2)             AS naics2,
    substr(trim(naicscode), 1, 4)             AS naics4,
    naicsdescription                          AS naics_desc
FROM read_csv_auto('{GLOB}', ALL_VARCHAR=true, sample_size=-1, union_by_name=true)
""")

# Resolved-loan helpers reused below (imported from _lib/cohort.py).
# RESOLVED and PRIMARY_FY come from cohort; PRIMARY combines both.
PRIMARY = f"{RESOLVED} AND {PRIMARY_FY}"


def write_csv(sql, path):
    con.execute(f"COPY ({sql}) TO '{path}' (HEADER, DELIMITER ',')")
    print(f"  wrote {os.path.relpath(path, HERE)}")


# ---- Output 1: charge-off rate by 2-digit NAICS (primary cohort) ----
naics2_sql = f"""
SELECT naics2,
       count(*)                                              AS n_resolved,
       sum(CASE WHEN status_norm='CHGOFF' THEN 1 ELSE 0 END)      AS n_chgoff,
       sum(CASE WHEN status_norm='PIF'    THEN 1 ELSE 0 END)      AS n_pif,
       round(sum(CASE WHEN status_norm='CHGOFF' THEN 1 ELSE 0 END)*1.0/count(*), 4) AS chargeoff_rate
FROM loans
WHERE {PRIMARY} AND {VALID_NAICS2}
GROUP BY naics2
ORDER BY chargeoff_rate DESC
"""
# attach human sector label
naics2_labeled = f"""
SELECT t.naics2, m.sector, t.n_resolved, t.n_chgoff, t.n_pif, t.chargeoff_rate
FROM ({naics2_sql}) t
LEFT JOIN (VALUES {",".join(f"('{k}','{v}')" for k,v in SECTOR2.items())}) AS m(naics2, sector)
  ON t.naics2 = m.naics2
ORDER BY t.chargeoff_rate DESC, t.naics2
"""

# ---- Output 2: charge-off rate by 4-digit NAICS (primary cohort), thin flag ----
naics4_sql = f"""
SELECT naics4,
       min(naics_desc)                                       AS naics_desc,
       count(*)                                              AS n_resolved,
       sum(CASE WHEN status_norm='CHGOFF' THEN 1 ELSE 0 END)      AS n_chgoff,
       round(sum(CASE WHEN status_norm='CHGOFF' THEN 1 ELSE 0 END)*1.0/count(*), 4) AS chargeoff_rate,
       (count(*) < {THIN_N})                                 AS thin_cell
FROM loans
WHERE {PRIMARY} AND naics4 IS NOT NULL AND length(naics4)=4
GROUP BY naics4
ORDER BY chargeoff_rate DESC, naics4
"""

# ---- Output 3: cohort sensitivity (ALL fiscal years), shows censoring + vintage ----
cohort_sql = """
SELECT fy,
       sum(CASE WHEN status_norm IN ('PIF','CHGOFF') THEN 1 ELSE 0 END) AS n_resolved,
       sum(CASE WHEN status_norm='CHGOFF' THEN 1 ELSE 0 END)           AS n_chgoff,
       sum(CASE WHEN status_norm='CURR'   THEN 1 ELSE 0 END)           AS n_current,
       round(sum(CASE WHEN status_norm='CHGOFF' THEN 1 ELSE 0 END)*1.0
             / nullif(sum(CASE WHEN status_norm IN ('PIF','CHGOFF') THEN 1 ELSE 0 END),0), 4) AS chargeoff_rate,
       round(sum(CASE WHEN status_norm='CURR' THEN 1 ELSE 0 END)*1.0
             / nullif(sum(CASE WHEN status_norm IN ('PIF','CHGOFF','CURR') THEN 1 ELSE 0 END),0), 4) AS pct_still_current
FROM loans
WHERE fy BETWEEN 1991 AND 2026
GROUP BY fy ORDER BY fy
"""

print("Writing analysis outputs:")
write_csv(naics2_labeled, os.path.join(HERE, "chargeoff_by_naics2.csv"))
write_csv(naics4_sql, os.path.join(HERE, "chargeoff_by_naics4.csv"))
write_csv(cohort_sql, os.path.join(HERE, "cohort_sensitivity.csv"))

# ---- Console summary ----
overall = con.execute(f"""
SELECT count(*) n, sum(CASE WHEN status_norm='CHGOFF' THEN 1 ELSE 0 END) co,
       round(sum(CASE WHEN status_norm='CHGOFF' THEN 1 ELSE 0 END)*1.0/count(*),4) rate
FROM loans WHERE {PRIMARY}
""").fetchone()
print(f"\nPRIMARY COHORT FY{PRIMARY_MIN_FY}-{PRIMARY_MAX_FY}, 7(a), resolved-only:")
print(f"  resolved loans = {overall[0]:,}   charge-offs = {overall[1]:,}   overall charge-off rate = {overall[2]:.1%}")

print("\nBy 2-digit NAICS sector (charge-off rate, n_resolved):")
for naics2, sector, n_res, n_co, n_pif, rate in con.execute(naics2_labeled).fetchall():
    print(f"  {naics2}  {(sector or '?'):42} {rate:6.1%}   n={n_res:>9,}")

print("\nTop 12 4-digit NAICS by charge-off rate (n_resolved >= 100):")
top4 = con.execute(f"SELECT naics4, naics_desc, n_resolved, chargeoff_rate FROM ({naics4_sql}) WHERE NOT thin_cell ORDER BY chargeoff_rate DESC LIMIT 12").fetchall()
for naics4, desc, n_res, rate in top4:
    print(f"  {naics4}  {rate:6.1%}  n={n_res:>7,}  {(desc or '')[:50]}")
print("\nBottom 8 4-digit NAICS by charge-off rate (n_resolved >= 100):")
bot4 = con.execute(f"SELECT naics4, naics_desc, n_resolved, chargeoff_rate FROM ({naics4_sql}) WHERE NOT thin_cell ORDER BY chargeoff_rate ASC LIMIT 8").fetchall()
for naics4, desc, n_res, rate in bot4:
    print(f"  {naics4}  {rate:6.1%}  n={n_res:>7,}  {(desc or '')[:50]}")
