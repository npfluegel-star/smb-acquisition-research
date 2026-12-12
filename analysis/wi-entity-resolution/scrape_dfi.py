#!/usr/bin/env python3
"""
Phase 3 / C4 — look up WI DFI corporate status for the sampled borrowers (NETWORK step).

For each borrower in data/raw/wi/sample.csv, GETs the WI DFI public corporate search
(Results.aspx?type=Simple&q=<name>), finds the best name-matched entity, and records its
registration status (active vs dissolved/inactive). Output: data/raw/wi/dfi_status.csv.

POLITE-USE policy (the site's ToU neither permits nor prohibits automated access; we proceed
small + slow + identified, per explicit user authorization):
  - descriptive, contactable User-Agent; 2.5s between requests; resumable (skips done rows);
  - tiny volume (pilot default 60). NOT a census — a directional validation.

Usage: python scrape_dfi.py [N]   (N = max NEW lookups this run; default 60)
This is a network, non-deterministic ingest step — NOT part of verify_determinism.
"""
import csv
import os
import re
import sys
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
from paths import data_dir

WI = os.path.join(data_dir(), "raw", "wi")
SAMPLE = os.path.join(WI, "sample.csv")
OUT = os.path.join(WI, "dfi_status.csv")
BASE = "https://apps.dfi.wi.gov/apps/corpsearch/Results.aspx"
UA = ("smb-acquisition-research/1.0 (academic; SBA-loan entity-status validation; "
      "low-volume <1 req/2s; contact " + os.environ.get("SCRAPER_CONTACT", "set SCRAPER_CONTACT") + ")")
DELAY = 2.5

ACTIVE = ("incorporated/qualified/registered", "restored", "good standing")
INACTIVE = ("dissolved", "merged", "withdrawn", "revoked", "cancelled", "canceled",
            "terminated", "expired", "inactive")


def norm(s):
    s = (s or "").upper()
    s = re.sub(r"[^A-Z0-9 ]", " ", s)
    s = re.sub(r"\b(LLC|INC|INCORPORATED|CORP|CORPORATION|CO|COMPANY|LTD|LP|LLP|LLLP|PLLC|SC)\b", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def classify(status_raw):
    s = (status_raw or "").lower()
    if any(w in s for w in INACTIVE):
        return "inactive"
    if any(w in s for w in ACTIVE):
        return "active"
    return "unknown"


def fetch(name):
    url = BASE + "?" + urllib.parse.urlencode({"type": "Simple", "q": name})
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def parse_best(html, borrname):
    """Return (matched_bool, dfi_name, status_raw, reg_date, quality)."""
    target = norm(borrname)
    best = None
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S):
        tds = [re.sub(r"<[^>]+>", " ", c) for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
        tds = [re.sub(r"\s+", " ", t).strip() for t in tds]
        tds = [t for t in tds if t]
        if len(tds) < 3:
            continue
        # entity name = the cell (after a possible id cell) that has the most letters
        name_cell = max(tds, key=lambda t: sum(ch.isalpha() for ch in t))
        status_raw = next((t for t in tds if classify(t) != "unknown"), "")
        reg = next((m.group(0) for t in tds for m in [re.search(r"\d\d/\d\d/\d{4}", t)] if m), "")
        n = norm(name_cell)
        if not n:
            continue
        if n == target:
            quality = "exact"
        elif n.startswith(target) or target.startswith(n) or target in n:
            quality = "partial"
        else:
            continue  # not a plausible match — skip
        cand = (True, name_cell, status_raw, reg, quality)
        if best is None or (quality == "exact" and best[4] != "exact"):
            best = cand
    return best or (False, "", "", "", "none")


def main():
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    with open(SAMPLE) as f:
        sample = list(csv.DictReader(f))
    done = set()
    if os.path.exists(OUT):
        with open(OUT) as f:
            done = {r["borrname"] for r in csv.DictReader(f)}
    fields = ["borrname", "borrcity", "event", "matched", "dfi_name", "status_raw",
              "status_class", "reg_date", "quality"]
    new = open(OUT, "a", newline="")
    w = csv.DictWriter(new, fieldnames=fields)
    if not done:
        w.writeheader()
    n = 0
    for row in sample:
        if n >= limit:
            break
        if row["borrname"] in done:
            continue
        try:
            html = fetch(row["borrname"])
            matched, dfi_name, status_raw, reg, quality = parse_best(html, row["borrname"])
        except Exception as e:
            matched, dfi_name, status_raw, reg, quality = False, "", f"ERROR:{e}", "", "error"
        w.writerow({"borrname": row["borrname"], "borrcity": row["borrcity"], "event": row["event"],
                    "matched": int(matched), "dfi_name": dfi_name, "status_raw": status_raw,
                    "status_class": classify(status_raw), "reg_date": reg, "quality": quality})
        new.flush()
        n += 1
        print(f"[{n}] {row['event']:6} {row['borrname'][:38]:38} -> {quality}/{classify(status_raw)} {status_raw[:30]}", flush=True)
        time.sleep(DELAY)
    new.close()
    print(f"done: {n} new lookups -> {OUT}")


if __name__ == "__main__":
    main()
