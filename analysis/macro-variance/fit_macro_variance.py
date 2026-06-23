#!/usr/bin/env python3
"""
ANALYSIS: Macro-variance decomposition — what share of the vintage fixed-effect
variance in SBA 7(a) charge-off is explained by MEASURED macro covariates
(local HPI shock + state unemployment + state GDP)?

This is an R^2 ladder that gives a MECHANISM for the 'vintage dominates' finding
(analysis/vintage-vs-industry: approval-year FE explain ~12x the variance of sector).

Hypothesis (before running):
    (H-MACRO-MECHANISM) Measured local macro covariates (dHPI_3yr = 3-year forward
    county/MSA HPI change; dUR_3yr = 3-year forward state unemployment change;
    gdp_state = state GDP) account for a SUBSTANTIAL share (>40%) of the variance
    that raw vintage (approval-year) fixed effects explain.  If true, the 'vintage
    dominates' finding reflects a measurable macro mechanism: the year of origination
    predicts charge-off primarily because macro conditions at origination — and
    realized over the loan life — differ across cohorts in ways that measured
    local-shock variables capture.

    Confirmation threshold: (R2_M3 - R2_M1) / (R2_M2 - R2_M1) >= 0.40

Disconfirming:
    (D-NON-MACRO-VINTAGE) If measured macro explains LITTLE of the vintage FE
    variance (<40%), the approval-year fixed effect is carrying a large non-macro
    component: SBA policy shifts, national credit-condition cycles, cohort-level
    borrower-quality selection, secular trends in guarantee standards, or crisis
    dynamics not captured by county/MSA HPI + state UR + state GDP.  This would
    confirm that 'vintage dominates' is real and PRIMARILY NON-MACRO in origin —
    the vintage FE is absorbing something structural, not just local economic cycles.

    Honest ceiling caveats:
    * dHPI_3yr is a REALIZED post-origination forward shock, not an ex-ante predictor.
      This decomposition is descriptive — 'what co-moves with measured macro' — not
      a clean causal estimate.  We expect upward bias vs true macro causal share.
    * ur_state / gdp_state are state-level; within-state geographic variation is not
      captured.
    * Vintage FE absorbs EVERYTHING that varies by cohort: national credit conditions,
      SBA policy changes, lender selection into program, secular default trends.  Macro
      covariates are a SUBSET.  So even a correctly-specified model will show a residual
      non-macro vintage component.
    * LPM on resolved-only loans (ignores censoring).
    * Macro covariates explain charge-off *level* variance across vintages; the full
      ceiling is R2(M2) which includes all cohort-level variation.

Method:
    OLS (LPM) via pyfixest on resolved SBA 7(a) loans, FY2000-2015, valid 2-digit
    NAICS, non-null dHPI_3yr (IDENTICAL sample across all four models).

    Baseline controls: log_approval + C(term_bucket) + C(collateral) + C(revolver) + C(naics2)
    (note: C(naics2) is included in ALL models — this is about vintage, not sector)

    M1 = chgoff ~ log_approval + C(term_bucket) + C(collateral) + C(revolver) + C(naics2)
    M2 = M1 + C(fy)
         [raw vintage FE — the ceiling: this is what vintage explains net of controls]
    M3 = M1 + dHPI_3yr + dUR_3yr + gdp_state + C(naics2):dHPI_3yr + C(naics2):dUR_3yr
         [measured macro, NO fy FE — how much of the vintage pattern do observed shocks explain?]
    M4 = M3 + C(fy)
         [residual vintage FE beyond measured macro — is there still unexplained cohort variation?]

    R^2 ladder (OLS R^2):
      M1 -> M2: increment = raw vintage FE (the phenomenon from vintage-vs-industry)
      M1 -> M3: increment = measured macro contribution (no FE)
      M3 -> M4: residual vintage beyond macro
      Share = (R2(M3) - R2(M1)) / (R2(M2) - R2(M1))
      Residual = R2(M4) - R2(M3)

    R^2 via pyfixest: r2() method (within-R^2 when FEs present; overall R^2 for
    pure OLS models M1 and M3).

    Determinism: round R^2 values to 8dp for CSV output.
"""
import os
import sys
import csv
import duckdb
import pandas as pd
import numpy as np
import pyfixest as pf

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
from paths import parquet_dir
from cohort import RESOLVED, PRIMARY_FY, VALID_NAICS2

PARQUET       = os.path.join(parquet_dir(), "sba_7a.parquet")
GEO_PARQUET   = os.path.join(parquet_dir(), "geo_crosswalk.parquet")
MACRO_PARQUET = os.path.join(parquet_dir(), "macro_panel.parquet")
OUT_DIR       = HERE

TERM_ORDER = ["<=84", "85-120", ">120", "unk"]
REF_NAICS2 = "62"

# ---------------------------------------------------------------------------
# 1. Load loan-level data with geo + macro joins
#    (identical join pattern to analysis/macro-mechanism/fit_macro_mechanism.py)
#    Also pull ur_state and gdp_state from macro_panel.
# ---------------------------------------------------------------------------
print("Loading loan-level data with geo + macro joins...")
con = duckdb.connect()

df = con.execute(f"""
SELECT
    CASE WHEN l.status_norm = 'CHGOFF' THEN 1 ELSE 0 END  AS chgoff,
    l.naics2,
    CAST(l.fy AS INTEGER)                                   AS fy,
    LN(l.approval_amt)                                      AS log_approval,
    CASE
        WHEN l.term_months IS NULL OR l.term_months = 0 THEN 'unk'
        WHEN l.term_months <= 84                        THEN '<=84'
        WHEN l.term_months <= 120                       THEN '85-120'
        ELSE '>120'
    END AS term_bucket,
    COALESCE(l.collateralind,  'unk')  AS collateral,
    COALESCE(l.revolverstatus, 'unk')  AS revolver,
    m.dHPI_3yr,
    m.dUR_3yr,
    m.ur_state,
    m.gdp_state
FROM read_parquet('{PARQUET}') l
JOIN read_parquet('{GEO_PARQUET}') g
  ON upper(trim(l.projectstate))  = g.projectstate
 AND upper(trim(l.projectcounty)) = g.projectcounty
JOIN read_parquet('{MACRO_PARQUET}') m
  ON g.fips5 = m.fips5
 AND CAST(l.fy AS INTEGER) = m.year
WHERE {RESOLVED}
  AND {PRIMARY_FY}
  AND {VALID_NAICS2}
  AND l.approval_amt > 0
  AND m.dHPI_3yr IS NOT NULL
ORDER BY l.fy, l.naics2
""").df()

con.close()
print(f"  Loaded {len(df):,} loans (dHPI_3yr non-null)")

# Drop rows missing gdp_state or ur_state (for identical sample across all models)
n_before = len(df)
df = df.dropna(subset=["dHPI_3yr", "dUR_3yr", "ur_state", "gdp_state"])
n_after = len(df)
print(f"  After dropping missing macro covariates: {n_after:,} (dropped {n_before - n_after:,})")

# ---------------------------------------------------------------------------
# 2. Set categorical reference levels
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

N = len(df)
print(f"  Final sample N = {N:,}")

# ---------------------------------------------------------------------------
# 3. Define model formulas
#    IMPORTANT: gdp_state (not dGDP) is used as a level covariate alongside
#    dHPI_3yr and dUR_3yr per the brief specification.
#    The models use pyfixest's | notation for fixed effects (M2, M4 only).
#    M1 and M3 are pure OLS (no FE) to get clean R^2 comparisons.
# ---------------------------------------------------------------------------
CONTROLS  = "log_approval + C(term_bucket) + C(collateral) + C(revolver) + C(naics2)"
MACRO_VARS = "dHPI_3yr + dUR_3yr + gdp_state + C(naics2):dHPI_3yr + C(naics2):dUR_3yr"

FML_M1 = f"chgoff ~ {CONTROLS}"
FML_M2 = f"chgoff ~ {CONTROLS} | fy"
FML_M3 = f"chgoff ~ {CONTROLS} + {MACRO_VARS}"
FML_M4 = f"chgoff ~ {CONTROLS} + {MACRO_VARS} | fy"

# ---------------------------------------------------------------------------
# 4. Fit all four models on the IDENTICAL sample
# ---------------------------------------------------------------------------
print("\nFitting M1 (baseline controls, no vintage FE, no macro)...")
m1 = pf.feols(FML_M1, data=df, vcov="iid")
print("  M1 done.")

print("Fitting M2 (M1 + vintage FE)...")
m2 = pf.feols(FML_M2, data=df, vcov="iid")
print("  M2 done.")

print("Fitting M3 (M1 + measured macro, no vintage FE)...")
m3 = pf.feols(FML_M3, data=df, vcov="iid")
print("  M3 done.")

print("Fitting M4 (M3 + vintage FE)...")
m4 = pf.feols(FML_M4, data=df, vcov="iid")
print("  M4 done.")

# ---------------------------------------------------------------------------
# 5. Extract R^2 values
#    For pure OLS models (M1, M3): r2() returns the overall R^2 (no FE demeaning).
#    For FE models (M2, M4): use r2(type="ar2") = 'adjusted within R^2', or
#    better: r2(type="r2") which pyfixest may report as within-R^2.
#    To ensure comparability for the R^2 ladder we use the OVERALL (non-within)
#    R^2 for all four models, computed manually as 1 - SS_res/SS_tot.
# ---------------------------------------------------------------------------
def overall_r2(model, y_true):
    """Compute overall OLS R^2 = 1 - SS_res/SS_tot from model residuals.

    For FE models, pyfixest's within-R^2 is not directly comparable to the
    OLS R^2 from M1/M3.  We compute the overall R^2 using actual fitted values
    (which include the FE contribution via predict()).
    """
    y = np.array(y_true, dtype=float)
    y_hat = model.predict()
    ss_res = np.sum((y - y_hat) ** 2)
    ss_tot = np.sum((y - y.mean()) ** 2)
    return 1.0 - ss_res / ss_tot


y_true = df["chgoff"].values

r2_m1 = overall_r2(m1, y_true)
r2_m2 = overall_r2(m2, y_true)
r2_m3 = overall_r2(m3, y_true)
r2_m4 = overall_r2(m4, y_true)

# Round to 8dp for determinism
r2_m1 = round(r2_m1, 8)
r2_m2 = round(r2_m2, 8)
r2_m3 = round(r2_m3, 8)
r2_m4 = round(r2_m4, 8)

print(f"\nR^2 ladder:")
print(f"  M1 (controls + naics2):           R^2 = {r2_m1:.6f}")
print(f"  M2 (M1 + vintage FE):             R^2 = {r2_m2:.6f}")
print(f"  M3 (M1 + measured macro):         R^2 = {r2_m3:.6f}")
print(f"  M4 (M3 + vintage FE):             R^2 = {r2_m4:.6f}")

# ---------------------------------------------------------------------------
# 6. Compute headline ratios
# ---------------------------------------------------------------------------
vintage_fe_increment  = round(r2_m2 - r2_m1, 8)   # what vintage FE adds
macro_increment       = round(r2_m3 - r2_m1, 8)   # what measured macro adds (no FE)
residual_vintage      = round(r2_m4 - r2_m3, 8)   # vintage beyond macro

# Share of vintage-FE variance explained by measured macro
if vintage_fe_increment > 0:
    macro_share = round(macro_increment / vintage_fe_increment, 8)
else:
    macro_share = float("nan")

print(f"\nVintage FE increment (M2-M1):        {vintage_fe_increment:.6f}")
print(f"Macro increment    (M3-M1):          {macro_increment:.6f}")
print(f"Residual vintage   (M4-M3):          {residual_vintage:.6f}")
print(f"Macro share of vintage variance:     {macro_share:.4f}  ({macro_share*100:.1f}%)")

# ---------------------------------------------------------------------------
# 7. Write variance_decomp.csv
# ---------------------------------------------------------------------------
ladder_rows = [
    {
        "model":               "M1",
        "formula":             FML_M1,
        "r2":                  r2_m1,
        "incremental_r2_vs_prev": 0.0,
    },
    {
        "model":               "M2",
        "formula":             FML_M2,
        "r2":                  r2_m2,
        "incremental_r2_vs_prev": vintage_fe_increment,
    },
    {
        "model":               "M3",
        "formula":             FML_M3,
        "r2":                  r2_m3,
        "incremental_r2_vs_prev": macro_increment,
    },
    {
        "model":               "M4",
        "formula":             FML_M4,
        "r2":                  r2_m4,
        "incremental_r2_vs_prev": residual_vintage,
    },
]

variance_decomp_path = os.path.join(OUT_DIR, "variance_decomp.csv")
with open(variance_decomp_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["model", "formula", "r2", "incremental_r2_vs_prev"])
    writer.writeheader()
    writer.writerows(ladder_rows)
print(f"\n  wrote {variance_decomp_path}")

# ---------------------------------------------------------------------------
# 8. Write macro_vs_vintageFE.csv
# ---------------------------------------------------------------------------
ratio_rows = [
    {
        "metric":       "vintage_fe_increment",
        "description":  "R2(M2) - R2(M1): raw vintage FE adds (the ceiling)",
        "value":        vintage_fe_increment,
    },
    {
        "metric":       "macro_increment",
        "description":  "R2(M3) - R2(M1): measured macro adds (no FE)",
        "value":        macro_increment,
    },
    {
        "metric":       "macro_share_of_vintage",
        "description":  "(R2(M3)-R2(M1))/(R2(M2)-R2(M1)): share of vintage effect measured macro accounts for",
        "value":        macro_share,
    },
    {
        "metric":       "residual_vintage_beyond_macro",
        "description":  "R2(M4) - R2(M3): residual vintage FE R^2 beyond measured macro",
        "value":        residual_vintage,
    },
]

macro_vs_vintage_path = os.path.join(OUT_DIR, "macro_vs_vintageFE.csv")
with open(macro_vs_vintage_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["metric", "description", "value"])
    writer.writeheader()
    writer.writerows(ratio_rows)
print(f"  wrote {macro_vs_vintage_path}")

# ---------------------------------------------------------------------------
# 9. Write model_summary.txt
# ---------------------------------------------------------------------------
threshold = 0.40
if not np.isnan(macro_share):
    verdict = ("MACRO-MECHANISM CONFIRMED" if macro_share >= threshold
               else "VINTAGE CARRIES NON-MACRO COMPONENT")
    verdict_detail = (
        f"Measured macro explains {macro_share*100:.1f}% of the vintage-FE variance.\n"
        + (
            f"  => 'Vintage dominates' is LARGELY a measurable macro mechanism.\n"
            f"     Local HPI shocks + state UR + state GDP account for >{threshold*100:.0f}% of\n"
            f"     the approval-year charge-off pattern."
            if macro_share >= threshold else
            f"  => 'Vintage dominates' carries a LARGE NON-MACRO COMPONENT ({(1-macro_share)*100:.1f}%).\n"
            f"     SBA policy shifts, national credit-condition cycles, cohort-level\n"
            f"     borrower-quality selection, or secular trends dominate the vintage effect."
        )
    )
else:
    verdict = "UNDETERMINED"
    verdict_detail = "Could not compute ratio (vintage_fe_increment = 0)."

summary_path = os.path.join(OUT_DIR, "model_summary.txt")
with open(summary_path, "w") as f:
    f.write("=" * 72 + "\n")
    f.write("SBA 7(a) Macro-Variance Decomposition — R^2 Ladder\n")
    f.write("=" * 72 + "\n\n")

    f.write("HYPOTHESIS\n")
    f.write("  Measured local macro (dHPI_3yr + dUR_3yr + gdp_state) accounts for a\n")
    f.write("  SUBSTANTIAL share (>40%) of the variance that approval-year vintage FEs\n")
    f.write("  explain (the 'vintage dominates' finding from analysis/vintage-vs-industry).\n\n")

    f.write("SAMPLE\n")
    f.write(f"  N = {N:,} resolved SBA 7(a) loans (FY2000-2015, valid NAICS2,\n")
    f.write(f"  dHPI_3yr + gdp_state non-null; IDENTICAL sample across M1-M4)\n\n")

    f.write("R^2 LADDER (overall OLS R^2, computed from residuals)\n")
    f.write(f"  {'Model':<6}  {'R^2':>10}  {'Increment':>12}  Description\n")
    f.write(f"  {'-----':<6}  {'---':>10}  {'---------':>12}  -----------\n")
    f.write(f"  {'M1':<6}  {r2_m1:>10.6f}  {'---':>12}  Baseline (controls + naics2)\n")
    f.write(f"  {'M2':<6}  {r2_m2:>10.6f}  {vintage_fe_increment:>12.6f}  M1 + vintage FE C(fy)  [ceiling]\n")
    f.write(f"  {'M3':<6}  {r2_m3:>10.6f}  {macro_increment:>12.6f}  M1 + measured macro (no fy FE)\n")
    f.write(f"  {'M4':<6}  {r2_m4:>10.6f}  {residual_vintage:>12.6f}  M3 + vintage FE (residual vintage)\n\n")

    f.write("HEADLINE RATIO\n")
    f.write(f"  Macro share of vintage variance:\n")
    f.write(f"    (R2(M3) - R2(M1)) / (R2(M2) - R2(M1))\n")
    f.write(f"    = ({r2_m3:.6f} - {r2_m1:.6f}) / ({r2_m2:.6f} - {r2_m1:.6f})\n")
    f.write(f"    = {macro_increment:.6f} / {vintage_fe_increment:.6f}\n")
    f.write(f"    = {macro_share:.4f}  ({macro_share*100:.1f}%)\n\n")

    f.write(f"  Residual vintage FE R^2 beyond macro (M4 - M3): {residual_vintage:.6f}\n\n")

    f.write("VERDICT\n")
    f.write(f"  {verdict}\n")
    f.write(f"  {verdict_detail}\n\n")

    f.write("CONNECTION TO VINTAGE-VS-INDUSTRY\n")
    f.write("  analysis/vintage-vs-industry found: eta^2(vintage) / eta^2(sector) ~= 12x.\n")
    f.write("  Vintage FE explain far more charge-off variance than sector.\n")
    f.write("  This analysis provides the MECHANISM: measured macro explains\n")
    f.write(f"  {macro_share*100:.1f}% of that vintage effect. The remaining {(1-macro_share)*100:.1f}%\n")
    f.write("  reflects non-macro cohort heterogeneity (policy, selection, credit cycles).\n\n")

    f.write("CEILINGS AND CAVEATS\n")
    f.write("  * dHPI_3yr is a REALIZED forward shock — this is a decomposition, not causal\n")
    f.write("  * ur_state / gdp_state are state-level averages (miss within-state variation)\n")
    f.write("  * Macro covariates are a SUBSET of what vintage FE absorb (also: national\n")
    f.write("    credit conditions, SBA policy shifts, secular default trends)\n")
    f.write("  * LPM on resolved-only loans; ignores censoring bias\n")
    f.write("  * Overall R^2 from LPM on a binary outcome is a lower bound (not structural)\n")

print(f"  wrote {summary_path}")

# ---------------------------------------------------------------------------
# 10. Write README.md
# ---------------------------------------------------------------------------
readme_path = os.path.join(OUT_DIR, "README.md")
with open(readme_path, "w") as f:
    f.write("# Macro-Variance Decomposition: Mechanism for 'Vintage Dominates'\n\n")
    f.write("## Hypothesis\n\n")
    f.write("**`analysis/vintage-vs-industry`** established that approval-year vintage fixed\n")
    f.write("effects explain ~12x as much loan-level charge-off variance as 2-digit NAICS\n")
    f.write("sector (eta^2: 0.069 vs 0.006). This analysis asks: **why?**\n\n")
    f.write("If 'vintage dominates' reflects a measurable macro transmission mechanism —\n")
    f.write("local house-price shocks, state unemployment, and state GDP co-varying with\n")
    f.write("charge-off across cohorts — then measured macro covariates should account for\n")
    f.write("a **substantial share** (>40%) of the variance that raw vintage FEs explain.\n\n")
    f.write("**Confirmation:** (R2(M3) - R2(M1)) / (R2(M2) - R2(M1)) >= 0.40\n\n")

    f.write("## Disconfirming Evidence\n\n")
    f.write("**DISCONFIRM** = measured macro explains **little** (<40%) of the vintage-FE variance.\n\n")
    f.write("This would indicate that the vintage effect is carrying a large **non-macro**\n")
    f.write("component: SBA policy shifts across program years, national (not local) credit-\n")
    f.write("condition cycles, cohort-level borrower-quality selection driven by regulatory\n")
    f.write("changes, secular trends in guarantee utilization, or crisis dynamics not captured\n")
    f.write("by county/MSA HPI + state UR + state GDP.\n\n")
    f.write("Importantly, the three macro covariates are only a **subset** of what approval-year\n")
    f.write("FEs absorb. Even a correctly-specified macro model will show a residual vintage\n")
    f.write("component (R2(M4) - R2(M3) > 0), because vintage FEs also absorb:\n")
    f.write("- National credit-condition cycles (federal funds rate, credit spreads)\n")
    f.write("- SBA policy changes (guarantee percentages, fee structures, eligibility rules)\n")
    f.write("- Secular trends in lender underwriting standards and borrower quality\n\n")

    f.write("## Method\n\n")
    f.write("Linear probability model (OLS) via **pyfixest**. Four nested models on the\n")
    f.write("**identical sample** (dHPI_3yr + gdp_state non-null, FY2000-2015):\n\n")
    f.write("| Model | Formula | Description |\n")
    f.write("|-------|---------|-------------|\n")
    f.write("| M1 | `chgoff ~ controls + C(naics2)` | Baseline |\n")
    f.write("| M2 | `M1 + C(fy)` | + vintage FE (ceiling) |\n")
    f.write("| M3 | `M1 + macro + C(naics2):macro` | + measured macro, no FE |\n")
    f.write("| M4 | `M3 + C(fy)` | + residual vintage FE |\n\n")
    f.write("Controls: `log_approval + C(term_bucket) + C(collateral) + C(revolver) + C(naics2)`\n\n")
    f.write("Macro covariates: `dHPI_3yr` (county/MSA 3-yr forward HPI change),\n")
    f.write("`dUR_3yr` (state 3-yr forward UR change), `gdp_state` (state GDP level),\n")
    f.write("plus sector interactions `C(naics2):dHPI_3yr` and `C(naics2):dUR_3yr`.\n\n")
    f.write("**R^2**: overall OLS R^2 (1 - SS_res/SS_tot, using pyfixest fitted values\n")
    f.write("including FE contributions for M2 and M4). Deterministic — rounded to 8dp.\n\n")

    f.write("## Data\n\n")
    f.write("- SBA 7(a) resolved loans, FY2000-2015, valid 2-digit NAICS\n")
    f.write("- Geo: `geo_crosswalk.parquet` (projectstate x projectcounty -> fips5)\n")
    f.write("- Macro: `macro_panel.parquet` (fips5, year -> dHPI_3yr, dUR_3yr, ur_state, gdp_state)\n")
    f.write("- Same join pattern as `analysis/macro-mechanism/fit_macro_mechanism.py`\n\n")

    f.write("## Outputs\n\n")
    f.write("- `variance_decomp.csv` — R^2 ladder (M1-M4)\n")
    f.write("- `macro_vs_vintageFE.csv` — headline ratio: macro share of vintage variance\n")
    f.write("- `model_summary.txt` — ladder + ratio + verdict\n")
    f.write("- `summary.md` — narrative with caveats\n")

print(f"  wrote {readme_path}")

# ---------------------------------------------------------------------------
# 11. Write summary.md
# ---------------------------------------------------------------------------
summary_md_path = os.path.join(OUT_DIR, "summary.md")
with open(summary_md_path, "w") as f:
    f.write("# Macro-Variance Decomposition — Summary\n\n")
    f.write("## R^2 Ladder\n\n")
    f.write(f"Sample: N = {N:,} resolved SBA 7(a) loans (FY2000-2015, valid NAICS2, macro covariates non-null).\n\n")
    f.write("| Model | R^2 | Increment | Description |\n")
    f.write("|-------|-----|-----------|-------------|\n")
    f.write(f"| M1 | {r2_m1:.6f} | — | Baseline controls + sector (naics2) |\n")
    f.write(f"| M2 | {r2_m2:.6f} | {vintage_fe_increment:+.6f} | + vintage FE C(fy) [ceiling] |\n")
    f.write(f"| M3 | {r2_m3:.6f} | {macro_increment:+.6f} | + measured macro (no FE): dHPI_3yr + dUR_3yr + gdp_state + sector interactions |\n")
    f.write(f"| M4 | {r2_m4:.6f} | {residual_vintage:+.6f} | + residual vintage FE beyond macro |\n\n")

    f.write("## Headline Ratio\n\n")
    f.write("**Share of vintage-FE variance explained by measured macro:**\n\n")
    f.write(f"```\n(R2(M3) - R2(M1)) / (R2(M2) - R2(M1)) = {macro_increment:.6f} / {vintage_fe_increment:.6f} = {macro_share:.4f} ({macro_share*100:.1f}%)\n```\n\n")
    f.write(f"**Residual vintage FE R^2 beyond measured macro (M4 - M3):** {residual_vintage:.6f}\n\n")

    f.write("## Verdict\n\n")
    f.write(f"**{verdict}**\n\n")
    if not np.isnan(macro_share):
        if macro_share >= threshold:
            f.write(f"Measured local macro (HPI + unemployment + GDP) accounts for {macro_share*100:.1f}% of\n")
            f.write("the approval-year charge-off variance. The 'vintage dominates' finding from\n")
            f.write("`analysis/vintage-vs-industry` is **largely a measurable macro mechanism**:\n")
            f.write("the year of origination predicts charge-off primarily because of realized\n")
            f.write("local economic conditions, not just unobservable policy or selection effects.\n\n")
        else:
            f.write(f"Measured local macro accounts for only {macro_share*100:.1f}% of the vintage-FE\n")
            f.write("variance. The 'vintage dominates' finding from `analysis/vintage-vs-industry`\n")
            f.write("**cannot be attributed primarily to local measured macro**. The vintage effect\n")
            f.write(f"carries a large non-macro component ({(1-macro_share)*100:.1f}%): SBA policy shifts,\n")
            f.write("national credit-condition cycles, cohort-level borrower-quality selection,\n")
            f.write("or secular trends in program utilization.\n\n")

    f.write("## Connection to vintage-vs-industry\n\n")
    f.write("`analysis/vintage-vs-industry` established:\n")
    f.write("- eta^2(vintage) ≈ 0.069, eta^2(sector) ≈ 0.006 → vintage explains ~12x more variance\n")
    f.write("- The sector ranking is only stable during crisis vintages (GFC 2004-2009)\n\n")
    f.write("This macro-variance analysis provides the **mechanism** for the vintage finding:\n")
    f.write(f"- {macro_share*100:.1f}% of the vintage FE increment is captured by measured macro\n")
    f.write(f"- {(1-macro_share)*100:.1f}% is residual (non-macro vintage component)\n")
    f.write(f"- Even after controlling for measured macro, vintage FEs still add {residual_vintage:.6f}\n")
    f.write("  to R^2 (M4 vs M3), confirming a non-trivial residual cohort effect.\n\n")

    f.write("## Honest Ceilings\n\n")
    f.write("1. **Realized forward shocks**: `dHPI_3yr` is post-origination. This is a\n")
    f.write("   decomposition ('what co-moves with macro') not causal identification.\n")
    f.write("   Upward bias is possible if macro shocks themselves caused selection into\n")
    f.write("   default (which they did, during the GFC).\n")
    f.write("2. **State-level proxies**: `ur_state` and `gdp_state` are state averages.\n")
    f.write("   Within-state geographic variation is missed. County/MSA UR would be tighter.\n")
    f.write("3. **Macro covariates are a subset**: vintage FEs absorb national credit conditions,\n")
    f.write("   SBA policy changes, secular trends — none of which are in the model.\n")
    f.write("4. **LPM / resolved-only**: linear probability model; ignores censoring;\n")
    f.write("   R^2 on a binary outcome is a lower bound on the variance explained.\n")
    f.write("5. **Threshold choice**: the 40% threshold for 'substantial' is judgmental.\n")
    f.write("   The ratio is the primary finding; the verdict label is a summary.\n")

print(f"  wrote {summary_md_path}")

# ---------------------------------------------------------------------------
# 12. Console summary
# ---------------------------------------------------------------------------
print("\n" + "=" * 60)
print("HEADLINE RESULTS — MACRO-VARIANCE DECOMPOSITION")
print("=" * 60)
print(f"N = {N:,} loans (identical sample, M1-M4)")
print(f"\nR^2 LADDER:")
print(f"  M1 (controls+naics2):           {r2_m1:.6f}")
print(f"  M2 (M1 + vintage FE):           {r2_m2:.6f}  (+{vintage_fe_increment:.6f})")
print(f"  M3 (M1 + measured macro):       {r2_m3:.6f}  (+{macro_increment:.6f})")
print(f"  M4 (M3 + vintage FE):           {r2_m4:.6f}  (+{residual_vintage:.6f})")
print(f"\nMacro share of vintage variance:  {macro_share:.4f}  ({macro_share*100:.1f}%)")
print(f"Residual vintage beyond macro:    {residual_vintage:.6f}")
print(f"Verdict: {verdict}")
