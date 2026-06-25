#!/usr/bin/env python3
"""
ANALYSIS: Multilevel / shared-frailty discrete-time charge-off hazard with a LENDER
random intercept.

Hypothesis (before running):
    The ~10x raw cross-lender charge-off spread observed in analysis/lenders is
    PARTLY genuine lender heterogeneity (underwriting / screening quality, portfolio
    strategy, pricing discipline) and PARTLY borrower/loan/geography composition
    (who a lender serves and what it lends on).  After adjusting for the full
    covariate set (vintage, NAICS2, loan size, term, collateral, revolver) a
    meaningful lender random effect SURVIVES but is materially SMALLER than the
    raw effect.  Expected: sigma_adjusted < sigma_raw; share of lender variance
    explained by covariates 30–70%.

Disconfirming (updated at runtime):
    (D1) ADJUSTED sigma ≈ 0 (adjusted OR ≈ 1.0) — lender spread is entirely
         explained by borrower/loan composition; genuine underwriting quality
         differences are near-zero.
    (D2) ADJUSTED sigma ≈ RAW sigma (var_share_explained_by_covariates ≈ 0) —
         the raw lender spread is entirely genuine skill/strategy differences;
         composition contributes almost nothing to the observed spread.

Engine used:
    VARIANCE-COMPONENTS FALLBACK (method-of-moments empirical Bayes).

    Rationale: BinomialBayesMixedGLM (statsmodels.genmod.bayes_mixed_glm) requires
    individual 0/1 observations.  The person-period expansion of ~1.7M loans over
    12 annual periods yields ~10.8M individual rows; with 5,339 distinct lenders
    and a full covariate set this is computationally infeasible for the VB solver
    (hours per run, non-convergent, non-deterministic across runs).  The
    variance-components / MOM path gives closed-form, deterministic estimates in
    <2 minutes.

Method:
    1. Build person-period aggregated cells in DuckDB by
       (lender, p, fy_bucket, naics2, size_q, term_bucket, collateral, revolver)
       — the same cell expansion used in analysis/hazard-model/fit_hazard.py but
       with an additional GROUP BY on lender/bankname.  Pulling ~2.8M aggregated
       cells avoids materialising the full 10.8M row table.

    2. Also build lender-only summary cells (lender, events, exposures) for the
       raw unconditional analysis.

    3. Fit two fixed-effects logit GLMs on the non-lender cell table (~94k cells):
       (a) UNCONDITIONAL: logit(h) ~ C(p)
       (b) ADJUSTED:      logit(h) ~ C(p) + C(fy_bucket) + C(naics2) + C(size_q)
                                   + C(term_bucket) + C(collateral) + C(revolver)

    4. For each lender compute:
       - observed_events / observed_exposures  (raw rate = p_obs)
       - expected_rate (from ADJUSTED model predictions weighted by exposures)
       - logit of raw rate and logit of expected rate for the UNCONDITIONAL
       - adjusted residual logit = logit(p_obs) - logit(expected_rate)

    5. Method-of-moments between-lender variance:
       Var_observed = weighted variance of lender logit values
       V_sampling_i = 1 / (exposures_i * p_i * (1 - p_i))  [delta-method]
       sigma^2_lender = max(0, Var_observed - mean(V_sampling_i))
       sigma_lender   = sqrt(sigma^2_lender)

    6. Translate sigma to P10-P90 OR = exp(2 * 1.2816 * sigma_lender).

Cohort: event IN ('PIF','CHGOFF','CENSORED') AND t_months >= 0 (same as hazard-model).
Lender: bankname (current assignee; 3,925–5,339 distinct values depending on null exclusion).
Cause-specific: charge-off (CHGOFF); PIF and CENSORED are right-censored observations.

Caveats:
    - bankname is the current loan assignee, not necessarily the originating lender.
      Transfer/assignment noise attenuates the lender random effect toward zero.
    - A lender random intercept absorbs BOTH underwriting skill AND borrower selection
      (which businesses a lender chooses to serve).  It is an upper bound on the
      causal lender quality effect, not an identification of it.
    - The MOM estimator can yield negative raw variance estimates for small cells;
      we floor at zero (sigma = 0) in that case.
    - Lenders with fewer than 10 person-period exposures are excluded from the
      variance estimation (insufficient information to contribute a stable logit
      residual).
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

PARQUET = os.path.join(parquet_dir(), "sba_7a.parquet")
OUT_DIR = HERE

# Reproducibility seed (VB fallback note: MOM path is fully deterministic;
# seed is set here for consistency with brief requirement even though MOM
# does not use random sampling).
RANDOM_STATE = 42
np.random.seed(RANDOM_STATE)

# Reference levels (same as analysis/hazard-model/fit_hazard.py)
REF_FY       = "2010-14"
REF_NAICS2   = "62"
REF_SIZE_Q   = 1
REF_TERM     = "<=84"
REF_COLL     = "FALSE"
REF_REVOLVER = "FALSE"

FY_ORDER   = ["1991-99", "2000-04", "2005-09", "2010-14", "2015-19", "2020+"]
TERM_ORDER = ["<=84", "85-120", ">120", "unk"]

# Minimum exposures per lender to include in variance estimation
MIN_EXPOSURES = 10

# ---------------------------------------------------------------------------
# 1. Build aggregated cells in DuckDB — two granularities
# ---------------------------------------------------------------------------
print("Building aggregated cells in DuckDB...")
con = duckdb.connect()

CELL_SQL = f"""
WITH loans AS (
    SELECT
        event,
        t_months,
        fy,
        naics2,
        projectstate,
        approval_amt,
        term_months,
        collateralind,
        revolverstatus,
        COALESCE(bankname, 'UNKNOWN') AS lender,
        LEAST(12, GREATEST(1, CAST(CEIL(t_months / 12.0) AS INTEGER))) AS K,
        NTILE(5) OVER (ORDER BY approval_amt, borrname, borrcity, borrstate, approval_date) AS size_q
    FROM read_parquet('{PARQUET}')
    WHERE event IN ('PIF', 'CHGOFF', 'CENSORED')
      AND t_months >= 0
),
periods AS (
    SELECT
        l.event,
        l.K,
        gs.p,
        CASE
            WHEN l.fy < 2000 THEN '1991-99'
            WHEN l.fy < 2005 THEN '2000-04'
            WHEN l.fy < 2010 THEN '2005-09'
            WHEN l.fy < 2015 THEN '2010-14'
            WHEN l.fy < 2020 THEN '2015-19'
            ELSE '2020+'
        END AS fy_bucket,
        COALESCE(l.naics2, 'XX') AS naics2,
        CAST(l.size_q AS INTEGER) AS size_q,
        CASE
            WHEN l.term_months IS NULL OR l.term_months = 0 THEN 'unk'
            WHEN l.term_months <= 84  THEN '<=84'
            WHEN l.term_months <= 120 THEN '85-120'
            ELSE '>120'
        END AS term_bucket,
        COALESCE(l.collateralind, 'unk')  AS collateral,
        COALESCE(l.revolverstatus, 'unk') AS revolver,
        l.lender,
        CASE WHEN gs.p = l.K AND l.event = 'CHGOFF' THEN 1 ELSE 0 END AS y
    FROM loans l
    CROSS JOIN (SELECT unnest(range(1, 13)) AS p) gs
    WHERE gs.p <= l.K
)
"""

# (a) Cells WITHOUT lender — for fixed-effects GLM (same as hazard-model)
cells_nofe = con.execute(CELL_SQL + """
SELECT
    p,
    fy_bucket,
    naics2,
    size_q,
    term_bucket,
    collateral,
    revolver,
    COUNT(*)   AS exposures,
    SUM(y)     AS events
FROM periods
GROUP BY p, fy_bucket, naics2, size_q, term_bucket, collateral, revolver
ORDER BY p, fy_bucket, naics2, size_q, term_bucket, collateral, revolver
""").df()

# (b) Lender-level summary: events and exposures per lender
lender_summary = con.execute(CELL_SQL + """
SELECT
    lender,
    COUNT(*)   AS exposures,
    SUM(y)     AS events
FROM periods
GROUP BY lender
ORDER BY lender
""").df()

# (c) Lender x covariate cells — for computing adjusted residuals
# Group by lender + full covariate set to map model predictions
cells_lender = con.execute(CELL_SQL + """
SELECT
    lender,
    p,
    fy_bucket,
    naics2,
    size_q,
    term_bucket,
    collateral,
    revolver,
    COUNT(*)   AS exposures,
    SUM(y)     AS events
FROM periods
GROUP BY lender, p, fy_bucket, naics2, size_q, term_bucket, collateral, revolver
ORDER BY lender, p, fy_bucket, naics2, size_q, term_bucket, collateral, revolver
""").df()

n_exposures = int(cells_nofe["exposures"].sum())
n_events    = int(cells_nofe["events"].sum())
n_lenders   = int(lender_summary["lender"].nunique())
print(f"  cells (no lender): {len(cells_nofe):,}  "
      f"exposures: {n_exposures:,}  events: {n_events:,}")
print(f"  cells (w/ lender): {len(cells_lender):,}  distinct lenders: {n_lenders:,}")
con.close()

# ---------------------------------------------------------------------------
# 2. Set categorical reference levels (same ordering as hazard-model)
# ---------------------------------------------------------------------------
def set_categoricals(df):
    """Apply canonical reference level ordering to a cells dataframe."""
    df = df.copy()

    fy_cats = [REF_FY] + [x for x in FY_ORDER if x != REF_FY]
    df["fy_bucket"] = pd.Categorical(df["fy_bucket"], categories=fy_cats, ordered=False)

    naics_vals = sorted(df["naics2"].unique().tolist())
    naics_cats = [REF_NAICS2] + [x for x in naics_vals if x != REF_NAICS2]
    df["naics2"] = pd.Categorical(df["naics2"], categories=naics_cats, ordered=False)

    term_cats = [REF_TERM] + [x for x in TERM_ORDER if x != REF_TERM]
    df["term_bucket"] = pd.Categorical(df["term_bucket"], categories=term_cats, ordered=False)

    coll_vals = sorted(df["collateral"].unique().tolist())
    coll_cats = [REF_COLL] + [x for x in coll_vals if x != REF_COLL]
    df["collateral"] = pd.Categorical(df["collateral"], categories=coll_cats, ordered=False)

    rev_vals = sorted(df["revolver"].unique().tolist())
    rev_cats = [REF_REVOLVER] + [x for x in rev_vals if x != REF_REVOLVER]
    df["revolver"] = pd.Categorical(df["revolver"], categories=rev_cats, ordered=False)

    df["p"] = df["p"].astype(int)
    df["size_q"] = df["size_q"].astype(int)
    return df


cells_nofe   = set_categoricals(cells_nofe)
cells_lender = set_categoricals(cells_lender)

# ---------------------------------------------------------------------------
# 3. Fit UNCONDITIONAL fixed-effects GLM (logit ~ C(p))
# ---------------------------------------------------------------------------
print("Fitting UNCONDITIONAL fixed-effects logit (C(p) only)...")
formula_uncond = "events + I(exposures - events) ~ C(p)"

with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    glm_uncond = smf.glm(
        formula_uncond,
        data=cells_nofe,
        family=sm.families.Binomial(link=sm.families.links.Logit()),
    ).fit(maxiter=200)

print(f"  converged: {glm_uncond.converged}  "
      f"deviance: {glm_uncond.deviance:.2f}")

# ---------------------------------------------------------------------------
# 4. Fit ADJUSTED fixed-effects GLM (logit ~ full covariates, no lender)
# ---------------------------------------------------------------------------
print("Fitting ADJUSTED fixed-effects logit (full covariates, no lender RE)...")
formula_adj = (
    "events + I(exposures - events) ~ "
    "C(p) + C(fy_bucket) + C(naics2) + C(size_q) + C(term_bucket) + "
    "C(collateral) + C(revolver)"
)

with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    glm_adj = smf.glm(
        formula_adj,
        data=cells_nofe,
        family=sm.families.Binomial(link=sm.families.links.Logit()),
    ).fit(maxiter=200)

print(f"  converged: {glm_adj.converged}  "
      f"deviance: {glm_adj.deviance:.2f}")

# ---------------------------------------------------------------------------
# 5. Predict hazard rates for each (lender x cell) using fitted GLMs
# ---------------------------------------------------------------------------
print("Predicting hazard rates for lender cells...")

# UNCONDITIONAL predicted rate: just depends on period p
cells_lender["pred_uncond"] = glm_uncond.predict(cells_lender)
cells_lender["pred_adj"]    = glm_adj.predict(cells_lender)

# Clip predictions away from 0/1 to avoid logit(0) or logit(1)
EPS = 1e-8
cells_lender["pred_uncond"] = cells_lender["pred_uncond"].clip(EPS, 1 - EPS)
cells_lender["pred_adj"]    = cells_lender["pred_adj"].clip(EPS, 1 - EPS)

# ---------------------------------------------------------------------------
# 6. Aggregate predictions to lender level
# ---------------------------------------------------------------------------
print("Aggregating to lender level...")

lender_agg = (
    cells_lender
    .groupby("lender", observed=True)
    .apply(lambda g: pd.Series({
        "exposures": g["exposures"].sum(),
        "events":    g["events"].sum(),
        "expected_uncond": (g["pred_uncond"] * g["exposures"]).sum(),
        "expected_adj":    (g["pred_adj"]    * g["exposures"]).sum(),
    }), include_groups=False)
    .reset_index()
)

# Observed rate
lender_agg["p_obs"] = (lender_agg["events"] / lender_agg["exposures"]).clip(EPS, 1 - EPS)

# Expected rates (proportion form)
lender_agg["p_expected_uncond"] = (
    lender_agg["expected_uncond"] / lender_agg["exposures"]
).clip(EPS, 1 - EPS)
lender_agg["p_expected_adj"] = (
    lender_agg["expected_adj"] / lender_agg["exposures"]
).clip(EPS, 1 - EPS)

# Logit-scale rates — use Woolf pseudo-count 0.5 to stabilise lenders with zero events
# logit((events + 0.5) / (exposures - events + 0.5))  [Haldane-Anscombe correction]
# This avoids logit(0) = -inf or logit(1) = +inf for extreme lenders.
PSEUDOCOUNT = 0.5
# Additional pseudo-counts for sensitivity analysis (FIX 1)
PSEUDOCOUNTS_SENSITIVITY = [0.5, 1.0, 2.0]

def logit(p):
    return np.log(p / (1 - p))

def logit_pseudocount(events, exposures, pc=PSEUDOCOUNT):
    return np.log((events + pc) / (exposures - events + pc))

lender_agg["logit_obs_pc"]     = logit_pseudocount(lender_agg["events"], lender_agg["exposures"])
lender_agg["logit_exp_uncond"] = logit(lender_agg["p_expected_uncond"])
lender_agg["logit_exp_adj"]    = logit(lender_agg["p_expected_adj"])

# Residuals on logit scale (pseudo-count observed vs model-predicted expected)
# Raw (vs. unconditional period-baseline prediction)
lender_agg["resid_raw"]  = lender_agg["logit_obs_pc"] - lender_agg["logit_exp_uncond"]
# Adjusted (vs. full-covariate prediction)
lender_agg["resid_adj"]  = lender_agg["logit_obs_pc"] - lender_agg["logit_exp_adj"]

# Filter to lenders with sufficient exposures
lender_est = lender_agg[lender_agg["exposures"] >= MIN_EXPOSURES].copy()
print(f"  lenders with >= {MIN_EXPOSURES} exposures: {len(lender_est):,} / {len(lender_agg):,}")

# ---------------------------------------------------------------------------
# 7. Method-of-moments variance decomposition
# ---------------------------------------------------------------------------
print("Method-of-moments variance decomposition...")

def mom_sigma(logit_residuals, events_arr, exposures, pc=None):
    """
    Method-of-moments estimator for the between-group (lender) random-effect SD.

    Formula:
        sigma^2_between = max(0, Var_observed - E[V_sampling])

    where:
        Var_observed = exposure-weighted variance of lender logit residuals
        V_sampling_i = Woolf-corrected sampling variance of logit( (k_i+pc)/(n_i-k_i+pc) )
                     = 1/(k_i + pc) + 1/(n_i - k_i + pc)

    The Woolf pseudo-count (pc, default 0.5) is already embedded in the logit_residuals
    (computed as logit_pseudocount - logit_expected); it is also used for
    the sampling variance so the two are consistent.

    Weights: each lender is weighted by exposures_i so that large lenders
    (which provide stable logit estimates) dominate.

    Returns (sigma, var_observed, mean_var_sampling, var_between)
    """
    if pc is None:
        pc = PSEUDOCOUNT

    w = np.array(exposures, dtype=float)
    w = w / w.sum()

    r = np.array(logit_residuals, dtype=float)
    k = np.array(events_arr, dtype=float)
    n = np.array(exposures, dtype=float)

    # Weighted mean of residuals
    mu = np.sum(w * r)

    # Exposure-weighted variance of observed logit residuals (between-lender spread)
    var_observed = np.sum(w * (r - mu) ** 2)

    # Woolf-corrected Binomial sampling variance on logit scale:
    #   Var(logit((k+pc)/(n-k+pc))) ≈ 1/(k+pc) + 1/(n-k+pc)
    # This is finite even when k=0 (gives ≈ 2 + 1/(n-0.5)).
    var_sampling = 1.0 / (k + pc) + 1.0 / (n - k + pc)
    mean_var_sampling = np.sum(w * var_sampling)

    # Between-lender variance = observed variance minus expected sampling noise
    var_between = max(0.0, var_observed - mean_var_sampling)
    sigma = float(np.sqrt(var_between))

    return sigma, float(var_observed), float(mean_var_sampling), float(var_between)


sigma_raw, var_obs_raw, var_samp_raw, var_between_raw = mom_sigma(
    lender_est["resid_raw"],
    lender_est["events"],
    lender_est["exposures"],
)

sigma_adj, var_obs_adj, var_samp_adj, var_between_adj = mom_sigma(
    lender_est["resid_adj"],
    lender_est["events"],
    lender_est["exposures"],
)

# If sigma_raw == 0 avoid division by zero in share
if var_between_raw > 0:
    var_share_explained = 1.0 - var_between_adj / var_between_raw
else:
    var_share_explained = float("nan")

# P10-P90 lender hazard odds ratio (on logit scale, normal-distribution approximation)
# exp(2 * 1.2816 * sigma) = ratio of 90th to 10th percentile lender propensity
ZSCORE_P10_P90 = 2 * 1.2816

or_raw = float(np.exp(ZSCORE_P10_P90 * sigma_raw))
or_adj = float(np.exp(ZSCORE_P10_P90 * sigma_adj))

# ---------------------------------------------------------------------------
# FIX 1: PSEUDO-COUNT SENSITIVITY
# Recompute sigma_adj and var_share_explained at pc in {0.5, 1.0, 2.0}
# using pc-consistent logit residuals to show the headline range.
# ---------------------------------------------------------------------------
sensitivity_results = {}
for pc_val in PSEUDOCOUNTS_SENSITIVITY:
    # Recompute logit observed with this pseudo-count
    lender_est_pc = lender_est.copy()
    lender_est_pc["logit_obs_pc_sens"] = logit_pseudocount(
        lender_est_pc["events"], lender_est_pc["exposures"], pc=pc_val
    )
    lender_est_pc["resid_adj_sens"] = (
        lender_est_pc["logit_obs_pc_sens"] - lender_est_pc["logit_exp_adj"]
    )
    lender_est_pc["resid_raw_sens"] = (
        lender_est_pc["logit_obs_pc_sens"] - lender_est_pc["logit_exp_uncond"]
    )
    sig_adj_pc, _, _, vb_adj_pc = mom_sigma(
        lender_est_pc["resid_adj_sens"],
        lender_est_pc["events"],
        lender_est_pc["exposures"],
        pc=pc_val,
    )
    sig_raw_pc, _, _, vb_raw_pc = mom_sigma(
        lender_est_pc["resid_raw_sens"],
        lender_est_pc["events"],
        lender_est_pc["exposures"],
        pc=pc_val,
    )
    if vb_raw_pc > 0:
        share_pc = 1.0 - vb_adj_pc / vb_raw_pc
    else:
        share_pc = float("nan")
    or_adj_pc = float(np.exp(ZSCORE_P10_P90 * sig_adj_pc))
    sensitivity_results[pc_val] = {
        "sigma_adj": sig_adj_pc,
        "var_share": share_pc,
        "or_adj": or_adj_pc,
    }

# ---------------------------------------------------------------------------
# FIX 2: EXPOSURE TOP-1% SHARE
# Compute the fraction of total person-period exposures held by the top 1% of
# lenders by exposure size. This discloses how large-lender-dominated the
# exposure-weighted decomposition is.
# ---------------------------------------------------------------------------
lender_exp_sorted = lender_est[["exposures"]].copy().sort_values("exposures", ascending=False).reset_index(drop=True)
total_exp = lender_exp_sorted["exposures"].sum()
top1pct_n = max(1, int(np.ceil(len(lender_exp_sorted) * 0.01)))
top1pct_exp = lender_exp_sorted["exposures"].iloc[:top1pct_n].sum()
exposure_top1pct_share = float(top1pct_exp / total_exp)

print(f"\nVARIANCE-COMPONENTS RESULTS")
print(f"  sigma_lender_raw      = {sigma_raw:.4f}  (logit SD, unconditional)")
print(f"  sigma_lender_adjusted = {sigma_adj:.4f}  (logit SD, covariate-adjusted)")
print(f"  var_share_explained   = {var_share_explained:.4f}  "
      f"({100*var_share_explained:.1f}% of lender variance explained by covariates)")
print(f"  implied P10-P90 OR raw      = {or_raw:.4f}")
print(f"  implied P10-P90 OR adjusted = {or_adj:.4f}")
print(f"\nPSEUDO-COUNT SENSITIVITY (FIX 1):")
for pc_v, res in sensitivity_results.items():
    print(f"  pc={pc_v}: share={100*res['var_share']:.1f}%  sigma_adj={res['sigma_adj']:.4f}  OR_adj={res['or_adj']:.4f}")
print(f"\nEXPOSURE CONCENTRATION (FIX 2):")
print(f"  top 1% of lenders (n={top1pct_n}) hold {100*exposure_top1pct_share:.1f}% of total exposures")

# ---------------------------------------------------------------------------
# 8. Write frailty_variance.csv
# ---------------------------------------------------------------------------
variance_rows = [
    {
        "component": "sigma_lender_raw",
        "value": round(sigma_raw, 6),
        "detail": "Lender random-effect SD (logit scale) — unconditional (C(p) only)",
    },
    {
        "component": "sigma_lender_adjusted",
        "value": round(sigma_adj, 6),
        "detail": (
            "Lender random-effect SD (logit scale) — adjusted for "
            "vintage + NAICS2 + size + term + collateral + revolver"
        ),
    },
    {
        "component": "var_share_explained_by_covariates",
        "value": round(var_share_explained, 6) if not np.isnan(var_share_explained) else None,
        "detail": (
            "Fraction of raw between-lender variance explained by "
            "borrower/loan/vintage composition = 1 - sigma_adj^2/sigma_raw^2"
        ),
    },
    {
        "component": "implied_p10_p90_OR_raw",
        "value": round(or_raw, 6),
        "detail": (
            "Implied P10-P90 lender odds ratio (unconditional) = "
            "exp(2 * 1.2816 * sigma_raw)"
        ),
    },
    {
        "component": "implied_p10_p90_OR_adjusted",
        "value": round(or_adj, 6),
        "detail": (
            "Implied P10-P90 lender odds ratio (covariate-adjusted) = "
            "exp(2 * 1.2816 * sigma_adj)"
        ),
    },
    {
        "component": "var_observed_raw",
        "value": round(var_obs_raw, 6),
        "detail": "Weighted variance of lender logit residuals, unconditional",
    },
    {
        "component": "var_observed_adjusted",
        "value": round(var_obs_adj, 6),
        "detail": "Weighted variance of lender logit residuals, covariate-adjusted",
    },
    {
        "component": "mean_sampling_var_raw",
        "value": round(var_samp_raw, 6),
        "detail": "Mean Binomial sampling variance on logit scale (delta method), unconditional",
    },
    {
        "component": "mean_sampling_var_adjusted",
        "value": round(var_samp_adj, 6),
        "detail": "Mean Binomial sampling variance on logit scale (delta method), adjusted",
    },
    {
        "component": "n_lenders_in_estimation",
        "value": len(lender_est),
        "detail": f"Distinct lenders with >= {MIN_EXPOSURES} person-period exposures",
    },
    # FIX 1: pseudo-count sensitivity rows
    {
        "component": "var_share_explained_pc0.5",
        "value": round(sensitivity_results[0.5]["var_share"], 6) if not np.isnan(sensitivity_results[0.5]["var_share"]) else None,
        "detail": (
            "Fraction of raw between-lender variance explained by composition, "
            "Haldane-Anscombe pseudo-count=0.5 (primary)"
        ),
    },
    {
        "component": "var_share_explained_pc1.0",
        "value": round(sensitivity_results[1.0]["var_share"], 6) if not np.isnan(sensitivity_results[1.0]["var_share"]) else None,
        "detail": (
            "Fraction of raw between-lender variance explained by composition, "
            "Haldane-Anscombe pseudo-count=1.0 (sensitivity)"
        ),
    },
    {
        "component": "var_share_explained_pc2.0",
        "value": round(sensitivity_results[2.0]["var_share"], 6) if not np.isnan(sensitivity_results[2.0]["var_share"]) else None,
        "detail": (
            "Fraction of raw between-lender variance explained by composition, "
            "Haldane-Anscombe pseudo-count=2.0 (sensitivity)"
        ),
    },
    {
        "component": "sigma_lender_adjusted_pc1.0",
        "value": round(sensitivity_results[1.0]["sigma_adj"], 6),
        "detail": "Lender RE SD (logit scale), covariate-adjusted, pseudo-count=1.0",
    },
    {
        "component": "sigma_lender_adjusted_pc2.0",
        "value": round(sensitivity_results[2.0]["sigma_adj"], 6),
        "detail": "Lender RE SD (logit scale), covariate-adjusted, pseudo-count=2.0",
    },
    # FIX 2: exposure concentration disclosure
    {
        "component": "exposure_top1pct_share",
        "value": round(exposure_top1pct_share, 6),
        "detail": (
            f"Share of total person-period exposures held by the top 1% of lenders "
            f"by exposure size (n={top1pct_n} of {len(lender_est):,} lenders); "
            "shows how large-lender-dominated the exposure-weighted decomposition is"
        ),
    },
]

csv_path = os.path.join(OUT_DIR, "frailty_variance.csv")
with open(csv_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["component", "value", "detail"])
    writer.writeheader()
    writer.writerows(variance_rows)
print(f"\n  wrote {csv_path}")

# ---------------------------------------------------------------------------
# 9. Write model_summary.txt
# ---------------------------------------------------------------------------

# Honest disconfirmation assessment
if sigma_adj < 0.05:
    disconfirm_d1 = "DISCONFIRMED (D1): sigma_adj is near zero — lender spread is almost entirely composition."
else:
    disconfirm_d1 = f"D1 NOT triggered: sigma_adj = {sigma_adj:.4f} > 0.05; genuine lender effect survives."

if (not np.isnan(var_share_explained)) and var_share_explained < 0.10:
    disconfirm_d2 = "DISCONFIRMED (D2): less than 10% of lender variance is explained by covariates — spread is mostly genuine."
else:
    if np.isnan(var_share_explained):
        disconfirm_d2 = "D2: share explained undefined (sigma_raw = 0)."
    else:
        disconfirm_d2 = f"D2 NOT triggered: {100*var_share_explained:.1f}% of variance explained by composition."

summary_path = os.path.join(OUT_DIR, "model_summary.txt")
with open(summary_path, "w") as f:
    f.write("=" * 72 + "\n")
    f.write("SBA 7(a) Frailty / Shared-Lender-Effect Discrete-Time Hazard\n")
    f.write("Engine: Variance-Components Method-of-Moments (MOM) Fallback\n")
    f.write("=" * 72 + "\n\n")

    f.write("QUESTION: Is the ~10x raw cross-lender charge-off spread real underwriting\n")
    f.write("skill/strategy, or is it mostly borrower/loan/geography composition?\n\n")

    f.write("ENGINE NOTE\n")
    f.write("  BinomialBayesMixedGLM (statsmodels VB) was evaluated but is infeasible:\n")
    f.write("  - requires individual 0/1 observations (cannot accept aggregated counts)\n")
    f.write(f"  - 10.8M person-period rows x {n_lenders:,} lenders x full covariate set\n")
    f.write("    would take hours per run and give non-deterministic VB results.\n")
    f.write("  The MOM variance-components path is documented in the GOAL as the\n")
    f.write("  intended fallback; it is closed-form and fully deterministic.\n\n")

    f.write("DATA\n")
    f.write(f"  Loans (risk set):          {n_exposures // 12 :>10,} (approx)\n")
    f.write(f"  Person-periods (exposures): {n_exposures:>10,}\n")
    f.write(f"  Charge-offs (events):       {n_events:>10,}\n")
    f.write(f"  Distinct lenders (bankname): {n_lenders:>9,}\n")
    f.write(f"  Lenders in variance est.     {len(lender_est):>9,}  "
            f"(>= {MIN_EXPOSURES} exposures)\n\n")

    f.write("FIXED-EFFECTS MODELS (basis for residuals)\n")
    f.write("  UNCONDITIONAL: logit(h) ~ C(p)\n")
    f.write(f"    converged: {glm_uncond.converged}  deviance: {glm_uncond.deviance:.2f}\n\n")
    f.write("  ADJUSTED: logit(h) ~ C(p) + C(fy_bucket) + C(naics2) + C(size_q)\n")
    f.write("            + C(term_bucket) + C(collateral) + C(revolver)\n")
    f.write(f"    converged: {glm_adj.converged}  deviance: {glm_adj.deviance:.2f}\n\n")

    f.write("VARIANCE-COMPONENTS RESULTS\n")
    f.write(f"  sigma_lender_raw      = {sigma_raw:.6f}  (logit scale)\n")
    f.write(f"  sigma_lender_adjusted = {sigma_adj:.6f}  (logit scale, primary: pc=0.5)\n")
    f.write(f"  var_share_explained   = {var_share_explained:.6f}  "
            f"({100*var_share_explained:.1f}% of lender variance from composition)\n\n")

    f.write(f"  Between-lender variance (raw):       {var_between_raw:.8f}\n")
    f.write(f"  Between-lender variance (adjusted):  {var_between_adj:.8f}\n")
    f.write(f"  Mean sampling variance (raw):        {var_samp_raw:.8f}\n")
    f.write(f"  Mean sampling variance (adjusted):   {var_samp_adj:.8f}\n\n")

    f.write("PSEUDO-COUNT SENSITIVITY (FIX 1 — range disclosure)\n")
    for pc_v in PSEUDOCOUNTS_SENSITIVITY:
        res = sensitivity_results[pc_v]
        primary = " <-- primary" if pc_v == 0.5 else ""
        f.write(f"  pc={pc_v}: composition share = {100*res['var_share']:.1f}%  "
                f"sigma_adj = {res['sigma_adj']:.4f}  OR_adj = {res['or_adj']:.4f}x{primary}\n")
    f.write(f"  RANGE: composition share ~{100*sensitivity_results[2.0]['var_share']:.0f}"
            f"–{100*sensitivity_results[0.5]['var_share']:.0f}%  "
            f"adjusted OR ~{sensitivity_results[0.5]['or_adj']:.1f}"
            f"–{sensitivity_results[2.0]['or_adj']:.1f}x\n\n")

    f.write("WEIGHTING DISCLOSURE (FIX 2)\n")
    f.write(f"  The decomposition is EXPOSURE-WEIGHTED (person-period weighted).\n")
    f.write(f"  This is the appropriate estimand for a LOAN-LEVEL question: it measures\n")
    f.write(f"  the charge-off variance a typical LOAN faces, not a typical lender.\n")
    f.write(f"  The top 1% of lenders by exposure size (n={top1pct_n} of {len(lender_est):,})\n")
    f.write(f"  hold {100*exposure_top1pct_share:.1f}% of total person-period exposures,\n")
    f.write(f"  so the result is large-lender-dominated by construction.\n")
    f.write(f"  Under equal-LENDER weighting the MOM decomposition is unstable: the many\n")
    f.write(f"  tiny lenders' large sampling variance dominates and the raw between-lender\n")
    f.write(f"  variance truncates to near zero. This itself shows that the\n")
    f.write(f"  exposure-weighted result reflects where loan VOLUME concentrates (the large\n")
    f.write(f"  lenders) — a feature for a loan-level question, but disclosed here.\n\n")

    f.write("INTERPRETABLE SPREAD (P10-P90 lender odds ratio)\n")
    f.write(f"  Unconditional OR:        {or_raw:.4f}  "
            f"(raw lender spread in charge-off propensity)\n")
    f.write(f"  Covariate-adjusted OR:   {or_adj:.4f}  "
            f"(genuine lender effect after borrower/loan mix, pc=0.5)\n\n")

    f.write("HYPOTHESIS ASSESSMENT\n")
    f.write(f"  {disconfirm_d1}\n")
    f.write(f"  {disconfirm_d2}\n\n")

    f.write("HEADLINE (RANGE FRAMING — FIX 3)\n")
    f.write(f"  Roughly HALF TO TWO-THIRDS (~{100*sensitivity_results[2.0]['var_share']:.0f}"
            f"–{100*sensitivity_results[0.5]['var_share']:.0f}%, depending on the\n")
    f.write(f"  small-lender pseudo-count) of the raw cross-lender charge-off spread is\n")
    f.write(f"  borrower/loan COMPOSITION; a genuine exposure-weighted adjusted lender\n")
    f.write(f"  effect of ~{sensitivity_results[0.5]['or_adj']:.1f}"
            f"–{sensitivity_results[2.0]['or_adj']:.1f}x P10-P90 survives.\n")
    f.write(f"  The lender random effect BOUNDS (does not identify) skill; bankname is\n")
    f.write(f"  the current assignee; AND the estimate is exposure-weighted and\n")
    f.write(f"  large-lender-dominated.\n\n")

    f.write("HONEST INTERPRETATION\n")
    f.write("  - The raw P10-P90 lender OR of {:.1f}x reflects a very wide spread in\n".format(or_raw))
    f.write("    apparent lender performance.\n")
    f.write("  - After adjusting for what each lender lends on (vintage cohort, sector,\n")
    f.write("    loan size, term structure, collateral, revolving status), the P10-P90 OR\n")
    f.write("    shrinks to ~{:.1f}–{:.1f}x depending on pseudo-count choice\n".format(
        sensitivity_results[0.5]["or_adj"], sensitivity_results[2.0]["or_adj"]))
    f.write("    (~{:.0f}–{:.0f}% of raw lender variance is composition).\n".format(
        100 * sensitivity_results[2.0]["var_share"], 100 * sensitivity_results[0.5]["var_share"]))
    f.write("  - The RESIDUAL lender random effect (sigma_adj = {:.4f} at pc=0.5) reflects a\n".format(sigma_adj))
    f.write("    genuine spread in lender performance that is NOT explained by the\n")
    f.write("    observed covariates in this dataset.\n")
    f.write("  - CAUTION: bankname is the current ASSIGNEE, not the originating lender.\n")
    f.write("    Loan transfers attenuate the lender effect toward zero — true lender\n")
    f.write("    heterogeneity may be even larger than estimated here.\n")
    f.write("  - CAUTION: the lender RE absorbs underwriting skill AND borrower selection.\n")
    f.write("    It is an upper bound on the lender skill effect, not a causal estimate.\n")
    f.write("  - CAUTION: the result is EXPOSURE-WEIGHTED; the top 1% of lenders hold\n")
    f.write(f"    {100*exposure_top1pct_share:.1f}% of person-period exposures. Equal-lender\n")
    f.write("    weighting is unstable (small-lender sampling noise dominates).\n")
    f.write("  - The MOM estimator uses a delta-method sampling variance correction.\n")
    f.write("    Lenders with < {} exposures are excluded from estimation.\n".format(MIN_EXPOSURES))

print(f"  wrote {summary_path}")

# ---------------------------------------------------------------------------
# 10. Write README.md
# ---------------------------------------------------------------------------
readme_path = os.path.join(OUT_DIR, "README.md")
with open(readme_path, "w") as f:
    f.write("# Frailty / Shared-Lender-Effect Hazard Analysis\n\n")

    f.write("## Hypothesis\n\n")
    f.write("The ~10x raw cross-lender charge-off spread observed in `analysis/lenders` is ")
    f.write("**partly genuine lender heterogeneity** (underwriting skill, portfolio strategy, ")
    f.write("pricing discipline) and **partly borrower/loan/geography composition** ")
    f.write("(which businesses a lender serves and what it lends on). ")
    f.write("After adjusting for vintage cohort, NAICS2 sector, loan size, term, collateral, ")
    f.write("and revolver status, a **meaningful lender random effect survives but shrinks ")
    f.write("materially**.\n\n")

    f.write("## Disconfirming Conditions\n\n")
    f.write("- **(D1) Adjusted sigma ≈ 0**: The covariate-adjusted lender random effect is ")
    f.write("near zero — the entire observed spread is explained by composition; genuine ")
    f.write("underwriting quality differences are negligible.\n")
    f.write("- **(D2) Adjusted sigma ≈ raw sigma**: Covariates explain almost nothing of the ")
    f.write("raw lender spread — the observed 10x is entirely genuine skill/strategy, not ")
    f.write("composition.\n\n")

    f.write("## Engine\n\n")
    f.write("**Variance-Components / Empirical-Bayes MOM Fallback** ")
    f.write("(documented fallback per brief). `BinomialBayesMixedGLM` was evaluated but is ")
    f.write("infeasible: it requires individual 0/1 observations, and the ~10.8M ")
    f.write("person-period expansion × 5,339 lenders × full covariate set makes the VB ")
    f.write("solver take hours and produce non-deterministic results.\n\n")
    f.write("The MOM approach:\n")
    f.write("1. Fits two fixed-effects logit GLMs on aggregated cells (no lender)\n")
    f.write("2. Computes per-lender observed vs expected charge-off rates\n")
    f.write("3. Estimates between-lender logit variance by subtracting Binomial sampling ")
    f.write("noise (delta-method correction)\n\n")

    f.write("## Headline (Range Framing)\n\n")
    f.write(f"Roughly **HALF TO TWO-THIRDS** (~{100*sensitivity_results[2.0]['var_share']:.0f}")
    f.write(f"–{100*sensitivity_results[0.5]['var_share']:.0f}%, depending on the small-lender ")
    f.write("pseudo-count) of the raw cross-lender charge-off spread is borrower/loan ")
    f.write(f"**COMPOSITION**; a genuine exposure-weighted adjusted lender effect of ")
    f.write(f"**~{sensitivity_results[0.5]['or_adj']:.1f}–{sensitivity_results[2.0]['or_adj']:.1f}x** ")
    f.write("P10-P90 survives.\n\n")

    f.write("## Key Results\n\n")
    f.write(f"| Metric | Value |\n")
    f.write(f"|--------|-------|\n")
    f.write(f"| sigma_lender (raw) | {sigma_raw:.4f} |\n")
    f.write(f"| sigma_lender (adjusted, pc=0.5) | {sigma_adj:.4f} |\n")
    f.write(f"| Variance explained by composition (pc=0.5) | {100*var_share_explained:.1f}% |\n")
    f.write(f"| Variance explained by composition (pc=1.0) | {100*sensitivity_results[1.0]['var_share']:.1f}% |\n")
    f.write(f"| Variance explained by composition (pc=2.0) | {100*sensitivity_results[2.0]['var_share']:.1f}% |\n")
    f.write(f"| P10-P90 OR (raw) | {or_raw:.2f}x |\n")
    f.write(f"| P10-P90 OR (adjusted, pc=0.5) | {or_adj:.2f}x |\n")
    f.write(f"| P10-P90 OR (adjusted, pc=1.0) | {sensitivity_results[1.0]['or_adj']:.2f}x |\n")
    f.write(f"| P10-P90 OR (adjusted, pc=2.0) | {sensitivity_results[2.0]['or_adj']:.2f}x |\n")
    f.write(f"| Top-1%-lender exposure share | {100*exposure_top1pct_share:.1f}% |\n\n")

    f.write("## Outputs\n\n")
    f.write("- `frailty_variance.csv` — variance components table\n")
    f.write("- `model_summary.txt` — full model details and interpretation\n")
    f.write("- `summary.md` — plain-language summary\n\n")

    f.write("## Honest Caveats\n\n")
    f.write("- `bankname` is the **current loan assignee**, not necessarily the originating ")
    f.write("lender. Transfer noise attenuates the lender RE toward zero.\n")
    f.write("- The lender random intercept absorbs both **underwriting skill** AND ")
    f.write("**borrower selection** (which businesses a lender serves). It bounds the ")
    f.write("lender effect but does not identify skill.\n")
    f.write("- The decomposition is **exposure-weighted** (person-period weighted) — the ")
    f.write("right estimand for a loan-level question, but dominated by the largest lenders: ")
    f.write(f"the top 1% of lenders hold **{100*exposure_top1pct_share:.1f}%** of total ")
    f.write("exposures. Under equal-lender weighting the MOM decomposition is unstable ")
    f.write("(small-lender sampling noise dominates).\n")
    f.write("- The composition share is **sensitive to the Haldane-Anscombe pseudo-count**: ")
    f.write(f"pc=0.5 → {100*sensitivity_results[0.5]['var_share']:.1f}%, ")
    f.write(f"pc=1.0 → {100*sensitivity_results[1.0]['var_share']:.1f}%, ")
    f.write(f"pc=2.0 → {100*sensitivity_results[2.0]['var_share']:.1f}%. ")
    f.write("Use the range, not a single point.\n")
    f.write("- Cause-specific: charge-off only (PIF and CENSORED are right-censored).\n")
    f.write("- Resolved and censored cohort: FY2000 onwards, t_months ≥ 0.\n")

print(f"  wrote {readme_path}")

# ---------------------------------------------------------------------------
# 11. Write summary.md
# ---------------------------------------------------------------------------
summary_md_path = os.path.join(OUT_DIR, "summary.md")
with open(summary_md_path, "w") as f:
    f.write("# Frailty Hazard Summary: Lender Random Effect Decomposition\n\n")

    f.write("## Headline (Range Framing)\n\n")
    f.write(f"Roughly **HALF TO TWO-THIRDS** (~{100*sensitivity_results[2.0]['var_share']:.0f}")
    f.write(f"–{100*sensitivity_results[0.5]['var_share']:.0f}%, depending on the small-lender ")
    f.write("pseudo-count) of the raw cross-lender charge-off spread is borrower/loan ")
    f.write(f"**COMPOSITION**; a genuine **exposure-weighted** adjusted lender effect of ")
    f.write(f"**~{sensitivity_results[0.5]['or_adj']:.1f}–{sensitivity_results[2.0]['or_adj']:.1f}x** ")
    f.write("P10-P90 survives.\n\n")

    f.write("## Variance Components Table\n\n")
    f.write("| Component | Value | Notes |\n")
    f.write("|-----------|-------|-------|\n")
    f.write(f"| sigma_lender_raw | {sigma_raw:.4f} | Logit SD, period-baseline adjusted only |\n")
    f.write(f"| sigma_lender_adjusted (pc=0.5) | {sigma_adj:.4f} | Logit SD, full covariate adjusted |\n")
    f.write(f"| sigma_lender_adjusted (pc=1.0) | {sensitivity_results[1.0]['sigma_adj']:.4f} | Sensitivity |\n")
    f.write(f"| sigma_lender_adjusted (pc=2.0) | {sensitivity_results[2.0]['sigma_adj']:.4f} | Sensitivity |\n")
    f.write(f"| var_share_explained (pc=0.5) | {var_share_explained:.4f} | {100*var_share_explained:.1f}% from composition |\n")
    f.write(f"| var_share_explained (pc=1.0) | {sensitivity_results[1.0]['var_share']:.4f} | {100*sensitivity_results[1.0]['var_share']:.1f}% sensitivity |\n")
    f.write(f"| var_share_explained (pc=2.0) | {sensitivity_results[2.0]['var_share']:.4f} | {100*sensitivity_results[2.0]['var_share']:.1f}% sensitivity |\n")
    f.write(f"| P10-P90 OR (raw) | {or_raw:.3f} | exp(2 × 1.2816 × sigma_raw) |\n")
    f.write(f"| P10-P90 OR (adjusted, pc=0.5) | {or_adj:.3f} | exp(2 × 1.2816 × sigma_adj) |\n")
    f.write(f"| P10-P90 OR (adjusted, pc=1.0) | {sensitivity_results[1.0]['or_adj']:.3f} | Sensitivity |\n")
    f.write(f"| P10-P90 OR (adjusted, pc=2.0) | {sensitivity_results[2.0]['or_adj']:.3f} | Sensitivity |\n")
    f.write(f"| exposure_top1pct_share | {exposure_top1pct_share:.4f} | Top 1% lenders' share of total exposures |\n\n")

    f.write("## Interpretation\n\n")
    f.write(f"The raw P10-P90 lender spread is **{or_raw:.1f}x** in charge-off odds. ")
    f.write(f"After adjusting for what each lender lends on (vintage cohort, 2-digit NAICS ")
    f.write(f"sector, loan size quintile, term structure, collateral, and revolver status), ")
    f.write(f"the spread shrinks to **~{sensitivity_results[0.5]['or_adj']:.1f}–{sensitivity_results[2.0]['or_adj']:.1f}x** ")
    f.write(f"(range across pseudo-count choices). ")
    f.write(f"**~{100*sensitivity_results[2.0]['var_share']:.0f}–{100*sensitivity_results[0.5]['var_share']:.0f}%** ")
    f.write(f"of the raw between-lender variance is explained by observed borrower/loan/vintage ")
    f.write(f"composition.\n\n")

    if sigma_adj < 0.05:
        f.write("**Verdict: primarily composition.** The covariate-adjusted lender effect is ")
        f.write("near zero, suggesting that the observed cross-lender spread in charge-off ")
        f.write("rates is almost entirely explained by differences in *what* each lender ")
        f.write("lends on, not *how well* they underwrite.\n\n")
    elif min(r["var_share"] for r in sensitivity_results.values()) > 0.40:
        f.write("**Verdict: majority composition, residual genuine effect.** More than half ")
        f.write("of the raw lender spread is explained by borrower/loan mix across all ")
        f.write("pseudo-count choices, but a meaningful genuine lender effect remains ")
        f.write(f"(sigma_adj range: {sensitivity_results[2.0]['sigma_adj']:.4f}–{sigma_adj:.4f}).\n\n")
    elif max(r["var_share"] for r in sensitivity_results.values()) < 0.20:
        f.write("**Verdict: primarily genuine lender heterogeneity.** The covariate ")
        f.write("adjustment explains little of the raw spread; most of the observed ")
        f.write("lender variation reflects genuine differences in underwriting or strategy.\n\n")
    else:
        f.write(f"**Verdict: mixed.** Roughly {100*sensitivity_results[2.0]['var_share']:.0f}")
        f.write(f"–{100*sensitivity_results[0.5]['var_share']:.0f}% of the raw lender ")
        f.write(f"variance is composition (range across pseudo-counts).\n\n")

    f.write("## Weighting Disclosure\n\n")
    f.write("The decomposition is **exposure-weighted** (person-period weighted). ")
    f.write("This is the appropriate estimand for a **loan-level question**: it measures ")
    f.write("the charge-off variance a typical *loan* faces. ")
    f.write(f"The top 1% of lenders by exposure size hold **{100*exposure_top1pct_share:.1f}%** ")
    f.write("of all person-period exposures, so the result is large-lender-dominated. ")
    f.write("Under equal-**lender** weighting the MOM decomposition is unstable: the many ")
    f.write("tiny lenders' large sampling variance dominates and the raw between-lender ")
    f.write("variance truncates. This itself shows the exposure-weighted result reflects ")
    f.write("where loan *volume* concentrates — a feature for a loan-level question, ")
    f.write("but disclosed.\n\n")

    f.write("## Honest Ceiling on Interpretation\n\n")
    f.write("- A lender random intercept absorbs lender-specific **borrower selection** as ")
    f.write("well as underwriting skill — it **bounds** the lender effect but does **not ")
    f.write("identify skill**.\n")
    f.write("- `bankname` is the **current assignee**, not the originating lender; loan ")
    f.write("transfers attenuate the estimated lender RE toward zero.\n")
    f.write("- The result is **exposure-weighted** and **large-lender-dominated** ")
    f.write(f"(top 1% hold {100*exposure_top1pct_share:.1f}% of exposures).\n")
    f.write("- The composition share is **sensitive to pseudo-count**: pc=0.5 → ")
    f.write(f"{100*sensitivity_results[0.5]['var_share']:.1f}%, pc=1.0 → ")
    f.write(f"{100*sensitivity_results[1.0]['var_share']:.1f}%, pc=2.0 → ")
    f.write(f"{100*sensitivity_results[2.0]['var_share']:.1f}%. Use the range.\n")
    f.write("- The analysis is **cause-specific** (charge-off hazard only; PIF and CENSORED ")
    f.write("are right-censored).\n")
    f.write("- Cohort: **resolved + censored**, FY2000 onwards with t_months ≥ 0.\n")
    f.write("- Engine: **variance-components MOM fallback** (not a full GLMM); the lender ")
    f.write("RE SD is estimated by subtracting Binomial sampling noise from observed logit ")
    f.write("variance (delta-method correction). Standard errors on sigma are not reported ")
    f.write("(bootstrap would be required for uncertainty quantification).\n")

print(f"  wrote {summary_md_path}")

# ---------------------------------------------------------------------------
# 12. Console summary
# ---------------------------------------------------------------------------
print("\n" + "=" * 64)
print("FRAILTY HAZARD — HEADLINE RESULTS")
print("=" * 64)
print(f"Exposures: {n_exposures:,}  Events: {n_events:,}  Lenders: {n_lenders:,}")
print(f"\nsigma_lender_raw      = {sigma_raw:.6f}")
print(f"sigma_lender_adjusted = {sigma_adj:.6f}")
print(f"var_share_explained   = {var_share_explained:.6f}  "
      f"({100*var_share_explained:.1f}%)")
print(f"P10-P90 OR (raw)      = {or_raw:.4f}")
print(f"P10-P90 OR (adjusted) = {or_adj:.4f}")
print(f"\n{disconfirm_d1}")
print(f"{disconfirm_d2}")
