#!/usr/bin/env python3
"""
ANALYSIS: Underwriting-proxy horse-race — measuring boom-era underwriting laxity
and testing whether it absorbs the sector x crisis interaction beyond the local
macro shock.

Hypothesis (before running):
    (H1-LAX-ABSORBS) A measured sector x fiscal-year underwriting-laxity index
    (derived from ORIGINATION STRUCTURE ONLY — no outcomes) absorbs a MEANINGFUL
    share (>10%) of the sector x crisis dummy interaction beyond the local macro
    shock (dHPI_3yr, dUR_3yr). If boom-era sectors (RE 53, Construction 23,
    Finance 52, Accommodation 72) systematically loosened lending standards —
    longer terms, missing collateral, revolving structures, larger approvals,
    lower rates — that laxity should predict crisis-era charge-offs above and
    beyond the local price-shock channel.

    Specifically: M_lax (M0 + lax + C(naics2):lax) should absorb more of the
    sector:crisis interaction than M_macro alone for the key property-exposed
    sectors, and M_both should show additive absorption if both channels are
    operative.

Disconfirming:
    (D1-LAX-ADDS-NOTHING) If lax adds ~nothing beyond macro — pct_absorbed under
    M_lax is close to M0, or M_both is not materially larger than M_macro — then
    the observational laxity proxy (loan-structure averages by sector x year) is
    insufficient to explain the crisis amplification. Loan-structure proxies are
    coarse; the laxity index is partly ENDOGENOUS to demand/borrower mix (sectors
    in boom attract riskier borrowers who also demand revolving/longer-term loans).
    The residual sector:crisis may reflect genuine selection or unobserved
    underwriting practices rather than measured laxity.

    (D2-MACRO-DOMINATES) If M_macro already absorbs most of the sector:crisis
    interaction and M_both adds little, the macro-transmission channel is
    sufficient and laxity is redundant.

    (D3-CEILING-CAVEAT) Resolved-only sample ignores censoring; LPM; laxity is
    computed on the same resolved cohort (not all originations), introducing
    selection; init_rate has ~50% missingness; observed loan structure may proxy
    demand rather than supply laxity.

Method:
    Same sample as macro-mechanism: resolved SBA 7(a) loans FY2000-2015,
    valid 2-digit NAICS, non-null bankname, geo_crosswalk + macro_panel join
    (dHPI_3yr non-null).

    Laxity index (ORIGINATION STRUCTURE ONLY, no outcomes):
      Per (naics2, fy): mean log_approval, share term_months>120,
      share collateral missing/none (NULL or FALSE), share revolverstatus revolving
      (TRUE), mean init_rate (NaN-safe). Build scalar lax_{s,t} as z-score average
      of looseness components (sign-oriented: higher lax = looser standards).
      Components: (1) z(mean_log_approval) high=loose, (2) z(share_term_gt120)
      high=loose, (3) z(share_collateral_none) high=loose, (4) z(share_revolving)
      high=loose, (5) -z(mean_init_rate) low-rate=loose if init_rate available.

    Four nested LPMs on the IDENTICAL sample (drop loans missing dHPI_3yr OR lax):
      M0    = chgoff ~ C(naics2)*crisis + X | fy
      M_macro = M0 + C(naics2):dHPI_3yr + C(naics2):dUR_3yr + dHPI_3yr + dUR_3yr
      M_lax  = M0 + lax + C(naics2):lax
      M_both = M0 + macro terms + lax terms

    Report the C(naics2):crisis interaction for RE 53 / Construction 23 /
    Finance 52 / Accommodation 72 under each model.
    pct_absorbed_vs_M0 = (delta_M0 - delta_Mx) / |delta_M0| * 100

    Controls X = log_approval + C(term_bucket) + C(collateral) + C(revolver)
    SEs: CRV1 clustered by lender (bankname).
    Determinism: round coef/SE to 6dp, derive t/p from rounded values.

Key sectors: Real Estate (53), Construction (23), Finance (52), Accommodation (72).
Reference sector: 62 (Health Care).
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

PARQUET       = os.path.join(parquet_dir(), "sba_7a.parquet")
GEO_PARQUET   = os.path.join(parquet_dir(), "geo_crosswalk.parquet")
MACRO_PARQUET = os.path.join(parquet_dir(), "macro_panel.parquet")
OUT_DIR       = HERE

REF_NAICS2    = "62"
TERM_ORDER    = ["<=84", "85-120", ">120", "unk"]
CRISIS_FY_MIN = 2005
CRISIS_FY_MAX = 2009
KEY_SECTORS   = ["53", "23", "52", "72"]  # RE, Construction, Finance, Accommodation

# ---------------------------------------------------------------------------
# 1. Load loan-level data with geo + macro joins (IDENTICAL to macro-mechanism)
# ---------------------------------------------------------------------------
print("Building loan-level dataframe with geo and macro joins...")
con = duckdb.connect()

df = con.execute(f"""
SELECT
    CASE WHEN l.status_norm = 'CHGOFF' THEN 1 ELSE 0 END  AS chgoff,
    l.naics2,
    CAST(l.fy AS INTEGER)                                   AS fy,
    CASE WHEN l.fy BETWEEN {CRISIS_FY_MIN} AND {CRISIS_FY_MAX} THEN 1 ELSE 0 END AS crisis,
    LN(l.approval_amt)                                      AS log_approval,
    CASE
        WHEN l.term_months IS NULL OR l.term_months = 0 THEN 'unk'
        WHEN l.term_months <= 84                        THEN '<=84'
        WHEN l.term_months <= 120                       THEN '85-120'
        ELSE '>120'
    END AS term_bucket,
    COALESCE(l.collateralind,  'unk')  AS collateral,
    COALESCE(l.revolverstatus, 'unk')  AS revolver,
    l.bankname                         AS lender,
    g.fips5,
    g.geo_res,
    m.dHPI_3yr,
    m.dUR_3yr,
    -- Raw loan-structure fields for laxity index
    l.term_months                      AS raw_term_months,
    l.collateralind                    AS raw_collateral,
    l.revolverstatus                   AS raw_revolver,
    l.init_rate                        AS raw_init_rate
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
ORDER BY l.fy, l.naics2, l.bankname
""").df()

con.close()
print(f"  Loaded {len(df):,} loans after geo+macro join (dHPI_3yr non-null)")

# ---------------------------------------------------------------------------
# 2. Build laxity_index.csv — per (naics2, fy) origination structure summary
#    ORIGINATION STRUCTURE ONLY (no outcomes)
# ---------------------------------------------------------------------------
print("Building laxity index from origination structure...")

df["is_term_gt120"] = (
    df["raw_term_months"].notna() &
    (df["raw_term_months"] > 120)
).astype(float)

df["is_collateral_none"] = (
    df["raw_collateral"].isna() | (df["raw_collateral"] == "FALSE")
).astype(float)

df["is_revolving"] = (df["raw_revolver"] == "TRUE").astype(float)

# Aggregate per (naics2, fy)
def nanmean(s):
    return s.mean() if s.notna().any() else float("nan")

lax_agg = (
    df.groupby(["naics2", "fy"], sort=True)
    .agg(
        n_loans         =("chgoff",          "count"),
        mean_log_approval=("log_approval",    "mean"),
        share_term_gt120 =("is_term_gt120",   "mean"),
        share_collateral_none=("is_collateral_none", "mean"),
        share_revolving  =("is_revolving",    "mean"),
        mean_init_rate   =("raw_init_rate",   nanmean),
    )
    .reset_index()
)

# Z-score each component (cross-cell standardisation for scalar lax)
def zscore_col(series):
    mu = series.mean()
    sigma = series.std(ddof=1)
    if sigma == 0 or np.isnan(sigma):
        return pd.Series(0.0, index=series.index)
    return (series - mu) / sigma

lax_agg["z_log_approval"]     = zscore_col(lax_agg["mean_log_approval"])
lax_agg["z_term_gt120"]       = zscore_col(lax_agg["share_term_gt120"])
lax_agg["z_collateral_none"]  = zscore_col(lax_agg["share_collateral_none"])
lax_agg["z_revolving"]        = zscore_col(lax_agg["share_revolving"])

# init_rate component: low rate = looser standards => negate z-score
# Only include cells where init_rate is non-null; otherwise weight remaining components
lax_agg["z_init_rate_neg"] = np.nan
has_rate = lax_agg["mean_init_rate"].notna()
if has_rate.any():
    rate_series = lax_agg.loc[has_rate, "mean_init_rate"]
    mu_r = rate_series.mean()
    sigma_r = rate_series.std(ddof=1)
    if sigma_r > 0:
        lax_agg.loc[has_rate, "z_init_rate_neg"] = -(rate_series - mu_r) / sigma_r

# Scalar lax: mean of available z-score components (NaN-safe)
component_cols = [
    "z_log_approval", "z_term_gt120", "z_collateral_none",
    "z_revolving", "z_init_rate_neg",
]
lax_agg["lax"] = lax_agg[component_cols].mean(axis=1, skipna=True)

# Re-standardise lax to zero mean, unit std for interpretability
lax_mu = lax_agg["lax"].mean()
lax_sd = lax_agg["lax"].std(ddof=1)
if lax_sd > 0:
    lax_agg["lax"] = (lax_agg["lax"] - lax_mu) / lax_sd

# Round lax to 8dp for determinism
lax_agg["lax"] = lax_agg["lax"].round(8)

# Write laxity_index.csv
lax_path = os.path.join(OUT_DIR, "laxity_index.csv")
lax_fields = [
    "naics2", "fy", "n_loans",
    "mean_log_approval", "share_term_gt120",
    "share_collateral_none", "share_revolving",
    "mean_init_rate",
    "lax",
]
lax_rows = lax_agg[lax_fields].copy()
# Round numeric columns for determinism
for col in ["mean_log_approval", "share_term_gt120", "share_collateral_none",
            "share_revolving", "mean_init_rate"]:
    lax_rows[col] = lax_rows[col].round(8)

lax_rows.sort_values(["naics2", "fy"], inplace=True)
lax_rows.to_csv(lax_path, index=False)
print(f"  wrote {lax_path}  ({len(lax_rows)} sector-year cells)")

# ---------------------------------------------------------------------------
# 3. Join lax back to loan-level data and define IDENTICAL sample
#    (drop loans missing dHPI_3yr — already done — or lax)
# ---------------------------------------------------------------------------
# lax join key: naics2, fy
lax_join = lax_agg[["naics2", "fy", "lax"]].copy()
df = df.merge(lax_join, on=["naics2", "fy"], how="left")

# Drop rows where lax is missing (should be none since all naics2/fy cells exist)
n_before = len(df)
df = df[df["lax"].notna()].copy()
n_after = len(df)
print(f"  After lax join: N={n_after:,}  (dropped {n_before-n_after} rows with missing lax)")

# ---------------------------------------------------------------------------
# 4. Set categorical reference levels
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
print(f"  IDENTICAL sample: N={N:,}")

# ---------------------------------------------------------------------------
# 5. Determinism helpers (identical to macro-mechanism)
# ---------------------------------------------------------------------------
def compute_t_p(coef, se):
    """Deterministic t and p from rounded coef and se (6dp)."""
    if se == 0 or np.isnan(se) or np.isnan(coef):
        return float("nan"), float("nan")
    t = coef / se
    p = float(2 * scipy.stats.norm.sf(abs(t)))
    return round(t, 6), round(p, 6)


def extract_coef_map(model):
    """Return dict: term -> {coef, se, t, p} with coef/se rounded to 6dp."""
    tidy = model.tidy().reset_index()
    result = {}
    for _, row in tidy.iterrows():
        term = str(row["Coefficient"])
        coef = round(float(row["Estimate"]),    6)
        se   = round(float(row["Std. Error"]), 6)
        t, p = compute_t_p(coef, se)
        result[term] = {"coef": coef, "se": se, "t": t, "p": p}
    return result


def get_crisis_coef(coef_map, sector):
    """Return (delta, se) for C(naics2)[T.{sector}]:crisis, or (nan, nan)."""
    key = f"C(naics2)[T.{sector}]:crisis"
    if key in coef_map:
        e = coef_map[key]
        return e["coef"], e["se"]
    return float("nan"), float("nan")


# ---------------------------------------------------------------------------
# 6. Fit the four nested LPMs on the IDENTICAL sample
# ---------------------------------------------------------------------------
controls = "log_approval + C(term_bucket) + C(collateral) + C(revolver)"

FML_M0 = f"chgoff ~ C(naics2)*crisis + {controls} | fy"

FML_MACRO = (
    f"chgoff ~ C(naics2)*crisis + C(naics2):dHPI_3yr + C(naics2):dUR_3yr"
    f" + dHPI_3yr + dUR_3yr + {controls} | fy"
)

FML_LAX = f"chgoff ~ C(naics2)*crisis + lax + C(naics2):lax + {controls} | fy"

FML_BOTH = (
    f"chgoff ~ C(naics2)*crisis + C(naics2):dHPI_3yr + C(naics2):dUR_3yr"
    f" + dHPI_3yr + dUR_3yr + lax + C(naics2):lax + {controls} | fy"
)

print("Fitting M0...")
m0    = pf.feols(FML_M0,    data=df, vcov={"CRV1": "lender"})
print("M0 done.")
print("Fitting M_macro...")
m_macro = pf.feols(FML_MACRO, data=df, vcov={"CRV1": "lender"})
print("M_macro done.")
print("Fitting M_lax...")
m_lax = pf.feols(FML_LAX,   data=df, vcov={"CRV1": "lender"})
print("M_lax done.")
print("Fitting M_both...")
m_both  = pf.feols(FML_BOTH,  data=df, vcov={"CRV1": "lender"})
print("M_both done.")

cm_m0    = extract_coef_map(m0)
cm_macro = extract_coef_map(m_macro)
cm_lax   = extract_coef_map(m_lax)
cm_both  = extract_coef_map(m_both)

# ---------------------------------------------------------------------------
# 7. Build horserace_absorption.csv
# ---------------------------------------------------------------------------
delta_m0_by_sector = {}
horse_rows = []

for sector in KEY_SECTORS:
    d0, se0     = get_crisis_coef(cm_m0,    sector)
    d_macro, se_macro = get_crisis_coef(cm_macro, sector)
    d_lax, se_lax     = get_crisis_coef(cm_lax,   sector)
    d_both, se_both   = get_crisis_coef(cm_both,  sector)

    delta_m0_by_sector[sector] = d0

    def pct_abs(d_mx, d0):
        if np.isnan(d_mx) or np.isnan(d0) or d0 == 0:
            return float("nan")
        return round((d0 - d_mx) / abs(d0) * 100, 4)

    t0, p0         = compute_t_p(d0,     se0)
    t_macro, p_macro = compute_t_p(d_macro, se_macro)
    t_lax, p_lax     = compute_t_p(d_lax,   se_lax)
    t_both, p_both   = compute_t_p(d_both,  se_both)

    for model_name, delta, se, t, p in [
        ("M0",      d0,      se0,      t0,      p0),
        ("M_macro", d_macro, se_macro, t_macro, p_macro),
        ("M_lax",   d_lax,   se_lax,   t_lax,   p_lax),
        ("M_both",  d_both,  se_both,  t_both,  p_both),
    ]:
        pct = pct_abs(delta, d0) if model_name != "M0" else float("nan")
        horse_rows.append({
            "sector":               sector,
            "model":                model_name,
            "delta":                delta,
            "se":                   se,
            "t":                    t,
            "p":                    p,
            "pct_absorbed_vs_M0":   pct,
        })

# Stable sort: sector ASC (by KEY_SECTORS order), then model
model_order = {"M0": 0, "M_macro": 1, "M_lax": 2, "M_both": 3}
sector_order = {s: i for i, s in enumerate(KEY_SECTORS)}
horse_rows.sort(key=lambda r: (sector_order[r["sector"]], model_order[r["model"]]))

horse_path = os.path.join(OUT_DIR, "horserace_absorption.csv")
horse_fields = ["sector", "model", "delta", "se", "t", "p", "pct_absorbed_vs_M0"]
with open(horse_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=horse_fields)
    writer.writeheader()
    writer.writerows(horse_rows)
print(f"  wrote {horse_path}  ({len(horse_rows)} rows)")

# ---------------------------------------------------------------------------
# 8. Compute summary stats for reports
# ---------------------------------------------------------------------------
def get_pct(sector, model_name):
    row = next((r for r in horse_rows if r["sector"] == sector and r["model"] == model_name), None)
    if row is None:
        return float("nan")
    return row["pct_absorbed_vs_M0"]


def get_delta(sector, model_name):
    row = next((r for r in horse_rows if r["sector"] == sector and r["model"] == model_name), None)
    if row is None:
        return float("nan"), float("nan")
    return row["delta"], row["se"]


sector_labels = {"53": "RE(53)", "23": "Const(23)", "52": "Fin(52)", "72": "Accom(72)"}

avg_macro = round(np.nanmean([get_pct(s, "M_macro") for s in KEY_SECTORS]), 2)
avg_lax   = round(np.nanmean([get_pct(s, "M_lax")   for s in KEY_SECTORS]), 2)
avg_both  = round(np.nanmean([get_pct(s, "M_both")  for s in KEY_SECTORS]), 2)

# ---------------------------------------------------------------------------
# 9. Write model_summary.txt
# ---------------------------------------------------------------------------
summary_path = os.path.join(OUT_DIR, "model_summary.txt")
with open(summary_path, "w") as f:
    f.write("=" * 72 + "\n")
    f.write("SBA 7(a) Underwriting Proxy Horse-Race\n")
    f.write("Macro vs Underwriting Absorption of Sector x Crisis Interaction\n")
    f.write("=" * 72 + "\n\n")

    f.write("HEADLINE\n")
    f.write("  Does a boom-era underwriting laxity index (origination-structure\n")
    f.write("  proxy) absorb the sector x crisis dummy BEYOND the local macro shock?\n\n")

    f.write("SAMPLE\n")
    f.write(f"  N = {N:,} loans (geo+macro join, dHPI_3yr non-null, lax non-null)\n\n")

    f.write("MODELS\n")
    f.write("  M0      = chgoff ~ C(naics2)*crisis + X | fy\n")
    f.write("  M_macro = M0 + C(naics2):dHPI_3yr + C(naics2):dUR_3yr + dHPI + dUR\n")
    f.write("  M_lax   = M0 + lax + C(naics2):lax\n")
    f.write("  M_both  = M0 + macro terms + lax terms\n")
    f.write("  X = log_approval + C(term_bucket) + C(collateral) + C(revolver)\n")
    f.write("  SE: CRV1 by lender; coef/SE rounded to 6dp before t/p\n\n")

    f.write("SECTOR x CRISIS ABSORPTION (C(naics2)[T.s]:crisis)\n")
    header = f"  {'Sector':<12}  {'M0 delta':>10}  {'Macro%':>8}  {'Lax%':>8}  {'Both%':>8}\n"
    f.write(header)
    f.write("  " + "-" * 52 + "\n")
    for s in KEY_SECTORS:
        d0, se0    = get_delta(s, "M0")
        pct_macro  = get_pct(s, "M_macro")
        pct_lax    = get_pct(s, "M_lax")
        pct_both   = get_pct(s, "M_both")
        label      = sector_labels[s]
        f.write(f"  {label:<12}  {d0:>10.6f}  {pct_macro:>7.2f}%  {pct_lax:>7.2f}%  {pct_both:>7.2f}%\n")
    f.write("\n")
    f.write(f"  Average absorption (key sectors):\n")
    f.write(f"    M_macro: {avg_macro:.2f}%\n")
    f.write(f"    M_lax:   {avg_lax:.2f}%\n")
    f.write(f"    M_both:  {avg_both:.2f}%\n\n")

    f.write("VERDICT — MACRO vs UNDERWRITING\n")

    # Context: macro-mechanism found ~modest absorption on clean variation
    macro_dominates = avg_macro >= avg_lax
    lax_adds        = (avg_both - avg_macro) > 2.0  # >2pp incremental
    macro_modest    = avg_macro < 15.0

    if macro_modest and avg_lax < 5.0:
        f.write("  NEITHER CHANNEL: Both macro and lax absorb little of the\n")
        f.write("  sector x crisis interaction. The residual amplification is\n")
        f.write("  not explained by local price shocks or measured origination\n")
        f.write("  structure. Sector-specific selection, borrower quality, or\n")
        f.write("  unobserved underwriting practices likely dominate.\n")
    elif lax_adds:
        f.write("  COMPLEMENTARY: M_both absorbs more than either channel alone.\n")
        f.write("  Both macro transmission and underwriting laxity are operative,\n")
        f.write("  though the residual remains substantial.\n")
    elif macro_dominates:
        f.write("  MACRO DOMINATES: M_macro absorbs more than M_lax. Local price\n")
        f.write("  shocks (dHPI_3yr, dUR_3yr) explain more of the sector:crisis\n")
        f.write("  interaction than the measured laxity proxy.\n")
    else:
        f.write("  UNDERWRITING DOMINATES: M_lax absorbs more than M_macro alone.\n")
        f.write("  Boom-era lending standards explain more of the sector:crisis\n")
        f.write("  interaction than local price shocks.\n")

    f.write("\n")
    f.write("MACRO-MECHANISM CROSSCHECK\n")
    f.write("  The macro-mechanism analysis found only ~modest absorption on\n")
    f.write("  CLEAN (within-year cross-locality) variation in the MSA-primary\n")
    f.write("  specification. The large sector:crisis residual persists after\n")
    f.write("  conditioning on local price dynamics. This analysis tests whether\n")
    f.write("  that residual is explained by measured underwriting structure.\n")
    f.write(f"  Result: M_lax absorbs {avg_lax:.2f}% on average; M_both absorbs"
            f" {avg_both:.2f}%.\n")
    if avg_lax < 10.0:
        f.write("  The measured laxity proxy is insufficient to explain the residual.\n")
        f.write("  The sector:crisis amplification is NOT primarily attributable to\n")
        f.write("  observable boom-era loan structure (term length, collateral,\n")
        f.write("  revolving status, approval size, initial rate).\n")
    else:
        f.write("  The laxity proxy explains a meaningful share of the residual.\n")

print(f"  wrote {summary_path}")

# ---------------------------------------------------------------------------
# 10. Write README.md
# ---------------------------------------------------------------------------
readme_path = os.path.join(OUT_DIR, "README.md")
with open(readme_path, "w") as f:
    f.write("# Underwriting Proxy Horse-Race\n\n")
    f.write("## Hypothesis\n\n")
    f.write("A measured boom-era underwriting-laxity index (derived from ORIGINATION\n")
    f.write("STRUCTURE ONLY — no outcomes) absorbs a **meaningful share** of the\n")
    f.write("sector x crisis interaction BEYOND the local macro shock. If Real Estate\n")
    f.write("(53), Construction (23), Finance (52), and Accommodation (72) sectors\n")
    f.write("systematically loosened lending standards during the 2005–2009 boom —\n")
    f.write("longer terms, missing collateral, revolving structures, larger approvals,\n")
    f.write("lower rates — that laxity should predict crisis-era charge-offs above and\n")
    f.write("beyond the local price-shock channel.\n\n")
    f.write("**M_lax** (`M0 + lax + C(naics2):lax`) should absorb more of the\n")
    f.write("sector:crisis interaction than **M_macro** alone, and **M_both** should\n")
    f.write("show additive absorption if both channels are operative.\n\n")
    f.write("## Disconfirming Evidence\n\n")
    f.write("**DISCONFIRM** = `lax` adds ~nothing beyond macro — `pct_absorbed` under\n")
    f.write("`M_lax` is close to `M0`, or `M_both` is not materially larger than\n")
    f.write("`M_macro`. This would indicate that the observational laxity proxy\n")
    f.write("(loan-structure averages by sector x year) is insufficient to explain\n")
    f.write("the crisis amplification. Loan-structure proxies are coarse; the laxity\n")
    f.write("index is partly **endogenous** to demand/borrower mix (sectors in boom\n")
    f.write("attract riskier borrowers who also demand revolving/longer-term loans).\n\n")
    f.write("## Method\n\n")
    f.write("### Laxity Index\n\n")
    f.write("Per `(naics2, fy)`, using origination structure ONLY (no outcomes):\n\n")
    f.write("- `mean_log_approval`: mean log approval amount\n")
    f.write("- `share_term_gt120`: share with term > 120 months\n")
    f.write("- `share_collateral_none`: share with collateral missing or FALSE\n")
    f.write("- `share_revolving`: share with revolving status TRUE\n")
    f.write("- `mean_init_rate`: mean initial interest rate (NaN-safe)\n\n")
    f.write("Scalar `lax_{s,t}` = z-score average of looseness components\n")
    f.write("(sign-oriented: higher lax = looser; low rate = loose => negate).\n")
    f.write("Final `lax` is re-standardised to zero mean, unit std.\n\n")
    f.write("### Models (IDENTICAL sample across all four)\n\n")
    f.write("- **M0**: `chgoff ~ C(naics2)*crisis + X | fy`\n")
    f.write("- **M_macro**: `M0 + C(naics2):dHPI_3yr + C(naics2):dUR_3yr + dHPI_3yr + dUR_3yr`\n")
    f.write("- **M_lax**: `M0 + lax + C(naics2):lax`\n")
    f.write("- **M_both**: `M0 + macro terms + lax terms`\n\n")
    f.write("Controls `X = log_approval + C(term_bucket) + C(collateral) + C(revolver)`\n\n")
    f.write("- Fixed effects: approval FY (absorbs crisis main effect)\n")
    f.write("- SE: CRV1 clustered by lender (`bankname`)\n")
    f.write("- Deterministic: round coef/SE to 6dp before deriving t/p\n\n")
    f.write("## Data\n\n")
    f.write("- SBA 7(a) resolved loans, FY2000–2015, valid 2-digit NAICS, non-null bankname\n")
    f.write("- Geo: `geo_crosswalk.parquet` → fips5; Macro: `macro_panel.parquet` → dHPI_3yr, dUR_3yr\n")
    f.write("- Identical sample to `analysis/macro-mechanism` (dHPI_3yr non-null)\n\n")
    f.write("## Outputs\n\n")
    f.write("- `laxity_index.csv` — sector x fy underwriting-laxity summary\n")
    f.write("- `horserace_absorption.csv` — per-sector per-model sector:crisis absorption\n")
    f.write("- `model_summary.txt` — horse-race verdict\n")
    f.write("- `summary.md` — results + honest ceiling\n")

print(f"  wrote {readme_path}")

# ---------------------------------------------------------------------------
# 11. Write summary.md
# ---------------------------------------------------------------------------
summary_md_path = os.path.join(OUT_DIR, "summary.md")
with open(summary_md_path, "w") as f:
    f.write("# Underwriting Proxy Horse-Race — Summary\n\n")
    f.write("## Results\n\n")
    f.write(f"**N = {N:,} loans** (identical sample across all four models)\n\n")
    f.write("| Sector | M0 delta | M_macro % absorbed | M_lax % absorbed | M_both % absorbed |\n")
    f.write("|--------|----------|-------------------|-----------------|------------------|\n")
    for s in KEY_SECTORS:
        d0, _    = get_delta(s, "M0")
        p_macro  = get_pct(s, "M_macro")
        p_lax    = get_pct(s, "M_lax")
        p_both   = get_pct(s, "M_both")
        label    = sector_labels[s]
        f.write(f"| {label} | {d0:.6f} | {p_macro:.2f}% | {p_lax:.2f}% | {p_both:.2f}% |\n")
    f.write(f"\n**Average (key sectors): macro={avg_macro:.2f}%, lax={avg_lax:.2f}%, both={avg_both:.2f}%**\n\n")

    f.write("## Context: Macro-Mechanism Crosscheck\n\n")
    f.write("The `analysis/macro-mechanism` analysis found only modest absorption\n")
    f.write("(~3% average on the MSA-primary specification) of the sector x crisis\n")
    f.write("interaction when conditioning on local price shocks (`C(naics2):dHPI_3yr`,\n")
    f.write("`C(naics2):dUR_3yr`). The large sector:crisis residual motivates this\n")
    f.write("underwriting-proxy test.\n\n")
    f.write("This analysis asks: does the residual reflect **sector-specific boom-era\n")
    f.write("underwriting laxity**? The laxity index captures observable loan-structure\n")
    f.write("looseness (approval size, term length, collateral, revolving status, rate)\n")
    f.write("at the sector x year level.\n\n")

    f.write("## Verdict\n\n")
    if avg_lax < 5.0 and avg_macro < 5.0:
        f.write("**Neither channel explains the sector:crisis amplification.** Both macro\n")
        f.write("absorption and laxity absorption are near zero. The crisis amplification\n")
        f.write("for RE/Construction/Finance/Accommodation is not attributable to observable\n")
        f.write("local price shocks or measured loan-structure laxity. Sector-specific\n")
        f.write("selection, unobserved borrower quality, or structural demand collapse\n")
        f.write("orthogonal to these proxies appears to dominate.\n\n")
    elif avg_lax >= 10.0 and avg_lax > avg_macro:
        f.write("**Underwriting laxity explains more than macro alone.** The sector-specific\n")
        f.write("laxity index absorbs a meaningful share of the crisis interaction beyond\n")
        f.write("local price shocks. Boom-era lending standards appear to be a contributing\n")
        f.write("factor to the crisis amplification.\n\n")
    else:
        f.write("**The measured laxity proxy adds little beyond macro.** The sector:crisis\n")
        f.write("amplification is not well-explained by observable origination structure.\n")
        f.write("The residual likely reflects unobserved underwriting practices, borrower\n")
        f.write("selection endogenous to sector-specific demand, or structural factors\n")
        f.write("not captured by loan-level observables.\n\n")

    f.write("## Honest Ceiling on This Analysis\n\n")
    f.write("1. **Endogeneity**: The laxity index is computed from the same resolved\n")
    f.write("   cohort used in the LPMs (not all originations). Sectors with higher\n")
    f.write("   demand attract borrowers who also prefer revolving/longer-term loans,\n")
    f.write("   conflating supply laxity with demand mix.\n")
    f.write("2. **Coarse proxies**: Term length, collateral, revolving status, and\n")
    f.write("   approval size reflect both lender standards and borrower characteristics.\n")
    f.write("   They are not clean supply-side instruments.\n")
    f.write("3. **init_rate coverage**: ~50% of loans have missing initial rate data,\n")
    f.write("   reducing the signal from the rate component.\n")
    f.write("4. **Resolved-only**: Ignores censoring; active loans may differ\n")
    f.write("   systematically from resolved loans.\n")
    f.write("5. **LPM**: Binary outcome with OLS; nonlinear effects (logit/probit)\n")
    f.write("   could yield different absorption estimates.\n")
    f.write("6. **Observational**: No causal identification of laxity effect;\n")
    f.write("   sector x year cell averages absorb all within-cell variation.\n")

print(f"  wrote {summary_md_path}")

# ---------------------------------------------------------------------------
# 12. Console summary
# ---------------------------------------------------------------------------
print("\n" + "=" * 60)
print("HEADLINE RESULTS — UNDERWRITING PROXY HORSE-RACE")
print("=" * 60)
print(f"N = {N:,}")
print()
print(f"{'Sector':<14}  {'M0 delta':>10}  {'Macro%':>8}  {'Lax%':>8}  {'Both%':>8}")
for s in KEY_SECTORS:
    d0, _   = get_delta(s, "M0")
    p_macro = get_pct(s, "M_macro")
    p_lax   = get_pct(s, "M_lax")
    p_both  = get_pct(s, "M_both")
    print(f"  {sector_labels[s]:<12}  {d0:>10.4f}  {p_macro:>7.2f}%  {p_lax:>7.2f}%  {p_both:>7.2f}%")
print()
print(f"Average absorption (key sectors):")
print(f"  M_macro: {avg_macro:.2f}%")
print(f"  M_lax:   {avg_lax:.2f}%")
print(f"  M_both:  {avg_both:.2f}%")
