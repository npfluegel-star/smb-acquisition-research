# ARRA DiD Analysis: Effect of Higher SBA Guarantee on Charge-Off

## Hypothesis

The 2009 American Recovery and Reinvestment Act (ARRA) temporarily raised the SBA 7(a)
guarantee from ~75% to 90% for **standard 7(a) loans** (General and Preferred Lenders
Program) in FY2009-2010, while **SBA Express** remained flat at 50% throughout.

**Moral-hazard prediction (H1):** Higher guarantee reduces lender skin-in-the-game,
weakening underwriting. Treated:post DiD coefficient should be **positive** (higher
charge-off in standard 7a relative to Express, 2009-10 vs 2006-08).

## Disconfirming Evidence (stated before running)

- **D1:** DiD coefficient ~0 or negative => moral hazard not supported. The guarantee
  increase did not worsen relative loan quality, or was offset by ARRA-era selection
  into better-quality borrowers (fee waiver removing a cost barrier for near-prime firms).

- **D2:** Pre-period event-study coefficients (2006-2007) are statistically non-zero
  => parallel-trends assumption fails, and causal interpretation is invalidated regardless
  of the sign of the post-period coefficient.

- **D3:** First-stage coefficient on guarantee_fraction is small or insignificant
  => the ARRA did not differentially raise the guarantee for treated loans, so there
  is no instrument to evaluate.

## Design

- **Treated:** `7a General` + `Preferred Lenders Program` (standard 7a)
- **Control:** `SBA Express Program` (50% guarantee flat)
- **Window:** FY2006-2012. **Post:** FY2009-2010. **Base year (omitted):** 2008.
- **Cohort filter:** RESOLVED + VALID_NAICS2 (see `analysis/_lib/cohort.py`)
- **Model:** LPM (pyfixest), CRV1 SEs clustered by lender. Vintage FE absorbed.

## Outputs

| File | Contents |
|------|----------|
| `did_estimate.csv` | 2x2 means, DiD regression coef, first-stage coef |
| `event_study.csv` | Year-by-year treated-vs-control coef (2006-2012, base=2008) |
| `model_summary.txt` | Plain-text results + causal verdict + honest caveats |
| `README.md` | This file |
| `summary.md` | Extended narrative summary |

## Limitations

Treatment bundles guarantee increase + ARRA fee waiver + composition shift.
Recession demand shock is differenced out only under parallel trends.
Express borrowers differ in levels from standard-7a (valid DiD requires parallel
trends, not equal levels). Analysis is resolved-only.
