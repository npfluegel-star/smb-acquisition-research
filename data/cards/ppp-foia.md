# Source Card — SBA PPP FOIA loan data (snapshot 240930)

- Source: data.sba.gov PPP FOIA dataset (id 8aa276e2-6cab-4f86-aca4-a7dde42adf24). 13 CSVs
  (1× ≥$150k + 12× <$150k), ~5.0 GB, **Latin-1 encoded** (not UTF-8 — loaders must set encoding).
- Verified + downloaded 2026-06-22. ~11.47M loans. **Borrower names present for ALL loans incl.
  <$150k** (per the Dec-2020 Boasberg FOIA ruling). 53 columns; key: BorrowerName/Address/City/
  State/Zip, NAICSCode, JobsReported, DateApproved, LoanStatus, CurrentApprovalAmount,
  ForgivenessAmount, ServicingLenderName, FranchiseName.
- Cached (gitignored) at data/raw/ppp/*.csv. Normalized to data/parquet/ppp_borrowers.parquet
  by analysis/_ingest/ppp_to_parquet.py (11,468,210 loans; 8,978,717 distinct name+state).
- Linkage to 7(a): normalized name (upper, alnum-only, ws-collapsed) + state [+ zip5]. Feasibility
  probe: 328,211 / 1,577,850 (20.8%) of 7(a) borrowers have an exact name+state PPP match.
- CAVEAT: PPP take-up was near-universal among eligible active small businesses, so "received no
  PPP" is a SELECTED group — PPP-vs-not charge-off comparisons are confounded (association, not
  causal). Name-based match has false pos/neg. No API filter; full-file download only.
