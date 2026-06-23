#!/usr/bin/env python3
"""Parse the Florida Sunbiz corporate master (fixed-width, Deflate64 zip) into a borrower-status
parquet for the multi-state C4 validation (does an SBA 7(a) charge-off track the business going
inactive?).

Source: sftp.floridados.gov /Public/doc/Quarterly/Cor/cordata.zip (~1.7GB, 10x cordata{0..9}.txt,
~12M entity records, fixed-width 1440 chars + CRLF). The zip uses DEFLATE64 (method 9) which neither
Python's zipfile, ditto, nor libarchive support — we decompress via the `inflate64` codec patched
into zipfile. See data/cards/state-registries.md.

Layout (1-indexed, dos.sunbiz.org/data-definitions/cor.html): doc 1-12, name 13-204, status 205
(A=active / I=inactive), filing_type 206-220, city 305-332, state 333-334, zip 335-344, file_date
473-480. Validated against real records.

Output: <parquet_dir>/fl_entities.parquet (doc_number, norm_name, status, filing_type, city, state,
zip5, file_date). Streamed in batches (memory-safe). Deterministic (sorted files, sequential lines).
"""
import os, sys, re, io
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
from paths import raw_dir, parquet_dir  # noqa: E402
import zipfile, inflate64, pyarrow as pa, pyarrow.parquet as pq  # noqa: E402

ZIP = os.path.join(raw_dir(), "registries", "fl_cordata.zip")
OUT = os.path.join(parquet_dir(), "fl_entities.parquet")
RECLEN = 1440
BATCH = 1_000_000


class _D64:  # adapt inflate64 to zipfile's decompressor protocol
    def __init__(self):
        self.i = inflate64.Inflater(); self.eof = False; self.unconsumed_tail = b""
    def decompress(self, data, max_length=0):
        out = self.i.inflate(data)
        try: self.eof = self.i.eof
        except Exception: pass
        return out
    def flush(self):
        return b""


_orig = zipfile._get_decompressor
zipfile._get_decompressor = lambda ct: _D64() if ct == 9 else _orig(ct)

SCHEMA = pa.schema([(c, pa.string()) for c in
                    ("doc_number", "norm_name", "status", "filing_type", "city", "state", "zip5", "file_date")])


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[^A-Za-z0-9 ]", " ", s.upper())).strip()


def main():
    z = zipfile.ZipFile(ZIP)
    members = sorted(m for m in z.namelist() if m.lower().startswith("cordata") and m.lower().endswith(".txt"))
    writer = pq.ParquetWriter(OUT, SCHEMA, compression="zstd")
    cols = [[] for _ in range(8)]
    n = 0

    def flush():
        nonlocal cols
        if cols[0]:
            writer.write_table(pa.table({SCHEMA.names[i]: cols[i] for i in range(8)}, schema=SCHEMA))
            cols = [[] for _ in range(8)]

    for m in members:
        with z.open(m) as f:
            for line in io.TextIOWrapper(f, encoding="latin-1", newline=""):
                line = line.rstrip("\r\n")
                if len(line) < 205:
                    continue
                vals = (line[0:12].strip(), norm(line[12:204]), line[204:205].strip(),
                        line[205:220].strip(), line[304:332].strip().upper(), line[332:334].strip().upper(),
                        re.sub(r"[^0-9]", "", line[334:344])[:5], line[472:480].strip())
                for i in range(8):
                    cols[i].append(vals[i])
                n += 1
                if len(cols[0]) >= BATCH:
                    flush()
    flush()
    writer.close()
    print(f"wrote {OUT}: {n:,} FL entity records from {len(members)} files")


if __name__ == "__main__":
    main()
