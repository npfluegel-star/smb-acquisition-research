#!/usr/bin/env python3
"""
ANALYSIS: SBA 7(a) charge-off dollar severity decomposed by loss-bearer —
lender-borne vs taxpayer-borne — using the SBA guarantee split.

Hypothesis (directional, before running):
  The SBA guarantee fraction varies enough across sectors that the sector
  ranking by LENDER-borne dollar-weighted charge-off differs meaningfully
  from the gross ranking; in particular, sectors that concentrate in
  high-guarantee programs (Recovery Act era, historically consumer-facing
  sectors) shift down in the lender-severity ranking even though they
  appear elevated on gross figures.

Disconfirming result:
  If the SBA guarantee fraction is effectively flat across sectors (constant
  g ≈ 0.64 regardless of NAICS), then the lender-borne ranking is nearly
  identical to the gross ranking — i.e., the guarantee passes losses to the
  taxpayer proportionally, but does not change WHICH sectors are riskier for
  lenders. That null is itself a finding: the guarantee reduces lender exposure
  in absolute terms but does not re-order the sector risk ladder.

Method:
  - Parquet: analysis/_lib/paths.py -> parquet_dir() -> sba_7a.parquet.
  - Restrict to resolved loans: status_norm IN ('PIF','CHGOFF'), fy 2000-2015.
  - Exclude null/blank/'0' naics2; exclude null/zero approval_amt.
  - Guarantee fraction g = LEAST(1.0, GREATEST(0.0, sba_guar_amt/approval_amt));
    skip rows where sba_guar_amt IS NULL.
  - Approximation: g is applied to the charged-off BALANCE, not the original
    approved amount. No recovery (charge-off sale proceeds) data is available,
    so all severity figures OVERSTATE realized loss.  The buyer's equity loss
    is entirely unobserved in SBA data; these are lender/taxpayer economics only.
  - dollar_wtd_chargeoff_gross    = sum(chargeoff_amt) / sum(approval_amt)
  - dollar_wtd_chargeoff_lender   = sum((1-g)*chargeoff_amt) / sum(approval_amt)
  - dollar_wtd_chargeoff_taxpayer = sum(g*chargeoff_amt) / sum(approval_amt)
  - mean_guarantee_frac           = avg(g)
  - Deterministic: all outputs via COPY ... TO with ORDER BY; byte-for-byte
    reproducible across runs.

Outputs (written to analysis/severity/):
  severity_by_sector_net.csv    — per 2-digit NAICS, gross + lender + taxpayer severity
  guarantee_fraction_by_era.csv — mean/median g by FY, revealing policy-driven shifts
"""
import os
import duckdb

HERE = os.path.dirname(os.path.abspath(__file__))
import sys
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
from paths import parquet_dir

PARQUET = os.path.join(parquet_dir(), "sba_7a.parquet")

SECTOR2 = {
    "11": "Agriculture/Forestry/Fishing", "21": "Mining/Oil & Gas", "22": "Utilities",
    "23": "Construction", "31": "Manufacturing", "32": "Manufacturing",
    "33": "Manufacturing", "42": "Wholesale Trade", "44": "Retail Trade",
    "45": "Retail Trade", "48": "Transportation & Warehousing",
    "49": "Transportation & Warehousing", "51": "Information",
    "52": "Finance & Insurance", "53": "Real Estate & Rental/Leasing",
    "54": "Professional/Scientific/Technical", "55": "Mgmt of Companies",
    "56": "Admin/Support & Waste Mgmt", "61": "Educational Services",
    "62": "Health Care & Social Assistance", "71": "Arts/Entertainment/Recreation",
    "72": "Accommodation & Food Services", "81": "Other Services",
    "92": "Public Administration",
}

con = duckdb.connect()

# Base view: resolved 7(a) loans FY2000-2015 with valid NAICS + amounts + guarantee
con.execute(f"""
CREATE VIEW r AS
SELECT
    naics2,
    fy,
    approval_amt,
    chargeoff_amt,
    LEAST(1.0, GREATEST(0.0, sba_guar_amt / approval_amt)) AS g
FROM read_parquet('{PARQUET}')
WHERE status_norm IN ('PIF', 'CHGOFF')
  AND fy BETWEEN 2000 AND 2015
  AND naics2 IS NOT NULL
  AND naics2 NOT IN ('', '0')
  AND approval_amt IS NOT NULL
  AND approval_amt > 0
  AND sba_guar_amt IS NOT NULL
""")


def write_csv(sql, name):
    path = os.path.join(HERE, name)
    con.execute(f"COPY ({sql}) TO '{path}' (HEADER, DELIMITER ',')")
    print(f"  wrote {name}")


# ---- Build the sector label lookup as a VALUES table ----
sector_values = ", ".join(f"('{k}', '{v}')" for k, v in SECTOR2.items())

# ---- Output 1: severity_by_sector_net.csv ----
severity_sql = f"""
WITH base AS (
    SELECT
        naics2,
        COUNT(*)                                                  AS n_resolved,
        SUM(chargeoff_amt)                                        AS sum_chargeoff,
        SUM((1.0 - g) * chargeoff_amt)                           AS sum_lender_loss,
        SUM(g * chargeoff_amt)                                    AS sum_taxpayer_loss,
        SUM(approval_amt)                                         AS sum_approval,
        AVG(g)                                                    AS mean_g
    FROM r
    GROUP BY naics2
),
labeled AS (
    SELECT
        b.naics2,
        m.sector,
        b.n_resolved,
        ROUND(b.sum_chargeoff  / b.sum_approval, 6) AS dollar_wtd_chargeoff_gross,
        ROUND(b.sum_lender_loss / b.sum_approval, 6) AS dollar_wtd_chargeoff_lender,
        ROUND(b.sum_taxpayer_loss / b.sum_approval, 6) AS dollar_wtd_chargeoff_taxpayer,
        ROUND(b.mean_g, 6)                             AS mean_guarantee_frac
    FROM base b
    LEFT JOIN (VALUES {sector_values}) AS m(naics2, sector)
        ON b.naics2 = m.naics2
)
SELECT naics2, sector, n_resolved,
       dollar_wtd_chargeoff_gross,
       dollar_wtd_chargeoff_lender,
       dollar_wtd_chargeoff_taxpayer,
       mean_guarantee_frac
FROM labeled
ORDER BY dollar_wtd_chargeoff_gross DESC, naics2
"""
write_csv(severity_sql, "severity_by_sector_net.csv")

# ---- Output 2: guarantee_fraction_by_era.csv ----
era_sql = """
SELECT
    fy,
    COUNT(*)                                          AS n,
    ROUND(AVG(g), 6)                                  AS mean_guarantee_frac,
    ROUND(MEDIAN(g), 6)                               AS median_guarantee_frac
FROM r
GROUP BY fy
ORDER BY fy
"""
write_csv(era_sql, "guarantee_fraction_by_era.csv")

# ---- Console summary ----
print("\n=== SEVERITY DECOMPOSITION SUMMARY (FY2000-2015, resolved 7a) ===\n")

rows = con.execute(severity_sql).fetchall()
print(f"{'naics2':>6}  {'sector':<42}  {'gross':>7}  {'lender':>7}  {'taxpayer':>9}  {'mean_g':>7}  {'n':>8}")
print("-" * 100)
for naics2, sector, n_res, gross, lender, taxpayer, mean_g in rows:
    sector_str = (sector or "?")[:42]
    print(f"{naics2:>6}  {sector_str:<42}  {gross:7.4f}  {lender:7.4f}  {taxpayer:9.4f}  {mean_g:7.4f}  {n_res:>8,}")

print("\n=== GUARANTEE FRACTION BY APPROVAL FY (mean / median) ===\n")
era_rows = con.execute(era_sql).fetchall()
print(f"{'fy':>4}  {'n':>8}  {'mean_g':>7}  {'median_g':>9}")
print("-" * 36)
for fy, n, mean_g, med_g in era_rows:
    print(f"{fy:>4}  {n:>8,}  {mean_g:7.4f}  {med_g:9.4f}")

# Highlight key sectors
key = {r[0]: r for r in rows}
print("\n=== KEY SECTORS (gross vs lender-borne) ===")
for code, label in [("44", "Retail 44"), ("45", "Retail 45"), ("53", "Real Estate 53"),
                    ("62", "Health Care 62"), ("72", "Accommodation 72"), ("23", "Construction 23")]:
    if code in key:
        _, sector, n_res, gross, lender, taxpayer, mean_g = key[code]
        print(f"  {code} {label:<25}  gross={gross:.4f}  lender={lender:.4f}  "
              f"taxpayer={taxpayer:.4f}  mean_g={mean_g:.4f}")
