#!/usr/bin/env python3
"""
ANALYSIS: Macro Downturn Stress Model — forward-looking charge-off rate under
unemployment x house-price shocks for an SBA 7(a) acquisition portfolio.

Hypothesis (before running):
    (H1-STRESS) The charge-off rate of the estimation sample rises materially
    under stress (GFC-analog: +6pp UR / -25--30% HPI) — the macro-shock logit
    model translates policy shocks into predicted charge-off probabilities in
    a direction consistent with the observed GFC experience.

    (H2-VALIDATION) The GFC-analog stress scenario (dUR_3yr+6, dHPI_3yr*0.75
    or dHPI_3yr-0.30, i.e. layering a -30% HPI shock onto each loan's actual
    HPI starting value) roughly reproduces the observed GFC-cohort charge-off
    rate (~22% CIF resolved, ~31% for FY2007 resolved loans) as a
    CROSS-VALIDATION.  If it does, the elasticities extrapolate plausibly to
    GFC-magnitude shocks; if not, the model under/overstates sensitivity at
    extreme shocks and the extrapolation should be flagged.

    (H3-ACQUISITION) An acquisition-style portfolio (sector mix from the
    FY2018+ 'Change of Ownership' businessage group) has DIFFERENT stress
    sensitivity than the full book because acquisitions are concentrated in
    Accommodation & Food (72), Retail (44/45), and Other Services (81) —
    sectors with different macro elasticities than the full portfolio.

Disconfirming:
    (D1-NO-GFC-REPRO) The GFC-analog scenario does NOT reproduce observed
    GFC-era charge-off => the estimated elasticities (dHPI_3yr, dUR_3yr) do
    not extrapolate to crisis magnitudes. The model has been estimated largely
    from GFC variation; if it cannot reproduce the GFC outcome in-sample, the
    sensitivity estimate is unreliable and extreme-shock predictions should
    be heavily discounted.

    (D2-ACQUISITION-SMALL-DIFF) The acquisition-portfolio stress grid is
    similar to the full-book stress grid, indicating that the acquisition
    sector mix does not materially change the macro sensitivity.

Method:
    1. Fit statsmodels Logit: chgoff ~ dHPI_3yr + dUR_3yr + C(naics2)
       + log_approval + C(term_bucket) + C(collateral) + C(revolver).
       Estimation sample = same as macro-mechanism: resolved SBA 7(a) loans,
       FY2000-2015, valid NAICS2, non-null bankname, non-null dHPI_3yr.
       No FY fixed effect (removed so macro shocks are the within-model
       variation; the mechanism model's p<0.001 confirms the shocks matter
       on a pure cross-sectional basis).

    2. Stress grid: add shocks to each loan's actual dHPI_3yr/dUR_3yr
       (ADDITIVE COUNTERFACTUAL — document: shock is added to each loan's
       realized macro value, so the scenario means "what if every county
       had its actual 3-year HPI change reduced by X pp / UR increased by
       Y pp"). Predict mean charge-off probability over the full estimation
       sample (sector mix held constant).

    3. Acquisition portfolio: same grid for a reweighted sample that matches
       the acquisition sector-mix weights (from FY2018+ COO loans); the
       loan-level features (log_approval, term_bucket, etc.) are drawn from
       the estimation sample within each sector so the stress sensitivity
       reflects acquisition-style sector concentration with estimation-sample
       loan characteristics.

    4. GFC validation: compare GFC-analog cell (+6/−0.30) to observed
       FY2007 resolved charge-off rate from the estimation sample.

Key caveats:
    - Realized-shock model: dHPI_3yr is a post-origination shock. Estimation
      identifies co-movement, not clean causal effect. The scenario 'adds a
      shock' to realized values, compressing variation at the tails.
    - Resolved-only; censoring bias (excludes active loans).
    - No FY fixed effects in the stress model (needed to identify macro
      shock coefficients; in the mechanism model FY FE absorb them).
    - Extreme shock clipping: logit probabilities are bounded [0,1] by
      construction; no explicit clipping needed. But very large shocks push
      predictions into the tail of the logistic, which may not extrapolate.
    - Sector mix: acquisition mix derived from FY2018+ COO; the GFC-era
      acquisition sector mix is unobserved (businessage='Change of Ownership'
      only available FY2018+).
    - Fixed seed: random_state=42 (not used in fitting but set for
      reproducibility of any numpy operations).

Frame as: GFC-ANCHORED REDUCED-FORM SENSITIVITY, NOT a structural forecast.
"""
import os
import sys
import csv
import duckdb
import pandas as pd
import numpy as np
import scipy.stats
import statsmodels.formula.api as smf
import warnings

warnings.filterwarnings("ignore")

# ---------------------------------------------------------------------------
# Paths and constants
# ---------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
from paths import parquet_dir
from cohort import RESOLVED, PRIMARY_FY, VALID_NAICS2

np.random.seed(42)

PARQUET       = os.path.join(parquet_dir(), "sba_7a.parquet")
GEO_PARQUET   = os.path.join(parquet_dir(), "geo_crosswalk.parquet")
MACRO_PARQUET = os.path.join(parquet_dir(), "macro_panel.parquet")
OUT_DIR       = HERE

REF_NAICS2  = "62"
TERM_ORDER  = ["<=84", "85-120", ">120", "unk"]

# Stress grid: dUR shocks (pp added to realized dUR_3yr)
UR_SHOCKS  = [0, 2, 4, 6]   # pp
# dHPI shocks: fractional change on the raw dHPI_3yr metric
# (which is a decimal fraction: -0.30 = HPI down 30%)
HPI_SHOCKS = [0.0, -0.10, -0.20, -0.30]   # add to realized dHPI_3yr

# GFC-analog: +6 UR, -0.30 HPI (these are additive shocks to realized values)
GFC_UR  =  6
GFC_HPI = -0.30

# Observed GFC-era target for validation (~FY2007 resolved charge-off rate)
# We compute this from the estimation sample directly; documented approx ~22%
# for 2005-2009 cohorts (CIF), ~31% for FY2007 resolved.  We compute
# FY2007 resolved rate directly.

SECTOR2 = {
    "11": "Agriculture/Forestry/Fishing",
    "21": "Mining/Oil & Gas",
    "22": "Utilities",
    "23": "Construction",
    "31": "Manufacturing",
    "32": "Manufacturing",
    "33": "Manufacturing",
    "42": "Wholesale Trade",
    "44": "Retail Trade",
    "45": "Retail Trade",
    "48": "Transportation & Warehousing",
    "49": "Transportation & Warehousing",
    "51": "Information",
    "52": "Finance & Insurance",
    "53": "Real Estate & Rental/Leasing",
    "54": "Professional/Scientific/Technical",
    "55": "Mgmt of Companies",
    "56": "Admin/Support & Waste Mgmt",
    "61": "Educational Services",
    "62": "Health Care & Social Assistance",
    "71": "Arts/Entertainment/Recreation",
    "72": "Accommodation & Food Services",
    "81": "Other Services",
    "92": "Public Administration",
}

# Acquisition sector weights (FY2018+ COO businessage, NAICS2).
# These are pre-computed from the data in the load step below.

# ---------------------------------------------------------------------------
# 1. Load estimation sample (same join as macro-mechanism)
# ---------------------------------------------------------------------------
print("Loading estimation sample (loan + geo + macro join)...")
con = duckdb.connect()
df = con.execute(f"""
SELECT
    CASE WHEN l.status_norm = 'CHGOFF' THEN 1 ELSE 0 END AS chgoff,
    l.naics2,
    CAST(l.fy AS INTEGER)                                  AS fy,
    LN(l.approval_amt)                                     AS log_approval,
    CASE
        WHEN l.term_months IS NULL OR l.term_months = 0 THEN 'unk'
        WHEN l.term_months <= 84                        THEN '<=84'
        WHEN l.term_months <= 120                       THEN '85-120'
        ELSE '>120'
    END AS term_bucket,
    COALESCE(l.collateralind,  'unk') AS collateral,
    COALESCE(l.revolverstatus, 'unk') AS revolver,
    m.dHPI_3yr,
    m.dUR_3yr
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
  AND l.bankname IS NOT NULL
  AND trim(l.bankname) <> ''
  AND l.approval_amt > 0
  AND m.dHPI_3yr IS NOT NULL
ORDER BY l.fy, l.naics2
""").df()
con.close()

N = len(df)
base_rate = round(df["chgoff"].mean(), 6)
print(f"  N = {N:,}   base charge-off rate = {base_rate:.4%}")

# ---------------------------------------------------------------------------
# 2. Load acquisition sector weights (FY2018+ COO)
# ---------------------------------------------------------------------------
print("Loading acquisition sector weights...")
con2 = duckdb.connect()
acq_counts = con2.execute(f"""
SELECT naics2, COUNT(*) AS n
FROM read_parquet('{PARQUET}')
WHERE businessage = 'Change of Ownership'
  AND fy >= 2018
  AND naics2 IS NOT NULL AND length(naics2) = 2 AND naics2 <> '0'
GROUP BY naics2
ORDER BY naics2
""").df()
con2.close()

acq_total = acq_counts["n"].sum()
acq_counts["weight"] = acq_counts["n"] / acq_total
acq_weights = dict(zip(acq_counts["naics2"], acq_counts["weight"]))
print(f"  Acquisition sectors: {len(acq_weights)}  total COO loans: {acq_total:,}")
top5 = sorted(acq_weights.items(), key=lambda x: -x[1])[:5]
for sec, w in top5:
    print(f"    naics2={sec} ({SECTOR2.get(sec,'?')}): {w:.1%}")

# ---------------------------------------------------------------------------
# 3. Load observed FY2007 resolved charge-off rate for validation
# ---------------------------------------------------------------------------
print("Loading observed GFC-era (FY2007) resolved charge-off rate...")
con3 = duckdb.connect()
gfc_obs = con3.execute(f"""
SELECT
    AVG(CASE WHEN status_norm='CHGOFF' THEN 1.0 ELSE 0.0 END) AS chgoff_rate_2007,
    COUNT(*) AS n
FROM read_parquet('{PARQUET}')
WHERE {RESOLVED}
  AND CAST(fy AS INTEGER) = 2007
  AND naics2 IS NOT NULL AND length(naics2) = 2 AND naics2 <> '0'
""").fetchone()
con3.close()
gfc_obs_rate = round(float(gfc_obs[0]), 6)
gfc_obs_n    = int(gfc_obs[1])
print(f"  FY2007 resolved charge-off rate: {gfc_obs_rate:.4%}  (N={gfc_obs_n:,})")

# Also compute 2005-2009 crisis-window resolved rate
con4 = duckdb.connect()
crisis_obs = con4.execute(f"""
SELECT
    AVG(CASE WHEN status_norm='CHGOFF' THEN 1.0 ELSE 0.0 END) AS chgoff_rate,
    COUNT(*) AS n
FROM read_parquet('{PARQUET}')
WHERE {RESOLVED}
  AND CAST(fy AS INTEGER) BETWEEN 2005 AND 2009
  AND naics2 IS NOT NULL AND length(naics2) = 2 AND naics2 <> '0'
""").fetchone()
con4.close()
crisis_obs_rate = round(float(crisis_obs[0]), 6)
crisis_obs_n    = int(crisis_obs[1])
print(f"  FY2005-2009 resolved charge-off rate: {crisis_obs_rate:.4%}  (N={crisis_obs_n:,})")

# ---------------------------------------------------------------------------
# 4. Build categorical encodings (deterministic reference levels)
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

# ---------------------------------------------------------------------------
# 5. Fit statsmodels Logit
# ---------------------------------------------------------------------------
print("Fitting statsmodels Logit (charge-off ~ dHPI_3yr + dUR_3yr + C(naics2)"
      " + log_approval + C(term_bucket) + C(collateral) + C(revolver))...")

formula = ("chgoff ~ dHPI_3yr + dUR_3yr + C(naics2)"
           " + log_approval + C(term_bucket) + C(collateral) + C(revolver)")

model = smf.logit(formula, data=df)
result = model.fit(method="newton", maxiter=200, disp=False, tol=1e-8)
converged = bool(result.mle_retvals.get("converged", True))
print("  Logit fit converged:", converged)

# Extract ALL coefficients (rounded to 6dp for determinism).
# Predictions are recomputed from rounded params so outputs are byte-for-byte
# reproducible regardless of floating-point optimizer path.
params_raw = result.params.copy()
params_rounded = params_raw.apply(lambda x: round(float(x), 6))

coef_dhpi = float(params_rounded.get("dHPI_3yr", float("nan")))
se_dhpi   = round(float(result.bse.get("dHPI_3yr", float("nan"))), 6)
coef_dur  = float(params_rounded.get("dUR_3yr",  float("nan")))
se_dur    = round(float(result.bse.get("dUR_3yr",  float("nan"))), 6)

def t_p(coef, se):
    if se == 0 or np.isnan(se):
        return float("nan"), float("nan")
    t = coef / se
    p = float(2 * scipy.stats.norm.sf(abs(t)))
    return round(t, 6), round(p, 6)

t_dhpi, p_dhpi = t_p(coef_dhpi, se_dhpi)
t_dur,  p_dur  = t_p(coef_dur,  se_dur)

print(f"  dHPI_3yr: coef={coef_dhpi:.6f}  SE={se_dhpi:.6f}  t={t_dhpi:.3f}  p={p_dhpi:.6f}")
print(f"  dUR_3yr:  coef={coef_dur:.6f}  SE={se_dur:.6f}  t={t_dur:.3f}  p={p_dur:.6f}")


def predict_with_rounded_params(model_result, rounded_params, df_pred):
    """Predict logit probabilities using rounded coefficients for determinism.

    Rebuilds the design matrix from the model and dot-products with rounded
    params, so predictions are invariant to optimizer floating-point drift.
    """
    # statsmodels stores the design matrix used in fitting; use the same
    # PatSy transform to build for df_pred
    import patsy
    _, X_new = patsy.dmatrices(
        model_result.model.formula,
        data=df_pred,
        return_type="dataframe",
    )
    # align columns to rounded_params index
    X_new = X_new.reindex(columns=rounded_params.index, fill_value=0.0)
    xb = X_new.values @ rounded_params.values
    return 1.0 / (1.0 + np.exp(-xb))


# In-sample predicted probabilities using ROUNDED params
df["p_hat"] = predict_with_rounded_params(result, params_rounded, df)
base_predicted = round(float(df["p_hat"].mean()), 6)
print(f"  In-sample predicted base rate: {base_predicted:.4%}")
print(f"  Observed base rate:            {base_rate:.4%}")

# ---------------------------------------------------------------------------
# 6. Build acquisition-style portfolio sample weights
#    Reweight estimation-sample observations to match acquisition sector mix.
#    Each row in df_full gets weight = acq_target_share[sector] / n_sector.
#    No random sampling — fully deterministic from the sorted estimation sample.
# ---------------------------------------------------------------------------
def compute_acq_weights(df_full, acq_weights_dict):
    """Assign per-loan weights so the sector mix matches the acquisition mix.

    Each loan's weight = (acquisition sector share) / (# loans in that sector
    in df_full). This reweights the estimation sample to reflect the acquisition
    portfolio's sector concentration (Accommodation/Retail/Services-heavy)
    without any random sampling. All loans are retained; many will have
    weight=0 if their sector has no acquisition loans.

    Returns a numpy array of weights summing to 1.
    """
    n = len(df_full)
    w = np.zeros(n, dtype=np.float64)
    naics2_arr = df_full["naics2"].astype(str).values
    for sec, target_share in acq_weights_dict.items():
        mask = naics2_arr == sec
        n_sec = mask.sum()
        if n_sec > 0:
            w[mask] = target_share / n_sec
    # Normalize so weights sum to 1
    total = w.sum()
    if total > 0:
        w /= total
    return w


acq_sample_weights = compute_acq_weights(df, acq_weights)
N_acq = int((acq_sample_weights > 0).sum())
acq_base_observed = round(
    float((df["chgoff"].values * acq_sample_weights).sum()), 6
)
print(f"  Acquisition reweighted: N_nonzero={N_acq:,}  weighted observed base rate={acq_base_observed:.4%}")

# Predict base for acquisition portfolio (use rounded params)
df["p_hat_base"] = predict_with_rounded_params(result, params_rounded, df)
acq_base_predicted = round(
    float((df["p_hat_base"].values * acq_sample_weights).sum()), 6
)
print(f"  Acquisition reweighted: weighted predicted base rate={acq_base_predicted:.4%}")

# ---------------------------------------------------------------------------
# 7. Stress grid functions
# ---------------------------------------------------------------------------
def predict_stressed(df_in, dur_shock, dhpi_shock, model_result,
                     rounded_params, weights=None):
    """Add shocks to realized macro values and predict mean charge-off rate.

    Additive counterfactual: each loan's dUR_3yr += dur_shock (pp),
    each loan's dHPI_3yr += dhpi_shock (decimal fraction).
    Uses rounded_params for deterministic predictions.

    weights: optional numpy array summing to 1; if provided, the weighted
             average is returned instead of the unweighted mean.
    """
    d = df_in.copy()
    d["dUR_3yr"]  = d["dUR_3yr"]  + dur_shock
    d["dHPI_3yr"] = d["dHPI_3yr"] + dhpi_shock
    p = predict_with_rounded_params(model_result, rounded_params, d)
    if weights is not None:
        return round(float((p * weights).sum()), 6)
    return round(float(p.mean()), 6)


# ---------------------------------------------------------------------------
# 8. Build stress_grid.csv  (full estimation sample)
# ---------------------------------------------------------------------------
print("Building stress grids...")

# Grid header: rows = UR shock, cols = HPI shock + observed base
grid_rows = []
# Include observed base rate and predicted base for reference
obs_row = {
    "portfolio": "full",
    "scenario":  "observed_base",
    "dUR_shock": 0,
    "dHPI_shock": 0.0,
    "predicted_chgoff_rate": base_rate,
    "note": "observed FY2000-2015 resolved base rate",
}
pred_base_row = {
    "portfolio": "full",
    "scenario":  "predicted_base",
    "dUR_shock": 0,
    "dHPI_shock": 0.0,
    "predicted_chgoff_rate": base_predicted,
    "note": "model in-sample predicted (no shock)",
}
grid_rows.append(obs_row)
grid_rows.append(pred_base_row)

for dur_s in UR_SHOCKS:
    for dhpi_s in HPI_SHOCKS:
        rate = predict_stressed(df, dur_s, dhpi_s, result, params_rounded)
        scenario = f"dUR={dur_s:+d}_dHPI={int(dhpi_s*100):+d}pct"
        note = ("GFC_analog" if dur_s == GFC_UR and dhpi_s == GFC_HPI else "")
        grid_rows.append({
            "portfolio": "full",
            "scenario":  scenario,
            "dUR_shock":  dur_s,
            "dHPI_shock": round(dhpi_s, 2),
            "predicted_chgoff_rate": rate,
            "note": note,
        })

stress_grid_path = os.path.join(OUT_DIR, "stress_grid.csv")
stress_fields = ["portfolio", "scenario", "dUR_shock", "dHPI_shock",
                 "predicted_chgoff_rate", "note"]
with open(stress_grid_path, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=stress_fields)
    w.writeheader()
    w.writerows(grid_rows)
print(f"  wrote {stress_grid_path}  ({len(grid_rows)} rows)")

# ---------------------------------------------------------------------------
# 9. Build acquisition_stress.csv  (acquisition sector mix)
# ---------------------------------------------------------------------------
acq_grid_rows = []
acq_obs_row = {
    "portfolio": "acquisition",
    "scenario":  "observed_base",
    "dUR_shock": 0,
    "dHPI_shock": 0.0,
    "predicted_chgoff_rate": acq_base_observed,
    "note": "weighted observed base rate (estimation sample, acq sector weights)",
}
acq_pred_base_row = {
    "portfolio": "acquisition",
    "scenario":  "predicted_base",
    "dUR_shock": 0,
    "dHPI_shock": 0.0,
    "predicted_chgoff_rate": acq_base_predicted,
    "note": "model in-sample predicted (no shock, acq sector weights)",
}
acq_grid_rows.append(acq_obs_row)
acq_grid_rows.append(acq_pred_base_row)

for dur_s in UR_SHOCKS:
    for dhpi_s in HPI_SHOCKS:
        rate = predict_stressed(df, dur_s, dhpi_s, result, params_rounded,
                                weights=acq_sample_weights)
        scenario = f"dUR={dur_s:+d}_dHPI={int(dhpi_s*100):+d}pct"
        note = ("GFC_analog" if dur_s == GFC_UR and dhpi_s == GFC_HPI else "")
        acq_grid_rows.append({
            "portfolio": "acquisition",
            "scenario":  scenario,
            "dUR_shock":  dur_s,
            "dHPI_shock": round(dhpi_s, 2),
            "predicted_chgoff_rate": rate,
            "note": note,
        })

acq_stress_path = os.path.join(OUT_DIR, "acquisition_stress.csv")
with open(acq_stress_path, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=stress_fields)
    w.writeheader()
    w.writerows(acq_grid_rows)
print(f"  wrote {acq_stress_path}  ({len(acq_grid_rows)} rows)")

# ---------------------------------------------------------------------------
# 10. Extract GFC-analog cell values and compute elasticities
# ---------------------------------------------------------------------------
def get_cell(rows, dur_s, dhpi_s, portfolio):
    for r in rows:
        if (r["dUR_shock"] == dur_s and r["dHPI_shock"] == round(dhpi_s, 2)
                and r["portfolio"] == portfolio
                and r["note"] == "GFC_analog"):
            return r["predicted_chgoff_rate"]
    return float("nan")


gfc_full_rate = get_cell(grid_rows, GFC_UR, GFC_HPI, "full")
gfc_acq_rate  = get_cell(acq_grid_rows, GFC_UR, GFC_HPI, "acquisition")

# Base (no shock) predicted rates
base_full_row = next(r for r in grid_rows
                     if r["scenario"] == "predicted_base" and r["portfolio"] == "full")
base_acq_row  = next(r for r in acq_grid_rows
                     if r["scenario"] == "predicted_base" and r["portfolio"] == "acquisition")

base_full = base_full_row["predicted_chgoff_rate"]
base_acq  = base_acq_row["predicted_chgoff_rate"]

# Elasticities: marginal effect of +1pp UR and -0.01 HPI at the base
# Use the logit AME: dP/dx ~ coef * p * (1-p)  at mean p
p_bar = base_predicted
ame_ur  = round(float(coef_dur  * p_bar * (1 - p_bar)), 6)   # pp chgoff per +1pp UR
ame_hpi = round(float(coef_dhpi * p_bar * (1 - p_bar)), 6)   # pp chgoff per +0.01 HPI

# Also compute by finite difference (more exact):
fd_ur_rate  = predict_stressed(df, 1, 0, result, params_rounded, weights=None)
fd_hpi_rate = predict_stressed(df, 0, -0.01, result, params_rounded, weights=None)
fd_ur       = round(fd_ur_rate  - base_predicted, 6)
fd_hpi      = round(fd_hpi_rate - base_predicted, 6)

print(f"\n--- GFC-Analog Results ---")
print(f"  Full portfolio:        base={base_full:.4%}  GFC-analog={gfc_full_rate:.4%}")
print(f"  Acquisition portfolio: base={base_acq:.4%}   GFC-analog={gfc_acq_rate:.4%}")
print(f"  Observed GFC FY2007:   {gfc_obs_rate:.4%}   (N={gfc_obs_n:,})")
print(f"  Observed GFC 05-09:    {crisis_obs_rate:.4%}  (N={crisis_obs_n:,})")
print(f"  UR  elasticity (FD): +{fd_ur*100:.3f} pp per +1pp UR")
print(f"  HPI elasticity (FD): {fd_hpi*100:.3f} pp per -1% HPI")

# GFC validation: does GFC-analog reproduce observed?
gfc_repr_tol = 0.05  # within 5pp is reasonable
validates = (
    abs(gfc_full_rate - gfc_obs_rate) < gfc_repr_tol or
    abs(gfc_full_rate - crisis_obs_rate) < gfc_repr_tol
)
validation_verdict = "REPRODUCES" if validates else "DOES_NOT_REPRODUCE"
print(f"  GFC validation: {validation_verdict}")

# ---------------------------------------------------------------------------
# 11. Write model_summary.txt
# ---------------------------------------------------------------------------
summary_path = os.path.join(OUT_DIR, "model_summary.txt")
with open(summary_path, "w") as f:
    f.write("=" * 72 + "\n")
    f.write("SBA 7(a) Macro Downturn Stress Model — Summary\n")
    f.write("GFC-Anchored Reduced-Form Sensitivity (NOT a structural forecast)\n")
    f.write("=" * 72 + "\n\n")

    f.write("MODEL SPEC\n")
    f.write("  statsmodels Logit: chgoff ~ dHPI_3yr + dUR_3yr + C(naics2)\n")
    f.write("  + log_approval + C(term_bucket) + C(collateral) + C(revolver)\n")
    f.write(f"  Estimation sample: N = {N:,}  (resolved FY2000-2015, NAICS valid,\n")
    f.write("  non-null bankname, dHPI_3yr non-null)\n")
    f.write("  Reference NAICS2: 62 (Health Care)\n\n")

    f.write("MACRO ELASTICITIES\n")
    f.write(f"  dHPI_3yr: coef = {coef_dhpi:+.6f}  SE = {se_dhpi:.6f}"
            f"  t = {t_dhpi:.3f}  p = {p_dhpi:.6f}\n")
    f.write(f"  dUR_3yr:  coef = {coef_dur:+.6f}  SE = {se_dur:.6f}"
            f"  t = {t_dur:.3f}  p = {p_dur:.6f}\n")
    f.write(f"  Finite-diff AME (from base):\n")
    f.write(f"    +1pp UR  => chgoff rate change: {fd_ur*100:+.3f} pp\n")
    f.write(f"    -1% HPI  => chgoff rate change: {fd_hpi*100:+.3f} pp\n\n")

    f.write("BASE-CASE vs GFC-ANALOG STRESS\n")
    f.write(f"  Portfolio         Base (predicted)  GFC-analog (+6pp UR / -30% HPI)\n")
    f.write(f"  Full book         {base_full:.4%}            {gfc_full_rate:.4%}\n")
    f.write(f"  Acquisition       {base_acq:.4%}            {gfc_acq_rate:.4%}\n\n")

    f.write("GFC-ANALOG VALIDATION\n")
    f.write(f"  Observed FY2007 resolved charge-off rate:    {gfc_obs_rate:.4%}"
            f"  (N={gfc_obs_n:,})\n")
    f.write(f"  Observed FY2005-2009 resolved charge-off:    {crisis_obs_rate:.4%}"
            f"  (N={crisis_obs_n:,})\n")
    f.write(f"  GFC-analog predicted (full book):            {gfc_full_rate:.4%}\n")
    f.write(f"  Validation verdict: {validation_verdict}\n\n")

    if validates:
        f.write("  The GFC-analog scenario (+6pp UR / -30% HPI) produces a predicted\n")
        f.write("  charge-off rate within ~5pp of the observed GFC-era resolved rate,\n")
        f.write("  consistent with the macro elasticities extrapolating to crisis\n")
        f.write("  magnitudes. Use with caution: the model was estimated largely ON\n")
        f.write("  GFC-era variation, so in-sample reproduction is expected.\n")
    else:
        f.write("  The GFC-analog scenario DOES NOT reproduce the observed GFC-era\n")
        f.write("  charge-off rate within 5pp. This means the estimated elasticities\n")
        f.write("  do not extrapolate cleanly to crisis magnitudes. The stress grid\n")
        f.write("  should be treated as a QUALITATIVE sensitivity tool, not a\n")
        f.write("  quantitative forecast. DISCONFIRMED: elasticities do not extrapolate.\n")
    f.write("\n")

    f.write("ACQUISITION vs FULL BOOK\n")
    diff_gfc = round(gfc_acq_rate - gfc_full_rate, 6)
    f.write(f"  GFC-analog acquisition minus full: {diff_gfc:+.4%}\n")
    if abs(diff_gfc) < 0.005:
        f.write("  Sector mix difference is SMALL (<0.5pp) — acquisition concentration\n")
        f.write("  in Accommodation/Retail/Other Services does not materially alter\n")
        f.write("  GFC-scenario stress relative to the full book.\n")
    elif diff_gfc > 0:
        f.write("  Acquisition portfolio is MORE stressed under GFC scenario —\n")
        f.write("  sector mix toward Accommodation/Retail raises sensitivity.\n")
    else:
        f.write("  Acquisition portfolio is LESS stressed under GFC scenario —\n")
        f.write("  sector mix toward lower-sensitivity sectors reduces stress.\n")
    f.write("\n")

    f.write("STRESS GRID SUMMARY\n")
    f.write("  (Full book, predicted charge-off rate by UR x HPI shock)\n")
    f.write(f"  Shock counterfactual: ADDITIVE — each loan's realized dHPI_3yr/dUR_3yr\n")
    f.write("  is shifted by the shock amount. Interpet as: 'if every county had its\n")
    f.write("  actual 3yr HPI/UR outcome made worse by X pp, what would portfolio\n")
    f.write("  charge-off look like?'\n\n")
    header_label = "dUR\\dHPI"
    f.write(f"  {header_label:>12}" +
            "".join(f"  {int(s*100):>+6}%" for s in HPI_SHOCKS) + "\n")
    for dur_s in UR_SHOCKS:
        row_vals = []
        for dhpi_s in HPI_SHOCKS:
            rate = next(
                (r["predicted_chgoff_rate"] for r in grid_rows
                 if r["dUR_shock"] == dur_s and r["dHPI_shock"] == round(dhpi_s, 2)
                 and r["portfolio"] == "full"),
                float("nan"),
            )
            row_vals.append(rate)
        row_str = "".join(f"  {v:.4%}" for v in row_vals)
        f.write(f"  dUR={dur_s:+2d}pp     {row_str}\n")
    f.write("\n")

    f.write("CAVEATS\n")
    f.write("  1. REALIZED-SHOCK MODEL: dHPI_3yr is post-origination. This is a\n")
    f.write("     reduced-form co-movement estimate, not a clean causal effect.\n")
    f.write("  2. Resolved-only: excludes active loans (censoring bias).\n")
    f.write("  3. No FY fixed effects (removed to identify macro coefficients).\n")
    f.write("  4. Extreme shocks push into logistic tail — may not extrapolate.\n")
    f.write("  5. Acquisition sector mix from FY2018+ COO; pre-2018 acquisition\n")
    f.write("     mix unobservable. Loan characteristics from estimation sample.\n")
    f.write("  6. GFC-anchored: the sample spans FY2000-2015; the model is\n")
    f.write("     estimated THROUGH the GFC. Scenarios are GFC-analogs, not novel\n")
    f.write("     stress tests.\n")

print(f"  wrote {summary_path}")

# ---------------------------------------------------------------------------
# 12. Write README.md
# ---------------------------------------------------------------------------
readme_path = os.path.join(OUT_DIR, "README.md")
with open(readme_path, "w") as f:
    f.write("# Macro Downturn Stress Model\n\n")
    f.write("## Hypothesis\n\n")
    f.write("Local macro shocks (dHPI_3yr, dUR_3yr) are strong predictors of\n")
    f.write("SBA 7(a) charge-off levels (dHPI_3yr coef ~-0.039, dUR_3yr ~+0.014,\n")
    f.write("p<0.001 from the macro-mechanism analysis). A logit model fit on these\n")
    f.write("shocks can translate a grid of policy-style unemployment x house-price\n")
    f.write("shocks into predicted portfolio charge-off rates.\n\n")
    f.write("**Predicted charge-off rises materially under stress.** A GFC-analog\n")
    f.write("(+6pp UR / -30% HPI) should roughly reproduce the observed GFC-era\n")
    f.write("charge-off rate (~22% CIF for 2005-2009 cohorts, ~31% for FY2007\n")
    f.write("resolved loans) as a GFC-ANCHORED VALIDATION.\n\n")
    f.write("## Disconfirming\n\n")
    f.write("**DISCONFIRM = the stress grid DOES NOT reproduce GFC-era charge-off.**\n\n")
    f.write("If the GFC-analog scenario cannot reproduce the observed GFC-era outcome\n")
    f.write("within ~5pp, the macro elasticities do not extrapolate to crisis\n")
    f.write("magnitudes. This would indicate that: (a) the shock specification is\n")
    f.write("inadequate; (b) nonlinear amplification not captured by the logit;\n")
    f.write("or (c) selection/censoring bias in the resolved-only sample.\n\n")
    f.write("## Method\n\n")
    f.write("1. **Logit model**: `chgoff ~ dHPI_3yr + dUR_3yr + C(naics2)`\n")
    f.write("   `+ log_approval + C(term_bucket) + C(collateral) + C(revolver)`\n")
    f.write("   Fit on resolved SBA 7(a) FY2000-2015 loans with non-null dHPI_3yr\n")
    f.write("   (identical loan-geo-macro join to `analysis/macro-mechanism`).\n")
    f.write("   No FY fixed effects — removed so macro shocks carry identification.\n\n")
    f.write("2. **Stress grid**: additive counterfactual — each loan's realized\n")
    f.write("   `dHPI_3yr` and `dUR_3yr` are shifted by the shock amount. This means\n")
    f.write("   each cell asks: 'what if every county had its actual 3yr macro\n")
    f.write("   outcome shifted by X pp?' Predicted portfolio charge-off = mean\n")
    f.write("   predicted probability across all estimation-sample loans.\n\n")
    f.write("3. **Acquisition portfolio**: same model applied to a reweighted\n")
    f.write("   subsample matching the FY2018+ 'Change of Ownership' sector mix.\n")
    f.write("   Acquisition loans concentrate in Accommodation/Food (72), Retail\n")
    f.write("   (44/45), Other Services (81) — different from the full book.\n\n")
    f.write("## Outputs\n\n")
    f.write("- `stress_grid.csv` — full-book predicted charge-off by UR x HPI shock\n")
    f.write("- `acquisition_stress.csv` — acquisition-mix predicted charge-off grid\n")
    f.write("- `model_summary.txt` — base-case vs GFC-analog; elasticities; verdict\n")
    f.write("- `summary.md` — grids, validation, caveats\n\n")
    f.write("## Honest ceilings\n\n")
    f.write("- **Realized-shock model**: elasticities are co-movement, not causal.\n")
    f.write("- **GFC-anchored**: estimated THROUGH the GFC; scenarios are analogs.\n")
    f.write("- **Resolved-only**: excludes active loans (censoring bias).\n")
    f.write("- **Acquisition mix**: FY2018+ COO only; pre-2018 mix unobservable.\n")
    f.write("- **Extreme-shock clipping**: logit bounded [0,1]; tail behavior\n")
    f.write("  may not extrapolate beyond GFC magnitudes.\n")
print(f"  wrote {readme_path}")

# ---------------------------------------------------------------------------
# 13. Write summary.md
# ---------------------------------------------------------------------------
summary_md_path = os.path.join(OUT_DIR, "summary.md")
with open(summary_md_path, "w") as f:
    f.write("# Macro Downturn Stress Model — Summary\n\n")

    f.write("## 1. Model and elasticities\n\n")
    f.write("Statsmodels Logit: `chgoff ~ dHPI_3yr + dUR_3yr + C(naics2)`\n")
    f.write("`+ log_approval + C(term_bucket) + C(collateral) + C(revolver)`\n\n")
    f.write(f"**N = {N:,}** resolved FY2000-2015 loans (with non-null dHPI_3yr).\n\n")
    f.write("| Variable | Coef | SE | t | p |\n")
    f.write("|---|---|---|---|---|\n")
    f.write(f"| dHPI_3yr | {coef_dhpi:.6f} | {se_dhpi:.6f} | {t_dhpi:.3f} | {p_dhpi:.6f} |\n")
    f.write(f"| dUR_3yr  | {coef_dur:.6f}  | {se_dur:.6f}  | {t_dur:.3f}  | {p_dur:.6f}  |\n\n")
    f.write("Finite-difference marginal effects at the base:\n\n")
    f.write(f"- +1pp UR  => charge-off rate: **{fd_ur*100:+.3f} pp**\n")
    f.write(f"- -1% HPI  => charge-off rate: **{fd_hpi*100:+.3f} pp**\n\n")

    f.write("## 2. Stress grid (full book)\n\n")
    f.write("Additive counterfactual: shock added to each loan's realized macro value.\n\n")
    f.write(f"| dUR \\ dHPI |" +
            "".join(f" {int(s*100):+d}% |" for s in HPI_SHOCKS) + "\n")
    f.write("|---|" + "---|" * len(HPI_SHOCKS) + "\n")
    for dur_s in UR_SHOCKS:
        row_vals = []
        for dhpi_s in HPI_SHOCKS:
            rate = next(
                (r["predicted_chgoff_rate"] for r in grid_rows
                 if r["dUR_shock"] == dur_s and r["dHPI_shock"] == round(dhpi_s, 2)
                 and r["portfolio"] == "full"),
                float("nan"),
            )
            row_vals.append(rate)
        row_str = "".join(f" {v:.2%} |" for v in row_vals)
        f.write(f"| +{dur_s}pp |{row_str}\n")
    f.write(f"\n**Observed base rate**: {base_rate:.2%}  |  "
            f"**Predicted base (no shock)**: {base_predicted:.2%}\n\n")

    f.write("## 3. Acquisition stress grid\n\n")
    f.write("Acquisition sector mix: Accommodation/Food (72) ~17%, Retail (44/45) ~19%,\n")
    f.write("Other Services (81) ~10%, Health Care (62) ~9%. Sector weights from\n")
    f.write("FY2018+ 'Change of Ownership' businessage. Loan-level features drawn\n")
    f.write("from estimation sample within each sector.\n\n")
    f.write(f"| dUR \\ dHPI |" +
            "".join(f" {int(s*100):+d}% |" for s in HPI_SHOCKS) + "\n")
    f.write("|---|" + "---|" * len(HPI_SHOCKS) + "\n")
    for dur_s in UR_SHOCKS:
        row_vals = []
        for dhpi_s in HPI_SHOCKS:
            rate = next(
                (r["predicted_chgoff_rate"] for r in acq_grid_rows
                 if r["dUR_shock"] == dur_s and r["dHPI_shock"] == round(dhpi_s, 2)
                 and r["portfolio"] == "acquisition"),
                float("nan"),
            )
            row_vals.append(rate)
        row_str = "".join(f" {v:.2%} |" for v in row_vals)
        f.write(f"| +{dur_s}pp |{row_str}\n")
    f.write(f"\n**Weighted observed base**: {acq_base_observed:.2%}  |  "
            f"**Predicted base (no shock)**: {acq_base_predicted:.2%}\n\n")

    f.write("## 4. GFC-analog validation\n\n")
    f.write(f"| | Rate |\n")
    f.write(f"|---|---|\n")
    f.write(f"| Observed FY2007 resolved charge-off | {gfc_obs_rate:.2%} |\n")
    f.write(f"| Observed FY2005-2009 resolved charge-off | {crisis_obs_rate:.2%} |\n")
    f.write(f"| GFC-analog predicted (full book, +6pp UR / -30% HPI) | {gfc_full_rate:.2%} |\n")
    f.write(f"| GFC-analog predicted (acquisition, +6pp UR / -30% HPI) | {gfc_acq_rate:.2%} |\n")
    f.write(f"\n**Validation verdict: {validation_verdict}**\n\n")
    if validates:
        f.write("The GFC-analog scenario reproduces the observed GFC-era resolved\n")
        f.write("charge-off rate within ~5pp. Consistent with the macro elasticities\n")
        f.write("being GFC-anchored (estimated largely from GFC variation).\n\n")
    else:
        f.write("The GFC-analog scenario does NOT reproduce observed GFC-era rates\n")
        f.write("within 5pp. This disconfirms clean extrapolation: the model is a\n")
        f.write("qualitative sensitivity tool, not a quantitative forecast.\n\n")

    f.write("## 5. Honest ceilings\n\n")
    f.write("1. **Realized-shock model**: `dHPI_3yr` is post-origination. Identified\n")
    f.write("   from co-movement with realized local price shocks, not from exogenous\n")
    f.write("   variation. Decomposition, not causal effect.\n")
    f.write("2. **GFC-anchored**: sample spans FY2000-2015. The macro shock\n")
    f.write("   coefficients are estimated THROUGH the GFC. Scenarios are GFC-analogs.\n")
    f.write("3. **Resolved-only**: active loans excluded. To the extent stressed loans\n")
    f.write("   take longer to charge off and remain active at data cut, the true\n")
    f.write("   lifetime charge-off rate exceeds the resolved-only estimate.\n")
    f.write("4. **Extreme-shock clipping**: logit probabilities bounded [0,1].\n")
    f.write("   Predictions near 0 or 1 compress sensitivity at the tails.\n")
    f.write("5. **Acquisition mix**: FY2018+ COO is the only observable window for\n")
    f.write("   acquisition loans. The GFC-era acquisition sector mix is unobserved.\n")
    f.write("   Loan characteristics are borrowed from the estimation sample.\n")

print(f"  wrote {summary_md_path}")

# ---------------------------------------------------------------------------
# 14. Console summary
# ---------------------------------------------------------------------------
print("\n" + "=" * 60)
print("MACRO STRESS MODEL — RESULTS")
print("=" * 60)
print(f"N = {N:,}   base rate (obs) = {base_rate:.4%}")
print(f"  dHPI_3yr: coef={coef_dhpi:.6f}  p={p_dhpi:.6f}")
print(f"  dUR_3yr:  coef={coef_dur:.6f}  p={p_dur:.6f}")
print(f"  Finite-diff AME: +1pp UR => {fd_ur*100:+.3f}pp   -1% HPI => {fd_hpi*100:+.3f}pp")
print(f"\nBase (no shock):  full={base_full:.4%}  acq={base_acq:.4%}")
print(f"GFC-analog (+6pp UR / -30% HPI):  full={gfc_full_rate:.4%}  acq={gfc_acq_rate:.4%}")
print(f"Observed GFC FY2007:  {gfc_obs_rate:.4%}  |  Observed 2005-09: {crisis_obs_rate:.4%}")
print(f"GFC validation: {validation_verdict}")
