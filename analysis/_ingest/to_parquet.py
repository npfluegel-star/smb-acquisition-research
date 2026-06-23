#!/usr/bin/env python3
"""
INGEST helper: convert the raw SBA FOIA CSVs into analysis-ready parquet.

Does the expensive parsing ONCE (status normalization, date parsing — dates are
%m/%d/%Y — dollar cleanup, NAICS prefixes, and survival event/time fields) and writes:
  data/parquet/sba_7a.parquet
  data/parquet/sba_504.parquet
plus data/parquet/MANIFEST_parquet.json (rowcounts + sha256), checked against the
raw-CSV MANIFEST.json. Parquet is gitignored (regenerable); manifest is committed.

Event/time fields for survival analysis (see docs/METHODS.md):
  status_norm : upper(loanstatus) with spaces stripped ('P I F' -> 'PIF')
  event       : 'CHGOFF' | 'PIF' | 'CENSORED' | 'DROP'(never/partly funded)
  t_days      : approval_date -> terminal date (chargeoff/paidinfull) or asof_date if censored
  t_months    : t_days / 30.4375   (NULL if t_days < 0 -> data error, flagged downstream)
"""
import glob
import hashlib
import json
import os
import duckdb

import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_lib"))
from paths import raw_dir, parquet_dir
RAW = raw_dir()
OUT = parquet_dir()
os.makedirs(OUT, exist_ok=True)

# 7(a) uses CANCLD/COMMIT/NOTFUNDED; 504 uses CANCELED for never-funded.
DROP_STATUSES = "('CANCLD','COMMIT','NOTFUNDED','CANCELED')"


def select_sql(glob_path, is_7a):
    # 504 lacks sbaguaranteedapproval and initialinterestrate (different program structure).
    sba_guar = ("TRY_CAST(replace(replace(trim(sbaguaranteedapproval),'$',''),',','') AS DOUBLE)"
                if is_7a else "CAST(NULL AS DOUBLE)")
    init_rate = ("TRY_CAST(trim(initialinterestrate) AS DOUBLE)" if is_7a else "CAST(NULL AS DOUBLE)")
    return f"""
    WITH base AS (
      SELECT *,
        upper(replace(trim(loanstatus), ' ', '')) AS status_norm,
        TRY_STRPTIME(approvaldate,    '%m/%d/%Y')::DATE AS approval_date,
        TRY_STRPTIME(chargeoffdate,   '%m/%d/%Y')::DATE AS chargeoff_date,
        TRY_STRPTIME(paidinfulldate,  '%m/%d/%Y')::DATE AS paidinfull_date,
        TRY_STRPTIME(asofdate,        '%m/%d/%Y')::DATE AS asof_date,
        TRY_CAST(approvalfy AS INTEGER) AS fy,
        substr(trim(naicscode), 1, 2) AS naics2,
        substr(trim(naicscode), 1, 4) AS naics4,
        TRY_CAST(replace(replace(trim(grossapproval),'$',''),',','') AS DOUBLE)         AS approval_amt,
        {sba_guar} AS sba_guar_amt,
        TRY_CAST(replace(replace(trim(grosschargeoffamount),'$',''),',','') AS DOUBLE)  AS chargeoff_amt,
        TRY_CAST(trim(terminmonths) AS INTEGER) AS term_months,
        {init_rate} AS init_rate
      FROM read_csv_auto('{glob_path}', ALL_VARCHAR=true, sample_size=-1, union_by_name=true)
    ), ev AS (
      SELECT *,
        -- Program-agnostic event mapping. 7(a): CHGOFF / PIF. 504 uses different codes:
        -- CHARGED-OFF, PAIDINFULL, PREPAIDINFULL (clean payoffs), and PAIDINFULL(LIQ) (a
        -- liquidation payoff — a distressed workout). We default PAIDINFULL(LIQ) -> 'PIF' (SBA
        -- labels it paid-in-full), but status_norm is preserved so analyses can reclassify it as
        -- a loss (see analysis/program-504, which reports it both ways).
        CASE WHEN status_norm IN ('CHGOFF','CHARGED-OFF') THEN 'CHGOFF'
             WHEN status_norm IN ('PIF','PAIDINFULL','PREPAIDINFULL')
                  OR status_norm LIKE 'PAIDINFULL(LIQ%' THEN 'PIF'
             WHEN status_norm IN {DROP_STATUSES} THEN 'DROP'
             ELSE 'CENSORED' END AS event
      FROM base
    ), tt AS (
      SELECT *,
        date_diff('day', approval_date,
          CASE WHEN event='CHGOFF' THEN chargeoff_date
               WHEN event='PIF'    THEN paidinfull_date
               ELSE asof_date END) AS t_days_raw
      FROM ev
    )
    SELECT * EXCLUDE (t_days_raw),
           t_days_raw AS t_days,
           CASE WHEN t_days_raw >= 0 THEN t_days_raw / 30.4375 END AS t_months
    FROM tt
    """


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    con = duckdb.connect()
    manifest = {"files": []}
    targets = [
        ("sba_7a.parquet", os.path.join(RAW, "foia-7a-*.csv"), True),
        ("sba_504.parquet", os.path.join(RAW, "foia-504-*.csv"), False),
    ]
    for fname, gp, is_7a in targets:
        dest = os.path.join(OUT, fname)
        print(f"[parquet] {fname} <- {os.path.basename(gp)}", flush=True)
        con.execute(f"COPY ({select_sql(gp, is_7a)}) TO '{dest}' (FORMAT PARQUET, COMPRESSION ZSTD)")
        n = con.execute(f"SELECT count(*) FROM read_parquet('{dest}')").fetchone()[0]
        digest = sha256_of(dest)
        size = os.path.getsize(dest)
        print(f"  rows={n:,}  bytes={size:,}  sha256={digest[:16]}...", flush=True)
        manifest["files"].append({"filename": fname, "rows": n, "bytes": size, "sha256": digest})

    with open(os.path.join(OUT, "MANIFEST_parquet.json"), "w") as f:
        json.dump(manifest, f, indent=2)
        f.write("\n")
    print("[manifest] wrote data/parquet/MANIFEST_parquet.json", flush=True)


if __name__ == "__main__":
    main()
