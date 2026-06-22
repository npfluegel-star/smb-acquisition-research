# ANALYSIS (Phase 4) — National Lender Effects on SBA 7(a) Charge-Off

Run: `$SMB_PY analysis/lenders/analyze_lenders.py` (reads `$SMB_DATA_DIR/parquet/sba_7a.parquet`).
Deterministic CSV outputs reproduce byte-for-byte. All outputs regenerated from parquet on each run.

## Hypothesis (before running)

Larger/more-experienced lenders (higher total loan count) will show **lower charge-off rates**,
consistent with the relationship-lending literature (Petersen-Rajan 1994; Berger-Udell 1995):
lenders with larger portfolios develop better screening technology and relationship capital.
Additionally, states with more concentrated lender markets (higher HHI, higher top-5 share)
will show **lower charge-off rates** — community-bank concentration implies repeat-game dynamics
and soft-information advantages. WI's persistently low charge-off (~8.1% 10yr CIF vs ~12.7%
national) is hypothesized to be partly explained by its high community-bank concentration
(fewer mega-bank lenders, more local institutions with deep borrower knowledge).

## Disconfirming result

Lender scale (bin) gradient is **non-monotone**: the scale x charge-off relationship is flat or
inverted — largest lenders have equal or higher charge-off than small lenders, implying no
screening advantage from scale. OR the state-level HHI / top-5 share shows **no correlation**
with state resolved charge-off rate — WI's low charge-off has nothing to do with lender
concentration. DESCRIPTIVE, NOT CAUSAL — the hazard model (`analysis/hazard-model/`) is the
adjusted test controlling for vintage, sector, and geography.

## Method

- **Risk set**: event IN ('PIF','CHGOFF','CENSORED') AND t_months >= 0; month = int(round(t_months)).
- **Cohort**: RESOLVED + PRIMARY_FY (FY2000-2015) for resolved_chargeoff_rate;
  full FY2000-2015 risk set for Aalen-Johansen CIF. bankname and projectstate exclude null/blank.
- **Competing-risks CIF**: Aalen-Johansen, deterministic numpy estimator identical to
  `analysis/survival/km_competing_risks.py`:
  n(m) = #{t>=m}; h(m) = (d_chg+d_pif)/n; S(m) = cumprod(1-h); CIF_chg(m) = cumsum(S(m-1)*d_chg/n).
- **resolved_chargeoff_rate**: CHGOFF / (CHGOFF+PIF) on terminal-outcome (RESOLVED + PRIMARY_FY) loans.
- **HHI**: sum of squared lender market shares (shares in [0,1]), computed over ALL state loans
  (not just FY2000-2015) — a rough proxy for concentration (loan-count, not dollar-weighted).
- **top5_share**: sum of the 5 largest lenders' loan counts / state total.
- All outputs regenerated from parquet; deterministic; byte-for-byte reproducible.

## Outputs

- `top_lenders_national.csv` — top 30 lenders nationally by total loan count: bankname, n_loans,
  n_resolved, resolved_chargeoff_rate (RESOLVED + PRIMARY_FY), cif_chgoff_10yr
  (Aalen-Johansen on FY2000-2015 risk set). Sorted by n_loans desc, bankname.
- `lender_scale.csv` — lenders binned by total loan count ('<50','50-499','500-4999','5000+'):
  bin, n_lenders, n_loans, n_resolved, resolved_chargeoff_rate. Tests whether lender
  scale/experience predicts charge-off. Sorted by bin order.
- `state_concentration.csv` — per projectstate: n_lenders, top5_share, hhi,
  resolved_chargeoff_rate (RESOLVED + PRIMARY_FY). Includes WI. Sorted by projectstate.
- `summary.md` — scale gradient; WI concentration context; top-lender spread; strongest objections.
