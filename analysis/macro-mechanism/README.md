# Macro Mechanism Test: Sector x Local-Shock Absorption

## Hypothesis

If the SBA 7(a) sector 'crisis amplification' (the finding that Real Estate,
Construction, Finance, and Accommodation sectors charge off disproportionately
more during crisis-vintage loans) is driven by **macro transmission** — local
house-price collapse hitting property-exposed sectors — then conditioning on
a sector x local-shock interaction (`C(naics2):dHPI_3yr`) should absorb a
**substantial share** of the sector x crisis dummy interaction.

The MSA-level HPI shock (`dHPI_3yr`, 3-year forward change in county/MSA
house price index) is entered at the **same interaction order** as the crisis
dummy — `C(naics2):dHPI_3yr` — so the test is properly specified.
State-unemployment change (`dUR_3yr`) is included as a parallel labor-market shock.

## Disconfirming Evidence

**DISCONFIRM** = the sector x local-shock absorbs **little** (<~15%) of the
sector x crisis interaction.

This would indicate that sector-specific underwriting laxity, borrower-quality
selection, or demand collapse (orthogonal to local house prices) is the
operative mechanism — not macro transmission.

The prior scalar-HPI attempt (`analysis/macro-hpi`) found ~1.8% average
shrinkage, consistent with disconfirmation: a state-level scalar shock is
orthogonal by construction to a sector-specific crisis interaction.

## Method

- **A0**: `chgoff ~ C(naics2)*crisis + controls | fy`
- **A1**: `chgoff ~ C(naics2)*crisis + C(naics2):dHPI_3yr + C(naics2):dUR_3yr`
  `+ dHPI_3yr + dUR_3yr + controls | fy`

Nested; run on the **identical sample** (dHPI_3yr non-null).
Also run on MSA-covered subsample (`geo_res='msa'`) as the **primary** specification.

- Controls: `log_approval + C(term_bucket) + C(collateral) + C(revolver)`
- Fixed effects: approval FY (absorbs crisis main effect)
- SE: CRV1 clustered by lender
- Deterministic: round coef/SE to 6dp before deriving t/p

## Data

- SBA 7(a) resolved loans, FY2000-2015, valid 2-digit NAICS, non-null bankname
- Geo: `geo_crosswalk.parquet` (projectstate x projectcounty -> fips5, cbsa, geo_res)
- Macro: `macro_panel.parquet` (fips5, year -> dHPI_3yr, dUR_3yr)
- dHPI_3yr coverage: ~90% of resolved loans; dUR_3yr is state-level

## Outputs

- `interaction_absorption.csv` — per-sector absorption table
- `model_summary.txt` — headline macro-vs-underwriting verdict
- `summary.md` — narrative with caveats
