#!/usr/bin/env python3
"""
Phase 3 / C4 — select the WI borrower sample for entity-status lookup.

Picks a deterministic, outcome-stratified sample of WI 7(a) borrowers from MATURE cohorts
(approval FY2005-2015 — old enough that a failed business has had years to dissolve and a
survivor to still be active), balanced between CHGOFF and PIF, to test the proxy:
  does CHGOFF correspond to a dissolved entity, and PIF to a still-active one?  (claim C4)

Writes data/raw/wi/sample.csv (gitignored — contains public-FOIA borrower names). Deterministic
ordering (seeded by a stable hash of borrname) so the sample is reproducible without committing
the name list.
"""
import os
import sys
import duckdb

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
from paths import parquet_dir, data_dir

N_PER_GROUP = 500  # CHGOFF and PIF each; the scraper processes a pilot prefix and can resume.
OUT_DIR = os.path.join(data_dir(), "raw", "wi")
os.makedirs(OUT_DIR, exist_ok=True)
OUT = os.path.join(OUT_DIR, "sample.csv")

con = duckdb.connect()
PARQUET = os.path.join(parquet_dir(), "sba_7a.parquet")

# Deterministic stratified sample: order within each outcome by a stable hash of (borrname, fy)
# so selection is reproducible and not time/row-order dependent.
sql = f"""
WITH wi AS (
  SELECT trim(borrname) AS borrname, trim(borrcity) AS borrcity, projectcounty,
         event, fy, approval_date,
         TRY_CAST(replace(replace(trim(grossapproval),'$',''),',','') AS DOUBLE) AS approval_amt
  FROM read_parquet('{PARQUET}')
  WHERE projectstate='WI' AND event IN ('PIF','CHGOFF')
    AND fy BETWEEN 2005 AND 2015
    AND borrname IS NOT NULL AND trim(borrname) <> ''
), ranked AS (
  SELECT *, row_number() OVER (PARTITION BY event ORDER BY hash(borrname || '|' || CAST(fy AS VARCHAR))) AS rn
  FROM wi
)
SELECT borrname, borrcity, projectcounty, event, fy, approval_date, approval_amt
FROM ranked WHERE rn <= {N_PER_GROUP}
ORDER BY rn, event   -- interleave CHGOFF/PIF so a sequential pilot covers both outcomes
"""
con.execute(f"COPY ({sql}) TO '{OUT}' (HEADER, DELIMITER ',')")
n, nco, npif = con.execute(
    f"SELECT count(*), sum(CASE WHEN event='CHGOFF' THEN 1 ELSE 0 END), "
    f"sum(CASE WHEN event='PIF' THEN 1 ELSE 0 END) FROM read_csv_auto('{OUT}')"
).fetchone()
print(f"wrote {OUT}: n={n} (CHGOFF={nco}, PIF={npif})")
