# DML Heterogeneous Effects — Summary

## DML ATE of dHPI_3yr on Charge-Off

**Subsample N = 200,000** (stratified subsample of ~787k, seed=42)

| Quantity | Value |
|----------|-------|
| ATE | -0.133941 |
| SE | 0.005090 |
| 95% CI low | -0.143918 |
| 95% CI high | -0.123964 |
| p-value | 0.000000 |

**Benchmark LPM coefficients:**
- `analysis/macro-hpi` M1 (state HPI): coef = -0.149
- `analysis/macro-mechanism` A1 (county HPI, full controls): coef = -0.041

## Heterogeneous Effects (LinearDML subgroup-average inference)

*CATEs reflect the linear CATE model (X @ beta) averaged within each subgroup.*

### By NAICS2 Sector

| Sector | CATE | SE | 95% CI | n |
|--------|------|----|--------|---|
| 11 Agriculture/Forestry/Fishing | -0.308750 | 0.049351 | [-0.405477, -0.212023] | 2,132 |
| 21 Mining/Oil & Gas | -0.265055 | 0.064379 | [-0.391236, -0.138875] | 485 |
| 22 Utilities | 0.046236 | 0.096789 | [-0.143467, 0.235940] | 166 |
| 23 Construction | -0.206321 | 0.018559 | [-0.242696, -0.169947] | 18,998 |
| 31 Manufacturing | -0.119745 | 0.038677 | [-0.195550, -0.043940] | 3,526 |
| 32 Manufacturing | -0.061533 | 0.031716 | [-0.123695, 0.000628] | 4,563 |
| 33 Manufacturing | -0.089694 | 0.022140 | [-0.133088, -0.046301] | 9,309 |
| 42 Wholesale Trade | -0.061786 | 0.020077 | [-0.101136, -0.022436] | 11,911 |
| 44 Retail Trade | -0.117897 | 0.014619 | [-0.146551, -0.089244] | 23,748 |
| 45 Retail Trade | -0.157931 | 0.024359 | [-0.205675, -0.110188] | 9,839 |
| 48 Transportation & Warehousing | -0.135453 | 0.030275 | [-0.194791, -0.076115] | 7,188 |
| 49 Transportation & Warehousing | -0.259287 | 0.089229 | [-0.434173, -0.084401] | 703 |
| 51 Information | -0.106943 | 0.042114 | [-0.189485, -0.024400] | 3,163 |
| 52 Finance & Insurance | -0.170806 | 0.042923 | [-0.254934, -0.086677] | 3,171 |
| 53 Real Estate & Rental/Leasing | -0.254496 | 0.037351 | [-0.327703, -0.181289] | 4,308 |
| 54 Professional/Scientific/Technical | -0.110539 | 0.014540 | [-0.139038, -0.082041] | 20,211 |
| 55 Mgmt of Companies | 0.285463 | 0.130558 | [0.029575, 0.541352] | 56 |
| 56 Admin/Support & Waste Mgmt | -0.180400 | 0.023294 | [-0.226055, -0.134744] | 10,161 |
| 61 Educational Services | -0.139423 | 0.042932 | [-0.223568, -0.055279] | 2,387 |
| 62 Health Care & Social Assistance | -0.076769 | 0.014320 | [-0.104836, -0.048702] | 16,041 |
| 71 Arts/Entertainment/Recreation | -0.102983 | 0.038219 | [-0.177891, -0.028076] | 4,345 |
| 72 Accommodation & Food Services | -0.136564 | 0.014132 | [-0.164261, -0.108866] | 23,955 |
| 81 Other Services | -0.151696 | 0.016123 | [-0.183297, -0.120095] | 19,588 |
| 92 Public Administration | -0.521242 | 0.490764 | [-1.483123, 0.440638] | 46 |

### By Loan-Size Quartile

| Quartile | CATE | SE | 95% CI | n |
|----------|------|----|--------|---|
| loan_size_q=Q1_small | -0.148798 | 0.011785 | [-0.171897, -0.125699] | 52,187 |
| loan_size_q=Q2 | -0.131235 | 0.010595 | [-0.152001, -0.110469] | 51,067 |
| loan_size_q=Q3 | -0.137906 | 0.009398 | [-0.156325, -0.119487] | 46,773 |
| loan_size_q=Q4_large | -0.117481 | 0.008258 | [-0.133666, -0.101296] | 49,973 |

## Most Sensitive Groups

*(Most negative CATE = price declines -> highest additional default rate)*

- **naics2=92:Public Administration**: CATE = -0.521242 (SE=0.490764)
- **naics2=11:Agriculture/Forestry/Fishing**: CATE = -0.308750 (SE=0.049351)
- **naics2=21:Mining/Oil & Gas**: CATE = -0.265055 (SE=0.064379)

## Honest Caveats

1. **Realized shock**: `dHPI_3yr` is post-origination — forward-looking,
   not ex-ante. This is a **conditional association under unconfoundedness**,
   NOT a causal estimate. Unconfoundedness requires no unmeasured factors
   jointly driving defaults and house prices.

2. **Selection**: SBA 7(a) loans are government-guaranteed; borrowers are
   screened. Estimates apply to this selected population.

3. **Resolved-only**: Censored (still-active) loans excluded. If censoring
   correlates with local house prices, estimates may be biased.

4. **Subsample**: 200,000 of ~787k loans. Subsample seed=42;
   random_state=0; cv=1 (no cross-fitting).
   cv=1 is used for byte-determinism on macOS ARM (see module docstring).

5. **Linear CATE model**: Heterogeneity is captured through a linear
   final-stage regression on X (one-hot NAICS2 + loan-size quartile).
   CausalForestDML (nonparametric heterogeneity) is not used due to
   non-determinism in GRF Cython code on macOS ARM.
