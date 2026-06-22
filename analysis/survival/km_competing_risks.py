#!/usr/bin/env python3
"""
ANALYSIS (Phase 1): SBA 7(a) loan survival — Kaplan-Meier + competing-risks incidence.

Supersedes the point-in-time charge-off rates (analysis/chargeoff-by-naics) by using the
TRUE event dates and treating still-open loans as right-censored instead of dropping them.

Hypothesis (before running):
  (a) The charge-off cumulative incidence accumulates mostly in loan-years ~2-6 and plateaus
      by ~year 8 (term loans season then de-risk).
  (b) For MATURE cohorts (FY2000-2015), the censoring-correct lifetime charge-off incidence is
      close to the resolved-only point estimate (14.4%) -> validates the earlier method.
  (c) The sector ordering (Health Care low, Retail/Real Estate high) survives the
      censoring-correct treatment.

Disconfirming result:
  CIF climbs ~linearly with no plateau (loans never de-risk); OR mature-cohort CIF diverges
  sharply from the resolved-only 14.4% (the earlier estimator was biased); OR the sector
  ordering scrambles under censoring correction.

Method (see docs/METHODS.md):
  Risk set = events PIF/CHGOFF + CENSORED (drop never/partly funded). Duration = t_months
  rounded to integer months (>=0). Competing risks: CHGOFF vs PIF.
  Nonparametric cause-specific cumulative incidence (Aalen-Johansen), computed deterministically
  in numpy:
     n(m)=#{t>=m};  h(m)=(d_chg+d_pif)/n;  S(m)=Prod(1-h);  CIF_chg(m)=Sum S(m-1)*d_chg/n.
  Cross-checked against lifelines.AalenJohansenFitter on one sector.
All outputs regenerated from parquet; deterministic; no hand-edited numbers.
"""
import os
import duckdb
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
from paths import parquet_dir
PARQUET = os.path.join(parquet_dir(), "sba_7a.parquet")

SECTOR2 = {
    "11": "Agriculture", "21": "Mining/Oil&Gas", "22": "Utilities", "23": "Construction",
    "31": "Manufacturing", "32": "Manufacturing", "33": "Manufacturing", "42": "Wholesale",
    "44": "Retail", "45": "Retail", "48": "Transportation", "49": "Transportation",
    "51": "Information", "52": "Finance & Insurance", "53": "Real Estate",
    "54": "Professional/Sci/Tech", "55": "Mgmt of Companies", "56": "Admin/Support",
    "61": "Educational Svcs", "62": "Health Care", "71": "Arts/Rec", "72": "Accommodation & Food",
    "81": "Other Services", "92": "Public Admin",
}
HORIZONS = [12, 36, 60, 84, 120]  # months


def load(where):
    con = duckdb.connect()
    df = con.execute(f"""
        SELECT event,
               CAST(round(t_months) AS INTEGER) AS month,
               fy, naics2
        FROM read_parquet('{PARQUET}')
        WHERE event IN ('CHGOFF','PIF','CENSORED') AND t_months IS NOT NULL AND t_months >= 0
          AND {where}
    """).df()
    return df


def cif_chargeoff(df):
    """Return (cif_array indexed by month, S_array). Deterministic Aalen-Johansen for CHGOFF."""
    if len(df) == 0:
        return np.array([]), np.array([])
    m = df["month"].to_numpy()
    maxm = int(m.max())
    d_chg = np.bincount(m, weights=(df["event"] == "CHGOFF"), minlength=maxm + 1)
    d_pif = np.bincount(m, weights=(df["event"] == "PIF"), minlength=maxm + 1)
    exits = np.bincount(m, minlength=maxm + 1).astype(float)  # everyone leaves at their own t
    n_at_risk = len(df) - np.concatenate([[0.0], np.cumsum(exits)[:-1]])
    with np.errstate(divide="ignore", invalid="ignore"):
        h_all = np.where(n_at_risk > 0, (d_chg + d_pif) / n_at_risk, 0.0)
        S = np.cumprod(1.0 - h_all)
        S_prev = np.concatenate([[1.0], S[:-1]])
        inc = np.where(n_at_risk > 0, S_prev * (d_chg / n_at_risk), 0.0)
    return np.cumsum(inc), S


def at(cif, month):
    if len(cif) == 0:
        return float("nan")
    return float(cif[min(month, len(cif) - 1)])


def write_csv(rows, header, path):
    import csv
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"  wrote {os.path.basename(path)}")


# ---------- 1. time-to-event summary (full 7a) ----------
con = duckdb.connect()
tte = con.execute(f"""
  SELECT event, count(*) n,
         round(quantile_cont(t_months,0.25),1) p25,
         round(median(t_months),1) p50,
         round(quantile_cont(t_months,0.75),1) p75
  FROM read_parquet('{PARQUET}')
  WHERE event IN ('CHGOFF','PIF') AND t_months IS NOT NULL AND t_months>=0
  GROUP BY event ORDER BY event
""").fetchall()
write_csv([list(r) for r in tte], ["event", "n", "p25_months", "median_months", "p75_months"],
          os.path.join(HERE, "time_to_event_summary.csv"))

# ---------- 2. charge-off CIF by approval-cohort group (censoring-correct vintage view) ----------
cohort_rows = []
for lo, hi, lbl in [(1991, 1999, "1991-99"), (2000, 2004, "2000-04"), (2005, 2009, "2005-09(GFC)"),
                    (2010, 2014, "2010-14"), (2015, 2019, "2015-19"), (2020, 2026, "2020-26")]:
    d = load(f"fy BETWEEN {lo} AND {hi}")
    cif, _ = cif_chargeoff(d)
    cohort_rows.append([lbl, len(d), round(at(cif, 60), 4), round(at(cif, 120), 4), round(at(cif, len(cif)-1 if len(cif) else 0), 4)])
write_csv(cohort_rows, ["cohort", "n_atrisk", "cif_chgoff_5yr", "cif_chgoff_10yr", "cif_chgoff_final"],
          os.path.join(HERE, "cif_chargeoff_by_cohort.csv"))

# ---------- 3. charge-off CIF by 2-digit NAICS (mature cohort FY2000-2015) ----------
naics_rows = []
for s in sorted(SECTOR2):
    d = load(f"fy BETWEEN 2000 AND 2015 AND naics2 = '{s}'")
    if len(d) < 100:
        continue
    cif, _ = cif_chargeoff(d)
    naics_rows.append([s, SECTOR2[s], len(d), round(at(cif, 60), 4), round(at(cif, 120), 4)])
naics_rows.sort(key=lambda r: -r[4])  # by 10yr CIF desc
write_csv(naics_rows, ["naics2", "sector", "n_atrisk", "cif_chgoff_5yr", "cif_chgoff_10yr"],
          os.path.join(HERE, "cif_chargeoff_by_naics2.csv"))

# ---------- 4. figure: charge-off CIF curves for selected sectors (FY2000-2015) ----------
plt.figure(figsize=(8, 5))
for s, color in [("62", "tab:green"), ("54", "tab:blue"), ("72", "tab:orange"),
                 ("44", "tab:red"), ("53", "tab:purple")]:
    d = load(f"fy BETWEEN 2000 AND 2015 AND naics2 = '{s}'")
    cif, _ = cif_chargeoff(d)
    horizon = min(120, len(cif) - 1)
    plt.plot(np.arange(horizon + 1) / 12.0, cif[:horizon + 1] * 100, label=f"{s} {SECTOR2[s]}", color=color)
plt.xlabel("Years since approval"); plt.ylabel("Cumulative charge-off incidence (%)")
plt.title("SBA 7(a) charge-off cumulative incidence by sector (FY2000-2015 approvals)")
plt.legend(); plt.grid(alpha=0.3); plt.tight_layout()
plt.savefig(os.path.join(HERE, "cif_chargeoff_by_sector.png"), dpi=120)
print("  wrote cif_chargeoff_by_sector.png")

# ---------- validation: manual CIF vs lifelines Aalen-Johansen (sector 62) ----------
d = load("fy BETWEEN 2000 AND 2015 AND naics2 = '62'")
cif_manual, _ = cif_chargeoff(d)
manual_final = at(cif_manual, len(cif_manual) - 1)
try:
    from lifelines import AalenJohansenFitter
    code = d["event"].map({"CENSORED": 0, "CHGOFF": 1, "PIF": 2}).to_numpy()
    ajf = AalenJohansenFitter(calculate_variance=False, seed=42)
    ajf.fit(d["month"].to_numpy().astype(float), code, event_of_interest=1)
    ll_final = float(ajf.cumulative_density_.iloc[-1, 0])
    print(f"\nVALIDATION sector 62: manual CIF final={manual_final:.4f}  lifelines AJ final={ll_final:.4f}  "
          f"diff={abs(manual_final-ll_final):.4f}")
except Exception as e:
    print(f"\nVALIDATION skipped (lifelines): {e}")

# ---------- console summary ----------
print("\nTime to event (months):")
for ev, n, p25, p50, p75 in tte:
    print(f"  {ev:7} n={n:>10,}  p25={p25}  median={p50}  p75={p75}")
print("\nCharge-off CIF by cohort (censoring-correct):")
for lbl, n, c5, c10, cf in cohort_rows:
    print(f"  {lbl:12} n={n:>9,}  5yr={c5:.1%}  10yr={c10:.1%}")
print("\nCharge-off CIF by sector (FY2000-2015), top & bottom by 10yr:")
for r in naics_rows[:4] + naics_rows[-4:]:
    print(f"  {r[0]} {r[1]:22} 5yr={r[3]:.1%}  10yr={r[4]:.1%}  n={r[2]:,}")
