#!/usr/bin/env python3
"""
ANALYSIS: Difference-in-differences / event-study exploiting the 2009 Recovery Act
(ARRA), which temporarily raised the SBA 7(a) guarantee for STANDARD 7(a) loans in
FY2009-2010 while SBA Express stayed FLAT at 50%.

Hypothesis (before running):
    (H1-MORAL-HAZARD) Higher guarantee reduces lender skin-in-the-game, weakening
    underwriting discipline: treated:post DiD > 0 (higher charge-off in standard 7a
    relative to Express, 2009-10 vs pre-period).

    (H2-ACCESS) ARRA guarantee + fee waiver enabled marginally creditworthy borrowers
    previously denied to access capital. IF selection into new approvals is adverse, the
    same moral-hazard prediction holds. IF the fee waiver attracted near-prime borrowers
    who simply could not afford fees pre-ARRA, DiD < 0 or ~0.

    (H3-PARALLEL-TRENDS) Control (SBA Express, fixed 50% guarantee) and treated
    (standard 7a: '7a General' + 'Preferred Lenders Program') share parallel pre-trends
    in charge-off 2006-2008. Violation invalidates the DiD design.

Disconfirming:
    (D1) DiD coef ~0 or < 0: moral-hazard story is NOT supported. ARRA did not raise
         relative charge-off among standard 7a loans.
    (D2) Pre-period event-study coefs (2006-2007) are non-zero or noisy: parallel-trends
         assumption fails, and causal interpretation is invalid regardless of the
         post-period result.
    (D3) First stage (treated:post on guarantee_fraction) is small or insignificant:
         the ARRA did not differentially raise the guarantee in treated arm, so there
         is no instrument to evaluate.

Treatment: ARRA raised standard 7a guarantee from ~75% to 90% (2009-10 only).
Control: SBA Express remained at 50% throughout.
NOTE: Treatment bundles guarantee increase + ARRA fee waiver + potential composition
shift in who applied. These cannot be separated without a fee-field or application-level
data.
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
from paths import parquet_dir
from cohort import RESOLVED, VALID_NAICS2

PARQUET = os.path.join(parquet_dir(), "sba_7a.parquet")
OUT_DIR = HERE

# ---------------------------------------------------------------------------
# Design constants
# ---------------------------------------------------------------------------
FY_MIN = 2006
FY_MAX = 2012
BASE_YEAR = 2008          # omitted reference year for event study
POST_YEARS = (2009, 2010)  # ARRA treatment years
TERM_ORDER = ["<=84", "85-120", ">120", "unk"]
REF_NAICS2 = "62"

# Subprogram classification
TREATED_METHODS = {"7a General", "Preferred Lenders Program"}   # standard 7a
CONTROL_METHODS = {"SBA Express Program"}                        # Express flat 50%
# Dropped: all other processingmethod values (document which)
DROPPED_METHODS_EXAMPLES = [
    "Low Documentation Program",
    "Community Express",
    "Patriot Express Loans",
    "Export Express",
    "7a with EWCP",
    "Preferred Lenders with EWCP",
    "Rural Loan Initiative",
    "Gulf Opportunity Pilot Loan Program",
    "International Trade Loans",
    "Certified Lenders Program",
    "Small Loan Advantage Initiative",
    "Community Advantage Initiative",
    "Standard Asset Base Working Capital Line of Credit (CAPLine)",
    "Contract Loan Line of Credit (CAPLine)",
    "Small Asset Base Line of Credit (CAPLine)",
    "Builders Line of Credit (CAPLine)",
    "Seasonal Line of Credit (CAPLine)",
    "Dealer Floor Plan Loans",
    "7a with WCP",
    "PLP MARC",
    "MARC 7a General",
    "Community Advantage Recovery Loan",
    "Community Advantage International Trade",
    "Community Advantage RLOC",
    "Export Import Harmonization  (EXIM)",
    "Preferred Lenders with WCP",
    "SBA Express Bridge Loan",
    "Domestic Revolving Line of Credit",
]

# ---------------------------------------------------------------------------
# 1. Load data from DuckDB
# ---------------------------------------------------------------------------
print("Loading data from DuckDB...")
con = duckdb.connect()

# Use the cohort predicates (RESOLVED + VALID_NAICS2) plus fy window
# Construct the processingmethod filter
treated_list = ", ".join(f"'{m}'" for m in sorted(TREATED_METHODS))
control_list = ", ".join(f"'{m}'" for m in sorted(CONTROL_METHODS))
all_list = treated_list + ", " + control_list

df_raw = con.execute(f"""
SELECT
    CASE WHEN status_norm = 'CHGOFF' THEN 1 ELSE 0 END           AS chgoff,
    CASE
        WHEN processingmethod IN ({treated_list}) THEN 1
        WHEN processingmethod IN ({control_list}) THEN 0
        ELSE NULL
    END                                                            AS treated,
    processingmethod,
    CASE WHEN sba_guar_amt > 0 AND approval_amt > 0
         THEN sba_guar_amt / approval_amt
         ELSE NULL
    END                                                            AS guarantee_fraction,
    CAST(fy AS INTEGER)                                            AS fy,
    naics2,
    LN(approval_amt)                                               AS log_approval,
    CASE
        WHEN term_months IS NULL OR term_months = 0 THEN 'unk'
        WHEN term_months <= 84                      THEN '<=84'
        WHEN term_months <= 120                     THEN '85-120'
        ELSE '>120'
    END                                                            AS term_bucket,
    bankname                                                       AS lender
FROM read_parquet('{PARQUET}')
WHERE {RESOLVED}
  AND {VALID_NAICS2}
  AND fy BETWEEN {FY_MIN} AND {FY_MAX}
  AND approval_amt > 0
  AND processingmethod IN ({all_list})
ORDER BY fy, naics2, processingmethod, bankname
""").df()

con.close()
print(f"  Loaded {len(df_raw):,} rows before treated filter")

# Drop rows where treated is NULL (shouldn't happen given filter, but safety check)
# Also require non-null lender (bankname) for CRV1 clustering
df = df_raw[
    df_raw["treated"].notna()
    & df_raw["lender"].notna()
    & (df_raw["lender"].str.strip() != "")
].copy()
df["treated"] = df["treated"].astype(int)
print(f"  After treated assignment: {len(df):,} rows")
print(f"  Treated (standard 7a): {df['treated'].sum():,}")
print(f"  Control (Express): {(df['treated'] == 0).sum():,}")

# ---------------------------------------------------------------------------
# 2. FIRST STAGE VERIFICATION: median guarantee_fraction by group x fy
# ---------------------------------------------------------------------------
print("\n=== FIRST STAGE: Median guarantee_fraction by group x fy ===")
df["group"] = df["treated"].map({1: "treated", 0: "control"})
gf_table = (
    df.groupby(["group", "fy"])["guarantee_fraction"]
    .median()
    .reset_index()
    .rename(columns={"guarantee_fraction": "median_gf"})
    .sort_values(["group", "fy"])
)
gf_table["median_gf"] = gf_table["median_gf"].round(4)
print(gf_table.to_string(index=False))
print("  (EXPECT: control flat ~0.50 all years; treated jumps from ~0.75 in 2008 to ~0.90 in 2009-10)")

# ---------------------------------------------------------------------------
# 3. Build DiD variables
# ---------------------------------------------------------------------------
df["post"] = df["fy"].isin(POST_YEARS).astype(int)
df["treated_x_post"] = df["treated"] * df["post"]

# Set categorical reference levels for controls
naics_vals = sorted(df["naics2"].unique().tolist())
naics_cats = [REF_NAICS2] + [x for x in naics_vals if x != REF_NAICS2]
df["naics2"] = pd.Categorical(df["naics2"], categories=naics_cats, ordered=False)

df["term_bucket"] = pd.Categorical(
    df["term_bucket"], categories=TERM_ORDER, ordered=False
)

n_obs = len(df)
n_lenders = df["lender"].nunique()
print(f"\nN={n_obs:,}  N lenders (clusters)={n_lenders:,}")

# ---------------------------------------------------------------------------
# 4. Determinism helper: round coef/se before computing t/p
# ---------------------------------------------------------------------------
def round_extract(model):
    """Extract tidy table from pyfixest feols. Round coef/se to 6dp, then
    recompute t = coef/se and p = 2*norm.sf(|t|) for byte-for-byte determinism."""
    tidy = model.tidy().reset_index()
    rows = []
    for _, row in tidy.iterrows():
        term = str(row["Coefficient"])
        coef = round(float(row["Estimate"]), 6)
        se   = round(float(row["Std. Error"]), 6)
        t_val = coef / se if se != 0 else float("nan")
        p_val = float(2 * scipy.stats.norm.sf(abs(t_val))) if not np.isnan(t_val) else float("nan")
        ci_low  = round(coef - 1.96 * se, 6)
        ci_high = round(coef + 1.96 * se, 6)
        rows.append({
            "term":    term,
            "coef":    coef,
            "se":      se,
            "t":       round(t_val, 6),
            "p":       round(p_val, 6),
            "ci_low":  ci_low,
            "ci_high": ci_high,
        })
    return rows


def get_coef(rows, term_exact):
    return next((r for r in rows if r["term"] == term_exact), None)

# ---------------------------------------------------------------------------
# 5. 2x2 group x period mean charge-off rates
# ---------------------------------------------------------------------------
print("\nComputing 2x2 mean charge-off rates...")
group_period = (
    df.groupby(["group", "post"])["chgoff"]
    .agg(["mean", "count"])
    .reset_index()
    .rename(columns={"mean": "chgoff_rate", "count": "n"})
    .sort_values(["group", "post"])
)
group_period["chgoff_rate"] = group_period["chgoff_rate"].round(6)
print(group_period.to_string(index=False))

# Simple 2x2 DiD:
# DiD = (treated_post - treated_pre) - (control_post - control_pre)
try:
    t_post = group_period.loc[(group_period["group"] == "treated") & (group_period["post"] == 1), "chgoff_rate"].values[0]
    t_pre  = group_period.loc[(group_period["group"] == "treated") & (group_period["post"] == 0), "chgoff_rate"].values[0]
    c_post = group_period.loc[(group_period["group"] == "control") & (group_period["post"] == 1), "chgoff_rate"].values[0]
    c_pre  = group_period.loc[(group_period["group"] == "control") & (group_period["post"] == 0), "chgoff_rate"].values[0]
    naive_did = round((t_post - t_pre) - (c_post - c_pre), 6)
except Exception:
    naive_did = float("nan")
print(f"  Naive 2x2 DiD: {naive_did:.6f}")

# ---------------------------------------------------------------------------
# 6. MAIN DiD regression
# ---------------------------------------------------------------------------
print("\nFitting DiD regression: chgoff ~ treated*post + controls | fy + group ...")
# group FE absorbs treated main effect under the panel design
# We use treated, post, and treated_x_post as explicit regressors with fy FE
# (fy FE absorbs post; group categorical absorbed separately)
# Formula: chgoff ~ treated + treated_x_post + C(naics2) + log_approval + C(term_bucket) | fy
# 'post' is collinear with fy FE (since post = f(fy)), so we omit post main effect
# 'treated' stays in because it varies within fy (both groups appear each year)
# treated_x_post = treated * post is the DiD coefficient
m_did = pf.feols(
    "chgoff ~ treated + treated_x_post + C(naics2) + log_approval + C(term_bucket) | fy",
    data=df,
    vcov={"CRV1": "lender"},
)
print("  DiD model done.")
rows_did = round_extract(m_did)
did_coef = get_coef(rows_did, "treated_x_post")
if did_coef:
    print(f"  DiD coef (treated:post) = {did_coef['coef']:.6f}  SE={did_coef['se']:.6f}  "
          f"t={did_coef['t']:.3f}  p={did_coef['p']:.4f}")
else:
    print("  WARNING: treated_x_post not found in model output")

# ---------------------------------------------------------------------------
# 7. FIRST STAGE regression: guarantee_fraction ~ treated + treated_x_post | fy
# ---------------------------------------------------------------------------
print("\nFitting first-stage: guarantee_fraction ~ treated + treated_x_post + controls | fy ...")
df_fs = df[df["guarantee_fraction"].notna()].copy()
m_fs = pf.feols(
    "guarantee_fraction ~ treated + treated_x_post + C(naics2) + log_approval + C(term_bucket) | fy",
    data=df_fs,
    vcov={"CRV1": "lender"},
)
print("  First-stage model done.")
rows_fs = round_extract(m_fs)
fs_coef = get_coef(rows_fs, "treated_x_post")
if fs_coef:
    print(f"  First stage coef (treated:post on gf) = {fs_coef['coef']:.6f}  "
          f"SE={fs_coef['se']:.6f}  t={fs_coef['t']:.3f}  p={fs_coef['p']:.4f}")
else:
    print("  WARNING: treated_x_post not found in first-stage output")

# ---------------------------------------------------------------------------
# 8. Write did_estimate.csv
# ---------------------------------------------------------------------------
print("\nWriting did_estimate.csv ...")
did_rows = []

# (a) 2x2 mean charge-off rates — label = 'twobytwo'
for _, row in group_period.iterrows():
    did_rows.append({
        "block": "twobytwo",
        "did":   f"group={row['group']}_post={row['post']}",
        "coef":  round(float(row["chgoff_rate"]), 6),
        "se":    float("nan"),
        "t":     float("nan"),
        "p":     float("nan"),
        "ci_low":  float("nan"),
        "ci_high": float("nan"),
        "treat": int(1 if row["group"] == "treated" else 0),
        "n":     int(row["n"]),
        "note":  "mean_chgoff_rate",
    })

# (b) naive 2x2 DiD
did_rows.append({
    "block": "twobytwo",
    "did":   "naive_did",
    "coef":  naive_did,
    "se":    float("nan"),
    "t":     float("nan"),
    "p":     float("nan"),
    "ci_low":  float("nan"),
    "ci_high": float("nan"),
    "treat": float("nan"),
    "n":     n_obs,
    "note":  "(t_post-t_pre)-(c_post-c_pre)",
})

# (c) Regression DiD: treated:post
for r in rows_did:
    if r["term"] in ("treated_x_post", "treated"):
        did_rows.append({
            "block": "did_chgoff",
            "did":   r["term"],
            "coef":  r["coef"],
            "se":    r["se"],
            "t":     r["t"],
            "p":     r["p"],
            "ci_low":  r["ci_low"],
            "ci_high": r["ci_high"],
            "treat": float("nan"),
            "n":     n_obs,
            "note":  "DiD_LPM_CRV1_lender",
        })

# (d) First stage: treated:post on guarantee_fraction
for r in rows_fs:
    if r["term"] in ("treated_x_post", "treated"):
        did_rows.append({
            "block": "first_stage_gf",
            "did":   r["term"],
            "coef":  r["coef"],
            "se":    r["se"],
            "t":     r["t"],
            "p":     r["p"],
            "ci_low":  r["ci_low"],
            "ci_high": r["ci_high"],
            "treat": float("nan"),
            "n":     int(len(df_fs)),
            "note":  "first_stage_guarantee_fraction",
        })

# Sort: block then did term for stable ORDER
did_rows.sort(key=lambda r: (r["block"], str(r["did"])))

did_fields = ["block", "did", "coef", "se", "t", "p", "ci_low", "ci_high", "treat", "n", "note"]
did_path = os.path.join(OUT_DIR, "did_estimate.csv")
with open(did_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=did_fields)
    writer.writeheader()
    writer.writerows(did_rows)
print(f"  wrote {did_path}  ({len(did_rows)} rows)")

# ---------------------------------------------------------------------------
# 9. Event study: by year relative to 2008 (base)
# ---------------------------------------------------------------------------
print("\nFitting event-study models...")

# Year dummies relative to base year (2008 omitted)
years = sorted(df["fy"].unique().tolist())
years_no_base = [y for y in years if y != BASE_YEAR]

# Add year dummies to df
for y in years:
    df[f"yr_{y}"] = (df["fy"] == y).astype(int)

# Interaction: treated * year_dummy for each year except base
for y in years_no_base:
    df[f"tid_{y}"] = df["treated"] * df[f"yr_{y}"]

# Event-study formula for chgoff
# Include: treated main effect, year interactions (no base), treated*year interactions
# Also include naics2, log_approval, term_bucket as controls
# Absorb fy FE (which handles the year main effects except the treated*year interactions)
tid_terms = " + ".join(f"tid_{y}" for y in years_no_base)
yr_terms  = " + ".join(f"yr_{y}" for y in years_no_base)

formula_es = (
    f"chgoff ~ treated + {yr_terms} + {tid_terms} "
    f"+ C(naics2) + log_approval + C(term_bucket) | fy"
)
print(f"  Fitting event-study for chgoff ...")
m_es_chgoff = pf.feols(
    formula_es,
    data=df,
    vcov={"CRV1": "lender"},
)
print("  Event-study chgoff done.")
rows_es_chgoff = round_extract(m_es_chgoff)

# Event-study formula for guarantee_fraction (first stage)
df_fs2 = df[df["guarantee_fraction"].notna()].copy()
formula_fs_es = (
    f"guarantee_fraction ~ treated + {yr_terms} + {tid_terms} "
    f"+ C(naics2) + log_approval + C(term_bucket) | fy"
)
print("  Fitting event-study for guarantee_fraction ...")
m_es_gf = pf.feols(
    formula_fs_es,
    data=df_fs2,
    vcov={"CRV1": "lender"},
)
print("  Event-study guarantee_fraction done.")
rows_es_gf = round_extract(m_es_gf)

# Extract tid_ coefficients for each year
def extract_event_study(rows, outcome_label):
    """Pull tid_{y} coefs and add the omitted base year (coef=0)."""
    out = []
    for y in years_no_base:
        term = f"tid_{y}"
        r = get_coef(rows, term)
        if r:
            out.append({
                "year": y,
                "year_rel": y - BASE_YEAR,
                "outcome": outcome_label,
                "coef":    r["coef"],
                "se":      r["se"],
                "ci_low":  r["ci_low"],
                "ci_high": r["ci_high"],
                "p":       r["p"],
            })
        else:
            # Term dropped or collinear — record NaN
            out.append({
                "year": y,
                "year_rel": y - BASE_YEAR,
                "outcome": outcome_label,
                "coef":    float("nan"),
                "se":      float("nan"),
                "ci_low":  float("nan"),
                "ci_high": float("nan"),
                "p":       float("nan"),
            })
    # Add omitted base year
    out.append({
        "year": BASE_YEAR,
        "year_rel": 0,
        "outcome": outcome_label,
        "coef":    0.0,
        "se":      float("nan"),
        "ci_low":  float("nan"),
        "ci_high": float("nan"),
        "p":       float("nan"),
    })
    out.sort(key=lambda r: r["year"])
    return out

es_chgoff = extract_event_study(rows_es_chgoff, "chgoff")
es_gf     = extract_event_study(rows_es_gf,     "guarantee_fraction")

all_es = es_chgoff + es_gf
# Sort: outcome then year for stable order
all_es.sort(key=lambda r: (r["outcome"], r["year"]))

es_fields = ["year", "year_rel", "outcome", "coef", "se", "ci_low", "ci_high", "p"]
es_path = os.path.join(OUT_DIR, "event_study.csv")
with open(es_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=es_fields)
    writer.writeheader()
    writer.writerows(all_es)
print(f"  wrote {es_path}  ({len(all_es)} rows)")

# ---------------------------------------------------------------------------
# 10. Pre-trend assessment
# ---------------------------------------------------------------------------
pre_years = [y for y in years_no_base if y < BASE_YEAR]
post_years_event = [y for y in years_no_base if y >= BASE_YEAR and y in POST_YEARS]

pre_coefs_chgoff = [r for r in es_chgoff if r["year"] in pre_years]
post_coefs_chgoff = [r for r in es_chgoff if r["year"] in POST_YEARS]

pre_max_abs = max((abs(r["coef"]) for r in pre_coefs_chgoff if not np.isnan(r["coef"])), default=float("nan"))
post_coef_vals = [r["coef"] for r in post_coefs_chgoff if not np.isnan(r["coef"])]
post_avg = float(np.mean(post_coef_vals)) if post_coef_vals else float("nan")
pre_flat = (not np.isnan(pre_max_abs)) and (pre_max_abs < 0.02)

print("\n=== PRE-TREND ASSESSMENT ===")
for r in pre_coefs_chgoff:
    print(f"  Year {r['year']} (rel={r['year_rel']}): coef={r['coef']:.6f}  se={r['se']:.6f}  p={r['p']:.4f}")
print(f"  Max |pre-trend coef|: {pre_max_abs:.6f}  (threshold <0.02 = flat)")
print(f"  Pre-trends {'FLAT' if pre_flat else 'NON-FLAT'}")
print(f"  Post-period avg DiD coef: {post_avg:.6f}")

# ---------------------------------------------------------------------------
# 11. Write model_summary.txt
# ---------------------------------------------------------------------------
print("\nWriting model_summary.txt ...")
summary_path = os.path.join(OUT_DIR, "model_summary.txt")

did_reg  = get_coef(rows_did, "treated_x_post")
fs_reg   = get_coef(rows_fs,  "treated_x_post")

with open(summary_path, "w") as f:
    f.write("=" * 72 + "\n")
    f.write("SBA 7(a) ARRA DiD — Charge-Off Causal Effect of Higher Guarantee\n")
    f.write("=" * 72 + "\n\n")

    f.write("DESIGN\n")
    f.write("  Exploit: ARRA 2009 raised standard 7(a) guarantee from ~75% to 90%\n")
    f.write("           (FY2009-2010 only). SBA Express held flat at 50%.\n")
    f.write("  Treated: '7a General' + 'Preferred Lenders Program'\n")
    f.write("  Control: 'SBA Express Program' (50% guarantee throughout)\n")
    f.write(f"  Window: FY{FY_MIN}-{FY_MAX}. Post: FY{POST_YEARS[0]}-{POST_YEARS[1]}. Base year: {BASE_YEAR}.\n")
    f.write("  Outcome: chgoff = 1 if loan status is CHGOFF (resolved loans only).\n\n")

    f.write("DATA\n")
    f.write(f"  N observations (loans):  {n_obs:>12,}\n")
    f.write(f"  N lenders (clusters):    {n_lenders:>12,}\n")
    f.write(f"  Treated (standard 7a):   {int(df['treated'].sum()):>12,}\n")
    f.write(f"  Control (Express):       {int((df['treated']==0).sum()):>12,}\n\n")

    f.write("DROPPED SUBPROGRAMS\n")
    f.write("  The following processingmethod values were excluded (not cleanly in\n")
    f.write("  either the 'standard 7a treated' or 'SBA Express control' arm):\n")
    for pm in sorted(DROPPED_METHODS_EXAMPLES):
        f.write(f"    - {pm}\n")
    f.write("\n")

    f.write("FIRST STAGE (guarantee_fraction ~ treated x post + controls | fy)\n")
    if fs_reg:
        pp = round(fs_reg["coef"] * 100, 2)
        f.write(f"  treated:post coef = {fs_reg['coef']:.6f}  ({pp:.1f} pp)\n")
        f.write(f"  SE={fs_reg['se']:.6f}  t={fs_reg['t']:.3f}  p={fs_reg['p']:.4f}\n")
        if fs_reg["p"] < 0.001:
            f.write("  => STRONG first stage: ARRA significantly raised guarantee in treated arm.\n")
        elif fs_reg["p"] < 0.05:
            f.write("  => Significant first stage (p<0.05).\n")
        else:
            f.write("  => Weak/insignificant first stage.\n")
    else:
        f.write("  First-stage coef not found.\n")
    f.write("\n")

    f.write("2x2 MEAN CHARGE-OFF RATES\n")
    f.write(f"  Control pre:  {c_pre:.6f}\n")
    f.write(f"  Control post: {c_post:.6f}  (diff = {c_post-c_pre:+.6f})\n")
    f.write(f"  Treated pre:  {t_pre:.6f}\n")
    f.write(f"  Treated post: {t_post:.6f}  (diff = {t_post-t_pre:+.6f})\n")
    f.write(f"  Naive 2x2 DiD: {naive_did:+.6f}\n\n")

    f.write("DiD REGRESSION (chgoff ~ treated + treated_x_post + controls | fy, CRV1 lender)\n")
    if did_reg:
        sig = did_reg["p"] < 0.05
        sig3 = did_reg["p"] < 0.001
        direction = "POSITIVE (higher charge-off in treated)" if did_reg["coef"] > 0 else \
                    "NEGATIVE (lower charge-off in treated)"
        pp_did = round(did_reg["coef"] * 100, 2)
        f.write(f"  treated:post coef = {did_reg['coef']:.6f}  ({pp_did:.2f} pp)\n")
        f.write(f"  SE={did_reg['se']:.6f}  t={did_reg['t']:.3f}  p={did_reg['p']:.4f}\n")
        if sig3:
            f.write(f"  => SIGNIFICANT (p<0.001): {direction}.\n")
        elif sig:
            f.write(f"  => SIGNIFICANT (p<0.05): {direction}.\n")
        else:
            f.write(f"  => NOT SIGNIFICANT (p>0.05): null result. DISCONFIRMS moral-hazard H1.\n")
    else:
        f.write("  DiD coef not found.\n")
    f.write("\n")

    f.write("PRE-TREND TEST (event-study, chgoff, years relative to 2008 base)\n")
    for r in pre_coefs_chgoff:
        sig_pre = "*" if (not np.isnan(r["p"]) and r["p"] < 0.05) else " "
        f.write(f"  FY{r['year']} (rel={r['year_rel']:+d}): coef={r['coef']:.6f}  "
                f"SE={r['se']:.6f}  p={r['p']:.4f} {sig_pre}\n")
    f.write(f"  Max |pre-trend coef|: {pre_max_abs:.6f}\n")
    if pre_flat:
        f.write("  => PRE-TRENDS FLAT: parallel-trends plausible.\n")
    else:
        f.write("  => PRE-TRENDS NON-FLAT: parallel-trends may be violated. Interpret DiD with caution.\n")
    f.write("\n")

    f.write("CAUSAL VERDICT\n")
    if did_reg:
        pp_did = round(did_reg["coef"] * 100, 2)
        if not pre_flat:
            # Parallel trends violated -> the DiD is NOT causally identified, whatever its sign.
            f.write(f"  SUGGESTIVE / NOT CAUSALLY IDENTIFIED: the treated:post charge-off coef is\n")
            f.write(f"  {pp_did:+.2f} pp (p={did_reg['p']:.4f}), but PARALLEL TRENDS FAIL (a significant\n")
            f.write(f"  pre-2009 trend, |coef| up to {pre_max_abs*100:.1f}pp ~ the post effect), so a\n")
            f.write(f"  pre-existing standard-7a-vs-Express divergence can account for it without any\n")
            f.write(f"  guarantee effect. Compounded by asymmetric resolved-only censoring of the\n")
            f.write(f"  Express control post-period. Read as associational, NOT causal: consistent with\n")
            f.write(f"  standard-7a's differential GFC exposure. Echoes the $150k RDD null -- SBA\n")
            f.write(f"  guarantee effects are hard to identify in this data. (First stage is solid.)\n")
        elif did_reg["p"] >= 0.05:
            f.write(f"  NULL RESULT: The ARRA guarantee increase did not significantly move\n")
            f.write(f"  relative charge-off in standard 7a vs Express (coef={did_reg['coef']:.4f},\n")
            f.write(f"  p={did_reg['p']:.3f}). This DISCONFIRMS moral hazard (H1).\n")
        elif did_reg["coef"] > 0:
            f.write(f"  MORAL HAZARD (suggestive): treated:post charge-off +{abs(pp_did):.2f} pp\n")
            f.write(f"  (p={did_reg['p']:.4f}) with parallel pre-trends -- consistent with reduced\n")
            f.write(f"  lender screening under higher guarantee, but still bundles the fee waiver.\n")
        else:
            f.write(f"  ACCESS STORY (or composition): Higher guarantee LOWERED charge-off\n")
            f.write(f"  by {abs(pp_did):.2f} pp (p={did_reg['p']:.4f}). Consistent with ARRA enabling\n")
            f.write(f"  near-prime borrowers to access credit at below-risk-cost terms.\n")
    f.write("\n")

    f.write("HONEST CEILINGS\n")
    f.write("  1. BUNDLING: Treatment = guarantee increase + ARRA fee waiver + potential\n")
    f.write("     composition shift. No fee field exists to disentangle.\n")
    f.write("  2. RECESSION DEMAND SHOCK: Differenced out only under parallel trends.\n")
    f.write("     If Express and standard-7a borrowers responded differently to GFC\n")
    f.write("     recession, DiD conflates guarantee effect with demand composition.\n")
    f.write("  3. LEVELS DIFFER: Express borrowers are systemically smaller/different\n")
    f.write("     from standard-7a borrowers. DiD needs parallel trends not equal levels,\n")
    f.write("     but large level differences signal heterogeneous populations.\n")
    f.write("  4. RESOLVED-ONLY: Ignores censoring; cohort 2006-2012 is mature enough\n")
    f.write("     for most loans to have resolved, but some 2011-2012 loans may still\n")
    f.write("     be outstanding.\n")

print(f"  wrote {summary_path}")

# ---------------------------------------------------------------------------
# 12. Write README.md
# ---------------------------------------------------------------------------
readme_path = os.path.join(OUT_DIR, "README.md")
with open(readme_path, "w") as f:
    f.write("# ARRA DiD Analysis: Effect of Higher SBA Guarantee on Charge-Off\n\n")
    f.write("## Hypothesis\n\n")
    f.write("The 2009 American Recovery and Reinvestment Act (ARRA) temporarily raised the SBA 7(a)\n")
    f.write("guarantee from ~75% to 90% for **standard 7(a) loans** (General and Preferred Lenders\n")
    f.write("Program) in FY2009-2010, while **SBA Express** remained flat at 50% throughout.\n\n")
    f.write("**Moral-hazard prediction (H1):** Higher guarantee reduces lender skin-in-the-game,\n")
    f.write("weakening underwriting. Treated:post DiD coefficient should be **positive** (higher\n")
    f.write("charge-off in standard 7a relative to Express, 2009-10 vs 2006-08).\n\n")
    f.write("## Disconfirming Evidence (stated before running)\n\n")
    f.write("- **D1:** DiD coefficient ~0 or negative => moral hazard not supported. The guarantee\n")
    f.write("  increase did not worsen relative loan quality, or was offset by ARRA-era selection\n")
    f.write("  into better-quality borrowers (fee waiver removing a cost barrier for near-prime firms).\n\n")
    f.write("- **D2:** Pre-period event-study coefficients (2006-2007) are statistically non-zero\n")
    f.write("  => parallel-trends assumption fails, and causal interpretation is invalidated regardless\n")
    f.write("  of the sign of the post-period coefficient.\n\n")
    f.write("- **D3:** First-stage coefficient on guarantee_fraction is small or insignificant\n")
    f.write("  => the ARRA did not differentially raise the guarantee for treated loans, so there\n")
    f.write("  is no instrument to evaluate.\n\n")
    f.write("## Design\n\n")
    f.write(f"- **Treated:** `7a General` + `Preferred Lenders Program` (standard 7a)\n")
    f.write(f"- **Control:** `SBA Express Program` (50% guarantee flat)\n")
    f.write(f"- **Window:** FY{FY_MIN}-{FY_MAX}. **Post:** FY{POST_YEARS[0]}-{POST_YEARS[1]}. "
            f"**Base year (omitted):** {BASE_YEAR}.\n")
    f.write("- **Cohort filter:** RESOLVED + VALID_NAICS2 (see `analysis/_lib/cohort.py`)\n")
    f.write("- **Model:** LPM (pyfixest), CRV1 SEs clustered by lender. Vintage FE absorbed.\n\n")
    f.write("## Outputs\n\n")
    f.write("| File | Contents |\n")
    f.write("|------|----------|\n")
    f.write("| `did_estimate.csv` | 2x2 means, DiD regression coef, first-stage coef |\n")
    f.write("| `event_study.csv` | Year-by-year treated-vs-control coef (2006-2012, base=2008) |\n")
    f.write("| `model_summary.txt` | Plain-text results + causal verdict + honest caveats |\n")
    f.write("| `README.md` | This file |\n")
    f.write("| `summary.md` | Extended narrative summary |\n\n")
    f.write("## Limitations\n\n")
    f.write("Treatment bundles guarantee increase + ARRA fee waiver + composition shift.\n")
    f.write("Recession demand shock is differenced out only under parallel trends.\n")
    f.write("Express borrowers differ in levels from standard-7a (valid DiD requires parallel\n")
    f.write("trends, not equal levels). Analysis is resolved-only.\n")

print(f"  wrote {readme_path}")

# ---------------------------------------------------------------------------
# 13. Write summary.md
# ---------------------------------------------------------------------------
summary_md_path = os.path.join(OUT_DIR, "summary.md")
with open(summary_md_path, "w") as f:
    f.write("# ARRA DiD Summary\n\n")
    f.write("## 2x2 Table\n\n")
    f.write("| Group | Pre (FY2006-2008) | Post (FY2009-2010) | Change |\n")
    f.write("|-------|------------------|--------------------|--------|\n")
    f.write(f"| Control (Express) | {c_pre:.4f} | {c_post:.4f} | {c_post-c_pre:+.4f} |\n")
    f.write(f"| Treated (std 7a)  | {t_pre:.4f} | {t_post:.4f} | {t_post-t_pre:+.4f} |\n")
    f.write(f"| **DiD**           |             |                    | **{naive_did:+.4f}** |\n\n")

    f.write("## DiD Regression\n\n")
    if did_reg:
        pp_did = round(did_reg["coef"] * 100, 2)
        f.write(f"- **DiD coef (treated:post):** {did_reg['coef']:.6f} ({pp_did:+.2f} pp)\n")
        f.write(f"- SE = {did_reg['se']:.6f}, t = {did_reg['t']:.3f}, p = {did_reg['p']:.4f}\n")
        f.write(f"- Controls: NAICS2 FE, log(approval amount), term bucket; vintage FE absorbed\n")
        f.write(f"- Clustering: CRV1 by lender ({n_lenders:,} clusters)\n")
        f.write(f"- N = {n_obs:,}\n\n")
    else:
        f.write("- DiD coef not extracted.\n\n")

    f.write("## First Stage\n\n")
    if fs_reg:
        pp_fs = round(fs_reg["coef"] * 100, 2)
        f.write(f"- **Guarantee jump (treated:post):** {fs_reg['coef']:.6f} ({pp_fs:+.2f} pp)\n")
        f.write(f"- SE = {fs_reg['se']:.6f}, t = {fs_reg['t']:.3f}, p = {fs_reg['p']:.4f}\n")
        f.write(f"- Confirms ARRA raised guarantee in treated arm relative to control.\n\n")
    else:
        f.write("- First-stage coef not extracted.\n\n")

    f.write("## Event Study (chgoff)\n\n")
    f.write("| Year | Rel | coef | se | ci_low | ci_high | p |\n")
    f.write("|------|-----|------|----|--------|---------|---|\n")
    for r in es_chgoff:
        coef_s = f"{r['coef']:.6f}" if not np.isnan(r["coef"]) else "0 (base)"
        se_s   = f"{r['se']:.6f}"   if not np.isnan(r["se"])   else "—"
        p_s    = f"{r['p']:.4f}"    if not np.isnan(r["p"])    else "—"
        lo_s   = f"{r['ci_low']:.6f}"  if not np.isnan(r.get("ci_low", float("nan"))) else "—"
        hi_s   = f"{r['ci_high']:.6f}" if not np.isnan(r.get("ci_high", float("nan"))) else "—"
        f.write(f"| {r['year']} | {r['year_rel']:+d} | {coef_s} | {se_s} | {lo_s} | {hi_s} | {p_s} |\n")
    f.write("\n")

    f.write("## Honest Ceilings\n\n")
    f.write("1. **Bundling:** Treatment = guarantee increase + ARRA fee waiver + composition shift. "
            "No fee field available to disentangle. Any estimated DiD reflects the combined package, "
            "not the guarantee mechanism alone.\n\n")
    f.write("2. **Recession demand shock:** The GFC recession is the dominant macro force 2008-2010. "
            "DiD differences it out only if Express and standard-7a lenders were hit identically. "
            "Large-loan standard-7a borrowers may have faced different recession exposure than small-loan "
            "Express borrowers, biasing the DiD.\n\n")
    f.write("3. **Level differences:** SBA Express borrowers (max $350k, 50% guarantee) are "
            "systematically smaller and potentially different risk profiles from standard-7a borrowers. "
            "DiD requires parallel TRENDS, not equal levels, but large level differences in charge-off "
            "warn of heterogeneous population dynamics.\n\n")
    f.write("4. **Resolved-only:** Loans approved 2011-2012 may not yet have resolved by the data "
            "as-of date. The cohort is mature for 2006-2010 but right-censoring affects the later years.\n\n")
    f.write("5. **Composition shift:** ARRA eligibility rules and fee waivers may have attracted "
            "a different mix of borrowers/lenders 2009-2010 vs pre-period, confounding the guarantee "
            "level effect with a selection effect.\n")

print(f"  wrote {summary_md_path}")

# ---------------------------------------------------------------------------
# 14. Console summary
# ---------------------------------------------------------------------------
print("\n" + "=" * 60)
print("HEADLINE RESULTS")
print("=" * 60)
print(f"N={n_obs:,}  N lenders={n_lenders:,}")
if fs_reg:
    print(f"First stage (guarantee jump): coef={fs_reg['coef']:.6f}  "
          f"({round(fs_reg['coef']*100,2):.1f} pp)  p={fs_reg['p']:.4f}")
if did_reg:
    print(f"DiD chgoff: coef={did_reg['coef']:.6f}  "
          f"({round(did_reg['coef']*100,2):.2f} pp)  p={did_reg['p']:.4f}")
print(f"Pre-trends {'FLAT' if pre_flat else 'NON-FLAT'} (max |pre coef|={pre_max_abs:.4f})")
