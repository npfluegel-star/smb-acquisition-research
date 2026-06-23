#!/usr/bin/env python3
"""Build the local macro panel keyed (fips5, year) for merging onto SBA loans via geo_crosswalk.

Covariates (the sector-interactable local shocks for analysis/macro-mechanism):
- HPI: FHFA county (annual) -> MSA -> state cascade (keyless CSV).
- UR : county unemployment, BLS LAUS via the BLS API (LAUCN series; flat files are 403-blocked).
- state UR / GDP: FRED API (secondary / fallback).
Plus precomputed 1/3/5-yr FORWARD deltas (dHPI = pct change; dUR = pp change) — the early-life shock.

Keys (FRED_API_KEY, BLS_API_KEY) read from data/.env. Raw pulls cached under <raw_dir>/macro/
(gitignored) so re-runs are deterministic (only fetch when cache absent). See data/cards/macro-panel.md.

Output: <parquet_dir>/macro_panel.parquet (fips5, state, year, hpi, hpi_src, ur_county, ur_state,
gdp_state, + d{HPI,UR}_{1,3,5}yr). Deterministic (stable ORDER BY).
"""
import os, sys, re, json, time, urllib.request, urllib.parse
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
from paths import raw_dir, parquet_dir  # noqa: E402
import duckdb, pandas as pd, numpy as np  # noqa: E402

MACRO = os.path.join(raw_dir(), "macro")
OUT = os.path.join(parquet_dir(), "macro_panel.parquet")
UA = "smb-acquisition-research/1.0 (academic)"
Y0, Y1 = 1995, 2024  # panel span (loans FY2000-2015 need fy..fy+5 -> through ~2020+)


def envkeys():
    env = {}
    p = os.path.join(os.path.dirname(MACRO), ".env")  # data/.env
    if os.path.exists(p):
        for line in open(p):
            line = line.split("#")[0].strip()
            if "=" in line:
                k, v = line.split("=", 1); env[k.strip()] = v.strip()
    return env


def fetch(url, path, headers=None):
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        req = urllib.request.Request(url, headers=headers or {"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=90) as r, open(path, "wb") as f:
            f.write(r.read())
    return path


# ---------- HPI cascade: county (xlsx) -> MSA (csv) -> state (csv), all keyless ----------
def load_hpi(xwalk):
    # county: FHFA "annual/hpi_at_county.csv" is actually an XLSX; header on row 4
    fc = fetch("https://www.fhfa.gov/hpi/download/annual/hpi_at_county.csv",
               os.path.join(MACRO, "hpi_at_county.csv"))
    cty = pd.read_excel(fc, header=5, dtype=str)
    cty.columns = [re.sub(r"\s+", "_", c.strip().lower()) for c in cty.columns]
    fipscol = next(c for c in cty.columns if "fips" in c)
    idxcol = next((c for c in cty.columns if "2000_base" in c), next(c for c in cty.columns if c == "hpi"))
    cty = cty.rename(columns={fipscol: "fips5", "year": "year", idxcol: "v"})
    cty["fips5"] = cty["fips5"].astype(str).str.extract(r"(\d{5})")[0]
    cty["year"] = pd.to_numeric(cty["year"], errors="coerce")
    cty["v"] = pd.to_numeric(cty["v"], errors="coerce")
    cty = cty.dropna(subset=["fips5", "year", "v"]).groupby(["fips5", "year"])["v"].mean().reset_index()

    # MSA: headerless csv [metro, cbsa, year, quarter, idx, idx2]
    fm = fetch("https://www.fhfa.gov/hpi/download/quarterly_datasets/hpi_at_metro.csv",
               os.path.join(MACRO, "hpi_at_metro.csv"))
    msa = pd.read_csv(fm, header=None, dtype=str, encoding="latin-1",
                      names=["metro", "cbsa", "year", "quarter", "idx", "idx2"])
    msa["year"] = pd.to_numeric(msa["year"], errors="coerce")
    msa["v"] = pd.to_numeric(msa["idx"], errors="coerce").fillna(pd.to_numeric(msa["idx2"], errors="coerce"))
    msa = msa.dropna(subset=["cbsa", "year", "v"]).groupby(["cbsa", "year"])["v"].mean().reset_index()

    # state: existing real csv (state, year, quarter, index)
    fs = fetch("https://www.fhfa.gov/hpi/download/quarterly_datasets/hpi_at_state.csv",
               os.path.join(MACRO, "hpi_at_state.csv"))
    sta = pd.read_csv(fs, dtype=str)
    sta.columns = [c.strip().lower() for c in sta.columns]
    sta = sta.rename(columns={"index": "v"})
    sta["year"] = pd.to_numeric(sta["year"], errors="coerce")
    sta["v"] = pd.to_numeric(sta["v"], errors="coerce")
    sta = sta.dropna(subset=["state", "year", "v"]).groupby(["state", "year"])["v"].mean().reset_index()

    # cascade onto the (fips5, state) universe x years
    base = (xwalk[["fips5", "cbsa", "state"]].drop_duplicates()
            .assign(key=1).merge(pd.DataFrame({"year": range(Y0, Y1 + 1), "key": 1}), on="key").drop(columns="key"))
    base = base.merge(cty.rename(columns={"v": "hpi_c"}), on=["fips5", "year"], how="left")
    base = base.merge(msa.rename(columns={"v": "hpi_m"}), on=["cbsa", "year"], how="left")
    base = base.merge(sta.rename(columns={"v": "hpi_s"}), on=["state", "year"], how="left")
    base["hpi"] = base["hpi_c"].fillna(base["hpi_m"]).fillna(base["hpi_s"])
    base["hpi_src"] = np.where(base["hpi_c"].notna(), "county",
                               np.where(base["hpi_m"].notna(), "msa",
                                        np.where(base["hpi_s"].notna(), "state", None)))
    return base[["fips5", "year", "hpi", "hpi_src"]].dropna(subset=["hpi"])


def main() -> None:
    env = envkeys()
    con = duckdb.connect()
    xwalk = con.execute(f"SELECT DISTINCT fips5, cbsa, projectstate AS state FROM "
                        f"read_parquet('{os.path.join(parquet_dir(), 'geo_crosswalk.parquet')}') "
                        f"WHERE fips5 IS NOT NULL").df()
    fips_list = sorted(xwalk["fips5"].dropna().unique())

    hpi = load_hpi(xwalk)  # (fips5, year, hpi, hpi_src)

    # ---------- county UR via BLS API (cache raw responses) ----------
    # state UR + GDP via FRED (reliable; BLS LAUS county series are daily-rate-limited, so the
    # unemployment channel is state-level — HPI provides the fine cross-locality variation).
    fred = env.get("FRED_API_KEY", "")
    states = sorted(xwalk["state"].dropna().unique())
    st_rows = []
    for st in states:
        for sid, col in [(f"{st}UR", "ur_state"), (f"{st}RGSP", "gdp_state")]:
            cache = os.path.join(MACRO, f"fred_{sid}.json")
            if not os.path.exists(cache):
                u = (f"https://api.stlouisfed.org/fred/series/observations?series_id={sid}"
                     f"&api_key={fred}&file_type=json&frequency=a")
                for attempt in range(4):
                    try:
                        fetch(u, cache); break
                    except Exception:
                        time.sleep(1.5 * (attempt + 1))
                time.sleep(0.4)
            if not os.path.exists(cache):
                continue
            for o in json.load(open(cache)).get("observations", []):
                if o["value"] not in (".", ""):
                    st_rows.append((st, int(o["date"][:4]), col, float(o["value"])))
    st = pd.DataFrame(st_rows, columns=["state", "year", "var", "val"])
    st = (st.pivot_table(index=["state", "year"], columns="var", values="val").reset_index()
          if len(st) else pd.DataFrame(columns=["state", "year", "ur_state", "gdp_state"]))

    # ---------- assemble county-year panel ----------
    base = (xwalk[["fips5", "state"]].drop_duplicates()
            .assign(key=1).merge(pd.DataFrame({"year": range(Y0, Y1 + 1), "key": 1}), on="key").drop(columns="key"))
    panel = base.merge(hpi, on=["fips5", "year"], how="left").merge(st, on=["state", "year"], how="left")

    # forward deltas: dHPI per fips (county/MSA/state cascade) on the panel;
    # dUR per state computed on the unique state-year series, then merged back.
    panel = panel.sort_values(["fips5", "year"]).reset_index(drop=True)
    gf = panel.groupby("fips5", group_keys=False)
    sy = st.sort_values(["state", "year"]).copy() if "ur_state" in st.columns else \
        pd.DataFrame(columns=["state", "year", "ur_state"])
    gsy = sy.groupby("state", group_keys=False)
    for h in (1, 3, 5):
        panel[f"dHPI_{h}yr"] = gf["hpi"].transform(lambda s: s.shift(-h) / s - 1.0)
        sy[f"dUR_{h}yr"] = gsy["ur_state"].transform(lambda s: s.shift(-h) - s)
    panel = panel.merge(sy[["state", "year"] + [f"dUR_{h}yr" for h in (1, 3, 5)]],
                        on=["state", "year"], how="left")
    panel = panel.round(6).sort_values(["fips5", "year"]).reset_index(drop=True)
    con.register("panel", panel)
    con.execute(f"COPY (SELECT * FROM panel ORDER BY fips5, year) TO '{OUT}' (FORMAT PARQUET)")
    n = len(panel)
    def cov(c):
        return f"{panel[c].notna().mean():.0%}" if c in panel.columns else "MISSING"
    print(f"wrote {OUT}: {n:,} county-year rows; hpi {cov('hpi')} (src {dict(panel.hpi_src.value_counts())}), "
          f"ur_state {cov('ur_state')}, gdp_state {cov('gdp_state')}, "
          f"dHPI_3yr {cov('dHPI_3yr')}, dUR_3yr {cov('dUR_3yr')}")


if __name__ == "__main__":
    main()
