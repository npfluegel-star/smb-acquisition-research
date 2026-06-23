# PPP Linkage: Summary and Caveats

> **CROSSCHECK CORRECTION (2026-06-22) — add IMMORTAL-TIME bias on top of selection.** The cohort
> filter (`terminal_date >= 2020-03-01`) does NOT remove a second, structurally worse bias: PPP was
> only open Apr-2020→May-2021, so a 7(a) borrower that **charged off *during* the PPP window could
> not apply** and is forced into the unmatched arm. The critic recomputed from the parquet: **2,640
> unmatched-arm charge-offs (22% of them) fall in the PPP window, inflating the unmatched rate from
> 6.20% to 7.96% — i.e. ~32% of the raw −5.46pp gap is a MECHANICAL artifact** (reverse causation:
> failing→no-PPP, not no-PPP→failing), not the "pre-COVID health selection" the body describes. The
> **sign survives** (≈ −3.7pp residual after removing the immortal-time component), but the magnitude
> is overstated and the result is more mechanically contaminated than "associational" implies. Proper
> fix (follow-up): a **landmark** design — require cohort members to survive past 2021-06-01, then
> compare only post-window charge-offs. Read the body figures with this on top of the selection caveat.

## SELECTION CAVEAT -- READ FIRST

The lower charge-off rate among PPP-matched 7(a) borrowers is NOT evidence that PPP
caused survival. Non-recipients are disproportionately (a) businesses too small or
ineligible for PPP, (b) already-distressed borrowers, and (c) businesses with name/DBA
discrepancies that cause false non-matches. This selection confound is large and partially
observed -- the raw charge-off gap of ~5.5 pp far exceeds any plausible direct liquidity
effect. The controlled estimate narrows the gap but does not credibly eliminate bias.

---

## Match Rates

| Tier | Scope | N 7(a) | N Matched | Match Rate |
|------|-------|---------|-----------|------------|
| T1: name + state | Overall | 1,947,098 | 503,139 | 25.84% |
| T2: name + state + zip5 | Overall | 1,947,098 | 302,817 | 15.55% |
| T1: name + state | 2016-2019 cohort | 178,764 | 98,340 | 55.02% |
| T2: name + state + zip5 | 2016-2019 cohort | 178,764 | 67,052 | 37.50% |

The 2016-2019 cohort has a much higher match rate because those loans were still active
when PPP launched in April 2020 and the businesses were more likely to be operating and
PPP-eligible. Pre-2010 vintage loans had largely resolved before PPP was established.

---

## COVID Cohort Results

Cohort: FY 2010-2019 7(a) loans still in the risk set as of 2020-03-01
(terminal date null or >= 2020-03-01). N = 318,531.

### Raw Charge-Off Rates

| Group | N | Charge-offs | Rate |
|-------|---|-------------|------|
| PPP T1-matched | 168,647 | 4,226 | 2.51% |
| PPP T1-unmatched | 149,884 | 11,937 | 7.96% |
| Raw gap (matched minus unmatched) | | | -5.46 pp |

### Controlled Estimate (LPM)

Formula: chgoff ~ ppp_t1 + C(naics2) + log_approval + C(term_bucket) | fy
SE type: CRV1 clustered by bankname (lender).

| Coefficient | Estimate | SE | t | p |
|-------------|----------|----|---|---|
| ppp_t1 | -0.066574 | 0.005122 | -12.998 | <0.001 |

After controlling for sector (NAICS2), approval vintage (fy FE), log loan size, and term
bucket, the ppp_t1 coefficient is -0.0666 pp (SE=0.0051, p<0.001).

---

---

## LANDMARK (immortal-time-corrected)

**Cohort definition:** FY 2010–2019 7(a) loans where `terminal_date` IS NULL or >= 2021-06-01,
i.e. the borrower must have survived past the end of the PPP window (Apr-2020 → May-2021).
This removes the mechanical immortal-time bias identified in the CROSSCHECK CORRECTION above:
borrowers who charged off *during* the PPP window could not apply for PPP and were forced
into the unmatched arm, inflating the unmatched charge-off rate. N = 272,709.

### Raw Charge-Off Rates (Landmark)

| Group | N | Charge-offs | Rate |
|-------|---|-------------|------|
| PPP T1-matched | — | — | 2.77% |
| PPP T1-unmatched | — | — | 7.03% |
| Raw gap (matched minus unmatched) | | | -4.27 pp |

**Comparison:** The biased COVID cohort showed a raw gap of -5.46 pp; the landmark gap is
-4.27 pp — approximately 1.2 pp smaller, consistent with the crosscheck estimate of ~1.8 pp
immortal-time inflation. The sign survives: PPP-matched borrowers still show lower charge-off
rates even after the mechanical bias is removed.

### Controlled Estimate (Landmark LPM)

Formula: `chgoff ~ ppp_t1 + C(naics2) + log_approval + C(term_bucket) | fy`
SE type: CRV1 clustered by bankname (lender).

| Coefficient | Estimate | SE | t | p |
|-------------|----------|----|---|---|
| ppp_t1 | -0.053581 | 0.004499 | -11.91 | <0.001 |

The landmark controlled estimate (-0.054 pp) is smaller in magnitude than the COVID cohort
estimate (-0.067 pp), consistent with the immortal-time correction reducing the apparent gap.

**THIS ASSOCIATION IS STILL SELECTION-CONFOUNDED — NOT CAUSAL.** Landmark borrowers (those
surviving past June 2021) are mechanically healthier than the full COVID cohort; this further
concentrates healthier businesses in both arms but especially among PPP non-recipients.
The landmark design removes immortal-time bias but does NOT eliminate (D1) selection on
pre-COVID health, (D2) name-matching errors, or (D3) incomplete covariate controls.
The landmark estimate is a cleaner *descriptive* association, not a causal effect.

---

## Objections and Limitations

### 1. Selection bias is the dominant concern (not a minor caveat)

The selection mechanism is not random: healthier businesses with better bank access and
cleaner paperwork were more likely to both have SBA 7(a) loans and successfully apply
for PPP. The controlled variables (NAICS, vintage, loan size, term) are too coarse to
account for this pre-COVID health differential. The true causal effect of PPP on survival
is unknown from this analysis.

### 2. Name-only matching: false positives and false negatives

False positives: common business names in the same state may match different legal
entities. T1 (name+state) has higher false-positive risk than T2 (name+state+zip5).
False negatives: sole proprietors often filed PPP under personal names different from
their 7(a) business name; DBA names differ from legal entity names. These mismatches
concentrate in the non-matched group, biasing it toward harder-to-document businesses.

### 3. PPP second-draw dedup

PPP borrowers receiving both PPP1 (April 2020) and PPP2 (January 2021) appear twice in
the raw PPP data. This analysis deduplicates to one row per (norm_name, state) for T1
and per (norm_name, state, zip5) for T2, so each borrower counts once.

### 4. Charge-off != business closure

A 7(a) charge-off means the SBA took a loss on its guarantee, not necessarily that the
business closed. The outcome is lender-loss risk, not business survival per se.

### 5. Post-2020 partial censoring (as-of 2026-03-31)

FY 2019 loans may still be within their original term. Charge-off rates for recent cohorts
are biased downward. This affects both groups but may differ by term structure.

### 6. Linear probability model, not logit

LPM coefficients are percentage-point differences in charge-off probability. Adequate
approximation at ~5% base rate, but can predict outside [0,1] in extremes.

---

## Summary Judgment

The PPP-7(a) association is large and statistically significant, but the causal
interpretation is untenable without a quasi-experimental design. This analysis documents
the association and its likely confounders. It does NOT support the claim that PPP caused
lower charge-off rates among SBA 7(a) borrowers.
