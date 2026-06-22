# EXPANSION MAP — going deeper + broader without losing depth

> Reconnaissance synthesized 2026-06-22 (three scout passes; specifics partly knowledge-based —
> **re-verify each endpoint on first pull**, per CLAUDE.md). Strategy: we have a **loan-level
> spine** (~2M SBA loans, each with borrower name/geo/NAICS/vintage/lender/amount/outcome). We
> expand by **attaching layers that key to the spine** — every new source becomes a *covariate*,
> an *outcome*, or a *calibration input* for a model we already built. Breadth that doesn't link
> to the spine is out of scope. Each addition still flows through the reproducible + adversarial
> **crosscheck** discipline.

## Layer A — Macro / local-economy covariates (HIGHEST depth-per-effort)
Merge measured local shocks onto each loan by geography×approval-period → **replace bare "vintage
fixed effects" with mechanisms**, directly attacking the open identification gap from
`analysis/sector-vintage` (macro GFC vs boom-era underwriting). Join key: `projectstate`/
`projectcounty` × `approvalfy` (+ a county-name→FIPS crosswalk, ~95% auto-matchable).

| Source | Adds | Pull | Status |
|---|---|---|---|
| **FHFA House Price Index (state)** | state HPI by year/qtr — the load-bearing covariate (Real Estate is our #1 charge-off sector) | keyless CSV `https://www.fhfa.gov/hpi/download/quarterly_datasets/hpi_at_state.csv` (`state,year,qtr,index`) | **VERIFIED, pullable NOW** |
| FHFA HPI (county/MSA) | local HPI; county sparse (~1k/3.1k counties), MSA good (~380) | keyless `hpi_at_county.xlsx`; build CBSA crosswalk | free |
| **FRED state unemployment / GDP** | state unemployment, real GDP by year | free **API key** (api.stlouisfed.org); series like `<ST>UR` (verify each) | needs free key |
| **BLS LAUS county unemployment** | county unemployment monthly (FIPS series) | free **API key** (bls.gov/developers) | needs free key |
| **BLS QCEW** county×NAICS emp/wages | local market employment + wages, no suppression (better than CBP for thin counties) | keyless bulk CSV | free |
| Census CBP / BFS | establishment counts (CBP, suppressed in rural) / business-formation demand (BFS) | Census **API key** | needs free key |

## Layer B — New SBA-family outcomes/linkages
| Source | Adds | Pull | Status |
|---|---|---|---|
| **SBA 504** (already in `data/raw`) | real-estate-secured, CDC/3rd-party structure → a comparison asset class to 7(a) | already held (227K loans) | **zero dependency NOW** |
| **PPP** (~11.1M loans) | name+geo+NAICS linkage → COVID-liquidity **natural experiment** (did a 7(a) borrower who got PPP survive better?) + a 2nd asset class. Forgiveness status = liquidity received | public bulk (data.sba.gov); **verify name-redaction on <$150k** (believed released post-2020) | high; entity-match effort |
| COVID **EIDL** (~3.7M) | disaster-liquidity overlap | public-ish (FOIA/mirrors) | medium |
| SBA SOP guarantee-rule history + franchise registry | time-varying guarantee % (fix the RDD/policy angle) + franchise flag | scrape SOP PDFs; registry CSV | medium, manual |
| SBIC / microloans / 1502 / Colson | — | NOT public at loan level | not feasible |

## Layer C — Business-outcome resolution at scale (extends C4 beyond WI/N=9)
The Wisconsin scrape proved the pipeline but blocked at scale. Go multi-state via **free bulk SoS
registries** instead of scraping.
- **Free bulk state registries** (name, status, formation/dissolution): **CA, TX, NY, FL, PA, MA, IL** (+ WI we have). Join on name+city → entity *active/dissolved* status → the definitive C4 test at large N. ~30–60 min/state to ingest.
- **USASpending.gov** (free API): federal-contract activity = a "still alive" signal post-loan.
- **OpenCorporates** (freemium API / paid bulk ~$1–5k) for national coverage; **Enigma** (paid) notably bundles SBA + legal status + UCC.
- Gotcha (carries from WI): "Administratively Dissolved" ≈ failure-to-file, not closure; fuzzy name matching (rapidfuzz) + city tiebreak; sole-props/DBAs under-covered.

## Layer D — Returns/valuation calibration (turns the C5 "ceiling" into an estimate)
The required-return model's biggest sensitivity is the entry SDE multiple (currently assumed 3.0×).
- **BizBuySell** Insight tables (cheap, ~$300): median SDE multiples by sector/region → replace the assumed multiple (apply ~0.85× for seller bias).
- **BizMiner / DealStats / Pratt's Stats** (paid $300–2k): transaction-level multiples by sector/size/era (incl. 2005–09).
- **Stanford GSB Search Fund Study** (free): published ETA IRR ~30–35% / MOIC ~3–4× → an upper-bound bracket for our modeled return (public equity ~9% = lower bound).

## Recommended sequencing (depth-preserving)
1. **NOW, zero dependency, no user action:**
   - **A1 — FHFA HPI macro merge**: ingest state HPI, attach to loans by state×approval-year, and re-run the charge-off / sector-vintage analysis with HPI-change as a covariate → test whether the "crisis amplification" is *house-price* driven (esp. RE/Construction/Finance). Biggest single depth unlock.
   - **B1 — 504 analysis**: mirror the 7(a) survival/charge-off cuts on the 504 data we already hold.
2. **After a few free key sign-ups (user action):** FRED + BLS LAUS + Census keys → full macro/local-economy covariate set → a *macro-mechanism* hazard model (the rigorous answer to macro-vs-underwriting).
3. **Bulk pulls (no key, some effort):** PPP linkage (COVID natural experiment); multi-state SoS registries → C4 at scale.
4. **Budget decisions (user):** BizBuySell (~$300) to calibrate the required-return model; OpenCorporates/Enigma if national entity resolution is wanted.

## User actions needed (none block step 1)
- Free API keys (each ~2 min): FRED (`fredaccount.stlouisfed.org`), BLS (`bls.gov/developers`), Census (`api.census.gov/data/key_signup.html`). Drop into `data/.env` (`FRED_API_KEY`, `BLS_API_KEY`, `CENSUS_API_KEY`).
- Decide on any paid data (BizBuySell ~$300; OpenCorporates/Enigma; BizMiner) — only Layer C-national and Layer D-precise need money.
