# PPP Linkage — SBA 7(a) Borrowers and COVID Liquidity

## Hypothesis

SBA 7(a) borrowers who also received PPP loans will show a lower subsequent charge-off
rate than borrowers who did not, among loans still in the risk set as of March 2020.
PPP grants provided direct liquidity relief; if that liquidity reduced distress, we would
expect lower charge-off rates among PPP recipients.

## Disconfirming — the selection-bias problem (stated up front)

**This association is confounded by selection and is NOT evidence that PPP caused survival.**

PPP-matched 7(a) borrowers show lower subsequent charge-off rates. But the non-recipient
group is systematically different in ways that predict worse outcomes independent of PPP:

- **Ineligible businesses:** Sole proprietors and very small businesses below payroll
  thresholds, businesses in excluded sectors (NAICS 71/72 with >500 employees, etc.).
- **Already-distressed borrowers:** Businesses that had already fallen into delinquency or
  were in workout when PPP applications were being processed were less likely to receive
  PPP loans.
- **Name-match limitations:** DBAs, sole proprietors filing under personal names, and
  businesses operating under different legal names between 7(a) origination and PPP
  application are systematically missed by the name match, introducing non-random
  selection into the unmatched group.

The controlled LPM estimate (adding NAICS sector, vintage year FE, log approval amount,
and term bucket) **narrows** the gap but cannot eliminate unmeasured pre-COVID borrower
health differences. The covariate controls are coarse proxies; credit score, time in
business, and leverage remain omitted.

## Method

### Matching

1. **Name normalization:** 7(a) `borrname` is normalized identically to the PPP parquet
   build: `upper(trim(regexp_replace(regexp_replace(borrname,'[^A-Za-z0-9 ]',' ','g'),'\s+',' ','g')))`.
   State is `upper(trim(borrstate))`; zip5 is `left(regexp_replace(borrzip,'[^0-9]','','g'),5)`.

2. **PPP dedup:** PPP borrowers with multiple draws (PPP1 + PPP2) are deduplicated to one
   row per `(norm_name, state)` for T1 and per `(norm_name, state, zip5)` for T2, keeping
   max `forgiveness_amt` and sum `current_approval_amt` at the borrower level. This ensures
   each borrower counts once regardless of how many draws they received.

3. **Match tiers:**
   - **T1 (name + state):** 7(a) loan's `norm_name` and `state` match any PPP record.
     Higher recall, lower precision (common names may false-match).
   - **T2 (name + state + zip5):** Adds zip5 to the join key. Lower recall (incomplete
     zip data in either dataset), higher precision.

### COVID cohort

- **Inclusion:** 7(a) loans approved in FY 2010-2019 whose terminal date
  (`COALESCE(chargeoff_date, paidinfull_date)`) is NULL or >= 2020-03-01. These loans were
  still in the risk set when COVID struck.
- **Outcome:** `chgoff = 1` if `status_norm = 'CHGOFF'`, else 0.

### Regression (LPM)

```
chgoff ~ ppp_t1 + C(naics2) + log_approval + C(term_bucket) | fy
```

- Estimated via `pyfixest.feols` (OLS linear probability model).
- Vintage year (`fy`) absorbed as fixed effects.
- SEs: CRV1 clustered by `bankname` (lender) when coverage is sufficient; HC1 otherwise.
- Reference: `naics2 = '62'` (Health Care), `term_bucket = '<=84'`.
- Coefficients and SEs rounded to 6 decimal places; t-stats and p-values recomputed
  from rounded values for byte-for-byte determinism.

### Outputs

| File | Contents |
|------|----------|
| `ppp_match_summary.csv` | T1/T2 match rates overall and by approval-cohort group |
| `ppp_covid_outcome.csv` | Raw charge-off rates (PPP-matched vs not) + LPM ppp_t1 coef |
| `model_summary.txt` | Match rate, raw gap, controlled coef, selection-bias statement |
| `summary.md` | Human-readable findings with caveats front-and-center |
| `fit_ppp_linkage.py` | Deterministic script (byte-for-byte reproducible) |
