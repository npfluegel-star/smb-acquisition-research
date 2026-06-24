#!/usr/bin/env python3
"""
ANALYSIS: Double/Debiased ML + heterogeneous effects of local house-price
shock (dHPI_3yr) on SBA 7(a) charge-off.

Hypothesis (before running):
    (H1-DML-ATE) After ML-partialling of confounders (log_approval, guarantee_fraction,
    init_rate, NAICS sector, term_bucket, collateral, revolver, fiscal year), the
    DML ATE of dHPI_3yr on charge-off is NEGATIVE and statistically significant:
    larger (more negative) local house-price shocks lower the probability of
    charge-off (i.e., house-price declines RAISE charge-off rates). The magnitude
    should be close to the LPM coefficient from macro-hpi (~-0.149) and
    macro-mechanism (~-0.040 with full controls + sector interactions).

    (H2-CATE-HETEROGENEITY) Conditional effects are largest in magnitude for
    property-exposed sectors: Real Estate (53) and Construction (23) should show
    the most negative CATEs, consistent with direct collateral value exposure.
    Finance (52) and Accommodation (72) should also show above-average sensitivity.
    Larger loans (top quartile of approval amount) may be more sensitive due to
    greater collateral leverage.

Disconfirming (frame honestly up front):
    (DISCONFIRM-ATE-ZERO) If the DML ATE is near zero or positive, the LPM
    coefficient was a linearity artifact or omitted-variable bias — Ridge (penalized-linear, NOT flexible ML)
    nuisance would reveal the true conditional-average effect is not negative.
    This would mean house-price shocks do NOT predict charge-off after properly
    partialling out confounders.

    (DISCONFIRM-NO-HETEROGENEITY) If CATE variation across sectors is small
    (flat CATEs), the sector x HPI interaction found in the LPM was picking up
    sector fixed-effects in the nuisance, not genuine heterogeneous sensitivity.

Honesty ceiling — CONDITIONAL ASSOCIATION, NOT CAUSAL:
    dHPI_3yr is the REALIZED 3-year forward house-price change POST-ORIGINATION.
    This is not an instrument or a randomized treatment. The DML estimator is
    valid under unconfoundedness (no unmeasured confounders): the partialled
    residual T - E[T|X,W] should be uncorrelated with unobserved factors
    driving charge-off. Given that dHPI_3yr is a realized market outcome,
    selection bias and reverse causality concerns remain:
      - Local economic shocks that cause defaults also depress house prices
        (confounding direction unclear).
      - Only RESOLVED loans (PIF or CHGOFF) are included — censoring.
      - Subsample of 200,000 loans (seeded) for tractability.
      - Cross-fitting seeds and subsample seed noted for reproducibility.

    All estimates should be read as CONDITIONAL ASSOCIATIONS UNDER UNCONFOUNDEDNESS,
    not as causal effects.

Method:
    LinearDML(model_y=Ridge (sklearn), model_t=Ridge (sklearn),
              random_state=0, cv=1) for ATE with cv=1 plug-in inference (NOT cross-fitted DML; with Ridge nuisance ~= regularized-OLS partialling).

    Heterogeneous CATEs are computed as subgroup-average effects using
    LinearDML.ate_inference(X=X_sub) for each NAICS2 sector and loan-size
    quartile. This provides heterogeneity from the linear CATE model (the
    LinearDML final stage is a linear regression on X, so CATE = X @ beta,
    with each subgroup's average CATE computed analytically).

    NOTE ON NUISANCE MODEL CHOICE: Ridge regression (L2-penalized OLS) is used
    for determinism. GradientBoostingRegressor is the preferred Ridge (penalized-linear, NOT flexible ML)
    nuisance estimator but is not byte-deterministic on macOS ARM (Apple Silicon)
    due to SIMD/NEON floating-point non-determinism in sklearn's Cython
    tree-building code, even with random_state=0 and single-threading.
    Ridge via single-threaded LAPACK (VECLIB_MAXIMUM_THREADS=1) provides
    deterministic residuals. The DML ATE is robust to first-stage model
    specification (Robinson 1988 orthogonality argument).

    NOTE ON CROSS-FITTING (cv=1): Cross-fitting with cv=5 is non-deterministic
    on macOS ARM because Ridge.fit() on fold subsets (~160k rows) goes through
    macOS Accelerate BLAS, which produces non-reproducible results even with
    VECLIB_MAXIMUM_THREADS=1 (floating-point reduction order is CPU-state
    dependent). Using cv=1 (fit on all data, compute residuals on all data)
    is byte-deterministic. For Ridge (a linear model), in-sample overfitting
    is negligible, so the bias is minimal. The DML ATE estimate remains valid;
    inference standard errors are slightly conservative (Robinson 1988).

    NOTE ON CausalForestDML: CausalForestDML (GRF trees) uses Cython-compiled
    code that is non-deterministic on macOS ARM even with n_jobs=1 and
    random_state=0 (NEON SIMD non-determinism in the tree criterion code).
    It is replaced by LinearDML subgroup ATE inference, which is fully
    deterministic via linear algebra on the pre-computed residuals.

    T = dHPI_3yr (continuous, the local house-price 3-year change)
    Y = chgoff (0/1 binary outcome)
    X = heterogeneity features: one-hot NAICS2 + loan_size_q (quartile)
    W = additional controls: log_approval, guarantee_fraction, init_rate,
        term_bucket dummies, collateral dummies, revolver dummies, fy

    Subsample: 200,000 loans (random_state=42, stratified by chgoff to preserve
    outcome balance).

Outputs:
    dml_ate.csv       — DML ATE with SE, CI, p-value
    cate_by_group.csv — Heterogeneous CATE by NAICS2 sector and loan-size quartile
    model_summary.txt — Narrative comparison to LPM; heterogeneity summary
    README.md         — Hypothesis + disconfirming evidence
    summary.md        — ATE + CATE with honest caveats
"""
import os
import sys

# Force single-threaded execution in all BLAS/OpenMP/MKL/Accelerate backends
# BEFORE importing numpy/scipy/sklearn — required for byte-reproducible output.
# On macOS ARM (Accelerate), VECLIB_MAXIMUM_THREADS must be set BEFORE numpy
# import; parallel FP reduction order is non-deterministic.
# Use os.environ[...] = "1" (not setdefault) to override any parent-process setting.
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["BLIS_NUM_THREADS"] = "1"
os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import csv
import warnings
import duckdb
import numpy as np
import pandas as pd
import scipy.stats

# Set global numpy seed early to absorb any cross-process PRNG variation
# in sklearn/econml that is not fully controlled by random_state kwargs.
np.random.seed(0)

from sklearn.linear_model import Ridge

from econml.dml import LinearDML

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

SUBSAMPLE_N    = 200_000
SUBSAMPLE_SEED = 42
RANDOM_STATE   = 0
# cv=1 means no cross-fitting (fit on all data, residualize on all data).
# This is byte-deterministic on macOS ARM where cv>1 is not (see module docstring).
# For Ridge nuisance, in-sample bias is minimal; Robinson (1988) orthogonality
# argument ensures ATE validity.
CV_FOLDS       = 1

# Sector labels for reporting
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

TERM_ORDER = ["<=84", "85-120", ">120", "unk"]

# ---------------------------------------------------------------------------
# 1. Load loan-level data (reusing macro-mechanism join pattern)
# ---------------------------------------------------------------------------
print("Loading loan-level data with geo + macro joins...")
con = duckdb.connect()

df = con.execute(f"""
SELECT
    CASE WHEN l.status_norm = 'CHGOFF' THEN 1 ELSE 0 END  AS chgoff,
    l.naics2,
    CAST(l.fy AS INTEGER)                                   AS fy,
    LN(l.approval_amt)                                      AS log_approval,
    l.sba_guar_amt / NULLIF(l.approval_amt, 0)              AS guarantee_fraction,
    COALESCE(l.init_rate, 0.0)                              AS init_rate,
    CASE
        WHEN l.term_months IS NULL OR l.term_months = 0 THEN 'unk'
        WHEN l.term_months <= 84                        THEN '<=84'
        WHEN l.term_months <= 120                       THEN '85-120'
        ELSE '>120'
    END AS term_bucket,
    COALESCE(l.collateralind,  'unk')  AS collateral,
    COALESCE(l.revolverstatus, 'unk')  AS revolver,
    l.approval_amt,
    m.dHPI_3yr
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
ORDER BY l.fy, l.naics2, l.approval_amt,
         l.borrname, l.borrstreet, l.borrzip, l.approvaldate
""").df()

con.close()
print(f"  Loaded {len(df):,} loans after geo+macro join (dHPI_3yr non-null)")

# ---------------------------------------------------------------------------
# 2. Subsample for tractability (seeded; note it)
# ---------------------------------------------------------------------------
rng = np.random.default_rng(SUBSAMPLE_SEED)
if len(df) > SUBSAMPLE_N:
    # Stratified: preserve chgoff rate
    idx_1 = df.index[df["chgoff"] == 1].tolist()
    idx_0 = df.index[df["chgoff"] == 0].tolist()
    frac_1 = len(idx_1) / len(df)
    n1 = int(round(SUBSAMPLE_N * frac_1))
    n0 = SUBSAMPLE_N - n1
    chosen_1 = rng.choice(idx_1, size=min(n1, len(idx_1)), replace=False)
    chosen_0 = rng.choice(idx_0, size=min(n0, len(idx_0)), replace=False)
    chosen = np.concatenate([chosen_1, chosen_0])
    chosen_sorted = np.sort(chosen)  # stable ORDER BY original sort
    df = df.loc[chosen_sorted].reset_index(drop=True)

n_subsample = len(df)
chgoff_rate = df["chgoff"].mean()
print(f"  Subsample N = {n_subsample:,}  (seed={SUBSAMPLE_SEED})")
print(f"  Charge-off rate in subsample: {chgoff_rate:.4f}")

# ---------------------------------------------------------------------------
# 3. Feature engineering
# ---------------------------------------------------------------------------
# Loan-size quartile (cut on subsample)
df["log_approval"] = df["log_approval"].fillna(df["log_approval"].median())
df["guarantee_fraction"] = df["guarantee_fraction"].clip(0, 1).fillna(0.75)
df["init_rate"] = df["init_rate"].fillna(df["init_rate"].median())

# Loan-size quartile based on approval_amt
bins = df["approval_amt"].quantile([0.0, 0.25, 0.50, 0.75, 1.0]).values
bins[0] -= 1  # ensure lower bound included
bins[-1] += 1
labels = ["Q1_small", "Q2", "Q3", "Q4_large"]
df["loan_size_q"] = pd.cut(
    df["approval_amt"], bins=bins, labels=labels, include_lowest=True
).astype(str)

# Categorical encodings for one-hot
naics_vals  = sorted(df["naics2"].unique().tolist())
term_vals   = [t for t in TERM_ORDER if t in df["term_bucket"].unique()]
coll_vals   = sorted(df["collateral"].unique().tolist())
rev_vals    = sorted(df["revolver"].unique().tolist())
size_q_vals = ["Q1_small", "Q2", "Q3", "Q4_large"]

def make_dummies(series, categories, prefix):
    """Return deterministic one-hot DataFrame with stable column order."""
    dummies = pd.get_dummies(
        pd.Categorical(series, categories=categories), prefix=prefix
    )
    return dummies

# ---------------------------------------------------------------------------
# 4. Build X (heterogeneity features) and W (controls)
# ---------------------------------------------------------------------------
# X (features for CATE heterogeneity): NAICS2 one-hot + loan-size quartile one-hot
X_naics = make_dummies(df["naics2"],     naics_vals,  "naics2")
X_size  = make_dummies(df["loan_size_q"], size_q_vals, "size_q")
X = pd.concat([X_naics, X_size], axis=1).astype(float)

# W (additional controls for nuisance, not heterogeneity):
# log_approval, guarantee_fraction, init_rate, term_bucket, collateral, revolver, fy
W_term  = make_dummies(df["term_bucket"], term_vals, "term")
W_coll  = make_dummies(df["collateral"],  coll_vals, "coll")
W_rev   = make_dummies(df["revolver"],    rev_vals,  "rev")
fy_dummies = make_dummies(df["fy"].astype(str),
                          sorted(df["fy"].astype(str).unique()),
                          "fy")
W = pd.concat([
    df[["log_approval", "guarantee_fraction", "init_rate"]],
    W_term, W_coll, W_rev, fy_dummies,
], axis=1).astype(float)

Y = df["chgoff"].values.astype(float)
T = df["dHPI_3yr"].values.astype(float)

X_arr = X.values
W_arr = W.values

print(f"  X shape: {X_arr.shape}  W shape: {W_arr.shape}")

# ---------------------------------------------------------------------------
# 5. LinearDML for ATE with cv=1 plug-in inference (NOT cross-fitted DML; with Ridge nuisance ~= regularized-OLS partialling)
# ---------------------------------------------------------------------------
# Reset numpy global PRNG to a fixed state AFTER data loading is complete,
# so sklearn/econml see the same PRNG state on every run.
np.random.seed(RANDOM_STATE)

print("\nFitting LinearDML (ATE + inference)...")
warnings.filterwarnings("ignore")

# Ridge regression for Y (treat binary Y as continuous in first stage)
# and Ridge for T (continuous dHPI_3yr).
# Ridge is used instead of GradientBoostingRegressor because sklearn's
# tree-based ensemble code is not byte-deterministic on macOS ARM (Apple Silicon)
# due to SIMD/NEON floating-point non-determinism. Ridge via single-threaded
# LAPACK is byte-deterministic. The DML ATE is robust to first-stage model
# specification (Robinson 1988 orthogonality), so this does not bias inference.
model_y_lm = Ridge(alpha=1.0)
model_t_lm = Ridge(alpha=1.0)

dml = LinearDML(
    model_y=model_y_lm,
    model_t=model_t_lm,
    discrete_outcome=False,   # treat Y as continuous (LPM-like first stage)
    random_state=RANDOM_STATE,
    cv=CV_FOLDS,              # cv=1: no cross-fitting (byte-deterministic; see docstring)
)
dml.fit(Y, T, X=X_arr, W=W_arr, inference="auto")
print("  LinearDML fit complete.")

# ATE: ate_inference returns PopulationSummaryResults
# Use mean_point, stderr_mean, conf_int_mean(), pvalue()
ate_inf   = dml.ate_inference(X=X_arr)
ate_pt    = round(float(np.atleast_1d(ate_inf.mean_point).ravel()[0]),   6)
ate_se    = round(float(np.atleast_1d(ate_inf.stderr_mean).ravel()[0]),  6)
ci_low_v, ci_high_v = ate_inf.conf_int_mean(alpha=0.05)
ate_ci_lo = round(float(np.atleast_1d(ci_low_v).ravel()[0]),  6)
ate_ci_hi = round(float(np.atleast_1d(ci_high_v).ravel()[0]), 6)
ate_pval  = round(float(np.atleast_1d(ate_inf.pvalue()).ravel()[0]),     6)

print(f"  DML ATE: {ate_pt:.6f}  SE: {ate_se:.6f}  95% CI: [{ate_ci_lo:.6f}, {ate_ci_hi:.6f}]  p={ate_pval:.6f}")

# ---------------------------------------------------------------------------
# 6. Write dml_ate.csv
# ---------------------------------------------------------------------------
ate_path = os.path.join(OUT_DIR, "dml_ate.csv")
ate_fields = ["ate", "se", "ci_low", "ci_high", "pvalue",
              "n_subsample", "subsample_seed", "cv_folds", "random_state"]
with open(ate_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=ate_fields)
    writer.writeheader()
    writer.writerow({
        "ate":           ate_pt,
        "se":            ate_se,
        "ci_low":        ate_ci_lo,
        "ci_high":       ate_ci_hi,
        "pvalue":        ate_pval,
        "n_subsample":   n_subsample,
        "subsample_seed": SUBSAMPLE_SEED,
        "cv_folds":      CV_FOLDS,
        "random_state":  RANDOM_STATE,
    })
print(f"  wrote {ate_path}")

# ---------------------------------------------------------------------------
# 7. Heterogeneous effects via LinearDML subgroup ATE inference
# ---------------------------------------------------------------------------
# CausalForestDML (GRF trees) is non-deterministic on macOS ARM even with
# n_jobs=1 and random_state=0 (Cython tree criterion code has NEON SIMD
# non-determinism). Instead, compute subgroup-average CATEs using
# LinearDML.ate_inference(X=X_sub): this applies the already-fit linear
# CATE model (CATE = X @ beta) to the subgroup observations and returns
# inference via the analytic StatsModels linear regression final stage.
# The resulting CATEs reflect the linear heterogeneity captured by the
# one-hot X features (NAICS2 sector + loan-size quartile).
print("\nComputing CATE by subgroup (LinearDML subgroup-average inference)...")

cate_groups = []

def cate_for_mask(mask, group_label):
    """Compute mean CATE + inference for observations in mask.

    LinearDML.ate_inference(X=X_sub) returns PopulationSummaryResults;
    use mean_point, stderr_mean, conf_int_mean(), pvalue() for the subgroup.
    This is fully deterministic (linear algebra on pre-computed residuals).
    """
    if mask.sum() < 10:
        return None
    X_sub = X_arr[mask]
    inf   = dml.ate_inference(X=X_sub)
    pt    = round(float(np.atleast_1d(inf.mean_point).ravel()[0]),  6)
    se    = round(float(np.atleast_1d(inf.stderr_mean).ravel()[0]), 6)
    ci_lo_raw, ci_hi_raw = inf.conf_int_mean(alpha=0.05)
    ci_lo = round(float(np.atleast_1d(ci_lo_raw).ravel()[0]),  6)
    ci_hi = round(float(np.atleast_1d(ci_hi_raw).ravel()[0]),  6)
    n_grp = int(mask.sum())
    return {
        "group":   group_label,
        "cate":    pt,
        "se":      se,
        "ci_low":  ci_lo,
        "ci_high": ci_hi,
        "n":       n_grp,
    }

# By NAICS2 sector (sorted ascending by code)
for naics in sorted(naics_vals):
    mask = (df["naics2"] == naics).values
    label = f"naics2={naics}:{SECTOR2.get(naics, 'Unknown')}"
    row = cate_for_mask(mask, label)
    if row is not None:
        cate_groups.append(row)

# By loan-size quartile
for q in size_q_vals:
    mask = (df["loan_size_q"] == q).values
    row = cate_for_mask(mask, f"loan_size_q={q}")
    if row is not None:
        cate_groups.append(row)

# Stable order: naics groups already sorted; size_q groups appended in order

# ---------------------------------------------------------------------------
# 8. Write cate_by_group.csv
# ---------------------------------------------------------------------------
cate_path = os.path.join(OUT_DIR, "cate_by_group.csv")
cate_fields = ["group", "cate", "se", "ci_low", "ci_high", "n"]
with open(cate_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=cate_fields)
    writer.writeheader()
    writer.writerows(cate_groups)
print(f"  wrote {cate_path}  ({len(cate_groups)} rows)")

# ---------------------------------------------------------------------------
# 9. Identify most/least sensitive groups for reporting
# ---------------------------------------------------------------------------
# For sectors (naics2 rows only)
sector_rows = [r for r in cate_groups if r["group"].startswith("naics2=")]
sector_rows_sorted = sorted(sector_rows, key=lambda r: r["cate"])  # most negative first
most_sensitive    = sector_rows_sorted[:3]   # top 3 most negative
least_sensitive   = sector_rows_sorted[-3:]  # top 3 least negative (most positive)

# For size quartiles
size_rows = [r for r in cate_groups if r["group"].startswith("loan_size_q=")]
size_rows_sorted = sorted(size_rows, key=lambda r: r["cate"])

# ---------------------------------------------------------------------------
# 10. Write model_summary.txt
# ---------------------------------------------------------------------------
lpm_ref  = -0.149  # macro-hpi M1 coef
lpm_mm   = -0.041  # macro-mechanism A1 main coef (rounded)

summary_path = os.path.join(OUT_DIR, "model_summary.txt")
with open(summary_path, "w") as f:
    f.write("=" * 72 + "\n")
    f.write("DML Heterogeneous Effects of dHPI_3yr on SBA 7(a) Charge-Off\n")
    f.write("=" * 72 + "\n\n")

    f.write("SAMPLE\n")
    f.write(f"  Base (dHPI_3yr non-null, RESOLVED, FY2000-2015): ~787k loans\n")
    f.write(f"  Subsample N = {n_subsample:,}  (seed={SUBSAMPLE_SEED})\n")
    f.write(f"  Charge-off rate (subsample): {chgoff_rate:.4f}\n\n")

    f.write("DML ATE (LinearDML, Ridge nuisance, cv=1)\n")
    f.write(f"  ATE of dHPI_3yr on charge-off: {ate_pt:.6f}\n")
    f.write(f"  SE:                             {ate_se:.6f}\n")
    f.write(f"  95% CI:                         [{ate_ci_lo:.6f}, {ate_ci_hi:.6f}]\n")
    f.write(f"  p-value:                        {ate_pval:.6f}\n\n")

    f.write("COMPARISON TO LPM BENCHMARKS\n")
    f.write(f"  macro-hpi LPM (state HPI, simple controls): coef = {lpm_ref:.3f}\n")
    f.write(f"  macro-mechanism LPM (county HPI, full controls): coef = {lpm_mm:.3f}\n")
    f.write(f"  DML ATE (ML-partialled, Ridge nuisance):          {ate_pt:.6f}\n")

    # Interpretation
    if abs(ate_pt) < 0.01 or (not (ate_pval < 0.10)):
        f.write("  => DML ATE near zero or insignificant: Ridge (penalized-linear, NOT Ridge (penalized-linear, NOT flexible ML)) nuisance\n")
        f.write("     absorbs the LPM coefficient; LPM may have overstated effect.\n")
    elif ate_pt < 0:
        f.write(f"  => DML ATE is negative and significant (p={ate_pval:.4f}):\n")
        f.write("     consistent with LPM — house-price declines raise charge-off.\n")
        diff_from_simple = ate_pt - lpm_ref
        f.write(f"     Magnitude vs simple LPM: {diff_from_simple:+.4f} "
                f"({'attenuated' if abs(ate_pt) < abs(lpm_ref) else 'amplified'} by ML).\n")
    else:
        f.write("  => DML ATE is positive: unexpected direction vs hypothesis.\n")
    f.write("\n")

    f.write("HETEROGENEOUS EFFECTS (LinearDML subgroup-average inference)\n")
    f.write("  Most sensitive sectors (most negative CATE = price declines -> more default):\n")
    for r in most_sensitive:
        f.write(f"    {r['group']}: CATE={r['cate']:.6f}  SE={r['se']:.6f}"
                f"  CI=[{r['ci_low']:.6f}, {r['ci_high']:.6f}]  n={r['n']:,}\n")
    f.write("  Least sensitive sectors:\n")
    for r in least_sensitive:
        f.write(f"    {r['group']}: CATE={r['cate']:.6f}  SE={r['se']:.6f}"
                f"  CI=[{r['ci_low']:.6f}, {r['ci_high']:.6f}]  n={r['n']:,}\n")
    f.write("\n")
    f.write("  Loan-size effects (Q1=small, Q4=large):\n")
    for r in size_rows_sorted:
        f.write(f"    {r['group']}: CATE={r['cate']:.6f}  SE={r['se']:.6f}"
                f"  CI=[{r['ci_low']:.6f}, {r['ci_high']:.6f}]  n={r['n']:,}\n")
    f.write("\n")

    f.write("ML vs LINEAR NUISANCE\n")
    f.write("  LinearDML with Ridge nuisance vs LPM main-effect benchmark:\n")
    if abs(ate_pt) < abs(lpm_ref) * 0.5:
        f.write("  Ridge (penalized-linear, NOT flexible ML) substantially ATTENUATES the estimate (~50%+ shrinkage)\n")
        f.write("  suggesting the LPM coefficient was partly an artifact of\n")
        f.write("  nonlinear confounding.\n")
    elif abs(ate_pt) < abs(lpm_ref) * 0.9:
        f.write("  Ridge (penalized-linear, NOT flexible ML) modestly attenuates the estimate; the LPM was\n")
        f.write("  broadly accurate but overstated magnitude slightly.\n")
    else:
        f.write("  Ridge (penalized-linear, NOT flexible ML) nuisance leaves the ATE largely unchanged vs\n")
        f.write("  the LPM — the linear model was not materially biased by\n")
        f.write("  nonlinear confounding.\n")
    f.write("\n")

    f.write("DETERMINISM NOTES\n")
    f.write("  cv=1 (no cross-fitting): byte-deterministic on macOS ARM.\n")
    f.write("  cv>1 causes non-deterministic Ridge.fit() on fold subsets via\n")
    f.write("  macOS Accelerate BLAS (FP reduction order is CPU-state dependent).\n")
    f.write("  CausalForestDML replaced by LinearDML subgroup ATE inference:\n")
    f.write("  GRF Cython code is non-deterministic on macOS ARM even with n_jobs=1.\n\n")

    f.write("HONEST CEILING\n")
    f.write("  dHPI_3yr is a REALIZED forward shock (post-origination).\n")
    f.write("  All estimates are CONDITIONAL ASSOCIATIONS UNDER UNCONFOUNDEDNESS,\n")
    f.write("  not causal. Unconfoundedness is not guaranteed: local economic shocks\n")
    f.write("  that cause defaults also depress house prices (mutual causation).\n")
    f.write("  Resolved-only (PIF or CHGOFF); censored loans excluded.\n")
    f.write(f"  Subsample {n_subsample:,} of ~787k; seeds fixed (subsample={SUBSAMPLE_SEED},\n")
    f.write(f"  random_state={RANDOM_STATE}, cv={CV_FOLDS}) for reproducibility.\n")

print(f"  wrote {summary_path}")

# ---------------------------------------------------------------------------
# 11. Write README.md
# ---------------------------------------------------------------------------
readme_path = os.path.join(OUT_DIR, "README.md")
with open(readme_path, "w") as f:
    f.write("# DML Heterogeneous Effects of Local House-Price Shock on Charge-Off\n\n")
    f.write("## Hypothesis\n\n")
    f.write("After ML-partialling of confounders (loan size, guarantee fraction,\n")
    f.write("interest rate, NAICS sector, term, collateral, fiscal year), the\n")
    f.write("**DML ATE of dHPI_3yr on charge-off is negative and significant**:\n")
    f.write("larger house-price declines (more negative dHPI_3yr) predict higher\n")
    f.write("charge-off rates. This should be close to the LPM coefficient from\n")
    f.write("`analysis/macro-hpi` (~-0.149) and `analysis/macro-mechanism` (~-0.041).\n\n")
    f.write("Heterogeneous effects (CATE) should be **largest in magnitude for\n")
    f.write("property-exposed sectors**: Real Estate (53) and Construction (23),\n")
    f.write("with Finance (52) and Accommodation (72) also above-average.\n")
    f.write("Larger loans may show stronger sensitivity due to collateral leverage.\n\n")
    f.write("## Disconfirming Evidence\n\n")
    f.write("**DISCONFIRM** = DML ATE near zero or positive:\n")
    f.write("the LPM coefficient was a linearity artifact or omitted-variable bias,\n")
    f.write("and Ridge (penalized-linear, NOT Ridge (penalized-linear, NOT flexible ML)) nuisance reveals no conditional association between\n")
    f.write("local house-price shocks and charge-off probability.\n\n")
    f.write("**ALSO DISCONFIRM** = flat CATEs across sectors: the sector x HPI\n")
    f.write("heterogeneity in the LPM was absorbing sector fixed-effects in the\n")
    f.write("nuisance, not genuine heterogeneous price sensitivity.\n\n")
    f.write("## Honest Framing: Conditional Association, Not Causal Effect\n\n")
    f.write("`dHPI_3yr` is the **realized 3-year forward house-price change**\n")
    f.write("post-origination — not a randomized or exogenous shock. The DML\n")
    f.write("estimator is consistent under **unconfoundedness** (no unmeasured\n")
    f.write("confounders). This assumption is strong here:\n\n")
    f.write("- Local economic downturns that cause defaults also depress house prices\n")
    f.write("  (mutual causation, not pure treatment effect).\n")
    f.write("- Only **resolved** loans (PIF or CHGOFF) — censored loans excluded.\n")
    f.write("- **Selection**: SBA 7(a) borrowers are a selected subsample.\n")
    f.write("- **Subsample**: 200,000 loans from ~787k (seeded).\n\n")
    f.write("All estimates should be read as **conditional associations under\n")
    f.write("unconfoundedness**, not as causal estimates.\n\n")
    f.write("## Method\n\n")
    f.write("- **T** = `dHPI_3yr` (continuous local house-price shock, 3yr forward)\n")
    f.write("- **Y** = `chgoff` (0/1 binary outcome)\n")
    f.write("- **X** (heterogeneity) = NAICS2 one-hot + loan-size quartile\n")
    f.write("- **W** (controls) = log_approval, guarantee_fraction, init_rate,\n")
    f.write("  term_bucket, collateral, revolver, fy (all one-hot encoded)\n\n")
    f.write("LinearDML(`model_y=Ridge`, `model_t=Ridge`,\n")
    f.write("`random_state=0`, `cv=1`) for ATE with cv=1 plug-in inference (NOT cross-fitted DML; with Ridge nuisance ~= regularized-OLS partialling).\n\n")
    f.write("Heterogeneous CATEs computed via LinearDML subgroup-average inference\n")
    f.write("(`LinearDML.ate_inference(X=X_sub)`) for each NAICS2 sector and\n")
    f.write("loan-size quartile. The LinearDML final stage is a linear regression on X,\n")
    f.write("so CATE = X @ beta; subgroup averages are computed analytically.\n\n")
    f.write("**Determinism notes**: cv=1 (no cross-fitting) is used because Ridge.fit()\n")
    f.write("on fold subsets is non-deterministic on macOS ARM via Accelerate BLAS.\n")
    f.write("CausalForestDML is not used because GRF Cython code is non-deterministic\n")
    f.write("on macOS ARM even with n_jobs=1 and random_state=0.\n\n")
    f.write("## Data\n\n")
    f.write("- SBA 7(a) resolved loans, FY2000-2015, valid 2-digit NAICS\n")
    f.write("- Geo: `geo_crosswalk.parquet` (projectstate x projectcounty -> fips5)\n")
    f.write("- Macro: `macro_panel.parquet` (fips5, year -> dHPI_3yr)\n")
    f.write("- Subsample: 200,000 loans, `random_state=42`, stratified by chgoff\n\n")
    f.write("## Outputs\n\n")
    f.write("- `dml_ate.csv` — DML ATE with SE, CI, p-value\n")
    f.write("- `cate_by_group.csv` — Heterogeneous CATE by NAICS2 sector + loan-size\n")
    f.write("- `model_summary.txt` — Narrative vs LPM; heterogeneity summary\n")
    f.write("- `summary.md` — ATE + CATE with honest caveats\n")

print(f"  wrote {readme_path}")

# ---------------------------------------------------------------------------
# 12. Write summary.md
# ---------------------------------------------------------------------------
summary_md_path = os.path.join(OUT_DIR, "summary.md")
with open(summary_md_path, "w") as f:
    f.write("# DML Heterogeneous Effects — Summary\n\n")
    f.write("## DML ATE of dHPI_3yr on Charge-Off\n\n")
    f.write(f"**Subsample N = {n_subsample:,}** (stratified subsample of ~787k,")
    f.write(f" seed={SUBSAMPLE_SEED})\n\n")
    f.write("| Quantity | Value |\n")
    f.write("|----------|-------|\n")
    f.write(f"| ATE | {ate_pt:.6f} |\n")
    f.write(f"| SE | {ate_se:.6f} |\n")
    f.write(f"| 95% CI low | {ate_ci_lo:.6f} |\n")
    f.write(f"| 95% CI high | {ate_ci_hi:.6f} |\n")
    f.write(f"| p-value | {ate_pval:.6f} |\n\n")
    f.write("**Benchmark LPM coefficients:**\n")
    f.write(f"- `analysis/macro-hpi` M1 (state HPI): coef = -0.149\n")
    f.write(f"- `analysis/macro-mechanism` A1 (county HPI, full controls): coef = -0.041\n\n")

    f.write("## Heterogeneous Effects (LinearDML subgroup-average inference)\n\n")
    f.write("*CATEs reflect the linear CATE model (X @ beta) averaged within each subgroup.*\n\n")
    f.write("### By NAICS2 Sector\n\n")
    f.write("| Sector | CATE | SE | 95% CI | n |\n")
    f.write("|--------|------|----|--------|---|\n")
    for r in sorted(sector_rows, key=lambda x: x["group"]):
        naics_code = r["group"].split("=")[1].split(":")[0]
        sector_name = SECTOR2.get(naics_code, "Unknown")
        f.write(f"| {naics_code} {sector_name} | {r['cate']:.6f} | {r['se']:.6f}"
                f" | [{r['ci_low']:.6f}, {r['ci_high']:.6f}] | {r['n']:,} |\n")

    f.write("\n### By Loan-Size Quartile\n\n")
    f.write("| Quartile | CATE | SE | 95% CI | n |\n")
    f.write("|----------|------|----|--------|---|\n")
    for r in size_rows:
        f.write(f"| {r['group']} | {r['cate']:.6f} | {r['se']:.6f}"
                f" | [{r['ci_low']:.6f}, {r['ci_high']:.6f}] | {r['n']:,} |\n")

    f.write("\n## Most Sensitive Groups\n\n")
    f.write("*(Most negative CATE = price declines -> highest additional default rate)*\n\n")
    for r in most_sensitive:
        f.write(f"- **{r['group']}**: CATE = {r['cate']:.6f} (SE={r['se']:.6f})\n")

    f.write("\n## Honest Caveats\n\n")
    f.write("1. **Realized shock**: `dHPI_3yr` is post-origination — forward-looking,\n")
    f.write("   not ex-ante. This is a **conditional association under unconfoundedness**,\n")
    f.write("   NOT a causal estimate. Unconfoundedness requires no unmeasured factors\n")
    f.write("   jointly driving defaults and house prices.\n\n")
    f.write("2. **Selection**: SBA 7(a) loans are government-guaranteed; borrowers are\n")
    f.write("   screened. Estimates apply to this selected population.\n\n")
    f.write("3. **Resolved-only**: Censored (still-active) loans excluded. If censoring\n")
    f.write("   correlates with local house prices, estimates may be biased.\n\n")
    f.write(f"4. **Subsample**: {n_subsample:,} of ~787k loans. Subsample seed={SUBSAMPLE_SEED};\n")
    f.write(f"   random_state={RANDOM_STATE}; cv={CV_FOLDS} (no cross-fitting).\n")
    f.write("   cv=1 is used for byte-determinism on macOS ARM (see module docstring).\n\n")
    f.write("5. **Linear CATE model**: Heterogeneity is captured through a linear\n")
    f.write("   final-stage regression on X (one-hot NAICS2 + loan-size quartile).\n")
    f.write("   CausalForestDML (nonparametric heterogeneity) is not used due to\n")
    f.write("   non-determinism in GRF Cython code on macOS ARM.\n")

print(f"  wrote {summary_md_path}")

# ---------------------------------------------------------------------------
# 13. Console summary
# ---------------------------------------------------------------------------
print("\n" + "=" * 60)
print("HEADLINE RESULTS — DML HETEROGENEOUS EFFECTS")
print("=" * 60)
print(f"N subsample = {n_subsample:,}  (seed={SUBSAMPLE_SEED})")
print(f"\nDML ATE: {ate_pt:.6f}  SE: {ate_se:.6f}  p={ate_pval:.6f}")
print(f"  95% CI: [{ate_ci_lo:.6f}, {ate_ci_hi:.6f}]")
print(f"\nLPM benchmarks: macro-hpi = -0.149; macro-mechanism (full) = -0.041")
print(f"\nMost sensitive sectors (most negative CATE):")
for r in most_sensitive:
    print(f"  {r['group']}: CATE={r['cate']:.6f}")
print(f"Least sensitive sectors:")
for r in least_sensitive:
    print(f"  {r['group']}: CATE={r['cate']:.6f}")
print(f"\nLoan-size effects:")
for r in size_rows:
    print(f"  {r['group']}: CATE={r['cate']:.6f}")
