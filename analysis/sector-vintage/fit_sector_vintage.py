#!/usr/bin/env python3
"""
ANALYSIS: Crisis-amplifier test for SBA 7(a) sector charge-off heterogeneity.

Hypothesis (before running):
    (C1-CRISIS-AMPLIFIER) Sector differences in charge-off probability are LARGER for
    crisis-vintage loans (approved FY2005-2009) than for calm-vintage loans (FY2000-2004
    or FY2010-2015).  Cyclical/discretionary sectors (Accommodation & Food, Retail, Real
    Estate, Construction) exhibit significantly positive crisis-interaction coefficients
    in a LPM with C(naics2)*crisis interaction terms and lender-clustered SEs.  The
    cross-sector spread of charge-off rates (max-min, SD) is visibly wider in the crisis
    regime than in the calm regime.

Disconfirming:
    (D1) If the crisis-interaction coefficients are ~0 across all sectors (or only a
    handful are significant after multiple-testing adjustment), sector risk is STABLE
    rather than crisis-amplified.  That would support a 'sector is a durable risk
    factor, orthogonal to macro timing' framing rather than a cyclicality story.
    (D2) If the model-free cross-sector spread is not materially wider in 2005-2009
    than in calm years, the amplification finding is a model artefact (e.g., from
    controlling for collateral/term which differ across sectors).

Method:
    Linear probability model (OLS via pyfixest) on the resolved 7(a) loan universe,
    FY2000-2015, valid 2-digit NAICS, non-null bankname.

    Model: chgoff ~ C(naics2)*crisis + log_approval + C(term_bucket) + C(collateral)
                    + C(revolver) | fy
    - fy fixed effects absorb the crisis MAIN effect (crisis = f(fy) -> collinear with fy FE).
    - C(naics2):crisis interaction terms are identified within-fy across-sector.
    - Reference sector: naics2='62' (Health Care & Social Assistance).
    - SEs: CRV1 clustered by lender.

    crisis = 1 if approval FY in {2005,2006,2007,2008,2009} else 0.
    NOTE: 'crisis' is a PROXY: approval-year 2005-2009 conflates two regimes —
    2005-2007 origination into the credit boom (low defaults at origination) with
    2008-2009 origination just as the GFC hit (high immediate defaults).  The GFC
    exposure is a maturity/cohort effect; bankname is the current assignee not the
    originator.  Multiple testing across ~23 sectors warrants Bonferroni caution
    (alpha_adj ~ 0.05/23 ~ 0.002).  LPM, not a hazard model; resolved-only ignores
    censoring.

Determinism approach:
    Round coef and std_err to 6 decimal places, then derive t = coef/se and
    p = 2 * scipy.stats.norm.sf(|t|).  This suppresses pyfixest's iterative-demeaner
    floating-point jitter while preserving the statistically meaningful precision.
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

# Reference sector: Health Care (empirically lowest charge-off rate)
REF_NAICS2 = "62"
TERM_ORDER = ["<=84", "85-120", ">120", "unk"]

# Crisis-vintage definition: approval FY 2005-2009
CRISIS_FY_MIN = 2005
CRISIS_FY_MAX = 2009

# NAICS2 sector labels (standard NAICS 2-digit codes)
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

# ---------------------------------------------------------------------------
# 1. Build loan-level dataframe in DuckDB
# ---------------------------------------------------------------------------
print("Building loan-level dataframe in DuckDB...")
con = duckdb.connect()

df = con.execute(f"""
SELECT
    CASE WHEN status_norm = 'CHGOFF' THEN 1 ELSE 0 END  AS chgoff,
    naics2,
    CASE WHEN fy BETWEEN {CRISIS_FY_MIN} AND {CRISIS_FY_MAX} THEN 1 ELSE 0 END AS crisis,
    LN(approval_amt)                                     AS log_approval,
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
# 2. Set categorical reference levels
# ---------------------------------------------------------------------------
# naics2: ref = '62' (Health Care)
naics_vals = sorted(df["naics2"].unique().tolist())
naics_cats = [REF_NAICS2] + [x for x in naics_vals if x != REF_NAICS2]
df["naics2"] = pd.Categorical(df["naics2"], categories=naics_cats, ordered=False)

# term_bucket: ref = '<=84'
df["term_bucket"] = pd.Categorical(df["term_bucket"], categories=TERM_ORDER, ordered=False)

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

# crisis: int (already 0/1)
# fy: int (absorbed as FE)
# lender: string (cluster variable)

n_obs = len(df)
n_lenders = df["lender"].nunique()
print(f"  N={n_obs:,}  N lenders={n_lenders:,}")

# ---------------------------------------------------------------------------
# 3. Fit LPM with sector x crisis interactions
# ---------------------------------------------------------------------------
print("Fitting LPM: chgoff ~ C(naics2)*crisis + controls | fy  [CRV1 lender]...")
m = pf.feols(
    "chgoff ~ C(naics2)*crisis + log_approval + C(term_bucket) + C(collateral) + C(revolver) | fy",
    data=df,
    vcov={"CRV1": "lender"},
)
print("  Model done.")

# ---------------------------------------------------------------------------
# 4. Extract coefficient table (deterministic: round coef/se, derive t/p)
# ---------------------------------------------------------------------------
tidy = m.tidy().reset_index()

coef_map = {}
for _, row in tidy.iterrows():
    term = str(row["Coefficient"])
    coef = round(float(row["Estimate"]), 6)
    se   = round(float(row["Std. Error"]), 6)
    coef_map[term] = {"coef": coef, "se": se}


def compute_t_p(coef, se):
    """Deterministic t and p from rounded coef and se."""
    if se == 0 or np.isnan(se):
        return float("nan"), float("nan")
    t = coef / se
    p = float(2 * scipy.stats.norm.sf(abs(t)))
    return round(t, 6), round(p, 6)


# Identify sectors present in data (excluding reference)
non_ref_sectors = [s for s in naics_cats if s != REF_NAICS2]

# Extract base (calm-vintage) sector coefs: C(naics2)[T.xx]
# and crisis interaction coefs: C(naics2)[T.xx]:crisis
interaction_rows = []
for sector in non_ref_sectors:
    base_key       = f"C(naics2)[T.{sector}]"
    interact_key   = f"C(naics2)[T.{sector}]:crisis"

    base_entry     = coef_map.get(base_key)
    interact_entry = coef_map.get(interact_key)

    if base_entry is None and interact_entry is None:
        continue  # sector not identified in model

    base_coef  = base_entry["coef"] if base_entry else 0.0
    crisis_coef = interact_entry["coef"] if interact_entry else 0.0
    crisis_se   = interact_entry["se"]   if interact_entry else float("nan")

    crisis_t, crisis_p = compute_t_p(crisis_coef, crisis_se)
    implied_crisis = round(base_coef + crisis_coef, 6)

    interaction_rows.append({
        "sector":                   sector,
        "base_coef":                base_coef,
        "crisis_interaction_coef":  crisis_coef,
        "crisis_interaction_se":    crisis_se,
        "crisis_interaction_t":     crisis_t,
        "crisis_interaction_p":     crisis_p,
        "implied_crisis_effect":    implied_crisis,
    })

# Sort by crisis_interaction_coef descending
interaction_rows.sort(key=lambda r: -r["crisis_interaction_coef"])

# ---------------------------------------------------------------------------
# 5. Write interaction_coefficients.csv
# ---------------------------------------------------------------------------
ic_path = os.path.join(OUT_DIR, "interaction_coefficients.csv")
ic_fields = [
    "sector", "base_coef", "crisis_interaction_coef", "crisis_interaction_se",
    "crisis_interaction_t", "crisis_interaction_p", "implied_crisis_effect",
]
with open(ic_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=ic_fields)
    writer.writeheader()
    writer.writerows(interaction_rows)
print(f"  wrote {ic_path}  ({len(interaction_rows)} rows)")

# ---------------------------------------------------------------------------
# 6. Model-free: sector spread by vintage (crisis vs calm)
# ---------------------------------------------------------------------------
print("Computing model-free sector spread by vintage...")

# Compute per-sector charge-off rates, separately for crisis and calm vintages
crisis_mask = df["crisis"] == 1
calm_mask   = df["crisis"] == 0

# Convert naics2 to string for groupby (categorical -> str)
df["naics2_str"] = df["naics2"].astype(str)

def sector_rates(mask):
    """Return {sector: (n, rate)} for the given boolean mask."""
    sub = df[mask].groupby("naics2_str")["chgoff"].agg(["count", "sum"])
    sub.columns = ["n", "n_co"]
    sub["rate"] = sub["n_co"] / sub["n"]
    return sub

crisis_rates = sector_rates(crisis_mask)
calm_rates   = sector_rates(calm_mask)

# Collect all sectors present in either group
all_sectors_mf = sorted(set(crisis_rates.index.tolist()) | set(calm_rates.index.tolist()))

spread_rows = []
for sector in all_sectors_mf:
    label = SECTOR2.get(sector, "Other")
    if sector in calm_rates.index:
        n_calm   = int(calm_rates.loc[sector, "n"])
        rate_calm = round(float(calm_rates.loc[sector, "rate"]), 6)
    else:
        n_calm, rate_calm = 0, float("nan")

    if sector in crisis_rates.index:
        n_crisis   = int(crisis_rates.loc[sector, "n"])
        rate_crisis = round(float(crisis_rates.loc[sector, "rate"]), 6)
    else:
        n_crisis, rate_crisis = 0, float("nan")

    amplification = round(rate_crisis - rate_calm, 6) if not (np.isnan(rate_crisis) or np.isnan(rate_calm)) else float("nan")
    spread_rows.append({
        "naics2":        sector,
        "sector_label":  label,
        "n_calm":        n_calm,
        "rate_calm":     rate_calm,
        "n_crisis":      n_crisis,
        "rate_crisis":   rate_crisis,
        "amplification": amplification,
    })

# Sorted by naics2 as requested
spread_rows.sort(key=lambda r: r["naics2"])

# Compute cross-sector spread statistics
valid_calm_rates   = [r["rate_calm"]   for r in spread_rows if not np.isnan(r["rate_calm"])]
valid_crisis_rates = [r["rate_crisis"] for r in spread_rows if not np.isnan(r["rate_crisis"])]

calm_spread_range  = round(max(valid_calm_rates)   - min(valid_calm_rates),   6)
crisis_spread_range = round(max(valid_crisis_rates) - min(valid_crisis_rates), 6)
calm_spread_sd     = round(float(np.std(valid_calm_rates,   ddof=1)), 6)
crisis_spread_sd   = round(float(np.std(valid_crisis_rates, ddof=1)), 6)

# Write sector_spread_by_vintage.csv
sv_path = os.path.join(OUT_DIR, "sector_spread_by_vintage.csv")
sv_fields = ["naics2", "sector_label", "n_calm", "rate_calm", "n_crisis", "rate_crisis", "amplification"]
with open(sv_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=sv_fields)
    writer.writeheader()
    writer.writerows(spread_rows)
print(f"  wrote {sv_path}  ({len(spread_rows)} rows)")

# ---------------------------------------------------------------------------
# 7. Summarize interaction results
# ---------------------------------------------------------------------------
sig_positive = [r for r in interaction_rows
                if not np.isnan(r["crisis_interaction_p"])
                and r["crisis_interaction_p"] < 0.05
                and r["crisis_interaction_coef"] > 0]
top3 = interaction_rows[:3]  # already sorted by crisis_interaction_coef desc

# ---------------------------------------------------------------------------
# 8. Write model_summary.txt
# ---------------------------------------------------------------------------
summary_path = os.path.join(OUT_DIR, "model_summary.txt")
with open(summary_path, "w") as f:
    f.write("=" * 72 + "\n")
    f.write("SBA 7(a) Sector x Crisis Interaction — Charge-Off LPM\n")
    f.write("=" * 72 + "\n\n")

    f.write("DATA\n")
    f.write(f"  N observations (loans):  {n_obs:>12,}\n")
    f.write(f"  N lenders (clusters):    {n_lenders:>12,}\n")
    f.write(f"  Crisis vintage (FY {CRISIS_FY_MIN}-{CRISIS_FY_MAX}):   "
            f"{int(df['crisis'].sum()):>10,} loans ({100*df['crisis'].mean():.1f}%)\n")
    f.write(f"  Calm vintage (FY 2000-2004 or 2010-2015): "
            f"{int((df['crisis']==0).sum()):>8,} loans\n\n")

    f.write("MODEL\n")
    f.write("  chgoff ~ C(naics2)*crisis + log_approval + C(term_bucket)\n")
    f.write("           + C(collateral) + C(revolver) | fy\n")
    f.write("  SEs: CRV1 clustered by lender.  fy FE absorbs crisis main effect.\n")
    f.write(f"  Reference sector: {REF_NAICS2} (Health Care & Social Assistance)\n\n")

    f.write("MODEL-FREE CROSS-SECTOR SPREAD\n")
    f.write("  Calm vintages  (FY 2000-2004 / 2010-2015):\n")
    f.write(f"    Max-min charge-off rate across sectors: {calm_spread_range:.6f}\n")
    f.write(f"    SD across sectors:                      {calm_spread_sd:.6f}\n")
    f.write("  Crisis vintages (FY 2005-2009):\n")
    f.write(f"    Max-min charge-off rate across sectors: {crisis_spread_range:.6f}\n")
    f.write(f"    SD across sectors:                      {crisis_spread_sd:.6f}\n")
    widening = "WIDER" if crisis_spread_range > calm_spread_range else "NOT wider"
    f.write(f"  Crisis spread is {widening} than calm spread "
            f"({crisis_spread_range:.4f} vs {calm_spread_range:.4f} max-min).\n\n")

    f.write("INTERACTION RESULTS\n")
    f.write(f"  Sectors with significant POSITIVE crisis interaction (p<0.05): "
            f"{len(sig_positive)}/{len(interaction_rows)}\n")
    bonf_alpha = round(0.05 / len(interaction_rows), 4) if interaction_rows else float("nan")
    sig_bonf = [r for r in interaction_rows
                if not np.isnan(r["crisis_interaction_p"])
                and r["crisis_interaction_p"] < bonf_alpha
                and r["crisis_interaction_coef"] > 0]
    f.write(f"  After Bonferroni correction (alpha={bonf_alpha}):               "
            f"{len(sig_bonf)}/{len(interaction_rows)}\n\n")

    f.write("  Top 3 amplifying sectors (by crisis_interaction_coef):\n")
    for i, r in enumerate(top3, 1):
        label = SECTOR2.get(r["sector"], "Other")
        f.write(f"    {i}. naics2={r['sector']} ({label})\n")
        f.write(f"       base_coef={r['base_coef']:.6f}  "
                f"crisis_coef={r['crisis_interaction_coef']:.6f}  "
                f"SE={r['crisis_interaction_se']:.6f}  "
                f"t={r['crisis_interaction_t']:.3f}  "
                f"p={r['crisis_interaction_p']:.4f}\n")
        f.write(f"       implied crisis effect vs Health Care: {r['implied_crisis_effect']:.6f}\n")

    f.write("\n")
    f.write("CAVEATS\n")
    f.write("  - LPM (not logit/hazard); coefs are pp differences, not hazard ratios.\n")
    f.write("  - 'crisis' = approval FY 2005-2009 conflates boom origination (2005-2007)\n")
    f.write("    with GFC origination (2008-2009); not a clean crisis-exposure proxy.\n")
    f.write("  - Lender-clustered SEs but resolved-only; censoring ignored.\n")
    f.write(f"  - Multiple testing: ~{len(interaction_rows)} sectors; Bonferroni alpha ~ {bonf_alpha}.\n")

print(f"  wrote {summary_path}")

# ---------------------------------------------------------------------------
# 9. Console summary
# ---------------------------------------------------------------------------
print("\n" + "=" * 60)
print("HEADLINE RESULTS")
print("=" * 60)
print(f"N={n_obs:,}  N lenders={n_lenders:,}")
print(f"Cross-sector spread (max-min):")
print(f"  Calm:   {calm_spread_range:.4f}  (SD={calm_spread_sd:.4f})")
print(f"  Crisis: {crisis_spread_range:.4f}  (SD={crisis_spread_sd:.4f})")
print(f"Sig positive crisis interactions (p<0.05): {len(sig_positive)}/{len(interaction_rows)}")
print("Top 3 amplifying sectors:")
for i, r in enumerate(top3, 1):
    label = SECTOR2.get(r["sector"], "Other")
    print(f"  {i}. naics2={r['sector']} ({label}): "
          f"crisis_coef={r['crisis_interaction_coef']:.4f}  p={r['crisis_interaction_p']:.4f}")
