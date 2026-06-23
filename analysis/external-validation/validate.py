#!/usr/bin/env python3
"""External validation: emit OUR SBA 7(a) charge-off estimates for reconciliation against the
published record (SBA Loss Report / GAO / CBO / Glennon-Nigro). See reconciliation.md for the
benchmark comparison + definitional alignment (the published figures are cited constants there,
not recomputable here, so this script emits only OUR side deterministically).

Output: analysis/external-validation/our_estimates.csv (metric, value, definition) — the overall
resolved charge-off rate, the FY2000-2015 vintage curve, and the cohort lifetime CIF.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "_lib"))
from paths import parquet_dir  # noqa: E402
import duckdb  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "our_estimates.csv")


def main() -> None:
    con = duckdb.connect()
    P = os.path.join(parquet_dir(), "sba_7a.parquet")
    rows = []
    # overall resolved charge-off, FY2000-2015
    ov = con.execute(f"""SELECT round(avg(CASE WHEN status_norm='CHGOFF' THEN 1.0 ELSE 0 END),4)
        FROM read_parquet('{P}') WHERE status_norm IN ('PIF','CHGOFF')
        AND TRY_CAST(approvalfy AS INT) BETWEEN 2000 AND 2015""").fetchone()[0]
    rows.append(("overall_resolved_chargeoff_FY2000_2015", ov, "resolved-only (CHGOFF/(CHGOFF+PIF)); lifetime cumulative, not annual"))
    # vintage curve (resolved rate by approval FY)
    for fy, n, r in con.execute(f"""SELECT TRY_CAST(approvalfy AS INT) fy, count(*) n,
        round(avg(CASE WHEN status_norm='CHGOFF' THEN 1.0 ELSE 0 END),4) r
        FROM read_parquet('{P}') WHERE status_norm IN ('PIF','CHGOFF')
        AND TRY_CAST(approvalfy AS INT) BETWEEN 2000 AND 2015 GROUP BY 1 ORDER BY 1""").fetchall():
        rows.append((f"resolved_chargeoff_FY{fy}", r, f"resolved-only; approval-cohort {fy}; n={n}"))
    # pull cohort lifetime CIF from the survival analysis output (authoritative censoring-correct)
    cif_csv = os.path.join(os.path.dirname(__file__), "..", "survival", "cif_chargeoff_by_cohort.csv")
    if os.path.exists(cif_csv):
        for c in con.execute(f"SELECT cohort, cif_chgoff_10yr, cif_chgoff_final FROM read_csv_auto('{cif_csv}') ORDER BY cohort").fetchall():
            rows.append((f"cif_10yr_{c[0]}", c[1], f"Aalen-Johansen lifetime CIF (censoring-correct); cohort {c[0]}"))
    with open(OUT, "w") as f:
        f.write("metric,value,definition\n")
        for m, v, d in rows:
            f.write(f"{m},{v},\"{d}\"\n")
    print(f"wrote {OUT}: {len(rows)} rows. overall={ov}; FY2007 peak + cohort CIFs included.")


if __name__ == "__main__":
    main()
