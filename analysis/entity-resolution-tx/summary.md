# Summary — TX C4 External-Validity Check: Charge-Off -> Absence from Active Franchise List

## 2x2 Table (name-only match to TX active franchise permit holders)

| Outcome | N loans | N dedup pairs | N in active list | N not in list | P(in active) |
|---------|---------|---------------|------------------|---------------|--------------|
| PIF     | 28,004  | 24,246        | 2,971            | 21,275        | **12.2%**    |
| CHGOFF  | 3,076   | 2,819         | 94               | 2,725         | **3.3%**     |

- **Odds ratio (PIF in active vs CHGOFF in active): 4.05** (no zero cells; no Haldane correction needed)
- **Fisher exact p ~= 0** (machine underflow; effectively p < 10^-300)
- **Coverage rate: 11.3%** (3,065 / 27,065 dedup pairs have a name match in the active list)
- Cohort: TX CORPORATION, approvalfy >= 2010; deduped to distinct (norm_name, status_norm)

## Comparison to FL (Sunbiz A/I status)

| State | Instrument | OR | Fisher p | N matched | Match rate |
|-------|------------|---:|---------:|----------:|----------:|
| FL T1 | Sunbiz (A/I status; explicit inactive) | **8.15** | ~0 | 17,458 | 79.8% |
| TX    | Active franchise only (absence = death OR non-coverage) | **4.05** | ~0 | 3,065 | 11.3% |

TX OR (4.05) is roughly half the FL OR (8.15). This attenuation is expected and directionally
informative: the active-only instrument is noisier, so the association is diluted -- but it
still appears with overwhelming statistical significance.

## Verdict

**DIRECTIONAL CORROBORATION (weaker than FL).** TX CORPORATION borrowers who charged off are
significantly less likely to appear as an active Texas franchise permit holder than PIF
borrowers (12.2% vs 3.3%; OR = 4.05; p << 0.001). This is consistent with the FL finding
(OR 8.15) and corroborates C4 in a second state.

The lower OR relative to FL is **expected**, not disconfirming -- the TX active-only list
has higher noise because absence conflates business death with non-filer status and
name-mismatch. This is weaker corroboration, not independent validation.

---

## Honest Ceiling: What TX Can and Cannot Show

**Active-ONLY list (primary ceiling).** The TX registry contains only currently-active
franchise permit holders. Absence from the list conflates:
- True business death / permit lapse (the signal we want)
- Non-coverage: business never required to file franchise tax (small revenue exemptions,
  federal exemptions, general partnerships outside the CORPORATION pre-filter)
- Name-mismatch between SBA borrname and TX taxpayer name
- Timing: permit may have lapsed after loan resolution for reasons unrelated to the loan

This is fundamentally different from FL's Sunbiz, which has **explicit A/I status** for all
registered entities. A match to Sunbiz tells you whether a business is active or inactive;
a non-match in TX only tells you the business is not currently listed as a franchise filer.

**Franchise filers only (CORPORATION pre-filter).** Restricting to businesstype='CORPORATION'
targets the franchise-filer-matchable universe. INDIVIDUAL and PARTNERSHIP borrowers are
excluded because TX franchise tax generally does not apply to sole proprietors or general
partnerships -- including them would inflate "not in list" for non-coverage reasons.

**Name-only match.** No zip-based T2 tier is available in the TX franchise CSV, so all
matching is at the name level only. This adds more false positives and false negatives than
the FL T1 tier, further attenuating the OR.

**Current status, not as-of-resolution.** The franchise list is as of the data pull.
This introduces measurement error in both directions (PIF businesses may have since closed;
CHGOFF businesses may have been revived).

**Not fully independent.** Both TX and FL use the SBA 7(a) parquet (same data source, same
status_norm coding, same name normalization). A truly independent external validation would
require a different loan-outcome database.

---

## Summary: FL vs TX in the C4 Validation Chain

| Test | Instrument | OR | Verdict |
|------|------------|---:|---------|
| WI pilot (N=9) | Manual Sunbiz scrape | ~9.0 | NOT SIG (underpowered) |
| FL T1 (N=17,458) | Sunbiz A/I status | 8.15 | VALIDATED at scale |
| TX (N=3,065) | Active franchise only | 4.05 | CORROBORATES (attenuated) |

The chain consistently points in the same direction: charged-off SBA borrowers are more
likely to be absent from formal business registries than PIF borrowers. The TX attenuation
is mechanically explained by the weaker instrument (active-only), not by a weaker underlying
relationship.
