#!/usr/bin/env python3
"""
Phase 3 / C4 — does the loan outcome track the business outcome?

Reads the DFI status lookups (data/raw/wi/dfi_status.csv; gitignored) and tests the proxy:
among WI borrowers we could match to a registered entity, is CHARGE-OFF associated with a
DISSOLVED/inactive entity and PAID-IN-FULL with a still-ACTIVE one?

Writes data/wi_c4_validation.csv — an AGGREGATE, name-free result (counts + rates), safe to
commit — plus a console summary with the 2x2 and an odds ratio. Run after scrape_dfi.py.
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
from paths import data_dir

INP = os.path.join(data_dir(), "raw", "wi", "dfi_status.csv")
OUT = os.path.join(HERE, "c4_validation.csv")  # aggregate only -> committed

rows = list(csv.DictReader(open(INP)))
n_total = len(rows)
by_event = {}
for r in rows:
    e = r["event"]
    d = by_event.setdefault(e, {"n": 0, "ok": 0, "error": 0, "matched": 0,
                                "active": 0, "inactive": 0, "unknown": 0})
    d["n"] += 1
    if r["quality"] == "error":   # HTTP 403 etc — site blocked us; not a real "no-match"
        d["error"] += 1
        continue
    d["ok"] += 1
    if r["matched"] == "1":
        d["matched"] += 1
        d[r["status_class"]] += 1

# 2x2 on MATCHED entities: rows = event (CHGOFF/PIF), cols = inactive/active
def cell(ev, cls):
    return by_event.get(ev, {}).get(cls, 0)

a = cell("CHGOFF", "inactive"); b = cell("CHGOFF", "active")
c = cell("PIF", "inactive");    d = cell("PIF", "active")
# Haldane-corrected odds ratio (charge-off -> inactive)
orr = ((a + 0.5) * (d + 0.5)) / ((b + 0.5) * (c + 0.5))

out_rows = []
for ev in ("CHGOFF", "PIF"):
    s = by_event.get(ev, {"n": 0, "ok": 0, "error": 0, "matched": 0,
                          "active": 0, "inactive": 0, "unknown": 0})
    m = s["matched"]
    out_rows.append({
        "event": ev, "n": s["n"], "n_error": s["error"], "n_ok": s["ok"], "matched": m,
        "match_rate_of_ok": round(m / s["ok"], 4) if s["ok"] else "",
        "n_inactive": s["inactive"], "n_active": s["active"], "n_unknown": s["unknown"],
        "pct_inactive_of_matched": round(s["inactive"] / m, 4) if m else "",
        "pct_active_of_matched": round(s["active"] / m, 4) if m else "",
    })

with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out_rows[0].keys()))
    w.writeheader()
    w.writerows(out_rows)

print(f"C4 validation (n lookups={n_total}); wrote {os.path.relpath(OUT, HERE)}")
for r in out_rows:
    print(f"  {r['event']:6} n={r['n']:>3} (err/403={r['n_error']:>3}, ok={r['n_ok']:>3}) "
          f"matched={r['matched']:>2} ({(r['match_rate_of_ok'] or 0):.0%} of ok) -> "
          f"inactive {r['pct_inactive_of_matched'] or 0:.0%}, active {r['pct_active_of_matched'] or 0:.0%}")
print(f"\n2x2 on matched: CHGOFF[inactive={a} active={b}]  PIF[inactive={c} active={d}]")
print(f"Odds ratio (charge-off -> dissolved/inactive) = {orr:.2f}")
try:
    from scipy.stats import fisher_exact
    fp = fisher_exact([[a, b], [c, d]])[1]
    sig = "NOT statistically significant" if fp > 0.05 else "significant"
    print(f"Fisher exact p = {fp:.3f} -> {sig} at 0.05. At this N the data are consistent with NO")
    print("association (OR=1); the OR is a descriptive hint only, not evidence. (Crosscheck 2026-06-22.)")
except Exception as e:
    print(f"(fisher p unavailable: {e})")
