#!/usr/bin/env python3
"""
ANALYSIS: Macro mechanism test — adjudicating MACRO (local house-price / unemployment
shock) vs UNDERWRITING / SECTOR-SPECIFIC DEMAND as the driver of SBA 7(a) sector
"crisis amplification".

Hypothesis (before running):
    (H1-MACRO-ABSORPTION) A properly-specified sector x local-shock interaction
    (C(naics2):dHPI_3yr and C(naics2):dUR_3yr, where dHPI_3yr is the county/MSA-level
    3-year HPI change) absorbs a SUBSTANTIAL share (>15-20%) of the sector x crisis
    dummy interaction.  If the amplification mechanism is primarily macro transmission —
    local house-price collapse hitting real estate, construction, and finance sector
    borrowers especially hard — then conditioning on the realized local shock should
    explain much of the crisis dummy's heterogeneity across sectors.

    The MSA-subsample (geo_res='msa') is the PRIMARY specification because MSA-level
    HPI shocks are sharper (they vary within state) and more precisely assigned than
    state-level averages.

Disconfirming:
    (D1-SMALL-ABSORPTION) If the measured sector x local-shock absorbs LITTLE of the
    sector x crisis dummy (<~15%), this indicates that sector-specific underwriting
    laxity, borrower-quality selection, or demand collapse unrelated to local house
    prices is the operative mechanism — not macro transmission per se.  The scalar
    HPI attempt (analysis/macro-hpi) found ~1.8% average shrinkage, consistent with
    this disconfirmation: a state-level scalar shock is orthogonal by construction to
    a sector-specific crisis interaction.

    (D2-COVERAGE-CAVEAT) dHPI_3yr is a REALIZED forward shock (post-origination),
    not an ex-ante predictor.  The decomposition identifies what fraction of
    crisis-era defaults co-move with local price shocks, not a causal effect.
    dUR is state-level, not county/MSA-level.  Resolved-only ignores censoring.
    LPM.  These ceilings mean even a correctly specified macro model may understate
    true absorption.

Method:
    Linear probability model (OLS via pyfixest) on resolved SBA 7(a) loans,
    FY2000-2015, valid 2-digit NAICS, non-null bankname.

    crisis = 1 if approval FY in 2005-2009.
    dHPI_3yr = county/MSA-level 3-year forward HPI change from macro_panel.
    dUR_3yr  = state-level 3-year forward unemployment rate change.

    A0: chgoff ~ C(naics2)*crisis + controls | fy
    A1: chgoff ~ C(naics2)*crisis + C(naics2):dHPI_3yr + C(naics2):dUR_3yr
              + dHPI_3yr + dUR_3yr + controls | fy

    A0 and A1 run on the IDENTICAL sample (loans with non-null dHPI_3yr).
    ALSO run both on the MSA-covered subsample (geo_res='msa') as the primary.

    SEs: CRV1 clustered by lender.  Determinism: round coef/SE to 6dp, derive t/p.

Key sectors of interest: Real Estate (53), Construction (23), Finance (52),
    Accommodation & Food Services (72).  Reference sector: 62 (Health Care).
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

PARQUET      = os.path.join(parquet_dir(), "sba_7a.parquet")
GEO_PARQUET  = os.path.join(parquet_dir(), "geo_crosswalk.parquet")
MACRO_PARQUET = os.path.join(parquet_dir(), "macro_panel.parquet")
OUT_DIR      = HERE

REF_NAICS2    = "62"
TERM_ORDER    = ["<=84", "85-120", ">120", "unk"]
CRISIS_FY_MIN = 2005
CRISIS_FY_MAX = 2009
KEY_SECTORS   = {"53", "23", "52", "72"}  # RE, Construction, Finance, Accommodation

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
# 1. Load loan-level data with geo + macro joins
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
ORDER BY l.fy, l.naics2, l.bankname
""").df()

con.close()
print(f"  Loaded {len(df):,} loans after geo+macro join (dHPI_3yr non-null)")

# ---------------------------------------------------------------------------
# 2. Set categorical reference levels (same convention as sector-vintage)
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

# Subsamples
df_full = df.copy()
df_msa  = df[df["geo_res"] == "msa"].copy()

n_full = len(df_full)
n_msa  = len(df_msa)
print(f"  Full sample: N={n_full:,}")
print(f"  MSA sample:  N={n_msa:,}")

# ---------------------------------------------------------------------------
# 3. Determinism helper: round coef/se before deriving t/p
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
        term    = str(row["Coefficient"])
        coef    = round(float(row["Estimate"]),    6)
        se      = round(float(row["Std. Error"]), 6)
        t, p    = compute_t_p(coef, se)
        result[term] = {"coef": coef, "se": se, "t": t, "p": p}
    return result


# ---------------------------------------------------------------------------
# 4. Fit models A0 and A1 on full sample and MSA sample
# ---------------------------------------------------------------------------
controls = "log_approval + C(term_bucket) + C(collateral) + C(revolver)"
FML_A0   = f"chgoff ~ C(naics2)*crisis + {controls} | fy"
FML_A1   = (f"chgoff ~ C(naics2)*crisis + C(naics2):dHPI_3yr + C(naics2):dUR_3yr"
            f" + dHPI_3yr + dUR_3yr + {controls} | fy")


def fit_models(data, label):
    """Fit A0 and A1 on the given dataframe. Returns (a0, a1) model objects."""
    print(f"[{label}] Fitting A0: {FML_A0}")
    a0 = pf.feols(FML_A0, data=data, vcov={"CRV1": "lender"})
    print(f"[{label}] A0 done.")
    print(f"[{label}] Fitting A1: {FML_A1}")
    a1 = pf.feols(FML_A1, data=data, vcov={"CRV1": "lender"})
    print(f"[{label}] A1 done.")
    return a0, a1


a0_full, a1_full = fit_models(df_full, "full")
a0_msa,  a1_msa  = fit_models(df_msa,  "msa")

# ---------------------------------------------------------------------------
# 5. Extract coefficient maps
# ---------------------------------------------------------------------------
cm_a0_full = extract_coef_map(a0_full)
cm_a1_full = extract_coef_map(a1_full)
cm_a0_msa  = extract_coef_map(a0_msa)
cm_a1_msa  = extract_coef_map(a1_msa)


def get_crisis_coef(coef_map, sector):
    """Return (delta, se) for C(naics2)[T.{sector}]:crisis, or (nan, nan)."""
    key = f"C(naics2)[T.{sector}]:crisis"
    if key in coef_map:
        e = coef_map[key]
        return e["coef"], e["se"]
    return float("nan"), float("nan")


# ---------------------------------------------------------------------------
# 6. Joint Wald test on all sector:crisis terms in A1
# ---------------------------------------------------------------------------
def wald_joint_crisis(model):
    """
    Run joint chi2 Wald test on all C(naics2)[T.xx]:crisis terms in model.
    Returns p-value as float, or nan if fewer than 1 such term is found.
    """
    names = model._coefnames
    idx   = [i for i, nm in enumerate(names) if ":crisis" in str(nm)
             and "C(naics2)" in str(nm) and "dHPI" not in str(nm) and "dUR" not in str(nm)]
    if not idx:
        return float("nan")
    k   = model._k
    R   = np.zeros((len(idx), k))
    for row_i, col_i in enumerate(idx):
        R[row_i, col_i] = 1.0
    q   = np.zeros(len(idx))
    model.wald_test(R=R, q=q, distribution="chi2")
    return float(model._p_value)


print("Computing joint Wald tests...")
wald_a1_full = round(wald_joint_crisis(a1_full), 6)
wald_a1_msa  = round(wald_joint_crisis(a1_msa),  6)
print(f"  Joint Wald p (A1 full): {wald_a1_full}")
print(f"  Joint Wald p (A1 msa):  {wald_a1_msa}")

# ---------------------------------------------------------------------------
# 7. Build interaction_absorption.csv
# ---------------------------------------------------------------------------
# All non-reference sectors, sorted ascending by sector code
all_sectors = sorted([s for s in naics_cats if s != REF_NAICS2])

absorption_rows = []

for sector in all_sectors:
    for sample_label, cm_a0, cm_a1 in [
        ("full", cm_a0_full, cm_a1_full),
        ("msa",  cm_a0_msa,  cm_a1_msa),
    ]:
        d0, se0 = get_crisis_coef(cm_a0, sector)
        d1, se1 = get_crisis_coef(cm_a1, sector)

        if not np.isnan(d0) and not np.isnan(d1) and d0 != 0:
            pct_absorbed = round((d0 - d1) / abs(d0) * 100, 4)
        else:
            pct_absorbed = float("nan")

        absorption_rows.append({
            "sector":       sector,
            "sample":       sample_label,
            "delta_A0":     d0,
            "se_A0":        se0,
            "delta_A1":     d1,
            "se_A1":        se1,
            "pct_absorbed": pct_absorbed,
        })

# Stable ORDER BY: sector ASC, sample ASC (full before msa alphabetically)
absorption_rows.sort(key=lambda r: (r["sector"], r["sample"]))

# Append joint Wald rows
absorption_rows.append({
    "sector":       "JOINT_WALD",
    "sample":       "full",
    "delta_A0":     float("nan"),
    "se_A0":        float("nan"),
    "delta_A1":     float("nan"),
    "se_A1":        float("nan"),
    "pct_absorbed": float("nan"),
    "wald_p_crisis_in_A1": wald_a1_full,
})
absorption_rows.append({
    "sector":       "JOINT_WALD",
    "sample":       "msa",
    "delta_A0":     float("nan"),
    "se_A0":        float("nan"),
    "delta_A1":     float("nan"),
    "se_A1":        float("nan"),
    "pct_absorbed": float("nan"),
    "wald_p_crisis_in_A1": wald_a1_msa,
})

# Add wald_p_crisis_in_A1 col to all regular rows too (blank)
for r in absorption_rows:
    if "wald_p_crisis_in_A1" not in r:
        r["wald_p_crisis_in_A1"] = ""

abs_path   = os.path.join(OUT_DIR, "interaction_absorption.csv")
abs_fields = [
    "sector", "sample",
    "delta_A0", "se_A0",
    "delta_A1", "se_A1",
    "pct_absorbed",
    "wald_p_crisis_in_A1",
]
with open(abs_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=abs_fields)
    writer.writeheader()
    writer.writerows(absorption_rows)
print(f"  wrote {abs_path}  ({len(absorption_rows)} rows)")

# Verify key sectors are present
present_sectors = {r["sector"] for r in absorption_rows}
for ks in KEY_SECTORS:
    assert ks in present_sectors, f"Key sector {ks} missing from absorption CSV!"

# ---------------------------------------------------------------------------
# 8. Extract key macro coefficients for reporting
# ---------------------------------------------------------------------------
def get_coef_entry(cm, key):
    return cm.get(key, {"coef": float("nan"), "se": float("nan"),
                        "t": float("nan"), "p": float("nan")})


dhpi_full = get_coef_entry(cm_a1_full, "dHPI_3yr")
dur_full  = get_coef_entry(cm_a1_full, "dUR_3yr")
dhpi_msa  = get_coef_entry(cm_a1_msa,  "dHPI_3yr")
dur_msa   = get_coef_entry(cm_a1_msa,  "dUR_3yr")


# Compute absorption summaries for KEY sectors
def sector_absorption(sector, sample_label):
    row = next(
        (r for r in absorption_rows
         if r["sector"] == sector and r["sample"] == sample_label),
        None,
    )
    if row is None:
        return float("nan"), float("nan"), float("nan"), float("nan"), float("nan")
    return row["delta_A0"], row["se_A0"], row["delta_A1"], row["se_A1"], row["pct_absorbed"]


# ---------------------------------------------------------------------------
# 9. Write model_summary.txt
# ---------------------------------------------------------------------------
summary_path = os.path.join(OUT_DIR, "model_summary.txt")
with open(summary_path, "w") as f:
    f.write("=" * 72 + "\n")
    f.write("SBA 7(a) Macro Mechanism Test — Sector x Local-Shock Absorption\n")
    f.write("=" * 72 + "\n\n")

    f.write("HEADLINE\n")
    f.write("  Does a sector x local-shock interaction (C(naics2):dHPI_3yr +\n")
    f.write("  C(naics2):dUR_3yr, county/MSA-level) ABSORB the sector x crisis\n")
    f.write("  dummy interaction from A0?\n\n")

    f.write("SAMPLE\n")
    f.write(f"  Full (dHPI_3yr non-null):   N = {n_full:>9,}\n")
    f.write(f"  MSA-subsample (PRIMARY):    N = {n_msa:>9,}\n\n")

    f.write("MACRO MAIN COEFFICIENTS (A1)\n")
    f.write(f"  dHPI_3yr [full]:  coef={dhpi_full['coef']:>9.6f}  SE={dhpi_full['se']:>9.6f}"
            f"  t={dhpi_full['t']:>8.3f}  p={dhpi_full['p']:.6f}\n")
    f.write(f"  dUR_3yr  [full]:  coef={dur_full['coef']:>9.6f}  SE={dur_full['se']:>9.6f}"
            f"  t={dur_full['t']:>8.3f}  p={dur_full['p']:.6f}\n")
    f.write(f"  dHPI_3yr [msa]:   coef={dhpi_msa['coef']:>9.6f}  SE={dhpi_msa['se']:>9.6f}"
            f"  t={dhpi_msa['t']:>8.3f}  p={dhpi_msa['p']:.6f}\n")
    f.write(f"  dUR_3yr  [msa]:   coef={dur_msa['coef']:>9.6f}  SE={dur_msa['se']:>9.6f}"
            f"  t={dur_msa['t']:>8.3f}  p={dur_msa['p']:.6f}\n\n")

    f.write("KEY SECTOR x CRISIS ABSORPTION (sector:crisis delta_A0 -> delta_A1)\n")
    f.write(f"  {'Sector':<10}  {'Sample':<6}  {'delta_A0':>10}  {'delta_A1':>10}"
            f"  {'pct_absorbed':>14}\n")
    for sector, label in [("53", "RE(53)"), ("23", "Const(23)"),
                           ("52", "Fin(52)"), ("72", "Accom(72)")]:
        for samp in ["full", "msa"]:
            d0, se0, d1, se1, pct = sector_absorption(sector, samp)
            f.write(f"  {label:<10}  {samp:<6}  {d0:>10.6f}  {d1:>10.6f}"
                    f"  {pct:>14.2f}%\n")
    f.write("\n")

    f.write(f"  Joint Wald p on all sector:crisis in A1 (full): {wald_a1_full:.6f}\n")
    f.write(f"  Joint Wald p on all sector:crisis in A1 (msa):  {wald_a1_msa:.6f}\n\n")

    f.write("MACRO-VS-UNDERWRITING VERDICT (MSA-PRIMARY)\n")
    # Compute average absorption for key sectors in MSA
    msa_absorptions = []
    for ks in ["53", "23", "52", "72"]:
        _, _, _, _, pct = sector_absorption(ks, "msa")
        if not np.isnan(pct):
            msa_absorptions.append(pct)
    if msa_absorptions:
        avg_msa_abs = round(np.mean(msa_absorptions), 2)
        f.write(f"  Average absorption across RE/Construction/Finance/Accommodation"
                f" (MSA): {avg_msa_abs:.2f}%\n")
        if avg_msa_abs >= 15:
            f.write("  => SUPPORTS MACRO TRANSMISSION channel: sector x local-shock\n")
            f.write("     explains a substantial fraction of the crisis interaction.\n")
        else:
            f.write("  => SECTOR-SPECIFIC UNDERWRITING / DEMAND CHANNEL: the local-shock\n")
            f.write("     interaction explains little of the crisis interaction pattern.\n")
            f.write("     Sector-specific underwriting, borrower quality, or demand collapse\n")
            f.write("     (orthogonal to local house prices) appears to dominate.\n")
    f.write("\n")

    f.write("NOTE: dHPI_3yr is a REALIZED forward shock (post-origination) — this is\n")
    f.write("a DECOMPOSITION WITH A LABELED RESIDUAL, not clean causal identification.\n")
    f.write("Even a small measured absorption is informative: it bounds how much of\n")
    f.write("the crisis amplification can be attributed to local price dynamics.\n")

print(f"  wrote {summary_path}")

# ---------------------------------------------------------------------------
# 10. Write README.md
# ---------------------------------------------------------------------------
readme_path = os.path.join(OUT_DIR, "README.md")
with open(readme_path, "w") as f:
    f.write("# Macro Mechanism Test: Sector x Local-Shock Absorption\n\n")
    f.write("## Hypothesis\n\n")
    f.write("If the SBA 7(a) sector 'crisis amplification' (the finding that Real Estate,\n")
    f.write("Construction, Finance, and Accommodation sectors charge off disproportionately\n")
    f.write("more during crisis-vintage loans) is driven by **macro transmission** — local\n")
    f.write("house-price collapse hitting property-exposed sectors — then conditioning on\n")
    f.write("a sector x local-shock interaction (`C(naics2):dHPI_3yr`) should absorb a\n")
    f.write("**substantial share** of the sector x crisis dummy interaction.\n\n")
    f.write("The MSA-level HPI shock (`dHPI_3yr`, 3-year forward change in county/MSA\n")
    f.write("house price index) is entered at the **same interaction order** as the crisis\n")
    f.write("dummy — `C(naics2):dHPI_3yr` — so the test is properly specified.\n")
    f.write("State-unemployment change (`dUR_3yr`) is included as a parallel labor-market shock.\n\n")
    f.write("## Disconfirming Evidence\n\n")
    f.write("**DISCONFIRM** = the sector x local-shock absorbs **little** (<~15%) of the\n")
    f.write("sector x crisis interaction.\n\n")
    f.write("This would indicate that sector-specific underwriting laxity, borrower-quality\n")
    f.write("selection, or demand collapse (orthogonal to local house prices) is the\n")
    f.write("operative mechanism — not macro transmission.\n\n")
    f.write("The prior scalar-HPI attempt (`analysis/macro-hpi`) found ~1.8% average\n")
    f.write("shrinkage, consistent with disconfirmation: a state-level scalar shock is\n")
    f.write("orthogonal by construction to a sector-specific crisis interaction.\n\n")
    f.write("## Method\n\n")
    f.write("- **A0**: `chgoff ~ C(naics2)*crisis + controls | fy`\n")
    f.write("- **A1**: `chgoff ~ C(naics2)*crisis + C(naics2):dHPI_3yr + C(naics2):dUR_3yr`\n")
    f.write("  `+ dHPI_3yr + dUR_3yr + controls | fy`\n\n")
    f.write("Nested; run on the **identical sample** (dHPI_3yr non-null).\n")
    f.write("Also run on MSA-covered subsample (`geo_res='msa'`) as the **primary** specification.\n\n")
    f.write("- Controls: `log_approval + C(term_bucket) + C(collateral) + C(revolver)`\n")
    f.write("- Fixed effects: approval FY (absorbs crisis main effect)\n")
    f.write("- SE: CRV1 clustered by lender\n")
    f.write("- Deterministic: round coef/SE to 6dp before deriving t/p\n\n")
    f.write("## Data\n\n")
    f.write("- SBA 7(a) resolved loans, FY2000-2015, valid 2-digit NAICS, non-null bankname\n")
    f.write("- Geo: `geo_crosswalk.parquet` (projectstate x projectcounty -> fips5, cbsa, geo_res)\n")
    f.write("- Macro: `macro_panel.parquet` (fips5, year -> dHPI_3yr, dUR_3yr)\n")
    f.write("- dHPI_3yr coverage: ~90% of resolved loans; dUR_3yr is state-level\n\n")
    f.write("## Outputs\n\n")
    f.write("- `interaction_absorption.csv` — per-sector absorption table\n")
    f.write("- `model_summary.txt` — headline macro-vs-underwriting verdict\n")
    f.write("- `summary.md` — narrative with caveats\n")

print(f"  wrote {readme_path}")

# ---------------------------------------------------------------------------
# 11. Write summary.md
# ---------------------------------------------------------------------------
summary_md_path = os.path.join(OUT_DIR, "summary.md")

# Compute summary stats
msa_absorptions_dict = {}
full_absorptions_dict = {}
for ks in ["53", "23", "52", "72"]:
    _, _, _, _, pct_m = sector_absorption(ks, "msa")
    _, _, _, _, pct_f = sector_absorption(ks, "full")
    msa_absorptions_dict[ks] = pct_m
    full_absorptions_dict[ks] = pct_f

avg_msa  = round(np.nanmean(list(msa_absorptions_dict.values())), 2)
avg_full = round(np.nanmean(list(full_absorptions_dict.values())), 2)

with open(summary_md_path, "w") as f:
    f.write("# Macro Mechanism Test — Summary\n\n")
    f.write("## Headline: Absorption Results\n\n")
    f.write("### MSA-Primary (geo_res='msa')\n\n")
    f.write(f"**N = {n_msa:,} loans** (MSA-covered, dHPI_3yr non-null)\n\n")
    f.write("| Sector | delta_A0 | delta_A1 | % Absorbed |\n")
    f.write("|--------|----------|----------|------------|\n")
    for ks, label in [("53", "RE (53)"), ("23", "Construction (23)"),
                       ("52", "Finance (52)"), ("72", "Accommodation (72)")]:
        d0, _, d1, _, pct = sector_absorption(ks, "msa")
        f.write(f"| {label} | {d0:.6f} | {d1:.6f} | {pct:.2f}% |\n")
    f.write(f"\n**Average absorption (MSA): {avg_msa:.2f}%**\n\n")
    f.write(f"Joint Wald p on sector:crisis in A1 (MSA): {wald_a1_msa:.6f}\n\n")

    f.write("### Full Sample\n\n")
    f.write(f"**N = {n_full:,} loans** (all geo with dHPI_3yr non-null)\n\n")
    f.write("| Sector | delta_A0 | delta_A1 | % Absorbed |\n")
    f.write("|--------|----------|----------|------------|\n")
    for ks, label in [("53", "RE (53)"), ("23", "Construction (23)"),
                       ("52", "Finance (52)"), ("72", "Accommodation (72)")]:
        d0, _, d1, _, pct = sector_absorption(ks, "full")
        f.write(f"| {label} | {d0:.6f} | {d1:.6f} | {pct:.2f}% |\n")
    f.write(f"\n**Average absorption (full): {avg_full:.2f}%**\n\n")

    f.write("## Macro Coefficients (A1)\n\n")
    f.write("| Variable | Sample | Coef | SE | t | p |\n")
    f.write("|----------|--------|------|----|---|---|\n")
    for var, label, cm in [
        ("dHPI_3yr", "full", cm_a1_full),
        ("dUR_3yr",  "full", cm_a1_full),
        ("dHPI_3yr", "msa",  cm_a1_msa),
        ("dUR_3yr",  "msa",  cm_a1_msa),
    ]:
        e = get_coef_entry(cm, var)
        f.write(f"| {var} | {label} | {e['coef']:.6f} | {e['se']:.6f}"
                f" | {e['t']:.3f} | {e['p']:.6f} |\n")
    f.write("\n")

    f.write("## Context and Caveats\n\n")
    f.write("**Comparison with prior analyses:**\n")
    f.write("- `analysis/sector-vintage`: established the sector x crisis interaction\n")
    f.write("  (RE, Finance, Construction amplify in crisis vintage).\n")
    f.write("- `analysis/macro-hpi`: state-scalar HPI absorbed ~1.8% of the interaction\n")
    f.write("  (disconfirmed — scalar shock orthogonal to sector-specific interaction by construction).\n")
    f.write("- This analysis: sector x county/MSA HPI shock, same interaction order.\n\n")

    f.write("**Honest ceiling on absorption estimates:**\n\n")
    f.write("1. `dHPI_3yr` is a REALIZED post-origination shock (not ex-ante). Including\n")
    f.write("   it decomposes the outcome into 'what co-moved with local price shocks'\n")
    f.write("   vs 'residual', not a causal effect. This is a DECOMPOSITION WITH A\n")
    f.write("   LABELED RESIDUAL.\n")
    f.write("2. `dUR_3yr` is state-level, not MSA-level — imprecise for within-state variation.\n")
    f.write("3. dHPI coverage: ~90% overall; MSA subsample has better coverage by\n")
    f.write("   construction (MSA-assigned loans have FHFA HPI).\n")
    f.write("4. LPM on resolved-only loans; ignores censoring.\n")
    f.write("5. Sector-specific confounders (underwriting standards, borrower quality,\n")
    f.write("   demand shifts) are not fully controlled.\n\n")

    verdict = ("MACRO TRANSMISSION" if avg_msa >= 15
               else "SECTOR-SPECIFIC UNDERWRITING / DEMAND")
    f.write(f"## Verdict (MSA-primary): {verdict}\n\n")
    if avg_msa >= 15:
        f.write("The sector x local-shock interaction absorbs a substantial fraction of\n")
        f.write("the sector x crisis dummy, consistent with macro (house-price) transmission.\n")
    else:
        f.write("The sector x local-shock interaction absorbs little of the sector x crisis\n")
        f.write("dummy (<15% average for key sectors). The residual is large. Sector-specific\n")
        f.write("underwriting, borrower quality, or demand collapse orthogonal to local\n")
        f.write("house-price dynamics appears to dominate the amplification mechanism.\n")

print(f"  wrote {summary_md_path}")

# ---------------------------------------------------------------------------
# 12. Console summary
# ---------------------------------------------------------------------------
print("\n" + "=" * 60)
print("HEADLINE RESULTS — MACRO MECHANISM TEST")
print("=" * 60)
print(f"N full = {n_full:,}   N msa = {n_msa:,}")
print(f"\ndHPI_3yr main [full]: coef={dhpi_full['coef']:.6f}  SE={dhpi_full['se']:.6f}"
      f"  t={dhpi_full['t']:.3f}  p={dhpi_full['p']:.6f}")
print(f"dUR_3yr  main [full]: coef={dur_full['coef']:.6f}  SE={dur_full['se']:.6f}"
      f"  t={dur_full['t']:.3f}  p={dur_full['p']:.6f}")
print(f"dHPI_3yr main [msa]:  coef={dhpi_msa['coef']:.6f}  SE={dhpi_msa['se']:.6f}"
      f"  t={dhpi_msa['t']:.3f}  p={dhpi_msa['p']:.6f}")
print(f"dUR_3yr  main [msa]:  coef={dur_msa['coef']:.6f}  SE={dur_msa['se']:.6f}"
      f"  t={dur_msa['t']:.3f}  p={dur_msa['p']:.6f}")
print()
print(f"{'Sector':<14}  {'full A0':>10}  {'full A1':>10}  {'full%':>8}"
      f"  {'msa A0':>10}  {'msa A1':>10}  {'msa%':>8}")
for ks, lbl in [("53", "RE(53)"), ("23", "Const(23)"), ("52", "Fin(52)"), ("72", "Accom(72)")]:
    fd0, _, fd1, _, fpct = sector_absorption(ks, "full")
    md0, _, md1, _, mpct = sector_absorption(ks, "msa")
    print(f"  {lbl:<12}  {fd0:>10.4f}  {fd1:>10.4f}  {fpct:>7.2f}%"
          f"  {md0:>10.4f}  {md1:>10.4f}  {mpct:>7.2f}%")
print()
print(f"Average absorption (MSA, key sectors):  {avg_msa:.2f}%")
print(f"Average absorption (full, key sectors): {avg_full:.2f}%")
print(f"Joint Wald p on sector:crisis in A1 (MSA):  {wald_a1_msa:.6f}")
print(f"Joint Wald p on sector:crisis in A1 (full): {wald_a1_full:.6f}")
