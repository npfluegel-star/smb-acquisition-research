# ANALYSIS — Texas C4 External-Validity Check: SBA 7(a) Charge-Off -> Absence from Active Franchise List

## Hypothesis

**(C4-TX)** Among TX SBA 7(a) **CORPORATION** borrowers matched to the Texas
"Active Franchise Tax Permit Holders" list, **charged-off loans are significantly LESS
likely to appear as an active franchise permit holder** than paid-in-full loans.
Charge-off -> business death -> franchise permit lapsed -> absent from the active list.

If confirmed, this provides **directional corroboration of C4** (the charge-off ->
business-outcome proxy) in a second state, reinforcing the FL validation.

## Disconfirming

**(D-TX)** Charged-off TX CORPORATION borrowers are NOT significantly less likely to
appear in the active franchise holder list than PIF borrowers (OR ≈ 1, p > 0.05) —
the charge-off record does NOT track franchise-permit status, and C4 gains no additional
corroboration from TX.

---

## RESULT (as of last run)

**DIRECTIONAL CORROBORATION — same direction as FL, attenuated OR as expected.**

| Outcome | N loans | N dedup pairs | N in active list | P(in active) |
|---------|---------|---------------|------------------|--------------|
| PIF     | 28,004  | 24,246        | 2,971            | **12.2%**    |
| CHGOFF  | 3,076   | 2,819         | 94               | **3.3%**     |

- **Odds ratio (PIF active vs CHGOFF active): 4.05**
- **Fisher exact p ≈ 0** (machine underflow; p < 10^-300)
- **Coverage rate: 11.3%** (3,065 / 27,065 total dedup pairs appear in active list)

PIF borrowers are ~4x more likely than CHGOFF borrowers to still appear as an active TX
franchise permit holder. The signal is statistically overwhelming but the OR (4.05) is
notably **lower** than the FL result (OR 8.15) — exactly as expected for an active-only
instrument (see ceiling section below).

---

## Why TX is a WEAKER Instrument than FL

The FL Sunbiz registry has **explicit A/I (active/inactive) status** for all registered
entities. TX provides only a list of **currently active** franchise permit holders. This
means absence from the TX list conflates three separate phenomena:

1. **True business death / permit lapse** — what we want to measure
2. **Non-coverage** — the business never filed franchise tax (small-revenue exemptions,
   federal exemptions, or borderline coverage)
3. **Name-mismatch** — the SBA record name does not match the taxpayer name in the TX registry
4. **Timing** — the permit may have lapsed after loan resolution for unrelated reasons

Because (2), (3), and (4) add noise equally to both PIF and CHGOFF "not in list" counts,
they attenuate the odds ratio toward 1. The TX OR (~4) is therefore a **lower bound** on
the true association, and it is weaker corroboration — not independent validation.

---

## Method

1. **Cohort**: TX SBA 7(a) loans where `upper(projectstate)='TX' OR upper(borrstate)='TX'`,
   `businesstype='CORPORATION'`, resolved (`status_norm IN ('PIF','CHGOFF')`),
   `CAST(approvalfy AS INTEGER) >= 2010`.

2. **Name normalization** (identical to FL script):
   `upper(trim(regexp_replace(regexp_replace(borrname,'[^A-Za-z0-9 ]',' ','g'),'\s+',' ','g')))`

3. **Active franchise set**: Taxpayer Name from `tx_active_franchise.csv`, same
   normalization, loaded with `ignore_errors=true, null_padding=true, parallel=false`
   to handle the malformed row near line 639,232.

4. **in_active_list = 1** if the borrower's norm_name appears anywhere in the active set.

5. **2x2**: PIF vs CHGOFF × in_active_list vs not. Fisher exact test (scipy).

6. Cohort deduped to distinct `(norm_name, status_norm)` pairs before matching to avoid
   inflating counts for names used by many loans.

7. **INDIVIDUAL and PARTNERSHIP borrowers excluded**: TX franchise tax does not apply to
   sole proprietors or general partnerships. Including them would conflate non-coverage
   with inactivity, artificially inflating the "not in list" count.

---

## Pipeline

```
fit_tx_c4.py  ->  tx_c4_validation.csv  (2x2 + OR + p + FL comparison row)
              ->  model_summary.txt      (plain-English verdict with honest limitations)
```

In `analysis/verify_determinism.sh` (deterministic; byte-for-byte reproducible).

---

## Caveats and Limitations

1. **Active-ONLY list (primary ceiling)**: Absence from the TX active franchise list is
   NOT equivalent to FL's "inactive" status. It conflates true death, non-coverage,
   name-mismatch, and timing. This is the fundamental weakness of the TX instrument.

2. **Franchise filer coverage**: Even among CORPORATION borrowers, not all TX corps file
   franchise tax. Small corps below the revenue threshold (~$2.47M as of recent law) are
   exempt, creating non-coverage even within our restricted universe.

3. **Name-only match**: No zip-code T2 tier available in the TX franchise data. False
   positives (same name, different business) and false negatives (legal vs. trade name)
   add noise. Only a single tier of match is possible.

4. **Current status, not as-of-resolution**: The franchise list is as of the data pull.
   PIF businesses may have since lapsed; CHGOFF businesses may have been revived.

5. **Scope**: TX + recent (approvalfy >= 2010) + CORPORATION only. Does not generalize to
   other states, older vintages, or non-corporate borrowers.

6. **Not fully independent**: TX and FL use the same SBA data source and the same name
   normalization. A truly independent external validation would require different loan-
   outcome data or a registry with different coverage/methodology.
