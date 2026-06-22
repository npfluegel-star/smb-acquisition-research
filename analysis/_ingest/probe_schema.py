#!/usr/bin/env python3
"""
INGEST probe: establish the ACTUAL schema empirically (no assumptions).

1. Dump every sheet/row of the data dictionary .xlsx.
2. For each 7(a) CSV: print column names (header).
3. Identify the loan-status column and print DISTINCT values + counts.
4. Print NAICS + approval-date column candidates and a small sample.
"""
import glob
import os
import duckdb
import openpyxl

RAW = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "data", "raw"))


def dump_dictionary():
    path = glob.glob(os.path.join(RAW, "*data_dictionary*.xlsx"))[0]
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    print(f"\n===== DATA DICTIONARY: {os.path.basename(path)} =====")
    print("sheets:", wb.sheetnames)
    for ws in wb.worksheets:
        print(f"\n----- sheet: {ws.title} -----")
        for row in ws.iter_rows(values_only=True):
            cells = [str(c) for c in row if c is not None and str(c).strip() != ""]
            if cells:
                print(" | ".join(cells))


def csv_columns(con, path):
    cols = con.execute(
        f"DESCRIBE SELECT * FROM read_csv_auto('{path}', ALL_VARCHAR=true, sample_size=-1)"
    ).fetchall()
    return [c[0] for c in cols]


def main():
    con = duckdb.connect()
    dump_dictionary()

    csvs = sorted(glob.glob(os.path.join(RAW, "foia-7a-*.csv")))
    print("\n\n===== 7(a) CSV COLUMNS =====")
    cols_by_file = {}
    for path in csvs:
        cols = csv_columns(con, path)
        cols_by_file[os.path.basename(path)] = cols
        print(f"\n{os.path.basename(path)}  ({len(cols)} cols):")
        print(cols)

    # Are columns identical across the four 7(a) files?
    first = next(iter(cols_by_file.values()))
    same = all(c == first for c in cols_by_file.values())
    print(f"\n7(a) columns identical across all files? {same}")

    # Find the loan-status column by name heuristic.
    status_candidates = [c for c in first if "status" in c.lower()]
    naics_candidates = [c for c in first if "naics" in c.lower()]
    print(f"\nstatus-like columns: {status_candidates}")
    print(f"naics-like columns:  {naics_candidates}")

    # DISTINCT status values + counts across ALL 7(a) files combined.
    if status_candidates:
        sc = status_candidates[0]
        glob_path = os.path.join(RAW, "foia-7a-*.csv")
        print(f"\n===== DISTINCT '{sc}' (all 7(a) files) =====")
        rows = con.execute(
            f"""SELECT "{sc}" AS status, count(*) AS n
                FROM read_csv_auto('{glob_path}', ALL_VARCHAR=true, sample_size=-1, union_by_name=true)
                GROUP BY 1 ORDER BY n DESC"""
        ).fetchall()
        for status, n in rows:
            print(f"  {status!r:30} {n:>12,}")


if __name__ == "__main__":
    main()
