#!/usr/bin/env python3
"""
ANALYSIS (Phase 2): Buyer equity-return model for an SBA-financed micro-acquisition.

Hypothesis (C5, before running):
  Once failure risk + leverage + illiquidity are priced, the modeled return is mostly
  COMPENSATION for those risks, not alpha. The expected IRR should be close to the
  public-equity benchmark (~9%) once failure probability is applied — leaving little
  or no excess return.

Disconfirming result (what the model actually shows):
  The base-case expected IRR CLEARS the public-equity benchmark by a wide margin even
  under conservative assumptions. If true in the model, it would imply alpha — but see
  the HONEST CEILING below. This is a structured what-if, not a measured IRR.

HONEST CEILING (front-and-center):
  ONLY the failure probability (p_fail) is empirical, drawn from the all-7(a) charge-off
  cumulative incidence in analysis/survival. Every cash-flow and valuation input —
  SDE multiple, SDE growth rate, buyer salary fraction, exit multiple — is an ASSUMPTION.
  No observed equity returns, SDE time series, or exit-multiple distributions are used.
  This model is explicit assumption-driven arithmetic, not a calibrated or measured IRR.
  Interpret outputs as: "IF these assumptions hold, THEN the arithmetic implies X."

Mechanics (all in SDE units; SDE0 = 1.0):
  P = M_buy * SDE0           # purchase price
  E = e * P                  # equity injection
  L = P - E                  # SBA loan principal
  A = L*r / (1-(1+r)**-T)    # annual debt service (fully amortizing)
  SDE_t = SDE0*(1+g)**t      # SDE grows at g per year
  FCFE_t = SDE_t - w*SDE0 - A  # levered free cash to equity (taxes/capex OMITTED — optimistic)
  L_rem = L*(1+r)**H - A*((1+r)**H - 1)/r   # remaining principal after H payments
  TV = M_exit * SDE_H        # terminal enterprise value
  net_exit_equity = TV - L_rem
  Survive IRR solves: -E + sum FCFE_t/(1+i)^t + net_exit_equity/(1+i)^H = 0

No randomness. Outputs reproduce byte-for-byte.
"""
import csv
import math
import os

from scipy.optimize import brentq

# ---------------------------------------------------------------------------
# Output directory (same folder as this script)
# ---------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# BASE ASSUMPTIONS
# Each named with a one-line comment on its basis.
# ---------------------------------------------------------------------------

M_buy = 3.0        # purchase-price multiple of SDE; BizBuySell small-biz ~2.5-3.5x, calibration is a later phase
e = 0.10           # equity injection fraction; SBA change-of-ownership min 10%
r = 0.115          # SBA 7(a) note rate approx prime+2.75 (prime ~8.5% mid-2024)
T = 10             # loan term yrs for a business acquisition (SBA max 10yr for working capital/equipment)
w = 0.50           # buyer-operator market salary as fraction of SDE0; SDE includes owner comp so buyer must pay themselves
g = 0.03           # annual SDE growth; roughly long-run nominal GDP / small-business revenue growth
H = 5              # hold horizon years; typical ETA/search-fund hold
M_exit = M_buy     # exit multiple = entry multiple; no expansion in base case

benchmark = 0.09   # public-equity comparison return; approximate long-run real + inflation equity return

# Failure probabilities from analysis/survival (all-7(a) FY2000-2015 pooled CIF):
#   5yr CIF = 0.083, 10yr CIF = 0.127
# For H not in {5, 10}, use the nearest provided value.
_P_FAIL_BY_H = {5: 0.083, 10: 0.127}


def p_fail_for_horizon(h: int) -> tuple[float, str]:
    """Return (p_fail, note) for a given hold horizon h.

    Uses the empirical all-7(a) charge-off cumulative incidence from
    analysis/survival (FY2000-2015 pooled). For h not in {5, 10}, uses
    the nearest provided value.
    """
    if h in _P_FAIL_BY_H:
        note = f"empirical CIF at {h}yr (analysis/survival)"
    elif h < 5:
        note = f"nearest empirical CIF is 5yr (h={h}<5); using p_fail=0.083"
        h = 5
    elif h > 10:
        note = f"nearest empirical CIF is 10yr (h={h}>10); using p_fail=0.127"
        h = 10
    else:
        # h between 5 and 10 — linear interpolation
        frac = (h - 5) / (10 - 5)
        val = _P_FAIL_BY_H[5] + frac * (_P_FAIL_BY_H[10] - _P_FAIL_BY_H[5])
        return val, f"linearly interpolated between 5yr (0.083) and 10yr (0.127) for h={h}"
    return _P_FAIL_BY_H[h], note


# ---------------------------------------------------------------------------
# CORE MODEL FUNCTIONS
# ---------------------------------------------------------------------------

def annual_debt_service(L: float, r: float, T: int) -> float:
    """Fully amortizing annual payment on a loan of L at rate r over T years."""
    if r == 0:
        return L / T
    return L * r / (1 - (1 + r) ** (-T))


def remaining_balance(L: float, r: float, T: int, A: float, H: int) -> float:
    """Remaining principal balance after H annual payments on loan L rate r term T."""
    return L * (1 + r) ** H - A * ((1 + r) ** H - 1) / r


def compute_fcfe(SDE0: float, w: float, g: float, A: float, H: int) -> list[float]:
    """FCFE_t = SDE_t - w*SDE0 - A  for t = 1..H.

    NOTE: taxes and capex are OMITTED — this is optimistic/ceiling arithmetic.
    """
    return [SDE0 * (1 + g) ** t - w * SDE0 - A for t in range(1, H + 1)]


def npv(fcfe: list[float], net_exit: float, E: float, irr: float) -> float:
    """NPV at rate irr: -E + sum FCFE_t/(1+irr)^t + net_exit/(1+irr)^H."""
    H = len(fcfe)
    pv = -E
    for t, cf in enumerate(fcfe, start=1):
        pv += cf / (1 + irr) ** t
    pv += net_exit / (1 + irr) ** H
    return pv


def solve_irr(fcfe: list[float], net_exit: float, E: float) -> float | None:
    """Solve for survive IRR via brentq. Returns None if no sign change found."""
    def f(i):
        return npv(fcfe, net_exit, E, i)

    lo, hi = -0.99, 5.0
    try:
        f_lo, f_hi = f(lo), f(hi)
    except (ZeroDivisionError, OverflowError):
        return None

    if f_lo * f_hi > 0:
        return None  # no sign change — IRR not found in range

    return brentq(f, lo, hi, xtol=1e-10, rtol=1e-10)


def run_model(
    M_buy: float = M_buy,
    e: float = e,
    r: float = r,
    T: int = T,
    w: float = w,
    g: float = g,
    H: int = H,
    M_exit: float = None,
    benchmark: float = benchmark,
    p_fail: float = None,
) -> dict:
    """Run the full model and return a dict of all results.

    Parameters follow the module-level base assumptions unless overridden.
    M_exit defaults to M_buy (no multiple expansion).
    p_fail defaults to the empirical CIF for H (with nearest-value fallback).
    """
    if M_exit is None:
        M_exit = M_buy
    if p_fail is None:
        p_fail, _ = p_fail_for_horizon(int(round(H)))

    SDE0 = 1.0  # work in SDE units

    # Capital structure
    P = M_buy * SDE0
    E = e * P
    L = P - E
    A = annual_debt_service(L, r, T)

    # Cash flows
    fcfe = compute_fcfe(SDE0, w, g, A, H)

    # Exit
    SDE_H = SDE0 * (1 + g) ** H
    L_rem = remaining_balance(L, r, T, A, H)
    TV = M_exit * SDE_H
    net_exit_equity = TV - L_rem

    # Survive IRR
    survive_irr = solve_irr(fcfe, net_exit_equity, E)

    # MOIC (survive)
    moic_survive = (sum(fcfe) + net_exit_equity) / E

    # Expected returns (failure => total equity loss, recovery = 0).
    # expected_moic = probability-weighted terminal wealth multiple.
    expected_moic = (1 - p_fail) * moic_survive + p_fail * 0.0
    # annualized_expected_moic = annualize the EXPECTED wealth: (E[MOIC])^(1/H)-1.  This is a
    # legitimate convention but, by Jensen's inequality, it does NOT equal the probability-
    # weighted per-path return and OVERSTATES it when p_fail is high (it under-penalizes the
    # -100% failure tail).  [Crosscheck 2026-06-22: critic flagged this; base ~equal, but at
    # p_fail=0.22 it reads 44% vs the honest 27%.]
    annualized_expected_moic = expected_moic ** (1.0 / H) - 1
    # expected_irr = the HONEST headline: probability-weighted per-path return, failure = -100%.
    expected_irr = ((1 - p_fail) * survive_irr + p_fail * (-1.0)) if survive_irr is not None else None

    # Risk premiums
    risk_premium_survive = (survive_irr - benchmark) if survive_irr is not None else None
    risk_premium_expected = (expected_irr - benchmark) if expected_irr is not None else None

    # Breakeven exit multiple: M_exit such that survive_IRR == benchmark
    # Breakeven exit multiple: M_exit such that survive_IRR == benchmark.
    # Equivalently (and more numerically stable): M_exit such that NPV at rate=benchmark == 0.
    # NPV(benchmark, M_exit) = -E + sum FCFE_t/(1+bm)^t + (M*SDE_H - L_rem)/(1+bm)^H
    # This is linear in M_exit, so the root is unique and well-behaved.
    def _npv_at_benchmark_vs_m(m_exit_val):
        SDE_H_inner = SDE0 * (1 + g) ** H
        L_rem_inner = remaining_balance(L, r, T, A, H)
        TV_inner = m_exit_val * SDE_H_inner
        net_exit_inner = TV_inner - L_rem_inner
        return npv(fcfe, net_exit_inner, E, benchmark)

    try:
        be_lo, be_hi = 0.001, 30.0
        f_lo = _npv_at_benchmark_vs_m(be_lo)
        f_hi = _npv_at_benchmark_vs_m(be_hi)
        if f_lo * f_hi > 0:
            breakeven_exit_multiple = None
        else:
            breakeven_exit_multiple = brentq(
                _npv_at_benchmark_vs_m, be_lo, be_hi, xtol=1e-10, rtol=1e-10
            )
    except Exception:
        breakeven_exit_multiple = None

    return {
        # Assumptions
        "M_buy": M_buy,
        "e": e,
        "r": r,
        "T": T,
        "w": w,
        "g": g,
        "H": H,
        "M_exit": M_exit,
        "benchmark": benchmark,
        "p_fail": p_fail,
        # Computed
        "loan_payment_A": round(A, 6),
        "equity_E": round(E, 6),
        "loan_L": round(L, 6),
        "SDE_H": round(SDE_H, 6),
        "net_exit_equity": round(net_exit_equity, 6),
        "survive_irr": round(survive_irr, 6) if survive_irr is not None else None,
        "moic_survive": round(moic_survive, 6),
        "expected_moic": round(expected_moic, 6),
        "expected_irr": round(expected_irr, 6) if expected_irr is not None else None,
        "annualized_expected_moic": round(annualized_expected_moic, 6),
        "risk_premium_survive": round(risk_premium_survive, 6) if risk_premium_survive is not None else None,
        "risk_premium_expected": round(risk_premium_expected, 6),
        "breakeven_exit_multiple": round(breakeven_exit_multiple, 6) if breakeven_exit_multiple is not None else None,
    }


# ---------------------------------------------------------------------------
# OUTPUT WRITERS
# ---------------------------------------------------------------------------

BASE_CASE_COLUMNS = [
    "M_buy", "e", "r", "T", "w", "g", "H", "M_exit", "benchmark", "p_fail",
    "loan_payment_A", "equity_E", "loan_L", "SDE_H", "net_exit_equity",
    "survive_irr", "moic_survive", "expected_moic", "expected_irr", "annualized_expected_moic",
    "risk_premium_survive", "risk_premium_expected", "breakeven_exit_multiple",
]


def write_base_case(results: dict, path: str) -> None:
    with open(path, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=BASE_CASE_COLUMNS)
        writer.writeheader()
        writer.writerow({k: results[k] for k in BASE_CASE_COLUMNS})


SENSITIVITY_COLUMNS = [
    "parameter", "value_label", "value", "survive_irr", "expected_irr", "annualized_expected_moic",
]

# Sensitivity sweeps — (parameter_name, [(label, override_kwargs), ...])
SENSITIVITY_SWEEPS = [
    ("M_buy", [
        ("low",  {"M_buy": 2.0}),
        ("base", {"M_buy": 3.0}),
        ("high", {"M_buy": 4.0}),
    ]),
    ("e", [
        ("low",  {"e": 0.10}),
        ("base", {"e": 0.15}),
        ("high", {"e": 0.30}),
    ]),
    ("r", [
        ("low",  {"r": 0.09}),
        ("base", {"r": 0.115}),
        ("high", {"r": 0.14}),
    ]),
    ("T", [
        ("low",  {"T": 7}),
        ("base", {"T": 10}),
        ("high", {"T": 25}),
    ]),
    ("g", [
        ("low",  {"g": 0.00}),
        ("base", {"g": 0.03}),
        ("high", {"g": 0.06}),
    ]),
    ("H", [
        ("low",  {"H": 3, "p_fail": _P_FAIL_BY_H[5]}),    # nearest = 5yr
        ("base", {"H": 5, "p_fail": _P_FAIL_BY_H[5]}),
        ("high", {"H": 10, "p_fail": _P_FAIL_BY_H[10]}),
    ]),
    ("M_exit", [
        ("low",  {"M_exit": M_buy - 1}),                   # M_buy - 1 = 2.0
        ("base", {"M_exit": M_buy}),                        # M_buy     = 3.0
        ("high", {"M_exit": M_buy + 1}),                    # M_buy + 1 = 4.0
    ]),
    ("w", [
        ("low",  {"w": 0.35}),
        ("base", {"w": 0.50}),
        ("high", {"w": 0.65}),
    ]),
    ("p_fail", [
        ("low",  {"p_fail": 0.03}),    # acquisition-provisional lower bound (thin/censored data)
        ("base", {"p_fail": _P_FAIL_BY_H[5]}),  # all-7(a) empirical at H=5
        ("high", {"p_fail": 0.22}),    # GFC-vintage 10yr CIF (worst historical vintage)
    ]),
]


def write_sensitivity(path: str) -> None:
    rows = []
    for param_name, sweep in SENSITIVITY_SWEEPS:
        for label, overrides in sweep:
            # Value = the override for this param (the varied param's value)
            param_value = overrides.get(param_name, globals().get(param_name))
            res = run_model(**overrides)
            rows.append({
                "parameter": param_name,
                "value_label": label,
                "value": param_value,
                "survive_irr": res["survive_irr"],
                "expected_irr": res["expected_irr"],
                "annualized_expected_moic": res["annualized_expected_moic"],
            })

    with open(path, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=SENSITIVITY_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------

def main():
    base = run_model()

    base_path = os.path.join(HERE, "base_case.csv")
    write_base_case(base, base_path)

    sens_path = os.path.join(HERE, "sensitivity_oneway.csv")
    write_sensitivity(sens_path)

    # Print summary to stdout for quick review
    print("=== Required-Return Model (base case) ===")
    print(f"  survive_irr            = {base['survive_irr']:.4f}")
    print(f"  p_fail (5yr empirical) = {base['p_fail']:.4f}")
    print(f"  expected_irr           = {base['expected_irr']:.4f}")
    print(f"  benchmark              = {base['benchmark']:.4f}")
    print(f"  risk_premium_expected  = {base['risk_premium_expected']:.4f}")
    be = base['breakeven_exit_multiple']
    print(f"  breakeven_exit_mult    = {be:.4f}" if be is not None else "  breakeven_exit_mult    = N/A")
    print(f"  moic_survive           = {base['moic_survive']:.4f}")
    print(f"Outputs: {base_path}")
    print(f"         {sens_path}")


if __name__ == "__main__":
    main()
