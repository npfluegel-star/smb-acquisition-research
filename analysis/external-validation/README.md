# External validation — charge-off estimates vs the published SBA/academic record

**Hypothesis (+ disconfirming):** our FOIA-derived charge-off estimates (14.4% resolved, 31.6%
FY2007 peak, 13.5% lifetime CIF) RECONCILE with SBA's published statistics + the academic literature
once definitional differences are aligned. DISCONFIRM = a published authoritative figure materially
contradicts ours after alignment (it does not).

- `validate.py` emits `our_estimates.csv` (our side, regenerated deterministically from the parquet).
- `reconciliation.md` is the full comparison: the table, the four definitional gaps (annual vs
  lifetime; charge-off vs default vs purchase vs subsidy; snapshot vs seasoned; resolved vs
  censoring-correct), the verdict, and sources with TIER flags (SBA/GAO/CBO/Glennon-Nigro =
  authoritative; trade/press = indicative only).

**Verdict:** credible and consistent with the public record; authoritative anchors corroborate the
shape and magnitude. See reconciliation.md.
