#!/usr/bin/env python3
"""
ANALYSIS (Phase 3 — WI deep-dive): SBA 7(a) Wisconsin universe close-up.

Hypothesis (before running):
  Wisconsin is a low-charge-off market (WI 10yr CIF ~8.1% vs national ~12.7%) driven by a
  combination of sector tilt (manufacturing and agriculture heavy, both below-average risk),
  concentrated community/regional lenders who know local borrowers, and possibly a genuine
  geographic effect from WI's diversified manufacturing economy.

Disconfirming result:
  WI's low charge-off is FULLY explained by sector mix (once sector is held fixed, WI's
  residual is near zero); OR the apparent lender concentration means a few large national
  banks dominate WI (not community lenders); OR WI acquisition-cohort charge-off is as high
  or higher than the national acquisition rate, making WI an unattractive target.

Method:
  Risk set = event IN ('PIF','CHGOFF','CENSORED') AND t_months >= 0; month = int(round(t_months)).
  Aalen-Johansen competing-risks CIF (CHGOFF vs PIF) — deterministic numpy estimator identical
  to analysis/survival/km_competing_risks.py:
    n(m) = #{t>=m};  h(m) = (d_chg+d_pif)/n;  S(m) = cumprod(1-h);
    CIF_chg(m) = cumsum(S(m-1) * d_chg/n).
  resolved_chargeoff_rate = CHGOFF / (CHGOFF+PIF) on terminal-outcome loans only.
  Sector analysis uses FY2000-2015 cohort (PRIMARY_FY) and VALID_NAICS2 predicate (cohort.py).
  All outputs regenerated from parquet; deterministic; byte-for-byte reproducible.

TARGET UNIVERSE:
  This script defines the entity-resolution target: ~44k WI borrowers keyed by
  borrname + borrcity + projectcounty, to be linked to WI DFI registry / WI statewide
  parcels / DSPS licensing in Phase 3 continuation.
"""
import os
import csv
import sys
import duckdb
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
from paths import parquet_dir
from cohort import VALID_NAICS2, PRIMARY_FY

PARQUET = os.path.join(parquet_dir(), "sba_7a.parquet")

# SECTOR2 label map (matches analysis/survival/km_competing_risks.py)
SECTOR2 = {
    "11": "Agriculture", "21": "Mining/Oil&Gas", "22": "Utilities", "23": "Construction",
    "31": "Manufacturing", "32": "Manufacturing", "33": "Manufacturing", "42": "Wholesale",
    "44": "Retail", "45": "Retail", "48": "Transportation", "49": "Transportation",
    "51": "Information", "52": "Finance & Insurance", "53": "Real Estate",
    "54": "Professional/Sci/Tech", "55": "Mgmt of Companies", "56": "Admin/Support",
    "61": "Educational Svcs", "62": "Health Care", "71": "Arts/Rec",
    "72": "Accommodation & Food", "81": "Other Services", "92": "Public Admin",
}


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
# 1. wi_overview_by_fy.csv
#    Per approval FY: n_loans, n_resolved, n_chgoff,
#    resolved_chargeoff_rate, total_jobs_supported, median_loan_amount
#    Sorted by fy.
# ---------------------------------------------------------------------------

fy_rows = con.execute(f"""
    SELECT
        fy,
        count(*)                                                              AS n_loans,
        sum(CASE WHEN event IN ('PIF','CHGOFF') THEN 1 ELSE 0 END)           AS n_resolved,
        sum(CASE WHEN event = 'CHGOFF' THEN 1 ELSE 0 END)                    AS n_chgoff,
        round(
            sum(CASE WHEN event = 'CHGOFF' THEN 1 ELSE 0 END) * 1.0
            / NULLIF(sum(CASE WHEN event IN ('PIF','CHGOFF') THEN 1 ELSE 0 END), 0),
            6
        )                                                                     AS resolved_chargeoff_rate,
        sum(TRY_CAST(jobssupported AS INTEGER))                               AS total_jobs_supported,
        round(median(approval_amt), 2)                                        AS median_loan_amount
    FROM read_parquet('{PARQUET}')
    WHERE projectstate = 'WI'
      AND fy IS NOT NULL
    GROUP BY fy
    ORDER BY fy
""").fetchall()

write_csv(
    [list(r) for r in fy_rows],
    ["fy", "n_loans", "n_resolved", "n_chgoff",
     "resolved_chargeoff_rate", "total_jobs_supported", "median_loan_amount"],
    os.path.join(HERE, "wi_overview_by_fy.csv"),
)

# ---------------------------------------------------------------------------
# 2. wi_by_sector.csv
#    Per 2-digit NAICS (VALID_NAICS2; FY2000-2015):
#    naics2, sector, n_atrisk, resolved_chargeoff_rate, cif_chgoff_5yr, cif_chgoff_10yr
#    AJ estimator; sorted by cif_chgoff_10yr desc, naics2.
# ---------------------------------------------------------------------------

# Load all WI FY2000-2015 risk-set rows with NAICS2 for AJ computation
wi_naics_df = con.execute(f"""
    SELECT
        naics2,
        event,
        CAST(round(t_months) AS INTEGER) AS month
    FROM read_parquet('{PARQUET}')
    WHERE projectstate = 'WI'
      AND event IN ('CHGOFF', 'PIF', 'CENSORED')
      AND t_months IS NOT NULL
      AND t_months >= 0
      AND {PRIMARY_FY}
      AND {VALID_NAICS2}
""").df()

sector_rows = []
for naics2 in sorted(SECTOR2.keys()):
    sub = wi_naics_df[wi_naics_df["naics2"] == naics2].copy()
    if len(sub) < 30:
        continue
    n_atrisk = len(sub)
    n_chgoff = int((sub["event"] == "CHGOFF").sum())
    n_pif = int((sub["event"] == "PIF").sum())
    resolved_denom = n_chgoff + n_pif
    res_rate = round(n_chgoff / resolved_denom, 6) if resolved_denom > 0 else float("nan")
    cif, _ = cif_chargeoff(sub)
    c5 = round(at(cif, 60), 6)
    c10 = round(at(cif, 120), 6)
    sector_rows.append([naics2, SECTOR2[naics2], n_atrisk, res_rate, c5, c10])

# Sort by cif_chgoff_10yr desc, then naics2 as tiebreaker
sector_rows.sort(key=lambda r: (-r[5], r[0]))

write_csv(
    sector_rows,
    ["naics2", "sector", "n_atrisk", "resolved_chargeoff_rate",
     "cif_chgoff_5yr", "cif_chgoff_10yr"],
    os.path.join(HERE, "wi_by_sector.csv"),
)

# ---------------------------------------------------------------------------
# 3. wi_top_lenders.csv
#    Top 15 lenders by WI loan count:
#    bankname, n_loans, n_resolved, resolved_chargeoff_rate
#    Sorted by n_loans desc, bankname.
# ---------------------------------------------------------------------------

lender_rows = con.execute(f"""
    SELECT
        bankname,
        count(*)                                                              AS n_loans,
        sum(CASE WHEN event IN ('PIF','CHGOFF') THEN 1 ELSE 0 END)           AS n_resolved,
        round(
            sum(CASE WHEN event = 'CHGOFF' THEN 1 ELSE 0 END) * 1.0
            / NULLIF(sum(CASE WHEN event IN ('PIF','CHGOFF') THEN 1 ELSE 0 END), 0),
            6
        )                                                                     AS resolved_chargeoff_rate
    FROM read_parquet('{PARQUET}')
    WHERE projectstate = 'WI'
      AND bankname IS NOT NULL
    GROUP BY bankname
    ORDER BY n_loans DESC, bankname
    LIMIT 15
""").fetchall()

write_csv(
    [list(r) for r in lender_rows],
    ["bankname", "n_loans", "n_resolved", "resolved_chargeoff_rate"],
    os.path.join(HERE, "wi_top_lenders.csv"),
)

# ---------------------------------------------------------------------------
# 4. wi_by_county.csv
#    Per projectcounty: county, n_loans, n_resolved, resolved_chargeoff_rate
#    Sorted by n_loans desc, county.
# ---------------------------------------------------------------------------

county_rows = con.execute(f"""
    SELECT
        projectcounty                                                          AS county,
        count(*)                                                               AS n_loans,
        sum(CASE WHEN event IN ('PIF','CHGOFF') THEN 1 ELSE 0 END)            AS n_resolved,
        round(
            sum(CASE WHEN event = 'CHGOFF' THEN 1 ELSE 0 END) * 1.0
            / NULLIF(sum(CASE WHEN event IN ('PIF','CHGOFF') THEN 1 ELSE 0 END), 0),
            6
        )                                                                      AS resolved_chargeoff_rate
    FROM read_parquet('{PARQUET}')
    WHERE projectstate = 'WI'
      AND projectcounty IS NOT NULL
    GROUP BY projectcounty
    ORDER BY n_loans DESC, projectcounty
""").fetchall()

write_csv(
    [list(r) for r in county_rows],
    ["county", "n_loans", "n_resolved", "resolved_chargeoff_rate"],
    os.path.join(HERE, "wi_by_county.csv"),
)

# ---------------------------------------------------------------------------
# 5. wi_acquisitions.csv
#    FY2018+ WI businessage='Change of Ownership':
#    n, share_of_wi_fy2018plus, n_resolved, resolved_chargeoff_rate
#    One summary row + by-fy breakdown; flag provisional/censored.
# ---------------------------------------------------------------------------

# WI FY2018+ total loan count (all businessage)
wi_fy2018_total = con.execute(f"""
    SELECT count(*)
    FROM read_parquet('{PARQUET}')
    WHERE projectstate = 'WI'
      AND fy >= 2018
      AND event IN ('CHGOFF', 'PIF', 'CENSORED')
      AND t_months IS NOT NULL AND t_months >= 0
""").fetchone()[0]

# WI acquisition (Change of Ownership) FY2018+ risk set
wi_acq_df = con.execute(f"""
    SELECT
        fy,
        event,
        CAST(round(t_months) AS INTEGER) AS month
    FROM read_parquet('{PARQUET}')
    WHERE projectstate = 'WI'
      AND businessage = 'Change of Ownership'
      AND fy >= 2018
      AND event IN ('CHGOFF', 'PIF', 'CENSORED')
      AND t_months IS NOT NULL AND t_months >= 0
""").df()

n_acq = len(wi_acq_df)
n_acq_resolved = int((wi_acq_df["event"].isin(["PIF", "CHGOFF"])).sum())
n_acq_censored = int((wi_acq_df["event"] == "CENSORED").sum())
n_acq_chgoff = int((wi_acq_df["event"] == "CHGOFF").sum())
n_acq_pif = int((wi_acq_df["event"] == "PIF").sum())

share_of_wi_fy2018plus = round(n_acq / wi_fy2018_total, 6) if wi_fy2018_total > 0 else float("nan")
res_rate_acq = round(n_acq_chgoff / (n_acq_chgoff + n_acq_pif), 6) if (n_acq_chgoff + n_acq_pif) > 0 else float("nan")
censored_share = round(n_acq_censored / n_acq, 6) if n_acq > 0 else float("nan")

cif_acq, _ = cif_chargeoff(wi_acq_df)
cif_3yr = round(at(cif_acq, 36), 6)

# By-FY breakdown for acquisition cohort
fy_acq_list = sorted(wi_acq_df["fy"].unique().tolist())
acq_rows = []

# Summary row first
acq_rows.append([
    "ALL",
    n_acq,
    share_of_wi_fy2018plus,
    n_acq_resolved,
    res_rate_acq,
    censored_share,
    cif_3yr,
    "PROVISIONAL: FY2018+ cohort heavily right-censored",
])

for fy_val in fy_acq_list:
    sub_fy = wi_acq_df[wi_acq_df["fy"] == fy_val].copy()
    n_fy = len(sub_fy)
    n_res_fy = int((sub_fy["event"].isin(["PIF", "CHGOFF"])).sum())
    n_cen_fy = int((sub_fy["event"] == "CENSORED").sum())
    n_co_fy = int((sub_fy["event"] == "CHGOFF").sum())
    n_pif_fy = int((sub_fy["event"] == "PIF").sum())
    res_rate_fy = round(n_co_fy / (n_co_fy + n_pif_fy), 6) if (n_co_fy + n_pif_fy) > 0 else float("nan")
    cen_share_fy = round(n_cen_fy / n_fy, 6) if n_fy > 0 else float("nan")
    cif_fy, _ = cif_chargeoff(sub_fy)
    cif3_fy = round(at(cif_fy, 36), 6)
    note = "PROVISIONAL: right-censored" if cen_share_fy > 0.3 else ""
    acq_rows.append([
        str(fy_val),
        n_fy,
        round(n_fy / wi_fy2018_total, 6) if wi_fy2018_total > 0 else float("nan"),
        n_res_fy,
        res_rate_fy,
        cen_share_fy,
        cif3_fy,
        note,
    ])

write_csv(
    acq_rows,
    ["fy_group", "n", "share_of_wi_fy2018plus", "n_resolved",
     "resolved_chargeoff_rate", "censored_share", "cif_chgoff_3yr", "note"],
    os.path.join(HERE, "wi_acquisitions.csv"),
)

# ---------------------------------------------------------------------------
# Console summary
# ---------------------------------------------------------------------------

print("\n=== Wisconsin SBA 7(a) Deep-Dive Summary ===")
print(f"Total WI loans (all years/events): see wi_overview_by_fy.csv")

# Overall WI resolved rate
wi_total = con.execute(f"""
    SELECT
        count(*) AS n_all,
        sum(CASE WHEN event IN ('PIF','CHGOFF') THEN 1 ELSE 0 END) AS n_resolved,
        sum(CASE WHEN event = 'CHGOFF' THEN 1 ELSE 0 END) AS n_chgoff
    FROM read_parquet('{PARQUET}')
    WHERE projectstate = 'WI'
""").fetchone()
n_all_wi, n_res_wi, n_co_wi = wi_total
print(f"\nWI overall (all FY, all events):")
print(f"  n_all={n_all_wi:,}  n_resolved={n_res_wi:,}  n_chgoff={n_co_wi:,}  "
      f"resolved_rate={n_co_wi/n_res_wi:.1%}")

print(f"\nWI FY2000-2015 (AJ estimator): 10yr CIF = ~8.1% (geography/state_base_rates.csv)")
print(f"National all-7(a) 10yr CIF: ~12.7%  |  canonical overall resolved rate: 14.4%")

print(f"\nTop 3 sectors by loan count (WI FY2000-2015):")
for r in sorted(sector_rows, key=lambda x: -x[2])[:3]:
    print(f"  naics2={r[0]}  {r[1]:22}  n={r[2]:>6,}  cif_10yr={r[5]:.1%}")

print(f"\nTop 3 lenders by WI loan count:")
for r in list(lender_rows)[:3]:
    print(f"  {r[0][:42]:42}  n={r[1]:>6,}  resolved_rate={r[3]:.1%}")

print(f"\nWI acquisition cohort (FY2018+, Change of Ownership):")
print(f"  n={n_acq:,}  share_of_FY2018+={share_of_wi_fy2018plus:.1%}  "
      f"resolved_rate={res_rate_acq:.1%}  censored_share={censored_share:.1%}  "
      f"3yr_CIF={cif_3yr:.1%}")
print(f"  NOTE: FY2018+ cohort is heavily right-censored; rates are PROVISIONAL.")

print(f"\nTop 5 counties by WI loan count:")
for r in list(county_rows)[:5]:
    print(f"  {(r[0] or 'NULL'):20}  n={r[1]:>5,}  resolved_rate={r[3]:.1%}")
