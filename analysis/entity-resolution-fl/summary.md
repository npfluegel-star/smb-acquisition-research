# Summary — FL C4 Validation: Charge-Off -> Business Inactivity

## 2x2 Table (Tier 1: name-only match, N=17,458 matched)

| Outcome | N total | N matched | N inactive | N active | P(inactive) |
|---------|---------|-----------|------------|----------|-------------|
| CHGOFF  | 2,765   | 2,318     | 1,861      | 457      | **80.3%**   |
| PIF     | 19,122  | 15,140    | 5,040      | 10,100   | **33.3%**   |

- **Odds ratio (CHGOFF -> inactive): 8.15** (Haldane-corrected)
- **Fisher exact p ~= 0** (machine underflow; effectively p < 10^-300)
- **Match rate: 79.8%** (17,458 / 21,887 unique FL borrower-name x outcome pairs)
- **N total FL resolved**: 21,887 unique pairs (approvalfy >= 2010)

### Tier 2 (name + zip5 match, higher-confidence)

| Outcome | N matched | N inactive | P(inactive) |
|---------|-----------|------------|-------------|
| CHGOFF  | 1,342     | 1,119      | **83.4%**   |
| PIF     | 8,916     | 3,090      | **34.7%**   |

- OR: 9.44, p ~= 0, match rate: 46.9%

## Verdict

**C4 VALIDATED at scale.** The FL data (N=17,458 matched) confirm with overwhelming
statistical power that SBA 7(a) charge-off is strongly associated with entity inactivity
in the Florida Sunbiz corporate registry. The OR (~8-9) is directionally consistent with
the WI pilot (OR~9) but now established at >1,900x the matched sample size with p ~= 0.

The loan-outcome->business-outcome proxy (C4) is **validated** for the formally-registered
(corp/LLC) subset of FL SBA borrowers.

## vs. WI Pilot

| | N matched | OR | Fisher p | Significant? |
|--|-----------|----|---------:|:-------------|
| WI pilot (scrape) | 9 | ~9.0 | 0.43 | NO -- underpowered |
| FL T1 (name match) | 17,458 | 8.15 | ~0 | YES |
| FL T2 (name+zip)   | 10,258 | 9.44 | ~0 | YES |

## Honest Ceiling: What This Can and Cannot Show

**Coverage ceiling.** Sunbiz covers corporations and LLCs -- not sole proprietors, DBAs,
or informally organized businesses, which are common among small SBA borrowers. The ~20%
unmatched at T1 are predominantly in this category. The validation speaks only to the
formally-registered subset.

**Status meaning.** "Inactive/Administratively Dissolved" in Sunbiz often means failure
to file an annual report, not literal closure. The direction of association is correct and
large (80% vs 33%), but the status is a noisy proxy for actual business failure.

**Name-only match.** False positives (same name, different business) and false negatives
(legal name differs from SBA record) add noise in both directions. T2 (name+zip5) is more
precise and shows an even larger OR (9.44), suggesting false positives in T1 attenuate the
true association.

**Current vs. resolution-date status.** Registry status is current (as of data pull), not
as of loan resolution. This introduces measurement error in both directions.

**Selection.** Results apply to: FL + recent (approvalfy >= 2010) + corp/LLC + name-matched.
The true C4 relationship for all SBA borrowers (including sole props, older vintages,
other states) may differ.
