#!/usr/bin/env python3
"""
ANALYSIS: SBA 7(a) acquisition loans — survival vs other use-of-proceeds groups (FY2018+).

Hypothesis (before running):
  Acquisitions of going concerns (businessage='Change of Ownership') charge off LESS than
  startups/new businesses and comparably-or-less than existing firms — because buyers of
  operating businesses acquire a proven revenue stream, unlike startups launching cold.

Disconfirming result:
  Acquisition CIF >= startup/new CIF at 3yr (acquisitions are not safer than startups), OR
  differences are within the noise given the heavy right-censoring of FY2018+ cohorts
  (most acquisition loans have not yet had time to charge off even if they will).

Method:
  Restrict to fy>=2018 (businessage='Change of Ownership' exists ONLY in FY2018+; pre-2018
  businessage encodes firm-age buckets, NOT use-of-proceeds). Define 3 groups:
    acquisition  = 'Change of Ownership'
    existing     = 'Existing or more than 2 years old'
    startup_new  = 'Startup, Loan Funds will Open Business' OR 'New Business or 2 years or less'
  Risk set: event IN ('PIF','CHGOFF','CENSORED') AND t_months>=0. Duration = int(round(t_months)).
  Competing risks: CHGOFF vs PIF. Nonparametric cause-specific cumulative incidence
  (Aalen-Johansen), computed deterministically in numpy (identical to analysis/survival/
  km_competing_risks.py):
    n(m) = #{t>=m}; h(m) = (d_chg+d_pif)/n; S(m) = cumprod(1-h);
    CIF_chg(m) = cumsum(S(m-1) * d_chg/n).
  All outputs regenerated from parquet; deterministic; byte-for-byte reproducible.
"""
import os
import csv
import duckdb
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
from paths import parquet_dir
PARQUET = os.path.join(parquet_dir(), "sba_7a.parquet")

# businessage values for each group (FY2018+ only)
GROUP_DEFS = {
    "acquisition": ["Change of Ownership"],
    "existing":    ["Existing or more than 2 years old"],
    "startup_new": ["Startup, Loan Funds will Open Business",
                    "New Business or 2 years or less"],
}

HORIZONS_MONTHS = {"1yr": 12, "3yr": 36, "5yr": 60}


def load_group(ba_values):
    """Load risk-set rows for the given businessage values (FY2018+)."""
    con = duckdb.connect()
    placeholders = ", ".join(f"'{v}'" for v in ba_values)
    df = con.execute(f"""
        SELECT event,
               CAST(round(t_months) AS INTEGER) AS month,
               fy
        FROM read_parquet('{PARQUET}')
        WHERE event IN ('CHGOFF','PIF','CENSORED')
          AND t_months IS NOT NULL AND t_months >= 0
          AND fy >= 2018
          AND businessage IN ({placeholders})
    """).df()
    return df


def cif_chargeoff(df):
    """Deterministic Aalen-Johansen CIF for CHGOFF (competing risk vs PIF).

    Copied exactly from analysis/survival/km_competing_risks.py:
      n_at_risk via cumulative exits; S=cumprod(1-h); CIF=cumsum(S_prev*d_chg/n).
    Returns (cif_array, S_array) indexed by month.
    """
    if len(df) == 0:
        return np.array([]), np.array([])
    m = df["month"].to_numpy()
    maxm = int(m.max())
    d_chg = np.bincount(m, weights=(df["event"] == "CHGOFF"), minlength=maxm + 1)
    d_pif = np.bincount(m, weights=(df["event"] == "PIF"), minlength=maxm + 1)
    exits = np.bincount(m, minlength=maxm + 1).astype(float)
    n_at_risk = len(df) - np.concatenate([[0.0], np.cumsum(exits)[:-1]])
    with np.errstate(divide="ignore", invalid="ignore"):
        h_all = np.where(n_at_risk > 0, (d_chg + d_pif) / n_at_risk, 0.0)
        S = np.cumprod(1.0 - h_all)
        S_prev = np.concatenate([[1.0], S[:-1]])
        inc = np.where(n_at_risk > 0, S_prev * (d_chg / n_at_risk), 0.0)
    return np.cumsum(inc), S


def at(cif, month):
    """Read CIF at given month, clamped to last observed."""
    if len(cif) == 0:
        return float("nan")
    return float(cif[min(month, len(cif) - 1)])


def write_csv(rows, header, path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"  wrote {os.path.basename(path)}")


# ---------- 1. acquisition_vs_other_cif.csv ----------
group_rows = []
for group in ["acquisition", "existing", "startup_new"]:
    df = load_group(GROUP_DEFS[group])
    n_atrisk = len(df)
    n_resolved = int((df["event"].isin(["PIF", "CHGOFF"])).sum())
    n_censored = int((df["event"] == "CENSORED").sum())
    censored_share = round(n_censored / n_atrisk, 4) if n_atrisk > 0 else float("nan")
    cif, _ = cif_chargeoff(df)
    row = [
        group,
        n_atrisk,
        n_resolved,
        censored_share,
        round(at(cif, 12), 4),
        round(at(cif, 36), 4),
        round(at(cif, 60), 4),
    ]
    group_rows.append(row)

write_csv(
    group_rows,
    ["group", "n_atrisk", "n_resolved", "censored_share",
     "cif_chgoff_1yr", "cif_chgoff_3yr", "cif_chgoff_5yr"],
    os.path.join(HERE, "acquisition_vs_other_cif.csv"),
)

# ---------- 2. by_cohort_year.csv — acquisition group only, by FY ----------
cohort_rows = []
# determine FY range for acquisition group
con = duckdb.connect()
fy_list = con.execute(f"""
    SELECT DISTINCT fy FROM read_parquet('{PARQUET}')
    WHERE businessage = 'Change of Ownership'
      AND event IN ('CHGOFF','PIF','CENSORED')
      AND t_months IS NOT NULL AND t_months >= 0
      AND fy >= 2018
    ORDER BY fy
""").fetchall()
fy_list = [r[0] for r in fy_list]

for fy in fy_list:
    con2 = duckdb.connect()
    df_fy = con2.execute(f"""
        SELECT event,
               CAST(round(t_months) AS INTEGER) AS month
        FROM read_parquet('{PARQUET}')
        WHERE event IN ('CHGOFF','PIF','CENSORED')
          AND t_months IS NOT NULL AND t_months >= 0
          AND fy = {fy}
          AND businessage = 'Change of Ownership'
    """).df()
    n_atrisk = len(df_fy)
    n_resolved = int((df_fy["event"].isin(["PIF", "CHGOFF"])).sum())
    n_censored = int((df_fy["event"] == "CENSORED").sum())
    censored_share = round(n_censored / n_atrisk, 4) if n_atrisk > 0 else float("nan")
    cif_fy, _ = cif_chargeoff(df_fy)
    cohort_rows.append([
        fy,
        n_atrisk,
        n_resolved,
        censored_share,
        round(at(cif_fy, 36), 4),
    ])

write_csv(
    cohort_rows,
    ["fy", "n_atrisk", "n_resolved", "censored_share", "cif_chgoff_3yr"],
    os.path.join(HERE, "by_cohort_year.csv"),
)

# ---------- console summary ----------
print("\nAcquisition vs other groups (FY2018+, Aalen-Johansen CIF):")
for r in group_rows:
    print(f"  {r[0]:14} n={r[1]:>8,}  censored={r[3]:.1%}"
          f"  1yr={r[4]:.1%}  3yr={r[5]:.1%}  5yr={r[6]:.1%}")

print("\nAcquisition by cohort year:")
for r in cohort_rows:
    print(f"  FY{r[0]} n={r[1]:>7,}  censored={r[3]:.1%}  3yr={r[4]:.1%}")
