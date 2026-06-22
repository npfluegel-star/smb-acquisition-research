#!/usr/bin/env python3
"""
ANALYSIS: Covariate-adjusted discrete-time cloglog hazard model of SBA 7(a) charge-off.

Hypothesis (before running):
  (H1-WI) The Wisconsin raw charge-off advantage (~8.1% vs 12.7% national, ratio ~0.64)
  partially attenuates under covariate adjustment for loan vintage, size, term, collateral,
  and sector, but survives as a statistically significant HR < 1.  WI firms may genuinely
  borrow on better terms or operate in a more supportive credit environment.

  (H2-NAICS) The ~2.3x sector spread in raw charge-off rates (Health Care lowest / Real
  Estate or Accommodation highest) largely survives vintage + loan-structure controls,
  confirming that industry sector is an independent risk driver.

Disconfirming:
  (D1) WI HR ~ 1.0 (not significant) after adjustment -> the WI advantage is an artefact
       of loan-mix differences (smaller loans, shorter terms, different sectors), not a true
       geographic/underwriting effect.
  (D2) All sector HRs ~ 1.0 after vintage + structure controls -> raw sector rates were
       driven entirely by which cohorts happened to dominate each sector, not by industry-
       specific credit risk.

Method:
  Discrete-time cause-specific cloglog hazard model.  Risk set: event in (PIF, CHGOFF,
  CENSORED), t_months >= 0 (loans with event=DROP excluded).  PIF and CENSORED are treated
  as right-censored for the charge-off cause-specific hazard.

  Person-period expansion: for each loan, K = LEAST(12, GREATEST(1, CEIL(t_months/12))).
  Emit p = 1..K period rows; y = 1 on the last period (p=K) iff event='CHGOFF'.

  Aggregation to sufficient-statistic cells: GROUP BY (p, fy_bucket, naics2, size_q,
  term_bucket, collateral, revolver, wi) -> exposures = count(*), events = sum(y).
  Pulls only aggregated cells (~94k rows) into pandas; full expansion stays in DuckDB.

  Model: GLM with Binomial family and cloglog link, fitted on the (events, exposures-events)
  bivariate response.  Robust HC1 standard errors (note: NOT lender-clustered; see summary).

Reference levels (all chosen to be the safest/largest baseline):
  p         : period 1 (first year of loan life)
  fy_bucket : '2010-14' (post-GFC recovery, well-seasoned cohort)
  naics2    : '62'  (Health Care — empirically lowest charge-off rate)
  size_q    : 1     (smallest loans; chosen as numeric baseline, no relabelling needed)
  term_bucket: '<=84' (shorter terms, less duration risk)
  collateral: 'FALSE' (no collateral flag; note: TRUE means collateral was taken)
  revolver  : 'FALSE' (term loan, not revolving)
  wi        : 0     (non-WI state)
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
OUT_DIR = HERE  # outputs go in analysis/hazard-model/

# Reference levels (set as pd.Categorical order so statsmodels picks [0])
REF_FY       = "2010-14"
REF_NAICS2   = "62"       # Health Care
REF_SIZE_Q   = 1          # smallest loans
REF_TERM     = "<=84"
REF_COLL     = "FALSE"
REF_REVOLVER = "FALSE"

FY_ORDER   = ["1991-99", "2000-04", "2005-09", "2010-14", "2015-19", "2020+"]
TERM_ORDER = ["<=84", "85-120", ">120", "unk"]

# ---------------------------------------------------------------------------
# 1. Build aggregated cells in DuckDB (never materialise the full person-period table)
# ---------------------------------------------------------------------------
print("Building aggregated cells in DuckDB...")
con = duckdb.connect()

cells_df = con.execute(f"""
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
        COALESCE(l.collateralind, 'unk')   AS collateral,
        COALESCE(l.revolverstatus, 'unk')  AS revolver,
        CASE WHEN l.projectstate = 'WI' THEN 1 ELSE 0 END AS wi,
        CASE WHEN gs.p = l.K AND l.event = 'CHGOFF' THEN 1 ELSE 0 END AS y
    FROM loans l
    CROSS JOIN (SELECT unnest(range(1, 13)) AS p) gs
    WHERE gs.p <= l.K
)
SELECT
    p,
    fy_bucket,
    naics2,
    size_q,
    term_bucket,
    collateral,
    revolver,
    wi,
    COUNT(*)   AS exposures,
    SUM(y)     AS events
FROM periods
GROUP BY p, fy_bucket, naics2, size_q, term_bucket, collateral, revolver, wi
ORDER BY p, fy_bucket, naics2, size_q, term_bucket, collateral, revolver, wi
""").df()

print(f"  cells: {len(cells_df):,}  total exposures: {cells_df['exposures'].sum():,}  "
      f"total events: {cells_df['events'].sum():,}")

n_events    = int(cells_df["events"].sum())
n_exposures = int(cells_df["exposures"].sum())  # = total person-periods

# Count distinct loans (need a separate query)
n_loans_row = con.execute(f"""
    SELECT count(*) FROM read_parquet('{PARQUET}')
    WHERE event IN ('PIF','CHGOFF','CENSORED') AND t_months >= 0
""").fetchone()
n_loans = int(n_loans_row[0])

con.close()
print(f"  loans: {n_loans:,}  person-periods: {n_exposures:,}  events: {n_events:,}")

# ---------------------------------------------------------------------------
# 2. Set categorical reference levels
# ---------------------------------------------------------------------------
# Period p: integer 1-12; ref = 1 (smallest = natural first category)
cells_df["p"] = cells_df["p"].astype(int)

# fy_bucket: ordered, ref = '2010-14'
fy_cats = [REF_FY] + [x for x in FY_ORDER if x != REF_FY]
cells_df["fy_bucket"] = pd.Categorical(cells_df["fy_bucket"], categories=fy_cats, ordered=False)

# naics2: ref = '62' (Health Care)
naics_vals = sorted(cells_df["naics2"].unique().tolist())
naics_cats = [REF_NAICS2] + [x for x in naics_vals if x != REF_NAICS2]
cells_df["naics2"] = pd.Categorical(cells_df["naics2"], categories=naics_cats, ordered=False)

# size_q: integer 1-5; ref = 1 (first numeric level used by C() automatically)
# No need to make categorical; treated as factor by C()

# term_bucket: ref = '<=84'
term_cats = [REF_TERM] + [x for x in TERM_ORDER if x != REF_TERM]
cells_df["term_bucket"] = pd.Categorical(cells_df["term_bucket"], categories=term_cats, ordered=False)

# collateral: ref = 'FALSE'
coll_vals = sorted(cells_df["collateral"].unique().tolist())
coll_cats = [REF_COLL] + [x for x in coll_vals if x != REF_COLL]
cells_df["collateral"] = pd.Categorical(cells_df["collateral"], categories=coll_cats, ordered=False)

# revolver: ref = 'FALSE'
rev_vals = sorted(cells_df["revolver"].unique().tolist())
rev_cats = [REF_REVOLVER] + [x for x in rev_vals if x != REF_REVOLVER]
cells_df["revolver"] = pd.Categorical(cells_df["revolver"], categories=rev_cats, ordered=False)

# ---------------------------------------------------------------------------
# 3. Fit the discrete-time cloglog GLM
# ---------------------------------------------------------------------------
print("Fitting discrete-time cloglog GLM (Binomial, HC1 robust SEs)...")

formula = (
    "events + I(exposures - events) ~ "
    "C(p) + C(fy_bucket) + C(naics2) + C(size_q) + C(term_bucket) + "
    "C(collateral) + C(revolver) + wi"
)

glm = smf.glm(
    formula,
    data=cells_df,
    family=sm.families.Binomial(link=sm.families.links.CLogLog()),
)

with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    result = glm.fit(cov_type="HC1", maxiter=200)

n_iter = result.fit_history.get("iteration", "?") if hasattr(result, "fit_history") else "?"
print(f"  converged: {result.converged}  iterations: {n_iter}")
print(f"  deviance: {result.deviance:.4f}  null deviance: {result.null_deviance:.4f}")

pseudo_r2 = 1.0 - result.deviance / result.null_deviance

# ---------------------------------------------------------------------------
# 4. Extract results and build hazard_ratios.csv
# ---------------------------------------------------------------------------
params  = result.params
bse     = result.bse
zscores = result.tvalues
pvals   = result.pvalues

rows = []
for term in params.index:
    coef   = float(params[term])
    se     = float(bse[term])
    z      = float(zscores[term])
    p      = float(pvals[term])
    hr     = float(np.exp(coef))
    ci_low = float(np.exp(coef - 1.96 * se))
    ci_hi  = float(np.exp(coef + 1.96 * se))
    rows.append({
        "term": term,
        "coef": round(coef, 6),
        "hazard_ratio": round(hr, 6),
        "std_err": round(se, 6),
        "z": round(z, 6),
        "p_value": round(p, 6),
        "ci_low": round(ci_low, 6),
        "ci_high": round(ci_hi, 6),
    })

# Stable grouping order: Intercept, p, fy_bucket, naics2, size_q, term_bucket,
# collateral, revolver, wi
GROUP_ORDER = ["Intercept", "C(p)", "C(fy_bucket)", "C(naics2)",
               "C(size_q)", "C(term_bucket)", "C(collateral)", "C(revolver)", "wi"]

def sort_key(row):
    t = row["term"]
    for i, g in enumerate(GROUP_ORDER):
        if t == g or t.startswith(g):
            return (i, t)
    return (len(GROUP_ORDER), t)

rows.sort(key=sort_key)

csv_path = os.path.join(OUT_DIR, "hazard_ratios.csv")
with open(csv_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["term", "coef", "hazard_ratio", "std_err",
                                           "z", "p_value", "ci_low", "ci_high"])
    writer.writeheader()
    writer.writerows(rows)
print(f"  wrote {csv_path}")

# ---------------------------------------------------------------------------
# 5. Extract key effects for reporting
# ---------------------------------------------------------------------------
df_rows = pd.DataFrame(rows)

def get_hr(prefix):
    sub = df_rows[df_rows["term"].str.startswith(prefix)]
    return sub

wi_row = df_rows[df_rows["term"] == "wi"].iloc[0]
wi_hr    = wi_row["hazard_ratio"]
wi_ci_lo = wi_row["ci_low"]
wi_ci_hi = wi_row["ci_high"]
wi_p     = wi_row["p_value"]
wi_z     = wi_row["z"]

naics_rows_df = df_rows[df_rows["term"].str.startswith("C(naics2)")]
all_naics_hr = [1.0] + naics_rows_df["hazard_ratio"].tolist()  # include ref=1
naics_spread_lo = min(all_naics_hr)
naics_spread_hi = max(all_naics_hr)

coll_rows_df = df_rows[df_rows["term"].str.startswith("C(collateral)")]
size_rows_df = df_rows[df_rows["term"].str.startswith("C(size_q)")]

# ---------------------------------------------------------------------------
# 6. Write model_summary.txt
# ---------------------------------------------------------------------------
summary_path = os.path.join(OUT_DIR, "model_summary.txt")
with open(summary_path, "w") as f:
    f.write("=" * 72 + "\n")
    f.write("SBA 7(a) Discrete-Time Cloglog Hazard Model — Charge-Off\n")
    f.write("=" * 72 + "\n\n")

    f.write("DATA\n")
    f.write(f"  N loans (risk set):      {n_loans:>12,}\n")
    f.write(f"  N person-periods:        {n_exposures:>12,}\n")
    f.write(f"  N events (CHGOFF):       {n_events:>12,}\n")
    f.write(f"  N aggregated cells:      {len(cells_df):>12,}\n\n")

    f.write("MODEL SPECIFICATION\n")
    f.write("  Family:   Binomial\n")
    f.write("  Link:     CLogLog (complementary log-log)\n")
    f.write("  SEs:      Robust HC1  (note: NOT lender-clustered; see objections)\n")
    f.write("  Formula:  events + I(exposures-events) ~ C(p) + C(fy_bucket)\n")
    f.write("            + C(naics2) + C(size_q) + C(term_bucket)\n")
    f.write("            + C(collateral) + C(revolver) + wi\n\n")

    f.write("REFERENCE LEVELS\n")
    f.write(f"  p           : 1         (first year of loan life)\n")
    f.write(f"  fy_bucket   : {REF_FY}   (post-GFC recovery cohort)\n")
    f.write(f"  naics2      : {REF_NAICS2}        (Health Care — empirically safest sector)\n")
    f.write(f"  size_q      : {REF_SIZE_Q}         (smallest loans, 1st quintile)\n")
    f.write(f"  term_bucket : {REF_TERM}     (short-term loans <= 84 months)\n")
    f.write(f"  collateral  : {REF_COLL}     (collateral NOT flagged)\n")
    f.write(f"  revolver    : {REF_REVOLVER}     (term loan, not revolving)\n\n")

    f.write("FIT STATISTICS\n")
    f.write(f"  Deviance:       {result.deviance:>14.4f}\n")
    f.write(f"  Null deviance:  {result.null_deviance:>14.4f}\n")
    f.write(f"  Pseudo-R2 (1 - D/D0):  {pseudo_r2:.6f}\n")
    f.write(f"  Converged: {result.converged}  Iterations: {n_iter}\n\n")

    f.write("HEADLINE ADJUSTED EFFECTS\n\n")

    f.write("  1. Wisconsin advantage:\n")
    f.write(f"     HR = {wi_hr:.4f}  95% CI [{wi_ci_lo:.4f}, {wi_ci_hi:.4f}]"
            f"  z = {wi_z:.3f}  p = {wi_p:.4f}\n")
    if wi_hr < 1.0 and wi_p < 0.05:
        f.write("     -> Wisconsin advantage SURVIVES covariate adjustment (HR<1, p<0.05).\n")
    elif wi_p >= 0.05:
        f.write("     -> Wisconsin advantage is NOT significant after adjustment (p>=0.05).\n")
    else:
        f.write("     -> Unexpected direction: WI HR > 1 after adjustment.\n")
    f.write(f"     Raw context: WI ~8.1% charge-off vs ~12.7% national; raw HR ~0.60.\n\n")

    f.write("  2. NAICS2 sector effects:\n")
    f.write(f"     Reference sector: naics2={REF_NAICS2} (Health Care) -> HR=1.0\n")
    f.write(f"     Sector HR range:  {naics_spread_lo:.4f}  to  {naics_spread_hi:.4f}\n")
    f.write(f"     Raw range was ~2.3x (Health Care low, Real Estate/Accommodation high).\n")

    if len(naics_rows_df) > 0:
        high_naics_row = naics_rows_df.loc[naics_rows_df["hazard_ratio"].idxmax()]
        low_naics_row  = naics_rows_df.loc[naics_rows_df["hazard_ratio"].idxmin()]
        f.write(f"     Highest after adjustment: {high_naics_row['term']}"
                f"  HR={high_naics_row['hazard_ratio']:.4f}\n")
        f.write(f"     Lowest after adjustment:  {low_naics_row['term']}"
                f"  HR={low_naics_row['hazard_ratio']:.4f}\n\n")

    f.write("  3. Collateral effects (vs collateral=FALSE baseline):\n")
    for _, r in coll_rows_df.iterrows():
        f.write(f"     {r['term']:40s}  HR={r['hazard_ratio']:.4f}"
                f"  p={r['p_value']:.4f}\n")
    f.write("\n")

    f.write("  4. Loan size effects (vs size_q=1 baseline):\n")
    for _, r in size_rows_df.iterrows():
        f.write(f"     {r['term']:40s}  HR={r['hazard_ratio']:.4f}"
                f"  p={r['p_value']:.4f}\n")
    f.write("\n")

print(f"  wrote {summary_path}")

# ---------------------------------------------------------------------------
# 7. Console headline
# ---------------------------------------------------------------------------
print("\n" + "=" * 60)
print("HEADLINE RESULTS")
print("=" * 60)
print(f"Loans: {n_loans:,}  Person-periods: {n_exposures:,}  Events: {n_events:,}")
print(f"Pseudo-R2: {pseudo_r2:.4f}")
print(f"\nWisconsin HR: {wi_hr:.4f} [{wi_ci_lo:.4f}, {wi_ci_hi:.4f}]  p={wi_p:.4f}")
print(f"Sector HR range: {naics_spread_lo:.4f} to {naics_spread_hi:.4f}")
if len(naics_rows_df) > 0:
    print(f"  Highest sector: {high_naics_row['term']}  HR={high_naics_row['hazard_ratio']:.4f}")
    print(f"  Lowest sector:  {low_naics_row['term']}  HR={low_naics_row['hazard_ratio']:.4f}")
print(f"\nCollateral effects:")
for _, r in coll_rows_df.iterrows():
    print(f"  {r['term']}  HR={r['hazard_ratio']:.4f}  p={r['p_value']:.4f}")
print(f"\nSize quintile effects:")
for _, r in size_rows_df.iterrows():
    print(f"  {r['term']}  HR={r['hazard_ratio']:.4f}  p={r['p_value']:.4f}")
