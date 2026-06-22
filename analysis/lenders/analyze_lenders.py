#!/usr/bin/env python3
"""
ANALYSIS (Phase 4 — lender effects): National lender-effects analysis of SBA 7(a) charge-off.

Hypothesis (before running):
  Larger/more-experienced lenders (higher loan count) will show LOWER charge-off rates,
  consistent with the relationship-lending literature (Petersen-Rajan 1994; Berger-Udell 1995):
  lenders with larger portfolios develop better screening technology and relationship capital.
  Additionally, states with more concentrated lender markets (higher HHI, higher top-5 share)
  will show lower charge-off rates — community-bank concentration implies repeat-game dynamics
  and soft-information advantages. WI's persistently low charge-off (8.1% 10yr CIF vs 12.7%
  national) is hypothesized to be partly explained by its high community-bank concentration
  (fewer mega-bank lenders, more local institutions with deep borrower knowledge).

Disconfirming result:
  Lender scale (bin) gradient is non-monotone: the scale x charge-off relationship is flat or
  inverted (largest lenders have equal or higher charge-off than small lenders). OR the
  state-level HHI / top-5 share shows no correlation with state resolved charge-off rate
  (WI's advantage is not explained by concentration). DESCRIPTIVE, NOT CAUSAL — the hazard
  model (analysis/hazard-model/) is the adjusted test.

Method:
  Risk set = event IN ('PIF','CHGOFF','CENSORED') AND t_months >= 0;
  month = int(round(t_months)). Cohort = RESOLVED + PRIMARY_FY (FY2000-2015) for
  resolved_chargeoff_rate; full FY2000-2015 risk set for AJ CIF.
  Aalen-Johansen competing-risks CIF (CHGOFF vs PIF) — deterministic numpy estimator
  identical to analysis/survival/km_competing_risks.py:
    n(m) = #{t>=m};  h(m) = (d_chg+d_pif)/n;  S(m) = cumprod(1-h);
    CIF_chg(m) = cumsum(S(m-1) * d_chg/n).
  resolved_chargeoff_rate = CHGOFF / (CHGOFF+PIF) on terminal-outcome loans only
  (PRIMARY_FY + RESOLVED predicate).
  bankname excludes null/blank. projectstate excludes null/blank.
  All outputs regenerated from parquet; deterministic; byte-for-byte reproducible.
"""
import os
import csv
import sys
import duckdb
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
from paths import parquet_dir
from cohort import RESOLVED, PRIMARY_FY

PARQUET = os.path.join(parquet_dir(), "sba_7a.parquet")

# ---------------------------------------------------------------------------
# Aalen-Johansen CIF estimator — identical to analysis/survival/km_competing_risks.py
# ---------------------------------------------------------------------------

def cif_chargeoff(df):
    """Deterministic Aalen-Johansen CIF for CHGOFF (competing risk vs PIF).

    n_at_risk via cumulative exits; S = cumprod(1-h); CIF = cumsum(S_prev * d_chg/n).
    Returns (cif_array, S_array) indexed by month.
    """
    if len(df) == 0:
        return np.array([]), np.array([])
    m = df["month"].to_numpy()
    maxm = int(m.max())
    d_chg = np.bincount(m, weights=(df["event"] == "CHGOFF").to_numpy().astype(float),
                        minlength=maxm + 1)
    d_pif = np.bincount(m, weights=(df["event"] == "PIF").to_numpy().astype(float),
                        minlength=maxm + 1)
    exits = np.bincount(m, minlength=maxm + 1).astype(float)
    n_at_risk = len(df) - np.concatenate([[0.0], np.cumsum(exits)[:-1]])
    with np.errstate(divide="ignore", invalid="ignore"):
        h_all = np.where(n_at_risk > 0, (d_chg + d_pif) / n_at_risk, 0.0)
        S = np.cumprod(1.0 - h_all)
        S_prev = np.concatenate([[1.0], S[:-1]])
        inc = np.where(n_at_risk > 0, S_prev * (d_chg / n_at_risk), 0.0)
    return np.cumsum(inc), S


def at(cif, month):
    """Read CIF at given month; clamp to last available if cif is short."""
    if len(cif) == 0:
        return float("nan")
    return float(cif[min(month, len(cif) - 1)])


def write_csv(rows, header, path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"  wrote {os.path.basename(path)}")


# ---------------------------------------------------------------------------
# DuckDB connection (single connection, reused throughout)
# ---------------------------------------------------------------------------

con = duckdb.connect()

# ---------------------------------------------------------------------------
# 1. top_lenders_national.csv
#    Top 30 lenders by total loan count (bankname not null/blank):
#    bankname, n_loans, n_resolved, resolved_chargeoff_rate, cif_chgoff_10yr
#    resolved_chargeoff_rate computed over RESOLVED + PRIMARY_FY loans.
#    cif_chgoff_10yr: Aalen-Johansen on FY2000-2015 risk set for each lender.
#    Sorted by n_loans desc, bankname.
# ---------------------------------------------------------------------------

# Get top 30 lenders by TOTAL loan count (all FY, all events)
top30_names = con.execute(f"""
    SELECT bankname
    FROM read_parquet('{PARQUET}')
    WHERE bankname IS NOT NULL AND trim(bankname) <> ''
    GROUP BY bankname
    ORDER BY count(*) DESC, bankname
    LIMIT 30
""").fetchall()
top30_names = [r[0] for r in top30_names]

# For each lender: total loans, resolved loans, resolved charge-off rate (PRIMARY_FY + RESOLVED)
# and AJ CIF risk set (PRIMARY_FY full risk set)
lender_resolved = con.execute(f"""
    SELECT
        bankname,
        count(*)                                                            AS n_loans,
        sum(CASE WHEN {RESOLVED} AND {PRIMARY_FY} THEN 1 ELSE 0 END)       AS n_resolved,
        round(
            sum(CASE WHEN event = 'CHGOFF' AND {PRIMARY_FY} THEN 1 ELSE 0 END) * 1.0
            / NULLIF(sum(CASE WHEN {RESOLVED} AND {PRIMARY_FY} THEN 1 ELSE 0 END), 0),
            6
        )                                                                   AS resolved_chargeoff_rate
    FROM read_parquet('{PARQUET}')
    WHERE bankname IS NOT NULL AND trim(bankname) <> ''
    GROUP BY bankname
    ORDER BY n_loans DESC, bankname
    LIMIT 30
""").fetchall()

# Build name -> resolved stats map
resolved_map = {r[0]: (r[1], r[2], r[3]) for r in lender_resolved}

# Load FY2000-2015 risk set for all top 30 lenders (for AJ CIF)
top30_quoted = ", ".join(f"'{n.replace(chr(39), chr(39)+chr(39))}'" for n in top30_names)
aj_df = con.execute(f"""
    SELECT
        bankname,
        event,
        CAST(round(t_months) AS INTEGER) AS month
    FROM read_parquet('{PARQUET}')
    WHERE bankname IN ({top30_quoted})
      AND event IN ('CHGOFF', 'PIF', 'CENSORED')
      AND t_months IS NOT NULL
      AND t_months >= 0
      AND {PRIMARY_FY}
""").df()

top30_rows = []
for name in top30_names:
    n_loans, n_resolved, res_rate = resolved_map.get(name, (0, 0, None))
    sub = aj_df[aj_df["bankname"] == name].copy()
    cif, _ = cif_chargeoff(sub)
    cif10 = round(at(cif, 120), 6)
    top30_rows.append([name, n_loans, n_resolved, res_rate, cif10])

# Sort: n_loans desc, bankname (tiebreaker already guaranteed by top30_names order,
# but explicit sort for determinism)
top30_rows.sort(key=lambda r: (-r[1], r[0]))

write_csv(
    top30_rows,
    ["bankname", "n_loans", "n_resolved", "resolved_chargeoff_rate", "cif_chgoff_10yr"],
    os.path.join(HERE, "top_lenders_national.csv"),
)

# ---------------------------------------------------------------------------
# 2. lender_scale.csv
#    Bin each lender by TOTAL loan count; per bin: n_lenders, n_loans, n_resolved,
#    resolved_chargeoff_rate.
#    Bins: '<50', '50-499', '500-4999', '5000+'
#    Sorted by explicit bin order.
# ---------------------------------------------------------------------------

BINS = ["<50", "50-499", "500-4999", "5000+"]
BIN_ORDER = {b: i for i, b in enumerate(BINS)}


def assign_bin(n):
    if n < 50:
        return "<50"
    elif n < 500:
        return "50-499"
    elif n < 5000:
        return "500-4999"
    else:
        return "5000+"


# Get per-lender totals (all loans) + resolved counts (PRIMARY_FY)
all_lenders = con.execute(f"""
    SELECT
        bankname,
        count(*)                                                            AS n_loans,
        sum(CASE WHEN {RESOLVED} AND {PRIMARY_FY} THEN 1 ELSE 0 END)       AS n_resolved,
        sum(CASE WHEN event = 'CHGOFF' AND {PRIMARY_FY} THEN 1 ELSE 0 END) AS n_chgoff
    FROM read_parquet('{PARQUET}')
    WHERE bankname IS NOT NULL AND trim(bankname) <> ''
    GROUP BY bankname
    ORDER BY bankname
""").fetchall()

# Accumulate bin stats
bin_stats = {b: {"n_lenders": 0, "n_loans": 0, "n_resolved": 0, "n_chgoff": 0}
             for b in BINS}

for bankname, n_loans, n_resolved, n_chgoff in all_lenders:
    b = assign_bin(n_loans)
    bin_stats[b]["n_lenders"] += 1
    bin_stats[b]["n_loans"] += n_loans
    bin_stats[b]["n_resolved"] += n_resolved
    bin_stats[b]["n_chgoff"] += n_chgoff

scale_rows = []
for b in BINS:
    s = bin_stats[b]
    res_rate = (round(s["n_chgoff"] / s["n_resolved"], 6)
                if s["n_resolved"] > 0 else float("nan"))
    scale_rows.append([b, s["n_lenders"], s["n_loans"], s["n_resolved"], res_rate])

write_csv(
    scale_rows,
    ["bin", "n_lenders", "n_loans", "n_resolved", "resolved_chargeoff_rate"],
    os.path.join(HERE, "lender_scale.csv"),
)

# ---------------------------------------------------------------------------
# 3. state_concentration.csv
#    Per projectstate (exclude null/blank):
#    n_lenders, top5_share, hhi, resolved_chargeoff_rate
#    top5_share = sum of 5 largest lenders' loan counts / state total
#    hhi = sum of squared lender shares (shares in [0,1]) over ALL state loans
#    resolved_chargeoff_rate = CHGOFF / (CHGOFF+PIF) over RESOLVED + PRIMARY_FY
#    Sorted by projectstate.
# ---------------------------------------------------------------------------

# Per-state, per-lender loan counts (ALL loans for concentration; PRIMARY_FY+RESOLVED for rate)
state_lender = con.execute(f"""
    SELECT
        projectstate,
        bankname,
        count(*)                                                                 AS n_loans,
        sum(CASE WHEN {RESOLVED} AND {PRIMARY_FY} THEN 1 ELSE 0 END)            AS n_resolved,
        sum(CASE WHEN event = 'CHGOFF' AND {PRIMARY_FY} THEN 1 ELSE 0 END)      AS n_chgoff
    FROM read_parquet('{PARQUET}')
    WHERE projectstate IS NOT NULL AND trim(projectstate) <> ''
      AND bankname IS NOT NULL AND trim(bankname) <> ''
    GROUP BY projectstate, bankname
    ORDER BY projectstate, bankname
""").fetchall()

# Aggregate per state
from collections import defaultdict
state_data = defaultdict(lambda: {"lenders": {}, "n_resolved": 0, "n_chgoff": 0})

for state, bankname, n_loans, n_resolved, n_chgoff in state_lender:
    sd = state_data[state]
    sd["lenders"][bankname] = sd["lenders"].get(bankname, 0) + n_loans
    sd["n_resolved"] += n_resolved
    sd["n_chgoff"] += n_chgoff

state_rows = []
for state in sorted(state_data.keys()):
    sd = state_data[state]
    lenders = sd["lenders"]
    n_lenders = len(lenders)
    total_loans = sum(lenders.values())
    if total_loans == 0:
        continue
    # Top-5 share
    sorted_counts = sorted(lenders.values(), reverse=True)
    top5 = sum(sorted_counts[:5])
    top5_share = round(top5 / total_loans, 6)
    # HHI: sum of squared shares (shares in [0,1])
    hhi = round(sum((c / total_loans) ** 2 for c in lenders.values()), 6)
    # Resolved charge-off rate
    res_rate = (round(sd["n_chgoff"] / sd["n_resolved"], 6)
                if sd["n_resolved"] > 0 else float("nan"))
    state_rows.append([state, n_lenders, top5_share, hhi, res_rate])

# Sorted by projectstate (already processed in sorted order above)
state_rows.sort(key=lambda r: r[0])

write_csv(
    state_rows,
    ["projectstate", "n_lenders", "top5_share", "hhi", "resolved_chargeoff_rate"],
    os.path.join(HERE, "state_concentration.csv"),
)

# ---------------------------------------------------------------------------
# Console summary
# ---------------------------------------------------------------------------

print("\n=== National Lender Effects — Summary ===")

print("\nTop 30 lenders by loan count (top 5):")
for r in top30_rows[:5]:
    print(f"  {r[0][:50]:50}  n={r[1]:>8,}  res_rate={r[3]:.1%}  cif_10yr={r[4]:.1%}")

print("\nLender-scale gradient (charge-off rate by bin):")
for r in scale_rows:
    print(f"  bin={r[0]:8}  n_lenders={r[1]:>6,}  n_loans={r[2]:>9,}  res_rate={r[4]:.3%}")

# WI row
wi_row = next((r for r in state_rows if r[0] == "WI"), None)
if wi_row:
    print(f"\nWI state concentration:")
    print(f"  n_lenders={wi_row[1]}  top5_share={wi_row[2]:.3%}  hhi={wi_row[3]:.4f}  "
          f"resolved_chargeoff_rate={wi_row[4]:.3%}")
else:
    print("\nWI row NOT FOUND in state_concentration.csv — check data!")

# National median HHI for context
all_hhi = [r[3] for r in state_rows if r[3] is not None and not (isinstance(r[3], float) and r[3] != r[3])]
if all_hhi:
    hhi_sorted = sorted(all_hhi)
    median_hhi = hhi_sorted[len(hhi_sorted) // 2]
    print(f"\nNational state HHI: median={median_hhi:.4f}  min={min(all_hhi):.4f}  max={max(all_hhi):.4f}")

# Top-3 and bottom-3 by cif_10yr among top 30
valid_top30 = [r for r in top30_rows if not (isinstance(r[4], float) and r[4] != r[4])]
valid_top30_sorted = sorted(valid_top30, key=lambda r: r[4])
print("\nTop-30 lenders: 3 lowest charge-off (10yr CIF):")
for r in valid_top30_sorted[:3]:
    print(f"  {r[0][:50]:50}  cif_10yr={r[4]:.3%}  res_rate={r[3]:.3%}")
print("Top-30 lenders: 3 highest charge-off (10yr CIF):")
for r in valid_top30_sorted[-3:]:
    print(f"  {r[0][:50]:50}  cif_10yr={r[4]:.3%}  res_rate={r[3]:.3%}")
