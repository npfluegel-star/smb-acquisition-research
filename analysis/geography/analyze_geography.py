#!/usr/bin/env python3
"""
ANALYSIS (Phase 2): SBA 7(a) loan-outcome base rates by borrower state and metro-vs-nonmetro proxy.

Hypothesis (before running):
  Wisconsin (WI) will have a charge-off rate near the national average for mature cohorts
  (FY2000-2015); rural-proxy states will have modestly higher charge-off rates than the
  high-urbanization group, reflecting fewer diversified local lenders and thinner secondary
  markets.

Disconfirming result:
  WI charge-off rate materially deviates (either direction) from the national 10-yr CIF, or
  the metro/nonmetro proxy shows no difference (flat across urbanization groups), or rural
  states show *lower* charge-off rates than urban ones.

Method:
  Risk set = events PIF/CHGOFF + CENSORED (drop never/partly funded), FY2000-2015,
  t_months >= 0. States with blank/null projectstate excluded.
  - resolved_only_chargeoff_rate = CHGOFF / (CHGOFF + PIF) within resolved loans for that state.
  - cif_chgoff_5yr / cif_chgoff_10yr = Aalen-Johansen cumulative incidence at month 60/120,
    same deterministic numpy estimator as analysis/survival/km_competing_risks.py.
    n(m) = #{t>=m}; h(m) = (d_chg+d_pif)/n; S(m) = prod(1-h); CIF_chg(m) = sum S(m-1)*d_chg/n.
  - thin_cell flag: n_atrisk < 100.
  Metro proxy: No CBSA crosswalk is present in this repo. As a COARSE PROVISIONAL proxy,
  states are split into "low-urbanization" vs "high-urbanization" using a hardcoded list of
  predominantly-rural state codes from U.S. Census Bureau urbanization data. This is a phase-2
  approximation only; a Phase-5 CBSA/Census join will replace it with loan-level metro status.

All outputs regenerated from parquet; deterministic; no hand-edited numbers.
"""
import os
import sys
import duckdb
import numpy as np
import csv

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
from paths import parquet_dir

PARQUET = os.path.join(parquet_dir(), "sba_7a.parquet")

# Predominantly-rural/low-urbanization states (coarse proxy; see summary.md for caveats)
# Source: U.S. Census Bureau, these states have >50% rural population or are among
# the least densely populated; documented as provisional pending Phase-5 CBSA join.
RURAL_PROXY_STATES = frozenset([
    "WY", "MT", "ND", "SD", "VT", "AK", "ME", "WV", "MS", "AR",
])

THIN_N = 100


# ---- Aalen-Johansen CIF estimator (same logic as analysis/survival/km_competing_risks.py) ----

def cif_chargeoff(df):
    """Deterministic Aalen-Johansen CIF for CHGOFF (competing risk vs PIF). Pure numpy."""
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


# ---- Load risk set for a given WHERE clause ----

def load_state(con, state_code):
    """Load risk set rows for a single state. Returns DataFrame with event and month columns."""
    df = con.execute(f"""
        SELECT event,
               CAST(round(t_months) AS INTEGER) AS month
        FROM read_parquet('{PARQUET}')
        WHERE event IN ('CHGOFF', 'PIF', 'CENSORED')
          AND t_months IS NOT NULL
          AND t_months >= 0
          AND fy BETWEEN 2000 AND 2015
          AND projectstate = ?
    """, [state_code]).df()
    return df


def resolved_rate(df):
    """resolved_only_chargeoff_rate = CHGOFF / (CHGOFF + PIF) among resolved loans."""
    n_chg = int((df["event"] == "CHGOFF").sum())
    n_pif = int((df["event"] == "PIF").sum())
    denom = n_chg + n_pif
    if denom == 0:
        return float("nan")
    return round(n_chg / denom, 6)


# ---- Main ----

con = duckdb.connect()

# 1. Get all valid states (sorted deterministically)
states_result = con.execute(f"""
    SELECT DISTINCT TRIM(projectstate) AS state
    FROM read_parquet('{PARQUET}')
    WHERE event IN ('CHGOFF', 'PIF', 'CENSORED')
      AND t_months IS NOT NULL
      AND t_months >= 0
      AND fy BETWEEN 2000 AND 2015
      AND projectstate IS NOT NULL
      AND TRIM(projectstate) != ''
    ORDER BY state
""").fetchall()
all_states = [r[0] for r in states_result]

print(f"States in risk set: {len(all_states)}")

# ---- Output 1: state_base_rates.csv ----

state_rows = []
for state in all_states:
    df = load_state(con, state)
    n_atrisk = len(df)
    n_chgoff = int((df["event"] == "CHGOFF").sum())
    res_rate = resolved_rate(df)
    cif, _ = cif_chargeoff(df)
    c5 = round(at(cif, 60), 6)
    c10 = round(at(cif, 120), 6)
    thin = 1 if n_atrisk < THIN_N else 0
    state_rows.append([state, n_atrisk, n_chgoff, res_rate, c5, c10, thin])

# Sort by state (already alphabetical from SQL, but enforce determinism)
state_rows.sort(key=lambda r: r[0])

state_csv = os.path.join(HERE, "state_base_rates.csv")
with open(state_csv, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["state", "n_atrisk", "n_chgoff", "resolved_only_chargeoff_rate",
                "cif_chgoff_5yr", "cif_chgoff_10yr", "thin_cell"])
    w.writerows(state_rows)
print(f"  wrote state_base_rates.csv  ({len(state_rows)} states)")

# ---- Output 2: metro_vs_nonmetro.csv ----
# Proxy: rural-proxy states (RURAL_PROXY_STATES) vs the rest.
# This is a coarse stand-in until a CBSA crosswalk is available (Phase 5).

group_rows = []
for group_label, state_filter in [
    ("low-urbanization (rural proxy)", True),
    ("high-urbanization (metro proxy)", False),
]:
    # Select rows from all_states based on group membership
    group_states = [s for s in all_states if (s in RURAL_PROXY_STATES) == state_filter]
    # Build a placeholder list to query
    if not group_states:
        group_rows.append([group_label, 0, 0, float("nan"), float("nan")])
        continue

    # Load all rows for this group in one shot via DuckDB IN clause
    placeholders = ", ".join(f"'{s}'" for s in sorted(group_states))
    df = con.execute(f"""
        SELECT event,
               CAST(round(t_months) AS INTEGER) AS month
        FROM read_parquet('{PARQUET}')
        WHERE event IN ('CHGOFF', 'PIF', 'CENSORED')
          AND t_months IS NOT NULL
          AND t_months >= 0
          AND fy BETWEEN 2000 AND 2015
          AND TRIM(projectstate) IN ({placeholders})
    """).df()

    n_atrisk = len(df)
    n_chgoff = int((df["event"] == "CHGOFF").sum())
    res_rate = resolved_rate(df)
    cif, _ = cif_chargeoff(df)
    c10 = round(at(cif, 120), 6)
    group_rows.append([group_label, n_atrisk, n_chgoff, res_rate, c10])

metro_csv = os.path.join(HERE, "metro_vs_nonmetro.csv")
with open(metro_csv, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["group", "n_atrisk", "n_chgoff",
                "resolved_only_chargeoff_rate", "cif_chgoff_10yr"])
    # Write low-urbanization first, then high-urbanization (deterministic order)
    w.writerows(group_rows)
print(f"  wrote metro_vs_nonmetro.csv  ({len(group_rows)} groups)")

# ---- Console summary ----

# National aggregate (FY2000-2015)
nat = con.execute(f"""
    SELECT COUNT(*) AS n, SUM(CASE WHEN event='CHGOFF' THEN 1 ELSE 0 END) AS n_chg
    FROM read_parquet('{PARQUET}')
    WHERE event IN ('CHGOFF','PIF','CENSORED')
      AND t_months IS NOT NULL AND t_months >= 0
      AND fy BETWEEN 2000 AND 2015
      AND projectstate IS NOT NULL AND TRIM(projectstate) != ''
""").fetchone()
print(f"\nNational risk set (FY2000-2015, states with valid projectstate):")
print(f"  n_atrisk = {nat[0]:,}   n_chgoff = {nat[1]:,}")

# Find WI row
wi_row = next((r for r in state_rows if r[0] == "WI"), None)
if wi_row:
    state, n_at, n_co, rr, c5, c10, thin = wi_row
    print(f"\nWisconsin (WI): n_atrisk={n_at:,}  n_chgoff={n_co:,}  "
          f"resolved_rate={rr:.1%}  cif_5yr={c5:.1%}  cif_10yr={c10:.1%}")

# Top/bottom states by 10yr CIF (exclude thin cells)
non_thin = [r for r in state_rows if r[6] == 0]
non_thin_sorted = sorted(non_thin, key=lambda r: r[5], reverse=True)
print("\nTop 5 states by 10yr CIF (non-thin):")
for r in non_thin_sorted[:5]:
    print(f"  {r[0]}  n={r[1]:>7,}  resolved_rate={r[3]:.1%}  cif_10yr={r[5]:.1%}")
print("Bottom 5 states by 10yr CIF (non-thin):")
for r in non_thin_sorted[-5:]:
    print(f"  {r[0]}  n={r[1]:>7,}  resolved_rate={r[3]:.1%}  cif_10yr={r[5]:.1%}")

print("\nMetro vs nonmetro proxy:")
for r in group_rows:
    print(f"  {r[0]:42}  n={r[1]:>8,}  resolved_rate={r[3]:.1%}  cif_10yr={r[4]:.1%}")
