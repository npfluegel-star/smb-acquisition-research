#!/usr/bin/env python3
"""
ANALYSIS: PPP-Linkage — SBA 7(a) borrower match to PPP loans and COVID liquidity question.

Hypothesis (before running):
    SBA 7(a) borrowers who also received PPP loans will show a lower subsequent charge-off
    rate than 7(a) borrowers who did not, among loans still in the risk set as of March 2020.
    PPP grants provided direct liquidity relief; if that liquidity reduced distress, we would
    expect lower charge-off rates among PPP recipients.

Disconfirming (association, NOT causal — stated up front):
    (D1-SELECTION) PPP non-recipients are disproportionately ineligible businesses (e.g.,
    sole proprietors too small to have an established payroll), already-distressed borrowers
    who could not satisfy PPP eligibility, or businesses in sectors excluded from the SBA
    PPP program. The observed lower charge-off rate among PPP recipients is therefore
    confounded by selection: PPP recipients were on average healthier businesses BEFORE
    COVID. This is NOT evidence that PPP caused survival.

    (D2-NAME-MATCH) Name-only matching (norm_name + state or zip5) yields false positives
    (common names matching different entities) and false negatives (sole proprietors filing
    PPP under a personal name different from the business name). DBAs and sole props are
    systematically under-matched.

    (D3-CONTROL-INCOMPLETE) Even after controlling for NAICS, vintage, approval size, and
    term, the controlled coefficient only narrows — but does not eliminate — selection bias.
    Unmeasured health indicators (credit score, time in business, leverage) remain omitted.

    (D4-CENSORING) Charge-off counts in the post-2020 window are partially right-censored
    as of the SBA data extract (as-of 2026-03-31). Loans that will eventually charge off
    may not yet have done so, biasing rates downward.

Method:
    1. Normalize 7(a) borrname to match PPP norm_name (upper/trim/regexp).
    2. Dedup PPP to one row per (norm_name,state) and per (norm_name,state,zip5).
    3. T1 match: (norm_name, state) in PPP. T2 match: (norm_name, state, zip5) in PPP.
    4. COVID cohort: fy 2010-2019, terminal date (COALESCE(chargeoff_date, paidinfull_date))
       IS NULL or >= 2020-03-01.
    5. LPM: chgoff ~ ppp_t1 + C(naics2) + log_approval + C(term_bucket) | fy
       (HC1 SEs; lender-clustered if bankname available).
    6. All outputs deterministic: coef/se rounded to 6dp; t/p recomputed from rounded values;
       stable ORDER BY on all CSVs.

Outputs (written to analysis/ppp-linkage/):
    ppp_match_summary.csv  — T1/T2 match rates overall and by approval-cohort group
    ppp_covid_outcome.csv  — COVID cohort raw charge-off rates + controlled LPM coefficient
    model_summary.txt      — match rate, raw gap, controlled coef, selection-bias statement
    README.md              — hypothesis + disconfirming + method
    summary.md             — match rates, raw + controlled gap, caveats front-and-center
"""
import os
import sys
import csv

import duckdb
import numpy as np
import pandas as pd
import scipy.stats
import pyfixest as pf

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
from paths import parquet_dir
from cohort import VALID_NAICS2

PPP_PARQUET = os.path.join(parquet_dir(), "ppp_borrowers.parquet")
SBA_PARQUET = os.path.join(parquet_dir(), "sba_7a.parquet")
OUT_DIR = HERE

# ---------------------------------------------------------------------------
# Name normalization SQL (identical to PPP parquet build)
# ---------------------------------------------------------------------------
NORM_NAME_SQL = (
    "upper(trim(regexp_replace(regexp_replace(borrname,"
    "'[^A-Za-z0-9 ]',' ','g'),'\\s+',' ','g')))"
)
STATE_SQL = "upper(trim(borrstate))"
ZIP5_SQL = "left(regexp_replace(borrzip,'[^0-9]','','g'),5)"

# Approval cohort groups for match-summary breakdown
COHORT_CASE = """
CASE
    WHEN fy < 2010                THEN 'pre-2010'
    WHEN fy BETWEEN 2010 AND 2015 THEN '2010-2015'
    WHEN fy BETWEEN 2016 AND 2019 THEN '2016-2019'
    ELSE '2020+'
END
"""

# Term bucket labels (consistent with lender-fe)
TERM_ORDER = ["<=84", "85-120", ">120", "unk"]

# ---------------------------------------------------------------------------
# 1. Build matched 7(a) data in DuckDB
# ---------------------------------------------------------------------------
print("Building matched 7(a) dataset in DuckDB...")
con = duckdb.connect()

# PPP dedup: one row per (norm_name, state) [T1] and per (norm_name, state, zip5) [T2]
# Keep max forgiveness_amt so borrower-level aggregation is deterministic.
# norm_name already normalized in the parquet.
ppp_path = PPP_PARQUET
sba_path = SBA_PARQUET

df_match = con.execute(f"""
WITH ppp_dedup_t1 AS (
    SELECT
        norm_name,
        state,
        MAX(forgiveness_amt)       AS max_forgiveness_t1,
        SUM(current_approval_amt)  AS sum_approval_t1
    FROM read_parquet('{ppp_path}')
    WHERE norm_name IS NOT NULL
      AND norm_name <> ''
    GROUP BY norm_name, state
),
ppp_dedup_t2 AS (
    SELECT
        norm_name,
        state,
        zip5,
        MAX(forgiveness_amt)       AS max_forgiveness_t2,
        SUM(current_approval_amt)  AS sum_approval_t2
    FROM read_parquet('{ppp_path}')
    WHERE norm_name IS NOT NULL
      AND norm_name <> ''
    GROUP BY norm_name, state, zip5
),
sba_base AS (
    SELECT
        {NORM_NAME_SQL}                     AS norm_name,
        {STATE_SQL}                         AS state,
        {ZIP5_SQL}                          AS zip5,
        naics2,
        COALESCE(naics2 IS NOT NULL
                 AND length(naics2) = 2
                 AND naics2 <> '0', FALSE)  AS valid_naics2,
        fy,
        status_norm,
        CASE WHEN status_norm = 'CHGOFF' THEN 1 ELSE 0 END  AS chgoff,
        chargeoff_date,
        paidinfull_date,
        COALESCE(chargeoff_date, paidinfull_date)            AS terminal_date,
        approval_amt,
        LN(CASE WHEN approval_amt > 0 THEN approval_amt ELSE NULL END) AS log_approval,
        CASE
            WHEN term_months IS NULL OR term_months = 0 THEN 'unk'
            WHEN term_months <= 84                      THEN '<=84'
            WHEN term_months <= 120                     THEN '85-120'
            ELSE '>120'
        END                                                  AS term_bucket,
        CAST(term_months AS INTEGER)                         AS term_months,
        bankname
    FROM read_parquet('{sba_path}')
    WHERE fy IS NOT NULL
      AND borrname IS NOT NULL
)
SELECT
    s.norm_name,
    s.state,
    s.zip5,
    s.naics2,
    s.valid_naics2,
    s.fy,
    s.status_norm,
    s.chgoff,
    s.terminal_date,
    s.approval_amt,
    s.log_approval,
    s.term_bucket,
    s.bankname,
    CASE WHEN p1.norm_name IS NOT NULL THEN 1 ELSE 0 END AS ppp_t1,
    CASE WHEN p2.norm_name IS NOT NULL THEN 1 ELSE 0 END AS ppp_t2
FROM sba_base s
LEFT JOIN ppp_dedup_t1 p1
       ON s.norm_name = p1.norm_name
      AND s.state     = p1.state
LEFT JOIN ppp_dedup_t2 p2
       ON s.norm_name = p2.norm_name
      AND s.state     = p2.state
      AND s.zip5      = p2.zip5
ORDER BY s.fy, s.norm_name, s.state, s.zip5
""").df()

con.close()
print(f"  Loaded {len(df_match):,} 7(a) loans with match flags")

# ---------------------------------------------------------------------------
# 2. Match summary — overall + by cohort group
# ---------------------------------------------------------------------------
print("Computing match summary...")

def cohort_group(fy):
    if fy < 2010:
        return "pre-2010"
    elif fy <= 2015:
        return "2010-2015"
    elif fy <= 2019:
        return "2016-2019"
    else:
        return "2020+"

df_match["cohort_group"] = df_match["fy"].apply(cohort_group)

COHORT_ORDER = ["pre-2010", "2010-2015", "2016-2019", "2020+"]

match_rows = []

for tier, col in [("T1_name_state", "ppp_t1"), ("T2_name_state_zip", "ppp_t2")]:
    # Overall
    n_total = len(df_match)
    n_matched = int(df_match[col].sum())
    pct_matched = round(n_matched / n_total * 100, 4) if n_total > 0 else 0.0
    match_rows.append({
        "tier": tier,
        "cohort_group": "overall",
        "n_7a_borrowers": n_total,
        "n_ppp_matched": n_matched,
        "pct_matched": pct_matched,
    })
    # By cohort group
    for grp in COHORT_ORDER:
        sub = df_match[df_match["cohort_group"] == grp]
        n_g = len(sub)
        n_m = int(sub[col].sum())
        pct_m = round(n_m / n_g * 100, 4) if n_g > 0 else 0.0
        match_rows.append({
            "tier": tier,
            "cohort_group": grp,
            "n_7a_borrowers": n_g,
            "n_ppp_matched": n_m,
            "pct_matched": pct_m,
        })

match_csv = os.path.join(OUT_DIR, "ppp_match_summary.csv")
with open(match_csv, "w", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=["tier", "cohort_group", "n_7a_borrowers", "n_ppp_matched", "pct_matched"],
    )
    writer.writeheader()
    writer.writerows(match_rows)
print(f"  wrote {match_csv}")

# ---------------------------------------------------------------------------
# 3. COVID cohort — risk set as of 2020-03-01
# ---------------------------------------------------------------------------
print("Building COVID cohort...")
COVID_CUT = pd.Timestamp("2020-03-01")

mask_covid = (
    (df_match["fy"].between(2010, 2019))
    & (
        df_match["terminal_date"].isna()
        | (pd.to_datetime(df_match["terminal_date"]) >= COVID_CUT)
    )
)

df_covid = df_match[mask_covid].copy()
print(f"  COVID cohort N = {len(df_covid):,}")

# ---------------------------------------------------------------------------
# 4. Raw charge-off rates: ppp_t1 matched vs not
# ---------------------------------------------------------------------------
print("Computing raw charge-off rates...")

raw_rows = []
for ppp_val, label in [(1, "ppp_t1_yes"), (0, "ppp_t1_no")]:
    sub = df_covid[df_covid["ppp_t1"] == ppp_val]
    n = len(sub)
    n_chgoff = int(sub["chgoff"].sum())
    rate = round(n_chgoff / n * 100, 4) if n > 0 else 0.0
    raw_rows.append({
        "group": label,
        "n": n,
        "n_chargeoff": n_chgoff,
        "chgoff_rate_pct": rate,
    })

# Also compute the gap
ppp_yes = next(r for r in raw_rows if r["group"] == "ppp_t1_yes")
ppp_no  = next(r for r in raw_rows if r["group"] == "ppp_t1_no")
raw_gap_pp = round(ppp_yes["chgoff_rate_pct"] - ppp_no["chgoff_rate_pct"], 4)
print(f"  Raw chgoff rate PPP-matched: {ppp_yes['chgoff_rate_pct']}%  "
      f"PPP-unmatched: {ppp_no['chgoff_rate_pct']}%  "
      f"gap: {raw_gap_pp} pp")

# ---------------------------------------------------------------------------
# 5. LPM: chgoff ~ ppp_t1 + C(naics2) + log_approval + C(term_bucket) | fy
# ---------------------------------------------------------------------------
print("Fitting LPM on COVID cohort...")

# Restrict to valid NAICS and non-null approval
df_lpm = df_covid[
    df_covid["valid_naics2"]
    & df_covid["log_approval"].notna()
].copy()

print(f"  LPM N = {len(df_lpm):,}  (after naics2 + log_approval filter)")

# Set categorical reference levels for determinism
naics_vals = sorted(df_lpm["naics2"].dropna().unique().tolist())
REF_NAICS = "62"
naics_cats = [REF_NAICS] + [x for x in naics_vals if x != REF_NAICS]
df_lpm["naics2"] = pd.Categorical(df_lpm["naics2"], categories=naics_cats, ordered=False)

term_cats = [TERM_ORDER[0]] + [x for x in TERM_ORDER[1:]]
df_lpm["term_bucket"] = pd.Categorical(
    df_lpm["term_bucket"], categories=term_cats, ordered=False
)

# fy as integer (absorbed as FE in pyfixest)
df_lpm["fy"] = df_lpm["fy"].astype(int)

# Choose SE type: lender-clustered if bankname has sufficient coverage
n_lenders = df_lpm["bankname"].notna().sum()
n_lender_unique = df_lpm["bankname"].dropna().nunique()
use_cluster = (n_lender_unique >= 20) and (n_lenders / len(df_lpm) >= 0.5)

if use_cluster:
    vcov_arg = {"CRV1": "bankname"}
    se_type = f"CRV1 clustered by bankname (n_clusters={n_lender_unique})"
    # fill missing bankname with sentinel so pyfixest doesn't drop those rows
    df_lpm["bankname"] = df_lpm["bankname"].fillna("_UNKNOWN_")
else:
    vcov_arg = "HC1"
    se_type = "HC1 heteroskedasticity-robust"

print(f"  SE type: {se_type}")

formula = "chgoff ~ ppp_t1 + C(naics2) + log_approval + C(term_bucket) | fy"
model = pf.feols(formula, data=df_lpm, vcov=vcov_arg)
print("  LPM fit complete.")

# Extract ppp_t1 coefficient deterministically (round coef/se; recompute t/p)
tidy = model.tidy().reset_index()
ppp_row = tidy[tidy["Coefficient"] == "ppp_t1"].iloc[0]
ppp_coef    = round(float(ppp_row["Estimate"]),    6)
ppp_se      = round(float(ppp_row["Std. Error"]),  6)
ppp_t       = round(ppp_coef / ppp_se if ppp_se != 0 else float("nan"), 6)
ppp_p       = round(
    float(2 * scipy.stats.norm.sf(abs(ppp_t))) if not np.isnan(ppp_t) else float("nan"),
    6,
)
ppp_ci_low  = round(ppp_coef - 1.96 * ppp_se, 6)
ppp_ci_high = round(ppp_coef + 1.96 * ppp_se, 6)

print(f"  ppp_t1 coef={ppp_coef}  SE={ppp_se}  t={ppp_t}  p={ppp_p}")

n_obs_lpm = len(df_lpm)
n_fy_fe   = df_lpm["fy"].nunique()

# ---------------------------------------------------------------------------
# 6. Write ppp_covid_outcome.csv
# ---------------------------------------------------------------------------
print("Writing ppp_covid_outcome.csv...")

outcome_rows = []

# Raw rates block
for r in raw_rows:
    outcome_rows.append({
        "section":          "raw",
        "label":            r["group"],
        "n":                r["n"],
        "n_chargeoff":      r["n_chargeoff"],
        "chgoff_rate_pct":  r["chgoff_rate_pct"],
        "ppp_t1_coef":      "",
        "ppp_t1_se":        "",
        "ppp_t1_t":         "",
        "ppp_t1_p":         "",
        "ppp_t1_ci_low":    "",
        "ppp_t1_ci_high":   "",
        "n_lpm":            "",
        "se_type":          "",
        "notes":            "",
    })

# Gap row
outcome_rows.append({
    "section":          "raw",
    "label":            "raw_gap_ppp_yes_minus_no_pp",
    "n":                "",
    "n_chargeoff":      "",
    "chgoff_rate_pct":  raw_gap_pp,
    "ppp_t1_coef":      "",
    "ppp_t1_se":        "",
    "ppp_t1_t":         "",
    "ppp_t1_p":         "",
    "ppp_t1_ci_low":    "",
    "ppp_t1_ci_high":   "",
    "n_lpm":            "",
    "se_type":          "",
    "notes":            "positive = ppp_yes higher chgoff; negative = ppp_yes lower chgoff",
})

# LPM block
outcome_rows.append({
    "section":          "lpm_controlled",
    "label":            "ppp_t1_controlled",
    "n":                "",
    "n_chargeoff":      "",
    "chgoff_rate_pct":  "",
    "ppp_t1_coef":      ppp_coef,
    "ppp_t1_se":        ppp_se,
    "ppp_t1_t":         ppp_t,
    "ppp_t1_p":         ppp_p,
    "ppp_t1_ci_low":    ppp_ci_low,
    "ppp_t1_ci_high":   ppp_ci_high,
    "n_lpm":            n_obs_lpm,
    "se_type":          se_type,
    "notes":            (
        "LPM chgoff~ppp_t1+C(naics2)+log_approval+C(term_bucket)|fy; "
        "COVID cohort fy2010-2019 still-at-risk 2020-03-01; "
        "ASSOCIATION ONLY - selection bias not eliminated"
    ),
})

fieldnames = [
    "section", "label", "n", "n_chargeoff", "chgoff_rate_pct",
    "ppp_t1_coef", "ppp_t1_se", "ppp_t1_t", "ppp_t1_p",
    "ppp_t1_ci_low", "ppp_t1_ci_high", "n_lpm", "se_type", "notes",
]
outcome_csv = os.path.join(OUT_DIR, "ppp_covid_outcome.csv")
with open(outcome_csv, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(outcome_rows)
print(f"  wrote {outcome_csv}")

# ---------------------------------------------------------------------------
# 7. Write model_summary.txt
# ---------------------------------------------------------------------------
print("Writing model_summary.txt...")

# Overall match rates
t1_overall = next(r for r in match_rows if r["tier"] == "T1_name_state" and r["cohort_group"] == "overall")
t2_overall = next(r for r in match_rows if r["tier"] == "T2_name_state_zip" and r["cohort_group"] == "overall")

summary_path = os.path.join(OUT_DIR, "model_summary.txt")
with open(summary_path, "w") as f:
    f.write("=" * 72 + "\n")
    f.write("SBA 7(a) — PPP Linkage Analysis: COVID Liquidity Question\n")
    f.write("=" * 72 + "\n\n")

    f.write("MATCH RATES (7a borrowers linked to PPP)\n")
    f.write(f"  T1 (name+state):        {t1_overall['n_ppp_matched']:>10,} / "
            f"{t1_overall['n_7a_borrowers']:,}  = {t1_overall['pct_matched']:.2f}%\n")
    f.write(f"  T2 (name+state+zip5):   {t2_overall['n_ppp_matched']:>10,} / "
            f"{t2_overall['n_7a_borrowers']:,}  = {t2_overall['pct_matched']:.2f}%\n\n")

    f.write("COVID COHORT\n")
    f.write(f"  Criteria: fy 2010-2019, terminal date null or >= 2020-03-01\n")
    f.write(f"  N (all statuses):  {len(df_covid):>10,}\n")
    f.write(f"  N (LPM valid):     {n_obs_lpm:>10,}  "
            f"(valid NAICS2 and log_approval)\n\n")

    f.write("RAW CHARGE-OFF RATES (COVID cohort)\n")
    f.write(f"  PPP T1-matched:    {ppp_yes['chgoff_rate_pct']:.4f}%  "
            f"(n={ppp_yes['n']:,}  chgoffs={ppp_yes['n_chargeoff']:,})\n")
    f.write(f"  PPP T1-unmatched:  {ppp_no['chgoff_rate_pct']:.4f}%  "
            f"(n={ppp_no['n']:,}  chgoffs={ppp_no['n_chargeoff']:,})\n")
    f.write(f"  Raw gap (yes - no): {raw_gap_pp:.4f} pp  "
            f"({'PPP matched = lower chgoff' if raw_gap_pp < 0 else 'PPP matched = higher chgoff'})\n\n")

    f.write("CONTROLLED ESTIMATE (LPM)\n")
    f.write(f"  Formula: chgoff ~ ppp_t1 + C(naics2) + log_approval + C(term_bucket) | fy\n")
    f.write(f"  SE type: {se_type}\n")
    f.write(f"  ppp_t1 coef:  {ppp_coef:>10.6f}\n")
    f.write(f"  ppp_t1 SE:    {ppp_se:>10.6f}\n")
    f.write(f"  ppp_t1 t:     {ppp_t:>10.6f}\n")
    f.write(f"  ppp_t1 p:     {ppp_p:>10.6f}\n")
    f.write(f"  95% CI:       [{ppp_ci_low:.6f}, {ppp_ci_high:.6f}]\n\n")

    direction = "lower" if ppp_coef < 0 else "higher"
    sig = "significant (p<0.05)" if ppp_p < 0.05 else "NOT significant (p>=0.05)"
    f.write("INTERPRETATION\n")
    f.write(f"  The controlled ppp_t1 coefficient is {ppp_coef:.4f} pp ({sig}),\n")
    f.write(f"  indicating {direction} charge-off probability for PPP-matched borrowers\n")
    f.write(f"  after controlling for sector, vintage, loan size, and term.\n\n")
    f.write("  *** SELECTION BIAS WARNING ***\n")
    f.write("  This is an ASSOCIATION, NOT a causal estimate. PPP non-recipients are\n")
    f.write("  disproportionately: (a) sole proprietors and very small businesses too\n")
    f.write("  small or ineligible for PPP, (b) already-distressed borrowers unable to\n")
    f.write("  satisfy PPP eligibility requirements, and (c) businesses in excluded\n")
    f.write("  sectors. The controlled coefficient only narrows selection bias; it does\n")
    f.write("  NOT eliminate it. The covariate controls (NAICS, vintage, size, term)\n")
    f.write("  are incomplete proxies for pre-COVID borrower health.\n")

print(f"  wrote {summary_path}")

# ---------------------------------------------------------------------------
# 8. LANDMARK cohort — immortal-time-corrected (must survive past 2021-06-01)
# ---------------------------------------------------------------------------
print("Building LANDMARK cohort...")
LANDMARK_CUT = pd.Timestamp("2021-06-01")

mask_landmark = (
    (df_match["fy"].between(2010, 2019))
    & (
        df_match["terminal_date"].isna()
        | (pd.to_datetime(df_match["terminal_date"]) >= LANDMARK_CUT)
    )
)

df_landmark = df_match[mask_landmark].copy()
print(f"  LANDMARK cohort N = {len(df_landmark):,}")

# ---------------------------------------------------------------------------
# 9. Landmark raw charge-off rates
# ---------------------------------------------------------------------------
print("Computing landmark raw charge-off rates...")

lm_raw_rows = []
for ppp_val, label in [(1, "ppp_t1_yes"), (0, "ppp_t1_no")]:
    sub = df_landmark[df_landmark["ppp_t1"] == ppp_val]
    n = len(sub)
    n_chgoff = int(sub["chgoff"].sum())
    rate = round(n_chgoff / n * 100, 4) if n > 0 else 0.0
    lm_raw_rows.append({
        "group": label,
        "n": n,
        "n_chargeoff": n_chgoff,
        "chgoff_rate_pct": rate,
    })

lm_ppp_yes = next(r for r in lm_raw_rows if r["group"] == "ppp_t1_yes")
lm_ppp_no  = next(r for r in lm_raw_rows if r["group"] == "ppp_t1_no")
lm_raw_gap_pp = round(lm_ppp_yes["chgoff_rate_pct"] - lm_ppp_no["chgoff_rate_pct"], 4)
print(f"  Landmark raw chgoff rate PPP-matched: {lm_ppp_yes['chgoff_rate_pct']}%  "
      f"PPP-unmatched: {lm_ppp_no['chgoff_rate_pct']}%  "
      f"gap: {lm_raw_gap_pp} pp")

# ---------------------------------------------------------------------------
# 10. Landmark LPM
# ---------------------------------------------------------------------------
print("Fitting LPM on LANDMARK cohort...")

df_lm_lpm = df_landmark[
    df_landmark["valid_naics2"]
    & df_landmark["log_approval"].notna()
].copy()

print(f"  Landmark LPM N = {len(df_lm_lpm):,}  (after naics2 + log_approval filter)")

# Set categorical reference levels for determinism
lm_naics_vals = sorted(df_lm_lpm["naics2"].dropna().unique().tolist())
lm_naics_cats = [REF_NAICS] + [x for x in lm_naics_vals if x != REF_NAICS]
df_lm_lpm["naics2"] = pd.Categorical(df_lm_lpm["naics2"], categories=lm_naics_cats, ordered=False)

lm_term_cats = [TERM_ORDER[0]] + [x for x in TERM_ORDER[1:]]
df_lm_lpm["term_bucket"] = pd.Categorical(
    df_lm_lpm["term_bucket"], categories=lm_term_cats, ordered=False
)

df_lm_lpm["fy"] = df_lm_lpm["fy"].astype(int)

# Choose SE type for landmark cohort
lm_n_lenders = df_lm_lpm["bankname"].notna().sum()
lm_n_lender_unique = df_lm_lpm["bankname"].dropna().nunique()
lm_use_cluster = (lm_n_lender_unique >= 20) and (lm_n_lenders / len(df_lm_lpm) >= 0.5)

if lm_use_cluster:
    lm_vcov_arg = {"CRV1": "bankname"}
    lm_se_type = f"CRV1 clustered by bankname (n_clusters={lm_n_lender_unique})"
    df_lm_lpm["bankname"] = df_lm_lpm["bankname"].fillna("_UNKNOWN_")
else:
    lm_vcov_arg = "HC1"
    lm_se_type = "HC1 heteroskedasticity-robust"

print(f"  Landmark SE type: {lm_se_type}")

lm_formula = "chgoff ~ ppp_t1 + C(naics2) + log_approval + C(term_bucket) | fy"
lm_model = pf.feols(lm_formula, data=df_lm_lpm, vcov=lm_vcov_arg)
print("  Landmark LPM fit complete.")

# Extract ppp_t1 coefficient deterministically (round coef/se; recompute t/p)
lm_tidy = lm_model.tidy().reset_index()
lm_ppp_row = lm_tidy[lm_tidy["Coefficient"] == "ppp_t1"].iloc[0]
lm_ppp_coef    = round(float(lm_ppp_row["Estimate"]),    6)
lm_ppp_se      = round(float(lm_ppp_row["Std. Error"]),  6)
lm_ppp_t       = round(lm_ppp_coef / lm_ppp_se if lm_ppp_se != 0 else float("nan"), 6)
lm_ppp_p       = round(
    float(2 * scipy.stats.norm.sf(abs(lm_ppp_t))) if not np.isnan(lm_ppp_t) else float("nan"),
    6,
)
lm_ppp_ci_low  = round(lm_ppp_coef - 1.96 * lm_ppp_se, 6)
lm_ppp_ci_high = round(lm_ppp_coef + 1.96 * lm_ppp_se, 6)

print(f"  Landmark ppp_t1 coef={lm_ppp_coef}  SE={lm_ppp_se}  t={lm_ppp_t}  p={lm_ppp_p}")

lm_n_obs_lpm = len(df_lm_lpm)
lm_n_fy_fe   = df_lm_lpm["fy"].nunique()

# ---------------------------------------------------------------------------
# 11. Write ppp_landmark_outcome.csv
# ---------------------------------------------------------------------------
print("Writing ppp_landmark_outcome.csv...")

lm_outcome_rows = []

# Raw rates block
for r in lm_raw_rows:
    lm_outcome_rows.append({
        "section":          "raw_landmark",
        "label":            r["group"],
        "ppp":              r["group"].replace("ppp_t1_", ""),
        "n":                r["n"],
        "n_chargeoff":      r["n_chargeoff"],
        "chgoff_rate_pct":  r["chgoff_rate_pct"],
        "landmark":         "landmark_cutoff_2021-06-01",
        "coef":             "",
        "ppp_t1_se":        "",
        "ppp_t1_t":         "",
        "ppp_t1_p":         "",
        "ppp_t1_ci_low":    "",
        "ppp_t1_ci_high":   "",
        "n_lpm":            "",
        "se_type":          "",
        "notes":            "",
    })

# Gap row
lm_outcome_rows.append({
    "section":          "raw_landmark",
    "label":            "raw_gap_ppp_yes_minus_no_pp",
    "ppp":              "gap",
    "n":                "",
    "n_chargeoff":      "",
    "chgoff_rate_pct":  lm_raw_gap_pp,
    "landmark":         "landmark_cutoff_2021-06-01",
    "coef":             "",
    "ppp_t1_se":        "",
    "ppp_t1_t":         "",
    "ppp_t1_p":         "",
    "ppp_t1_ci_low":    "",
    "ppp_t1_ci_high":   "",
    "n_lpm":            "",
    "se_type":          "",
    "notes":            "positive = ppp_yes higher chgoff; negative = ppp_yes lower chgoff",
})

# LPM block
lm_outcome_rows.append({
    "section":          "lpm_controlled_landmark",
    "label":            "ppp_t1_controlled",
    "ppp":              "ppp_t1",
    "n":                "",
    "n_chargeoff":      "",
    "chgoff_rate_pct":  "",
    "landmark":         "landmark_cutoff_2021-06-01",
    "coef":             lm_ppp_coef,
    "ppp_t1_se":        lm_ppp_se,
    "ppp_t1_t":         lm_ppp_t,
    "ppp_t1_p":         lm_ppp_p,
    "ppp_t1_ci_low":    lm_ppp_ci_low,
    "ppp_t1_ci_high":   lm_ppp_ci_high,
    "n_lpm":            lm_n_obs_lpm,
    "se_type":          lm_se_type,
    "notes":            (
        "LPM chgoff~ppp_t1+C(naics2)+log_approval+C(term_bucket)|fy; "
        "LANDMARK cohort fy2010-2019 must survive past 2021-06-01; "
        "ASSOCIATION ONLY - selection bias not eliminated; "
        "immortal-time bias removed vs COVID cohort"
    ),
})

lm_fieldnames = [
    "section", "label", "ppp", "n", "n_chargeoff", "chgoff_rate_pct",
    "landmark", "coef", "ppp_t1_se", "ppp_t1_t", "ppp_t1_p",
    "ppp_t1_ci_low", "ppp_t1_ci_high", "n_lpm", "se_type", "notes",
]
lm_outcome_csv = os.path.join(OUT_DIR, "ppp_landmark_outcome.csv")
with open(lm_outcome_csv, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=lm_fieldnames)
    writer.writeheader()
    writer.writerows(lm_outcome_rows)
print(f"  wrote {lm_outcome_csv}")

# ---------------------------------------------------------------------------
# 12. Console summary
# ---------------------------------------------------------------------------
print("\n" + "=" * 60)
print("HEADLINE RESULTS")
print("=" * 60)
print(f"T1 match rate (overall):    {t1_overall['pct_matched']:.2f}%")
print(f"T2 match rate (overall):    {t2_overall['pct_matched']:.2f}%")
t1_2016 = next(r for r in match_rows if r["tier"] == "T1_name_state" and r["cohort_group"] == "2016-2019")
t2_2016 = next(r for r in match_rows if r["tier"] == "T2_name_state_zip" and r["cohort_group"] == "2016-2019")
print(f"T1 match rate (2016-2019):  {t1_2016['pct_matched']:.2f}%")
print(f"T2 match rate (2016-2019):  {t2_2016['pct_matched']:.2f}%")
print(f"COVID cohort N: {len(df_covid):,}  LPM N: {n_obs_lpm:,}")
print(f"Raw chgoff: PPP-yes={ppp_yes['chgoff_rate_pct']:.2f}%  PPP-no={ppp_no['chgoff_rate_pct']:.2f}%")
print(f"ppp_t1 coef={ppp_coef}  SE={ppp_se}  t={ppp_t}  p={ppp_p}")
print(f"LANDMARK cohort N: {len(df_landmark):,}  LPM N: {lm_n_obs_lpm:,}")
print(f"Landmark raw chgoff: PPP-yes={lm_ppp_yes['chgoff_rate_pct']:.2f}%  PPP-no={lm_ppp_no['chgoff_rate_pct']:.2f}%")
print(f"Landmark ppp_t1 coef={lm_ppp_coef}  SE={lm_ppp_se}  t={lm_ppp_t}  p={lm_ppp_p}")
print("NOTE: association only; selection bias not eliminated")
