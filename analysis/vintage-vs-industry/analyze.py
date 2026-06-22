#!/usr/bin/env python3
"""
ANALYSIS: Does the SBA 7(a) industry charge-off ranking survive holding vintage fixed?
Plus dollar-weighted severity. (Addresses OPEN_QUESTIONS #1 and #3.)

Background: the first cut (analysis/chargeoff-by-naics) found a ~2.3x industry spread but
also a much larger vintage spread (~1% -> 31.6% GFC peak). The high-charge-off sectors
(finance/RE intermediaries) are concentrated in the 2005-2007 boom, so the industry signal
is partly confounded with vintage. This session tests whether industry is a *stable* risk
factor net of vintage.

Hypothesis (directional, before running):
  The industry charge-off RANKING is robust to vintage: Health Care/Agriculture stay low and
  Real Estate/Retail stay high within individual approval years, and a vintage-adjusted sector
  effect preserves that ordering. Separately, vintage explains MORE of loan-level charge-off
  variance than sector does (vintage dominates industry).

Disconfirming result:
  If the sector ranking scrambles year to year (low rank correlation with the pooled ranking)
  OR the vintage-adjusted sector effects collapse toward zero, then "industry" is largely an
  artifact of which sectors borrowed in bad vintages, not a stable risk factor.

Method: 7(a), resolved-only (PIF/CHGOFF), approval FY2000-2015, valid 2-digit NAICS.
  - sector x year charge-off rates;
  - vintage-adjusted sector effect = sum_y n_sy*(rate_sy - rate_y) / sum_y n_sy
    (sector rate minus the rate expected from its vintage mix);
  - eta-squared variance decomposition for a binary outcome:
    eta2_g = sum_g n_g*(p_g - p)^2 / (N*p*(1-p));  computed for year vs sector grouping;
  - rank stability: Spearman between each year's sector ranking and the pooled ranking;
  - severity: dollar-weighted charge-off = sum(chargeoff$)/sum(approval$), and mean
    loss-given-charge-off = mean(chargeoff$/approval$) among CHGOFF loans, by sector.
All outputs regenerated from raw CSVs; deterministic ordering; no hand-edited numbers.
"""
import glob
import os
import statistics
import duckdb

HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
from paths import raw_dir
from cohort import RESOLVED, PRIMARY_FY, VALID_NAICS2
RAW = raw_dir()
GLOB = os.path.join(RAW, "foia-7a-*.csv")

SECTOR2 = {
    "11": "Agriculture/Forestry/Fishing", "21": "Mining/Oil & Gas", "22": "Utilities",
    "23": "Construction", "31": "Manufacturing", "32": "Manufacturing", "33": "Manufacturing",
    "42": "Wholesale Trade", "44": "Retail Trade", "45": "Retail Trade",
    "48": "Transportation & Warehousing", "49": "Transportation & Warehousing",
    "51": "Information", "52": "Finance & Insurance", "53": "Real Estate & Rental/Leasing",
    "54": "Professional/Scientific/Technical", "55": "Mgmt of Companies",
    "56": "Admin/Support & Waste Mgmt", "61": "Educational Services",
    "62": "Health Care & Social Assistance", "71": "Arts/Entertainment/Recreation",
    "72": "Accommodation & Food Services", "81": "Other Services", "92": "Public Administration",
}

con = duckdb.connect()
# View `r` applies cohort.RESOLVED AND cohort.PRIMARY_FY AND cohort.VALID_NAICS2 at load
# time (the valid-NAICS subset: N=800,105, 14.6%).  The canonical OVERALL base rate = 14.4%
# (N=815,101) uses RESOLVED + PRIMARY_FY without VALID_NAICS2; the ~15k dropped invalid-NAICS
# loans charge off at a higher rate, raising the sector-work base rate by ~0.2 pp.
# Raw expressions are used in the WHERE clause because SQL aliases are not available there.
con.execute(f"""
CREATE VIEW r AS
SELECT
    upper(replace(trim(loanstatus),' ','')) AS status_norm,
    TRY_CAST(approvalfy AS INTEGER)          AS fy,
    substr(trim(naicscode),1,2)              AS naics2,
    TRY_CAST(replace(replace(trim(grossapproval),'$',''),',','') AS DOUBLE)        AS approval_amt,
    TRY_CAST(replace(replace(trim(grosschargeoffamount),'$',''),',','') AS DOUBLE) AS chargeoff_amt,
    CASE WHEN upper(replace(trim(loanstatus),' ',''))='CHGOFF' THEN 1 ELSE 0 END   AS is_co
FROM read_csv_auto('{GLOB}', ALL_VARCHAR=true, sample_size=-1, union_by_name=true)
WHERE upper(replace(trim(loanstatus),' ','')) IN ('PIF','CHGOFF')
  AND TRY_CAST(approvalfy AS INTEGER) BETWEEN 2000 AND 2015
  AND substr(trim(naicscode),1,2) IS NOT NULL
  AND length(substr(trim(naicscode),1,2))=2
  AND substr(trim(naicscode),1,2) <> '0'
""")


def write_csv(sql, name):
    con.execute(f"COPY ({sql}) TO '{os.path.join(HERE, name)}' (HEADER, DELIMITER ',')")
    print(f"  wrote {name}")


# ---- sector x year rates ----
write_csv("""
SELECT naics2, fy, count(*) n_resolved, sum(is_co) n_chgoff,
       round(sum(is_co)*1.0/count(*),4) rate
FROM r GROUP BY naics2, fy ORDER BY naics2, fy
""", "sector_year_rates.csv")

# ---- vintage-adjusted sector effect ----
# year baseline rate r_y; sector-year rate r_sy; effect = sum_y n_sy*(r_sy-r_y)/sum_y n_sy
vintage_adj = """
WITH sy AS (
  SELECT naics2, fy, count(*) n_sy, sum(is_co)*1.0/count(*) r_sy FROM r GROUP BY naics2, fy
), yr AS (
  SELECT fy, count(*) n_y, sum(is_co)*1.0/count(*) r_y FROM r GROUP BY fy
), sect AS (
  SELECT naics2, count(*) n_resolved, sum(is_co)*1.0/count(*) raw_rate FROM r GROUP BY naics2
)
SELECT s.naics2,
       sum(sy.n_sy) n_resolved,
       round(any_value(s.raw_rate),4) raw_rate,
       round(sum(sy.n_sy*(sy.r_sy - yr.r_y))/sum(sy.n_sy),4) vintage_adj_effect_pp,
       round(any_value(s.raw_rate) - sum(sy.n_sy*(sy.r_sy - yr.r_y))/sum(sy.n_sy),4) implied_year_baseline
FROM sy JOIN yr USING(fy) JOIN sect s ON s.naics2=sy.naics2
GROUP BY s.naics2 ORDER BY vintage_adj_effect_pp DESC, s.naics2
"""
write_csv(vintage_adj, "sector_vintage_adjusted.csv")

# ---- severity by sector ----
write_csv("""
SELECT naics2, count(*) n_resolved, sum(is_co) n_chgoff,
       round(sum(is_co)*1.0/count(*),4) count_rate,
       round(sum(chargeoff_amt)/nullif(sum(approval_amt),0),4) dollar_wtd_chargeoff,
       round(median(CASE WHEN is_co=1 THEN chargeoff_amt/nullif(approval_amt,0) END),4) median_lgd_given_co
FROM r GROUP BY naics2 ORDER BY dollar_wtd_chargeoff DESC, naics2
""", "severity_by_sector.csv")

# ===== console summary + computed stats =====
# eta-squared decomposition (binary outcome)
N, p = con.execute("SELECT count(*), avg(is_co) FROM r").fetchone()
denom = N * p * (1 - p)
eta_year = con.execute(
    "WITH g AS (SELECT count(*) n, avg(is_co) pg FROM r GROUP BY fy) "
    f"SELECT sum(n*(pg-{p})*(pg-{p})) FROM g").fetchone()[0] / denom
eta_sector = con.execute(
    "WITH g AS (SELECT count(*) n, avg(is_co) pg FROM r GROUP BY naics2) "
    f"SELECT sum(n*(pg-{p})*(pg-{p})) FROM g").fetchone()[0] / denom

print(f"\nResolved 7(a) loans FY2000-2015: N={N:,}, overall charge-off p={p:.4f}")
print("Variance decomposition (eta^2, share of loan-level charge-off variance):")
print(f"  by APPROVAL YEAR (vintage): {eta_year:.4f}")
print(f"  by 2-digit NAICS (sector):  {eta_sector:.4f}")
print(f"  -> vintage explains {eta_year/eta_sector:.1f}x as much variance as sector")

# rank stability: Spearman of each year's sector ranking vs pooled ranking
rows = con.execute("SELECT naics2, fy, sum(is_co)*1.0/count(*) rate, count(*) n FROM r GROUP BY naics2, fy").fetchall()
pooled = {s: r for s, _, r in con.execute("SELECT naics2, 'x', sum(is_co)*1.0/count(*) FROM r GROUP BY naics2").fetchall()}

def ranks(d):  # value->rank (ascending), average ties
    items = sorted(d.items(), key=lambda kv: kv[1])
    out = {}
    i = 0
    while i < len(items):
        j = i
        while j+1 < len(items) and items[j+1][1] == items[i][1]:
            j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j+1):
            out[items[k][0]] = avg
        i = j+1
    return out

by_year = {}
for s, fy, rate, n in rows:
    if n >= 200:  # only well-populated sector-year cells for stability
        by_year.setdefault(fy, {})[s] = rate
pooled_r = ranks(pooled)
spear = []
for fy, d in sorted(by_year.items()):
    common = [s for s in d if s in pooled_r]
    if len(common) >= 8:
        yr = ranks({s: d[s] for s in common})
        a = [yr[s] for s in common]; b = [pooled_r[s] for s in common]
        spear.append((fy, statistics.correlation(a, b)))
vals = [c for _, c in spear]
print("\nSector-ranking stability across vintages (Spearman vs pooled ranking):")
print(f"  years={len(vals)}  median={statistics.median(vals):.2f}  min={min(vals):.2f}  max={max(vals):.2f}")
print("  per-year:", ", ".join(f"{fy}:{c:.2f}" for fy, c in spear))

print("\nVintage-adjusted sector effect (pp vs same-year baseline), top & bottom:")
va = con.execute(vintage_adj).fetchall()
for naics2, n_res, raw, adj, base in va[:6] + va[-6:]:
    print(f"  {naics2} {SECTOR2.get(naics2,'?'):34} raw={raw:+.3f}  vintage_adj={adj:+.3f}  n={int(n_res):,}")
