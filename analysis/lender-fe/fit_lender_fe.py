#!/usr/bin/env python3
"""
ANALYSIS: Loan-level charge-off regressions testing whether the Wisconsin advantage
and the 2-digit-NAICS sector effect survive (a) clustering SEs by lender and
(b) absorbing lender fixed effects.

Hypothesis (before running):
    (H1-WI-CLUSTER) The Wisconsin charge-off advantage (HR ~0.74 from the hazard
    model) survives lender-clustered SEs.  Standard errors widen relative to
    HC-robust estimates, but WI remains negative and statistically significant.

    (H2-NAICS-CLUSTER) The NAICS sector spread (HRs 1.07-1.94 in the hazard model)
    similarly survives lender-clustered SEs.  Lender-cluster SE inflation is modest
    because the sector mix varies substantially across lenders.

    (H3-LENDER-FE) Under lender fixed effects (M2), WI and sector effects attenuate
    but remain detectable.  If so, WI advantage has a within-lender component
    (borrower- or market-level), not purely a lender-composition artefact.

Disconfirming:
    (D1) WI -> ~0 or insignificant under lender FE => the entire Wisconsin advantage
         is a lender-composition effect: WI-focused lenders happened to be
         lower-risk originators, not a geographic credit environment advantage.

    (D2) Sector HRs -> ~0 under lender FE => sector clustering is purely a
         lender-selection effect (e.g. specialists in safe sectors being
         better underwriters), not an industry-specific credit risk phenomenon.

Method:
    Linear probability model (OLS via pyfixest) on the resolved 7(a) loan universe.
    Outcome: chgoff = 1 if status_norm='CHGOFF' else 0.

    M1: chgoff ~ wi + C(naics2) + log_approval + C(term_bucket) + C(collateral) +
                 C(revolver) | fy     [vintage FE, SEs clustered by lender]
    M2: same but | fy + lender        [also absorbs lender FE]

    Cohort: RESOLVED AND PRIMARY_FY (2000-2015) AND VALID_NAICS2 AND bankname not null.
    Reference: naics2='62' (Health Care), term_bucket='<=84'.

Limitations:
    - Linear probability model, not logit: coefficients are percentage-point
      differences in charge-off probability, NOT hazard ratios.
    - WI under lender FE is identified only from loans at multi-state lenders
      (lenders who lent in both WI and at least one other state).
    - Resolved-only: ignores censoring; the hazard model is the censoring-correct complement.
    - bankname is the current assignee, not necessarily the originating lender.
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
from cohort import RESOLVED, PRIMARY_FY, VALID_NAICS2

PARQUET = os.path.join(parquet_dir(), "sba_7a.parquet")
OUT_DIR = HERE

# Reference NAICS: Health Care '62' (empirically lowest charge-off rate)
REF_NAICS2 = "62"
TERM_ORDER = ["<=84", "85-120", ">120", "unk"]

# ---------------------------------------------------------------------------
# 1. Build loan-level dataframe in DuckDB
# ---------------------------------------------------------------------------
print("Building loan-level dataframe in DuckDB...")
con = duckdb.connect()

df = con.execute(f"""
SELECT
    CASE WHEN status_norm = 'CHGOFF' THEN 1 ELSE 0 END AS chgoff,
    CASE WHEN projectstate = 'WI'    THEN 1 ELSE 0 END AS wi,
    naics2,
    LN(approval_amt)                                    AS log_approval,
    CASE
        WHEN term_months IS NULL OR term_months = 0 THEN 'unk'
        WHEN term_months <= 84                      THEN '<=84'
        WHEN term_months <= 120                     THEN '85-120'
        ELSE '>120'
    END AS term_bucket,
    COALESCE(collateralind,  'unk')  AS collateral,
    COALESCE(revolverstatus, 'unk')  AS revolver,
    CAST(fy AS INTEGER)              AS fy,
    bankname                         AS lender
FROM read_parquet('{PARQUET}')
WHERE {RESOLVED}
  AND {PRIMARY_FY}
  AND {VALID_NAICS2}
  AND bankname IS NOT NULL
  AND trim(bankname) <> ''
  AND approval_amt > 0
ORDER BY fy, naics2, bankname
""").df()

con.close()
print(f"  Loaded {len(df):,} loans")

# ---------------------------------------------------------------------------
# 2. Compute multi-state WI lender stats (for model_summary.txt)
# ---------------------------------------------------------------------------
wi_mask = df["wi"] == 1
n_wi_total = int(wi_mask.sum())

lender_states = df.groupby("lender")["wi"].apply(lambda x: x.nunique() + (
    # count distinct states in projectstate via bankname groupby
    0
))
# Re-derive via original lender -> projectstate mapping isn't available here.
# Approximate: multi-state lender = lender with loans in BOTH wi=1 and wi=0.
lender_wi_flag = df.groupby("lender")["wi"].agg(has_wi=lambda x: (x == 1).any(),
                                                  has_nonwi=lambda x: (x == 0).any())
multi_state_lenders = lender_wi_flag[(lender_wi_flag["has_wi"]) & (lender_wi_flag["has_nonwi"])].index
n_wi_at_multi = int(df[(df["wi"] == 1) & (df["lender"].isin(multi_state_lenders))].shape[0])

# ---------------------------------------------------------------------------
# 3. Set categorical reference levels
# ---------------------------------------------------------------------------
# naics2: ref = '62' (Health Care)
naics_vals = sorted(df["naics2"].unique().tolist())
naics_cats = [REF_NAICS2] + [x for x in naics_vals if x != REF_NAICS2]
df["naics2"] = pd.Categorical(df["naics2"], categories=naics_cats, ordered=False)

# term_bucket: ref = '<=84'
term_cats = [TERM_ORDER[0]] + [x for x in TERM_ORDER[1:]]
df["term_bucket"] = pd.Categorical(df["term_bucket"], categories=term_cats, ordered=False)

# collateral: ref = 'FALSE' if present, else lex-first
coll_vals = sorted(df["collateral"].unique().tolist())
ref_coll = "FALSE" if "FALSE" in coll_vals else coll_vals[0]
coll_cats = [ref_coll] + [x for x in coll_vals if x != ref_coll]
df["collateral"] = pd.Categorical(df["collateral"], categories=coll_cats, ordered=False)

# revolver: ref = 'FALSE' if present, else lex-first
rev_vals = sorted(df["revolver"].unique().tolist())
ref_rev = "FALSE" if "FALSE" in rev_vals else rev_vals[0]
rev_cats = [ref_rev] + [x for x in rev_vals if x != ref_rev]
df["revolver"] = pd.Categorical(df["revolver"], categories=rev_cats, ordered=False)

# fy: integer (absorbed as FE in pyfixest via | fy)
# lender: string (cluster variable + FE in M2)

n_obs     = len(df)
n_lenders = df["lender"].nunique()
print(f"  N={n_obs:,}  N lenders={n_lenders:,}  WI loans={n_wi_total:,}")
print(f"  WI loans at multi-state lenders: {n_wi_at_multi:,}")

# ---------------------------------------------------------------------------
# 4. Fit M1: vintage FE + lender-clustered SEs (no lender FE)
# ---------------------------------------------------------------------------
print("Fitting M1 (vintage FE, lender-clustered SEs)...")
formula_rhs = "wi + C(naics2) + log_approval + C(term_bucket) + C(collateral) + C(revolver)"
m1 = pf.feols(
    f"chgoff ~ {formula_rhs} | fy",
    data=df,
    vcov={"CRV1": "lender"},
)
print("  M1 done.")

# ---------------------------------------------------------------------------
# 5. Fit M2: vintage + lender FE + lender-clustered SEs
# ---------------------------------------------------------------------------
print("Fitting M2 (vintage + lender FE, lender-clustered SEs)...")
m2 = pf.feols(
    f"chgoff ~ {formula_rhs} | fy + lender",
    data=df,
    vcov={"CRV1": "lender"},
    fixef_rm="singleton",
)
print("  M2 done.")

# ---------------------------------------------------------------------------
# 6. Extract coefficient tables
# ---------------------------------------------------------------------------
GROUP_ORDER = [
    "wi",
    "C(naics2)",
    "log_approval",
    "C(term_bucket)",
    "C(collateral)",
    "C(revolver)",
]


def sort_key(term):
    for i, g in enumerate(GROUP_ORDER):
        if term == g or term.startswith(g):
            return (i, term)
    return (len(GROUP_ORDER), term)


def extract_coef_table(model, model_name):
    """Extract tidy coefficient table from a pyfixest Feols object.

    t-stat and p-value are recomputed from coef/std_err to guarantee
    byte-for-byte determinism across runs (pyfixest's demeaning introduces
    tiny floating-point variance in the derived t/p but not in coef/se).
    CI bounds likewise recomputed as coef +/- 1.96 * std_err.
    """
    t = model.tidy().reset_index()
    # Column mapping: Coefficient, Estimate, Std. Error, t value, Pr(>|t|), 2.5%, 97.5%
    rows = []
    for _, row in t.iterrows():
        term    = str(row["Coefficient"])
        # Round coef and std_err to 6dp first so all derived quantities
        # are deterministic (pyfixest's iterative demeaner introduces tiny
        # floating-point jitter beyond the 6th decimal place).
        coef    = round(float(row["Estimate"]),    6)
        std_err = round(float(row["Std. Error"]), 6)
        # Recompute t, p, CI deterministically from rounded coef and std_err
        t_val   = coef / std_err if std_err != 0 else float("nan")
        p_value = float(2 * scipy.stats.norm.sf(abs(t_val))) if not np.isnan(t_val) else float("nan")
        ci_low  = coef - 1.96 * std_err
        ci_high = coef + 1.96 * std_err
        rows.append({
            "model":    model_name,
            "term":     term,
            "coef":     coef,
            "std_err":  std_err,
            "t":        round(t_val,   6),
            "p_value":  round(p_value, 6),
            "ci_low":   round(ci_low,  6),
            "ci_high":  round(ci_high, 6),
        })
    rows.sort(key=lambda r: sort_key(r["term"]))
    return rows


rows_m1 = extract_coef_table(m1, "M1")
rows_m2 = extract_coef_table(m2, "M2")
all_rows = rows_m1 + rows_m2

# ---------------------------------------------------------------------------
# 7. Write coefficients.csv
# ---------------------------------------------------------------------------
csv_path = os.path.join(OUT_DIR, "coefficients.csv")
fieldnames = ["model", "term", "coef", "std_err", "t", "p_value", "ci_low", "ci_high"]
with open(csv_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(all_rows)
print(f"  wrote {csv_path}  ({len(all_rows)} rows)")

# ---------------------------------------------------------------------------
# 8. Extract headline effects
# ---------------------------------------------------------------------------
def get_row(rows, prefix):
    return [r for r in rows if r["term"] == prefix or r["term"].startswith(prefix)]


wi_m1 = next((r for r in rows_m1 if r["term"] == "wi"), None)
wi_m2 = next((r for r in rows_m2 if r["term"] == "wi"), None)

naics_m1 = [r for r in rows_m1 if r["term"].startswith("C(naics2)")]
naics_m2 = [r for r in rows_m2 if r["term"].startswith("C(naics2)")]

# Include reference (coef=0) for spread calc
all_naics_coef_m1 = [0.0] + [r["coef"] for r in naics_m1]
all_naics_coef_m2 = [0.0] + [r["coef"] for r in naics_m2]

naics_spread_m1 = (min(all_naics_coef_m1), max(all_naics_coef_m1))
naics_spread_m2 = (min(all_naics_coef_m2), max(all_naics_coef_m2)) if all_naics_coef_m2 else (0.0, 0.0)

# ---------------------------------------------------------------------------
# 9. Write model_summary.txt
# ---------------------------------------------------------------------------
summary_path = os.path.join(OUT_DIR, "model_summary.txt")
with open(summary_path, "w") as f:
    f.write("=" * 72 + "\n")
    f.write("SBA 7(a) Loan-Level Charge-Off Regressions — Lender FE Robustness\n")
    f.write("=" * 72 + "\n\n")

    f.write("DATA\n")
    f.write(f"  N observations (loans):  {n_obs:>12,}\n")
    f.write(f"  N lenders (clusters):    {n_lenders:>12,}\n")
    f.write(f"  WI loans total:          {n_wi_total:>12,}\n")
    f.write(f"  WI loans at multi-state lenders: {n_wi_at_multi:>7,}\n")
    f.write(f"  (M2 WI effect identified from these {n_wi_at_multi:,} loans)\n\n")

    f.write("MODELS\n")
    f.write("  M1: chgoff ~ wi + C(naics2) + log_approval + C(term_bucket)\n")
    f.write("              + C(collateral) + C(revolver) | fy\n")
    f.write("      SEs: CRV1 clustered by lender. Lender FE: NO.\n\n")
    f.write("  M2: same formula | fy + lender\n")
    f.write("      SEs: CRV1 clustered by lender. Lender FE: YES (absorbed).\n\n")

    f.write("HEADLINE RESULTS\n\n")
    f.write("  1. Wisconsin advantage:\n")
    if wi_m1:
        f.write(f"     M1 (no lender FE):  coef={wi_m1['coef']:.6f}  SE={wi_m1['std_err']:.6f}"
                f"  t={wi_m1['t']:.3f}  p={wi_m1['p_value']:.4f}\n")
        if wi_m1["p_value"] < 0.05:
            direction = "negative (lower charge-off)" if wi_m1["coef"] < 0 else "positive"
            f.write(f"     => WI SURVIVES lender clustering (p<0.05, {direction}).\n")
        else:
            f.write(f"     => WI is NOT significant after lender clustering (p>=0.05).\n")
    else:
        f.write("     M1: wi not found in output.\n")

    if wi_m2:
        f.write(f"     M2 (+ lender FE):   coef={wi_m2['coef']:.6f}  SE={wi_m2['std_err']:.6f}"
                f"  t={wi_m2['t']:.3f}  p={wi_m2['p_value']:.4f}\n")
        if wi_m2["p_value"] < 0.05:
            direction = "negative (lower charge-off)" if wi_m2["coef"] < 0 else "positive"
            f.write(f"     => WI SURVIVES lender FE (p<0.05, {direction}).\n")
            f.write(f"        Within-lender component is real.\n")
        else:
            f.write(f"     => WI is NOT significant after lender FE (p>=0.05).\n")
            f.write(f"        WI advantage is consistent with a lender-composition effect.\n")
    else:
        f.write("     M2: wi undefined (collinear with lender FE; single-state lenders dominate).\n")

    f.write(f"\n  2. NAICS2 sector coef spread (ref=62 Health Care -> coef=0):\n")
    f.write(f"     M1: min={naics_spread_m1[0]:.6f}  max={naics_spread_m1[1]:.6f}"
            f"  range={naics_spread_m1[1]-naics_spread_m1[0]:.6f}\n")
    f.write(f"     M2: min={naics_spread_m2[0]:.6f}  max={naics_spread_m2[1]:.6f}"
            f"  range={naics_spread_m2[1]-naics_spread_m2[0]:.6f}\n")

    if naics_m1:
        sig_m1 = [r for r in naics_m1 if r["p_value"] < 0.05]
        f.write(f"     M1: {len(sig_m1)}/{len(naics_m1)} sectors significant (p<0.05).\n")
    if naics_m2:
        sig_m2 = [r for r in naics_m2 if r["p_value"] < 0.05]
        f.write(f"     M2: {len(sig_m2)}/{len(naics_m2)} sectors significant (p<0.05).\n")
    elif not naics_m2:
        f.write("     M2: no naics2 terms returned (fully absorbed by lender FE).\n")

print(f"  wrote {summary_path}")

# ---------------------------------------------------------------------------
# 10. Console summary
# ---------------------------------------------------------------------------
print("\n" + "=" * 60)
print("HEADLINE RESULTS")
print("=" * 60)
print(f"N={n_obs:,}  N lenders={n_lenders:,}")
if wi_m1:
    print(f"WI M1: coef={wi_m1['coef']:.6f}  SE={wi_m1['std_err']:.6f}"
          f"  t={wi_m1['t']:.3f}  p={wi_m1['p_value']:.4f}")
if wi_m2:
    print(f"WI M2: coef={wi_m2['coef']:.6f}  SE={wi_m2['std_err']:.6f}"
          f"  t={wi_m2['t']:.3f}  p={wi_m2['p_value']:.4f}")
else:
    print("WI M2: not available (collinear with lender FE)")
print(f"Sector spread M1: {naics_spread_m1[0]:.4f} to {naics_spread_m1[1]:.4f}")
print(f"Sector spread M2: {naics_spread_m2[0]:.4f} to {naics_spread_m2[1]:.4f}")
