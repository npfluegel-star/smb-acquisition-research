"""Canonical cohort definition for SBA 7(a) charge-off analyses.

Predicate strings are injected into DuckDB SQL WHERE clauses.  All assume the
relevant view exposes the following column aliases:
  status_norm  -- upper(replace(trim(loanstatus),' ',''))
  fy           -- TRY_CAST(approvalfy AS INTEGER)
  naics2       -- substr(trim(naicscode),1,2)

CANONICAL OVERALL BASE RATE
  Filter: RESOLVED AND PRIMARY_FY (no NAICS restriction)
  N = 815,101 resolved loans   charge-off rate = 14.4%

VALID-NAICS SUBSET
  Filter: RESOLVED AND PRIMARY_FY AND VALID_NAICS2
  N = 800,105 resolved loans   charge-off rate = 14.6%
  The dropped ~15k invalid-NAICS loans charge off at a higher-than-average rate,
  so restricting to valid NAICS raises the observed rate by ~0.2 pp.
  Use the all-resolved 14.4% as the canonical overall base rate; apply VALID_NAICS2
  only for NAICS-keyed breakdowns.
"""

# Terminal-outcome filter: paid-in-full or charged-off.
# Excludes: CANCLD/COMMIT (never/partly funded), CURR/DELINQ/PSTDUE/DEFERD (active),
# LIQUID/PURCH(NOT C/O)/SOLD* (in-flight outcomes not yet realized).
RESOLVED = "status_norm IN ('PIF','CHGOFF')"

# Approval-cohort window: FY2000-2015 limits right-censoring while retaining
# enough matured loans for reliable charge-off measurement.
PRIMARY_FY = "fy BETWEEN 2000 AND 2015"

# Valid 2-digit NAICS: non-null, exactly 2 characters, not the sentinel '0'.
# ~15k loans in the primary cohort have invalid/missing NAICS and are excluded
# only from NAICS-keyed tables (they charge off at an above-average rate).
VALID_NAICS2 = "naics2 IS NOT NULL AND length(naics2) = 2 AND naics2 <> '0'"
