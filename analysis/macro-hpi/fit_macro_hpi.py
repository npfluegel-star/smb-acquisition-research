#!/usr/bin/env python3
"""
ANALYSIS: Macro HPI vs sector "crisis amplification" — adjudicating house-price
collapse (macro) vs sector-specific underwriting as the GFC charge-off driver.

Hypothesis (before running):
    (H1-HPI-GRADIENT) Post-origination house-price declines (hpi_chg_3yr < 0)
    strongly predict SBA 7(a) charge-off.  The charge-off rate rises monotonically
    as the 3-year HPI change falls below zero.  The gradient is steepest for
    property-exposed sectors: Real Estate (naics2=53), Construction (23), Finance (52).

    (H2-HPI-ABSORBS) The Real Estate and Finance sector×crisis interaction
    coefficients (from sector-vintage analysis) shrink substantially when
    hpi_chg_3yr is added to the model.  If housing-price exposure accounts for
    most of the 'crisis amplification' of those sectors, controlling for the
    realized HPI shock should materially reduce the interaction magnitudes.
    This supports MACRO (house-price collapse) over SECTOR-UNDERWRITING as the
    primary mechanism.

Disconfirming:
    (D1) If hpi_chg_3yr carries a weak or insignificant coefficient, house-price
    declines are not the operative charge-off mechanism and the underwriting /
    sector-selection channel dominates.

    (D2) If adding hpi_chg_3yr barely shrinks the RE(53) and Finance(52) crisis
    interactions, the 'crisis amplifier' effect is not primarily a house-price
    mechanism — something else (credit standards, borrower quality, sector demand
    collapse) is driving sector-specific amplification.

Method:
    Linear probability model (OLS via pyfixest) on resolved SBA 7(a) loans,
    FY2000-2015, valid 2-digit NAICS, non-null bankname.

    hpi_chg_3yr = annual_hpi[state, fy+3] / annual_hpi[state, fy] - 1
      (a post-origination REALIZED shock; not an ex-ante predictor).
    crisis = 1 if approval FY in 2005-2009.

    M1: chgoff ~ hpi_chg_3yr + C(naics2) + log_approval + C(term_bucket)
                + C(collateral) + C(revolver) | fy
    M2_without_hpi: chgoff ~ C(naics2)*crisis + log_approval + C(term_bucket)
                + C(collateral) + C(revolver) | fy
    M2_with_hpi:    same + hpi_chg_3yr

    SEs: CRV1 clustered by lender.  Determinism: round coef/SE to 6dp, derive t/p.

Limitations:
    - State-level HPI (rural and urban loans get the same state index; MSA-level
      would be sharper).
    - hpi_chg_3yr is the REALIZED forward shock — a decomposition of the outcome,
      not an ex-ante predictor.  Including it identifies what fraction of crisis-era
      defaults coincided with local price declines, not a causal estimate.
    - LPM; resolved-only ignores censoring.
    - State HPI is endogenous to local demand conditions correlated with loan quality.
"""
import os
import sys
import csv
import duckdb
import pandas as pd
import numpy as np
import scipy.stats
import pyfixest as pf

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
from paths import parquet_dir, raw_dir
from cohort import RESOLVED, PRIMARY_FY, VALID_NAICS2

PARQUET  = os.path.join(parquet_dir(), "sba_7a.parquet")
HPI_CSV  = os.path.join(raw_dir(), "macro", "hpi_at_state.csv")
OUT_DIR  = HERE

REF_NAICS2 = "62"
TERM_ORDER = ["<=84", "85-120", ">120", "unk"]
CRISIS_FY_MIN = 2005
CRISIS_FY_MAX = 2009

# ---------------------------------------------------------------------------
# 1. Load HPI and aggregate to annual mean per (state, year)
# ---------------------------------------------------------------------------
print("Loading FHFA HPI and aggregating to annual means...")

# Use pandas to handle the mixed line endings in the CSV
hpi_raw = pd.read_csv(HPI_CSV, dtype={"state": str, "year": int, "quarter": int, "index": float})
hpi_annual_pd = (
    hpi_raw.groupby(["state", "year"])["index"]
    .mean()
    .reset_index()
    .rename(columns={"index": "index_avg"})
)

con = duckdb.connect()
# Register annual HPI as a DuckDB relation
con.register("hpi_annual", hpi_annual_pd)

# ---------------------------------------------------------------------------
# 2. Build loan-level dataframe: join HPI at approval year and fy+3
# ---------------------------------------------------------------------------
print("Building loan-level dataframe with HPI join...")

df = con.execute(f"""
SELECT
    CASE WHEN l.status_norm = 'CHGOFF' THEN 1 ELSE 0 END  AS chgoff,
    l.naics2,
    l.projectstate                                          AS state,
    CAST(l.fy AS INTEGER)                                   AS fy,
    CASE WHEN l.fy BETWEEN {CRISIS_FY_MIN} AND {CRISIS_FY_MAX} THEN 1 ELSE 0 END AS crisis,
    LN(l.approval_amt)                                      AS log_approval,
    CASE
        WHEN l.term_months IS NULL OR l.term_months = 0 THEN 'unk'
        WHEN l.term_months <= 84                        THEN '<=84'
        WHEN l.term_months <= 120                       THEN '85-120'
        ELSE '>120'
    END AS term_bucket,
    COALESCE(l.collateralind,  'unk')  AS collateral,
    COALESCE(l.revolverstatus, 'unk')  AS revolver,
    l.bankname                         AS lender,
    h0.index_avg                       AS hpi_at_approval,
    h3.index_avg                       AS hpi_fy3
FROM read_parquet('{PARQUET}') l
JOIN hpi_annual h0
  ON h0.state = l.projectstate
 AND h0.year  = CAST(l.fy AS INTEGER)
JOIN hpi_annual h3
  ON h3.state = l.projectstate
 AND h3.year  = CAST(l.fy AS INTEGER) + 3
WHERE {RESOLVED}
  AND {PRIMARY_FY}
  AND {VALID_NAICS2}
  AND l.bankname IS NOT NULL
  AND trim(l.bankname) <> ''
  AND l.approval_amt > 0
  AND l.projectstate IS NOT NULL
  AND trim(l.projectstate) <> ''
ORDER BY l.fy, l.naics2, l.bankname
""").df()

con.close()
print(f"  Loaded {len(df):,} loans after HPI join")

# Compute 3-year HPI change
df["hpi_chg_3yr"] = df["hpi_fy3"] / df["hpi_at_approval"] - 1

# Drop any remaining NaN in hpi_chg_3yr (shouldn't be any after JOIN, but be safe)
df = df.dropna(subset=["hpi_chg_3yr"])
print(f"  {len(df):,} loans with valid hpi_chg_3yr")

# ---------------------------------------------------------------------------
# 3. Set categorical reference levels (same convention as lender-fe & sector-vintage)
# ---------------------------------------------------------------------------
naics_vals = sorted(df["naics2"].unique().tolist())
naics_cats = [REF_NAICS2] + [x for x in naics_vals if x != REF_NAICS2]
df["naics2"] = pd.Categorical(df["naics2"], categories=naics_cats, ordered=False)

df["term_bucket"] = pd.Categorical(df["term_bucket"], categories=TERM_ORDER, ordered=False)

coll_vals = sorted(df["collateral"].unique().tolist())
ref_coll  = "FALSE" if "FALSE" in coll_vals else coll_vals[0]
df["collateral"] = pd.Categorical(
    df["collateral"],
    categories=[ref_coll] + [x for x in coll_vals if x != ref_coll],
    ordered=False,
)

rev_vals = sorted(df["revolver"].unique().tolist())
ref_rev  = "FALSE" if "FALSE" in rev_vals else rev_vals[0]
df["revolver"] = pd.Categorical(
    df["revolver"],
    categories=[ref_rev] + [x for x in rev_vals if x != ref_rev],
    ordered=False,
)

n_obs     = len(df)
n_lenders = df["lender"].nunique()
print(f"  N={n_obs:,}  N lenders={n_lenders:,}")

# ---------------------------------------------------------------------------
# 4. Output A: chargeoff_by_hpi_change.csv
# ---------------------------------------------------------------------------
print("Building chargeoff_by_hpi_change.csv...")

BIN_EDGES = [-np.inf, -0.20, -0.10, 0.0, 0.10, 0.20, np.inf]
BIN_LABELS = ["<-0.20", "-0.20..-0.10", "-0.10..0", "0..0.10", "0.10..0.20", ">0.20"]

df["hpi_bin"] = pd.cut(df["hpi_chg_3yr"], bins=BIN_EDGES, labels=BIN_LABELS, right=True)

SECTOR_COLS = {"RE_53": "53", "Const_23": "23", "Fin_52": "52"}

def bin_stats(subdf):
    """Return list of {bin, n, chargeoff_rate} dicts sorted by bin label order."""
    rows = []
    for lbl in BIN_LABELS:
        mask = subdf["hpi_bin"] == lbl
        n   = int(mask.sum())
        rate = round(float(subdf.loc[mask, "chgoff"].mean()), 6) if n > 0 else float("nan")
        rows.append({"bin": lbl, "n": n, "chargeoff_rate": rate})
    return rows

overall_stats = bin_stats(df)

sector_stats = {}
for col, naics_code in SECTOR_COLS.items():
    sector_stats[col] = bin_stats(df[df["naics2"].astype(str) == naics_code])

# Merge into one CSV: bin, n, chargeoff_rate, RE_53_n, RE_53_rate, Const_23_n, Const_23_rate, Fin_52_n, Fin_52_rate
hpi_bin_rows = []
for i, row in enumerate(overall_stats):
    merged = dict(row)
    for col, s_rows in sector_stats.items():
        merged[f"{col}_n"]    = s_rows[i]["n"]
        merged[f"{col}_rate"] = s_rows[i]["chargeoff_rate"]
    hpi_bin_rows.append(merged)

hpi_bin_fields = [
    "bin", "n", "chargeoff_rate",
    "RE_53_n", "RE_53_rate",
    "Const_23_n", "Const_23_rate",
    "Fin_52_n", "Fin_52_rate",
]
hpi_bin_path = os.path.join(OUT_DIR, "chargeoff_by_hpi_change.csv")
with open(hpi_bin_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=hpi_bin_fields)
    writer.writeheader()
    writer.writerows(hpi_bin_rows)
print(f"  wrote {hpi_bin_path}  ({len(hpi_bin_rows)} rows)")

# ---------------------------------------------------------------------------
# 5. Fit regressions
# ---------------------------------------------------------------------------
controls = "log_approval + C(term_bucket) + C(collateral) + C(revolver)"

print("Fitting M1: chgoff ~ hpi_chg_3yr + C(naics2) + controls | fy ...")
m1 = pf.feols(
    f"chgoff ~ hpi_chg_3yr + C(naics2) + {controls} | fy",
    data=df,
    vcov={"CRV1": "lender"},
)
print("  M1 done.")

print("Fitting M2_without_hpi: chgoff ~ C(naics2)*crisis + controls | fy ...")
m2_no = pf.feols(
    f"chgoff ~ C(naics2)*crisis + {controls} | fy",
    data=df,
    vcov={"CRV1": "lender"},
)
print("  M2_without_hpi done.")

print("Fitting M2_with_hpi: chgoff ~ C(naics2)*crisis + hpi_chg_3yr + controls | fy ...")
m2_wi = pf.feols(
    f"chgoff ~ C(naics2)*crisis + hpi_chg_3yr + {controls} | fy",
    data=df,
    vcov={"CRV1": "lender"},
)
print("  M2_with_hpi done.")

# ---------------------------------------------------------------------------
# 6. Extract coefficient tables (deterministic)
# ---------------------------------------------------------------------------
def extract_coefs(model, model_name, terms_to_keep=None):
    """
    Extract tidy coefficient rows from a pyfixest model.
    Rounds coef/SE to 6dp then derives t and p deterministically.
    If terms_to_keep is provided, only rows whose term matches are included.
    """
    t = model.tidy().reset_index()
    rows = []
    for _, row in t.iterrows():
        term    = str(row["Coefficient"])
        coef    = round(float(row["Estimate"]),    6)
        std_err = round(float(row["Std. Error"]), 6)
        t_val   = coef / std_err if std_err != 0 else float("nan")
        p_value = float(2 * scipy.stats.norm.sf(abs(t_val))) if not np.isnan(t_val) else float("nan")
        rows.append({
            "model":    model_name,
            "term":     term,
            "coef":     coef,
            "std_err":  std_err,
            "t":        round(t_val,   6),
            "p_value":  round(p_value, 6),
        })
    if terms_to_keep is not None:
        rows = [r for r in rows if any(r["term"] == tk or r["term"].startswith(tk) for tk in terms_to_keep)]
    return rows


# M1: report hpi_chg_3yr + all naics2 coefs
M1_KEEP = ["hpi_chg_3yr", "C(naics2)"]
rows_m1 = extract_coefs(m1, "M1", terms_to_keep=M1_KEEP)

# M2 models: report hpi_chg_3yr (if present), RE(53) and Finance(52) crisis interactions
# Also include naics2 main effects for completeness
M2_KEEP = ["hpi_chg_3yr", "C(naics2)[T.53]:crisis", "C(naics2)[T.52]:crisis",
           "C(naics2)[T.53]", "C(naics2)[T.52]"]
rows_m2_no = extract_coefs(m2_no, "M2_without_hpi", terms_to_keep=M2_KEEP)
rows_m2_wi = extract_coefs(m2_wi, "M2_with_hpi",    terms_to_keep=M2_KEEP)

# Sort within each model: hpi first, then naics2 main, then interactions
def sort_key_regression(r):
    t = r["term"]
    if t == "hpi_chg_3yr":
        return (0, t)
    if ":crisis" in t:
        return (2, t)
    return (1, t)

for rows in [rows_m1, rows_m2_no, rows_m2_wi]:
    rows.sort(key=sort_key_regression)

all_rows = rows_m1 + rows_m2_no + rows_m2_wi

# ---------------------------------------------------------------------------
# 7. Output B: hpi_regressions.csv
# ---------------------------------------------------------------------------
reg_path = os.path.join(OUT_DIR, "hpi_regressions.csv")
reg_fields = ["model", "term", "coef", "std_err", "t", "p_value"]
with open(reg_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=reg_fields)
    writer.writeheader()
    writer.writerows(all_rows)
print(f"  wrote {reg_path}  ({len(all_rows)} rows)")

# ---------------------------------------------------------------------------
# 8. Compute shrinkage of RE(53) and Finance(52) crisis interactions
# ---------------------------------------------------------------------------
def find_coef(rows, model_name, term):
    for r in rows:
        if r["model"] == model_name and r["term"] == term:
            return r["coef"]
    return None


re_no  = find_coef(rows_m2_no, "M2_without_hpi", "C(naics2)[T.53]:crisis")
re_wi  = find_coef(rows_m2_wi, "M2_with_hpi",    "C(naics2)[T.53]:crisis")
fin_no = find_coef(rows_m2_no, "M2_without_hpi", "C(naics2)[T.52]:crisis")
fin_wi = find_coef(rows_m2_wi, "M2_with_hpi",    "C(naics2)[T.52]:crisis")

hpi_m1_row = next((r for r in rows_m1 if r["term"] == "hpi_chg_3yr"), None)
hpi_m2_row = next((r for r in rows_m2_wi if r["term"] == "hpi_chg_3yr"), None)


def pct_shrinkage(before, after):
    if before is None or after is None or before == 0:
        return float("nan")
    return round(100.0 * (before - after) / abs(before), 1)


re_shrink  = pct_shrinkage(re_no,  re_wi)
fin_shrink = pct_shrinkage(fin_no, fin_wi)

# ---------------------------------------------------------------------------
# 9. Output C: model_summary.txt
# ---------------------------------------------------------------------------
summary_path = os.path.join(OUT_DIR, "model_summary.txt")
with open(summary_path, "w") as f:
    f.write("=" * 72 + "\n")
    f.write("SBA 7(a) Macro HPI — Charge-Off LPM with House-Price Shock\n")
    f.write("=" * 72 + "\n\n")

    f.write("DATA\n")
    f.write(f"  N observations (loans):  {n_obs:>12,}\n")
    f.write(f"  N lenders (clusters):    {n_lenders:>12,}\n")
    hpi_desc = df["hpi_chg_3yr"].describe()
    f.write(f"  hpi_chg_3yr mean:        {hpi_desc['mean']:>12.4f}\n")
    f.write(f"  hpi_chg_3yr SD:          {hpi_desc['std']:>12.4f}\n")
    f.write(f"  hpi_chg_3yr min / max:   {hpi_desc['min']:>8.4f} / {hpi_desc['max']:>8.4f}\n\n")

    f.write("hpi_chg_3yr COEFFICIENT (M1)\n")
    if hpi_m1_row:
        f.write(f"  coef={hpi_m1_row['coef']:.6f}  SE={hpi_m1_row['std_err']:.6f}"
                f"  t={hpi_m1_row['t']:.3f}  p={hpi_m1_row['p_value']:.4f}\n")
        f.write(f"  Interpretation: a 100% (1.0) house-price INCREASE is associated with\n")
        f.write(f"    {hpi_m1_row['coef']*100:.2f} pp change in charge-off probability.\n")
        f.write(f"  Equivalently, a 10 pp HPI decline -> "
                f"{abs(hpi_m1_row['coef']) * 0.10 * 100:.2f} pp charge-off increase.\n")
        sig = "significant (p<0.05)" if hpi_m1_row["p_value"] < 0.05 else "NOT significant"
        f.write(f"  => hpi_chg_3yr is {sig}.\n\n")
    else:
        f.write("  hpi_chg_3yr not found in M1 output.\n\n")

    f.write("hpi_chg_3yr COEFFICIENT (M2_with_hpi)\n")
    if hpi_m2_row:
        f.write(f"  coef={hpi_m2_row['coef']:.6f}  SE={hpi_m2_row['std_err']:.6f}"
                f"  t={hpi_m2_row['t']:.3f}  p={hpi_m2_row['p_value']:.4f}\n\n")
    else:
        f.write("  hpi_chg_3yr not found in M2_with_hpi output.\n\n")

    f.write("SHRINKAGE OF CRISIS INTERACTIONS WHEN HPI IS CONTROLLED\n")
    f.write(f"  Real Estate (naics2=53) crisis interaction:\n")
    f.write(f"    M2_without_hpi: {re_no}\n")
    f.write(f"    M2_with_hpi:    {re_wi}\n")
    f.write(f"    Shrinkage: {re_shrink}%\n\n")
    f.write(f"  Finance & Insurance (naics2=52) crisis interaction:\n")
    f.write(f"    M2_without_hpi: {fin_no}\n")
    f.write(f"    M2_with_hpi:    {fin_wi}\n")
    f.write(f"    Shrinkage: {fin_shrink}%\n\n")

    if not np.isnan(re_shrink) and not np.isnan(fin_shrink):
        avg_shrink = round((re_shrink + fin_shrink) / 2, 1)
        f.write(f"  Average shrinkage (RE + Finance): {avg_shrink}%\n")
        if avg_shrink >= 20:
            f.write("  => SUPPORTS MACRO channel: HPI shock absorbs a material fraction\n")
            f.write("     of the sector x crisis interaction.\n")
        else:
            f.write("  => WEAK support for macro channel: HPI adds little absorption.\n")
    f.write("\n")

    f.write("HEADLINE (macro vs underwriting adjudication)\n")
    if hpi_m1_row and hpi_m1_row["p_value"] < 0.05:
        f.write(f"  1. HPI SHOCK PREDICTS CHARGE-OFF: coef={hpi_m1_row['coef']:.4f}, "
                f"p={hpi_m1_row['p_value']:.4f} (significant).\n")
    else:
        hpi_p = hpi_m1_row["p_value"] if hpi_m1_row else float("nan")
        f.write(f"  1. HPI shock is NOT significant (p={hpi_p:.4f}) — macro channel weak.\n")
    f.write(f"  2. RE(53) crisis interaction shrinks {re_shrink}% when HPI controlled.\n")
    f.write(f"     Finance(52) crisis interaction shrinks {fin_shrink}% when HPI controlled.\n")

print(f"  wrote {summary_path}")

# ---------------------------------------------------------------------------
# 10. Console summary
# ---------------------------------------------------------------------------
print("\n" + "=" * 60)
print("HEADLINE RESULTS")
print("=" * 60)
print(f"N={n_obs:,}  N lenders={n_lenders:,}")
if hpi_m1_row:
    print(f"hpi_chg_3yr (M1): coef={hpi_m1_row['coef']:.6f}  SE={hpi_m1_row['std_err']:.6f}"
          f"  t={hpi_m1_row['t']:.3f}  p={hpi_m1_row['p_value']:.4f}")
print(f"RE(53)  crisis interaction: {re_no} -> {re_wi}  ({re_shrink}% shrinkage)")
print(f"Fin(52) crisis interaction: {fin_no} -> {fin_wi}  ({fin_shrink}% shrinkage)")

print("\nHPI-bin charge-off gradient (overall):")
for r in hpi_bin_rows:
    print(f"  {r['bin']:>14s}: n={r['n']:>7,}  rate={r['chargeoff_rate']:.4f}"
          f"  RE(53)={r['RE_53_rate']:.4f}  Fin(52)={r['Fin_52_rate']:.4f}")
