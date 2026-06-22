# Summary: RDD at the $150k SBA 7(a) Guarantee Threshold

> **CROSSCHECK CORRECTION (2026-06-22) — supersedes figures below.** The exact-$150k heap was
> mis-assigned to the treatment side; corrected to `D = x>0` (loans AT $150k get the 85% control
> guarantee) plus a **donut** spec dropping the |x|≤$2,500 heap. Result: the discontinuity FLIPS to
> **positive ~+2pp and stays insignificant (p=0.15–0.22), donut-robust** — the prior "negative, in
> the hypothesized direction" was a boundary-assignment artifact. **No credible threshold effect;
> the RDD is invalid (9.7× heaping; weak first stage).** See the regenerated `rdd_estimates.csv`.

## BUNCHING RESULT FIRST: The RDD is very likely invalid.

The $150,000 approval amount bin [$150k, $155k) contains **38,671 loans** in the primary
cohort — roughly **9.7x** the average of the four adjacent $5k bins:

| Bin         | Count  | Note                          |
|-------------|--------|-------------------------------|
| $140k-$145k | 6,008  | adjacent below                |
| $145k-$150k | 4,263  | just below cutoff             |
| **$150k-$155k** | **38,671** | **MASSIVE HEAP at round number** |
| $155k-$160k | 2,085  | just above cutoff             |
| $160k-$165k | 3,587  | adjacent above                |

A McCrary-style log-density regression finds a log-density discontinuity of **-0.63** at
$150k (se = 0.29, t = -2.2, p = 0.03). The spike in the $150k bin followed by an abrupt
cliff in the $155k bin is the textbook signature of **round-number heaping**: lenders and
borrowers converge on $150,000 as a focal loan size for reasons having nothing to do with
the guarantee rate step.

The core RDD identifying assumption is that the density of units should be smooth through
the cutoff. Here it is emphatically not smooth. **The RDD estimate cannot be given a clean
causal interpretation.**

---

## Guarantee Step: Does g Step 0.85 to 0.75 at $150k?

In the chosen FY window (2001-2008), the data show:

| Side of $150k | Mean guarantee fraction | Theoretical |
|----------------|------------------------|-------------|
| Below ($130k-$149,999) | ~76.2% | 85% |
| Above ($150,001-$170k) | ~69.9% | 75% |
| **Empirical step**     | **~-6.3 pp**          | -10 pp      |

The step exists but is weaker than the 85%/75% regulation implies because lenders
routinely choose guarantee fractions below the SBA maximum. FY1996-2000 show near-zero
step; FY2009-2010 (Recovery Act) show inverted structure (SBA temporarily at 90%).
FY2001-2008 shows the most consistent negative step near $150k.

---

## Discontinuity Estimates (FY2001-2008, resolved loans)

| Bandwidth | N loans | Discontinuity | Std Err | t     | p     | Significant? |
|-----------|---------|---------------|---------|-------|-------|--------------|
| $25,000   | 39,158  | **-1.12 pp**  | 0.81 pp | -1.37 | 0.171 | No           |
| $50,000   | 88,892  | **-1.08 pp**  | 0.56 pp | -1.93 | 0.054 | Marginal     |

- **Sign is negative** (hypothesized direction: charge-off drops above $150k, consistent
  with tighter screening under the lower 75% guarantee).
- **Magnitude is small:** ~1.1 pp against a baseline charge-off rate of ~19.4%.
- **Not significant at p < 0.05** at either bandwidth.

---

## Honest Assessment: Is the RDD Valid?

**No. The RDD is very likely invalid.**

1. **Severe heaping (fatal to clean RDD).** A heap ratio of 9.7x is not a minor density
   irregularity. $150,000 is a focal loan amount chosen by borrowers and lenders independent
   of (and unrelated to) the guarantee threshold. Sorting at this cutoff is dominated by
   round-number focal behavior, not by guarantee-driven incentives.

2. **Two-sided lender sorting.** Lenders may shift amounts just below $150k to get the 85%
   guarantee on safer loans, and push riskier loans above — or the reverse. The direction
   of selection is ambiguous, and any estimate is confounded.

3. **Weak first stage.** The guarantee fraction only drops ~6 pp at the cutoff (not 10 pp).
   Many lenders choose sub-maximum guarantees, weakening the "instrument."

4. **Loan amount is endogenous.** Borrowers and lenders negotiate amount jointly; risk
   characteristics influence where the final amount lands. The RDD does not resolve this.

5. **Charge-off is not lender loss.** The SBA covers the guaranteed fraction. Charge-off
   rates may be similar above and below even if screening intensity differs.

6. **Resolved-only sample ignores censoring.** Loans with long remaining maturities are
   excluded; systematic maturity differences near the threshold could bias results.

7. **Other nearby thresholds ($350k, $500k, $1M, $5M)** with different fee structures or
   guarantee rates may create compound behavioral effects in the $100k-$200k range.

8. **Guarantee-rule changes over time** mean no single year-window cleanly implements the
   85%/75% rule; the chosen FY2001-2008 window is the best available but remains impure.

## Bottom Line

The charge-off discontinuity at $150k is **negative (~1.1 pp), in the hypothesized direction,
and marginally significant at the wider bandwidth (p = 0.054)** — but the McCrary bunching
test reveals **severe round-number heaping (9.7x)** that almost certainly invalidates the
design. The honest headline: **RDD likely invalid due to heaping at the round number;
discontinuity is suggestive at best, not causally interpretable.**

Future directions: sharper guarantee-rule changes at less salient thresholds (e.g., the 2010
fee-structure revision, or the $5M cap change) might support cleaner identification.
