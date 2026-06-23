# ANALYSIS — Florida Large-N C4 Validation: SBA 7(a) Charge-Off -> Business Inactivity

## Hypothesis

**(C4-FL)** Among FL SBA 7(a) borrowers matched to the Florida Sunbiz corporate registry,
**charged-off loans are significantly MORE likely to map to an INACTIVE entity** than
paid-in-full loans. Validates the loan-outcome->business-outcome proxy (C4) at scale,
which the WI pilot (N=9 matched, p=0.43) was too underpowered to establish.

## Disconfirming

**(D-FL)** Charged-off FL borrowers are NOT significantly more likely to map to an
inactive entity than PIF borrowers (OR ≈ 1, p > 0.05) — the loan record does NOT track
the business outcome, and C4 remains unvalidated even at scale.

---

## RESULT (as of last run)

**C4 VALIDATED at scale.**

| Outcome | N matched | N inactive | P(inactive) |
|---------|-----------|------------|-------------|
| CHGOFF  | 2,318     | 1,861      | 80.3%       |
| PIF     | 15,140    | 5,040      | 33.3%       |

- **Odds ratio: 8.15**  (Haldane-corrected)
- **Fisher exact p ≈ 0** (machine epsilon; N=17,458 matched at T1)
- **Match rate: 79.8%** (name-only, T1)
- **T2 (name+zip5): OR=9.44, p≈0** (match rate 46.9%)

The WI pilot had OR≈9 but p=0.43 at N=9. FL at scale (N=17,458 matched) confirms the
same directional signal with overwhelming statistical power: charge-off is a strong proxy
for business inactivity among the formally registered (corp/LLC) subset of FL SBA borrowers.

---

## Method

1. **Cohort**: FL SBA 7(a) loans where `upper(projectstate)='FL' OR upper(borrstate)='FL'`,
   resolved (`status_norm IN ('PIF','CHGOFF')`), `approvalfy >= 2010` (recent enough that
   current Sunbiz status is informative).

2. **Name normalization** (identical to `fl_entities.norm_name`):
   `upper(trim(regexp_replace(regexp_replace(borrname,'[^A-Za-z0-9 ]',' ','g'),'\s+',' ','g')))`

3. **Entity lookup** deduped to one row per `norm_name` (T1) or `norm_name + zip5` (T2):
   `any_active = max(status='A')` — a name is ACTIVE if ANY matching FL entity is active,
   INACTIVE if all matches are inactive.

4. **2x2**: CHGOFF vs PIF × inactive vs active (matched only). Fisher exact test (scipy).

5. Cohort deduped to distinct (norm\_name, status\_norm) pairs before matching to avoid
   inflating counts for names used by many loans.

---

## Pipeline

```
fit_fl_c4.py  ->  fl_c4_validation.csv  (2x2 + OR + p)
              ->  model_summary.txt      (plain-English verdict)
```

In `analysis/verify_determinism.sh` (deterministic; byte-for-byte reproducible).

---

## Caveats and Limitations

1. **Coverage ceiling**: Sunbiz covers corporations and LLCs — not sole proprietors, DBAs,
   partnerships, or informally organized businesses. The validated subset skews toward formal
   entities. Many SBA borrowers are not in Sunbiz at all.

2. **Status meaning**: "Inactive" / "Administratively Dissolved" in Sunbiz often means
   **failure to file an annual report**, not literal business closure. The direction of the
   association is correct (charged-off borrowers tend to be dissolved), but the status is
   a noisy proxy.

3. **Name-only match (T1) false positives/negatives**: Common names can match unrelated
   businesses; legal names may differ from trade names used in the SBA record. T2 (name+zip)
   trades off recall for precision (match rate drops from 79.8% to 46.9% but OR increases).

4. **Current vs. as-of-resolution status**: Registry status is as of the data pull (current),
   not as of the loan resolution date. PIF borrowers may have closed subsequently; CHGOFF
   borrowers may have been revived under new ownership.

5. **Selection bias**: Results apply only to FL + recent (>=2010) + matched (corp/LLC) loans.
   The unmatched majority (sole props, DBAs, name mismatches) could have a different
   inactive rate in either direction.

6. **Multiple-entity resolution**: A borrower name matching multiple FL entities is resolved
   as `any_active=1` if ANY entity is active — biasing toward active, applied uniformly
   across CHGOFF and PIF, so the OR is conservative (the true OR may be higher).

7. **WI pilot comparison**: WI used a manual web scrape of 9 matched entities (small,
   possibly non-representative); FL uses bulk automated name matching of ~17k entities —
   stronger methodology but different registry and approach.
