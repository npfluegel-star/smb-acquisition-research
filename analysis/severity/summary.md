# Severity Decomposition — Summary and Reconciliation

## Reconciliation with Prior Gross Figures

The prior analysis (`analysis/vintage-vs-industry/severity_by_sector.csv`) reported gross
dollar-weighted charge-off rates (sum of charge-off dollars / sum of approval dollars) for the
same FY2000-2015 resolved set. Values here match those within rounding:

| Sector | naics2 | Prior gross | This gross | Lender-borne | Taxpayer-borne | Mean g |
|---|---|---|---|---|---|---|
| Retail Trade (SIC 45) | 45 | 10.24% | 10.24% | 3.11% | 7.14% | 0.639 |
| Retail Trade (SIC 44) | 44 | 7.49% | 7.49% | 2.19% | 5.30% | 0.655 |
| Real Estate & Rental | 53 | 5.59% | 5.59% | 1.92% | 3.67% | 0.625 |
| Health Care & Social | 62 | 4.40% | 4.40% | 1.22% | 3.18% | 0.659 |
| Accommodation & Food | 72 | 7.63% | 7.63% | 2.02% | 5.61% | 0.687 |
| Construction | 23 | 9.04% | 9.04% | 3.16% | 5.88% | 0.585 |

The gross figures are unchanged — the decomposition simply splits the numerator.

## What Changes (and What Does Not)

**What changes:** The absolute lender exposure is much smaller than the gross figure suggests.
For Retail 45 (the highest-severity sector), the lender's effective charge-off rate on its
approved portfolio is only 3.11% — not 10.24%. The SBA absorbs about 7.14 pp of the 10.24 pp
gross charge-off dollar rate through its guarantee. For Health Care (lowest), the lender bears
only 1.22% vs 4.40% gross. The SBA guarantee is an effective subsidy: lenders are exposed to
roughly 30% of the gross dollar charge-off in most sectors.

**What does NOT change:** The sector ranking by lender-borne severity is essentially identical
to the gross ranking. Construction and Retail lead; Health Care and Agriculture remain lowest.
The guarantee fraction g is nearly uniform across 2-digit NAICS (range approximately 0.58-0.70),
so multiplying by (1-g) compresses all sectors by roughly the same factor and does not re-order
them materially.

## The Era Story: Recovery Act Bump

The mean guarantee fraction by cohort reveals a clear policy shift:

- Pre-2003 (mean g approximately 0.70, median 0.75): SBA standard 75% cap before the fee-relief era.
- 2003-2008 (mean g approximately 0.59-0.65, median 0.50): SBA Express and other reduced-guarantee
  programs became more prominent, pulling the average down.
- 2009-2010 (mean g approximately 0.70-0.71, median 0.75): Recovery Act temporarily raised guarantees
  to 90% on many loans and eliminated fees. Mean g rebounded to the 2000-2002 level.
- 2011-2015 (mean g approximately 0.63-0.67, median 0.50-0.75): Partial reversion as temporary
  Recovery Act provisions expired.

This vintage effect means the 2009-2010 charge-off cohorts — which have elevated gross severity
due to the recession — are also the cohorts where lenders bore the smallest share of losses. The
taxpayer absorbed the worst of the GFC vintage through both higher guarantee percentages AND
higher charge-off incidence.

## Strongest Objections to This Analysis

1. **Approximation — guarantee fraction applied to charged-off balance, not outstanding balance
   at charge-off.** The SBA guarantee covers a percentage of the outstanding loan balance when
   the lender submits a claim, not the original approved amount. Using g = sba_guar_amt /
   approval_amt as a proxy overstates or understates the actual SBA payment depending on how
   much of the loan was paid down before charge-off. For a 10-year term loan charged off at
   month 24, the outstanding balance may be close to the approved amount; for one charged off
   at month 84, the paydown is substantial. This analysis has no loan-level balance-at-charge-
   off data and must treat the guarantee fraction as constant over the loan life.

2. **No recovery data — severity figures overstate realized loss.** The chargeoff_amt is the
   gross balance written off, before any recovery from collateral liquidation, guarantee
   payments from the SBA, or workout settlements. True lender realized loss (net of SBA
   payment) is substantially lower than the lender-borne figures computed here; true SBA
   realized loss (net of recovery from collateral sale) is also lower than the taxpayer-borne
   figures. All severity figures here are gross charge-off decomposed — not net realized loss
   decomposed.

3. **The buyer's equity loss is entirely unobserved in SBA data — these are lender/taxpayer
   economics, not buyer economics.** For acquisition-financed loans (the primary focus of this
   project), the borrower/buyer puts equity into the deal (typically 10-20% of purchase price
   under SBA rules). When the business fails and the loan charges off, the buyer's equity is
   lost first. A buyer who invested $100k equity into a $500k acquisition absorbs $100k before
   the lender and SBA bear any dollar of loss. This equity loss is the primary buyer economic
   risk of SMB acquisition, but it is structurally unobservable in SBA FOIA data — the data
   tracks the loan, not the equity. Any severity figure derived from SBA data (gross,
   lender-borne, or taxpayer-borne) measures credit economics for the lending parties, not the
   full economic risk to the acquirer.
