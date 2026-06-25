#!/usr/bin/env python3
"""
Bartik IV — Step 1: Fetch Census County Business Patterns (CBP) state x sector EMP.

Hypothesis (before running):
    State-level employment shares by NAICS sector in the base year (2003) are
    plausibly predetermined relative to post-2003 SBA lending and charge-off
    dynamics.  Under share-exogeneity (Goldsmith-Pinkham-Sorkin-Swift 2020),
    these base-year shares can be used to construct a Bartik instrument that
    isolates CAUSAL effects of local employment shocks on SBA charge-off rates,
    breaking the realized-shock endogeneity in analysis/macro-mechanism.

Disconfirming:
    If base-year sector shares are themselves correlated with future SBA
    lending patterns or charge-off risk (e.g. states with more construction
    employment in 2003 were already accumulating SBA real-estate loans), the
    share-exogeneity assumption fails and the Bartik instrument is invalid.
    This is the Goldsmith-Pinkham-Sorkin-Swift critique applied to our context.

CBP API DETAILS:
    Endpoint: https://api.census.gov/data/<year>/cbp?get=EMP,<NAICSVAR>&for=state:*&<NAICSVAR>=<sector>&key=KEY
    NAICS variable by vintage:
      2003-2007 -> NAICS2002
      2008-2011 -> NAICS2007
      2012      -> NAICS2012
    Sector codes (20 codes):
      Single: 11, 21, 22, 23, 42, 51, 52, 53, 54, 55, 56, 61, 62, 71, 72, 81, 92
      Ranges: 31-33, 44-45, 48-49
    CRITICAL: Whitespace-padded sector codes in API responses (e.g. '23    ')
      must be stripped before use.

CACHE-FIRST DESIGN (determinism guard):
    Raw JSON responses cached to data/raw/cbp/cbp_<year>_<sector>.json.
    Re-runs (including verify_determinism.sh) read from cache and do NOT
    hit the network.

Outputs:
    data/raw/cbp/cbp_<year>_<sector>.json   -- raw Census JSON (cached)
    data/raw/cbp/cbp_panel.csv              -- tidy state x sector x year panel
"""
import os
import sys
import json
import time
import csv
import urllib.request
import urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
from paths import data_dir  # noqa: E402

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
BASE_YEAR = 2003
OUTCOME_YEARS = list(range(2004, 2013))  # 2004-2012 inclusive
ALL_YEARS = [BASE_YEAR] + OUTCOME_YEARS

# NAICS variable by year vintage
def naics_var(year: int) -> str:
    if 2003 <= year <= 2007:
        return "NAICS2002"
    elif 2008 <= year <= 2011:
        return "NAICS2007"
    elif year == 2012:
        return "NAICS2012"
    raise ValueError(f"No NAICS variable mapping for year {year}")

# All ~20 sector-level codes (2-digit + three range codes)
SECTORS = [
    "11", "21", "22", "23",
    "31-33", "42", "44-45", "48-49",
    "51", "52", "53", "54", "55", "56",
    "61", "62", "71", "72", "81", "92",
]

CBP_BASE_URL = "https://api.census.gov/data/{year}/cbp"
POLITE_SLEEP_S = 0.3  # seconds between API calls

# FIPS -> postal crosswalk (50 states + DC = 51 units)
FIPS_TO_POSTAL = {
    "01": "AL", "02": "AK", "04": "AZ", "05": "AR", "06": "CA",
    "08": "CO", "09": "CT", "10": "DE", "11": "DC", "12": "FL",
    "13": "GA", "15": "HI", "16": "ID", "17": "IL", "18": "IN",
    "19": "IA", "20": "KS", "21": "KY", "22": "LA", "23": "ME",
    "24": "MD", "25": "MA", "26": "MI", "27": "MN", "28": "MS",
    "29": "MO", "30": "MT", "31": "NE", "32": "NV", "33": "NH",
    "34": "NJ", "35": "NM", "36": "NY", "37": "NC", "38": "ND",
    "39": "OH", "40": "OK", "41": "OR", "42": "PA", "44": "RI",
    "45": "SC", "46": "SD", "47": "TN", "48": "TX", "49": "UT",
    "50": "VT", "51": "VA", "53": "WA", "54": "WV", "55": "WI",
    "56": "WY",
}


def cbp_cache_dir() -> str:
    """Return (and create) the raw CBP cache directory."""
    d = os.path.join(data_dir(), "raw", "cbp")
    os.makedirs(d, exist_ok=True)
    return d


def cache_path(year: int, sector: str) -> str:
    """Cache file path for a single (year, sector) pull."""
    safe_sector = sector.replace("-", "_")
    return os.path.join(cbp_cache_dir(), f"cbp_{year}_{safe_sector}.json")


def all_cached() -> bool:
    """True iff every (year, sector) combination is already cached."""
    return all(
        os.path.exists(cache_path(y, s))
        for y in ALL_YEARS
        for s in SECTORS
    )


def get_api_key() -> str:
    """
    Read CENSUS_API_KEY from data/.env (same source as fetch_bds.py).
    Falls back to the CENSUS_API_KEY environment variable.
    Raises RuntimeError if key is not found.
    """
    env_path = os.path.join(data_dir(), ".env")
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line.startswith("CENSUS_API_KEY="):
                    return line.split("=", 1)[1].strip()
    key = os.environ.get("CENSUS_API_KEY", "")
    if key:
        return key
    raise RuntimeError(
        "CENSUS_API_KEY not found in data/.env or environment. "
        "See https://api.census.gov/data/key_signup.html"
    )


def parse_cbp_response(raw: list, year: int, sector: str) -> list:
    """
    Parse raw CBP JSON list into list of dicts.
    Strips whitespace from sector codes (e.g. '23    ' -> '23').
    Returns rows with: state_fips, state, year, sector, emp.
    """
    if not raw or len(raw) < 1:
        return []
    header = [h.lower() for h in raw[0]]
    # Find EMP column
    emp_idx = header.index("emp") if "emp" in header else None
    # Find state column
    state_idx = header.index("state") if "state" in header else None
    if emp_idx is None or state_idx is None:
        return []

    rows = []
    for record in raw[1:]:
        fips = str(record[state_idx]) if state_idx < len(record) else ""
        postal = FIPS_TO_POSTAL.get(fips)
        if postal is None:
            continue
        try:
            emp = int(record[emp_idx])
        except (ValueError, TypeError, IndexError):
            continue
        rows.append({
            "state_fips": fips,
            "state": postal,
            "year": year,
            "sector": sector.strip(),  # normalize sector name
            "emp": emp,
        })
    return rows


def fetch_one(year: int, sector: str, api_key: str) -> list:
    """Fetch CBP state x sector EMP from Census API. Returns parsed rows."""
    nvar = naics_var(year)
    url = (
        f"{CBP_BASE_URL.format(year=year)}"
        f"?get=EMP,{nvar}"
        f"&for=state:*"
        f"&{nvar}={sector}"
        f"&key={api_key}"
    )
    with urllib.request.urlopen(url, timeout=60) as resp:
        raw = json.loads(resp.read())
    return raw


def load_cached(year: int, sector: str) -> list:
    """Load cached JSON for (year, sector) and parse into row dicts.
    Empty cache ([] or empty response) returns empty list gracefully."""
    with open(cache_path(year, sector), "r") as f:
        raw = json.load(f)
    if not raw:
        return []
    return parse_cbp_response(raw, year, sector)


def main() -> None:
    """
    Fetch CBP state x sector EMP for all years and sectors (cache-first).
    Write tidy panel to data/raw/cbp/cbp_panel.csv.
    """
    cached = all_cached()
    if cached:
        print("[fetch_cbp] Cache complete — reading from disk (offline, deterministic).")
        api_key = None
    else:
        api_key = get_api_key()
        total = len(ALL_YEARS) * len(SECTORS)
        print(f"[fetch_cbp] Cache incomplete — fetching {total} (year, sector) pulls from Census API.")

    all_rows = []
    total_fetched = 0
    total_cached = 0

    for year in ALL_YEARS:
        for sector in SECTORS:
            cp = cache_path(year, sector)
            if os.path.exists(cp):
                rows = load_cached(year, sector)
                total_cached += 1
            else:
                # Fetch from network and cache raw response
                nvar = naics_var(year)
                url = (
                    f"{CBP_BASE_URL.format(year=year)}"
                    f"?get=EMP,{nvar}"
                    f"&for=state:*"
                    f"&{nvar}={sector}"
                    f"&key={api_key}"
                )
                try:
                    with urllib.request.urlopen(url, timeout=60) as resp:
                        raw_bytes = resp.read()
                    if not raw_bytes or not raw_bytes.strip():
                        # Empty response (e.g. sector 92 Public Admin not in CBP)
                        print(f"  {year} {sector}: empty response — sector not in CBP, skipping")
                        with open(cp, "w") as f:
                            json.dump([], f)
                        rows = []
                        total_fetched += 1
                        time.sleep(POLITE_SLEEP_S)
                    else:
                        raw = json.loads(raw_bytes)
                        with open(cp, "w") as f:
                            json.dump(raw, f)
                        rows = parse_cbp_response(raw, year, sector)
                        total_fetched += 1
                        print(f"  {year} {sector}: fetched {len(rows)} states")
                        time.sleep(POLITE_SLEEP_S)
                except (urllib.error.HTTPError, Exception) as e:
                    print(f"  {year} {sector}: ERROR {e} — skipping")
                    # Write empty cache so we don't retry
                    with open(cp, "w") as f:
                        json.dump([], f)
                    rows = []
                    total_fetched += 1
            all_rows.extend(rows)

    print(f"[fetch_cbp] Loaded {len(all_rows)} (state, year, sector) rows "
          f"({total_cached} from cache, {total_fetched} newly fetched).")

    # Stable order: year, sector, state
    all_rows.sort(key=lambda r: (r["year"], r["sector"], r["state"]))

    out_path = os.path.join(cbp_cache_dir(), "cbp_panel.csv")
    fields = ["year", "sector", "state_fips", "state", "emp"]
    with open(out_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(all_rows)

    n_years = len({r["year"] for r in all_rows})
    n_sectors = len({r["sector"] for r in all_rows})
    n_states = len({r["state"] for r in all_rows})
    print(
        f"[fetch_cbp] Wrote {out_path}: "
        f"{len(all_rows)} rows "
        f"({n_years} years x {n_sectors} sectors x ~{n_states} states)."
    )


if __name__ == "__main__":
    main()
