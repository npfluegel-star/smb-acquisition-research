# RDD at the $150,000 SBA 7(a) Guarantee Threshold

> **CROSSCHECK CORRECTION (2026-06-22) — supersedes the figures below.** A critic caught that the
> exact-$150,000 heap (~38k loans) was assigned to the *treatment* side (`x>=0`), but the SBA rule
> gives loans AT $150k the 85% (control) guarantee — treatment is `x>0`. Re-running with the
> corrected boundary (`D = x>0`) AND a **donut** spec that drops the |x|≤$2,500 heap:
> **the discontinuity FLIPS to POSITIVE, ~+2.1pp (h=$25k) / +1.3pp (h=$50k), and stays INSIGNIFICANT
> (p=0.15–0.22); the donut spec agrees (+2.2 / +1.2pp).** So the earlier "negative, in the
> hypothesized direction, suggestive" reading was an **artifact of the boundary mis-assignment** —
> there is **no credible discontinuity** in either direction. The overall conclusion is unchanged
> and cleaner: **the RDD is invalid (9.7× round-number heaping at $150k; weak ~6pp first stage), and
> shows no causal guarantee-threshold effect on charge-off.** Use the regenerated
> `rdd_estimates.csv` (now with `spec` = full/donut2.5k); the body figures below are superseded.

## Research Question

Does the step-down in SBA guarantee rate from 85% to 75% at $150,000 loan size cause a
detectable change in lender screening intensity, as measured by a discontinuity in the
loan charge-off rate?

## Hypothesis (pre-specified)

The lower 75% guarantee above $150k means lenders retain more of the loss risk on loans
above the threshold. Rational lenders facing this increased skin-in-the-game should screen
borrowers more carefully. If this adverse-selection channel operates, the charge-off rate
should **drop discontinuously** as approval amount crosses from just below $150,000 to just
above — a **negative discontinuity** in the running variable at the cutoff.

## Disconfirming Results (specified before running)

**(D1) No statistically significant discontinuity.** If the estimated discontinuity is
near zero and/or not statistically significant at conventional thresholds, the data do not
support the hypothesis that the guarantee step changes lender screening behavior.
Interpretation: lenders may not actually sort loans precisely around this threshold, or
the screening channel is too weak to detect in aggregate resolved-loan data.

**(D2) McCrary bunching invalidates the RDD.** The $150,000 amount is an extremely salient
round number in small-business lending — many lenders and borrowers treat it as a "standard"
loan size. If the density of loans spikes sharply AT the cutoff, the core RDD assumption
(that the running variable is continuously distributed around the threshold in the absence of
manipulation) is violated. Bunching driven by the round-number focal point rather than the
guarantee rule means any estimated discontinuity may be confounded by differential selection.

## Findings

**D2 confirmed — bunching is severe. The RDD is likely invalid.**

The $150,000 bin [$150k, $155k) contains **9.7x** as many loans as the average of the four
adjacent $5k bins ($140k, $145k, $155k, $160k). The log-density McCrary-style discontinuity
at $150k is -0.63 (t = -2.2, p = 0.03), reflecting a massive spike in density just at the
cutoff followed by an abrupt drop. This pattern is consistent with **round-number heaping**:
borrowers and lenders converge on $150,000 as a focal loan size for reasons entirely
unrelated to the guarantee rate step. Because the density of loans is not smooth around the
cutoff, the RDD identifying assumption is violated.

**D1 partially confirmed — discontinuity is negative but not significant at conventional thresholds.**

| Bandwidth | N      | Discontinuity | Std Err | t     | p     |
|-----------|--------|---------------|---------|-------|-------|
| $25,000   | 39,158 | -1.12 pp      | 0.81 pp | -1.37 | 0.171 |
| $50,000   | 88,892 | -1.08 pp      | 0.56 pp | -1.93 | 0.054 |

The sign is negative (consistent with the hypothesis: charge-off drops just above $150k), but
the estimate is not statistically significant at p < 0.05 at either bandwidth. The $50k
bandwidth is marginally significant at p = 0.054. However, given the severe bunching,
the estimate cannot be interpreted causally.

**Honest headline:** *The RDD is very likely invalid at this threshold. $150,000 is a
round-number focal point that attracts massive loan bunching — a nearly 10x heap ratio
relative to adjacent bins. Any estimated charge-off discontinuity is confounded by
selection into the $150k bin.*

## Method

**Running variable:** `x = approval_amt - $150,000`. Treatment `D = 1` if `x >= 0`.

**Outcome:** `chgoff = 1` if `status_norm = 'CHGOFF'`, else 0. Resolved loans only
(`status_norm IN ('PIF','CHGOFF')`).

**FY window:** FY2001-2008. Excludes FY2009-2010 (Recovery Act years; SBA temporarily
raised guarantees to 90%, erasing the threshold step). Pre-2001 data show a weaker or
differently-located guarantee step. In FY2001-2008 the observed guarantee fraction is
~7.6% below $150k and ~7.0% above — a ~6.3 pp step (vs the theoretical 10 pp = 85%-75%),
because lenders often choose guarantee fractions below the SBA maximum.

**STEP 1 — Institutional setup:** Mean guarantee fraction in $10k approval bins, $50k-$300k,
to verify the step location and magnitude.

**STEP 2 — Bunching (McCrary-style):** Loan counts in $5k bins, $100k-$200k. Heap ratio
compared to adjacent bins. Log-density local-linear regression excluding known round-number
bins ($100k, $150k, $200k) to estimate discontinuity in density.

**STEP 3 — RDD:** Weighted OLS of `chgoff ~ 1 + D + x + D*x` within bandwidth h,
triangular kernel weights `w = 1 - |x|/h`. HC1 heteroskedasticity-robust standard errors.
Bandwidths: $25k and $50k.

## Strongest Objections

1. **$150k is a round-number focal point.** The heap ratio of ~9.7x at $150k relative to
   adjacent bins is direct evidence of manipulation of the running variable. This is the
   most fundamental threat to validity — the RDD design cannot be trusted here.

2. **Lender sorting is two-sided.** Lenders may deliberately set loan amounts just below
   $150k to obtain the 85% guarantee, or may push amounts just above $150k for unrelated
   reasons (e.g., borrower needs). Either direction of sorting confounds the discontinuity.

3. **Other guarantee and eligibility thresholds nearby.** The SBA 7(a) program has multiple
   thresholds — $350k, $500k, $1M (PLP limit), $5M (program cap) — each with different
   fee structures, guarantee rates, or processing rules. Spillover effects from neighboring
   thresholds may contaminate the $150k estimate.

4. **Guarantee rule changes over time.** The 85%/75% rule has not been uniformly applied
   throughout the SBA 7(a) program's history (see the FY-by-year guarantee fractions in
   `model_summary.txt`). Year-selection uncertainty introduces ambiguity about the first stage.

5. **Weak first stage.** The observed guarantee step (~6 pp) is smaller than the theoretical
   10 pp because lenders frequently choose below-maximum guarantee fractions. This reduces
   the plausible magnitude of any screening response.

6. **Loan amount is endogenous to borrower risk.** Riskier borrowers may systematically
   receive larger or smaller loans. If lenders adjust the approved amount based on risk,
   the running variable itself is not exogenous.

7. **Charge-off is not the same as expected loss.** The guaranteed portion is covered by
   the SBA; the lender bears losses only on the unguaranteed share. Charge-off rates reflect
   total loss events, not the lender's retained risk exposure.

8. **Resolved-only sample ignores right-censoring.** Loans with long remaining maturities
   may not yet have resolved; excluding censored loans can introduce bias if loan
   characteristics near the $150k boundary correlate with time-to-resolution.

## Outputs

| File | Description |
|------|-------------|
| `fit_rdd.py` | Reproduces all outputs deterministically from `sba_7a.parquet` |
| `guarantee_by_bin.csv` | Mean guarantee fraction in $10k bins, $50k-$300k, all years |
| `density_bins.csv` | Loan counts in $5k bins, $100k-$200k, FY2000-2015 |
| `rdd_estimates.csv` | RDD discontinuity estimates at both bandwidths |
| `model_summary.txt` | Institutional setup, bunching stats, RDD results, caveats |
| `README.md` | This file |
| `summary.md` | Plain-language findings report |

## Reproducibility

Run `analysis/verify_determinism.sh` from repo root (set `SMB_DATA_DIR` and `SMB_PY`).
All outputs are generated deterministically; coef and std_err are rounded before t and p
are derived to suppress floating-point jitter.
