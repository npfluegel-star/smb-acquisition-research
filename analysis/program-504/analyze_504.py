#!/usr/bin/env python3
"""
ANALYSIS: SBA 504 program vs 7(a) — charge-off rate and survival (Aalen-Johansen CIF),
by sector and vintage, contrasted side-by-side.

Hypothesis (before running):
  504 loans are real-estate-collateralized, longer-term, and structured with a CDC second lien —
  so they should exhibit LOWER overall charge-off rates than 7(a) (stronger collateral backing
  and stricter eligible-project screening). However, because 504 is heavily concentrated in
  owner-occupied commercial real estate, its 2005–2009 GFC cohort should be AMPLIFIED at least
  as much as 7(a) — commercial real estate values collapsed alongside residential, and the
  longer term means loans were still outstanding at the trough.

Disconfirming result:
  504 charge-off rate is NOT lower than 7(a) overall (i.e., stronger collateral does not
  translate into fewer charge-offs in the SBA data); OR the 2005–2009 GFC-cohort CIF for 504
  is LESS than 7(a) (504 is more resilient to the GFC than expected); OR sector ordering
  scrambles between programs.

Data note:
  The 504 parquet was built by analysis/_ingest/to_parquet.py using status-norm text matching
  'CHGOFF' and 'PIF' — but the 504 raw data uses 'CHARGED-OFF', 'PREPAIDINFULL', and
  'PAIDINFULL' instead. As a result, the parquet's 'event' column incorrectly labels all
  504 rows as CENSORED or DROP. This script re-derives corrected event and t_months from
  status_norm, chargeoff_date, and paidinfull_date directly.

  504 status mapping applied here:
    CHARGED-OFF           -> CHGOFF (t = chargeoff_date)
    PREPAIDINFULL         -> PIF    (t = paidinfull_date)
    PAIDINFULL            -> PIF    (t = paidinfull_date)
    PAIDINFULL(LIQ)       -> PIF    (t = paidinfull_date)  [liquidation payoff = resolved PIF]
    CANCELED / NOTFUNDED  -> DROP   (excluded from risk set)
    everything else       -> CENSORED (t = asof_date)

Method (see docs/METHODS.md):
  Risk set: event in {CHGOFF, PIF, CENSORED}, t_months >= 0.
  Competing risks: CHGOFF vs PIF.
  Nonparametric cause-specific cumulative incidence (Aalen-Johansen):
    n(m) = #{t>=m}; h(m) = (d_chg+d_pif)/n(m); S(m) = cumprod(1-h(m));
    CIF_chg(m) = cumsum(S(m-1) * d_chg(m)/n(m)).
  Identical implementation to analysis/survival/km_competing_risks.py.
  Primary cohort: FY2000-2015 (resolved + matured; limits right-censoring).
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
from cohort import RESOLVED, PRIMARY_FY, VALID_NAICS2

PARQUET_504 = os.path.join(parquet_dir(), "sba_504.parquet")
PARQUET_7A = os.path.join(parquet_dir(), "sba_7a.parquet")

# 504 uses different status_norm values than 7(a) — re-derive event labels here.
# PAIDINFULL(LIQ) = paid in full via SBA-supervised liquidation; treated as PIF.
CHGOFF_STATUSES_504 = ("'CHARGED-OFF'",)
PIF_STATUSES_504 = ("'PREPAIDINFULL'", "'PAIDINFULL'", "'PAIDINFULL(LIQ)'")
DROP_STATUSES_504 = ("'CANCELED'", "'NOTFUNDED'")

# Cohort bands for vintage analysis (matches km_competing_risks.py)
COHORT_BANDS = [
    (1991, 1999, "1991-99"),
    (2000, 2004, "2000-04"),
    (2005, 2009, "2005-09(GFC)"),
    (2010, 2014, "2010-14"),
    (2015, 2019, "2015-19"),
]


# ---------------------------------------------------------------------------
# Core helpers
# ---------------------------------------------------------------------------

def cif_chargeoff(df):
    """Deterministic Aalen-Johansen CIF for CHGOFF (competing risk vs PIF).

    Identical to analysis/survival/km_competing_risks.py:
      n(m)=#{t>=m}; h(m)=(d_chg+d_pif)/n; S=cumprod(1-h); CIF=cumsum(S_prev*d_chg/n).
    Returns (cif_array, S_array) indexed by integer month 0..maxm.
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
    """Read CIF at given month (integer), clamped to last observed."""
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
# Loaders
# ---------------------------------------------------------------------------

def load_504(extra_where="1=1"):
    """Load 504 risk set with corrected event/t_months derived from status_norm + dates."""
    chgoff_in = ", ".join(CHGOFF_STATUSES_504)
    pif_in = ", ".join(PIF_STATUSES_504)
    drop_in = ", ".join(DROP_STATUSES_504)
    con = duckdb.connect()
    df = con.execute(f"""
        SELECT
            CASE WHEN status_norm IN ({chgoff_in}) THEN 'CHGOFF'
                 WHEN status_norm IN ({pif_in})    THEN 'PIF'
                 WHEN status_norm IN ({drop_in})   THEN 'DROP'
                 ELSE 'CENSORED' END                                      AS event,
            CAST(round(
                date_diff('day', approval_date,
                    CASE WHEN status_norm IN ({chgoff_in}) THEN chargeoff_date
                         WHEN status_norm IN ({pif_in})    THEN paidinfull_date
                         ELSE asof_date END
                ) / 30.4375
            ) AS INTEGER)                                                 AS month,
            fy,
            naics2
        FROM read_parquet('{PARQUET_504}')
        WHERE approval_date IS NOT NULL
          AND {extra_where}
          AND status_norm NOT IN ({drop_in})
          AND date_diff('day', approval_date,
                CASE WHEN status_norm IN ({chgoff_in}) THEN chargeoff_date
                     WHEN status_norm IN ({pif_in})    THEN paidinfull_date
                     ELSE asof_date END
              ) >= 0
    """).df()
    return df


def load_7a(extra_where="1=1"):
    """Load 7(a) risk set (uses parquet event column directly — correctly mapped)."""
    con = duckdb.connect()
    df = con.execute(f"""
        SELECT event,
               CAST(round(t_months) AS INTEGER) AS month,
               fy, naics2
        FROM read_parquet('{PARQUET_7A}')
        WHERE event IN ('CHGOFF','PIF','CENSORED')
          AND t_months IS NOT NULL AND t_months >= 0
          AND {extra_where}
    """).df()
    return df


def resolved_chgoff_rate_504(extra_where="1=1"):
    """Compute resolved (CHGOFF+PIF only) charge-off rate for 504, corrected."""
    chgoff_in = ", ".join(CHGOFF_STATUSES_504)
    pif_in = ", ".join(PIF_STATUSES_504)
    con = duckdb.connect()
    row = con.execute(f"""
        SELECT
            count(*) AS n,
            sum(CASE WHEN status_norm IN ({chgoff_in}) THEN 1 ELSE 0 END) AS n_chgoff
        FROM read_parquet('{PARQUET_504}')
        WHERE status_norm IN ({chgoff_in}, {pif_in})
          AND {extra_where}
    """).fetchone()
    n, n_chgoff = row
    return n, n_chgoff, (n_chgoff / n) if n > 0 else float("nan")


def resolved_chgoff_rate_7a(extra_where="1=1"):
    """Compute resolved (CHGOFF+PIF only) charge-off rate for 7(a)."""
    con = duckdb.connect()
    row = con.execute(f"""
        SELECT count(*) AS n,
               sum(CASE WHEN event='CHGOFF' THEN 1 ELSE 0 END) AS n_chgoff
        FROM read_parquet('{PARQUET_7A}')
        WHERE event IN ('CHGOFF','PIF')
          AND {extra_where}
    """).fetchone()
    n, n_chgoff = row
    return n, n_chgoff, (n_chgoff / n) if n > 0 else float("nan")


# ---------------------------------------------------------------------------
# A.  cif_504_vs_7a.csv
# ---------------------------------------------------------------------------

# Primary cohort filter: FY2000-2015
PRIMARY = "fy BETWEEN 2000 AND 2015"

cif_rows = []

# --- Overall (FY2000-2015 resolved + risk set) ---
for prog, load_fn, rate_fn in [
    ("504", load_504, resolved_chgoff_rate_504),
    ("7a",  load_7a,  resolved_chgoff_rate_7a),
]:
    n_res, _, rate = rate_fn(PRIMARY)
    df = load_fn(PRIMARY)
    n_risk = len(df)
    cif, _ = cif_chargeoff(df)
    cif_rows.append([
        prog, "overall", n_risk,
        round(rate, 4),
        round(at(cif, 60), 4),
        round(at(cif, 120), 4),
    ])

# --- By cohort band ---
for lo, hi, lbl in COHORT_BANDS:
    band = f"fy BETWEEN {lo} AND {hi}"
    for prog, load_fn, rate_fn in [
        ("504", load_504, resolved_chgoff_rate_504),
        ("7a",  load_7a,  resolved_chgoff_rate_7a),
    ]:
        n_res, _, rate = rate_fn(band)
        df = load_fn(band)
        n_risk = len(df)
        cif, _ = cif_chargeoff(df)
        cif_rows.append([
            prog, lbl, n_risk,
            round(rate, 4),
            round(at(cif, 60), 4),
            round(at(cif, 120), 4),
        ])

write_csv(
    cif_rows,
    ["program", "cut", "n_atrisk", "resolved_chargeoff_rate", "cif_5yr", "cif_10yr"],
    os.path.join(HERE, "cif_504_vs_7a.csv"),
)

# ---------------------------------------------------------------------------
# B.  sector_504_vs_7a.csv
# ---------------------------------------------------------------------------

# Valid 2-digit NAICS set — reuse VALID_NAICS2 from cohort.py
VALID_NAICS_WHERE = f"{PRIMARY} AND {VALID_NAICS2}"

# Collect all valid naics2 values present in either program
con_naics = duckdb.connect()
naics2_504_set = set(
    r[0] for r in con_naics.execute(f"""
        SELECT DISTINCT naics2 FROM read_parquet('{PARQUET_504}')
        WHERE {VALID_NAICS_WHERE}
    """).fetchall()
)
naics2_7a_set = set(
    r[0] for r in con_naics.execute(f"""
        SELECT DISTINCT naics2 FROM read_parquet('{PARQUET_7A}')
        WHERE event IN ('CHGOFF','PIF') AND {VALID_NAICS_WHERE}
    """).fetchall()
)
all_naics2 = sorted(naics2_504_set | naics2_7a_set)

sector_rows = []
for naics2 in all_naics2:
    # 504: resolved count + rate
    chgoff_in = ", ".join(CHGOFF_STATUSES_504)
    pif_in = ", ".join(PIF_STATUSES_504)
    r504 = con_naics.execute(f"""
        SELECT count(*) AS n,
               sum(CASE WHEN status_norm IN ({chgoff_in}) THEN 1 ELSE 0 END) AS n_chgoff
        FROM read_parquet('{PARQUET_504}')
        WHERE status_norm IN ({chgoff_in}, {pif_in})
          AND {PRIMARY} AND naics2 = '{naics2}'
          AND {VALID_NAICS2}
    """).fetchone()
    n504, nco504 = r504
    rate504 = round(nco504 / n504, 4) if n504 >= 30 else float("nan")

    # 7(a): resolved count + rate
    r7a = con_naics.execute(f"""
        SELECT count(*) AS n,
               sum(CASE WHEN event='CHGOFF' THEN 1 ELSE 0 END) AS n_chgoff
        FROM read_parquet('{PARQUET_7A}')
        WHERE event IN ('CHGOFF','PIF')
          AND {PRIMARY} AND naics2 = '{naics2}'
          AND {VALID_NAICS2}
    """).fetchone()
    n7a, nco7a = r7a
    rate7a = round(nco7a / n7a, 4) if n7a >= 30 else float("nan")

    # Only include if at least one program has >=30 resolved loans
    if n504 < 30 and n7a < 30:
        continue

    sector_rows.append([
        naics2, int(n504), rate504, int(n7a), rate7a,
    ])

# Sort by naics2 (already numeric string order from sorted())
sector_rows.sort(key=lambda r: r[0])

write_csv(
    sector_rows,
    ["naics2", "n_504", "chgoff_rate_504", "n_7a", "chgoff_rate_7a"],
    os.path.join(HERE, "sector_504_vs_7a.csv"),
)

# ---------------------------------------------------------------------------
# C.  model_summary.txt
# ---------------------------------------------------------------------------

# Pull values from cif_rows for summary
def lookup_cif(prog, cut):
    for r in cif_rows:
        if r[0] == prog and r[1] == cut:
            return r  # [prog, cut, n_atrisk, rate, cif_5yr, cif_10yr]
    return [prog, cut, 0, float("nan"), float("nan"), float("nan")]

overall_504 = lookup_cif("504", "overall")
overall_7a  = lookup_cif("7a",  "overall")
gfc_504     = lookup_cif("504", "2005-09(GFC)")
gfc_7a      = lookup_cif("7a",  "2005-09(GFC)")

# Top sectors by absolute difference in charge-off rate (sufficient data in both)
sector_diff = [
    (r[0], r[2], r[4], abs(r[2] - r[4]) if not (np.isnan(r[2]) or np.isnan(r[4])) else float("nan"))
    for r in sector_rows
    if r[1] >= 100 and r[3] >= 100  # require >=100 resolved in each
]
sector_diff_valid = [s for s in sector_diff if not np.isnan(s[3])]
sector_diff_sorted = sorted(sector_diff_valid, key=lambda x: -x[3])

summary_lines = [
    "SBA 504 vs 7(a) — Model Summary",
    "=" * 50,
    "",
    "OVERALL CHARGE-OFF (FY2000-2015 resolved loans)",
    f"  504:  n_resolved={overall_504[2]:>8,}  charge-off rate={overall_504[3]:.1%}  "
    f"CIF 5yr={overall_504[4]:.1%}  CIF 10yr={overall_504[5]:.1%}",
    f"  7(a): n_resolved={overall_7a[2]:>8,}  charge-off rate={overall_7a[3]:.1%}  "
    f"CIF 5yr={overall_7a[4]:.1%}  CIF 10yr={overall_7a[5]:.1%}",
    f"  -> 504 rate {'LOWER' if overall_504[3] < overall_7a[3] else 'NOT LOWER'} than 7(a) "
    f"by {abs(overall_504[3]-overall_7a[3]):.1%} pp",
    "",
    "GFC COHORT (FY2005-2009)",
    f"  504:  n={gfc_504[2]:>8,}  charge-off rate={gfc_504[3]:.1%}  "
    f"CIF 5yr={gfc_504[4]:.1%}  CIF 10yr={gfc_504[5]:.1%}",
    f"  7(a): n={gfc_7a[2]:>8,}  charge-off rate={gfc_7a[3]:.1%}  "
    f"CIF 5yr={gfc_7a[4]:.1%}  CIF 10yr={gfc_7a[5]:.1%}",
    f"  -> GFC amplification: 504 10yr CIF = {gfc_504[5]:.1%}  7(a) 10yr CIF = {gfc_7a[5]:.1%}",
    "",
    "SECTORS WITH LARGEST 504 vs 7(a) RATE DIFFERENCE",
    "  (naics2 | rate_504 | rate_7a | abs_diff)",
]
for naics2, r504, r7a, diff in sector_diff_sorted[:5]:
    summary_lines.append(f"  {naics2}:  504={r504:.1%}  7a={r7a:.1%}  diff={diff:.1%}")

summary_lines += [
    "",
    "FULL COHORT BAND COMPARISON",
]
for lo, hi, lbl in COHORT_BANDS:
    r504 = lookup_cif("504", lbl)
    r7a  = lookup_cif("7a",  lbl)
    summary_lines.append(
        f"  {lbl:14}  504: n={r504[2]:>7,}  rate={r504[3]:.1%}  10yr={r504[5]:.1%}  |"
        f"  7a: n={r7a[2]:>8,}  rate={r7a[3]:.1%}  10yr={r7a[5]:.1%}"
    )

summary_path = os.path.join(HERE, "model_summary.txt")
with open(summary_path, "w") as f:
    f.write("\n".join(summary_lines) + "\n")
print(f"  wrote model_summary.txt")

# ---------------------------------------------------------------------------
# D.  README.md
# ---------------------------------------------------------------------------

readme_path = os.path.join(HERE, "README.md")
readme_text = f"""# SBA 504 vs 7(a) — Real-Estate-Secured Program Comparison

## Hypothesis

The SBA 504 program provides long-term, fixed-rate financing for owner-occupied commercial
real estate and equipment through Certified Development Companies (CDCs). The structure —
typically 50% bank first lien + 40% SBA-guaranteed CDC second lien + 10% borrower equity —
gives 504 loans stronger collateral than most 7(a) loans, which are often unsecured or lightly
secured working-capital or business-acquisition loans.

**Prior expectation:** 504 should exhibit LOWER overall charge-off rates than 7(a) because
the real-estate collateral provides a recovery backstop. However, because 504 is heavily
concentrated in commercial real estate, its 2005–2009 GFC cohort should be at least as
amplified as 7(a) — commercial real estate prices collapsed during the GFC and the longer
loan terms (typically 20 years) meant many 504 loans were still outstanding through the trough.

**Disconfirming signal:** If 504 charge-off rates are NOT lower than 7(a) overall, the
collateral backstop is less protective than the program structure implies — possibly because
the SBA's loss exposure is on the junior (second-lien) position, which absorbs losses first
after equity. Alternatively, if the 2005–2009 GFC cohort amplification for 504 is LESS than
7(a), the real-estate backing was more protective than expected during the downturn.

## Method

- **Data:** `data/parquet/sba_504.parquet` and `sba_7a.parquet` (via `analysis/_lib/paths.py`).
- **Event re-derivation (504 only):** The 504 raw data uses `CHARGED-OFF`, `PREPAIDINFULL`,
  and `PAIDINFULL` instead of the 7(a) `CHGOFF`/`PIF` codes. The ingest script therefore
  mapped all 504 rows to `CENSORED`. This script re-derives events from `status_norm` and
  the actual `chargeoff_date`/`paidinfull_date` columns.
- **Primary cohort:** FY2000–2015 (resolved and matured; limits right-censoring bias).
- **Risk set:** events `{{CHGOFF, PIF, CENSORED}}`, `t_months >= 0`. `CANCELED`/`NOTFUNDED`
  are excluded (never-funded = DROP).
- **CIF estimator:** Deterministic Aalen-Johansen (identical to `analysis/survival/
  km_competing_risks.py`): `CIF(m) = cumsum(S(m-1) * d_chg(m)/n(m))`.
- **Sector breakdown:** Valid 2-digit NAICS (`{VALID_NAICS2}`), FY2000–2015.
- **Cohort bands:** 1991-99, 2000-04, 2005-09 (GFC), 2010-14, 2015-19.

## Outputs

| File | Description |
|------|-------------|
| `cif_504_vs_7a.csv` | Program x cut (overall + cohort bands): n, resolved rate, CIF 5yr/10yr |
| `sector_504_vs_7a.csv` | Per 2-digit NAICS: n and resolved charge-off rate for each program |
| `model_summary.txt` | Headline numbers, GFC amplification, top sector differences |
| `summary.md` | Narrative findings + strongest objections |

## Caveats / Disconfirming Considerations

1. **Different borrower and use mix.** 504 is restricted to owner-occupied commercial real
   estate and equipment — not apples-to-apples with 7(a)'s broader use-of-proceeds universe
   (working capital, acquisitions, lines of credit).
2. **Smaller N.** 504 has ~120k total loans vs 7(a)'s ~1.9M; sector-level comparisons are
   noisier.
3. **Junior lien exposure.** SBA's guarantee covers the CDC *second* lien; losses land first
   on the SBA position after equity is exhausted but before the bank's first lien. This is a
   different loss structure than 7(a)'s direct guaranty.
4. **Right-censoring.** 504 loans have 20-year terms; many FY2010+ loans are still
   outstanding and censored — the 10yr CIF underestimates final lifetime charge-off for
   recent cohorts.
5. **Missing 7(a) fields.** 504 lacks `bankname`, `revolverstatus`, and `sba_guar_amt` —
   lender-fixed-effects and guarantee-amount analyses are not possible for 504.
"""
with open(readme_path, "w") as f:
    f.write(readme_text)
print("  wrote README.md")

# ---------------------------------------------------------------------------
# E.  summary.md
# ---------------------------------------------------------------------------

# Build sector diff table for summary
sector_diff_top = sector_diff_sorted[:3] if len(sector_diff_sorted) >= 3 else sector_diff_sorted

summary_md_path = os.path.join(HERE, "summary.md")
summary_md_text = f"""# 504 vs 7(a) — Findings Summary

## Headline Numbers (FY2000-2015 primary cohort)

| Program | N (risk set) | Resolved charge-off rate | CIF 5yr | CIF 10yr |
|---------|-------------|--------------------------|---------|----------|
| 504     | {overall_504[2]:,} | {overall_504[3]:.1%} | {overall_504[4]:.1%} | {overall_504[5]:.1%} |
| 7(a)    | {overall_7a[2]:,} | {overall_7a[3]:.1%} | {overall_7a[4]:.1%} | {overall_7a[5]:.1%} |

**Finding:** 504 charge-off rate is {"lower" if overall_504[3] < overall_7a[3] else "not lower"}
than 7(a) ({abs(overall_504[3]-overall_7a[3]):.1%} percentage-point difference).
{"This is consistent with the collateral-backstop hypothesis." if overall_504[3] < overall_7a[3]
 else "This DISCONFIRMS the collateral-backstop hypothesis — stronger real-estate collateral does not produce fewer charge-offs in the SBA data."}

## GFC Cohort Amplification (FY2005-2009)

| Program | N | Resolved rate | CIF 5yr | CIF 10yr |
|---------|---|---------------|---------|----------|
| 504     | {gfc_504[2]:,} | {gfc_504[3]:.1%} | {gfc_504[4]:.1%} | {gfc_504[5]:.1%} |
| 7(a)    | {gfc_7a[2]:,} | {gfc_7a[3]:.1%} | {gfc_7a[4]:.1%} | {gfc_7a[5]:.1%} |

{"504 amplifies MORE than 7(a) in the GFC cohort (10yr CIF), consistent with the real-estate concentration hypothesis." if gfc_504[5] >= gfc_7a[5]
 else "504 amplifies LESS than 7(a) in the GFC cohort — real-estate collateral may have provided more protection than expected, or 504 borrowers / CDC underwriting were more conservative during the bubble years."}

## Full Cohort Band Comparison

| Cohort | 504 n | 504 rate | 504 10yr CIF | 7(a) n | 7(a) rate | 7(a) 10yr CIF |
|--------|-------|----------|--------------|--------|-----------|---------------|
"""
for lo, hi, lbl in COHORT_BANDS:
    r504 = lookup_cif("504", lbl)
    r7a  = lookup_cif("7a",  lbl)
    summary_md_text += (
        f"| {lbl} | {r504[2]:,} | {r504[3]:.1%} | {r504[5]:.1%} |"
        f" {r7a[2]:,} | {r7a[3]:.1%} | {r7a[5]:.1%} |\n"
    )

summary_md_text += """
## Sector Contrasts (largest 504 vs 7(a) charge-off rate difference)

"""
if sector_diff_top:
    summary_md_text += "| NAICS2 | 504 rate | 7(a) rate | Abs diff |\n"
    summary_md_text += "|--------|----------|-----------|----------|\n"
    for naics2, r504, r7a, diff in sector_diff_top:
        summary_md_text += f"| {naics2} | {r504:.1%} | {r7a:.1%} | {diff:.1%} |\n"
else:
    summary_md_text += "_Insufficient sector overlap for comparison._\n"

summary_md_text += f"""
## Strongest Objections

1. **Different borrower/use mix (not apples-to-apples).** 504 finances owner-occupied
   commercial real estate and equipment; 7(a) spans working capital, acquisitions, and lines
   of credit. Lower 504 charge-off rates (if observed) may reflect the use-of-proceeds
   restriction rather than the collateral structure per se.

2. **Smaller N.** 504 has roughly {overall_504[2]:,} loans in the FY2000-2015 risk set vs
   {overall_7a[2]:,} for 7(a). Sector-level 504 estimates have wide confidence intervals.

3. **Junior lien / different loss structure.** SBA's guarantee covers the CDC's *second-lien*
   debenture — the SBA absorbs losses only after borrower equity is exhausted but before the
   bank's first-lien position. This is structurally different from 7(a)'s direct guaranty;
   charge-off rates may not be comparable on a dollar-for-dollar basis.

4. **Censoring.** 504 loans run 10–20 years; many post-2010 loans remain censored at the
   as-of date. The 10yr CIF underestimates final lifetime charge-off for more recent cohorts.

5. **Missing lender / revolver fields.** 504 lacks `bankname`, `revolverstatus`, and
   `sba_guar_amt`, ruling out lender-fixed-effects or guarantee-amount sub-analyses.
"""
with open(summary_md_path, "w") as f:
    f.write(summary_md_text)
print("  wrote summary.md")

# ---------------------------------------------------------------------------
# Console summary
# ---------------------------------------------------------------------------
print()
print("=== 504 vs 7(a): Overall (FY2000-2015) ===")
for prog, cut, n, rate, c5, c10 in cif_rows[:2]:
    print(f"  {prog:4}  n={n:>8,}  rate={rate:.1%}  5yr={c5:.1%}  10yr={c10:.1%}")

print()
print("=== GFC cohort (FY2005-2009) ===")
for r in cif_rows:
    if r[1] == "2005-09(GFC)":
        print(f"  {r[0]:4}  n={r[2]:>8,}  rate={r[3]:.1%}  5yr={r[4]:.1%}  10yr={r[5]:.1%}")

print()
print("=== All cohort bands ===")
for r in cif_rows[2:]:
    print(f"  {r[0]:4}  {r[1]:14}  n={r[2]:>8,}  rate={r[3]:.1%}  5yr={r[4]:.1%}  10yr={r[5]:.1%}")
