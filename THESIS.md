# THESIS — SBA-financed micro-acquisition as an asset class

> The wedge the whole program drives toward, the claims we can falsify, and the
> honest ceilings. Decided 2026-06-22. Companion to `CLAUDE.md` (program rules)
> and `docs/METHODS.md` (how we estimate things).

## The wedge

Treat the **SBA-financed micro-acquisition** — a small business bought with a 7(a)
(or 504) loan — as an **asset class** with its own risk and return profile:
leveraged, illiquid, owner-dependent, and credit-like. The existing literature
characterizes either (a) firm dynamics from Census microdata (rigorous, but about
job flows, not acquisition returns) or (b) search-fund/ETA returns (thin,
practitioner-dominated, selection-prone). We live in the gap: **what survival and
loss does an SBA-financed acquisition actually deliver, what drives the spread, and
what return should a buyer therefore demand?**

National SBA data gives the base rates at scale. **Wisconsin** is the deep,
entity-resolved laboratory where we can check whether the loan record actually
tracks the business — the load-bearing assumption of the whole exercise.

## Falsifiable claims (the spine of the paper/book)

Each is stated so it can be **disconfirmed**; we log whichever way the data lands.

1. **C1 (conditionally confirmed) — Risk is patterned, but sector is a *crisis amplifier*, not a stable predictor.** Loan vintage dominates (industry eta-squared ~12x smaller than vintage eta-squared). Sector predicts survival strongly in downturn vintages (Spearman rho ~0.85-0.92 for GFC-era 2004-2009 cohorts) but weakly or not at all in calm years (rho ~ -0.2 to 0.25 in 2000-01, 2013, 2015; median 0.45). *Disconfirm:* if sector were either a stable across-the-board predictor OR irrelevant even in crises, this framing fails; the data support the conditional (crisis-amplifier) reading.
2. **C2 — Vintage (macro timing) dominates.** When you buy matters more than what
   you buy. *Disconfirm:* a borrower-level covariate set explains more variance than
   approval-year cohort.
3. **C3 — Frequency ≠ severity.** The sector ranking by default *count* differs from
   the ranking by *dollar loss*; collateral/loan-size composition drives the wedge.
   *Disconfirm:* count-rate and dollar-loss rankings coincide.
4. **C4 — The loan record tracks the business (WI test).** Charge-off corresponds to
   entity dissolution and paid-in-full to a still-active entity, often enough that
   loan outcomes are a usable proxy for business outcomes. *Disconfirm:* large shares
   of charged-off borrowers are still operating, or paid-in-full borrowers have
   dissolved — i.e., the proxy is broken and national findings are about *loans*, not
   *businesses*.
5. **C5 — The implied required return is high and mostly compensation, not alpha.**
   Once survival, loss, leverage, illiquidity, and size are priced, the modeled
   buyer return looks like fair compensation for those risks rather than excess
   return. *Disconfirm:* the modeled expected IRR falls below the PME benchmark
   (~9%) under GFC-analog macro stress (p_fail≈0.35 from the stress grid), and
   clears the search-fund upper anchor (~32%) only under base conditions.
   **C5 is a LABELED CEILING** (assumption-driven; no observed equity returns or
   transaction multiples; taxes/capex omitted). Macro-conditioned p_fail range from
   `analysis/macro-stress/acquisition_stress.csv`: base p_fail=0.083 (5yr CIF,
   empirical), moderate-stress p_fail≈0.19 (dUR=+2pp), GFC-analog p_fail≈0.35
   (dUR=+6pp, dHPI=-30%). Benchmarks: Stanford GSB Search Fund Study 2022/2023
   (~32% IRR upper anchor) and Kaplan-Schoar (2005) PME (~9% lower anchor).
   See `analysis/required-return/c5_benchmark.py` + `c5_benchmark.csv`.

## What the data CAN say
- Loan **survival / time-to-charge-off vs time-to-payoff** (we have `approvaldate`,
  `chargeoffdate`, `paidinfulldate`, `asofdate` → real survival data with censoring).
- **Loss given charge-off** and dollar-weighted loss (`grosschargeoffamount`,
  `grossapproval`, `sbaguaranteedapproval`).
- **Lender economics** proxy (interest rate, term, guarantee split).
- Cross-sections by **NAICS, geography, loan structure, vintage, lender**.
- In **WI**: linkage to registry status, license issue dates, property ownership.

## What the data CANNOT say (honest ceilings — never launder these)
- **No equity returns.** No post-acquisition revenue/EBITDA, no exit, no equity
  stake. ⇒ "Required return" is an **explicit assumption-driven model**, benchmarked
  to PME (Kaplan-Schoar), reported with sensitivity bands — never a measured IRR.
- **Charge-off ≠ business closure; paid-in-full ≠ growth.** Until the WI validation
  (C4), "loan outcome = business outcome" is an *assumption*, flagged as such.
- **Selection.** SBA-guaranteed borrowers passed lender + SBA underwriting; this is
  not the universe of acquisitions, still less of all SMBs.
- **Use of proceeds is mixed** pre-FY2018 (`businessage`/change-of-ownership only from
  FY2018), so "acquisition" can't be cleanly isolated in older cohorts.
- **Fine-grained owner age** needs FSRDC; ABS public is state/MSA only. WI license/
  registration dates are a proxy, not owner birthdate.

## How this becomes a paper AND a book
The **living knowledge base** (`FINDINGS.md` + `/analysis`) is the single source of
numbers. `/paper` renders the academic working paper (claims C1–C5 as results +
robustness + the WI identification). `/book` renders the practitioner guide (same
truth, narrative form: "how risky is it, what drives it, what should you pay, and how
do we know"). Neither artifact stores numbers that aren't regenerable from a script.
