#!/usr/bin/env python3
"""
BDS Ingest: pull Census Business Dynamics Statistics (state x year) for 2000-2019.

Hypothesis (before running):
    BDS establishment-exit rates and firm-death rates are observable proxies for
    genuine business failure at the state-year level.  If the SBA 7(a) charge-off
    rate reflects real business distress (not SBA-specific administrative noise),
    it should co-move with these BDS measures — especially during the 2008-2010
    GFC spike when business deaths surged nationwide.

Disconfirming:
    Near-zero or negative correlation between SBA charge-off rate and BDS firm-death
    rate would suggest the proxy reflects SBA-specific dynamics (e.g. portfolio
    management changes, program-level policy shifts) rather than genuine failure.

CACHE-FIRST DESIGN (determinism guard):
    Raw JSON responses are cached to data/raw/bds/bds_state_<YEAR>.json.
    Re-runs (including the determinism guard in verify_determinism.sh) read the
    cache and do NOT hit the network.  If the cache directory and all expected
    year files exist, the script is fully offline and deterministic.

API endpoint (Census BDS timeseries):
    https://api.census.gov/data/timeseries/bds?
      get=ESTAB,ESTABS_EXIT,FIRM,FIRMDEATH_FIRMS&for=state:*&YEAR=<yr>&key=<KEY>
    Note: the variable is ESTAB (not ESTABS) per the BDS variables endpoint.
    Returns ~51 rows per year (50 states + DC); BDS covers continental 50 + DC only
    (no territories), so ~51 rows expected.  Missing states handled via inner join.

FIPS -> postal crosswalk:
    Hard-coded standard 51-row table (50 states + DC).  Puerto Rico, territories,
    and non-standard FIPS codes are excluded from the BDS join (BDS doesn't include them).

Outputs:
    data/raw/bds/bds_state_<YEAR>.json  -- raw Census JSON responses (cached)
    analysis/bds-benchmark/bds_panel.csv -- tidy state x year panel with rates
"""
import os
import sys
import json
import time
import csv
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
from paths import data_dir  # noqa: E402

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
YEARS = list(range(2000, 2020))  # 2000-2019 inclusive
CENSUS_VARS = "ESTAB,ESTABS_EXIT,FIRM,FIRMDEATH_FIRMS"
BDS_BASE_URL = "https://api.census.gov/data/timeseries/bds"
POLITE_SLEEP_S = 0.5  # seconds between API calls

OUT_PANEL = os.path.join(HERE, "bds_panel.csv")


def cache_dir() -> str:
    """Return (and create) the raw BDS cache directory."""
    d = os.path.join(data_dir(), "raw", "bds")
    os.makedirs(d, exist_ok=True)
    return d


def cache_path(year: int) -> str:
    return os.path.join(cache_dir(), f"bds_state_{year}.json")


def all_cached() -> bool:
    """True iff every year file is already in the cache."""
    return all(os.path.exists(cache_path(y)) for y in YEARS)


# ---------------------------------------------------------------------------
# Standard 51-row FIPS -> postal crosswalk (50 states + DC)
# Source: Census Bureau FIPS state codes, published standard.
# ---------------------------------------------------------------------------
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


def fetch_year(year: int, api_key: str) -> list:
    """
    Fetch BDS state data for one year from the Census API.
    Returns list of dicts with keys: state_fips, state, year,
    estab, estabs_exit, firm, firmdeath_firms.

    Raises urllib.error.HTTPError on API failure.
    """
    url = (
        f"{BDS_BASE_URL}?get={CENSUS_VARS}"
        f"&for=state:*&YEAR={year}&key={api_key}"
    )
    with urllib.request.urlopen(url, timeout=60) as resp:
        raw = json.loads(resp.read())
    # raw[0] is header, raw[1:] are data rows
    header = [h.lower() for h in raw[0]]
    rows = []
    for record in raw[1:]:
        d = dict(zip(header, record))
        fips = d.get("state", "")
        postal = FIPS_TO_POSTAL.get(fips)
        if postal is None:
            continue  # skip non-standard FIPS (territories, etc.)
        try:
            estab = int(d["estab"])
            estabs_exit = int(d["estabs_exit"])
            firm = int(d["firm"])
            firmdeath_firms = int(d["firmdeath_firms"])
            yr = int(d["year"])
        except (KeyError, ValueError, TypeError):
            continue
        rows.append({
            "state_fips": fips,
            "state": postal,
            "year": yr,
            "estab": estab,
            "estabs_exit": estabs_exit,
            "firm": firm,
            "firmdeath_firms": firmdeath_firms,
        })
    return rows


def load_cached_year(year: int) -> list:
    """Load pre-cached JSON for one year and parse into row dicts."""
    with open(cache_path(year), "r") as f:
        raw = json.load(f)
    header = [h.lower() for h in raw[0]]
    rows = []
    for record in raw[1:]:
        d = dict(zip(header, record))
        fips = d.get("state", "")
        postal = FIPS_TO_POSTAL.get(fips)
        if postal is None:
            continue
        try:
            estab = int(d["estab"])
            estabs_exit = int(d["estabs_exit"])
            firm = int(d["firm"])
            firmdeath_firms = int(d["firmdeath_firms"])
            yr = int(d["year"])
        except (KeyError, ValueError, TypeError):
            continue
        rows.append({
            "state_fips": fips,
            "state": postal,
            "year": yr,
            "estab": estab,
            "estabs_exit": estabs_exit,
            "firm": firm,
            "firmdeath_firms": firmdeath_firms,
        })
    return rows


def get_api_key() -> str:
    """
    Read CENSUS_API_KEY from data/.env (same source used by other analyses).
    Falls back to the CENSUS_API_KEY environment variable if .env is absent.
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


def main() -> None:
    """Fetch BDS state x year panel (cache-first) and write bds_panel.csv."""
    cached = all_cached()
    if cached:
        print("[fetch_bds] Cache complete — reading from disk (offline mode, no network calls).")
        api_key = None  # not needed
    else:
        api_key = get_api_key()
        print(f"[fetch_bds] Cache incomplete — fetching from Census API ({len(YEARS)} years).")

    all_rows = []

    for year in YEARS:
        cp = cache_path(year)
        if os.path.exists(cp):
            rows = load_cached_year(year)
            print(f"  {year}: loaded {len(rows)} states from cache.")
        else:
            # Fetch from network and cache the raw response
            url = (
                f"{BDS_BASE_URL}?get={CENSUS_VARS}"
                f"&for=state:*&YEAR={year}&key={api_key}"
            )
            print(f"  {year}: fetching {url[:90]}...")
            with urllib.request.urlopen(url, timeout=60) as resp:
                raw_bytes = resp.read()
            raw = json.loads(raw_bytes)
            # Save raw JSON to cache
            with open(cp, "w") as f:
                json.dump(raw, f)
            print(f"  {year}: cached to {cp}")
            rows = []
            header = [h.lower() for h in raw[0]]
            for record in raw[1:]:
                d = dict(zip(header, record))
                fips = d.get("state", "")
                postal = FIPS_TO_POSTAL.get(fips)
                if postal is None:
                    continue
                try:
                    estab = int(d["estab"])
                    estabs_exit = int(d["estabs_exit"])
                    firm = int(d["firm"])
                    firmdeath_firms = int(d["firmdeath_firms"])
                    yr = int(d["year"])
                except (KeyError, ValueError, TypeError):
                    continue
                rows.append({
                    "state_fips": fips,
                    "state": postal,
                    "year": yr,
                    "estab": estab,
                    "estabs_exit": estabs_exit,
                    "firm": firm,
                    "firmdeath_firms": firmdeath_firms,
                })
            print(f"  {year}: {len(rows)} states parsed.")
            time.sleep(POLITE_SLEEP_S)

        all_rows.extend(rows)

    # Compute rates; avoid division by zero
    panel_rows = []
    for r in all_rows:
        estab = r["estab"]
        firm = r["firm"]
        bds_estab_exit_rate = round(r["estabs_exit"] / estab, 6) if estab > 0 else None
        bds_firm_death_rate = round(r["firmdeath_firms"] / firm, 6) if firm > 0 else None
        panel_rows.append({
            "state": r["state"],
            "year": r["year"],
            "estab": r["estab"],
            "estabs_exit": r["estabs_exit"],
            "firm": r["firm"],
            "firmdeath_firms": r["firmdeath_firms"],
            "bds_estab_exit_rate": bds_estab_exit_rate,
            "bds_firm_death_rate": bds_firm_death_rate,
        })

    # Stable order: state, year
    panel_rows.sort(key=lambda x: (x["state"], x["year"]))

    fields = [
        "state", "year", "estab", "estabs_exit", "firm", "firmdeath_firms",
        "bds_estab_exit_rate", "bds_firm_death_rate",
    ]
    with open(OUT_PANEL, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(panel_rows)

    n_state_years = len(panel_rows)
    n_years = len({r["year"] for r in panel_rows})
    n_states = len({r["state"] for r in panel_rows})
    print(
        f"[fetch_bds] Wrote {OUT_PANEL}: "
        f"{n_state_years} state-year rows ({n_states} states x ~{n_years} years)."
    )


if __name__ == "__main__":
    main()
