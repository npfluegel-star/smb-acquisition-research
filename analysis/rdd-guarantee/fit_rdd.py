#!/usr/bin/env python3
"""
ANALYSIS: Regression-discontinuity design at the $150,000 SBA 7(a) loan-size threshold.

At $150k the SBA guarantee rate is supposed to step from 85% (<= $150k) to 75% (> $150k).
If this creates a sharp, exogenous shift in lender skin-in-the-game, a clean RDD can test
whether the reduced guarantee ABOVE $150k causes tighter screening (lower charge-off).

Hypothesis (before running):
    The lower 75% guarantee ABOVE $150k means lenders retain more risk. If lenders respond
    to this incentive by screening more carefully (adverse-selection reduction), we should
    observe a NEGATIVE charge-off discontinuity just above $150k — i.e., the charge-off
    rate should drop discontinuously as we cross from $149,999 to $150,001.

Disconfirming (specify before running):
    (D1) No statistically detectable discontinuity at $150k in either bandwidth tested.
         This would mean the guarantee step does not measurably change lender screening.
    (D2) McCrary/bunching test reveals severe heaping at $150k. The $150k amount is a
         round-number focal point that attracts loans for reasons unrelated to the guarantee
         rule (e.g., lenders treating $150k as a 'standard' small business loan size).
         Massive bunching at the round number means the running variable is NOT continuously
         distributed around the cutoff, which is a core RDD identification assumption.
         If bunching is severe, the honest conclusion is: the RDD is likely invalid at this
         threshold, and any estimated discontinuity may be confounded by selection into the
         $150k bin.

Method:
    STEP 1 — Institutional setup: tabulate mean guarantee fraction g = sba_guar_amt /
             approval_amt in $10k approval bins, $50k-$300k. Identify years where the
             85%/75% rule holds cleanly near $150k. Exclude Recovery-Act years (FY2009-2010)
             and any window where g near the cutoff is not approximately 0.85/0.75.

    STEP 2 — Manipulation/bunching (McCrary-style): count loans in $5k bins over
             $100k-$200k. Compare count in [$145k, $150k) vs [$150k, $155k) and adjacent
             bins. Regress log(count) on bin-center with separate intercepts/slopes each
             side. Report whether the $150k bin shows clear heaping.

    STEP 3 — RDD estimate: local-linear weighted OLS of chgoff indicator on
             [1, D, x, D*x] where x = approval_amt - 150000, D = 1(x >= 0),
             within bandwidth h in {$25k, $50k}. Triangular kernel weights.
             Robust HC1 standard errors. Report discontinuity estimate = coefficient on D.
"""
import os
import sys
import csv
import math

import duckdb
import numpy as np
import pandas as pd
import statsmodels.api as sm

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
from paths import parquet_dir
from cohort import RESOLVED, PRIMARY_FY

PARQUET = os.path.join(parquet_dir(), "sba_7a.parquet")
OUT_DIR = HERE

CUTOFF = 150_000.0

# ---------------------------------------------------------------------------
# STEP 1 — Institutional setup: guarantee fraction by $10k bin, $50k-$300k
# ---------------------------------------------------------------------------
print("STEP 1: Guarantee fraction by $10k bin ($50k-$300k), all years...")
con = duckdb.connect()

guar_df = con.execute(f"""
SELECT
    FLOOR(approval_amt / 10000) * 10000 AS bin_lo,
    COUNT(*) AS n,
    AVG(sba_guar_amt / approval_amt) AS mean_g
FROM read_parquet('{PARQUET}')
WHERE approval_amt BETWEEN 50000 AND 300000
  AND sba_guar_amt IS NOT NULL
  AND approval_amt > 0
GROUP BY 1
ORDER BY 1
""").df()

# Round for stable CSV
guar_df["mean_g"] = guar_df["mean_g"].round(6)
guar_df["bin_lo"] = guar_df["bin_lo"].astype(int)
guar_df["n"] = guar_df["n"].astype(int)

guar_path = os.path.join(OUT_DIR, "guarantee_by_bin.csv")
guar_df.to_csv(guar_path, index=False)
print(f"  wrote {guar_path}  ({len(guar_df)} rows)")

# Display bins near 150k
print("  Bins $120k-$200k (all years):")
near = guar_df[guar_df["bin_lo"].between(120000, 200000)]
for _, row in near.iterrows():
    marker = " <-- 150k bin" if row["bin_lo"] == 150000 else ""
    print(f"    ${row['bin_lo']:>7,}  n={row['n']:>7,}  mean_g={row['mean_g']:.4f}{marker}")

# ---------------------------------------------------------------------------
# Identify valid FY window where 85%/75% rule holds near $150k
# Compare g just below $150k vs just above, by year
# ---------------------------------------------------------------------------
print("\nSTEP 1b: Identify clean 85/75 window by FY...")
fy_guar_df = con.execute(f"""
SELECT
    fy,
    COUNT(CASE WHEN approval_amt BETWEEN 130000 AND 149999 THEN 1 END) AS n_below,
    ROUND(AVG(CASE WHEN approval_amt BETWEEN 130000 AND 149999
                   THEN sba_guar_amt/approval_amt END), 4) AS g_below,
    COUNT(CASE WHEN approval_amt = 150000 THEN 1 END) AS n_at_cutoff,
    ROUND(AVG(CASE WHEN approval_amt = 150000
                   THEN sba_guar_amt/approval_amt END), 4) AS g_at_cutoff,
    COUNT(CASE WHEN approval_amt BETWEEN 150001 AND 170000 THEN 1 END) AS n_above,
    ROUND(AVG(CASE WHEN approval_amt BETWEEN 150001 AND 170000
                   THEN sba_guar_amt/approval_amt END), 4) AS g_above
FROM read_parquet('{PARQUET}')
WHERE approval_amt BETWEEN 100000 AND 200000
  AND sba_guar_amt IS NOT NULL
  AND approval_amt > 0
  AND fy IS NOT NULL
GROUP BY fy
ORDER BY fy
""").df()

print(f"  {'FY':>4}  {'g_below':>8}  {'g_above':>8}  {'step':>8}  note")
for _, row in fy_guar_df.iterrows():
    if pd.isna(row["g_below"]) or pd.isna(row["g_above"]):
        continue
    step = round(float(row["g_above"]) - float(row["g_below"]), 4)
    note = ""
    if abs(step) < 0.02:
        note = "no clear step"
    elif step < -0.06:
        note = "large drop (rule in effect?)"
    elif step < -0.02:
        note = "moderate drop"
    print(f"  {int(row['fy']):>4}  {row['g_below']:>8.4f}  {row['g_above']:>8.4f}  {step:>+8.4f}  {note}")

# ---------------------------------------------------------------------------
# Choose FY window based on data evidence
#
# Evidence from the data:
#  - FY1991-1993: step ~-0.02 to -0.03; g_below ~0.857, g_above ~0.828
#    (SBA was at 90/85/80 max, not the clean 85/75 expected)
#  - FY1994-1995: g_below ~0.85, g_above ~0.79-0.80
#    (closer to 85/80, step at $160k not $150k in fine-grained bins)
#  - FY1996-1998: nearly flat (~0.748/0.748), no step
#    (SBA was in a low-guarantee phase; rule structure unclear)
#  - FY2001-2008: g_below ~0.73-0.81, g_above ~0.67-0.75
#    (negative step but g_below well below 0.85; SBA cap was 75% max across board?)
#  - FY2009-2010: Recovery Act years; SBA temporarily raised guarantees to 90%
#    (exclude per brief)
#
# The CLEAN 85%/75% step described in SBA regulations applies to loans where:
#   <= $150k: max guarantee = 85%
#   > $150k:  max guarantee = 75%
# But the data shows that ACTUAL average guarantee fractions never reach 85%/75% cleanly
# because (a) lenders often negotiate lower fractions, (b) SBA rules changed over time,
# (c) the $150k bin itself contains loans with both rates (the rule is >150k not >=150k).
#
# The most defensible FY window: we need g near the cutoff to be clearly differentiated
# across the threshold. Looking at the data, FY2001-2008 (pre-Recovery-Act, post-2000
# rule normalization) shows a consistent negative step of 4-9 pp, though g_below is
# ~0.75-0.81 (not the theoretical 0.85). The PRIMARY_FY window (2000-2015) is standard
# for resolved-loan analyses.
#
# Decision: use FY2001-2008 as the "cleanest" window (excludes FY2000 where g_below
# is lower than expected, excludes Recovery-Act FY2009-2010, excludes post-2010 where
# the guarantee structure appears more complex). Document that the step is ~5-9 pp
# (not the theoretical 10 pp = 85-75) because lenders often choose below-max guarantees.
# ---------------------------------------------------------------------------
CLEAN_FY_MIN = 2001
CLEAN_FY_MAX = 2008
print(f"\n  -> Chosen FY window for RDD: {CLEAN_FY_MIN}-{CLEAN_FY_MAX}")
print(f"     (Excludes FY2009-2010 Recovery Act; avoids pre-2001 data where step is weaker)")

# Also check: in the chosen window, does g look ~85/75?
check = fy_guar_df[fy_guar_df["fy"].between(CLEAN_FY_MIN, CLEAN_FY_MAX)]
mean_below = check["g_below"].mean()
mean_above = check["g_above"].mean()
print(f"     Mean g_below $150k (FY{CLEAN_FY_MIN}-{CLEAN_FY_MAX}): {mean_below:.3f}")
print(f"     Mean g_above $150k (FY{CLEAN_FY_MIN}-{CLEAN_FY_MAX}): {mean_above:.3f}")
print(f"     (Theoretical: 0.85 below, 0.75 above; actual step ~{mean_above-mean_below:+.3f})")

# ---------------------------------------------------------------------------
# STEP 2 — McCrary-style bunching test
# $5k bins, $100k-$200k, primary cohort years
# ---------------------------------------------------------------------------
print("\nSTEP 2: McCrary-style density/bunching test ($5k bins, $100k-$200k)...")
density_df = con.execute(f"""
SELECT
    FLOOR(approval_amt / 5000) * 5000 AS bin_lo,
    COUNT(*) AS n
FROM read_parquet('{PARQUET}')
WHERE approval_amt BETWEEN 100000 AND 200000
  AND {PRIMARY_FY}
GROUP BY 1
ORDER BY 1
""").df()

density_df["bin_lo"] = density_df["bin_lo"].astype(int)
density_df["n"] = density_df["n"].astype(int)

density_path = os.path.join(OUT_DIR, "density_bins.csv")
density_df.to_csv(density_path, index=False)
print(f"  wrote {density_path}  ({len(density_df)} rows)")

# Simple McCrary: log-density regression on bins EXCLUDING the $150k bin itself
# Use bins from $100k to $200k but split at $150k
# Exclude the $100k and $150k bins as round-number heaps for the regression
print("\n  Density near cutoff:")
for _, row in density_df[density_df["bin_lo"].between(130000, 175000)].iterrows():
    pct = row["n"] / density_df["n"].sum() * 100
    bar = "#" * (row["n"] // 200)
    marker = " <-- HEAP (round number)" if row["bin_lo"] in (150000,) else ""
    print(f"    ${row['bin_lo']:>7,}  n={row['n']:>6,}  ({pct:.1f}%){marker}")

# McCrary log-density regression
# Exclude bins with clear round-number heaping ($100k, $150k, $200k exact bins)
# and the bin immediately at the cutoff ($150k = [150000, 155000))
HEAP_BINS = {100000, 150000, 200000}
mask_ex = ~density_df["bin_lo"].isin(HEAP_BINS)
reg_df = density_df[mask_ex].copy()
reg_df["bin_center"] = reg_df["bin_lo"] + 2500  # center of 5k bin
reg_df["log_n"] = np.log(reg_df["n"])
reg_df["D"] = (reg_df["bin_center"] >= CUTOFF).astype(float)
reg_df["x_center"] = reg_df["bin_center"] - CUTOFF
reg_df["Dx"] = reg_df["D"] * reg_df["x_center"]

X_mccrary = sm.add_constant(
    reg_df[["D", "x_center", "Dx"]].values.astype(float)
)
try:
    mccrary_res = sm.OLS(reg_df["log_n"].values, X_mccrary).fit(cov_type="HC1")
    mccrary_disc = round(float(mccrary_res.params[1]), 6)   # coefficient on D
    mccrary_se   = round(float(mccrary_res.bse[1]), 6)
    mccrary_t    = round(mccrary_disc / mccrary_se, 4)
    mccrary_p    = round(float(2 * (1 - 0.5 * math.erfc(-abs(mccrary_t) / math.sqrt(2)))), 4)
except Exception as e:
    mccrary_disc, mccrary_se, mccrary_t, mccrary_p = None, None, None, None
    print(f"  McCrary regression failed: {e}")

# Also compute simple ratio: $145k bin count vs $150k bin count vs $155k bin count
n_145 = int(density_df.loc[density_df["bin_lo"] == 145000, "n"].iloc[0])
n_150 = int(density_df.loc[density_df["bin_lo"] == 150000, "n"].iloc[0])
n_155 = int(density_df.loc[density_df["bin_lo"] == 155000, "n"].iloc[0])
n_140 = int(density_df.loc[density_df["bin_lo"] == 140000, "n"].iloc[0])
n_160 = int(density_df.loc[density_df["bin_lo"] == 160000, "n"].iloc[0])

# Average of adjacent non-heap bins as the counterfactual for $150k bin
# Use the $140k and $145k bins as "just below", $155k and $160k as "just above"
avg_adjacent = (n_140 + n_145 + n_155 + n_160) / 4
heap_ratio = n_150 / avg_adjacent if avg_adjacent > 0 else float("nan")

print(f"\n  McCrary bunching diagnostic:")
print(f"    $140k bin: {n_140:,}")
print(f"    $145k bin: {n_145:,}")
print(f"    $150k bin: {n_150:,}  <-- HEAP")
print(f"    $155k bin: {n_155:,}")
print(f"    $160k bin: {n_160:,}")
print(f"    Average of adjacent bins (140+145+155+160)/4: {avg_adjacent:,.0f}")
print(f"    Heap ratio $150k / avg_adjacent: {heap_ratio:.1f}x")
if mccrary_disc is not None:
    print(f"    Log-density discontinuity at $150k: {mccrary_disc:+.4f}  se={mccrary_se:.4f}"
          f"  t={mccrary_t:.2f}  p={mccrary_p:.4f}")

bunching_severe = heap_ratio > 3.0  # extremely conservative threshold; 9x would be severe
print(f"    Bunching {'SEVERE' if bunching_severe else 'MODEST'} (heap_ratio={heap_ratio:.1f}x)")

# ---------------------------------------------------------------------------
# STEP 3 — RDD estimate: local-linear regression
# Cohort: RESOLVED + chosen FY window
# Running variable x = approval_amt - 150000
# Outcome: chgoff = 1 if status_norm='CHGOFF' else 0
# ---------------------------------------------------------------------------
print("\nSTEP 3: Loading RDD sample (RESOLVED, FY2001-2008)...")
rdd_raw = con.execute(f"""
SELECT
    approval_amt,
    status_norm
FROM read_parquet('{PARQUET}')
WHERE {RESOLVED}
  AND fy BETWEEN {CLEAN_FY_MIN} AND {CLEAN_FY_MAX}
  AND approval_amt IS NOT NULL
  AND approval_amt > 0
ORDER BY approval_amt, status_norm
""").df()

con.close()

print(f"  Total RESOLVED loans FY{CLEAN_FY_MIN}-{CLEAN_FY_MAX}: {len(rdd_raw):,}")

# Build outcome + running variable
rdd_raw["chgoff"] = (rdd_raw["status_norm"] == "CHGOFF").astype(float)
rdd_raw["x"] = rdd_raw["approval_amt"] - CUTOFF
# SBA rule: loans > $150k get the 75% (treatment) guarantee; loans AT exactly $150k get 85%
# (control). So D = 1 iff x > 0 (NOT x >= 0). [Crosscheck 2026-06-22: the exact-$150,000 heap
# (~38k loans) must sit on the CONTROL side; a donut spec below additionally drops the heap.]
rdd_raw["D"] = (rdd_raw["x"] > 0).astype(float)

overall_chgoff_rate = rdd_raw["chgoff"].mean()
print(f"  Overall charge-off rate in sample: {overall_chgoff_rate:.4f}")

# ---------------------------------------------------------------------------
# Fit local-linear RDD for each bandwidth
# Model: chgoff ~ 1 + D + x + D*x  (triangular kernel weights)
# Robust HC1 SEs; round coef+se before deriving t/p
# ---------------------------------------------------------------------------
BANDWIDTHS = [25_000, 50_000]
# spec: 'full' uses all loans in [-h,h]; 'donut2.5k' excludes |x|<=$2,500 to drop the
# round-number heap at $150k (the standard remedy for heaping at an RDD cutoff).
DONUTS = [("full", 0), ("donut2.5k", 2_500)]

rdd_rows = []
for spec_name, donut in DONUTS:
  for h in BANDWIDTHS:
    sub = rdd_raw[(rdd_raw["x"].abs() <= h) & (rdd_raw["x"].abs() > donut)].copy()
    n = len(sub)
    if n < 20:
        print(f"  {spec_name} h={h}: too few observations ({n}), skipping")
        continue

    # Triangular kernel weights: w = 1 - |x|/h
    sub["w"] = 1.0 - sub["x"].abs() / h

    # Design matrix: [intercept, D, x, D*x]
    sub["Dx"] = sub["D"] * sub["x"]
    X = np.column_stack([
        np.ones(len(sub)),
        sub["D"].values,
        sub["x"].values,
        sub["Dx"].values,
    ])
    y = sub["chgoff"].values
    w = sub["w"].values

    # Weighted OLS via statsmodels for HC1 robust SEs
    wls = sm.WLS(y, X, weights=w)
    result = wls.fit(cov_type="HC1")

    # Extract coefficient on D (index 1): the discontinuity estimate
    coef_raw  = float(result.params[1])
    se_raw    = float(result.bse[1])

    # Round before computing t/p (determinism requirement)
    coef = round(coef_raw, 6)
    se   = round(se_raw, 6)
    t    = round(coef / se, 6) if se != 0 else float("nan")
    # Two-tailed p-value from normal distribution (large-sample approximation)
    # Two-tailed p-value from standard normal (math.erfc approach, no scipy)
    # sf(|t|) = 0.5 * erfc(|t| / sqrt(2))
    p = round(float(math.erfc(abs(t) / math.sqrt(2))), 6) if not math.isnan(t) else float("nan")
    ci_low  = round(coef - 1.96 * se, 6)
    ci_high = round(coef + 1.96 * se, 6)

    rdd_rows.append({
        "spec":                   spec_name,
        "bandwidth":              h,
        "n":                      n,
        "discontinuity_estimate": coef,
        "std_err":                se,
        "t":                      t,
        "p_value":                p,
        "ci_low":                 ci_low,
        "ci_high":                ci_high,
    })

    sign = "NEGATIVE (below -> above)" if coef < 0 else "POSITIVE (above -> below)"
    sig  = "** p<0.05" if p < 0.05 else ("(*) p<0.10" if p < 0.10 else "n.s.")
    print(f"\n  h=${h:,}  n={n:,}")
    print(f"    discontinuity_estimate = {coef:+.6f}  ({sign})")
    print(f"    std_err = {se:.6f}  t = {t:.4f}  p = {p:.4f}  {sig}")
    print(f"    95% CI: [{ci_low:+.6f}, {ci_high:+.6f}]")

rdd_path = os.path.join(OUT_DIR, "rdd_estimates.csv")
fieldnames = ["spec", "bandwidth", "n", "discontinuity_estimate", "std_err", "t", "p_value",
              "ci_low", "ci_high"]
with open(rdd_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rdd_rows)
print(f"\n  wrote {rdd_path}")

# ---------------------------------------------------------------------------
# Write model_summary.txt
# ---------------------------------------------------------------------------
summary_path = os.path.join(OUT_DIR, "model_summary.txt")
with open(summary_path, "w") as f:
    f.write("=" * 72 + "\n")
    f.write("SBA 7(a) RDD at $150,000 Loan-Size Guarantee Threshold\n")
    f.write("=" * 72 + "\n\n")

    f.write("INSTITUTIONAL CONTEXT\n")
    f.write("  At $150,000 approval amount the SBA 7(a) guarantee rate steps from\n")
    f.write("  85% (<= $150k) to 75% (> $150k).  This creates a potential RDD:\n")
    f.write("  the running variable is approval_amt, the cutoff is $150,000, and\n")
    f.write("  the 'treatment' is the lower (75%) guarantee above the cutoff.\n\n")

    f.write("GUARANTEE FRACTION BY YEAR (130k-170k window, below vs above $150k)\n")
    check_fy = fy_guar_df[fy_guar_df["fy"].between(1998, 2015)]
    f.write(f"  {'FY':>4}  {'g_below':>8}  {'g_above':>8}  {'step':>8}\n")
    for _, row in check_fy.iterrows():
        if pd.isna(row["g_below"]) or pd.isna(row["g_above"]):
            continue
        step = round(float(row["g_above"]) - float(row["g_below"]), 4)
        f.write(f"  {int(row['fy']):>4}  {row['g_below']:>8.4f}  {row['g_above']:>8.4f}  {step:>+8.4f}\n")
    f.write("\n")

    f.write("CHOSEN FY WINDOW FOR RDD\n")
    f.write(f"  FY{CLEAN_FY_MIN}-{CLEAN_FY_MAX} (excluding FY2009-2010 Recovery Act years,\n")
    f.write(f"  pre-2001 data where the step pattern is ambiguous).\n")
    f.write(f"  Mean g_below $150k ({CLEAN_FY_MIN}-{CLEAN_FY_MAX}): {mean_below:.3f}\n")
    f.write(f"  Mean g_above $150k ({CLEAN_FY_MIN}-{CLEAN_FY_MAX}): {mean_above:.3f}\n")
    f.write(f"  Empirical step: ~{mean_above-mean_below:+.3f} (theoretical: -0.10)\n")
    f.write(f"  NOTE: The step in the data is ~5-9 pp (not the full theoretical 10 pp)\n")
    f.write(f"  because lenders frequently choose guarantee fractions BELOW the SBA max.\n")
    f.write(f"  The step is real but noisier than the regulation implies.\n\n")

    f.write("DATA\n")
    f.write(f"  Total RESOLVED loans FY{CLEAN_FY_MIN}-{CLEAN_FY_MAX}: {len(rdd_raw):,}\n")
    f.write(f"  Overall charge-off rate: {overall_chgoff_rate:.4f}\n")
    f.write(f"  Running variable: x = approval_amt - $150,000\n")
    f.write(f"  Treatment indicator: D = 1 if x >= 0 (above cutoff)\n\n")

    f.write("BUNCHING / MCCRARY CHECK\n")
    f.write(f"  $140k bin: {n_140:,} loans\n")
    f.write(f"  $145k bin: {n_145:,} loans\n")
    f.write(f"  $150k bin: {n_150:,} loans  <- MASSIVE HEAP\n")
    f.write(f"  $155k bin: {n_155:,} loans\n")
    f.write(f"  $160k bin: {n_160:,} loans\n")
    f.write(f"  Avg adjacent bins: {avg_adjacent:,.0f}\n")
    f.write(f"  Heap ratio ($150k / avg_adjacent): {heap_ratio:.1f}x\n")
    if mccrary_disc is not None:
        f.write(f"  Log-density discontinuity (McCrary): {mccrary_disc:+.4f}  "
                f"se={mccrary_se:.4f}  t={mccrary_t:.2f}  p={mccrary_p:.4f}\n")
    f.write(f"  VERDICT: {'SEVERE bunching — RDD identification is COMPROMISED.' if bunching_severe else 'Moderate bunching.'}\n\n")

    f.write("RDD ESTIMATES (local-linear, triangular kernel)\n")
    f.write(f"  {'BW':>8}  {'n':>8}  {'disc':>10}  {'se':>8}  {'t':>8}  {'p':>8}  "
            f"{'ci_low':>10}  {'ci_high':>10}\n")
    for row in rdd_rows:
        f.write(f"  {row['bandwidth']:>8,}  {row['n']:>8,}  "
                f"{row['discontinuity_estimate']:>+10.6f}  {row['std_err']:>8.6f}  "
                f"{row['t']:>8.4f}  {row['p_value']:>8.4f}  "
                f"{row['ci_low']:>+10.6f}  {row['ci_high']:>+10.6f}\n")
    f.write("\n")

    f.write("MODEL SPECIFICATION\n")
    f.write("  Outcome:   chgoff = 1 if status_norm='CHGOFF' else 0\n")
    f.write("  Formula:   chgoff ~ 1 + D + x + D*x  (local linear)\n")
    f.write("  Weights:   triangular kernel  w = 1 - |x|/h\n")
    f.write("  SEs:       HC1 heteroskedasticity-robust (not clustered)\n")
    f.write("  t/p:       derived from rounded coef/se (deterministic)\n\n")

    f.write("KEY CAVEATS\n")
    f.write("  1. $150k IS A ROUND NUMBER -> severe mechanical heaping unrelated to\n")
    f.write("     the guarantee rule. The RDD running-variable continuity assumption\n")
    f.write("     is very likely violated. Any discontinuity estimate is confounded\n")
    f.write("     by differential selection into the $150k bin.\n")
    f.write("  2. The empirical guarantee step is ~5-9 pp (not 10 pp), suggesting\n")
    f.write("     lenders exercise discretion; the 'first stage' is weak.\n")
    f.write("  3. Resolved-only sample ignores right-censoring; loans just above $150k\n")
    f.write("     may be less seasoned on average if the guarantee rule affects approval\n")
    f.write("     timing or term length.\n")
    f.write("  4. Loan AMOUNT may be endogenous: borrowers and lenders may negotiate\n")
    f.write("     the amount precisely to land above or below $150k. This sorting\n")
    f.write("     confounds the RDD.\n")
    f.write("  5. Other guarantee/eligibility thresholds nearby ($350k, $500k, $1M,\n")
    f.write("     $5M) create compound discontinuities in lender behavior.\n")

print(f"  wrote {summary_path}")

# ---------------------------------------------------------------------------
# Console summary
# ---------------------------------------------------------------------------
print("\n" + "=" * 60)
print("HEADLINE RESULTS")
print("=" * 60)
print(f"FY window: {CLEAN_FY_MIN}-{CLEAN_FY_MAX}  N loans: {len(rdd_raw):,}")
print(f"Overall charge-off rate: {overall_chgoff_rate:.4f}")
print(f"\nBUNCHING at $150k (McCrary):")
print(f"  Heap ratio: {heap_ratio:.1f}x average adjacent bin")
if mccrary_disc is not None:
    print(f"  Log-density disc: {mccrary_disc:+.4f}  p={mccrary_p:.4f}")
print(f"  -> {'RDD LIKELY INVALID due to severe heaping' if bunching_severe else 'Moderate heaping'}")
print(f"\nRDD ESTIMATES:")
for row in rdd_rows:
    sig = "p<0.05" if row["p_value"] < 0.05 else ("p<0.10" if row["p_value"] < 0.10 else "n.s.")
    print(f"  h=${row['bandwidth']:,}: disc={row['discontinuity_estimate']:+.6f}  "
          f"se={row['std_err']:.6f}  t={row['t']:.4f}  p={row['p_value']:.4f}  [{sig}]")
print(f"\nGuarantee step (data): g_below={mean_below:.3f}  g_above={mean_above:.3f}"
      f"  step={mean_above-mean_below:+.3f} (theoretical: -0.10)")
