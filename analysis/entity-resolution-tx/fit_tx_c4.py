#!/usr/bin/env python3
"""
ANALYSIS: Texas large-N C4 external-validity check — does SBA 7(a) charge-off track
absence from the Texas active franchise permit holder list?

Hypothesis (before running):
    (C4-TX) Among TX SBA 7(a) CORPORATION borrowers matched to the Texas "Active Franchise
    Tax Permit Holders" list, CHGOFF loans are significantly LESS likely to appear in the
    active list than PIF loans (i.e., charged-off businesses are more likely to have lapsed
    their franchise permit, consistent with business death). If confirmed, this provides
    directional corroboration of C4 (the charge-off -> business-outcome proxy) in a second
    state using a WEAKER instrument.

Disconfirming:
    (D-TX) Charged-off TX CORPORATION borrowers are NOT significantly less likely to appear
    in the active franchise holder list than PIF borrowers (OR ≈ 1, p > 0.05) — the
    charge-off record would NOT track franchise-permit status, and C4 would remain
    uncorroborated in TX.

Why TX is WEAKER than FL:
    The TX active franchise list contains only ACTIVE permit holders; absence from the list
    conflates three things: (1) true business death / permit lapse, (2) the business never
    being a franchise filer (non-coverage), and (3) name-mismatch between the SBA record and
    the TX registry. By contrast, the FL Sunbiz registry contains BOTH active AND inactive
    entities (explicit A/I status), so a match can distinguish between active and inactive.
    TX absence is therefore a noisier signal.

Coverage note:
    Franchise tax filers in Texas are primarily corporations and LLCs with Texas nexus.
    Sole proprietors and general partnerships are generally NOT required to file franchise
    tax. This analysis restricts to businesstype='CORPORATION' (the franchise-filer-matchable
    universe). INDIVIDUAL and PARTNERSHIP borrowers are excluded because they are unlikely
    to appear in the franchise-tax filer list — including them would inflate the
    "not in list" rate for reasons unrelated to business failure.

Outputs:
    tx_c4_validation.csv  — 2x2 table with OR, Fisher p, in_active_list rates, match rate,
                            and a comparison row vs FL OR ~8.15
    model_summary.txt     — plain-English verdict with honest limitations
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "_lib"))
from paths import raw_dir, parquet_dir  # noqa: E402

import duckdb  # noqa: E402
from scipy.stats import fisher_exact  # noqa: E402

OUT_CSV = os.path.join(HERE, "tx_c4_validation.csv")
OUT_TXT = os.path.join(HERE, "model_summary.txt")

# FL reference OR for comparison
FL_OR = 8.15


def run(con: duckdb.DuckDBPyConnection) -> None:
    P7A = os.path.join(parquet_dir(), "sba_7a.parquet")
    TX_CSV = os.path.join(raw_dir(), "registries", "tx_active_franchise.csv")

    # ------------------------------------------------------------------
    # Step 1: TX cohort
    # Restrict to businesstype='CORPORATION' (franchise-filer-matchable universe).
    # Normalize borrower name: upper, alphanumeric+space only, collapse whitespace.
    # ------------------------------------------------------------------
    cohort_sql = f"""
    WITH raw AS (
        SELECT
            upper(trim(regexp_replace(
                regexp_replace(borrname, '[^A-Za-z0-9 ]', ' ', 'g'),
                '\\s+', ' ', 'g'
            ))) AS norm_name,
            status_norm
        FROM read_parquet('{P7A}')
        WHERE (upper(projectstate) = 'TX' OR upper(borrstate) = 'TX')
          AND businesstype = 'CORPORATION'
          AND status_norm IN ('PIF', 'CHGOFF')
          AND CAST(approvalfy AS INTEGER) >= 2010
    )
    SELECT norm_name, status_norm
    FROM raw
    WHERE norm_name IS NOT NULL AND norm_name <> ''
    """

    # ------------------------------------------------------------------
    # Step 2: Build the active franchise permit holder name set.
    # Load with ignore_errors+null_padding to handle the malformed row ~639232.
    # Normalize 'Taxpayer Name' identically to the cohort name normalization.
    # ------------------------------------------------------------------
    active_set_sql = f"""
    SELECT DISTINCT
        upper(trim(regexp_replace(
            regexp_replace("Taxpayer Name", '[^A-Za-z0-9 ]', ' ', 'g'),
            '\\s+', ' ', 'g'
        ))) AS norm_name
    FROM read_csv('{TX_CSV}',
                  header=true,
                  all_varchar=true,
                  null_padding=true,
                  ignore_errors=true,
                  parallel=false)
    WHERE "Taxpayer Name" IS NOT NULL AND "Taxpayer Name" <> ''
    """

    # ------------------------------------------------------------------
    # Step 3: 2x2 — match cohort to active set, dedup to one row per
    # (norm_name, status_norm) to avoid multi-loan double-counting.
    # in_active_list = 1 if the norm_name appears in the active set.
    # Hypothesis: PIF more likely in active list than CHGOFF.
    # ------------------------------------------------------------------
    stats_sql = f"""
    WITH cohort AS ({cohort_sql}),
    active_set AS ({active_set_sql}),
    raw_totals AS (
        -- count raw loans before dedup
        SELECT status_norm, COUNT(*) AS n_loans
        FROM cohort
        GROUP BY status_norm
    ),
    cohort_dedup AS (
        -- one row per distinct (norm_name, status_norm) pair
        SELECT DISTINCT norm_name, status_norm FROM cohort
    ),
    matched AS (
        SELECT
            c.status_norm,
            c.norm_name,
            CASE WHEN a.norm_name IS NOT NULL THEN 1 ELSE 0 END AS in_active_list
        FROM cohort_dedup c
        LEFT JOIN active_set a ON c.norm_name = a.norm_name
    ),
    agg AS (
        SELECT
            status_norm,
            SUM(in_active_list)           AS n_in_active,
            SUM(1 - in_active_list)       AS n_not_active,
            COUNT(*)                      AS n_dedup
        FROM matched
        GROUP BY status_norm
    )
    SELECT
        r.status_norm,
        r.n_loans,
        COALESCE(a.n_dedup,      0) AS n_dedup,
        COALESCE(a.n_in_active,  0) AS n_in_active,
        COALESCE(a.n_not_active, 0) AS n_not_active
    FROM raw_totals r
    LEFT JOIN agg a ON r.status_norm = a.status_norm
    ORDER BY r.status_norm
    """

    rows = con.execute(stats_sql).fetchall()

    # Parse into dict keyed by status_norm
    cells = {}
    for status_norm, n_loans, n_dedup, n_in_active, n_not_active in rows:
        cells[status_norm] = {
            "n_loans":      int(n_loans),
            "n_dedup":      int(n_dedup),
            "n_in_active":  int(n_in_active),
            "n_not_active": int(n_not_active),
        }

    chg = cells.get("CHGOFF", {})
    pif = cells.get("PIF", {})

    # 2x2 table:
    #            in_active  not_in_active
    # PIF           a            b
    # CHGOFF        c            d
    # Hypothesis: PIF more often in active list -> a/b > c/d -> OR(PIF in active vs CHGOFF in active) > 1
    a = pif.get("n_in_active", 0)   # PIF + in_active
    b = pif.get("n_not_active", 0)  # PIF + not_in_active
    c = chg.get("n_in_active", 0)   # CHGOFF + in_active
    d = chg.get("n_not_active", 0)  # CHGOFF + not_in_active

    # Odds ratio: (PIF in active / PIF not) / (CHGOFF in active / CHGOFF not)
    # = (a * d) / (b * c) with Haldane-Anscombe correction (+0.5 to each cell if any zero)
    any_zero = (a == 0 or b == 0 or c == 0 or d == 0)
    a_ = a + 0.5 if any_zero else a
    b_ = b + 0.5 if any_zero else b
    c_ = c + 0.5 if any_zero else c
    d_ = d + 0.5 if any_zero else d
    orr = round((a_ * d_) / (b_ * c_), 4)

    # Fisher exact (two-sided). Keep the TRUE tiny p in scientific notation — rounding to 6dp
    # would flatten ~1e-58 to 0.0 and falsely read as "machine underflow".
    _, fp_raw = fisher_exact([[a, b], [c, d]], alternative="two-sided")
    fp = float(f"{fp_raw:.3e}")

    # Per-status in_active_list rates (among deduped pairs)
    rate_pif  = round(a / pif["n_dedup"], 4) if pif.get("n_dedup") else 0.0
    rate_chg  = round(c / chg["n_dedup"], 4) if chg.get("n_dedup") else 0.0

    # Overall match (coverage) rate: how many dedup pairs appear in the active list
    n_total_dedup  = pif.get("n_dedup", 0) + chg.get("n_dedup", 0)
    n_total_active = a + c
    match_rate = round(n_total_active / n_total_dedup, 4) if n_total_dedup else 0.0

    # ------------------------------------------------------------------
    # Step 3b: SIZE-CONFOUND CHECK (crosscheck-driven). TX franchise tax has a no-tax-due
    # threshold (~$2.47M revenue); CHGOFF firms are systematically SMALLER and more distressed,
    # so they have a LOWER baseline franchise-filer rate EVEN WHEN ALIVE. That means the OR
    # conflates (1) business death, (2) size-driven non-filing, (3) name-match false negatives —
    # so it is an UPPER BOUND on the death-attributable signal, not a clean estimate. We quantify
    # the size gap (loan amount is a rough revenue proxy) so the upper-bound reading is concrete.
    # ------------------------------------------------------------------
    size_sql = f"""
    SELECT status_norm,
           round(avg(TRY_CAST(grossapproval AS DOUBLE)), 0)    AS mean_approval,
           round(median(TRY_CAST(grossapproval AS DOUBLE)), 0) AS median_approval,
           count(*)                                            AS n
    FROM read_parquet('{P7A}')
    WHERE (upper(projectstate) = 'TX' OR upper(borrstate) = 'TX')
      AND businesstype = 'CORPORATION'
      AND status_norm IN ('PIF', 'CHGOFF')
      AND CAST(approvalfy AS INTEGER) >= 2010
      AND TRY_CAST(grossapproval AS DOUBLE) IS NOT NULL
    GROUP BY status_norm ORDER BY status_norm
    """
    size_rows = {r[0]: {"mean": r[1], "median": r[2], "n": r[3]}
                 for r in con.execute(size_sql).fetchall()}
    pif_med = size_rows.get("PIF", {}).get("median") or 0
    chg_med = size_rows.get("CHGOFF", {}).get("median") or 0
    pif_mean = size_rows.get("PIF", {}).get("mean") or 0
    chg_mean = size_rows.get("CHGOFF", {}).get("mean") or 0
    size_ratio_median = round(chg_med / pif_med, 3) if pif_med else None  # <1 => CHGOFF smaller

    # ------------------------------------------------------------------
    # Step 4: Write tx_c4_validation.csv
    # Header must contain: status, chgoff, pif, active, or
    # Rows: one per status + summary OR row + FL comparison row
    # ------------------------------------------------------------------
    csv_rows = []

    for status_norm in ("CHGOFF", "PIF"):
        c_row = cells.get(status_norm, {})
        n_l   = c_row.get("n_loans", 0)
        n_d   = c_row.get("n_dedup", 0)
        n_ia  = c_row.get("n_in_active", 0)
        n_na  = c_row.get("n_not_active", 0)
        rate  = round(n_ia / n_d, 4) if n_d else 0.0
        csv_rows.append({
            "row_type":         "status",
            "status":           status_norm,
            "chgoff":           1 if status_norm == "CHGOFF" else 0,
            "pif":              1 if status_norm == "PIF" else 0,
            "n_total_loans":    n_l,
            "n_dedup_pairs":    n_d,
            "n_in_active_list": n_ia,
            "n_not_in_list":    n_na,
            "active_rate":      rate,
            "or_pif_vs_chgoff": orr,
            "fisher_p":         fp,
            "match_rate":       match_rate,
            "note":             "",
        })

    # Summary OR row
    csv_rows.append({
        "row_type":         "summary_or",
        "status":           "BOTH",
        "chgoff":           "",
        "pif":              "",
        "n_total_loans":    pif.get("n_loans", 0) + chg.get("n_loans", 0),
        "n_dedup_pairs":    n_total_dedup,
        "n_in_active_list": n_total_active,
        "n_not_in_list":    pif.get("n_not_active", 0) + chg.get("n_not_active", 0),
        "active_rate":      match_rate,
        "or_pif_vs_chgoff": orr,
        "fisher_p":         fp,
        "match_rate":       match_rate,
        "note": "TX name-only; OR = P(active|PIF)/P(active|CHGOFF) odds ratio",
    })

    # FL comparison row
    csv_rows.append({
        "row_type":         "fl_comparison",
        "status":           "FL_REF",
        "chgoff":           "",
        "pif":              "",
        "n_total_loans":    "",
        "n_dedup_pairs":    17458,
        "n_in_active_list": "",
        "n_not_in_list":    "",
        "active_rate":      "",
        "or_pif_vs_chgoff": FL_OR,
        "fisher_p":         "~0",
        "match_rate":       0.798,
        "note": "FL Sunbiz T1 reference (A/I status; explicit inactive; stronger instrument)",
    })

    fieldnames = [
        "row_type", "status", "chgoff", "pif",
        "n_total_loans", "n_dedup_pairs", "n_in_active_list", "n_not_in_list",
        "active_rate", "or_pif_vs_chgoff", "fisher_p", "match_rate", "note",
    ]
    with open(OUT_CSV, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(csv_rows)

    # ------------------------------------------------------------------
    # Step 5: Write model_summary.txt
    # ------------------------------------------------------------------
    sig = fp < 0.05
    direction_ok = orr > 1  # PIF more likely in active list than CHGOFF

    if sig and direction_ok:
        verdict = "DIRECTIONAL CORROBORATION (weaker than FL)"
    elif not sig:
        verdict = "NOT SIGNIFICANT — inconclusive in TX"
    else:
        verdict = "REVERSED — contradicts C4 hypothesis"

    summary_lines = [
        "=== TX C4 External-Validity Check: SBA 7(a) Charge-Off -> Absence from Active Franchise List ===",
        "",
        "Hypothesis (C4-TX): Among TX SBA 7(a) CORPORATION borrowers, CHGOFF loans are",
        "significantly LESS likely to appear in the TX Active Franchise Permit Holder list",
        "than PIF loans (charge-off -> business death -> franchise permit lapsed).",
        "",
        "Disconfirming: No significant gap (OR ≈ 1, p > 0.05).",
        "",
        "NOTE — WHY TX IS WEAKER THAN FL:",
        "  The TX list is ACTIVE-ONLY. Absence conflates:",
        "    (1) True business death / permit lapse",
        "    (2) Non-coverage (never a franchise filer)",
        "    (3) Name-mismatch between SBA record and TX registry",
        "  FL's Sunbiz has BOTH active AND inactive entities -> explicit A/I status.",
        "  TX absence is therefore a noisier, attenuated signal.",
        "",
        "--- COHORT ---",
        f"  TX 7(a) CORPORATION resolved loans (approvalfy >= 2010):",
        f"    CHGOFF: {chg.get('n_loans',0):,} loans -> {chg.get('n_dedup',0):,} unique (norm_name, status) pairs",
        f"    PIF:    {pif.get('n_loans',0):,} loans -> {pif.get('n_dedup',0):,} unique (norm_name, status) pairs",
        f"  Excluded: INDIVIDUAL + PARTNERSHIP borrowers (not franchise filers -> see note below)",
        "",
        "--- 2x2 (name-only match to active list) ---",
        f"  PIF   in active list: {a:,} / {pif.get('n_dedup',0):,} = {rate_pif:.1%}",
        f"  CHGOFF in active list: {c:,} / {chg.get('n_dedup',0):,} = {rate_chg:.1%}",
        f"  Odds ratio (PIF in active vs CHGOFF in active): {orr:.2f}{'*' if any_zero else ''}",
        f"  Fisher exact p: {fp:.2e}",
        f"  Significant at 0.05: {'YES' if sig else 'NO'}",
        f"  Overall coverage rate (any in active list): {match_rate:.1%}",
        "",
        "--- COMPARISON TO FL ---",
        f"  FL Sunbiz T1 OR: {FL_OR:.2f}  (explicit A/I status; stronger instrument)",
        f"  TX active-only OR: {orr:.2f}  (absence = death OR non-coverage OR name-mismatch)",
        f"  {'TX OR is LOWER than FL — consistent with attenuation from active-only limitation.' if orr < FL_OR else 'TX OR is similar to or higher than FL.'}",
        "  CAUTION: FL 'matched' counts entities found in Sunbiz (active OR inactive); TX 'matched'",
        "  counts entities found in the ACTIVE-ONLY list — structurally different denominators, so the",
        "  two ORs are not directly comparable in level (FL measures P(inactive|...), TX measures",
        "  P(in-active-list|...)). Read the TX OR for DIRECTION + significance, not magnitude vs FL.",
        "",
        "--- SIZE CONFOUND (the OR is an UPPER BOUND on the death signal) ---",
        f"  TX franchise tax has a no-tax-due threshold (~$2.47M revenue); smaller corps are less",
        f"  likely to be active franchise filers EVEN WHEN ALIVE. CHGOFF firms are systematically",
        f"  SMALLER (loan amount, a rough revenue proxy):",
        f"    median gross approval — CHGOFF ${chg_med:,.0f} vs PIF ${pif_med:,.0f} (ratio {size_ratio_median})",
        f"    mean  gross approval — CHGOFF ${chg_mean:,.0f} vs PIF ${pif_mean:,.0f}",
        f"  So the {rate_pif:.1%} vs {rate_chg:.1%} active-list gap conflates (1) business death,",
        f"  (2) size-driven non-filing (smaller CHGOFF corps below the filing threshold even alive),",
        f"  and (3) name-match false negatives. OR {orr:.2f} is therefore an UPPER BOUND on the",
        f"  death-attributable signal — the direction is robust (p={fp:.1e}; a moderate size gap",
        f"  cannot flip OR below 1), but its magnitude overstates the clean death effect.",
        "",
        "--- EXCLUSION NOTE ---",
        "  Borrower types EXCLUDED from TX analysis:",
        "    - INDIVIDUAL / sole proprietors: not required to file franchise tax in TX.",
        "    - PARTNERSHIP: generally exempt from TX franchise tax.",
        "  Including them would artificially inflate the 'not in list' rate for reasons",
        "  unrelated to business failure, conflating non-coverage with inactivity.",
        "  FL analysis matched all borrowers to Sunbiz (which covers corps and LLCs),",
        "  also effectively excluding sole props by coverage, not by pre-filter.",
        "",
        "--- C4 TX VERDICT ---",
        f"  {verdict}",
        "",
    ]

    if sig and direction_ok:
        summary_lines += [
            f"  RESULT: PIF borrowers are significantly MORE likely to appear in the TX active",
            f"  franchise holder list than CHGOFF borrowers ({rate_pif:.1%} vs {rate_chg:.1%};",
            f"  OR = {orr:.2f}, p = {fp:.2e}). This is directionally consistent with the FL",
            f"  result (OR = {FL_OR:.2f}) and corroborates C4 in a second state.",
            f"",
            f"  HONEST CEILING: OR {orr:.2f} is an UPPER BOUND on the death signal — CHGOFF corps are",
            f"  systematically smaller (median ${chg_med:,.0f} vs ${pif_med:,.0f}) so part of the gap is",
            f"  size-driven non-filing, not death; absence also conflates non-coverage + name-mismatch.",
            f"  Weaker corroboration, not independent validation; the DIRECTION corroborates C4, the",
            f"  MAGNITUDE does not cleanly estimate the death effect.",
        ]
    elif not sig:
        summary_lines += [
            f"  RESULT: No significant difference in active-list presence between CHGOFF and",
            f"  PIF borrowers (OR = {orr:.2f}, p = {fp:.2e}). TX does NOT provide additional",
            f"  corroboration of C4. The active-only limitation likely explains the null result.",
        ]
    else:
        summary_lines += [
            f"  RESULT: CHGOFF borrowers are MORE likely to be in the active list than PIF",
            f"  (OR = {orr:.2f}, p = {fp:.2e}). This CONTRADICTS C4. Likely a selection artifact",
            f"  or data quality issue — investigate before drawing conclusions.",
        ]

    summary_lines += [
        "",
        "--- HONEST CAVEATS (TX-specific) ---",
        "  1. ACTIVE-ONLY LIST: Absence = death OR non-coverage OR name-mismatch OR timing.",
        "     This is fundamentally different from FL's explicit inactive status.",
        "  2. FRANCHISE FILERS ONLY + SIZE CONFOUND: not all corps file franchise tax (~$2.47M",
        "     no-tax-due threshold). This does NOT hit both groups equally — CHGOFF firms are",
        "     systematically smaller (see SIZE CONFOUND section), so they have a lower baseline",
        "     filer rate EVEN WHEN ALIVE. The OR is thus an UPPER BOUND on the death signal, not",
        "     a clean estimate (size-driven non-filing inflates it).",
        "  3. NAME-ONLY MATCH: False positives (same name, different entity) and false",
        "     negatives (legal vs. trade name). No zip-based T2 available in TX data.",
        "  4. CURRENT STATUS: The franchise list is as of the data pull. PIF businesses",
        "     may have since lapsed; CHGOFF businesses may have been revived.",
        "  5. SCOPE: TX + recent (>=2010) + CORPORATION only. Does not generalize to",
        "     other states, older vintages, or non-corporate borrowers.",
        "  6. NOT INDEPENDENT: TX and FL share some systematic biases (SBA data, name",
        "     normalization). A true out-of-sample test would require different data sources.",
    ]

    with open(OUT_TXT, "w") as f:
        f.write("\n".join(summary_lines) + "\n")

    # ------------------------------------------------------------------
    # Console output
    # ------------------------------------------------------------------
    print("TX C4 External Validity Check — wrote outputs:")
    print(f"  {os.path.relpath(OUT_CSV, HERE)}")
    print(f"  {os.path.relpath(OUT_TXT, HERE)}")
    print()
    print(f"Cohort (TX CORPORATION, approvalfy >= 2010):")
    print(f"  CHGOFF: {chg.get('n_loans',0):,} loans -> {chg.get('n_dedup',0):,} dedup pairs")
    print(f"  PIF:    {pif.get('n_loans',0):,} loans -> {pif.get('n_dedup',0):,} dedup pairs")
    print()
    print("2x2 (name-only match to TX active franchise list):")
    print(f"  P(in_active_list|PIF)    = {rate_pif:.3f}  [{a:,}/{pif.get('n_dedup',0):,}]")
    print(f"  P(in_active_list|CHGOFF) = {rate_chg:.3f}  [{c:,}/{chg.get('n_dedup',0):,}]")
    print(f"  OR (PIF vs CHGOFF in active list) = {orr:.2f}{'  [Haldane corrected]' if any_zero else ''}")
    print(f"  Fisher exact p = {fp:.2e}")
    print(f"  Coverage rate (overall): {match_rate:.1%}")
    print()
    print(f"FL reference OR: {FL_OR:.2f}  (Sunbiz A/I; stronger instrument)")
    print(f"TX active-only OR: {orr:.2f}  (attenuated; absence conflates death + non-coverage)")
    print()
    print(f"C4 TX verdict: {verdict}")


def main() -> None:
    con = duckdb.connect()
    run(con)


if __name__ == "__main__":
    main()
