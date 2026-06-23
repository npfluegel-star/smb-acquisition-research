#!/usr/bin/env python3
"""
ANALYSIS: Discrete-time cloglog hazard model with TIME-VARYING macro covariates.

Hypothesis (before running):
    (H-TVC) Charge-off hazard in a given person-period is elevated when
    the contemporaneous local macro environment is deteriorating: a negative
    dHPI_1yr (local house-price decline) raises the hazard ratio, and a
    positive dUR_1yr (unemployment spike) raises the hazard ratio.

    The key novelty vs the static hazard model (analysis/hazard-model): each
    person-period is joined to the macro shock experienced in THAT CALENDAR YEAR
    (approval_fy + loan_age - 1), not just the origination-time shock.  A loan
    approved in 2005 gets 2005's macro in period 1, 2006's in period 2, etc.

    This tests whether DEFAULT TIMING co-moves with realized local downturns
    — a time-varying "realized-shock" specification.

Disconfirming (state before running):
    (D-TVC) The time-varying macro adds nothing beyond the static origination-time
    shock: dHPI and dUR coefficients are near zero or statistically insignificant,
    and the fit improvement (deviance reduction) over the static-covariate model
    is negligible.  This would indicate that vintage effects (fy_bucket) already
    absorb the macro signal, or that annual/state-level granularity is insufficient
    to detect within-loan variation in hazard.

    (D-ENDOGENEITY) Even if significant, realized-shock dHPI/dUR are endogenous:
    loans that survive to later periods are a selected sample.  Interpretation
    is mechanistic co-movement, not causal.

Method:
    Discrete-time cause-specific cloglog hazard.
    Risk set: event in (PIF, CHGOFF, CENSORED), t_months >= 0.
    Person-period expansion: K = LEAST(12, GREATEST(1, CEIL(t_months/12))).
    For period p (loan-age year), calendar_year = approval_fy + (p-1).
    Join macro_panel on (fips5, year=calendar_year) for dHPI_1yr, dUR_1yr.
    Loans with no geo match or missing macro use median-imputed values
    (flagged by macro_miss indicator which is also included in the model).

    Aggregation to sufficient-statistic cells keyed by:
      (p, naics2, term_bucket, collateral, revolver, dHPI_bin, dUR_bin)
    where dHPI_bin and dUR_bin are fixed bins for the continuous macro.
    Weighted GLM on cells (weight = exposures) with Binomial/cloglog,
    robust HC1 SEs.

    Also fits a static-only version (drops dHPI_1yr, dUR_1yr, macro_miss)
    on the SAME cells for direct deviance comparison.

Reference levels:
    p           : 1 (first year)
    naics2      : '62' (Health Care)
    term_bucket : '<=84'
    collateral  : 'FALSE'
    revolver    : 'FALSE'
    dHPI_bin    : bin containing 0 (no change / slight gain)
    dUR_bin     : bin containing 0 (stable unemployment)
"""
import os
import sys
import csv
import duckdb
import pandas as pd
import numpy as np
import statsmodels.formula.api as smf
import statsmodels.api as sm
import warnings

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
from paths import parquet_dir

PDIR         = parquet_dir()
PARQUET      = os.path.join(PDIR, "sba_7a.parquet")
GEO_PARQUET  = os.path.join(PDIR, "geo_crosswalk.parquet")
MACRO_PARQUET = os.path.join(PDIR, "macro_panel.parquet")
OUT_DIR      = HERE

# Reference levels
REF_NAICS2   = "62"
REF_TERM     = "<=84"
REF_COLL     = "FALSE"
REF_REVOLVER = "FALSE"
TERM_ORDER   = ["<=84", "85-120", ">120", "unk"]

# ---------------------------------------------------------------------------
# 1.  Build TVC cells in DuckDB
#     For each period p in 1..K, calendar_year = approval_fy + (p-1).
#     Join macro_panel on (fips5, year=calendar_year) -> dHPI_1yr, dUR_1yr.
#     Impute median for missing joins; flag macro_miss.
#     Bin continuous macro into fixed bins for cell aggregation.
# ---------------------------------------------------------------------------
print("Building time-varying-covariate person-period cells in DuckDB...")

con = duckdb.connect()

# Pre-load tables as views so DuckDB can reference them
con.execute(f"CREATE OR REPLACE VIEW sba    AS SELECT * FROM read_parquet('{PARQUET}')")
con.execute(f"CREATE OR REPLACE VIEW geo    AS SELECT * FROM read_parquet('{GEO_PARQUET}')")
con.execute(f"CREATE OR REPLACE VIEW macro  AS SELECT * FROM read_parquet('{MACRO_PARQUET}')")

# Compute global medians for imputation (from the joined set itself)
# Use a simple approach: compute from full macro panel
med_row = con.execute("""
    SELECT
        MEDIAN(dHPI_1yr) AS med_hpi,
        MEDIAN(dUR_1yr)  AS med_ur
    FROM macro
    WHERE dHPI_1yr IS NOT NULL AND dUR_1yr IS NOT NULL
""").fetchone()
MED_HPI = float(med_row[0])
MED_UR  = float(med_row[1])
print(f"  Macro medians for imputation: dHPI_1yr={MED_HPI:.4f}  dUR_1yr={MED_UR:.4f}")

cells_df = con.execute(f"""
WITH loans AS (
    SELECT
        s.event,
        s.t_months,
        s.approvalfy                                           AS approval_fy,
        COALESCE(s.naics2, 'XX')                              AS naics2,
        s.approval_amt,
        s.term_months,
        s.collateralind,
        s.revolverstatus,
        s.projectstate,
        s.projectcounty,
        LEAST(12, GREATEST(1, CAST(CEIL(s.t_months / 12.0) AS INTEGER))) AS K
    FROM sba s
    WHERE s.event IN ('PIF', 'CHGOFF', 'CENSORED')
      AND s.t_months >= 0
),
geo_xw AS (
    SELECT projectstate, projectcounty, fips5
    FROM geo
    WHERE fips5 IS NOT NULL
),
periods AS (
    SELECT
        l.event,
        l.K,
        gs.p,
        -- calendar year this person-period falls in
        CAST(l.approval_fy AS INTEGER) + (gs.p - 1)           AS cal_year,
        l.naics2,
        CASE
            WHEN l.term_months IS NULL OR l.term_months = 0 THEN 'unk'
            WHEN l.term_months <= 84  THEN '<=84'
            WHEN l.term_months <= 120 THEN '85-120'
            ELSE '>120'
        END AS term_bucket,
        COALESCE(l.collateralind, 'unk')                       AS collateral,
        COALESCE(l.revolverstatus, 'unk')                      AS revolver,
        g.fips5,
        CASE WHEN gs.p = l.K AND l.event = 'CHGOFF' THEN 1 ELSE 0 END AS y
    FROM loans l
    CROSS JOIN (SELECT unnest(range(1, 13)) AS p) gs
    LEFT JOIN  geo_xw g
           ON  l.projectstate  = g.projectstate
          AND  l.projectcounty = g.projectcounty
    WHERE gs.p <= l.K
),
periods_macro AS (
    SELECT
        pr.event,
        pr.K,
        pr.p,
        pr.naics2,
        pr.term_bucket,
        pr.collateral,
        pr.revolver,
        pr.y,
        -- join contemporaneous macro; impute median on miss
        CASE
            WHEN m.dHPI_1yr IS NOT NULL THEN m.dHPI_1yr
            ELSE {MED_HPI}
        END AS dHPI_1yr,
        CASE
            WHEN m.dUR_1yr  IS NOT NULL THEN m.dUR_1yr
            ELSE {MED_UR}
        END AS dUR_1yr,
        CASE WHEN m.dHPI_1yr IS NULL THEN 1 ELSE 0 END AS macro_miss
    FROM periods pr
    LEFT JOIN macro m
           ON  pr.fips5    = m.fips5
          AND  pr.cal_year = m.year
),
periods_binned AS (
    SELECT
        p,
        naics2,
        term_bucket,
        collateral,
        revolver,
        macro_miss,
        y,
        -- fixed-width HPI bins (pct change in HPI)
        CASE
            WHEN dHPI_1yr <  -0.10 THEN 'hpi_lt_-10'
            WHEN dHPI_1yr <  -0.05 THEN 'hpi_-10_-5'
            WHEN dHPI_1yr <   0.00 THEN 'hpi_-5_0'
            WHEN dHPI_1yr <   0.05 THEN 'hpi_0_5'
            WHEN dHPI_1yr <   0.10 THEN 'hpi_5_10'
            ELSE                        'hpi_ge_10'
        END AS dHPI_bin,
        -- fixed-width UR bins (pp change in unemployment rate)
        CASE
            WHEN dUR_1yr  <  -2.0  THEN 'ur_lt_-2'
            WHEN dUR_1yr  <  -1.0  THEN 'ur_-2_-1'
            WHEN dUR_1yr  <   0.0  THEN 'ur_-1_0'
            WHEN dUR_1yr  <   1.0  THEN 'ur_0_1'
            WHEN dUR_1yr  <   2.0  THEN 'ur_1_2'
            ELSE                        'ur_ge_2'
        END AS dUR_bin
    FROM periods_macro
)
SELECT
    p,
    naics2,
    term_bucket,
    collateral,
    revolver,
    dHPI_bin,
    dUR_bin,
    macro_miss,
    COUNT(*)   AS exposures,
    SUM(y)     AS events
FROM periods_binned
GROUP BY p, naics2, term_bucket, collateral, revolver, dHPI_bin, dUR_bin, macro_miss
ORDER BY p, naics2, term_bucket, collateral, revolver, dHPI_bin, dUR_bin, macro_miss
""").df()

print(f"  TVC cells: {len(cells_df):,}  "
      f"total exposures: {cells_df['exposures'].sum():,}  "
      f"total events: {cells_df['events'].sum():,}")

n_events    = int(cells_df["events"].sum())
n_exposures = int(cells_df["exposures"].sum())

n_loans_row = con.execute(f"""
    SELECT COUNT(*) FROM sba
    WHERE event IN ('PIF','CHGOFF','CENSORED') AND t_months >= 0
""").fetchone()
n_loans = int(n_loans_row[0])

con.close()
print(f"  loans: {n_loans:,}  person-periods: {n_exposures:,}  events: {n_events:,}")

# ---------------------------------------------------------------------------
# 2.  Set categorical reference levels
# ---------------------------------------------------------------------------
cells_df["p"] = cells_df["p"].astype(int)

naics_vals = sorted(cells_df["naics2"].unique().tolist())
naics_cats = [REF_NAICS2] + [x for x in naics_vals if x != REF_NAICS2]
cells_df["naics2"] = pd.Categorical(cells_df["naics2"], categories=naics_cats, ordered=False)

term_cats = [REF_TERM] + [x for x in TERM_ORDER if x != REF_TERM]
cells_df["term_bucket"] = pd.Categorical(cells_df["term_bucket"],
                                          categories=term_cats, ordered=False)

coll_vals = sorted(cells_df["collateral"].unique().tolist())
coll_cats = [REF_COLL] + [x for x in coll_vals if x != REF_COLL]
cells_df["collateral"] = pd.Categorical(cells_df["collateral"],
                                         categories=coll_cats, ordered=False)

rev_vals = sorted(cells_df["revolver"].unique().tolist())
rev_cats = [REF_REVOLVER] + [x for x in rev_vals if x != REF_REVOLVER]
cells_df["revolver"] = pd.Categorical(cells_df["revolver"],
                                       categories=rev_cats, ordered=False)

# HPI bin: ref = 'hpi_0_5' (slight gain near zero)
HPI_BIN_ORDER = ["hpi_lt_-10", "hpi_-10_-5", "hpi_-5_0",
                 "hpi_0_5", "hpi_5_10", "hpi_ge_10"]
REF_HPI_BIN = "hpi_0_5"
hpi_cat_order = [REF_HPI_BIN] + [x for x in HPI_BIN_ORDER if x != REF_HPI_BIN]
cells_df["dHPI_bin"] = pd.Categorical(cells_df["dHPI_bin"],
                                       categories=hpi_cat_order, ordered=False)

# UR bin: ref = 'ur_-1_0' (slight unemployment decline / stable)
UR_BIN_ORDER = ["ur_lt_-2", "ur_-2_-1", "ur_-1_0", "ur_0_1", "ur_1_2", "ur_ge_2"]
REF_UR_BIN = "ur_-1_0"
ur_cat_order = [REF_UR_BIN] + [x for x in UR_BIN_ORDER if x != REF_UR_BIN]
cells_df["dUR_bin"] = pd.Categorical(cells_df["dUR_bin"],
                                      categories=ur_cat_order, ordered=False)

cells_df["macro_miss"] = cells_df["macro_miss"].astype(int)

# ---------------------------------------------------------------------------
# 3.  Fit TVC model (full: macro bins + static + loan-age)
# ---------------------------------------------------------------------------
print("Fitting TVC cloglog GLM (Binomial, HC1 robust SEs)...")

formula_tvc = (
    "events + I(exposures - events) ~ "
    "C(p) + C(naics2) + C(term_bucket) + C(collateral) + C(revolver) + "
    "C(dHPI_bin) + C(dUR_bin) + macro_miss"
)

glm_tvc = smf.glm(
    formula_tvc,
    data=cells_df,
    family=sm.families.Binomial(link=sm.families.links.CLogLog()),
)
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    result_tvc = glm_tvc.fit(cov_type="HC1", maxiter=200)

n_iter_tvc = result_tvc.fit_history.get("iteration", "?") if hasattr(result_tvc, "fit_history") else "?"
print(f"  TVC converged: {result_tvc.converged}  iterations: {n_iter_tvc}")
print(f"  TVC deviance: {result_tvc.deviance:.4f}  null deviance: {result_tvc.null_deviance:.4f}")

pseudo_r2_tvc = 1.0 - result_tvc.deviance / result_tvc.null_deviance

# ---------------------------------------------------------------------------
# 4.  Fit static-only model (no time-varying macro) on the SAME cells
# ---------------------------------------------------------------------------
print("Fitting static-only cloglog GLM for comparison...")

formula_static = (
    "events + I(exposures - events) ~ "
    "C(p) + C(naics2) + C(term_bucket) + C(collateral) + C(revolver)"
)

glm_static = smf.glm(
    formula_static,
    data=cells_df,
    family=sm.families.Binomial(link=sm.families.links.CLogLog()),
)
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    result_static = glm_static.fit(cov_type="HC1", maxiter=200)

print(f"  Static converged: {result_static.converged}")
print(f"  Static deviance: {result_static.deviance:.4f}")

pseudo_r2_static = 1.0 - result_static.deviance / result_static.null_deviance
deviance_improvement = result_static.deviance - result_tvc.deviance
df_improvement = result_static.df_resid - result_tvc.df_resid

# ---------------------------------------------------------------------------
# 5.  Build hazard_tvc_ratios.csv
# ---------------------------------------------------------------------------
params_tvc = result_tvc.params
bse_tvc    = result_tvc.bse
zscores    = result_tvc.tvalues
pvals      = result_tvc.pvalues

rows = []
for term in params_tvc.index:
    coef   = float(params_tvc[term])
    se     = float(bse_tvc[term])
    z      = float(zscores[term])
    p      = float(pvals[term])
    hr     = float(np.exp(coef))
    ci_low = float(np.exp(coef - 1.96 * se))
    ci_hi  = float(np.exp(coef + 1.96 * se))
    rows.append({
        "term":          term,
        "coef":          round(coef, 6),
        "hr":            round(hr, 6),
        "se":            round(se, 6),
        "z":             round(z, 6),
        "p_value":       round(p, 6),
        "ci_low":        round(ci_low, 6),
        "ci_high":       round(ci_hi, 6),
    })

# Fit-comparison rows
rows.append({
    "term":    "fit_tvc__pseudo_r2",
    "coef":    round(pseudo_r2_tvc, 6),
    "hr":      float("nan"),
    "se":      float("nan"),
    "z":       float("nan"),
    "p_value": float("nan"),
    "ci_low":  float("nan"),
    "ci_high": float("nan"),
})
rows.append({
    "term":    "fit_static__pseudo_r2",
    "coef":    round(pseudo_r2_static, 6),
    "hr":      float("nan"),
    "se":      float("nan"),
    "z":       float("nan"),
    "p_value": float("nan"),
    "ci_low":  float("nan"),
    "ci_high": float("nan"),
})
rows.append({
    "term":    "fit_deviance_improvement_tvc_minus_static",
    "coef":    round(deviance_improvement, 6),
    "hr":      float("nan"),
    "se":      float("nan"),
    "z":       float("nan"),
    "p_value": float("nan"),
    "ci_low":  float("nan"),
    "ci_high": float("nan"),
})

# Stable sort: Intercept, p, naics2, term_bucket, collateral, revolver, HPI, UR, macro_miss, fit_
GROUP_ORDER = [
    "Intercept", "C(p)", "C(naics2)", "C(term_bucket)",
    "C(collateral)", "C(revolver)", "C(dHPI_bin)", "C(dUR_bin)",
    "macro_miss", "fit_",
]

def sort_key(row):
    t = row["term"]
    for i, g in enumerate(GROUP_ORDER):
        if t == g or t.startswith(g):
            return (i, t)
    return (len(GROUP_ORDER), t)

rows.sort(key=sort_key)

csv_path = os.path.join(OUT_DIR, "hazard_tvc_ratios.csv")
with open(csv_path, "w", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=["term", "coef", "hr", "se", "z", "p_value", "ci_low", "ci_high"],
    )
    writer.writeheader()
    writer.writerows(rows)
print(f"  wrote {csv_path}")

# ---------------------------------------------------------------------------
# 6.  Extract key TVC effects for reporting
# ---------------------------------------------------------------------------
df_rows = pd.DataFrame(rows)

def get_rows(prefix):
    return df_rows[df_rows["term"].str.startswith(prefix)]

hpi_rows  = get_rows("C(dHPI_bin)")
ur_rows   = get_rows("C(dUR_bin)")
p_rows    = get_rows("C(p)")
naics_rows = get_rows("C(naics2)")

# Specific bins of interest
def get_bin_hr(df, term_suffix):
    sub = df[df["term"].str.endswith(term_suffix)]
    if len(sub) == 0:
        return None, None, None
    r = sub.iloc[0]
    return float(r["hr"]), float(r["p_value"]), float(r["z"])

hpi_decline_hr,   hpi_decline_p,   hpi_decline_z   = get_bin_hr(hpi_rows, "hpi_lt_-10]")
hpi_mild_dec_hr,  hpi_mild_dec_p,  hpi_mild_dec_z  = get_bin_hr(hpi_rows, "hpi_-10_-5]")
ur_spike_hr,      ur_spike_p,      ur_spike_z       = get_bin_hr(ur_rows, "ur_ge_2]")
ur_rise_hr,       ur_rise_p,       ur_rise_z        = get_bin_hr(ur_rows, "ur_1_2]")

# ---------------------------------------------------------------------------
# 7.  Write model_summary.txt
# ---------------------------------------------------------------------------
summary_path = os.path.join(OUT_DIR, "model_summary.txt")
with open(summary_path, "w") as f:
    f.write("=" * 72 + "\n")
    f.write("SBA 7(a) Time-Varying Cloglog Hazard — Contemporaneous Macro Shock\n")
    f.write("=" * 72 + "\n\n")

    f.write("DATA\n")
    f.write(f"  N loans (risk set):      {n_loans:>12,}\n")
    f.write(f"  N person-periods:        {n_exposures:>12,}\n")
    f.write(f"  N events (CHGOFF):       {n_events:>12,}\n")
    f.write(f"  N TVC cells:             {len(cells_df):>12,}\n\n")

    f.write("MODEL SPECIFICATION\n")
    f.write("  Family:   Binomial\n")
    f.write("  Link:     CLogLog (complementary log-log)\n")
    f.write("  SEs:      Robust HC1\n")
    f.write("  TVC formula:\n")
    f.write("    events + I(exposures-events) ~ C(p) + C(naics2) + C(term_bucket)\n")
    f.write("    + C(collateral) + C(revolver) + C(dHPI_bin) + C(dUR_bin) + macro_miss\n")
    f.write("  Static formula (same cells, no macro bins):\n")
    f.write("    events + I(exposures-events) ~ C(p) + C(naics2) + C(term_bucket)\n")
    f.write("    + C(collateral) + C(revolver)\n\n")

    f.write("TIME-VARYING MACRO CONSTRUCTION\n")
    f.write("  calendar_year = approval_fy + (p - 1)\n")
    f.write("  Join: loan -> geo_crosswalk (fips5) -> macro_panel on (fips5, year=calendar_year)\n")
    f.write("  dHPI_1yr: 1-year % change in local house price index (county/MSA)\n")
    f.write("  dUR_1yr:  1-year pp change in state unemployment rate\n")
    f.write(f"  Imputation: median dHPI={MED_HPI:.4f}, dUR={MED_UR:.4f} when geo/macro missing\n")
    f.write("  macro_miss flag included as covariate\n\n")

    f.write("FIT COMPARISON\n")
    f.write(f"  TVC model  — deviance: {result_tvc.deviance:>12.4f}"
            f"  pseudo-R2: {pseudo_r2_tvc:.6f}\n")
    f.write(f"  Static     — deviance: {result_static.deviance:>12.4f}"
            f"  pseudo-R2: {pseudo_r2_static:.6f}\n")
    f.write(f"  Deviance improvement (static - TVC): {deviance_improvement:.4f}"
            f"  df gained: {df_improvement}\n")
    pct_improvement = 100.0 * deviance_improvement / result_static.deviance
    f.write(f"  Pct improvement in deviance: {pct_improvement:.4f}%\n\n")

    f.write("KEY TVC RESULTS — CONTEMPORANEOUS MACRO HAZARD RATIOS\n\n")
    f.write("  Reference dHPI bin: hpi_0_5 (0% to +5% HPI growth)\n")
    f.write("  Reference dUR  bin: ur_-1_0  (−1% to 0% UR change; slight improvement)\n\n")

    f.write("  House-price bins (vs hpi_0_5 reference):\n")
    for _, r in hpi_rows.sort_values("term").iterrows():
        f.write(f"    {r['term']:45s}  HR={r['hr']:.4f}  p={r['p_value']:.4f}\n")
    f.write("\n")

    f.write("  Unemployment bins (vs ur_-1_0 reference):\n")
    for _, r in ur_rows.sort_values("term").iterrows():
        f.write(f"    {r['term']:45s}  HR={r['hr']:.4f}  p={r['p_value']:.4f}\n")
    f.write("\n")

    f.write("INTERPRETATION\n\n")
    f.write("  Question: Does charge-off hazard spike in person-periods coinciding\n")
    f.write("  with a contemporaneous local house-price decline or unemployment spike?\n\n")

    if hpi_decline_hr is not None and hpi_decline_hr > 1.05 and hpi_decline_p < 0.05:
        f.write(f"  CONFIRM (dHPI): Severe local HPI declines (< -10%) raise the hazard\n")
        f.write(f"  ratio by {hpi_decline_hr:.2f}x (p={hpi_decline_p:.4f}) vs stable-growth periods.\n")
    elif hpi_decline_hr is not None:
        f.write(f"  MIXED/WEAK (dHPI): Large HPI-decline HR = {hpi_decline_hr:.4f}"
                f"  p={hpi_decline_p:.4f}\n")
        f.write(f"  -> Limited evidence that contemporaneous HPI declines elevate hazard.\n")

    if ur_spike_hr is not None and ur_spike_hr > 1.05 and ur_spike_p < 0.05:
        f.write(f"\n  CONFIRM (dUR): Large unemployment spikes (>+2pp) raise the hazard\n")
        f.write(f"  ratio by {ur_spike_hr:.2f}x (p={ur_spike_p:.4f}) vs stable-unemployment periods.\n")
    elif ur_spike_hr is not None:
        f.write(f"\n  MIXED/WEAK (dUR): Large UR-spike HR = {ur_spike_hr:.4f}"
                f"  p={ur_spike_p:.4f}\n")
        f.write(f"  -> Limited evidence that contemporaneous UR spikes elevate hazard.\n")

    f.write(f"\n  Fit improvement: {pct_improvement:.2f}% reduction in deviance.\n")
    if pct_improvement > 1.0:
        f.write("  -> Time-varying macro DOES improve fit meaningfully over static model.\n")
    else:
        f.write("  -> Time-varying macro adds only marginal fit beyond static covariates.\n")

    f.write("\n  Ceiling note: macro is annual + state/county level; person-period\n")
    f.write("  aggregation; realized-shock endogeneity (surviving loans are selected);\n")
    f.write("  imputed missing geo/macro; cloglog discrete-time; right-censored.\n")

print(f"  wrote {summary_path}")

# ---------------------------------------------------------------------------
# 8.  Write README.md
# ---------------------------------------------------------------------------
readme_path = os.path.join(OUT_DIR, "README.md")
readme_content = f"""# Hazard TVC: Time-Varying Macro Covariates

## Hypothesis

Charge-off hazard in any given person-period (loan-age year) is elevated when
the contemporaneous LOCAL macro environment is deteriorating: a negative `dHPI_1yr`
(house-price decline in the county/MSA that fiscal year) raises the discrete-time
hazard, and a positive `dUR_1yr` (unemployment spike) also raises hazard.

The key novelty vs the static hazard model: each period gets the macro shock
experienced in **that calendar year** (`approval_fy + p - 1`), not the origination-time
value.  A loan approved in 2005 gets 2005's local macro in period 1, 2006's in period 2.

## Disconfirming Scenario

**(D-TVC)** The time-varying macro adds nothing beyond static vintage/sector controls.
dHPI and dUR hazard ratios are near 1.0 or statistically insignificant, and the
deviance improvement over the static-covariate model is negligible (<1%). This would
indicate that `C(fy_bucket)` already absorbs aggregate macro timing, and that annual
state/county granularity is insufficient to detect within-loan variation in hazard.

**(D-ENDOGENEITY)** Even if the TVC macro coefficients are significant, they reflect
realized-shock endogeneity: loans that survive to later periods are a selected sample
of better credits. Contemporaneous macro co-movement is mechanistic, not causal.

## Method

- Discrete-time cause-specific cloglog hazard (Binomial GLM, HC1 robust SEs)
- Risk set: PIF + CHGOFF + CENSORED, t_months ≥ 0; K = min(12, ceil(t_months/12)) periods
- **TVC join**: `loan -> geo_crosswalk (fips5) -> macro_panel` on `(fips5, year=calendar_year)`
  - `dHPI_1yr`: 1-year % change in county/MSA HPI
  - `dUR_1yr`: 1-year pp change in state UR
  - Missing geo/macro: median-imputed + `macro_miss` flag
- Cell aggregation in DuckDB (never materializes full person-period table)
- Static-only model on the same cells for direct deviance comparison

## Key Findings

See `model_summary.txt` for full results and `hazard_tvc_ratios.csv` for all HRs.

| Metric | TVC Model | Static Model |
|--------|-----------|--------------|
| Deviance | {result_tvc.deviance:.1f} | {result_static.deviance:.1f} |
| Pseudo-R2 | {pseudo_r2_tvc:.4f} | {pseudo_r2_static:.4f} |
| Deviance improvement | {deviance_improvement:.1f} ({100.0*deviance_improvement/result_static.deviance:.2f}%) | — |

## Files

- `fit_hazard_tvc.py` — analysis script
- `hazard_tvc_ratios.csv` — hazard ratios for all TVC + static covariates + fit stats
- `model_summary.txt` — interpretation and fit comparison
- `README.md` — this file
- `summary.md` — concise findings for the paper

## Data

- `data/parquet/sba_7a.parquet` — {n_loans:,} loans in risk set
- `data/parquet/geo_crosswalk.parquet` — county -> fips5 mapping
- `data/parquet/macro_panel.parquet` — fips5/year panel: dHPI_1yr, dUR_1yr
"""
with open(readme_path, "w") as f:
    f.write(readme_content)
print(f"  wrote {readme_path}")

# ---------------------------------------------------------------------------
# 9.  Write summary.md
# ---------------------------------------------------------------------------
summary_md_path = os.path.join(OUT_DIR, "summary.md")

# Build concise HR summary text
if hpi_decline_hr is not None:
    hpi_text = (f"severe HPI decline (<-10%) HR = {hpi_decline_hr:.3f} (p={hpi_decline_p:.4f}) "
                f"vs stable-growth reference")
else:
    hpi_text = "see hazard_tvc_ratios.csv"

if ur_spike_hr is not None:
    ur_text = (f"large UR spike (>+2pp) HR = {ur_spike_hr:.3f} (p={ur_spike_p:.4f}) "
               f"vs stable-UR reference")
else:
    ur_text = "see hazard_tvc_ratios.csv"

summary_md_content = f"""# Summary: Time-Varying Macro Hazard (Spec E / Dynamic Hazard)

## Dynamic-Hazard Result

Discrete-time cloglog hazard with **contemporaneous** local macro shocks.
For each loan-age year (person-period), the macro covariates (`dHPI_1yr`,
`dUR_1yr`) reflect the LOCAL shock in the **calendar year that period occurs**,
not the origination-year snapshot.

**House-price channel**: {hpi_text}.

**Unemployment channel**: {ur_text}.

## Fit Comparison vs Static Hazard

| Model | Deviance | Pseudo-R2 |
|-------|----------|-----------|
| TVC (macro bins + static) | {result_tvc.deviance:.2f} | {pseudo_r2_tvc:.4f} |
| Static (no macro bins)    | {result_static.deviance:.2f} | {pseudo_r2_static:.4f} |
| Improvement               | {deviance_improvement:.2f} ({100.0*deviance_improvement/result_static.deviance:.2f}%) | {pseudo_r2_tvc-pseudo_r2_static:.4f} |

Cohort / cell N: {n_loans:,} loans; {n_exposures:,} person-periods;
{n_events:,} charge-off events; {len(cells_df):,} aggregated cells.

## Honest Ceiling

- **Macro granularity**: annual + state/county. Year-to-year variation within
  a single loan's life is coarse; sub-annual or MSA-level shocks are averaged away.
- **Person-period aggregation**: cells aggregate heterogeneous loans; fine-grained
  heterogeneity not captured.
- **Realized-shock endogeneity**: loans surviving to later periods are a selected
  sample of better credits. Contemporaneous macro association is mechanistic
  co-movement, not causal identification.
- **Cloglog discrete-time**: approximates continuous-time hazard; annual intervals
  are wide relative to the default timing process.
- **Right-censoring**: CENSORED loans contribute risk time but not events; hazard
  estimates are cause-specific for charge-off.
- **Missing macro**: ~{int(cells_df.loc[cells_df['macro_miss']==1,'exposures'].sum()):,}
  person-periods with no geo/macro match are median-imputed + flagged.
"""
with open(summary_md_path, "w") as f:
    f.write(summary_md_content)
print(f"  wrote {summary_md_path}")

# ---------------------------------------------------------------------------
# 10.  Console headline
# ---------------------------------------------------------------------------
print("\n" + "=" * 65)
print("HEADLINE RESULTS — TVC HAZARD")
print("=" * 65)
print(f"Loans: {n_loans:,}  Person-periods: {n_exposures:,}  Events: {n_events:,}")
print(f"TVC cells: {len(cells_df):,}")
print(f"TVC Pseudo-R2: {pseudo_r2_tvc:.4f}  Static Pseudo-R2: {pseudo_r2_static:.4f}")
print(f"Deviance improvement: {deviance_improvement:.2f} ({100.*deviance_improvement/result_static.deviance:.2f}%)")
print(f"\nHPI bins (vs hpi_0_5 reference):")
for _, r in hpi_rows.sort_values("term").iterrows():
    print(f"  {r['term']:42s}  HR={r['hr']:.4f}  p={r['p_value']:.4f}")
print(f"\nUR bins (vs ur_-1_0 reference):")
for _, r in ur_rows.sort_values("term").iterrows():
    print(f"  {r['term']:42s}  HR={r['hr']:.4f}  p={r['p_value']:.4f}")
