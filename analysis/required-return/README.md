# ANALYSIS (Phase 2) — Buyer Equity-Return Model: SBA-Financed Micro-Acquisition

Run: `python required_return_model.py` (no data file needed; parameter-driven).
Outputs: `base_case.csv`, `sensitivity_oneway.csv`. Deterministic; reproduces byte-for-byte.

---

## HONEST CEILING (read first)

**ONLY the failure probability (p_fail) is empirical.** It is drawn from the all-7(a)
charge-off cumulative incidence (CIF) computed in `analysis/survival` (FY2000-2015 pooled:
5yr CIF = 0.083, 10yr CIF = 0.127).

**Every other input is an assumption:**
- SDE purchase-price multiple (M_buy): calibrated to BizBuySell median ranges; not observed
- Annual SDE growth (g): assumed equal to long-run nominal GDP; no observed SDE time series
- Buyer salary fraction (w): structural assumption about owner-operator compensation
- Exit multiple (M_exit): no observed exit-multiple distribution for this asset class

**This model is explicit, assumption-driven arithmetic — a structured what-if. It is NOT
a calibrated or measured IRR.** Interpret all outputs as: "IF these assumptions hold, THEN
the arithmetic implies X." Any calibration of multiples or growth rates is a later phase.

Taxes and capital expenditures are **omitted** from FCFE — this is an optimistic/ceiling
computation. Real after-tax returns would be lower.

---

## Hypothesis (C5, before running)

Once failure risk + leverage + illiquidity are priced into the expected return, the modeled
return is mostly **compensation** for those risks, not alpha. The expected IRR should be
close to the public-equity benchmark (~9%) once failure probability is applied.

## Disconfirming result (what the model actually shows)

The base-case expected IRR clears the public-equity benchmark by a wide margin (~49% vs 9%)
even under conservative assumptions. If real, this would imply substantial alpha. However,
this gap is almost certainly explained by the **omission of taxes, capex, and key-person
risk premium**, the **optimistic SDE-growth assumption**, and the **seller-marketed multiples
as calibration**. The model is a ceiling, not a prediction.

---

## Model Description

All computation is in SDE units (SDE0 = 1.0, i.e., normalized to the first-year seller's
discretionary earnings). This makes the model parameter-driven with no data file required.

### Capital Structure

```
P = M_buy * SDE0           # purchase price
E = e * P                  # equity injection (buyer's down payment)
L = P - E                  # SBA 7(a) loan principal
A = L*r / (1-(1+r)^-T)    # annual fully-amortizing debt service
```

### Cash Flows (levered, to equity)

```
SDE_t  = SDE0 * (1+g)^t                  # SDE grows at rate g
FCFE_t = SDE_t - w*SDE0 - A              # t = 1..H
```

`w*SDE0` is the buyer-operator's market salary (SDE is before owner compensation, so the
buyer must explicitly deduct what they pay themselves). Taxes and capex are **omitted** —
this is optimistic; real equity cash flow would be lower.

### Exit

```
SDE_H        = SDE0 * (1+g)^H
L_rem        = L*(1+r)^H - A*((1+r)^H - 1)/r    # remaining loan balance
TV           = M_exit * SDE_H                     # terminal enterprise value
net_exit_eq  = TV - L_rem                         # equity proceeds at exit
```

### Survive IRR

The survive IRR `i` solves:

```
-E + sum_{t=1..H} FCFE_t/(1+i)^t + net_exit_eq/(1+i)^H = 0
```

Solved via `scipy.optimize.brentq` over [-0.99, 5.0]. Returns None if no sign change.

### Expected Returns (with failure)

Failure = total equity loss (p_fail from empirical all-7(a) CIF; failure recovery = 0).

```
MOIC_survive    = (sum FCFE_t + net_exit_eq) / E
Expected_MOIC   = (1 - p_fail) * MOIC_survive + p_fail * 0
Expected_IRR    = Expected_MOIC^(1/H) - 1
```

### Breakeven Exit Multiple

The M_exit making survive_IRR == benchmark, solved as: M_exit such that
NPV(rate=benchmark, M_exit) = 0. This is equivalent to the IRR condition but numerically
cleaner (linear in M_exit).

---

## Assumptions, Base Values, and Sources

| Assumption | Symbol | Base Value | Basis |
|---|---|---|---|
| Purchase-price multiple | M_buy | 3.0x SDE | BizBuySell small-biz median ~2.5-3.5x; calibration is a later phase [PRACTITIONER] |
| Equity injection fraction | e | 0.10 | SBA 7(a) change-of-ownership minimum 10% down [PRIMARY] |
| SBA note rate | r | 0.115 | SBA 7(a) variable ~prime+2.75; prime ~8.5% mid-2024 [PRIMARY] |
| Loan term | T | 10 yrs | SBA 7(a) max 10yr for working capital/equipment acquisitions [PRIMARY] |
| Buyer salary fraction | w | 0.50 | Buyer must pay themselves out of SDE; 50% = meaningful owner comp [INFERRED] |
| SDE annual growth | g | 0.03 | Long-run nominal GDP growth proxy; no observed SDE time series [INFERRED] |
| Hold horizon | H | 5 yrs | Typical ETA/search-fund hold period [PRACTITIONER] |
| Exit multiple | M_exit | M_buy = 3.0x | No multiple expansion at exit; conservative base [INFERRED] |
| Public-equity benchmark | benchmark | 0.09 | Approximate long-run real + inflation equity return [PRACTITIONER] |
| Failure probability (5yr) | p_fail | 0.083 | **Empirical**: all-7(a) charge-off CIF at 5yr, FY2000-2015 (analysis/survival) [PRIMARY] |
| Failure probability (10yr) | p_fail | 0.127 | **Empirical**: all-7(a) charge-off CIF at 10yr, FY2000-2015 (analysis/survival) [PRIMARY] |

---

## Sensitivity Parameters

One-way sensitivity: each parameter swept low/base/high while others held at base.

| Parameter | Low | Base | High | Notes |
|---|---|---|---|---|
| M_buy | 2.0 | 3.0 | 4.0 | Purchase price multiple |
| e | 0.10 | 0.15 | 0.30 | Equity injection fraction |
| r | 0.09 | 0.115 | 0.14 | Note rate |
| T | 7 | 10 | 25 | Loan term (yrs) |
| g | 0.00 | 0.03 | 0.06 | SDE growth |
| H | 3 | 5 | 10 | Hold horizon (yrs) |
| M_exit | M_buy-1=2.0 | M_buy=3.0 | M_buy+1=4.0 | Exit multiple |
| w | 0.35 | 0.50 | 0.65 | Buyer salary fraction |
| p_fail | 0.03 (acquisition-provisional) | 0.083 (all-7a empirical) | 0.22 (GFC-vintage) | Failure probability |

---

## Strongest Objections / Ceilings

See `summary.md` for the full objections section.

1. **Only p_fail is empirical.** All cash-flow and valuation inputs are assumptions. The
   model is a structured ceiling, not a measured return.
2. **Taxes and capex omitted.** Real after-tax FCFE is substantially lower. A 30% marginal
   tax rate on operating income would cut the levered equity return materially.
3. **Personal guarantees not modeled.** SBA requires personal guarantees on all 7(a) loans.
   A failed business can leave the buyer with a personal liability exceeding the equity
   invested — making the failure payoff WORSE than -100% to equity (not zero as assumed here).
4. **p_fail is all-7(a), not acquisition-specific.** The acquisition CIF from
   `analysis/acquisition-subset` is provisional and right-censored (FY2018+ only). The
   all-7(a) figure may understate or overstate acquisition-specific failure risk.
5. **Multiple calibration is marketing data.** BizBuySell multiples are seller-marketed
   and selection-biased upward. True transaction multiples may be lower.
6. **No illiquidity or key-person premium.** The benchmark (public equity) is liquid; this
   asset is highly illiquid and owner-dependent. A proper risk-adjusted comparison would
   require a larger illiquidity premium in the benchmark.
