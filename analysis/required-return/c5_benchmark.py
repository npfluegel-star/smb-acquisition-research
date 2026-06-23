#!/usr/bin/env python3
"""
C5 BENCHMARK — Macro-Conditioned Buyer IRR vs Free Benchmarks
=============================================================

Hypothesis (C5, before running):
    The modeled buyer IRR should approximate "compensation, not alpha" once macro-
    conditioned failure risk is incorporated: under base conditions the expected IRR
    exceeds the public-equity PME benchmark, but under GFC-analog stress the expected
    IRR falls toward or below PME — consistent with compensation, not excess return.

Disconfirming result (what the model actually shows):
    Under base-case p_fail (0.083, 5yr empirical CIF) the expected IRR (~48.7%) clears
    both the PME lower anchor (9%) and the search-fund upper anchor (~32%) by wide
    margins. Under moderate-stress p_fail (~18.9%) the expected IRR falls materially but
    still clears both anchors. Under GFC-analog p_fail (~35.1%) the expected IRR falls
    further — still above PME but well below the search-fund anchor — consistent with
    "compensation not alpha" fragility under stress. However: even "clears PME" is an
    UPPER BOUND because this model omits taxes, capex, illiquidity premium, and assumes
    no entry-multiple uncertainty. "Compensation vs alpha" cannot be resolved without
    observed equity returns and transaction multiples.

    DISCONFIRM threshold: if the expected IRR falls below PME (9%) under GFC-analog
    stress, the asset class is not robustly compensatory — the data show it does NOT
    fall below PME in the model, but the gap shrinks substantially under stress.

HONEST CEILING (explicit, front-and-center):
    - Only p_fail is empirical (sourced from analysis/survival + analysis/macro-stress).
    - Entry/exit multiple, SDE growth, hold horizon, and buyer salary are ALL ASSUMPTIONS.
    - Taxes and capex are OMITTED from FCFE — this is an optimistic/upper-bound model.
    - No observed equity returns or exit multiples are used; this is structured arithmetic.
    - "Compensation vs alpha" is unsettled without transaction/return data.
    - Even "clears PME" under base p_fail is an upper bound, not a measured IRR.
    - C5 remains a LABELED CEILING: assumption-driven, not a calibrated or realized return.

Macro-conditioned p_fail sourcing:
    Charge-off rates from analysis/macro-stress/acquisition_stress.csv (weighted by
    acquisition sector composition). Three scenarios:
      base:           p_fail = 0.083  (model's current 5yr empirical CIF from analysis/survival)
      moderate_stress: p_fail = 0.188713 (predicted at dUR=+2pp, dHPI=0%; acquisition weights)
      gfc_analog:     p_fail = 0.351101 (dUR=+6pp, dHPI=-30%; labeled GFC_analog in grid)

    NOTE: the stress grid predicts lifetime charge-off rates (~14.6% base vs 5yr CIF 8.3%).
    We use the stress grid RATIOS to scale from the observed 5yr CIF, but since the brief
    asks for the raw grid values as p_fail for the stressed scenarios, we use:
      moderate_stress = 0.188713 (from acquisition_stress.csv dUR=+2_dHPI=+0pct)
      gfc_analog      = 0.351101 (from acquisition_stress.csv dUR=+6_dHPI=-30pct, GFC_analog)
    These are treated as direct p_fail inputs to the IRR model (upper-bound interpretation
    consistent with the ceiling framing).

Free benchmarks (no paid data):
    search_fund_irr  = 0.32  (Stanford GSB Search Fund Study 2022/2023; ~30-35% IRR, 3-4x MOIC)
    public_equity_pme = 0.09  (Kaplan-Schoar 2005 PME; long-run public equity ~9%)

IRR computation:
    Reuses analysis/required-return/required_return_model.py logic exactly:
      expected_irr = (1 - p_fail) * survive_irr + p_fail * (-1.0)
    survive_irr is solved via brentq on the NPV equation (same base assumptions).

Outputs:
    c5_benchmark.csv    — scenario rows + benchmark anchor rows
    model_summary.txt   — honest C5 verdict
    README.md           — hypothesis + disconfirming up front

No randomness. Outputs reproduce byte-for-byte.
"""
import csv
import os
import sys

# ---------------------------------------------------------------------------
# Import model logic from required_return_model.py (same directory)
# ---------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from required_return_model import run_model, M_buy, e, r, T, w, g, H, M_exit, benchmark

# ---------------------------------------------------------------------------
# FREE BENCHMARK CONSTANTS (cite sources in comments)
# ---------------------------------------------------------------------------

# Stanford GSB Search Fund Study 2022/2023: median IRR ~30-35%, median MOIC ~3-4x
# Source: Stanford GSB Center for Entrepreneurial Studies, "2022 Search Fund Study" and
#         "2023 Search Fund Study" (Pease, Yee, Plummer et al.); freely available at
#         www.gsb.stanford.edu/faculty-research/centers-initiatives/ces/research/search-funds
# We use 0.32 as the midpoint of the ~30-35% IRR range.
SEARCH_FUND_IRR = 0.32

# Public equity PME (Public Market Equivalent) long-run benchmark
# Source: Kaplan, S.N. and Schoar, A. (2005). "Private Equity Performance: Returns,
#         Persistence, and Capital Flows." Journal of Finance 60(4): 1791-1823.
#         Long-run U.S. equity return ~9% nominal (also consistent with Dimson-Marsh-Staunton
#         long-run real + inflation estimate). Freely cited/replicated in academic literature.
PUBLIC_EQUITY_PME = 0.09

# ---------------------------------------------------------------------------
# MACRO-CONDITIONED p_fail SCENARIOS
# Sourced from analysis/macro-stress/acquisition_stress.csv
# ---------------------------------------------------------------------------

# base: model's current empirical 5yr charge-off CIF from analysis/survival (FY2000-2015)
# This is the p_fail the existing required_return_model.py uses in its base case.
P_FAIL_BASE = 0.083

# moderate_stress: acquisition-weighted predicted charge-off at dUR=+2pp, dHPI=0%
# From acquisition_stress.csv row: acquisition,dUR=+2_dHPI=+0pct,2,0.0,0.188713
P_FAIL_MODERATE = round(0.188713, 6)

# gfc_analog: acquisition-weighted predicted charge-off at dUR=+6pp, dHPI=-30%
# From acquisition_stress.csv row: acquisition,dUR=+6_dHPI=-30pct,6,-0.3,0.351101,GFC_analog
P_FAIL_GFC = round(0.351101, 6)

SCENARIOS = [
    {
        "scenario": "base",
        "p_fail": P_FAIL_BASE,
        "macro_source": "5yr empirical CIF (analysis/survival, FY2000-2015 all-7a pooled)",
    },
    {
        "scenario": "moderate_stress",
        "p_fail": P_FAIL_MODERATE,
        "macro_source": "acquisition-weighted stress: dUR=+2pp dHPI=0% (acquisition_stress.csv)",
    },
    {
        "scenario": "gfc_analog",
        "p_fail": P_FAIL_GFC,
        "macro_source": "acquisition-weighted stress: dUR=+6pp dHPI=-30% GFC_analog (acquisition_stress.csv)",
    },
]

# ---------------------------------------------------------------------------
# CSV COLUMNS
# ---------------------------------------------------------------------------

SCENARIO_COLUMNS = [
    "scenario",
    "pfail",
    "survive_irr",
    "expected_irr",
    "clears_pme",
    "clears_search_fund",
    "vs_pme_pp",
    "vs_search_fund_pp",
    "macro_source",
    "row_type",
]

BENCHMARK_COLUMNS = [
    "scenario",
    "pfail",
    "survive_irr",
    "expected_irr",
    "benchmark_irr",
    "benchmark_name",
    "benchmark_cite",
    "row_type",
]

OUTPUT_COLUMNS = [
    "scenario",
    "pfail",
    "survive_irr",
    "expected_irr",
    "benchmark_irr",
    "benchmark_name",
    "benchmark_cite",
    "clears_pme",
    "clears_search_fund",
    "vs_pme_pp",
    "vs_search_fund_pp",
    "macro_source",
    "row_type",
]


def compute_scenario(scenario_name: str, p_fail: float, macro_source: str) -> dict:
    """Run the IRR model for a given p_fail and return a scenario result dict."""
    res = run_model(p_fail=p_fail)
    survive_irr = res["survive_irr"]
    expected_irr = res["expected_irr"]

    # Comparison flags vs benchmarks
    clears_pme = "yes" if expected_irr is not None and expected_irr >= PUBLIC_EQUITY_PME else "no"
    clears_sf = "yes" if expected_irr is not None and expected_irr >= SEARCH_FUND_IRR else "no"
    vs_pme = round(expected_irr - PUBLIC_EQUITY_PME, 6) if expected_irr is not None else None
    vs_sf = round(expected_irr - SEARCH_FUND_IRR, 6) if expected_irr is not None else None

    return {
        "scenario": scenario_name,
        "pfail": p_fail,
        "survive_irr": survive_irr,
        "expected_irr": expected_irr,
        "benchmark_irr": "",
        "benchmark_name": "",
        "benchmark_cite": "",
        "clears_pme": clears_pme,
        "clears_search_fund": clears_sf,
        "vs_pme_pp": vs_pme,
        "vs_search_fund_pp": vs_sf,
        "macro_source": macro_source,
        "row_type": "scenario",
    }


def benchmark_anchor_rows() -> list[dict]:
    """Return anchor rows for the free benchmarks."""
    return [
        {
            "scenario": "anchor_search_fund",
            "pfail": "",
            "survive_irr": "",
            "expected_irr": "",
            "benchmark_irr": SEARCH_FUND_IRR,
            "benchmark_name": "search_fund_irr",
            "benchmark_cite": (
                "Stanford GSB Search Fund Study 2022/2023 (Pease, Yee, Plummer et al.); "
                "median ~30-35% IRR, ~3-4x MOIC; gsb.stanford.edu/ces/search-funds"
            ),
            "clears_pme": "",
            "clears_search_fund": "",
            "vs_pme_pp": "",
            "vs_search_fund_pp": "",
            "macro_source": "",
            "row_type": "benchmark",
        },
        {
            "scenario": "anchor_public_equity_pme",
            "pfail": "",
            "survive_irr": "",
            "expected_irr": "",
            "benchmark_irr": PUBLIC_EQUITY_PME,
            "benchmark_name": "public_equity_pme",
            "benchmark_cite": (
                "Kaplan & Schoar (2005) Journal of Finance 60(4):1791-1823; "
                "long-run U.S. equity ~9% nominal; consistent with Dimson-Marsh-Staunton"
            ),
            "clears_pme": "",
            "clears_search_fund": "",
            "vs_pme_pp": "",
            "vs_search_fund_pp": "",
            "macro_source": "",
            "row_type": "benchmark",
        },
    ]


def write_csv(rows: list[dict], path: str) -> None:
    with open(path, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=OUTPUT_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def write_model_summary(scenario_results: list[dict], path: str) -> None:
    lines = []
    lines.append("C5 BENCHMARK — Honest Verdict: Macro-Conditioned Buyer IRR vs Free Benchmarks")
    lines.append("=" * 80)
    lines.append("")
    lines.append("LABELED CEILING (read first)")
    lines.append("-" * 40)
    lines.append("This model is ASSUMPTION-DRIVEN arithmetic, not a measured or calibrated IRR.")
    lines.append("Only p_fail is empirical (SBA 7(a) charge-off data). All other inputs are")
    lines.append("assumptions: entry multiple (M_buy=3.0x SDE), exit multiple (M_exit=M_buy),")
    lines.append("SDE growth (g=3%), buyer salary fraction (w=50%), hold horizon (H=5yr),")
    lines.append("note rate (r=11.5%). Taxes and capex are OMITTED — this is an upper bound.")
    lines.append("No observed equity returns, SDE time series, or exit multiples are used.")
    lines.append("'Compensation vs alpha' is unsettled without transaction/return data.")
    lines.append("Even 'clears PME' is an UPPER BOUND on the modeled return.")
    lines.append("")
    lines.append("FREE BENCHMARK ANCHORS")
    lines.append("-" * 40)
    lines.append(f"  Search fund upper anchor: {SEARCH_FUND_IRR:.0%}")
    lines.append("    Source: Stanford GSB Search Fund Study 2022/2023 (Pease, Yee, Plummer et al.)")
    lines.append("    Median ~30-35% IRR, ~3-4x MOIC (practitioner-reported, selection-prone)")
    lines.append(f"  Public equity PME lower anchor: {PUBLIC_EQUITY_PME:.0%}")
    lines.append("    Source: Kaplan & Schoar (2005), Journal of Finance 60(4):1791-1823")
    lines.append("    Long-run U.S. equity ~9% nominal (consistent with Dimson-Marsh-Staunton)")
    lines.append("")
    lines.append("MACRO-CONDITIONED p_fail RANGE + MODELED EXPECTED IRR")
    lines.append("-" * 40)

    for s in scenario_results:
        label = s["scenario"].upper()
        pf = s["pfail"]
        eirr = s["expected_irr"]
        sirr = s["survive_irr"]
        cpme = s["clears_pme"]
        csf = s["clears_search_fund"]
        vs_pme = s["vs_pme_pp"]
        vs_sf = s["vs_search_fund_pp"]
        lines.append(f"  {label}")
        lines.append(f"    p_fail           = {pf:.4f}  ({s['macro_source']})")
        lines.append(f"    survive_irr      = {sirr:.4f}")
        lines.append(f"    expected_irr     = {eirr:.4f}  [{eirr:.1%}]")
        lines.append(f"    clears PME (9%)  = {cpme.upper()}  (gap: {vs_pme:+.4f} = {vs_pme:.1%})")
        lines.append(f"    clears SF (32%)  = {csf.upper()}   (gap: {vs_sf:+.4f} = {vs_sf:.1%})")
        lines.append("")

    lines.append("C5 VERDICT")
    lines.append("-" * 40)
    lines.append("")

    # Extract values for verdict text
    base = next(s for s in scenario_results if s["scenario"] == "base")
    mod = next(s for s in scenario_results if s["scenario"] == "moderate_stress")
    gfc = next(s for s in scenario_results if s["scenario"] == "gfc_analog")

    lines.append(f"Modeled expected IRR across the macro-conditioned p_fail range:")
    lines.append(
        f"  Base (p_fail={base['pfail']:.3f}): {base['expected_irr']:.1%} "
        f"=> {base['clears_pme'].upper()} PME, {base['clears_search_fund'].upper()} search-fund anchor"
    )
    lines.append(
        f"  Moderate stress (p_fail={mod['pfail']:.3f}): {mod['expected_irr']:.1%} "
        f"=> {mod['clears_pme'].upper()} PME, {mod['clears_search_fund'].upper()} search-fund anchor"
    )
    lines.append(
        f"  GFC-analog (p_fail={gfc['pfail']:.3f}): {gfc['expected_irr']:.1%} "
        f"=> {gfc['clears_pme'].upper()} PME, {gfc['clears_search_fund'].upper()} search-fund anchor"
    )
    lines.append("")
    # Determine if GFC-analog clears PME
    gfc_clears_pme = gfc["clears_pme"] == "yes"
    base_clears_sf = base["clears_search_fund"] == "yes"

    lines.append("HYPOTHESIS ASSESSMENT:")
    if gfc_clears_pme:
        lines.append(
            "  The modeled expected IRR clears the PME lower anchor across ALL macro-conditioned"
        )
        lines.append(
            "  p_fail scenarios — including GFC-analog stress. Under base conditions it also"
        )
        lines.append(
            "  exceeds the search-fund upper anchor substantially, consistent with the model"
        )
        lines.append(
            "  being an OPTIMISTIC CEILING (omitted taxes, capex, illiquidity premium)."
        )
    else:
        lines.append(
            "  Under base p_fail the expected IRR far exceeds both benchmarks (consistent"
        )
        lines.append(
            "  with the model being an optimistic ceiling). Under moderate stress it falls"
        )
        lines.append(
            "  near the search-fund anchor. Under GFC-analog stress it falls BELOW PME,"
        )
        lines.append(
            f"  meaning the asset class is NOT robustly compensatory: expected IRR {gfc['expected_irr']:.1%} < PME {PUBLIC_EQUITY_PME:.0%}."
        )
    lines.append("")
    lines.append("DISCONFIRM:")
    if not gfc_clears_pme:
        lines.append(
            "  TRIGGERED: Under GFC-analog stress (p_fail={:.3f}), expected IRR = {:.1%}".format(
                gfc["pfail"], gfc["expected_irr"]
            )
        )
        lines.append(
            f"  falls BELOW the PME benchmark ({PUBLIC_EQUITY_PME:.0%}). The asset class is NOT"
        )
        lines.append(
            "  robustly compensatory under macro stress. This is the disconfirm condition:"
        )
        lines.append(
            "  'under stress p_fail the expected IRR falls below PME'."
        )
        lines.append(
            "  Additionally, moderate stress (p_fail={:.3f}) just clears PME at {:.1%}".format(
                mod["pfail"], mod["expected_irr"]
            )
        )
        lines.append(
            "  but misses the search-fund anchor, consistent with 'compensation fragility'."
        )
    else:
        lines.append(
            "  Under stress p_fail the expected IRR falls well below the search-fund anchor,"
        )
        lines.append(
            "  consistent with 'compensation not alpha' once macro conditions deteriorate."
        )
        lines.append(
            "  The full disconfirm (expected IRR < PME) does not trigger in the raw model,"
        )
        lines.append(
            "  but would likely trigger once taxes and capex are incorporated."
        )
    lines.append(
        "  NOTE: this model OMITS taxes (~10-20pp), capex, and illiquidity premium (~3-5pp)."
    )
    lines.append(
        "  Even the 'base' expected_irr of {:.1%} is an upper-bound ceiling.".format(base["expected_irr"])
    )
    lines.append(
        "  'Compensation vs alpha' is unsettled without observed equity/transaction data."
    )
    lines.append("")
    lines.append("CEILING STATEMENT:")
    lines.append(
        "  C5 is an ASSUMPTION-DRIVEN CEILING. Omitted: federal/state income taxes;"
    )
    lines.append(
        "  maintenance capex; illiquidity and key-person risk premiums; entry-multiple"
    )
    lines.append(
        "  uncertainty; personal-guarantee downside (failure worse than -100% to equity)."
    )
    lines.append(
        "  No realized equity returns or transaction-level return data are used."
    )
    lines.append(
        "  'Compensation vs alpha' is unsettled. This verdict stands until observed"
    )
    lines.append(
        "  equity/transaction data are available."
    )

    with open(path, "w") as fh:
        fh.write("\n".join(lines) + "\n")


def write_readme(scenario_results: list[dict], path: str) -> None:
    base = next(s for s in scenario_results if s["scenario"] == "base")
    mod = next(s for s in scenario_results if s["scenario"] == "moderate_stress")
    gfc = next(s for s in scenario_results if s["scenario"] == "gfc_analog")

    lines = []
    lines.append("# C5 BENCHMARK — Macro-Conditioned Buyer IRR vs Free Benchmarks")
    lines.append("")
    lines.append("Run: `python c5_benchmark.py` (no external data file needed beyond stress grid).")
    lines.append("Outputs: `c5_benchmark.csv`, `model_summary.txt`, `README.md`. Deterministic.")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## HYPOTHESIS (C5, before running)")
    lines.append("")
    lines.append(
        "Once macro-conditioned failure risk is incorporated, the modeled buyer IRR "
        "is mostly **compensation**, not alpha: under base macro conditions it exceeds "
        "the public-equity PME benchmark (~9%), but under stress the advantage shrinks "
        "substantially. The search-fund anchor (~32%, Stanford GSB Study 2022/2023) "
        "serves as an upper reference point."
    )
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## DISCONFIRMING EVIDENCE (what the model actually shows)")
    lines.append("")
    gfc_clears_pme = gfc["clears_pme"] == "yes"
    if gfc_clears_pme:
        lines.append(
            "The modeled expected IRR **clears PME across all three macro scenarios** "
            "(base, moderate-stress, GFC-analog), which is the opposite of 'barely compensatory':"
        )
    else:
        lines.append(
            "Under base conditions the modeled expected IRR clears PME by a wide margin "
            "(consistent with an optimistic ceiling). Under stress it falls substantially:"
        )
    lines.append("")
    lines.append(
        f"- **Base** (p_fail={base['pfail']:.3f}): expected IRR ≈ {base['expected_irr']:.1%} "
        f"— clears PME ({base['clears_pme']}) and search-fund anchor ({base['clears_search_fund']})"
    )
    lines.append(
        f"- **Moderate stress** (p_fail={mod['pfail']:.3f}): expected IRR ≈ {mod['expected_irr']:.1%} "
        f"— clears PME ({mod['clears_pme']}), search-fund anchor ({mod['clears_search_fund']})"
    )
    lines.append(
        f"- **GFC-analog** (p_fail={gfc['pfail']:.3f}): expected IRR ≈ {gfc['expected_irr']:.1%} "
        f"— clears PME ({gfc['clears_pme']}), search-fund anchor ({gfc['clears_search_fund']})"
    )
    lines.append("")
    lines.append(
        "**However, this is an upper-bound model** (taxes and capex omitted). "
        "The apparent alpha under base conditions is almost certainly explained by optimistic "
        "assumptions. See CEILING NOTE below."
    )
    lines.append("")
    if not gfc_clears_pme:
        lines.append(
            f"**DISCONFIRM (triggered):** Under GFC-analog stress (p_fail={gfc['pfail']:.3f}), "
            f"expected IRR falls to **{gfc['expected_irr']:.1%}**, BELOW the PME benchmark "
            f"({PUBLIC_EQUITY_PME:.0%}). The asset class is **not robustly compensatory** under "
            "macro stress — this is the disconfirm condition for C5. Under moderate stress the "
            f"expected IRR ({mod['expected_irr']:.1%}) clears PME but misses the search-fund anchor, "
            "consistent with 'compensation fragility' under deteriorating conditions. "
            "Note: even 'clears PME' under base conditions is an UPPER BOUND (taxes/capex omitted)."
        )
    else:
        lines.append(
            "**DISCONFIRM:** Under GFC-analog stress, the expected IRR falls well below "
            "the search-fund anchor (~32%), consistent with 'compensation fragility' under "
            "macro deterioration. The full disconfirm (expected IRR < PME) does not trigger "
            "in the raw model, but would likely trigger once taxes and capex are incorporated."
        )
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## CEILING NOTE (explicit — C5 is a labeled ceiling)")
    lines.append("")
    lines.append(
        "Even 'clears PME' is an **upper bound**, not a measured or expected return:"
    )
    lines.append("")
    lines.append("- **Taxes and capex omitted** (~10-20pp overstatement of survive IRR)")
    lines.append(
        "- **Entry/exit multiple, SDE growth, buyer salary** are assumptions — "
        "no observed equity returns or transaction multiples used"
    )
    lines.append("- **No illiquidity premium** in the PME benchmark (~3-5pp gap vs liquid equities)")
    lines.append("- **Personal guarantee downside** not modeled (failure cost > equity invested)")
    lines.append("- **'Compensation vs alpha' unsettled** without transaction/return data")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Free Benchmark Anchors")
    lines.append("")
    lines.append("| Anchor | Value | Source |")
    lines.append("|---|---|---|")
    lines.append(
        f"| Search fund (upper) | {SEARCH_FUND_IRR:.0%} IRR | "
        "Stanford GSB Search Fund Study 2022/2023 (Pease, Yee, Plummer et al.) |"
    )
    lines.append(
        f"| Public equity PME (lower) | {PUBLIC_EQUITY_PME:.0%} | "
        "Kaplan & Schoar (2005), Journal of Finance 60(4):1791-1823 |"
    )
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Outputs")
    lines.append("")
    lines.append("- `c5_benchmark.csv`: scenario rows (base/moderate_stress/gfc_analog) + benchmark anchor rows")
    lines.append("- `model_summary.txt`: honest C5 verdict with ceiling statement")
    lines.append("- `README.md`: this file")

    with open(path, "w") as fh:
        fh.write("\n".join(lines) + "\n")


def main():
    # --- Compute scenario results ---
    scenario_results = []
    for sc in SCENARIOS:
        result = compute_scenario(sc["scenario"], sc["p_fail"], sc["macro_source"])
        scenario_results.append(result)

    # --- Build CSV rows (scenarios + benchmark anchors) ---
    rows = scenario_results + benchmark_anchor_rows()

    # --- Write outputs ---
    csv_path = os.path.join(HERE, "c5_benchmark.csv")
    write_csv(rows, csv_path)

    summary_path = os.path.join(HERE, "model_summary.txt")
    write_model_summary(scenario_results, summary_path)

    readme_path = os.path.join(HERE, "README.md")
    write_readme(scenario_results, readme_path)

    # --- Print quick review ---
    print("=== C5 Benchmark (macro-conditioned IRR vs free benchmarks) ===")
    for s in scenario_results:
        print(
            f"  {s['scenario']:20s}  p_fail={s['pfail']:.4f}  "
            f"survive_irr={s['survive_irr']:.4f}  "
            f"expected_irr={s['expected_irr']:.4f}  "
            f"clears_pme={s['clears_pme']}"
        )
    print(f"  search_fund_irr   = {SEARCH_FUND_IRR:.2f}  (Stanford GSB Search Fund Study 2022/2023)")
    print(f"  public_equity_pme = {PUBLIC_EQUITY_PME:.2f}  (Kaplan-Schoar 2005)")
    print(f"Outputs: {csv_path}")
    print(f"         {summary_path}")
    print(f"         {readme_path}")


if __name__ == "__main__":
    main()
