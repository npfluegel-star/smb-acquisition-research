# Result — SBA 7(a) charge-off rates by NAICS

Snapshot `asof-260331`; primary cut = 7(a), resolved-only, approval **FY2000–2015**
(815,101 resolved loans; 117,659 charge-offs). All figures regenerable via
`analyze_chargeoff.py`.

## Headline

**Overall resolved charge-off rate: 14.4%.** The hypothesis is **partially confirmed and
partially disconfirmed**, with one clearly counterintuitive result — and a second effect
(loan vintage) that turns out to dominate industry.

### Industry matters, but ~2.3×, not order-of-magnitude
Across 2-digit sectors with meaningful n, charge-off rates span roughly **8% → 19%**:

| extreme | sector | rate | n_resolved |
|---|---|--:|--:|
| highest | Real Estate & Rental/Leasing (53) | 18.8% | 16,982 |
|  | Retail Trade (45) | 17.4% | 39,405 |
|  | Wholesale Trade (42) | 17.0% | 47,482 |
|  | Retail Trade (44) | 16.7% | 96,125 |
|  | Construction (23) | 16.2% | 76,351 |
| lowest | Manufacturing (33) | 11.4% | 36,554 |
|  | Health Care & Social Assistance (62) | 8.0% | 64,813 |
|  | Agriculture (11) | 7.6% | 8,538 |

(Public Administration 92 shows 20.5% but n=146 — too thin to weight.)

### The counterintuitive part: restaurants are NOT the death trap
**Accommodation & Food Services (72) charges off at 15.0% — dead average**, despite n=95,659.
The folk belief that food service is the riskiest small-business bet is **not** borne out in
SBA loan performance. The genuine high-loss pockets are **finance/real-estate
intermediaries**, visible at 4-digit:

| NAICS4 | description | rate | n |
|---|---|--:|--:|
| 5223 | Activities Related to Credit Intermediation (loan/mortgage brokers) | 39.1% | 1,970 |
| 5312 | Offices of Real Estate Agents & Brokers | 29.1% | 4,245 |
| 5313 | Other Activities Related to Real Estate | 25.5% | 4,060 |
| 4521 | Department Stores | 25.7% | 439 |

Safest 4-digit pockets: **Offices of Dentists (6212) 4.4%** (n=12,864), Funeral Homes (8122)
5.1%, Dairy (1121) 4.4%. Health-care provider offices are strikingly durable.

### The effect that dominates industry: loan vintage
From `cohort_sensitivity.csv`, resolved charge-off rate by approval FY:

```
FY1994  1.0%   FY2004 13.1%   FY2007 31.6% (GFC peak)   FY2012  5.5%
FY2000  5.2%   FY2005 19.0%   FY2008 26.1%              FY2015  6.9%
```

The vintage spread (~1% → ~32%) is **~10× larger than the cross-industry spread** (~2.3×).
When you got the loan mattered far more than what industry it was in. The high-charge-off
4-digit sectors above (mortgage/real-estate brokers) are also the ones most concentrated in
the 2005–2007 boom, so part of the industry signal is confounded with vintage — a clean
industry estimate would need vintage controls (logged as an open question).

## Why recent years can't be read directly
`pct_still_current` rises from ~0% (pre-2010) to **35% / 55% / 69% / 81% / 91% / 98%** for
FY2020–2025. Recent cohorts' low apparent charge-off rates are pure right-censoring, not low
risk. This is why the primary cut stops at FY2015.

## Strongest objections (a finding without these is not done)
1. **Selection.** This is SBA-*guaranteed* borrowers who cleared lender + SBA underwriting —
   not all SMBs. Charge-off here ≠ general small-business failure rate.
2. **Charge-off ≠ closure.** It is a lender/SBA accounting event; a business can survive a
   charged-off loan, or close while paying its loan in full (e.g. owner retires, sells RE).
3. **Use of proceeds not separated.** Acquisition vs startup vs working-capital loans are
   mixed (`businessage` only exists from FY2018); we cannot yet isolate *acquisition* risk.
4. **Vintage confound.** Industry differences are partly GFC-vintage composition; not yet
   controlled.
5. **Censoring within the window.** Even FY2010–2015 has a few % still `CURR`; sectors with
   longer-term (real-estate-secured) loans resolve more slowly and may be slightly understated.
