# Result — SBA 7(a) geographic charge-off base rates (FY2000–2015)

Risk set = PIF + CHGOFF + CENSORED, FY2000–2015, valid projectstate, n_atrisk = 874,275.
Regenerable via `analyze_geography.py`. See `README.md` for method.

## 1. Wisconsin (WI) vs the national rate

WI sits **materially below** the national average on every measure:

| measure | WI | national avg (all 59 state/territory codes) |
|---|--:|--:|
| n_atrisk | 21,422 | — |
| resolved-only rate | **9.3%** | ~13.5% (est.) |
| CIF 5yr | **4.3%** | ~8.6% (est.) |
| CIF 10yr | **8.1%** | ~12.6% (est.) |

The national estimates above are population-weighted composites; the individual-level
national CIF (from `analysis/survival/km_competing_risks.py`) is 12.7% at 10yr for
FY2000–2015. WI's 8.1% 10yr CIF is roughly **36% below** that benchmark.

## 2. Wisconsin vs its Midwest peers

Midwestern states in the risk set (IL, IN, IA, MI, MN, MO, OH, WI):

| state | n_atrisk | resolved_only_rate | cif_10yr |
|---|--:|--:|--:|
| WI | 21,422 | 9.3% | **8.1%** |
| MN | 23,172 | 9.8% | 8.6% |
| IA | 7,897 | 10.5% | 8.9% |
| OH | 37,411 | 11.8% | 10.3% |
| IN | 16,430 | 12.5% | 10.9% |
| MO | 16,698 | 13.2% | 11.4% |
| MI | 26,524 | 15.4% | 13.3% |
| IL | 29,089 | 18.5% | 16.3% |

WI has the **lowest** 10yr charge-off CIF in the Midwest peer group, followed closely by
Minnesota. Illinois is an outlier high (Chicago MSA drag + GFC exposure). This ordering is
consistent with prior resolved-only analysis and survives the censoring correction.

## 3. National high/low states

Top 5 by 10yr CIF (non-thin): FL 20.8%, NV 19.2%, DC 18.2%, GA 17.0%, IL 16.3%.
Bottom 5 by 10yr CIF (non-thin): VT 5.4%, GU 5.3%, WY 5.2%, MT 4.8%, ND 3.7%.

The high-charge-off states are concentrated in Sun Belt metros heavily hit by the GFC
(FL, NV, GA), which is consistent with the vintage-effect finding in Phase 1. GFC-era
vintage composition, not just geography per se, drives much of the state-level variance.

## 4. Metro-vs-nonmetro proxy (PROVISIONAL — coarse state-level proxy only)

**NOTE: This is a phase-2 approximation using hardcoded state-level urbanization groups.
A Phase-5 CBSA/Census join is needed for loan-level metro classification.**

Proxy definition: "low-urbanization" = {WY, MT, ND, SD, VT, AK, ME, WV, MS, AR} (states with
high rural population share per U.S. Census Bureau). All other states = "high-urbanization."

| group | n_atrisk | n_chgoff | resolved_only_rate | cif_10yr |
|---|--:|--:|--:|--:|
| low-urbanization (rural proxy) | 39,032 | 3,141 | 8.6% | **7.2%** |
| high-urbanization (metro proxy) | 835,243 | 114,511 | 14.7% | **12.9%** |

**Disconfirming finding:** The rural-proxy group has *lower* charge-off rates, the opposite
of the hypothesis. This is likely a composition artifact: the rural-proxy states skew toward
Agriculture (NAICS 11) and Construction (23), which have below-average charge-off CIF in
this data. Additionally, FL, NV, GA, and IL (high-GFC-impact metros) dominate the
high-urbanization group and inflate its rate. The state-level proxy is too coarse to
distinguish the urbanization effect from the NAICS/vintage composition effect.

## Strongest objections

1. **Selection: SBA borrowers only.** SBA 7(a) borrowers are a selected subset of small
   business borrowers — they are firms that applied and were approved under SBA underwriting
   standards. The national or WI charge-off rates here do not generalize to all SMB acquisitions;
   a buyer financing via conventional bank debt, seller notes, or cash operates under different
   credit standards.

2. **projectstate = project location, not buyer address.** The parquet column `projectstate`
   is the geographic location of the project/business, not the acquirer's home state. For an
   out-of-state buyer acquiring a WI business, WI still appears in the data — which is actually
   the right benchmark for operational risk, but may not match how a buyer thinks about
   "my home market."

3. **Metro proxy crudeness.** The rural/urban split uses ten state codes as a proxy. Many
   "high-urbanization" states contain large rural areas, and some "low-urbanization" states
   have significant metros (e.g., WV has Charleston; MS has Jackson). The CBSA/Census-tract
   join (Phase 5) is the correct fix. Until then, treat the metro_vs_nonmetro.csv as
   directional only.

4. **GFC vintage confounding.** A large fraction of the charge-off variation across states
   is driven by GFC-vintage concentration (FY2005–2009 loans, 21.6% 10yr CIF nationally).
   States with more GFC-era loan origination volume will appear worse even if their
   underlying credit quality is equal. Restricting to non-GFC vintages (FY2000–2004,
   FY2010–2015) would provide a cleaner geographic signal but reduces sample sizes.

5. **Right-censoring within FY2011–2015.** Loans approved FY2011–2015 are 9–15 years old
   at data as-of date; most are resolved but some 15-year-term loans may still be current.
   The 10yr CIF metric is largely unaffected (most 10yr outcomes are settled), but the
   "final" CIF for FY2011–2015 cohorts understates lifetime charge-off for long-term loans.
   For the state comparison this is symmetric across states (affects all equally), so the
   relative ordering is robust even if the absolute rates are slightly understated.
