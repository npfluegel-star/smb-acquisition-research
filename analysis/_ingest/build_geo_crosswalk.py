#!/usr/bin/env python3
"""Build a loan-geography crosswalk: SBA (projectstate, projectcounty) -> county FIPS -> CBSA.

The macro layer (analysis/macro-*) joins local economic shocks onto loans by county FIPS (LAUS,
QCEW, county HPI) and CBSA (MSA HPI/QCEW). SBA gives an uppercase county NAME (no "County" suffix)
+ state abbrev; this maps it to the 5-digit FIPS and the CBSA code.

Sources (keyless, cached under <raw_dir>/macro/):
- Census national county file (national_county2020.txt): STATE|STATEFP|COUNTYFP|COUNTYNS|COUNTYNAME|...
- Census CBSA delineation (list1_2020.xls): county FIPS -> CBSA code/title (MSA only for HPI).
See data/cards/geo-crosswalk.md.

Output: <parquet_dir>/geo_crosswalk.parquet (projectstate, projectcounty, fips5, cbsa, geo_res) and
analysis/_ingest/crosswalk_match_report.csv. Deterministic.
"""
import os, sys, re, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
from paths import raw_dir, parquet_dir  # noqa: E402
import duckdb, pandas as pd  # noqa: E402

MACRO = os.path.join(raw_dir(), "macro")
FIPS_TXT = os.path.join(MACRO, "national_county2020.txt")
CBSA_XLS = os.path.join(MACRO, "list1_2020.xls")
OUT = os.path.join(parquet_dir(), "geo_crosswalk.parquet")
REPORT = os.path.join(os.path.dirname(__file__), "crosswalk_match_report.csv")
UA = "smb-acquisition-research/1.0 (academic)"
FIPS_URL = "https://www2.census.gov/geo/docs/reference/codes2020/national_county2020.txt"
CBSA_URL = ("https://www2.census.gov/programs-surveys/metro-micro/geographies/"
            "reference-files/2020/delineation-files/list1_2020.xls")

SUFFIX = re.compile(r"\s+(COUNTY|PARISH|BOROUGH|CENSUS AREA|MUNICIPALITY|CITY AND BOROUGH|CITY)$")


def norm_county(s: str) -> str:
    s = re.sub(r"[^A-Z0-9 ]", " ", str(s).upper())
    s = re.sub(r"\s+", " ", s).strip()
    s = SUFFIX.sub("", s).strip()          # drop the Census "County"/"Parish"/... suffix
    return re.sub(r"\bSAINT\b", "ST", s).replace("DE KALB", "DEKALB").replace("LA SALLE", "LASALLE")


def fetch(url, path):
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
            f.write(r.read())


def main() -> None:
    fetch(FIPS_URL, FIPS_TXT)
    fetch(CBSA_URL, CBSA_XLS)
    con = duckdb.connect()

    # Census county reference -> (state, norm_name) -> fips5
    fips = pd.read_csv(FIPS_TXT, sep="|", dtype=str)
    fips["fips5"] = fips["STATEFP"].str.zfill(2) + fips["COUNTYFP"].str.zfill(3)
    fips["state"] = fips["STATE"].str.upper()
    fips["norm_name"] = fips["COUNTYNAME"].map(norm_county)
    fips = fips[["state", "norm_name", "fips5"]].drop_duplicates(["state", "norm_name"])

    # CBSA delineation: skip preamble rows; columns include FIPS State/County Code + CBSA Code,
    # and a Metropolitan/Micropolitan flag (we keep Metropolitan = MSA for HPI).
    cb = pd.read_excel(CBSA_XLS, skiprows=2, dtype=str)
    cb.columns = [re.sub(r"\s+", "_", c.strip().lower()) for c in cb.columns]
    scol = next(c for c in cb.columns if "fips_state" in c)
    ccol = next(c for c in cb.columns if "fips_county" in c)
    cbsacol = next(c for c in cb.columns if c == "cbsa_code" or "cbsa_code" in c)
    metcol = next((c for c in cb.columns if "metropolitan_micropolitan" in c), None)
    cb = cb.dropna(subset=[scol, ccol, cbsacol])
    cb["fips5"] = cb[scol].str.zfill(2) + cb[ccol].str.zfill(3)
    if metcol:
        cb["is_msa"] = cb[metcol].str.contains("Metropolitan", case=False, na=False)
    else:
        cb["is_msa"] = True
    cb = cb[["fips5", cbsacol, "is_msa"]].rename(columns={cbsacol: "cbsa"}).drop_duplicates("fips5")

    # SBA distinct (projectstate, projectcounty)
    P = os.path.join(parquet_dir(), "sba_7a.parquet")
    sba = con.execute(f"""SELECT DISTINCT upper(trim(projectstate)) AS state,
        upper(trim(projectcounty)) AS projectcounty FROM read_parquet('{P}')
        WHERE projectcounty IS NOT NULL AND trim(projectcounty) <> ''""").df()
    sba["norm_name"] = sba["projectcounty"].map(norm_county)

    m = sba.merge(fips, on=["state", "norm_name"], how="left").merge(cb, on="fips5", how="left")
    m["geo_res"] = m.apply(lambda r: "msa" if (pd.notna(r["fips5"]) and r.get("is_msa") is True)
                           else ("county" if pd.notna(r["fips5"]) else "state"), axis=1)
    out = m[["state", "projectcounty", "fips5", "cbsa", "geo_res"]].rename(columns={"state": "projectstate"})
    out = out.sort_values(["projectstate", "projectcounty"]).reset_index(drop=True)
    con.register("out", out)
    con.execute(f"COPY (SELECT * FROM out ORDER BY projectstate, projectcounty) TO '{OUT}' (FORMAT PARQUET)")

    n = len(out)
    matched = out["fips5"].notna().sum()
    msa = (out["geo_res"] == "msa").sum()
    rep = pd.DataFrame({
        "metric": ["distinct_state_county", "matched_to_fips", "pct_matched", "msa_covered",
                   "pct_msa", "unmatched_examples"],
        "value": [n, matched, round(100 * matched / n, 2), msa, round(100 * msa / n, 2),
                  "; ".join((out[out.fips5.isna()].projectstate + ":" + out[out.fips5.isna()].projectcounty).head(12))],
    })
    rep.to_csv(REPORT, index=False)
    print(f"wrote {OUT}: {n} pairs, {matched} matched to FIPS ({100*matched/n:.1f}%), {msa} MSA")
    print("unmatched sample:", list((out[out.fips5.isna()].projectstate + ":" + out[out.fips5.isna()].projectcounty).head(10)))


if __name__ == "__main__":
    main()
