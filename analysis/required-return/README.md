# C5 BENCHMARK — Macro-Conditioned Buyer IRR vs Free Benchmarks

Run: `python c5_benchmark.py` (no external data file needed beyond stress grid).
Outputs: `c5_benchmark.csv`, `model_summary.txt`, `README.md`. Deterministic.

---

## HYPOTHESIS (C5, before running)

Once macro-conditioned failure risk is incorporated, the modeled buyer IRR is mostly **compensation**, not alpha: under base macro conditions it exceeds the public-equity PME benchmark (~9%), but under stress the advantage shrinks substantially. The search-fund anchor (~32%, Stanford GSB Study 2022/2023) serves as an upper reference point.

---

## DISCONFIRMING EVIDENCE (what the model actually shows)

Under base conditions the modeled expected IRR clears PME by a wide margin (consistent with an optimistic ceiling). Under stress it falls substantially:

- **Base** (p_fail=0.083): expected IRR ≈ 48.7% — clears PME (yes) and search-fund anchor (yes)
- **Moderate stress** (p_fail=0.189): expected IRR ≈ 31.6% — clears PME (yes), search-fund anchor (no)
- **GFC-analog** (p_fail=0.351): expected IRR ≈ 5.2% — clears PME (no), search-fund anchor (no)

**However, this is an upper-bound model** (taxes and capex omitted). The apparent alpha under base conditions is almost certainly explained by optimistic assumptions. See CEILING NOTE below.

**DISCONFIRM (triggered):** Under GFC-analog stress (p_fail=0.351), expected IRR falls to **5.2%**, BELOW the PME benchmark (9%). The asset class is **not robustly compensatory** under macro stress — this is the disconfirm condition for C5. Under moderate stress the expected IRR (31.6%) clears PME but misses the search-fund anchor, consistent with 'compensation fragility' under deteriorating conditions. Note: even 'clears PME' under base conditions is an UPPER BOUND (taxes/capex omitted).

---

## CEILING NOTE (explicit — C5 is a labeled ceiling)

Even 'clears PME' is an **upper bound**, not a measured or expected return:

- **Taxes and capex omitted** (~10-20pp overstatement of survive IRR)
- **Entry/exit multiple, SDE growth, buyer salary** are assumptions — no observed equity returns or transaction multiples used
- **No illiquidity premium** in the PME benchmark (~3-5pp gap vs liquid equities)
- **Personal guarantee downside** not modeled (failure cost > equity invested)
- **'Compensation vs alpha' unsettled** without transaction/return data

---

## Free Benchmark Anchors

| Anchor | Value | Source |
|---|---|---|
| Search fund (upper) | 32% IRR | Stanford GSB Search Fund Study 2022/2023 (Pease, Yee, Plummer et al.) |
| Public equity PME (lower) | 9% | Kaplan & Schoar (2005), Journal of Finance 60(4):1791-1823 |

---

## Outputs

- `c5_benchmark.csv`: scenario rows (base/moderate_stress/gfc_analog) + benchmark anchor rows
- `model_summary.txt`: honest C5 verdict with ceiling statement
- `README.md`: this file
