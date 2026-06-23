# Source Card — Geo crosswalk (SBA county -> FIPS -> CBSA)

- Census national county file: https://www2.census.gov/geo/docs/reference/codes2020/national_county2020.txt
  (keyless; STATE|STATEFP|COUNTYFP|COUNTYNS|COUNTYNAME|...). Verified 2026-06-22.
- Census CBSA delineation: list1_2020.xls (county FIPS -> CBSA code + Metro/Micro flag). Keyless.
- Cached (gitignored) under data/raw/macro/. Built by analysis/_ingest/build_geo_crosswalk.py ->
  data/parquet/geo_crosswalk.parquet (projectstate, projectcounty, fips5, cbsa, geo_res).
- Match: 3,125/3,239 distinct (state,county) pairs -> FIPS (96.5%); 1,830 MSA-covered. geo_res =
  msa | county | state cascade.
- Unmatched (~3.5%, fall back to STATE-level macro): Alaska boroughs (old names), CONNECTICUT's
  2022 planning-region switch (SBA uses new regions; Census 2020 file uses old counties), territories.
- Join to loans on (projectstate, projectcounty). Used by analysis/_ingest/build_macro_panel.py.
