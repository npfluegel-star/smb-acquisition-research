# Result — Buyer Equity-Return Model: SBA-Financed Micro-Acquisition

Parameter-driven model; all assumptions stated. Only p_fail is empirical.
Regenerable via `python required_return_model.py`. Deterministic; byte-for-byte reproducible.

> **CROSSCHECK CORRECTION (2026-06-22) — supersedes stale figures below.** An adversarial
> cross-check found the prior headline "expected IRR" used `(E[MOIC])^(1/H)−1` (annualized
> *expected* MOIC), which by Jensen's inequality **overstates** the probability-weighted return,
> badly so at high p_fail. **`expected_irr` is now the honest probability-weighted per-path
> return** `(1−p_fail)·survive_irr + p_fail·(−100%)`; the old quantity is retained as
> `annualized_expected_moic`. Corrected numbers:
> - **Base expected_irr ≈ 48.7%** (≈ the old 48.9% at base — they coincide only when p_fail is low).
> - **At the GFC-vintage p_fail=0.22, expected_irr = 26.5%** (the old metric read 44.2%).
> - **Consequently p_fail is now a MAJOR driver (~31pp range, 57%→26%), NOT "barely 6pp"** as
>   previously stated — that earlier conclusion was an artifact of the wrong metric. Assumptions
>   still dominate (M_buy ~86pp, operator salary w ~56pp), but failure risk matters a lot.
> - This *strengthens* the C5 story: under a downturn-vintage failure rate the modeled return
>   falls toward the benchmark, so the apparent "alpha" is even more fragile than first reported.
> Figures in the body below that predate this correction should be read against the regenerated
> `base_case.csv` / `sensitivity_oneway.csv`.

---

## STRONGEST OBJECTIONS / CEILINGS (read first)

1. **Only p_fail is empirical.** The 5yr charge-off CIF (8.3%) and 10yr CIF (12.7%) come
   from `analysis/survival` (all-7(a) FY2000-2015). Every other input -- SDE multiple,
   growth rate, buyer salary, exit multiple -- is an **assumption**. This model is a
   structured what-if, not a measured IRR. Do not interpret the expected IRR as a real
   historical or expected return.

2. **Personal guarantees make failure worse than -100% to equity.** SBA requires personal
   guarantees on all 7(a) loans. The model assumes failure => total equity loss (payoff = 0).
   In reality, a failed borrower may owe the remaining loan balance personally, making the
   economic loss LARGER than the down payment. The model is optimistic about the downside.

3. **Taxes and capex are omitted (optimistic ceiling).** FCFE in this model =
   SDE_t - w*SDE0 - debt_service. Real after-tax levered equity cash flow requires
   subtracting federal + state income taxes and maintenance capex. These omissions likely
   overstate the survive IRR by 10-20 percentage points.

4. **p_fail is all-7(a), not acquisition-specific.** Acquisition loans (businessage =
   'Change of Ownership') are only identifiable in FY2018+ data and are heavily
   right-censored. The acquisition-specific 3yr CIF (~3%) in `analysis/acquisition-subset`
   is provisional. The all-7(a) 5yr CIF (8.3%) is the best available empirical figure.

5. **Multiples are seller-marketed.** BizBuySell median multiples are from listing and
   closed-transaction data self-reported by brokers. They are selection-biased toward
   successfully-brokered deals with adequate documentation. True transaction multiples for
   less-documentable micro-businesses may be lower.

6. **No illiquidity or key-person premium.** Public equity (the benchmark at 9%) is
   continuously liquid. A micro-acquisition is illiquid, owner-dependent, and single-name
   concentrated. A risk-adjusted benchmark comparison should add 3-5pp for these factors,
   which would shrink the implied alpha.

---

## Headline Numbers (base case)

| Metric | Value | Notes |
|---|---|---|
| Survive IRR | **62.2%** | IF all assumptions hold and the business does NOT fail |
| p_fail (5yr empirical) | **8.3%** | All-7(a) CIF, empirical (analysis/survival) |
| Expected IRR | **48.9%** | Survive IRR weighted by (1 - p_fail); failure => equity loss |
| Public-equity benchmark | 9.0% | Long-run approximate equity return |
| Risk premium (expected) | +39.9pp | Expected IRR minus benchmark |
| MOIC (survive) | 7.99x | Undiscounted total return on equity if no failure |
| Breakeven exit multiple | **1.25x SDE** | M_exit at which survive IRR = 9% benchmark |

Base assumptions: M_buy=3.0, e=10%, r=11.5%, T=10yr, w=50%, g=3%, H=5yr, M_exit=3.0.

The wide gap between expected IRR (49%) and benchmark (9%) is primarily explained by:
(a) taxes and capex omitted (optimistic ceiling); (b) no illiquidity premium in benchmark;
(c) SDE multiple and growth rate are assumptions, not measured; (d) the model shows
compensation structure clearly -- but the absolute level is inflated by the optimistic inputs.

---

## Which Sensitivities Move It Most

From `sensitivity_oneway.csv`, expected_irr ranges:

| Parameter | Low expected IRR | High expected IRR | Range |
|---|---|---|---|
| **M_exit** | 30.5% (M_exit=2.0) | 61.2% (M_exit=4.0) | ~31pp |
| **H (horizon)** | 61.8% (H=3) | 33.5% (H=10) | ~28pp |
| **M_buy** | 64.0% (M_buy=2.0) | 38.3% (M_buy=4.0) | ~26pp |
| **g (SDE growth)** | 34.7% (g=0.00) | 60.1% (g=0.06) | ~25pp |
| **w (buyer salary)** | 57.3% (w=0.35) | 38.2% (w=0.65) | ~19pp |
| **r (rate)** | 52.6% (r=0.09) | 44.8% (r=0.14) | ~8pp |
| **p_fail** | 50.6% (p_fail=0.03) | 44.2% (p_fail=0.22) | ~6pp |

**Key findings from sensitivity:**

1. **M_exit, M_buy, g, H, and w dominate the return.** These are all assumptions. The
   model is highly sensitive to inputs we cannot measure from the SBA data.

2. **p_fail (the only empirical input) has the smallest range** (~6pp from 3% to 22%).
   Even using the GFC-worst-case failure rate (22%), expected IRR stays at 44% -- far above
   benchmark. The failure risk adjustment is real but modest relative to the cash-flow
   assumptions.

3. **Low SDE growth (g=0.00) is the hardest stress.** If the acquired business does not
   grow (consistent with Haltiwanger et al. finding that small old firms grow slowly),
   expected IRR falls to 35% -- still above benchmark but substantially lower.

4. **Salary friction (w) matters.** If the buyer must pay themselves a large salary
   (w=0.65 of SDE), expected IRR drops to 38%. Buyers who undercount their own
   compensation systematically overstate returns.

---

## Hypothesis Assessment

**Hypothesis C5:** Once failure risk + leverage + illiquidity are priced, the modeled
return is mostly compensation, not alpha.

**Model result (base): DISCONFIRMED in the raw arithmetic.** The base expected IRR (49%)
far exceeds the benchmark (9%) even with failure risk included.

**Macro-conditioned p_fail range + free-benchmark bracketing:**
See `c5_benchmark.py` / `c5_benchmark.csv` for the full C5 benchmark analysis.

| Scenario | p_fail | expected_irr | Clears PME (9%) | Clears Search Fund (32%) |
|---|---|---|---|---|
| base | 0.083 (5yr empirical CIF) | ~48.7% | YES | YES |
| moderate_stress | 0.189 (dUR=+2pp acquisition) | ~31.6% | YES | NO (barely) |
| gfc_analog | 0.351 (dUR=+6pp dHPI=-30%) | ~5.2% | **NO** | NO |

p_fail sourced from `analysis/macro-stress/acquisition_stress.csv`.
Benchmarks: Stanford GSB Search Fund Study 2022/2023 (~32% IRR, upper anchor);
Kaplan-Schoar (2005) PME (~9%, lower anchor). Both are FREE (no paid data).

**DISCONFIRM (triggered under GFC-analog stress):** When p_fail rises to 0.35 (the
stress-grid GFC-analog scenario), the modeled expected IRR falls to ~5.2% — BELOW the
PME benchmark (9%). Under moderate stress (p_fail~0.19), expected IRR (~31.6%) clears
PME but misses the search-fund anchor. The asset class is not robustly compensatory under
macro deterioration.

**However, ALL of this is a LABELED CEILING:**
- Taxes and capex are OMITTED (~10-20pp overstatement of survive IRR).
- No illiquidity/key-person premium in the benchmark (~3-5pp additional gap).
- Entry/exit multiple, SDE growth, buyer salary are all ASSUMPTIONS.
- No observed equity returns or transaction multiples are used.
- Even "clears PME" under base conditions is an upper bound, not a measured IRR.
- "Compensation vs. alpha" cannot be resolved without observed multiples, tax rates,
  and actual SDE time series — all require data beyond the SBA loan file.

C5 remains **explicitly a ceiling** and a labeled open question.
