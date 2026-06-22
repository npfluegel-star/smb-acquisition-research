# Source Card — FHFA House Price Index (state, all-transactions)

- Source: https://www.fhfa.gov/hpi/download/quarterly_datasets/hpi_at_state.csv (keyless).
- Verified live + downloaded 2026-06-22. Format: `state,year,quarter,index` (header added on ingest).
  ~10,455 rows; all 50 states + DC; quarterly 1975Q1–present. Index base 1991Q1=100 (all-transactions).
- Cached at `data/raw/macro/hpi_at_state.csv` (gitignored; regenerable from the URL).
- Join to loans: `projectstate` × `approvalfy` (aggregate the 4 quarters to an annual mean).
- Used by `analysis/macro-hpi/` to compute the post-origination 3-yr house-price shock per loan.
- Caveat: STATE-level (rural/MSA variation lost; county HPI is sparse — a later upgrade). Realized
  (not ex-ante-expected) shock. All-transactions index blends sales + appraisals.
