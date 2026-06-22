# Source Card — Wisconsin entity-resolution sources (for Phase 3 cross-source join)

Verified via web research 2026-06-22 (re-verify before ingest). These link the SBA-WI borrower
universe (≈44k loans keyed by `borrname` + `borrcity` + `projectcounty`; see `analysis/wisconsin/`)
to registered entities and owned real property. **Bottom line: a name-based
SBA→DFI-registry→parcel resolution is feasible on FREE/CHEAP bulk data.**

## 1. WI DFI corporate/LLC registry — REGISTRY BACKBONE
- Live; **bulk download (paid, cheap)**. New-entity monthly feed ≈ **$5/month**; full DB one-time
  purchase (price on request) via **Form CORP-51** to DFICorporations@dfi.wisconsin.gov.
- Fields: entity legal name, registered agent name+address, principal office address, entity type,
  **registration/incorporation date**, **status (active/dissolved)**. Pipe-delimited `.txt`.
- **Gotcha:** officers/members/principals NOT included (separate per-record Annual Report orders).
  No public API. Match key = name + city.

## 2. WI Statewide Parcel Map Initiative — PROPERTY LAYER (FREE)
- Live; **free bulk download**, all 72 counties. V11 (Jun 2025); V12 due ~Jun 30 2026.
  `https://www.sco.wisc.edu/parcels/data/`. File geodatabase (.gdb) + county shapefiles.
- Fields: **OWNERNME1/OWNERNME2** (owner names), **CNTASSDVALUE** (assessed = LNDVALUE+IMPVALUE),
  parcel geometry, property class, assessment year. ~1-yr lag (mostly 2024 assessments).
- **Gotcha:** owner-name ordering varies; GIS format needs geopandas/ogr to read.

## 3. WI DSPS trade licensing — OPERATOR LAYER (paid / free-for-gov)
- Live; bulk credential list = **$2,000** (FREE for govt agencies) via `dspslicenselist.wi.gov`.
- State-licensed trades: HVAC, electrical, plumbing, dwelling contractors, fire protection,
  asbestos/lead. Fields: holder name, credential #, municipality, trade. **Gotcha:** WI also
  licenses some trades municipally; opt-out records minimal. Lower priority unless we pursue a
  licensed-trade sub-thesis.

## 4. WI DFI UCC liens — NOT bulk
- Free single-record search; **no documented bulk export** (blocker). $7/UCC-11 per request.
  Skip unless lien structure is specifically needed.

## Recommended Phase-3 entity-resolution sequence
1. Acquire DFI bulk registry (CORP-51 / $5-mo feed) → match SBA-WI `borrname`+`borrcity` to entity
   (name + city; record registration date + status). 2. Download free statewide parcels → match
   entity/borrower name to OWNERNME1/2 → pull assessed value (tests real-estate-backing). 3. VALIDATE
   the proxy: does CHGOFF ↔ entity dissolved? does PIF ↔ still-active? (claim C4). Effort ~2–3 weeks.
- **User action needed before ingest:** obtain the DFI bulk file (CORP-51 email/$5 feed) and place
  it under `data/raw/wi/`; parcels are a direct free download. (I cannot complete the DFI purchase.)
