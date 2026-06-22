#!/usr/bin/env python3
"""Assertion script: verify the canonical SBA 7(a) overall base rate.

Reads sba_7a.parquet, applies RESOLVED AND PRIMARY_FY (no NAICS filter),
and asserts:
  n_resolved == 815,101
  round(rate, 3) == 0.144  (14.4% overall charge-off rate)

Exits 0 on success, 1 on mismatch.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from paths import parquet_dir
from cohort import RESOLVED, PRIMARY_FY

import duckdb

parquet_path = os.path.join(parquet_dir(), "sba_7a.parquet")

con = duckdb.connect()
row = con.execute(f"""
SELECT
    count(*)                                                        AS n_resolved,
    round(
        sum(CASE WHEN status_norm = 'CHGOFF' THEN 1 ELSE 0 END) * 1.0
        / count(*),
        4
    )                                                               AS rate
FROM parquet_scan('{parquet_path}')
WHERE {RESOLVED} AND {PRIMARY_FY}
""").fetchone()

n_resolved, rate = row
print(f"cohort_check: n_resolved={n_resolved:,}  rate={rate:.4f}  ({rate:.1%})")

ok = True
if n_resolved != 815101:
    print(f"FAIL: expected n_resolved=815,101 got {n_resolved:,}")
    ok = False
if round(rate, 3) != 0.144:
    print(f"FAIL: expected round(rate,3)=0.144 got {round(rate,3)}")
    ok = False

if ok:
    print("cohort_check: PASS")
    sys.exit(0)
else:
    sys.exit(1)
