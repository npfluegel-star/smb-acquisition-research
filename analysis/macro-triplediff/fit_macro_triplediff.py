#!/usr/bin/env python3
"""
ANALYSIS: Macro triple-diff stress test — does the sector x local-shock mechanism
(sector x crisis interaction absorbs ~66% when conditioned on C(naics2):dHPI_3yr)
survive two robustness designs that rule out mechanical GFC-collinearity?

Worry / Disconfirming Scenario:
    The ~66% absorption found in analysis/macro-mechanism could be MECHANICAL
    GFC-COLLINEARITY: crisis vintages (2005-2009) ARE when HPI fell, so
    C(naics2):dHPI_3yr is just a re-parameterization of C(naics2):crisis, not
    independent cross-locality variation. If so, the absorption is circular and
    carries no causal content.

Hypothesis (genuine MACRO):
    If macro transmission is the true mechanism, then:
    (B-TRIPLE-DIFF) Within-crisis cross-locality variation should identify it:
        Harder-hit localities should amplify property/cyclical sector defaults MORE,
        even conditioning on sector FE and crisis FE. phi = C(naics2):crisis:shockint
        should be negative for RE(53)/Construction(23)/Finance(52) — "harder local
        shock => more amplification of those sectors."
        shockint = min dHPI_3yr per fips5 over 2006-2010 (worst realized shock).
        With fips5 FE absorbing fixed locality quality, this identifies
        WITHIN-CRISIS CROSS-LOCALITY variation, not crisis-vs-non-crisis timing.

    (C-OUT-OF-GFC) The sector x dHPI loadings should survive dropping GFC years:
        gamma_s (from C(naics2):dHPI_3yr in A1-style model) estimated on
        NON-GFC years (drop fy 2006-2009) should be similar to full-sample gammas.
        ratio = gamma_exclgfc / gamma_full near 1 supports genuine cross-time
        co-movement. If ratios collapse toward 0 or flip sign, the loadings are
        GFC-specific (consistent with collinearity).

Disconfirming for MACRO:
    (D-B) phi ~ 0 for all sectors (no within-crisis cross-locality amplification)
    (D-C) ratio << 0.5 (loadings vanish outside GFC => GFC-collinearity)
    Either would support the interpretation that the measured absorption is
    a GFC-collinearity artifact rather than structural macro transmission.

SPEC B (triple difference):
    shockint = min(dHPI_3yr) over approval years 2006-2010, per fips5
    sand_state = 1 if projectstate in {AZ, FL, NV, CA}
    Model: chgoff ~ C(naics2)*crisis + C(naics2):crisis:shockint
                  + C(naics2):shockint + crisis:shockint + X | fips5
    Output: triple_diff_coefs.csv
    Sign convention: shockint is NEGATIVE for hard-hit places.
    phi < 0 means harder-hit localities amplified that sector more (MACRO signal).

SPEC C (out-of-GFC stability):
    Full sample A1-style: chgoff ~ C(naics2)*crisis + C(naics2):dHPI_3yr
                                  + C(naics2):dUR_3yr + dHPI_3yr + dUR_3yr + X | fy
    (i) Full sample (fy 2000-2015)
    (ii) GFC-excluded (drop fy 2006-2009)
    Output: nongfc_stability.csv, sand_state.csv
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
# Shock window for shockint: worst 3yr HPI decline in 2006-2010 approval cohorts
SHOCK_FY_MIN  = 2006
SHOCK_FY_MAX  = 2010
# GFC-excluded window: drop these approval FYs from non-GFC stability check
GFC_FY_MIN    = 2006
GFC_FY_MAX    = 2009
SAND_STATES   = {"AZ", "FL", "NV", "CA"}
KEY_SECTORS   = {"53", "23", "52", "72"}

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
# 1. Load loan-level data reusing exact macro-mechanism join
# ---------------------------------------------------------------------------
print("Building loan-level dataframe with geo + macro joins...")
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
    g.cbsa,
    g.geo_res,
    m.dHPI_3yr,
    m.dUR_3yr,
    upper(trim(l.projectstate))        AS projectstate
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
# 2. Build sand_state flag
# ---------------------------------------------------------------------------
df["sand_state"] = df["projectstate"].isin(SAND_STATES).astype(int)

# ---------------------------------------------------------------------------
# 3. Build shockint per fips5 = min dHPI_3yr in approval years 2006-2010
# ---------------------------------------------------------------------------
shock_window = df[df["fy"].between(SHOCK_FY_MIN, SHOCK_FY_MAX)][["fips5", "dHPI_3yr"]]
shockint_map = shock_window.groupby("fips5")["dHPI_3yr"].min().rename("shockint")
df = df.join(shockint_map, on="fips5")
# Drop localities with no shock-window observations (can't compute shockint)
n_before = len(df)
df = df.dropna(subset=["shockint"])
print(f"  shockint join: {n_before:,} -> {len(df):,} (dropped localities with "
      f"no 2006-2010 obs)")

# ---------------------------------------------------------------------------
# 4. Set categorical reference levels (same convention as macro-mechanism)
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

n_full = len(df)
print(f"  Full sample (with shockint): N = {n_full:,}")

# ---------------------------------------------------------------------------
# 5. Determinism helper: round coef/se before deriving t/p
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
        term  = str(row["Coefficient"])
        coef  = round(float(row["Estimate"]),   6)
        se    = round(float(row["Std. Error"]), 6)
        t, p  = compute_t_p(coef, se)
        result[term] = {"coef": coef, "se": se, "t": t, "p": p}
    return result


controls = "log_approval + C(term_bucket) + C(collateral) + C(revolver)"

# ---------------------------------------------------------------------------
# 6. SPEC B: Triple-difference — within-crisis cross-locality
# ---------------------------------------------------------------------------
print("\n--- SPEC B: Triple-difference model ---")
FML_B = (
    f"chgoff ~ C(naics2)*crisis + C(naics2):crisis:shockint"
    f" + C(naics2):shockint + crisis:shockint + {controls} | fips5"
)
print(f"Fitting: {FML_B}")
model_b = pf.feols(FML_B, data=df, vcov={"CRV1": "lender"})
print("  Model B done.")

cm_b = extract_coef_map(model_b)

# Extract phi_s = C(naics2)[T.s]:crisis:shockint for each non-reference sector
all_sectors = sorted([s for s in naics_cats if s != REF_NAICS2])

triple_rows = []
for sector in all_sectors:
    key = f"C(naics2)[T.{sector}]:crisis:shockint"
    if key in cm_b:
        e = cm_b[key]
        triple_rows.append({
            "sector":   sector,
            "phi":      e["coef"],
            "se":       e["se"],
            "t":        e["t"],
            "p_value":  e["p"],
        })
    else:
        triple_rows.append({
            "sector":   sector,
            "phi":      float("nan"),
            "se":       float("nan"),
            "t":        float("nan"),
            "p_value":  float("nan"),
        })

# Stable ORDER BY sector ASC
triple_rows.sort(key=lambda r: r["sector"])

# Verify key sectors present
for ks in KEY_SECTORS:
    found = any(r["sector"] == ks for r in triple_rows)
    assert found, f"Key sector {ks} missing from triple_diff_coefs!"

triple_path = os.path.join(OUT_DIR, "triple_diff_coefs.csv")
triple_fields = ["sector", "phi", "se", "t", "p_value"]
with open(triple_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=triple_fields)
    writer.writeheader()
    writer.writerows(triple_rows)
print(f"  wrote {triple_path}  ({len(triple_rows)} rows)")

# ---------------------------------------------------------------------------
# 7. SPEC C: Out-of-GFC stability
# ---------------------------------------------------------------------------
print("\n--- SPEC C: Out-of-GFC stability ---")
FML_C = (
    f"chgoff ~ C(naics2)*crisis + C(naics2):dHPI_3yr + C(naics2):dUR_3yr"
    f" + dHPI_3yr + dUR_3yr + {controls} | fy"
)

# (i) Full sample
print(f"Fitting C_full: {FML_C}")
model_c_full = pf.feols(FML_C, data=df, vcov={"CRV1": "lender"})
print("  C_full done.")
cm_c_full = extract_coef_map(model_c_full)

# (ii) GFC-excluded: drop fy 2006-2009
df_exclgfc = df[~df["fy"].between(GFC_FY_MIN, GFC_FY_MAX)].copy()
print(f"Fitting C_exclgfc (drop fy {GFC_FY_MIN}-{GFC_FY_MAX}): N={len(df_exclgfc):,}")
model_c_excl = pf.feols(FML_C, data=df_exclgfc, vcov={"CRV1": "lender"})
print("  C_exclgfc done.")
cm_c_excl = extract_coef_map(model_c_excl)

# Build nongfc_stability.csv: gamma_s = C(naics2)[T.s]:dHPI_3yr
stability_rows = []
for sector in all_sectors:
    key = f"C(naics2)[T.{sector}]:dHPI_3yr"
    e_full = cm_c_full.get(key, {"coef": float("nan"), "se": float("nan")})
    e_excl = cm_c_excl.get(key, {"coef": float("nan"), "se": float("nan")})
    gamma_full    = e_full["coef"]
    se_full       = e_full["se"]
    gamma_exclgfc = e_excl["coef"]
    se_exclgfc    = e_excl["se"]
    if not np.isnan(gamma_full) and gamma_full != 0:
        ratio = round(gamma_exclgfc / gamma_full, 6)
    else:
        ratio = float("nan")
    stability_rows.append({
        "sector":        sector,
        "gamma_full":    gamma_full,
        "se_full":       se_full,
        "gamma_exclgfc": gamma_exclgfc,
        "se_exclgfc":    se_exclgfc,
        "ratio":         ratio,
    })

# Stable ORDER BY sector ASC
stability_rows.sort(key=lambda r: r["sector"])

stability_path = os.path.join(OUT_DIR, "nongfc_stability.csv")
stability_fields = ["sector", "gamma_full", "se_full", "gamma_exclgfc", "se_exclgfc", "ratio"]
with open(stability_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=stability_fields)
    writer.writeheader()
    writer.writerows(stability_rows)
print(f"  wrote {stability_path}  ({len(stability_rows)} rows)")

# ---------------------------------------------------------------------------
# 8. Sand-state vs rest charge-off table (property sectors, crisis vintages)
# ---------------------------------------------------------------------------
print("\n--- Sand-state charge-off comparison ---")
crisis_df = df[(df["crisis"] == 1) & (df["naics2"].astype(str).isin({"53", "23", "52"}))].copy()

sand_rows = []
for state_type, flag_val, label in [("sand_states", 1, "AZ/FL/NV/CA"), ("rest", 0, "Other")]:
    sub = crisis_df[crisis_df["sand_state"] == flag_val]
    n   = len(sub)
    rate = round(float(sub["chgoff"].mean()), 6) if n > 0 else float("nan")
    sand_rows.append({
        "group": label,
        "n":     n,
        "chargeoff_rate": rate,
    })

sand_path = os.path.join(OUT_DIR, "sand_state.csv")
sand_fields = ["group", "n", "chargeoff_rate"]
with open(sand_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=sand_fields)
    writer.writeheader()
    writer.writerows(sand_rows)
print(f"  wrote {sand_path}")

# Descriptive stats for summary
sand_gap = None
if len(sand_rows) == 2:
    rates = {r["group"]: r["chargeoff_rate"] for r in sand_rows}
    if "AZ/FL/NV/CA" in rates and "Other" in rates:
        sand_gap = round(rates["AZ/FL/NV/CA"] - rates["Other"], 6)

# ---------------------------------------------------------------------------
# 9. Extract key results for reporting
# ---------------------------------------------------------------------------
def get_phi(sector):
    row = next((r for r in triple_rows if r["sector"] == sector), None)
    if row is None:
        return float("nan"), float("nan"), float("nan"), float("nan")
    return row["phi"], row["se"], row["t"], row["p_value"]


def get_gamma(sector, sample="full"):
    row = next((r for r in stability_rows if r["sector"] == sector), None)
    if row is None:
        return float("nan"), float("nan"), float("nan"), float("nan"), float("nan")
    if sample == "full":
        return row["gamma_full"], row["se_full"]
    else:
        return row["gamma_exclgfc"], row["se_exclgfc"]


# Summary statistics
key_sectors_ordered = [("53", "RE(53)"), ("23", "Const(23)"),
                       ("52", "Fin(52)"), ("72", "Accom(72)")]

# Average |phi| significance for property sectors
phi_signs_prop = []
for ks in ["53", "23", "52"]:
    phi, se, t, p = get_phi(ks)
    if not np.isnan(phi):
        phi_signs_prop.append(phi)

# Average ratio for key sectors
key_ratios = []
for ks in ["53", "23", "52", "72"]:
    row = next((r for r in stability_rows if r["sector"] == ks), None)
    if row and not np.isnan(row["ratio"]):
        key_ratios.append(row["ratio"])
avg_ratio = round(np.nanmean(key_ratios), 4) if key_ratios else float("nan")

# ---------------------------------------------------------------------------
# 10. Write model_summary.txt
# ---------------------------------------------------------------------------
summary_path = os.path.join(OUT_DIR, "model_summary.txt")
with open(summary_path, "w") as f:
    f.write("=" * 72 + "\n")
    f.write("SBA 7(a) Macro Triple-Diff Stress Test\n")
    f.write("=" * 72 + "\n\n")

    f.write("QUESTION: Is the ~66% sector x crisis absorption (macro-mechanism)\n")
    f.write("genuine cross-locality transmission, or mechanical GFC collinearity?\n\n")

    f.write("SPEC B — Triple-difference: Within-crisis cross-locality\n")
    f.write("-" * 60 + "\n")
    f.write("Model: chgoff ~ C(naics2)*crisis + C(naics2):crisis:shockint\n")
    f.write("               + C(naics2):shockint + crisis:shockint + X | fips5\n")
    f.write(f"  shockint = min(dHPI_3yr) per fips5 over fy {SHOCK_FY_MIN}-{SHOCK_FY_MAX}\n")
    f.write("  fips5 FE absorb fixed locality quality\n")
    f.write("  phi = C(naics2):crisis:shockint coefficient\n")
    f.write("  SIGN CONVENTION: shockint is NEGATIVE for hard-hit localities.\n")
    f.write("  phi < 0 means: harder-hit localities amplified that sector's\n")
    f.write("  crisis default MORE => consistent with macro transmission (MACRO).\n")
    f.write("  phi ~ 0 means: no within-crisis cross-locality amplification\n")
    f.write("  => collinearity concern is valid.\n\n")

    f.write(f"  {'Sector':<14}  {'phi':>12}  {'se':>10}  {'t':>8}  {'p_value':>10}\n")
    for ks, lbl in key_sectors_ordered:
        phi, se, t, p = get_phi(ks)
        sig = "*" if (not np.isnan(p) and p < 0.05) else " "
        f.write(f"  {lbl:<14}  {phi:>12.6f}  {se:>10.6f}  {t:>8.3f}  {p:>10.6f}{sig}\n")
    f.write("\n")

    f.write("SPEC C — Out-of-GFC stability: gamma_s from C(naics2):dHPI_3yr\n")
    f.write("-" * 60 + "\n")
    f.write("Model: chgoff ~ C(naics2)*crisis + C(naics2):dHPI_3yr\n")
    f.write(f"               + C(naics2):dUR_3yr + dHPI_3yr + dUR_3yr + X | fy\n")
    f.write("  (i) Full (fy 2000-2015)  (ii) GFC-excluded (drop fy 2006-2009)\n")
    f.write("  ratio = gamma_exclgfc / gamma_full  (near 1 => stable; near 0 => GFC-specific)\n\n")

    f.write(f"  {'Sector':<14}  {'gamma_full':>12}  {'gamma_excl':>12}  {'ratio':>8}\n")
    for ks, lbl in key_sectors_ordered:
        row = next((r for r in stability_rows if r["sector"] == ks), None)
        if row:
            f.write(f"  {lbl:<14}  {row['gamma_full']:>12.6f}  "
                    f"{row['gamma_exclgfc']:>12.6f}  {row['ratio']:>8.4f}\n")
    f.write(f"\n  Average ratio (key sectors): {avg_ratio:.4f}\n\n")

    f.write("SAND-STATE vs REST (property sectors 53/23/52, crisis vintages)\n")
    f.write("-" * 60 + "\n")
    for r in sand_rows:
        f.write(f"  {r['group']:<15}  n={r['n']:>8,}  rate={r['chargeoff_rate']:.4f}\n")
    if sand_gap is not None:
        f.write(f"  Gap (sand - rest): {sand_gap:+.4f}\n")
    f.write("\n")

    f.write("VERDICT ON MACRO VS GFC-COLLINEARITY\n")
    f.write("-" * 60 + "\n")

    # Evaluate evidence
    phi_neg_prop = sum(1 for p in phi_signs_prop if p < 0)
    phi_sig_neg  = sum(1 for ks in ["53", "23", "52"]
                       if (get_phi(ks)[0] < 0 and get_phi(ks)[3] < 0.1))
    ratio_ok     = avg_ratio > 0.4 if not np.isnan(avg_ratio) else False

    if phi_neg_prop >= 2 and ratio_ok:
        verdict = "SUPPORTS GENUINE MACRO TRANSMISSION"
        f.write(f"  => {verdict}\n")
        f.write("  Both robustness designs point in the macro direction:\n")
        f.write(f"  (B) {phi_neg_prop}/3 property sectors have phi<0 (harder hit => more amplified).\n")
        f.write(f"  (C) Average gamma ratio = {avg_ratio:.3f} (loadings survive dropping GFC).\n")
        f.write("  The ~66% absorption is not purely GFC-collinearity.\n")
    elif phi_neg_prop >= 2 and not ratio_ok:
        verdict = "MIXED: Cross-locality signal but loadings GFC-specific"
        f.write(f"  => {verdict}\n")
        f.write(f"  (B) {phi_neg_prop}/3 property sectors have phi<0 (cross-locality OK).\n")
        f.write(f"  (C) Average gamma ratio = {avg_ratio:.3f} (loadings diminish out-of-GFC).\n")
        f.write("  Within-crisis variation consistent with macro; but identifying\n")
        f.write("  variation outside GFC is weak (GFC may dominate dHPI variation).\n")
    elif phi_neg_prop < 2 and ratio_ok:
        verdict = "MIXED: Loadings stable but no within-crisis cross-locality signal"
        f.write(f"  => {verdict}\n")
        f.write(f"  (B) Only {phi_neg_prop}/3 property sectors have phi<0.\n")
        f.write(f"  (C) Average gamma ratio = {avg_ratio:.3f} (loadings survive GFC exclusion).\n")
        f.write("  Macro loadings are real across time, but within-GFC localities\n")
        f.write("  do not differentially amplify property sectors.\n")
    else:
        verdict = "CONSISTENT WITH GFC-COLLINEARITY"
        f.write(f"  => {verdict}\n")
        f.write(f"  (B) Only {phi_neg_prop}/3 property sectors have phi<0.\n")
        f.write(f"  (C) Average gamma ratio = {avg_ratio:.3f} (loadings collapse out-of-GFC).\n")
        f.write("  The ~66% absorption may be a GFC-collinearity artifact.\n")

    f.write("\nCEILING / CAVEATS:\n")
    f.write("  - shockint is a REALIZED shock (not ex-ante): decomposition, not causal.\n")
    f.write("  - fips5 FE absorb FIXED locality quality but not crisis-sector-specific selection.\n")
    f.write("  - Non-GFC local downturns (2000-2005, 2010-2015) may be too small to\n")
    f.write("    identify sector x dHPI loadings with power => GFC could still dominate\n")
    f.write("    identifying variation even if ratios appear near 1.\n")
    f.write("  - LPM on resolved-only; ignores censoring.\n")

print(f"  wrote {summary_path}")

# ---------------------------------------------------------------------------
# 11. Write README.md
# ---------------------------------------------------------------------------
readme_path = os.path.join(OUT_DIR, "README.md")
with open(readme_path, "w") as f:
    f.write("# Macro Triple-Diff Stress Test\n\n")
    f.write("## Hypothesis\n\n")
    f.write("The macro-mechanism analysis (`analysis/macro-mechanism`) found that sector x\n")
    f.write("local-shock interactions (`C(naics2):dHPI_3yr`) absorb approximately 66% of\n")
    f.write("the sector x crisis dummy interaction. **Genuine MACRO transmission** predicts:\n\n")
    f.write("**(B) Triple-diff:** Within crisis years, *harder-hit localities* should amplify\n")
    f.write("property/cyclical sector defaults MORE. Specifically, the triple interaction\n")
    f.write("`C(naics2):crisis:shockint` (phi) should be **negative** for RE(53)/Construction(23)/\n")
    f.write("Finance(52) — since `shockint` is negative for hard-hit places, phi<0 means\n")
    f.write("'harder local shock => more sector amplification.' With `fips5` FE absorbing\n")
    f.write("fixed locality quality, this is **within-crisis cross-locality identification**.\n\n")
    f.write("**(C) Out-of-GFC stability:** The sector x dHPI loadings (gamma_s) estimated\n")
    f.write("on **non-GFC years** (dropping fy 2006-2009) should be similar to full-sample\n")
    f.write("loadings. `ratio = gamma_exclgfc / gamma_full` near 1 means the loadings\n")
    f.write("reflect stable cross-time co-movement, not GFC-specific variation.\n\n")
    f.write("## Disconfirming Evidence\n\n")
    f.write("**DISCONFIRM = GFC-collinearity:** The ~66% absorption is a re-parameterization\n")
    f.write("artifact because crisis years ARE when HPI fell, not genuine cross-locality signal.\n\n")
    f.write("Signs of disconfirmation:\n")
    f.write("- **(B)** phi ~ 0 for property/cyclical sectors (no within-crisis locality gradient)\n")
    f.write("- **(C)** gamma ratios << 0.5 for key sectors (loadings vanish outside GFC)\n\n")
    f.write("Either would support interpreting the macro-mechanism finding as GFC-collinearity.\n\n")
    f.write("## Method\n\n")
    f.write("### SPEC B (Triple Difference)\n\n")
    f.write("```\n")
    f.write("shockint per fips5 = min(dHPI_3yr) over approval years 2006-2010\n")
    f.write("sand_state = 1 if projectstate in {AZ, FL, NV, CA}\n")
    f.write("chgoff ~ C(naics2)*crisis + C(naics2):crisis:shockint\n")
    f.write("       + C(naics2):shockint + crisis:shockint + X | fips5\n")
    f.write("```\n\n")
    f.write("- `fips5` FE absorb time-invariant locality quality\n")
    f.write("- **Sign convention:** shockint < 0 for hard-hit places; phi < 0 means\n")
    f.write("  harder-hit localities amplified that sector more (MACRO signal)\n\n")
    f.write("### SPEC C (Out-of-GFC Stability)\n\n")
    f.write("```\n")
    f.write("chgoff ~ C(naics2)*crisis + C(naics2):dHPI_3yr + C(naics2):dUR_3yr\n")
    f.write("       + dHPI_3yr + dUR_3yr + X | fy\n")
    f.write("```\n\n")
    f.write("Fit on (i) full sample (fy 2000-2015), (ii) GFC-excluded (drop fy 2006-2009).\n")
    f.write("`ratio = gamma_exclgfc / gamma_full`.\n\n")
    f.write("- Controls X: `log_approval + C(term_bucket) + C(collateral) + C(revolver)`\n")
    f.write("- SE: CRV1 clustered by lender\n")
    f.write("- Deterministic: round coef/SE to 6dp before deriving t/p\n\n")
    f.write("## Outputs\n\n")
    f.write("- `triple_diff_coefs.csv` — phi (sector x crisis x shockint) for all sectors\n")
    f.write("- `nongfc_stability.csv` — gamma_full / gamma_exclgfc / ratio per sector\n")
    f.write("- `sand_state.csv` — charge-off rates sand-states vs rest (property sectors, crisis)\n")
    f.write("- `model_summary.txt` — verdict: genuine macro vs GFC-collinearity\n")
    f.write("- `summary.md` — narrative results with caveats\n")

print(f"  wrote {readme_path}")

# ---------------------------------------------------------------------------
# 12. Write summary.md
# ---------------------------------------------------------------------------
summary_md_path = os.path.join(OUT_DIR, "summary.md")
with open(summary_md_path, "w") as f:
    f.write("# Macro Triple-Diff Stress Test — Summary\n\n")
    f.write("## Background\n\n")
    f.write("The macro-mechanism analysis found that `C(naics2):dHPI_3yr` absorbs ~66%\n")
    f.write("of the sector x crisis interaction for key sectors (MSA-primary). The worry:\n")
    f.write("crisis vintages (2005-2009) ARE when HPI fell, so this could be mechanical\n")
    f.write("GFC-collinearity. Two designs test whether the signal is genuine.\n\n")

    f.write("## Spec B: Triple-Difference Results\n\n")
    f.write(f"**N = {n_full:,} loans** (with shockint, fips5 FE)\n\n")
    f.write("phi = C(naics2):crisis:shockint. Sign convention: shockint<0 for hard-hit\n")
    f.write("localities; phi<0 means harder-hit localities amplified that sector's crisis\n")
    f.write("defaults MORE (consistent with macro transmission).\n\n")
    f.write("| Sector | phi | se | t | p_value | Direction |\n")
    f.write("|--------|-----|----|----|---------|----------|\n")
    for ks, lbl in key_sectors_ordered:
        phi, se, t, p = get_phi(ks)
        direction = "MACRO (phi<0)" if phi < 0 else "Counter-MACRO (phi>0)" if phi > 0 else "n/a"
        sig = " *" if (not np.isnan(p) and p < 0.05) else ""
        f.write(f"| {lbl} | {phi:.6f} | {se:.6f} | {t:.3f} | {p:.6f}{sig} | {direction} |\n")
    f.write("\n")

    f.write("## Spec C: Out-of-GFC Stability\n\n")
    f.write("| Sector | gamma_full | gamma_exclgfc | ratio |\n")
    f.write("|--------|-----------|--------------|------|\n")
    for ks, lbl in key_sectors_ordered:
        row = next((r for r in stability_rows if r["sector"] == ks), None)
        if row:
            f.write(f"| {lbl} | {row['gamma_full']:.6f} | {row['gamma_exclgfc']:.6f} "
                    f"| {row['ratio']:.4f} |\n")
    f.write(f"\n**Average ratio (key sectors): {avg_ratio:.4f}**\n\n")
    f.write("ratio near 1 => gamma stable outside GFC => macro loadings are NOT GFC-specific.\n")
    f.write("ratio near 0 or negative => loadings vanish/flip outside GFC => collinearity.\n\n")

    f.write("## Sand-State Charge-Off Gap\n\n")
    f.write("Property sectors (53, 23, 52), crisis vintages only:\n\n")
    f.write("| Group | N | Charge-Off Rate |\n")
    f.write("|-------|---|----------------|\n")
    for r in sand_rows:
        f.write(f"| {r['group']} | {r['n']:,} | {r['chargeoff_rate']:.4f} |\n")
    if sand_gap is not None:
        f.write(f"\nGap (sand-states - rest): {sand_gap:+.4f} ({sand_gap*100:+.1f} pp)\n\n")

    f.write("## Verdict\n\n")
    # Repeat verdict from model_summary
    if phi_neg_prop >= 2 and ratio_ok:
        f.write("**SUPPORTS GENUINE MACRO TRANSMISSION.** Both designs show evidence\n")
        f.write("of real cross-locality amplification that survives GFC exclusion.\n")
    elif phi_neg_prop >= 2 and not ratio_ok:
        f.write("**MIXED.** Within-crisis locality gradient found (B), but loadings\n")
        f.write("are weaker outside GFC (C). Macro signal exists but GFC-specific variation\n")
        f.write("dominates the dHPI identification.\n")
    elif phi_neg_prop < 2 and ratio_ok:
        f.write("**MIXED.** dHPI loadings stable across time, but within-crisis\n")
        f.write("locality gradient absent. Macro operates through time but not space.\n")
    else:
        f.write("**CONSISTENT WITH GFC-COLLINEARITY.** The ~66% absorption may\n")
        f.write("reflect mechanical timing (crisis years = HPI decline years), not\n")
        f.write("genuine cross-locality macro transmission.\n")
    f.write("\n")

    f.write("## Honest Caveats / Ceiling\n\n")
    f.write("- `shockint` and `dHPI_3yr` are **realized** forward shocks (post-origination).\n")
    f.write("  These are decompositions with labeled residuals, not causal estimates.\n")
    f.write("- `fips5` FE absorb **fixed** locality quality; crisis-sector-specific\n")
    f.write("  selection (e.g., lending to weaker RE borrowers in bust areas) is not controlled.\n")
    f.write("- Non-GFC local downturns (2000-2005, 2010-2015) may be **too small** to\n")
    f.write("  identify sector x dHPI loadings with sufficient power. The GFC may still\n")
    f.write("  dominate identifying variation even when ratios appear stable.\n")
    f.write("- `dUR_3yr` is state-level, not MSA-level. CRV1 clusters by lender.\n")
    f.write("- LPM on resolved-only loans; ignores censoring of active loans.\n")

print(f"  wrote {summary_md_path}")

# ---------------------------------------------------------------------------
# 13. Console summary
# ---------------------------------------------------------------------------
print("\n" + "=" * 60)
print("HEADLINE RESULTS — MACRO TRIPLE-DIFF STRESS TEST")
print("=" * 60)
print(f"\nSpec B: Triple-difference phi (sector x crisis x shockint)")
print(f"  Sign: phi<0 => harder-hit localities amplified that sector more (MACRO)")
print(f"  {'Sector':<14}  {'phi':>10}  {'se':>10}  {'t':>8}  {'p':>10}  sig")
for ks, lbl in key_sectors_ordered:
    phi, se, t, p = get_phi(ks)
    sig = "*" if (not np.isnan(p) and p < 0.05) else " "
    print(f"  {lbl:<14}  {phi:>10.6f}  {se:>10.6f}  {t:>8.3f}  {p:>10.6f}  {sig}")

print(f"\nSpec C: Out-of-GFC stability (gamma = C(naics2):dHPI_3yr coef)")
print(f"  ratio = gamma_exclgfc / gamma_full  (near 1 = stable)")
print(f"  {'Sector':<14}  {'gamma_full':>12}  {'gamma_excl':>12}  {'ratio':>8}")
for ks, lbl in key_sectors_ordered:
    row = next((r for r in stability_rows if r["sector"] == ks), None)
    if row:
        print(f"  {lbl:<14}  {row['gamma_full']:>12.6f}  "
              f"{row['gamma_exclgfc']:>12.6f}  {row['ratio']:>8.4f}")
print(f"  Average ratio (key): {avg_ratio:.4f}")

print(f"\nSand-state charge-off (property sectors 53/23/52, crisis):")
for r in sand_rows:
    print(f"  {r['group']:<15}  n={r['n']:>8,}  rate={r['chargeoff_rate']:.4f}")
if sand_gap is not None:
    print(f"  Gap: {sand_gap:+.4f}")
