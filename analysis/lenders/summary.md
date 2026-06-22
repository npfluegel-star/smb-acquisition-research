# National Lender Effects — Summary

## Scale Gradient (charge-off rate by lender size bin)

| Bin | N lenders | N loans | Resolved charge-off rate |
|---|---|---|---|
| <50 | 4,069 | 42,616 | 9.9% |
| 50-499 | 1,258 | 201,151 | 8.8% |
| 500-4999 | 277 | 379,431 | 8.5% |
| 5000+ | 59 | 1,321,651 | 16.6% |

The scale gradient is **non-monotone and disconfirms the simple relationship-lending hypothesis**.
Small lenders (<50 loans) have slightly higher charge-off than mid-size lenders (50-499, 500-4999),
consistent with a modest scale/experience effect in the bottom two-thirds of the distribution.
However, the **5000+ bin inverts sharply** — the 59 largest national lenders (Wells Fargo, Bank of
America, JPMorgan Chase, Bank of Hope, Capital One, Popular Bank) carry a 16.6% resolved
charge-off rate, well above the national canonical 14.4% and far above mid-tier lenders at 8-9%.

This inversion is driven by heterogeneity within the large-lender bin: several national lenders
(Bank of Hope, Capital One, Popular Bank) have 30-38% resolved charge-off rates, plausibly because
they pursued high-volume, fee-driven SBA origination with looser underwriting. The 5000+ bin
average masks enormous within-bin dispersion. At the same time, Huntington, TD Bank, KeyBank, and
Manufacturers & Traders all sit within the same bin with 7-9% resolved rates.

**Takeaway**: No monotone scale benefit. Lender *strategy* (relationship vs. volume/fee) is at
least as important as lender size. The hazard model is needed to disentangle lender identity from
borrower mix, vintage, and geography.

## WI Lender Concentration vs National Pattern

| Metric | Wisconsin | National median (states) |
|---|---|---|
| N lenders | 554 | — |
| Top-5 share | 36.3% | ~44-45% (rough estimate) |
| HHI | 0.0388 | 0.0641 |
| Resolved charge-off rate (FY2000-2015) | 9.3% | ~14.4% (canonical) |

Wisconsin's HHI of **0.039** is well below the national state median of **0.064**, meaning WI
is **less concentrated** than the typical US state — the opposite of the hypothesis. WI's low
charge-off (9.3% resolved rate vs 14.4% national canonical) does not appear to be driven by
high lender concentration; WI has more lenders per dollar of loan volume relative to most states.

The low HHI reflects WI's mix of regional community banks (Associated Bank, Johnson Bank, etc.)
with meaningful market shares spread across 554 lenders, none individually dominant. This is a
fragmented, competitive lending market — not a concentrated one. The relationship-lending
mechanism (if present in WI) must operate through individual bank-borrower relationship depth
rather than market concentration.

States with the highest HHI are small-population territories (FM 0.72, AS 0.43) and geographically
isolated states (AK 0.15, HI 0.15) — their concentration reflects thin markets, not relationship
banking. Their charge-off rates are not notably lower than WI's.

**Takeaway**: WI's low charge-off rate is NOT explained by lender market concentration. WI is
a competitive, fragmented lending market. The sector-mix and genuine geographic effects identified
in analysis/wisconsin/ remain the more plausible explanations.

## Top-30 Lender Spread

**3 lowest 10yr CIF among top-30 lenders:**

| Lender | 10yr CIF | Resolved rate |
|---|---|---|
| Live Oak Banking Company | 2.7% | 3.7% |
| Regions Bank | 4.2% | 4.5% |
| Eastern Bank | 5.4% | 6.0% |

Live Oak is a niche SBA specialist focused on veterinarian practices, pharmacies, and self-storage —
sectors with structurally low default risk and repeat-borrower relationships. Regions and Eastern
Bank are regional banks with conservative underwriting cultures serving relatively stable Sunbelt
and New England markets respectively.

**3 highest 10yr CIF among top-30 lenders:**

| Lender | 10yr CIF | Resolved rate |
|---|---|---|
| Bank of Hope | 29.8% | 33.7% |
| Capital One, National Association | 30.9% | 35.3% |
| Popular Bank | 31.8% | 38.9% |

Bank of Hope (Korean-American community bank), Capital One, and Popular Bank (Puerto Rico-focused)
all pursued high-volume SBA origination strategies in ethnic-minority small business segments —
higher-risk borrower profiles, often restaurant and retail, often undercollateralized. The 11-fold
spread in 10yr CIF (2.7% to 31.8%) within the top 30 lenders dwarfs any scale-gradient signal.

## Strongest Objections

1. **Lender mix confounds borrower mix + vintage + geography (DESCRIPTIVE, not causal).**
   Bank of Hope's high charge-off may reflect its borrower base (Korean-owned restaurants and
   retail in dense urban markets) rather than underwriting quality. Capital One's high rate may
   reflect its 2005-2008 origination surge into the GFC. The hazard model (analysis/hazard-model/)
   is the appropriate adjusted test — these lender-level numbers are raw and confounded.

2. **bankname is the CURRENT assignee, not necessarily the originator.** SBA loan files record
   the current servicer/holder. Loans originated by failed community banks or sold through the
   secondary market may be attributed to acquirers (e.g., FDIC-assisted acquisitions). A high
   charge-off at a surviving institution may reflect absorbed distressed portfolios, not live
   underwriting decisions.

3. **Secondary-market sales muddy attribution.** The SBA guaranteed portion is freely saleable.
   A community bank that originates and sells the guaranteed piece retains only the unguaranteed
   portion's default risk; the FOIA data records the servicing bank, not the economic risk holder.
   Volume metrics for non-bank SBA lenders (Readycap, VelocitySBA, Celtic Bank) are particularly
   affected — these are originate-to-sell platforms where the servicer is not the credit decision-
   maker.

4. **HHI on loan count (not $) is a rough concentration proxy.** A $5M loan and a $50K loan
   each count as one loan. Dollar-weighted HHI would better capture economic market share but
   is not computed here. Directionally, the loan-count HHI is informative for lender breadth
   (number of active lenders) but may miss concentration in large-deal segments.
