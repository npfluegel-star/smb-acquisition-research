# Result — Industry vs vintage, and frequency vs severity

7(a), resolved-only, approval FY2000–2015 (N=800,105; overall charge-off 14.6%).
All figures regenerable via `analyze.py`.

## 1. Vintage dominates industry (~12×)

eta² (share of loan-level charge-off variance explained):

| grouping | eta² |
|---|--:|
| approval year (vintage) | 0.0691 |
| 2-digit NAICS (sector) | 0.0057 |

**Vintage explains ~12× as much loan-level charge-off variance as sector.** (Both are small
in absolute terms — most variation is idiosyncratic, as expected for a binary outcome — but
the *relative* gap is the point.) **Hypothesis confirmed** on this leg.

## 2. The industry ranking is NOT stable across vintages — it's a crisis phenomenon

Spearman of each approval year's sector ranking vs the pooled ranking (median **0.45**):

```
2000:-0.22 2001:-0.19 2002:0.17 2003:0.67 2004:0.84 2005:0.89 2006:0.90
2007:0.92  2008:0.88  2009:0.62 2010:0.40 2011:0.30 2012:0.43 2013:0.18 2014:0.46 2015:0.25
```

The sector ordering is strongly imposed in the **GFC-era vintages (2004–2009, ρ≈0.85–0.92)**
but **weak or even negative in calm years** (2000–2001, 2013, 2015). **Hypothesis partially
disconfirmed:** industry is not a stable risk factor in normal times — it mainly differentiates
sectors when a downturn hits. In calm vintages, knowing the sector tells you little.

The vintage-adjusted sector effects do preserve the *extremes* (Real Estate +2.8pp above its
vintage baseline; Health Care −5.4pp below), but the spread shrinks (~+3pp to −5pp vs the raw
8%→19% band), and is dominated by the high-volume crisis cohorts where the ranking is strong.

## 3. Frequency ≠ severity — the dollar-weighted ranking reshuffles sectors

| sector | count charge-off rate | dollar-weighted loss | median LGD | failed-loan size (CHGOFF/PIF median $) |
|---|--:|--:|--:|--:|
| Retail (45) | 17.4% | **10.2%** | 0.82 | 0.90 |
| Construction (23) | 16.2% | 9.0% | 0.87 | — |
| Real Estate (53) | **18.8%** | **5.6%** | 0.90 | **0.47** |
| Health Care (62) | 8.0% | **4.4%** | 0.77 | 0.75 |

- **Retail is the worst place to lend a dollar:** high default frequency *and* high
  dollar-weighted loss, because its failed loans are nearly as large as its successful ones
  (median size ratio 0.90).
- **Real Estate flips between lenses:** *highest* count default rate (18.8%) but one of the
  *lowest* dollar-weighted losses (5.6%). It is **not** that RE is well-collateralized — median
  loss *given* charge-off is the highest at 0.90. Rather, **the loans that fail are small**:
  median charged-off RE loan is $35K vs $75K for paid-in-full (ratio 0.47, the most extreme
  size gap). Big RE loans perform; small ones fail. Per dollar lent, RE is among the safest.
- **Health Care is safe on every lens** (lowest frequency and lowest dollar-weighted loss).

## Strongest objections
1. **Selection** (unchanged): SBA-guaranteed, underwritten borrowers — not all SMBs.
2. **eta² is descriptive, not causal**, and ignores loan-level covariates (size, term,
   collateral, geography); it bounds how much sector *alone* can matter, not a structural effect.
3. **Vintage-adjustment is additive/no-interaction**; the crisis-concentrated rank stability
   shows the true model has a strong sector×vintage interaction we have not estimated.
4. **Dollar-weighted loss ≠ lender economics**: it ignores the SBA guarantee split, recoveries
   timing, and fees; `grosschargeoffamount` includes accrued interest (a few records exceed
   100% of approval — we use median LGD to be robust, and flag the outliers).
5. **Charge-off ≠ closure** and **use-of-proceeds unseparated** (carried over from the first cut).
