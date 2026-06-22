#!/usr/bin/env python3
"""
INGEST: SBA 7(a)/504 FOIA loan data.

Downloads the six segmented FOIA CSVs + the data dictionary into data/raw/,
then writes data/raw/MANIFEST.json recording for each file: source URL,
retrieval timestamp (UTC), sha256, byte size, and (for CSVs) row count.

Pure stdlib (urllib + hashlib) so it runs without the project venv.
Reproducibility rule (CLAUDE.md sec 1.6): every pull logs source URL,
retrieval date, and file hash. Re-running overwrites the raw files and the
manifest; raw CSVs are .gitignored, MANIFEST.json is committed.

Snapshot: asof-260331 (verified live 2026-06-22 from
https://data.sba.gov/dataset/7-a-504-foia , page last updated 2026-04-28).
"""
import hashlib
import json
import os
import urllib.request
from datetime import datetime, timezone

RAW_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data", "raw")
RAW_DIR = os.path.abspath(RAW_DIR)

BASE = "https://data.sba.gov/en/dataset/0ff8e8e9-b967-4f4e-987c-6ac78c575087/resource"

# (logical_name, resource_path, local_filename, is_csv)
FILES = [
    ("7a_FY1991_1999", "182e9421-ccee-4562-acb3-93b34fb695f2/download/foia-7a-fy1991-fy1999-asof-260331.csv", "foia-7a-fy1991-fy1999-asof-260331.csv", True),
    ("7a_FY2000_2009", "186eb176-b53e-4cbe-ab93-e5c4fb50197d/download/foia-7a-fy2000-fy2009-asof-260331.csv", "foia-7a-fy2000-fy2009-asof-260331.csv", True),
    ("7a_FY2010_2019", "3f838176-6060-44db-9c91-b4acafbcb28c/download/foia-7a-fy2010-fy2019-asof-260331.csv", "foia-7a-fy2010-fy2019-asof-260331.csv", True),
    ("7a_FY2020_present", "d67d3ccb-2002-4134-a288-481b51cd3479/download/foia-7a-fy2020-present-asof-260331.csv", "foia-7a-fy2020-present-asof-260331.csv", True),
    ("504_FY1991_2009", "8854d636-599d-463f-a961-7dbdb3bab152/download/foia-504-fy1991-fy2009-asof-260331.csv", "foia-504-fy1991-fy2009-asof-260331.csv", True),
    ("504_FY2010_present", "4ad7f0f1-9da6-4d90-8bdb-89a6f821a1a9/download/foia-504-fy2010-present-asof-260331.csv", "foia-504-fy2010-present-asof-260331.csv", True),
    ("data_dictionary", "6898b986-a895-47b4-bb7e-c6b286b23a7b/download/7a_504_foia_data_dictionary-asof-260331.xlsx", "7a_504_foia_data_dictionary-asof-260331.xlsx", False),
]


def download(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "smb-acquisition-research/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp, open(dest, "wb") as f:
        while True:
            chunk = resp.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def count_rows(path):
    # data rows = total lines - 1 header; count newlines robustly
    n = 0
    with open(path, "rb") as f:
        for _ in f:
            n += 1
    return max(n - 1, 0)


def main():
    os.makedirs(RAW_DIR, exist_ok=True)
    manifest = {
        "dataset": "SBA 7(a)/504 FOIA loan data",
        "source_page": "https://data.sba.gov/dataset/7-a-504-foia",
        "snapshot": "asof-260331",
        "retrieved_utc": datetime.now(timezone.utc).isoformat(),
        "files": [],
    }
    for name, path, fname, is_csv in FILES:
        url = f"{BASE}/{path}"
        dest = os.path.join(RAW_DIR, fname)
        print(f"[download] {name} -> {fname}", flush=True)
        download(url, dest)
        size = os.path.getsize(dest)
        digest = sha256_of(dest)
        rows = count_rows(dest) if is_csv else None
        print(f"[done] {fname}  size={size:,}  rows={rows}  sha256={digest[:16]}...", flush=True)
        manifest["files"].append({
            "name": name,
            "filename": fname,
            "url": url,
            "is_csv": is_csv,
            "bytes": size,
            "rows": rows,
            "sha256": digest,
        })
    with open(os.path.join(RAW_DIR, "MANIFEST.json"), "w") as f:
        json.dump(manifest, f, indent=2)
        f.write("\n")
    print("[manifest] wrote data/raw/MANIFEST.json", flush=True)


if __name__ == "__main__":
    main()
