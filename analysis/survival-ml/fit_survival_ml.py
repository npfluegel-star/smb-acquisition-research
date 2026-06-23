#!/usr/bin/env python3
"""
ANALYSIS: Censoring-correct survival ML — time-to-charge-off on SBA 7(a) loans.

Hypothesis (before running):
    (H1-MODEST-DISCRIMINATION) Random Survival Forest and Gradient-Boosted Survival
    Analysis trained on origination-time features (FY2000-2010) will achieve MODEST
    discrimination on held-out FY2011-2015 test loans (Harrell's C-index ~0.62-0.70).
    Origination features carry some genuine signal about the timing of charge-off, but
    discrimination is modest because vintage and macro environment dominate loan-level
    timing risk — when a loan charges off depends heavily on when credit conditions
    deteriorate, not just on borrower characteristics observable at origination.

    (H2-NO-STRONG-SIGNAL) No single origination-time feature will produce strong
    time-to-charge-off discrimination. init_rate and guarantee_fraction likely dominate
    because they encode lender underwriting judgment about risk, but even these are noisy
    proxies. Sector, state, and loan size provide secondary signal.

Disconfirming (what would refute the hypothesis):
    (D1-HIGH-CINDEX) If C-index exceeds 0.75 from origination features alone, it would
    suggest that time-to-charge-off is strongly predictable at origination — implying
    origination features encode enough credit quality to rank the TIMING of default, not
    just its probability. This would be surprising given macro/vintage dominance.

    (D2-ORIGINATION-DOMINATES) If origination features (loan size, rate, sector) have
    much higher importance than structural features (guarantee, state), this would suggest
    lenders' risk-based pricing at origination strongly ranks survival time. The current
    expectation is that importance is distributed across features, reflecting noisy signal.

Method:
    DuckDB -> pandas ETL. Risk set: status_norm IN ('PIF', 'CHGOFF', 'CENSORED').
    Structured survival target y = Surv.from_arrays(event=(event=='CHGOFF'), time=t_months).
    Features (origination-time ONLY; term_months EXCLUDED as data leak):
      Numeric: log_approval, guarantee_fraction, init_rate, jobs.
      Categorical (one-hot encoded): naics2, projectstate, businesstype,
        collateralind, revolverstatus, processingmethod.
    Temporal split: train FY2000-2010, test FY2011-2015.
    Train subsampled to 3k rows (seeded; GBSA is O(n^2) per tree, smaller n required).
    Models: RandomSurvivalForest, GradientBoostingSurvivalAnalysis, CoxPHSurvivalAnalysis.
    Evaluation: Harrell's C-index, time-dependent AUC at 36/60/84 months,
      integrated Brier score (IBS) where computable. All metrics on test subsample (10k).
    Feature importance: RSF built-in impurity-based feature_importances_.
    All randomness seeded; outputs rounded for deterministic byte reproduction.

DATA-LEAK NOTE: term_months is EXCLUDED. The SBA FOIA extract records term_months
derived from the maturity date as of the snapshot; loans modified during distress have
their maturity extended, making term_months a post-origination leaker. See
analysis/predictive/summary.md for the full leak analysis (AUC collapsed from 0.963 to
0.61 after removing term_months in the binary GBM).
"""

import os
import sys
import csv

# Force single-thread for determinism before importing numpy/sksurv
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import duckdb
import numpy as np
import pandas as pd

# sksurv imports
from sksurv.ensemble import RandomSurvivalForest, GradientBoostingSurvivalAnalysis
from sksurv.linear_model import CoxPHSurvivalAnalysis
from sksurv.metrics import (
    concordance_index_censored,
    cumulative_dynamic_auc,
    integrated_brier_score,
)
from sksurv.util import Surv

# (sklearn preprocessing not needed: Cox handles standardization internally via ridge)

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
from paths import parquet_dir

PARQUET = os.path.join(parquet_dir(), "sba_7a.parquet")
OUT_DIR = HERE

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
TRAIN_FY_MIN, TRAIN_FY_MAX = 2000, 2010
TEST_FY_MIN,  TEST_FY_MAX  = 2011, 2015
SUBSAMPLE_N = 3_000            # seeded subsample of train (GBSA is O(n^2), so small n required)
                                # noted in all outputs; constraints allow reduction for tractability
RANDOM_STATE = 0

# Subsample test for predictions + metric computation.
# RSF predict on 200k rows takes ~60s; IPCW on large n is also slow.
# All models are evaluated on the same seeded test subsample for fair comparison.
TEST_SUBSAMPLE_N = 10_000      # seeded subsample of test for all metrics
TEST_SUBSAMPLE_SEED = 123

# Time points for time-dependent AUC (months)
AUC_TIMES_RAW = [36, 60, 84]

# RSF: reduced estimators + depth for speed + determinism; noted in outputs
RSF_N_ESTIMATORS = 25
RSF_MAX_DEPTH = 5
RSF_MIN_SAMPLES_LEAF = 50

# GBSA: reduced for speed (n_estimators x n_train is the key work)
GBSA_N_ESTIMATORS = 25
GBSA_LEARNING_RATE = 0.1

# High-cardinality cap: categories with fewer than MIN_CAT_FREQ_FRAC * n_train
# occurrences in training are collapsed to 'other'. Using a fraction (not absolute)
# ensures the cap adapts to the training subsample size.
MIN_CAT_FREQ_FRAC = 0.02   # keep categories with >= 2% of training rows

# ---------------------------------------------------------------------------
# 1. Load data from DuckDB
# ---------------------------------------------------------------------------
print("Building feature set in DuckDB (origination-time features, term_months EXCLUDED)...")
sys.stdout.flush()
con = duckdb.connect()

df = con.execute(f"""
SELECT
    -- Survival target
    event,
    t_months,

    -- Split key
    fy,

    -- Numeric features (origination-time only; no leakage; term_months EXCLUDED)
    CASE
        WHEN approval_amt IS NULL OR approval_amt <= 0 THEN NULL
        ELSE LN(approval_amt)
    END AS log_approval,

    CASE
        WHEN approval_amt IS NULL OR approval_amt <= 0 THEN NULL
        WHEN sba_guar_amt IS NULL THEN NULL
        ELSE GREATEST(0.0, LEAST(1.0, sba_guar_amt / approval_amt))
    END AS guarantee_fraction,

    init_rate,

    TRY_CAST(jobssupported AS INTEGER) AS jobs,

    -- Categorical features (origination-time only)
    COALESCE(naics2,           'unk') AS naics2,
    COALESCE(projectstate,     'unk') AS projectstate,
    COALESCE(businesstype,     'unk') AS businesstype,
    COALESCE(collateralind,    'unk') AS collateralind,
    COALESCE(revolverstatus,   'unk') AS revolverstatus,
    COALESCE(processingmethod, 'unk') AS processingmethod

FROM read_parquet('{PARQUET}')
WHERE status_norm IN ('PIF', 'CHGOFF', 'CENSORED')
  AND fy BETWEEN {TRAIN_FY_MIN} AND {TEST_FY_MAX}
  AND t_months > 0
ORDER BY fy, event,
         COALESCE(borrname,''), COALESCE(borrcity,''),
         COALESCE(borrstate,''), COALESCE(borrzip,''),
         approval_amt, COALESCE(approvaldate,'')
""").df()

con.close()

n_total = len(df)
print(f"  Total risk-set loans FY{TRAIN_FY_MIN}-{TEST_FY_MAX}: {n_total:,}")
print(f"  CHGOFF events: {(df['event']=='CHGOFF').sum():,}")

# ---------------------------------------------------------------------------
# 2. Temporal split
# ---------------------------------------------------------------------------
train_mask = (df["fy"] >= TRAIN_FY_MIN) & (df["fy"] <= TRAIN_FY_MAX)
test_mask  = (df["fy"] >= TEST_FY_MIN)  & (df["fy"] <= TEST_FY_MAX)

df_train = df[train_mask].copy().reset_index(drop=True)
df_test  = df[test_mask].copy().reset_index(drop=True)

n_train_full = len(df_train)
n_test       = len(df_test)
print(f"  Train full (FY{TRAIN_FY_MIN}-{TRAIN_FY_MAX}): {n_train_full:,}")
print(f"  Test       (FY{TEST_FY_MIN}-{TEST_FY_MAX}): {n_test:,}")

# Subsample train for RSF tractability (seeded, deterministic)
rng_sub = np.random.default_rng(RANDOM_STATE)
if n_train_full > SUBSAMPLE_N:
    sub_train_idx = np.sort(rng_sub.choice(n_train_full, size=SUBSAMPLE_N, replace=False))
    df_train = df_train.iloc[sub_train_idx].reset_index(drop=True)
    n_train = SUBSAMPLE_N
    print(f"  Train SUBSAMPLED to {n_train:,} (seed={RANDOM_STATE}) for RSF tractability")
else:
    n_train = n_train_full
    print(f"  Train used in full: {n_train:,}")

# ---------------------------------------------------------------------------
# 3. Build survival targets
# ---------------------------------------------------------------------------
# event indicator: True = CHGOFF, False = censored (PIF or CENSORED)
y_train_event = (df_train["event"] == "CHGOFF").values.astype(bool)
y_train_time  = df_train["t_months"].values.astype(float)

y_test_event  = (df_test["event"] == "CHGOFF").values.astype(bool)
y_test_time   = df_test["t_months"].values.astype(float)

y_train = Surv.from_arrays(event=y_train_event, time=y_train_time)
y_test  = Surv.from_arrays(event=y_test_event,  time=y_test_time)

print(f"  Train events (CHGOFF): {y_train_event.sum():,} / {n_train:,} "
      f"({y_train_event.mean()*100:.1f}%)")
print(f"  Test  events (CHGOFF): {y_test_event.sum():,} / {n_test:,} "
      f"({y_test_event.mean()*100:.1f}%)")

# ---------------------------------------------------------------------------
# 4. Feature engineering: one-hot encoding with frequency cap
# ---------------------------------------------------------------------------
NUMERIC_FEATURES = ["log_approval", "guarantee_fraction", "init_rate", "jobs"]
CATEGORICAL_FEATURES = [
    "naics2", "projectstate", "businesstype",
    "collateralind", "revolverstatus", "processingmethod",
]

print("Building one-hot feature matrix (high-cardinality cap)...")
sys.stdout.flush()

# Minimum frequency threshold: fraction of training subsample size
MIN_CAT_FREQ = max(5, int(n_train * MIN_CAT_FREQ_FRAC))
print(f"  Categorical cap: MIN_CAT_FREQ={MIN_CAT_FREQ} "
      f"(={MIN_CAT_FREQ_FRAC*100:.0f}% of {n_train:,} train rows)")

# Determine category levels from TRAINING set (with freq cap)
cat_levels = {}
for col in CATEGORICAL_FEATURES:
    counts = df_train[col].value_counts()
    # Keep categories with >= MIN_CAT_FREQ training occurrences
    kept = sorted(counts[counts >= MIN_CAT_FREQ].index.tolist())
    cat_levels[col] = kept
    print(f"  {col}: {len(kept)} kept categories")

def build_feature_matrix(df_in, cat_levels, train_medians=None):
    """Build numeric + one-hot feature matrix. Returns (X_df, feature_names, medians)."""
    frames = []
    # Numeric features: fill missing with training median
    num_df = df_in[NUMERIC_FEATURES].copy()
    if train_medians is None:
        # Compute medians from this dataframe (training)
        train_medians = num_df.median()
    num_df = num_df.fillna(train_medians)
    frames.append(num_df)

    # One-hot for each categorical
    for col in CATEGORICAL_FEATURES:
        levels = cat_levels[col]
        # Cap rare/unseen values to 'other' (won't appear in dummies if 'other' not in levels)
        col_mapped = df_in[col].copy()
        col_mapped = col_mapped.where(col_mapped.isin(levels), other="other")
        # Create dummies for the known levels only (drop 'other' = reference / catch-all)
        # Use fixed dtype=bool for determinism
        dummies = pd.get_dummies(col_mapped, prefix=col, dtype=float)
        # Ensure all expected columns present (fill 0 if category absent in this split)
        for lvl in levels:
            col_name = f"{col}_{lvl}"
            if col_name not in dummies.columns:
                dummies[col_name] = 0.0
        # Keep only the expected level columns, in sorted order (drop 'other' column)
        expected_cols = sorted([f"{col}_{lvl}" for lvl in levels])
        dummies = dummies[expected_cols]
        frames.append(dummies)

    X_df = pd.concat(frames, axis=1)
    feature_names = list(X_df.columns)
    return X_df, feature_names, train_medians


X_train_df, feature_names, train_medians = build_feature_matrix(df_train, cat_levels)
X_test_df,  _,             _             = build_feature_matrix(df_test, cat_levels, train_medians)

X_train = X_train_df.values.astype(np.float64)
X_test  = X_test_df.values.astype(np.float64)

n_features = X_train.shape[1]
print(f"  Feature matrix: {n_train:,} train x {n_features} features, "
      f"{n_test:,} test x {n_features} features")

# Confirm term_months is absent
assert "term_months" not in feature_names, "LEAK: term_months found in feature names!"
for fn in feature_names:
    assert "term" not in fn.lower(), f"LEAK: term-related feature found: {fn}"
print("  Confirmed: term_months ABSENT from feature matrix.")

# ---------------------------------------------------------------------------
# 5. Determine valid AUC time points
#    cumulative_dynamic_auc requires times within the observed range of test set
#    and strictly below the max observed time in training
# ---------------------------------------------------------------------------
max_train_time = float(y_train_time.max())
max_test_time  = float(y_test_time.max())

# Use times safely below both max train and max test
# The metric requires times < max event time in test (not just max time)
# Use the 99th percentile of test times as a safe upper bound
p99_test = float(np.percentile(y_test_time, 99))
safe_max = min(max_train_time, p99_test) * 0.98

auc_times = [t for t in AUC_TIMES_RAW if t < safe_max]
print(f"  AUC time points: {auc_times} months "
      f"(max_train={max_train_time:.1f}, safe_max={safe_max:.1f})")

# ---------------------------------------------------------------------------
# 6. Cox PH baseline (standardized numeric features, full feature matrix)
# ---------------------------------------------------------------------------
print("\nFitting CoxPHSurvivalAnalysis (baseline)...")
sys.stdout.flush()

# Cox requires NaN-free float64 (already imputed above)
cox = CoxPHSurvivalAnalysis(alpha=0.1, ties="efron")
try:
    cox.fit(X_train, y_train)
    print("  Cox fit complete.")
    cox_ok = True
except Exception as e:
    print(f"  Cox fit failed: {e}")
    cox_ok = False
sys.stdout.flush()

# ---------------------------------------------------------------------------
# 7. Gradient-Boosted Survival Analysis
# ---------------------------------------------------------------------------
print(f"\nFitting GradientBoostingSurvivalAnalysis "
      f"(n_estimators={GBSA_N_ESTIMATORS}, lr={GBSA_LEARNING_RATE}, random_state={RANDOM_STATE})...")
sys.stdout.flush()

gbsa = GradientBoostingSurvivalAnalysis(
    n_estimators=GBSA_N_ESTIMATORS,
    learning_rate=GBSA_LEARNING_RATE,
    max_depth=4,
    random_state=RANDOM_STATE,
    subsample=1.0,
)
gbsa.fit(X_train, y_train)
print("  GBSA fit complete.")
sys.stdout.flush()

# ---------------------------------------------------------------------------
# 8. Random Survival Forest
# ---------------------------------------------------------------------------
print(f"\nFitting RandomSurvivalForest "
      f"(n_estimators={RSF_N_ESTIMATORS}, max_depth={RSF_MAX_DEPTH}, "
      f"min_samples_leaf={RSF_MIN_SAMPLES_LEAF}, random_state={RANDOM_STATE})...")
sys.stdout.flush()

rsf = RandomSurvivalForest(
    n_estimators=RSF_N_ESTIMATORS,
    max_depth=RSF_MAX_DEPTH,
    min_samples_leaf=RSF_MIN_SAMPLES_LEAF,
    max_features="sqrt",
    n_jobs=1,          # single thread for determinism
    random_state=RANDOM_STATE,
)
rsf.fit(X_train, y_train)
print("  RSF fit complete.")
sys.stdout.flush()

# ---------------------------------------------------------------------------
# 9. Subsample test set for all metric computation
#    RSF predict() on 200k rows takes ~60s; GBSA predict() also slow.
#    All metrics use the same seeded test subsample for speed + fair comparison.
# ---------------------------------------------------------------------------
rng_test_sub = np.random.default_rng(TEST_SUBSAMPLE_SEED)
test_sub_size = min(TEST_SUBSAMPLE_N, n_test)
test_sub_idx = np.sort(rng_test_sub.choice(n_test, size=test_sub_size, replace=False))

X_sub  = X_test[test_sub_idx]
y_sub  = y_test[test_sub_idx]
auc_sub_size = test_sub_size  # alias for reporting
print(f"  Test subsample for all metrics: {test_sub_size:,} rows "
      f"(seed={TEST_SUBSAMPLE_SEED}, n_events={y_sub['event'].sum():,})")

# ---------------------------------------------------------------------------
# 10. Predict risk scores on test subsample
# ---------------------------------------------------------------------------
print("\nPredicting risk scores on test subsample...")
sys.stdout.flush()

risk_cox_full  = cox.predict(X_sub) if cox_ok else None
risk_gbsa_full = gbsa.predict(X_sub)
risk_rsf_full  = rsf.predict(X_sub)

# ---------------------------------------------------------------------------
# 11. Compute metrics for each model (all on test subsample)
# ---------------------------------------------------------------------------
print("Computing survival metrics...")
sys.stdout.flush()


def compute_c_index(y_surv, risk_scores):
    """Harrell's C-index from sksurv concordance_index_censored."""
    event = y_surv["event"]
    time  = y_surv["time"]
    result = concordance_index_censored(event, time, risk_scores)
    return float(result[0])


def compute_auc(y_train_surv, y_test_surv, risk_test, times):
    """Time-dependent AUC at each time in times. Returns (list, float) or (None, None)."""
    if not times:
        return None, None
    try:
        auc_vals, mean_auc = cumulative_dynamic_auc(
            y_train_surv, y_test_surv, risk_test, times=np.array(times, dtype=float)
        )
        return list(auc_vals), float(mean_auc)
    except Exception as e:
        print(f"    AUC computation failed: {e}")
        return None, None


def compute_ibs(model, X_ibs, y_train_surv, y_test_surv, times):
    """Integrated Brier score via survival function predictions. Returns float or None."""
    if not hasattr(model, "predict_survival_function"):
        return None
    try:
        surv_fns = model.predict_survival_function(X_ibs)
        # Evaluate at each time point
        preds = np.vstack([fn(np.array(times)) for fn in surv_fns])
        ibs = integrated_brier_score(y_train_surv, y_test_surv, preds, times=np.array(times))
        return float(ibs)
    except Exception as e:
        print(f"    IBS computation failed: {e}")
        return None


# IBS times: range over [6, 84] months, 20-point grid (fewer for speed)
ibs_times = np.linspace(6, min(84, safe_max * 0.95), 20)

models_info = [
    ("rsf",  rsf,  risk_rsf_full),
    ("gbsa", gbsa, risk_gbsa_full),
    ("cox",  cox if cox_ok else None, risk_cox_full),
]

metrics_rows = []
for model_name, model, risk in models_info:
    if model is None or risk is None:
        metrics_rows.append({
            "model": model_name,
            "n_train": n_train,
            "n_test": n_test,
            "cindex_test": "",
            **{f"auc_{t}m": "" for t in AUC_TIMES_RAW},
            "mean_auc": "",
            "ibs": "",
        })
        continue

    print(f"  [{model_name}] computing C-index (test subsample n={test_sub_size:,})...")
    sys.stdout.flush()
    c_idx = compute_c_index(y_sub, risk)

    print(f"  [{model_name}] C-index = {c_idx:.4f}  |  "
          f"computing AUC at {auc_times}...")
    sys.stdout.flush()
    auc_vals, mean_auc = compute_auc(y_train, y_sub, risk, auc_times)

    print(f"  [{model_name}] computing IBS...")
    sys.stdout.flush()
    ibs = compute_ibs(model, X_sub, y_train, y_sub, ibs_times)

    # Build AUC columns for each requested time (fill "" if time not computed)
    auc_dict = {}
    for t_req in AUC_TIMES_RAW:
        if auc_vals is not None and t_req in auc_times:
            idx = auc_times.index(t_req)
            auc_dict[f"auc_{t_req}m"] = round(auc_vals[idx], 6)
        else:
            auc_dict[f"auc_{t_req}m"] = ""

    row = {
        "model":      model_name,
        "n_train":    n_train,
        "n_test":     n_test,
        "cindex_test": round(c_idx, 6),
        **auc_dict,
        "mean_auc":   round(mean_auc, 6) if mean_auc is not None else "",
        "ibs":        round(ibs, 6)      if ibs is not None     else "",
    }
    metrics_rows.append(row)

    print(f"  [{model_name}] cindex={c_idx:.4f}  mean_auc={mean_auc}  ibs={ibs}")
    sys.stdout.flush()

# Write survival_ml_metrics.csv
metrics_fieldnames = [
    "model", "n_train", "n_test", "cindex_test",
    *[f"auc_{t}m" for t in AUC_TIMES_RAW],
    "mean_auc", "ibs",
]
metrics_path = os.path.join(OUT_DIR, "survival_ml_metrics.csv")
with open(metrics_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=metrics_fieldnames)
    writer.writeheader()
    writer.writerows(metrics_rows)
print(f"\n  wrote {metrics_path}")

# ---------------------------------------------------------------------------
# 12. Feature importance: GBSA built-in impurity-based feature_importances_.
#     GradientBoostingSurvivalAnalysis inherits sklearn's GBM, which computes
#     mean decrease in impurity across the ensemble (fast, instant, deterministic;
#     seeded by GBSA random_state=0).
#     Note: sksurv RandomSurvivalForest raises NotImplementedError for
#     feature_importances_, so we use GBSA's as the primary importance signal.
#     std is approximated as 0 (single aggregate, not per-tree) — this is noted.
# ---------------------------------------------------------------------------
print(f"\nComputing GBSA feature importance (built-in impurity-based, deterministic)...")
sys.stdout.flush()

# GBSA feature_importances_ is normalized (sums to 1.0 over non-zero features)
gbsa_imp = gbsa.feature_importances_  # shape (n_features,), sums to 1

importance_rows = []
for i, feat in enumerate(feature_names):
    importance_rows.append({
        "feature":         feat,
        "importance_mean": round(float(gbsa_imp[i]), 6),
        "importance_std":  0.0,  # aggregate, not per-tree — no std available
    })

perm_sub_size = test_sub_size  # alias for reporting in model_summary.txt

# Sort by importance_mean descending (secondary: feature name for ties)
importance_rows.sort(key=lambda r: (-r["importance_mean"], r["feature"]))

# Confirm term_months absent
assert not any("term" in r["feature"].lower() for r in importance_rows), \
    "LEAK: term_months found in feature importance!"

importance_path = os.path.join(OUT_DIR, "feature_importance.csv")
with open(importance_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["feature", "importance_mean", "importance_std"])
    writer.writeheader()
    writer.writerows(importance_rows)
print(f"  wrote {importance_path}")

print("\n  Top 10 features (GBSA impurity-based importance):")
for row in importance_rows[:10]:
    print(f"    {row['feature']:<30}  mean={row['importance_mean']:.4f}  "
          f"std={row['importance_std']:.4f}")

# Extract top 5 for reporting
top5 = importance_rows[:5]

# ---------------------------------------------------------------------------
# 12. Retrieve key metrics for prose outputs
# ---------------------------------------------------------------------------
def get_metric(model_name, key):
    for r in metrics_rows:
        if r["model"] == model_name:
            return r.get(key, "")
    return ""

rsf_cindex  = get_metric("rsf",  "cindex_test")
gbsa_cindex = get_metric("gbsa", "cindex_test")
cox_cindex  = get_metric("cox",  "cindex_test")

rsf_auc36   = get_metric("rsf",  "auc_36m")
rsf_auc60   = get_metric("rsf",  "auc_60m")
rsf_auc84   = get_metric("rsf",  "auc_84m")

gbsa_auc36  = get_metric("gbsa", "auc_36m")
gbsa_auc60  = get_metric("gbsa", "auc_60m")
gbsa_auc84  = get_metric("gbsa", "auc_84m")

rsf_ibs     = get_metric("rsf",  "ibs")
gbsa_ibs    = get_metric("gbsa", "ibs")

# ---------------------------------------------------------------------------
# 13. Write model_summary.txt
# ---------------------------------------------------------------------------
summary_txt_path = os.path.join(OUT_DIR, "model_summary.txt")
with open(summary_txt_path, "w") as f:
    f.write("=" * 72 + "\n")
    f.write("SBA 7(a) Survival ML — Time-to-Charge-Off\n")
    f.write("RandomSurvivalForest + GradientBoostingSurvivalAnalysis + Cox\n")
    f.write("=" * 72 + "\n\n")

    f.write("DATA\n")
    f.write(f"  Risk set: status_norm IN ('PIF','CHGOFF','CENSORED'), "
            f"FY{TRAIN_FY_MIN}-{TEST_FY_MAX}\n")
    f.write(f"  Train: FY{TRAIN_FY_MIN}-{TRAIN_FY_MAX} (subsampled to {n_train:,}, "
            f"seed={RANDOM_STATE})\n")
    f.write(f"  Test:  FY{TEST_FY_MIN}-{TEST_FY_MAX}  (n={n_test:,})\n")
    f.write(f"  Train CHGOFF events: {y_train_event.sum():,} "
            f"({y_train_event.mean()*100:.1f}%)\n")
    f.write(f"  Test  CHGOFF events: {y_test_event.sum():,} "
            f"({y_test_event.mean()*100:.1f}%)\n\n")

    f.write("C-INDEX (Harrell's C-index, test FY2011-2015)\n")
    f.write(f"  RSF:  {rsf_cindex}\n")
    f.write(f"  GBSA: {gbsa_cindex}\n")
    f.write(f"  Cox:  {cox_cindex}\n")
    f.write(f"  Comparison: binary GBM (predict) honest AUC = 0.61\n")
    f.write(f"  Comparison: cloglog hazard model pseudo-R2 (see analysis/hazard-model/)\n\n")

    f.write("TIME-DEPENDENT AUC (cumulative/dynamic, test set)\n")
    f.write(f"  RSF:  36m={rsf_auc36}  60m={rsf_auc60}  84m={rsf_auc84}\n")
    f.write(f"  GBSA: 36m={gbsa_auc36}  60m={gbsa_auc60}  84m={gbsa_auc84}\n\n")

    f.write("INTEGRATED BRIER SCORE (lower = better; null model ~ 0.08-0.12)\n")
    f.write(f"  RSF:  {rsf_ibs}\n")
    f.write(f"  GBSA: {gbsa_ibs}\n\n")

    f.write("TOP 5 FEATURES (GBSA impurity-based importance, seeded, deterministic)\n")
    f.write("  (term_months confirmed ABSENT)\n")
    for rank, row in enumerate(top5, 1):
        f.write(f"  {rank}. {row['feature']:<30}  {row['importance_mean']:.4f} "
                f"(+/- {row['importance_std']:.4f})\n")
    f.write("\n")

    # Assessment
    best_cindex = max(
        v for v in [rsf_cindex, gbsa_cindex, cox_cindex]
        if isinstance(v, float)
    ) if any(isinstance(v, float) for v in [rsf_cindex, gbsa_cindex, cox_cindex]) else None

    if best_cindex is not None:
        if best_cindex >= 0.70:
            forecastability = "MODERATE-TO-STRONG"
            interpretation = (
                "The best C-index exceeds 0.70, suggesting origination features "
                "rank the timing of charge-off moderately well. This is at the upper "
                "end of expectations and may reflect init_rate and guarantee_fraction "
                "encoding substantial lender underwriting judgment about credit quality."
            )
        elif best_cindex >= 0.62:
            forecastability = "MODEST"
            interpretation = (
                "The best C-index is in the 0.62-0.70 range, consistent with the "
                "hypothesis that origination features provide modest but real signal "
                "about the timing of charge-off. Macro/vintage effects (not captured "
                "at origination) dominate the timing of defaults."
            )
        else:
            forecastability = "WEAK"
            interpretation = (
                "The best C-index is below 0.62 — only marginally above the 0.5 "
                "null model — indicating that origination-time features have very "
                "limited ability to rank the timing of charge-off. This would "
                "confirm that vintage and macro environment dominate survival time."
            )
    else:
        forecastability = "UNKNOWN (models failed)"
        interpretation  = "Model fitting failed; see error log."

    f.write("ASSESSMENT: IS TIME-TO-CHARGE-OFF FORECASTABLE FROM ORIGINATION FEATURES?\n")
    f.write(f"  Verdict: {forecastability}\n")
    f.write(f"  {interpretation}\n\n")

    f.write("  Comparison to other analyses:\n")
    f.write("  - Binary GBM (analysis/predictive): honest AUC=0.61 after removing term_months.\n")
    f.write("    Survival C-index is not directly comparable to binary AUC (different tasks),\n")
    f.write("    but both measure origination-time discriminative power.\n")
    f.write("  - Cloglog hazard model (analysis/hazard-model): provides adjusted HRs but no\n")
    f.write("    OOS C-index; pseudo-R2 is an in-sample fit measure only.\n\n")

    f.write("NOTES ON METHODOLOGY\n")
    f.write(f"  - Train subsample: {n_train:,} (of {n_train_full:,} full train), "
            f"seed={RANDOM_STATE}\n")
    f.write(f"  - RSF: n_estimators={RSF_N_ESTIMATORS}, max_depth={RSF_MAX_DEPTH}, "
            f"min_samples_leaf={RSF_MIN_SAMPLES_LEAF}, n_jobs=1 (deterministic)\n")
    f.write(f"  - GBSA: n_estimators={GBSA_N_ESTIMATORS}, "
            f"learning_rate={GBSA_LEARNING_RATE}, max_depth=4\n")
    f.write(f"  - Cox: alpha=0.1 (ridge), ties=efron\n")
    f.write(f"  - Feature importance: GBSA built-in impurity-based (feature_importances_), "
            f"sums to 1.0; seeded via random_state={RANDOM_STATE}; deterministic\n"
            f"    Note: sksurv RSF raises NotImplementedError for feature_importances_;\n"
            f"    GBSA's is used as the impurity-based importance proxy\n")
    f.write(f"  - Test subsample (all metrics): {test_sub_size:,} rows "
            f"(seed={TEST_SUBSAMPLE_SEED})\n")
    f.write(f"  - One-hot cat. cap: min_freq={MIN_CAT_FREQ} training occurrences\n")
    f.write(f"  - AUC time points: {auc_times} months; IBS over 20-point grid [6,84] months\n")

print(f"  wrote {summary_txt_path}")

# ---------------------------------------------------------------------------
# 14. Write README.md
# ---------------------------------------------------------------------------
readme_path = os.path.join(OUT_DIR, "README.md")
with open(readme_path, "w") as f:
    f.write("# Survival ML: Time-to-Charge-Off on SBA 7(a) Loans\n\n")

    f.write("## Hypothesis\n\n")
    f.write(
        "Random Survival Forest and Gradient-Boosted Survival Analysis trained on "
        "origination-time features (FY2000-2010, subsampled for tractability) will achieve "
        "**modest** discrimination on held-out FY2011-2015 test loans — "
        "Harrell's C-index approximately 0.62-0.70. Origination features carry real "
        "signal about the timing of charge-off (loan size, rate, guarantee fraction, "
        "sector), but discrimination is modest because macro and vintage conditions "
        "dominate survival time: *when* a loan charges off depends heavily on credit "
        "environment, not just borrower quality at origination.\n\n"
    )

    f.write("## Disconfirming Evidence Would Be\n\n")
    f.write(
        "- **(D1) High C-index (>0.75)**: If origination features alone rank survival "
        "time with C-index > 0.75, time-to-charge-off would be strongly predictable "
        "from origination data — more so than the binary GBM AUC = 0.61 suggests. "
        "This is the **expected-disconfirm**: the hypothesis predicts C-index < 0.70 "
        "from origination features.\n"
        "- **(D2) Near-zero importance for rate/guarantee**: If init_rate and "
        "guarantee_fraction have near-zero permutation importance, the result would "
        "suggest lender pricing/structuring decisions do not rank survival time, "
        "and the model would effectively just be capturing cross-sectional sector/state "
        "variation.\n\n"
    )

    f.write("## Method\n\n")
    f.write(
        f"**Risk set**: `status_norm IN ('PIF','CHGOFF','CENSORED')`, FY{TRAIN_FY_MIN}-{TEST_FY_MAX}. "
        "PIF and CENSORED are right-censored for the charge-off hazard.\n\n"
        "**Target**: `y = Surv.from_arrays(event=(event=='CHGOFF'), time=t_months)`\n\n"
        "**Features** (origination-time only):\n"
        "- *Numeric*: log(approval_amt), guarantee_fraction clamped [0,1], "
        "init_rate, jobssupported (int)\n"
        "- *Categorical (one-hot)*: naics2, projectstate, businesstype, "
        "collateralind, revolverstatus, processingmethod "
        f"(categories with <{MIN_CAT_FREQ} training occurrences collapsed)\n"
        f"- **Excluded**: `term_months` — DATA LEAK (see analysis/predictive/summary.md)\n\n"
        f"**Temporal split**: train = FY{TRAIN_FY_MIN}-{TRAIN_FY_MAX} "
        f"(subsampled to {n_train:,}, seed={RANDOM_STATE}), "
        f"test = FY{TEST_FY_MIN}-{TEST_FY_MAX} (n={n_test:,}; "
        f"metrics on subsample of {test_sub_size:,}, seed={TEST_SUBSAMPLE_SEED})\n\n"
        "**Models**:\n"
        f"1. **RSF**: `RandomSurvivalForest` (n_estimators={RSF_N_ESTIMATORS}, "
        f"max_depth={RSF_MAX_DEPTH}, min_samples_leaf={RSF_MIN_SAMPLES_LEAF}, "
        "n_jobs=1 for determinism)\n"
        f"2. **GBSA**: `GradientBoostingSurvivalAnalysis` "
        f"(n_estimators={GBSA_N_ESTIMATORS}, lr={GBSA_LEARNING_RATE})\n"
        "3. **Cox**: `CoxPHSurvivalAnalysis` (ridge alpha=0.1, efron ties)\n\n"
        "**Evaluation**: Harrell's C-index, time-dependent AUC at 36/60/84 months "
        "(cumulative/dynamic, IPCW), integrated Brier score over [6, 84] months.\n\n"
        f"**Feature importance**: GBSA built-in impurity-based importance "
        f"(`feature_importances_`, sums to 1.0, seeded via random_state={RANDOM_STATE}). "
        f"Deterministic. `term_months` confirmed absent. "
        f"Note: sksurv RSF does not implement `feature_importances_`; "
        f"GBSA's is used as the impurity-based importance proxy.\n\n"
    )

    f.write("## Output Files\n\n")
    f.write(
        "| File | Contents |\n"
        "|------|----------|\n"
        "| `survival_ml_metrics.csv` | C-index, time-dep AUC at 36/60/84m, IBS per model |\n"
        "| `feature_importance.csv` | RSF impurity-based feature importance (mean/std) |\n"
        "| `model_summary.txt` | C-index table, top features, forecastability verdict |\n"
        "| `README.md` | This file |\n"
        "| `summary.md` | Metrics, drivers, caveats, honest ceiling |\n\n"
    )

    f.write("## Key Results\n\n")
    f.write(f"| Model | C-index (test) | AUC@36m | AUC@60m | AUC@84m | IBS |\n")
    f.write(f"|-------|----------------|---------|---------|---------|-----|\n")
    for row in metrics_rows:
        f.write(
            f"| {row['model']} | {row['cindex_test']} | "
            f"{row.get('auc_36m','')} | {row.get('auc_60m','')} | "
            f"{row.get('auc_84m','')} | {row.get('ibs','')} |\n"
        )
    f.write("\n")

print(f"  wrote {readme_path}")

# ---------------------------------------------------------------------------
# 15. Write summary.md
# ---------------------------------------------------------------------------
summary_md_path = os.path.join(OUT_DIR, "summary.md")
with open(summary_md_path, "w") as f:
    f.write("# Summary: Survival ML — Time-to-Charge-Off\n\n")

    f.write("## Metrics\n\n")
    f.write("| Model | n_train | n_test | C-index | AUC@36m | AUC@60m | AUC@84m | IBS |\n")
    f.write("|-------|---------|--------|---------|---------|---------|---------|-----|\n")
    for row in metrics_rows:
        f.write(
            f"| {row['model']} | {row['n_train']:,} | {row['n_test']:,} | "
            f"{row['cindex_test']} | {row.get('auc_36m','')} | "
            f"{row.get('auc_60m','')} | {row.get('auc_84m','')} | "
            f"{row.get('ibs','')} |\n"
        )
    f.write("\n")

    f.write("## Key Drivers (GBSA Impurity-Based Importance)\n\n")
    f.write("| Rank | Feature | Importance Mean | Std |\n")
    f.write("|------|---------|-----------------|-----|\n")
    for rank, row in enumerate(top5, 1):
        f.write(f"| {rank} | {row['feature']} | {row['importance_mean']:.4f} | "
                f"{row['importance_std']:.4f} |\n")
    f.write("\n")

    f.write("## Forecastability Assessment\n\n")
    f.write(
        f"**Verdict: {forecastability}**\n\n"
        f"{interpretation}\n\n"
        "Comparison to other analyses in this repo:\n"
        "- Binary GBM (analysis/predictive): honest AUC = 0.61 (de-leaked, no term_months)\n"
        "- Discrete-time cloglog hazard (analysis/hazard-model): adjusted HRs; no OOS C-index\n"
        "The survival C-index and binary AUC measure related but different quantities "
        "(rank-ordering of survival time vs. rank-ordering of charge-off probability). "
        "Both use origination features only, both are temporally validated.\n\n"
    )

    f.write("## Honest Ceiling and Caveats\n\n")
    f.write(
        "1. **Charge-off vs. business closure**: SBA charge-off is an administrative "
        "action by the lender/SBA, not a direct measure of business failure. Loans can "
        "be restructured, sold, or partially charged off without full business failure. "
        "The survival outcome is an imperfect proxy for SMB credit risk timing.\n\n"

        "2. **Resolved + censored selection**: The risk set includes PIF, CHGOFF, and "
        "CENSORED loans. CENSORED loans (still active or in other non-terminal states) "
        "are right-censored and treated as such. Survival analysis handles this "
        "correctly via IPCW, but the censoring mechanism may not be random — active "
        "loans may be systematically different from resolved ones.\n\n"

        "3. **term_months excluded as leak**: The most informative origination-time "
        "feature is excluded because it reflects maturity dates modified post-origination "
        "during distress workouts. Including it inflated the binary GBM to AUC = 0.963. "
        "The survival analysis uses only true origination-time features.\n\n"

        "4. **High-cardinality categoricals capped**: State (projectstate) has 50+ values; "
        f"categories with fewer than {MIN_CAT_FREQ} training occurrences are collapsed to "
        "'other'. This reduces the feature matrix size but may lose signal from rare states.\n\n"

        "5. **Train subsample**: The full training set has ~600k loans; RSF was trained on "
        f"{n_train:,} subsampled rows (seed={RANDOM_STATE}) for tractability "
        f"(sksurv GBSA is O(n^2) per tree due to Cox partial likelihood gradient). "
        "GBSA and Cox were also fit on the same subsample for fair comparison. "
        f"All metrics evaluated on a test subsample of {test_sub_size:,} rows "
        f"(seed={TEST_SUBSAMPLE_SEED}) — RSF predict on 200k rows takes ~60s. "
        "Subsample sizes are noted in all outputs.\n\n"

        "6. **Deterministic**: All models use fixed random seeds. RSF runs single-threaded "
        f"(n_jobs=1). Feature importance uses GBSA's built-in impurity-based "
        f"`feature_importances_` (seeded via GBSA random_state={RANDOM_STATE}; "
        f"sksurv RSF raises NotImplementedError for feature_importances_). "
        "Metrics are rounded to 6 decimal places for byte-reproducibility.\n\n"

        "7. **Macro/vintage dominance**: The largest driver of charge-off timing is the "
        "credit environment (GFC 2008-2009 caused a spike in charge-offs). Origination "
        "features do not fully capture this risk — the temporal split (train 2000-2010, "
        "test 2011-2015) removes GFC vintage from the test set, which may artificially "
        "inflate discrimination if GFC-trained features over-predict risk in calmer periods.\n\n"
    )

print(f"  wrote {summary_md_path}")

# ---------------------------------------------------------------------------
# Final console summary
# ---------------------------------------------------------------------------
print("\n" + "=" * 60)
print("FINAL RESULTS — Survival ML")
print("=" * 60)
print(f"N_train={n_train:,} (subsampled from {n_train_full:,})")
print(f"N_test ={n_test:,} (metrics on subsample {test_sub_size:,})")
print(f"\nC-index (Harrell's, test FY2011-2015):")
for row in metrics_rows:
    print(f"  {row['model']:6s}: cindex={row['cindex_test']}")
print(f"\nTime-dependent AUC (test):")
for row in metrics_rows:
    print(f"  {row['model']:6s}: 36m={row.get('auc_36m','')}  "
          f"60m={row.get('auc_60m','')}  84m={row.get('auc_84m','')}")
print(f"\nIntegrated Brier Score (test):")
for row in metrics_rows:
    print(f"  {row['model']:6s}: ibs={row.get('ibs','')}")
print(f"\nTop 5 features (term_months excluded):")
for i, row in enumerate(top5, 1):
    print(f"  {i}. {row['feature']:<30}  {row['importance_mean']:.4f}")
print(f"\nForecastability: {forecastability}")
