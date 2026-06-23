#!/usr/bin/env python3
"""Parse the Florida Sunbiz corporate master (fixed-width) into a borrower-status parquet for C4.

Source: sftp.floridados.gov /Public/doc/Quarterly/Cor/cordata.zip (~1.7GB, all FL entities, current
quarterly snapshot). Fixed-width record length 1440. Layout (1-indexed, from
dos.sunbiz.org/data-definitions/cor.html): see SLICES below. See data/cards/state-registries.md.

Output: <parquet_dir>/fl_entities.parquet — doc_number, norm_name, status (A/I), filing_type,
city, state, zip5, file_date. Used by analysis/entity-resolution-fl/ to test whether 7(a)
charge-off tracks FL entity INACTIVITY (the C4 validation, multi-state, large-N).

Run: SMB_DATA_DIR=... <py> analysis/_ingest/fl_cordata_to_parquet.py  (after unzipping cordata.zip
into <raw_dir>/registries/fl_cordata/).
"""
import os, sys, glob, zipfile, re
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
from paths import raw_dir, parquet_dir  # noqa: E402
import duckdb  # noqa: E402

ZIP = os.path.join(raw_dir(), "registries", "fl_cordata.zip")
EXDIR = os.path.join(raw_dir(), "registries", "fl_cordata")
OUT = os.path.join(parquet_dir(), "fl_entities.parquet")
RECLEN = 1440
# (name, start_1indexed, length)
SLICES = {
    "doc_number": (1, 12), "name": (13, 192), "status": (205, 1), "filing_type": (206, 15),
    "city": (305, 28), "state": (333, 2), "zip": (335, 10), "file_date": (473, 8),
}


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^A-Za-z0-9 ]", " ", s.upper())).strip()


def records(path):
    """Yield 1440-char records, tolerating either newline-delimited or pure fixed-width streams."""
    with open(path, "r", encoding="latin-1", errors="replace") as fh:
        # peek: newline-delimited?
        first = fh.readline()
        if len(first) >= RECLEN - 2 and len(first) <= RECLEN + 2:  # line-based
            yield first.rstrip("\r\n")
            for line in fh:
                line = line.rstrip("\r\n")
                if len(line) >= 205:
                    yield line
        else:  # pure fixed-width stream
            fh.seek(0)
            while True:
                rec = fh.read(RECLEN)
                if not rec:
                    break
                yield rec


def main() -> None:
    if not os.path.isdir(EXDIR):
        os.makedirs(EXDIR, exist_ok=True)
        with zipfile.ZipFile(ZIP) as z:
            z.extractall(EXDIR)
    files = sorted(glob.glob(os.path.join(EXDIR, "**", "*"), recursive=True))
    files = [f for f in files if os.path.isfile(f)]
    rows = []
    for f in files:
        for rec in records(f):
            if len(rec) < 205:
                continue
            def g(k):
                s, ln = SLICES[k]
                return rec[s - 1:s - 1 + ln].strip()
            rows.append((g("doc_number"), norm(g("name")), g("status"), g("filing_type"),
                         g("city").upper(), g("state").upper(),
                         re.sub(r"[^0-9]", "", g("zip"))[:5], g("file_date")))
    con = duckdb.connect()
    con.execute("CREATE TABLE e(doc_number VARCHAR, norm_name VARCHAR, status VARCHAR, "
                "filing_type VARCHAR, city VARCHAR, state VARCHAR, zip5 VARCHAR, file_date VARCHAR)")
    con.executemany("INSERT INTO e VALUES (?,?,?,?,?,?,?,?)", rows)
    con.execute(f"COPY (SELECT * FROM e ORDER BY norm_name, doc_number) TO '{OUT}' (FORMAT PARQUET)")
    n, na = con.execute(f"SELECT count(*), sum(CASE WHEN status='A' THEN 1 ELSE 0 END) "
                        f"FROM read_parquet('{OUT}')").fetchone()
    print(f"wrote {OUT}: {n:,} FL entities ({na:,} active)")


if __name__ == "__main__":
    main()
