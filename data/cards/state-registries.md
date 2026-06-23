# Source Card — State business registries (multi-state C4 at scale)

Goal: match SBA 7(a) borrowers to state entity registries → does charge-off track entity
dissolution/inactivity? (Extends the WI pilot, N=9, to large-N.) Verified 2026-06-22.

- **Texas** — data.texas.gov "Active Franchise Tax Permit Holders" (id 9cir-efmm), direct CSV,
  ~568K rows, cols incl Taxpayer Name/City/Zip, Organizational Type, SOS Status Code. IN HAND
  (data/raw/registries/tx_active_franchise.csv, gitignored). **CAVEAT: franchise-tax filers only
  (corps/LLCs with TX nexus) — excludes sole-props/many small firms, so absence ≠ death. A WEAK
  C4 instrument; usable only restricted to corp/LLC borrowers.**
- **Florida — Sunbiz** (CLEANEST): FTP sftp.floridados.gov (Public / PubAccess1845!) or
  dos.fl.gov/sunbiz/other-services/data-downloads/. ALL entities (~3.5M), fixed-width ASCII,
  explicit STATUS (A/I) — the right C4 instrument. NEXT to ingest (fixed-width parser needed).
- **Ohio** — ohiosos.gov/business/business-reports, free monthly, includes dissolved entities;
  format TBD. Tertiary.
- CA/IL = paid or bulk-prohibited (skip). MN = no status field. WA = per-search only.
- Method: normalize name (upper, alnum-only, ws-collapsed) + state; restrict to RECENT resolved
  loans (current registry status uninformative for old loans). Test P(active|PIF) vs P(active|CHGOFF).
