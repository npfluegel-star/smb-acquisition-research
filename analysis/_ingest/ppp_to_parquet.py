#!/usr/bin/env python3
"""Normalize the SBA PPP FOIA bulk CSVs into a compact borrower-level parquet for linkage to 7(a).

Source: data.sba.gov PPP FOIA (snapshot 240930), 13 Latin-1 CSVs in <raw_dir>/ppp/ (~11.5M loans,
names present for sub-$150k per the Dec-2020 court order). See data/cards/ppp-foia.md.

Output: <parquet_dir>/ppp_borrowers.parquet — one row per PPP loan with the fields needed to match
SBA 7(a) borrowers (normalized name + state + zip + naics) and to measure COVID liquidity received
(approval amount, forgiveness amount, loan status). Deterministic (stable ORDER BY).

Run: SMB_DATA_DIR=... <py> analysis/_ingest/ppp_to_parquet.py
"""
import os, sys, duckdb
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
from paths import raw_dir, parquet_dir  # noqa: E402

SRC = os.path.join(raw_dir(), "ppp", "*.csv")
OUT = os.path.join(parquet_dir(), "ppp_borrowers.parquet")

# Normalize name the same way on both sides of the join: uppercase, strip non-alnum to spaces,
# collapse whitespace, trim. (Matches analysis/ppp-linkage normalization.)
NORM = "upper(trim(regexp_replace(regexp_replace({c}, '[^A-Za-z0-9 ]', ' ', 'g'), '\\s+', ' ', 'g')))"


def main() -> None:
    con = duckdb.connect()
    q = f"""
    COPY (
      SELECT
        CAST(LoanNumber AS VARCHAR)                         AS loan_number,
        {NORM.format(c='BorrowerName')}                     AS norm_name,
        upper(trim(BorrowerState))                          AS state,
        left(regexp_replace(CAST(BorrowerZip AS VARCHAR), '[^0-9]', '', 'g'), 5) AS zip5,
        left(regexp_replace(CAST(NAICSCode AS VARCHAR), '[^0-9]', '', 'g'), 6)   AS naics,
        TRY_CAST(NAICSCode AS VARCHAR)                      AS naics_raw,
        TRY_CAST(DateApproved AS DATE)                      AS date_approved,
        upper(trim(LoanStatus))                             AS loan_status,
        TRY_CAST(CurrentApprovalAmount AS DOUBLE)           AS current_approval_amt,
        TRY_CAST(ForgivenessAmount AS DOUBLE)               AS forgiveness_amt,
        TRY_CAST(JobsReported AS DOUBLE)                    AS jobs_reported
      FROM read_csv('{SRC}', encoding='latin-1', header=true, ignore_errors=true, quote='"',
                    auto_detect=true)
      WHERE BorrowerName IS NOT NULL AND trim(BorrowerName) <> ''
      ORDER BY norm_name, state, loan_number
    ) TO '{OUT}' (FORMAT PARQUET);
    """
    con.execute(q)
    n, nm = con.execute(
        f"SELECT count(*), count(DISTINCT (norm_name, state)) FROM read_parquet('{OUT}')"
    ).fetchone()
    print(f"wrote {OUT}: {n:,} PPP loans, {nm:,} distinct (name,state)")


if __name__ == "__main__":
    main()
