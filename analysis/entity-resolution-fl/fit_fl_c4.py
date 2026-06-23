#!/usr/bin/env python3
"""
ANALYSIS: Florida large-N C4 validation — does SBA 7(a) charge-off track business inactivity?

Hypothesis (before running):
    (C4-FL) Among FL SBA 7(a) borrowers matched to the Florida Sunbiz corporate registry,
    CHGOFF loans are significantly MORE likely to map to an INACTIVE entity than PIF loans.
    If validated, this confirms the loan-outcome->business-outcome proxy (C4) at scale,
    which the WI pilot (N=9, p=0.43) was too small to establish.

Disconfirming:
    (D-FL) Charged-off FL borrowers are NOT significantly more likely to map to an inactive
    entity than PIF borrowers (OR ≈ 1, p > 0.05) — the loan record would then NOT track
    the business outcome, and C4 would remain unvalidated even at scale.

Method:
    1. FL 7(a) cohort: borrstate='FL' OR projectstate='FL', resolved (PIF/CHGOFF),
       approvalfy >= 2010 (recent enough that current registry status is informative).
    2. Name normalization: upper(trim(regexp_replace(regexp_replace(name,'[^A-Za-z0-9 ]',' ','g'),
       '\\s+',' ','g'))) — identical to fl_entities.norm_name.
    3. Entity lookup deduped by norm_name: any_active = 1 if ANY entity with that norm_name
       is active, 0 if all matching entities are inactive. T1 = name-only match.
    4. Fisher exact test (scipy) on the 2x2: [CHGOFF/PIF] x [inactive/active].
    5. Optional T2 (name + zip5): higher-confidence tier; reported alongside T1.

Outputs:
    fl_c4_validation.csv  — 2x2 table with OR, p-value, match rate
    model_summary.txt     — C4 verdict (plain-English)
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
from paths import parquet_dir  # noqa: E402

import duckdb  # noqa: E402
from scipy.stats import fisher_exact, chi2_contingency  # noqa: E402

OUT_CSV = os.path.join(HERE, "fl_c4_validation.csv")
OUT_TXT = os.path.join(HERE, "model_summary.txt")


def run(con: duckdb.DuckDBPyConnection) -> None:
    P7A = os.path.join(parquet_dir(), "sba_7a.parquet")
    PFL = os.path.join(parquet_dir(), "fl_entities.parquet")

    # ------------------------------------------------------------------
    # Step 1: FL cohort with normalized borrower name
    # ------------------------------------------------------------------
    cohort_sql = f"""
    WITH raw AS (
        SELECT
            upper(trim(regexp_replace(
                regexp_replace(borrname, '[^A-Za-z0-9 ]', ' ', 'g'),
                '\\s+', ' ', 'g'
            ))) AS norm_name,
            substr(trim(borrzip), 1, 5) AS zip5,
            status_norm
        FROM read_parquet('{P7A}')
        WHERE (upper(projectstate) = 'FL' OR upper(borrstate) = 'FL')
          AND status_norm IN ('PIF', 'CHGOFF')
          AND TRY_CAST(approvalfy AS INT) >= 2010
    )
    SELECT norm_name, zip5, status_norm
    FROM raw
    """

    # ------------------------------------------------------------------
    # Step 2: Entity lookup — dedup by norm_name (T1) and norm_name+zip5 (T2)
    # any_active = max(status='A') so a name is ACTIVE if ANY entity is active
    # ------------------------------------------------------------------
    entity_t1_sql = f"""
    SELECT
        norm_name,
        max(CASE WHEN status = 'A' THEN 1 ELSE 0 END) AS any_active
    FROM read_parquet('{PFL}')
    WHERE norm_name IS NOT NULL AND norm_name <> ''
    GROUP BY norm_name
    """

    entity_t2_sql = f"""
    SELECT
        norm_name,
        zip5,
        max(CASE WHEN status = 'A' THEN 1 ELSE 0 END) AS any_active
    FROM read_parquet('{PFL}')
    WHERE norm_name IS NOT NULL AND norm_name <> ''
      AND zip5 IS NOT NULL AND zip5 <> ''
    GROUP BY norm_name, zip5
    """

    # ------------------------------------------------------------------
    # Step 3: Match cohort -> entity lookup, deduplicate to one row per
    # (norm_name, status_norm) so a borrower name used by multiple loans
    # is counted once per outcome group. any_active=0 => inactive.
    # ------------------------------------------------------------------

    def get_2x2(tier: str) -> dict:
        """Return {CHGOFF: {n_total, n_matched, n_inactive, n_active},
                   PIF:    {...}}  for the given tier (T1 or T2)."""
        if tier == "T1":
            join_cond = "c.norm_name = e.norm_name"
            entity_sub = entity_t1_sql
        else:  # T2
            join_cond = "c.norm_name = e.norm_name AND c.zip5 = e.zip5"
            entity_sub = entity_t2_sql

        sql = f"""
        WITH cohort AS ({cohort_sql}),
        entity_lookup AS ({entity_sub}),
        cohort_dedup AS (
            -- one row per distinct (norm_name, status_norm) in the cohort
            SELECT DISTINCT norm_name, zip5, status_norm FROM cohort
        ),
        totals AS (
            SELECT status_norm, COUNT(*) AS n_total
            FROM cohort_dedup
            GROUP BY status_norm
        ),
        matched AS (
            SELECT
                c.status_norm,
                c.norm_name,
                max(e.any_active) AS any_active
            FROM cohort_dedup c
            JOIN entity_lookup e ON {join_cond}
            GROUP BY c.status_norm, c.norm_name
        ),
        agg AS (
            SELECT
                status_norm,
                COUNT(*)                                       AS n_matched,
                SUM(CASE WHEN any_active = 0 THEN 1 ELSE 0 END) AS n_inactive,
                SUM(CASE WHEN any_active = 1 THEN 1 ELSE 0 END) AS n_active
            FROM matched
            GROUP BY status_norm
        )
        SELECT
            t.status_norm,
            t.n_total,
            COALESCE(a.n_matched, 0)  AS n_matched,
            COALESCE(a.n_inactive, 0) AS n_inactive,
            COALESCE(a.n_active, 0)   AS n_active
        FROM totals t
        LEFT JOIN agg a ON t.status_norm = a.status_norm
        ORDER BY t.status_norm
        """
        rows = con.execute(sql).fetchall()
        result = {}
        for status_norm, n_total, n_matched, n_inactive, n_active in rows:
            result[status_norm] = {
                "n_total": int(n_total),
                "n_matched": int(n_matched),
                "n_inactive": int(n_inactive),
                "n_active": int(n_active),
            }
        return result

    t1 = get_2x2("T1")
    t2 = get_2x2("T2")

    def compute_stats(cells: dict) -> dict:
        """Compute OR, Fisher p, match rate from the 2x2 dict."""
        chg = cells.get("CHGOFF", {})
        pif = cells.get("PIF", {})
        a = chg.get("n_inactive", 0)   # CHGOFF + inactive
        b = chg.get("n_active", 0)     # CHGOFF + active
        c = pif.get("n_inactive", 0)   # PIF + inactive
        d = pif.get("n_active", 0)     # PIF + active
        # Odds ratio: (a/b) / (c/d) = (a*d) / (b*c)
        denom = (b + 0.5) * (c + 0.5)
        orr = round(((a + 0.5) * (d + 0.5)) / denom, 4)
        # Fisher exact (one-sided: more inactive in CHGOFF? use two-sided for p-value)
        _, fp = fisher_exact([[a, b], [c, d]], alternative="two-sided")
        fp = round(float(fp), 6)
        # overall match rate
        n_total = chg.get("n_total", 0) + pif.get("n_total", 0)
        n_matched = chg.get("n_matched", 0) + pif.get("n_matched", 0)
        match_rate = round(n_matched / n_total, 4) if n_total else 0.0
        pct_inactive_chg = round(a / chg["n_matched"], 4) if chg.get("n_matched") else 0.0
        pct_inactive_pif = round(c / pif["n_matched"], 4) if pif.get("n_matched") else 0.0
        return {
            "a": a, "b": b, "c": c, "d": d,
            "or": orr,
            "fisher_p": fp,
            "n_total": n_total,
            "n_matched": n_matched,
            "match_rate": match_rate,
            "pct_inactive_chgoff": pct_inactive_chg,
            "pct_inactive_pif": pct_inactive_pif,
        }

    s1 = compute_stats(t1)
    s2 = compute_stats(t2)

    # ------------------------------------------------------------------
    # Step 4: Write fl_c4_validation.csv
    # Columns: tier, status, n_total, n_matched, n_inactive, n_active,
    #          pct_inactive, or, fisher_p, match_rate
    # (header contains 'inactive','chgoff','status','or' as required)
    # ------------------------------------------------------------------
    csv_rows = []
    for tier_label, tier_cells, tier_stats in [
        ("T1_name_only", t1, s1),
        ("T2_name_zip5", t2, s2),
    ]:
        for status_norm in ("CHGOFF", "PIF"):
            cells = tier_cells.get(status_norm, {})
            n_m = cells.get("n_matched", 0)
            n_i = cells.get("n_inactive", 0)
            n_a = cells.get("n_active", 0)
            pct_i = round(n_i / n_m, 4) if n_m else 0.0
            csv_rows.append({
                "tier": tier_label,
                "status": status_norm,
                "chgoff": 1 if status_norm == "CHGOFF" else 0,
                "n_total": cells.get("n_total", 0),
                "n_matched": n_m,
                "n_inactive": n_i,
                "n_active": n_a,
                "pct_inactive": pct_i,
                "or": tier_stats["or"],
                "fisher_p": tier_stats["fisher_p"],
                "match_rate": tier_stats["match_rate"],
            })

    fieldnames = [
        "tier", "status", "chgoff", "n_total", "n_matched", "n_inactive",
        "n_active", "pct_inactive", "or", "fisher_p", "match_rate",
    ]
    with open(OUT_CSV, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(csv_rows)

    # ------------------------------------------------------------------
    # Step 5: Write model_summary.txt
    # ------------------------------------------------------------------
    sig_t1 = s1["fisher_p"] < 0.05
    sig_t2 = s2["fisher_p"] < 0.05
    verdict = "VALIDATED" if sig_t1 else "NOT VALIDATED"

    summary_lines = [
        "=== FL C4 Validation: SBA 7(a) Charge-Off -> Business Inactivity ===",
        "",
        "Hypothesis (C4): Among FL SBA 7(a) borrowers matched to the Florida Sunbiz",
        "corporate registry, CHGOFF loans are significantly more likely to map to an",
        "INACTIVE entity than PIF loans (OR >> 1, p < 0.05).",
        "",
        "Disconfirming: No significant association (OR ≈ 1, p > 0.05).",
        "",
        "--- COHORT ---",
        f"  FL 7(a) resolved loans (approvalfy >= 2010): "
        f"{s1['n_total']:,} unique borrower-name x outcome pairs",
        f"  Source: SBA 7(a) parquet; FL = projectstate OR borrstate = 'FL'",
        "",
        "--- TIER 1 (name-only match) ---",
        f"  Matched: {s1['n_matched']:,} / {s1['n_total']:,}  "
        f"(match rate = {s1['match_rate']:.1%})",
        f"  CHGOFF: {t1['CHGOFF']['n_matched']:,} matched  "
        f"-> {t1['CHGOFF']['n_inactive']:,} inactive  "
        f"({s1['pct_inactive_chgoff']:.1%})",
        f"  PIF:    {t1['PIF']['n_matched']:,} matched  "
        f"-> {t1['PIF']['n_inactive']:,} inactive  "
        f"({s1['pct_inactive_pif']:.1%})",
        f"  Odds ratio (CHGOFF -> inactive): {s1['or']:.2f}",
        f"  Fisher exact p: {s1['fisher_p']:.2e}",
        f"  Significant at 0.05: {'YES' if sig_t1 else 'NO'}",
        "",
        "--- TIER 2 (name + zip5 match) ---",
        f"  Matched: {s2['n_matched']:,} / {s2['n_total']:,}  "
        f"(match rate = {s2['match_rate']:.1%})",
        f"  CHGOFF: {t2['CHGOFF']['n_matched']:,} matched  "
        f"-> {t2['CHGOFF']['n_inactive']:,} inactive  "
        f"({s2['pct_inactive_chgoff']:.1%})",
        f"  PIF:    {t2['PIF']['n_matched']:,} matched  "
        f"-> {t2['PIF']['n_inactive']:,} inactive  "
        f"({s2['pct_inactive_pif']:.1%})",
        f"  Odds ratio (CHGOFF -> inactive): {s2['or']:.2f}",
        f"  Fisher exact p: {s2['fisher_p']:.2e}",
        f"  Significant at 0.05: {'YES' if sig_t2 else 'NO'}",
        "",
        "--- WI PILOT COMPARISON ---",
        "  WI pilot (N=9 matched, p=0.43): OR≈9.0, NOT statistically significant.",
        "  FL validation (T1): N={:,} matched, p={:.2e} — {} at 0.05.".format(
            s1["n_matched"], s1["fisher_p"],
            "SIGNIFICANT" if sig_t1 else "NOT SIGNIFICANT",
        ),
        "  The FL analysis provides {:,}x more matched observations.".format(
            s1["n_matched"] // 9
        ),
        "",
        "--- C4 VERDICT ---",
        f"  C4 (loan outcome -> business outcome proxy): {verdict}",
        "",
    ]

    if sig_t1:
        summary_lines += [
            "  RESULT: Charge-off is SIGNIFICANTLY associated with entity inactivity at scale.",
            f"  P(inactive|CHGOFF) = {s1['pct_inactive_chgoff']:.1%} vs "
            f"P(inactive|PIF) = {s1['pct_inactive_pif']:.1%};",
            f"  OR = {s1['or']:.2f}, p = {s1['fisher_p']:.2e}.",
            "  This validates C4: a charge-off is a strong (though imperfect) proxy for",
            "  business failure — the FL evidence at scale overcomes the WI pilot's",
            "  statistical weakness (N=9, p=0.43).",
        ]
    else:
        summary_lines += [
            "  RESULT: No significant association between charge-off and entity inactivity.",
            "  C4 remains UNVALIDATED at scale. The proxy assumption should be flagged.",
        ]

    summary_lines += [
        "",
        "--- CAVEATS ---",
        "  1. Sunbiz covers corps/LLCs, not sole proprietors/DBAs -> under-match toward",
        "     formal entities; match is not a random sample of all FL borrowers.",
        "  2. 'Inactive/Administratively Dissolved' often = failure to file an annual",
        "     report, not literal closure; direction is correct but status is a noisy proxy.",
        "  3. Name-only match (T1) has false positives (same name, different business)",
        "     and false negatives (legal name differs from SBA record).",
        "  4. Registry status is CURRENT (as of data pull), not as-of-resolution date;",
        "     PIF businesses may have closed subsequently; CHGOFF ones may have revived.",
        "  5. Selection: FL + recent (>=2010) + matched subset; results may not generalize",
        "     to other states, older cohorts, or unmatched (sole-prop/DBA) borrowers.",
        "  6. A borrower name matching multiple entities is resolved as any_active=1 if",
        "     any entity is active; this biases toward active, uniformly across outcomes.",
        "  7. Comparison to WI pilot: WI used manual scrape (N=9 matched); FL uses bulk",
        "     automated name match at scale — methodologically stronger but different",
        "     registry (Sunbiz vs WI DFI) and matching approach.",
    ]

    with open(OUT_TXT, "w") as f:
        f.write("\n".join(summary_lines) + "\n")

    # ------------------------------------------------------------------
    # Console output
    # ------------------------------------------------------------------
    print("FL C4 Validation — wrote outputs:")
    print(f"  {os.path.relpath(OUT_CSV, HERE)}")
    print(f"  {os.path.relpath(OUT_TXT, HERE)}")
    print()
    print(f"Cohort: {s1['n_total']:,} unique FL borrower-name x outcome pairs (approvalfy >= 2010)")
    print(f"Match rate (T1 name-only): {s1['match_rate']:.1%}  "
          f"({s1['n_matched']:,}/{s1['n_total']:,})")
    print()
    print("2x2 (T1 name-only):")
    print(f"  P(inactive|CHGOFF) = {s1['pct_inactive_chgoff']:.3f}  "
          f"[{t1['CHGOFF']['n_inactive']:,}/{t1['CHGOFF']['n_matched']:,}]")
    print(f"  P(inactive|PIF)    = {s1['pct_inactive_pif']:.3f}  "
          f"[{t1['PIF']['n_inactive']:,}/{t1['PIF']['n_matched']:,}]")
    print(f"  OR = {s1['or']:.2f}   Fisher exact p = {s1['fisher_p']:.2e}")
    print()
    print(f"C4 verdict: {verdict}")
    if sig_t1:
        print("  Charge-off is SIGNIFICANTLY associated with entity inactivity at scale.")
        print("  This VALIDATES C4 (the WI pilot was underpowered; FL at scale confirms it).")
    else:
        print("  NO significant association. C4 remains unvalidated at scale.")


def main() -> None:
    con = duckdb.connect()
    run(con)


if __name__ == "__main__":
    main()
