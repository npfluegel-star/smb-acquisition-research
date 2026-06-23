# Source Card — Local macro panel (fips5 x year)

Built by analysis/_ingest/build_macro_panel.py -> data/parquet/macro_panel.parquet (93,570
county-year rows, 1995-2024). Joined to loans via geo_crosswalk (projectstate,projectcounty->fips5).
All raw pulls cached under data/raw/macro/ (gitignored) so re-runs are deterministic.

Covariates + sources (verified 2026-06-22):
- HPI (cascade county->MSA->state): FHFA keyless. county = annual/hpi_at_county.csv (actually an
  XLSX, header row 5, "HPI with 2000 base"); MSA = quarterly_datasets/hpi_at_metro.csv (headerless);
  state = quarterly_datasets/hpi_at_state.csv. Coverage 100% (70.8k county / 20.3k state / 2.5k MSA);
  hpi_src column records which. QA: Maricopa AZ dHPI_3yr = -0.43 in 2007 (GFC crash), +0.39 in 2012.
- ur_state, gdp_state: FRED API (series <ST>UR, <ST>RGSP; key FRED_API_KEY). 100% / 93%.
- Forward deltas (the early-life shock): dHPI_{1,3,5}yr = hpi[t+h]/hpi[t]-1 (per fips);
  dUR_{1,3,5}yr = ur_state[t+h]-ur_state[t] (per state). dHPI_3yr 90%, dUR_3yr 93%.
- NOTE: BLS LAUS COUNTY unemployment was attempted (LAUCN series) but hits the BLS API daily request
  threshold, so the unemployment channel is STATE-level (FRED); HPI provides the fine cross-locality
  variation. County UR is a future upgrade (pull across multiple days, or QCEW).
