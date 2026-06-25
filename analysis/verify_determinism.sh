#!/usr/bin/env bash
# Reproducibility guard (CLAUDE.md sec 1.6): re-run every analysis script TWICE and fail if any
# CSV output changes between runs. Honors SMB_PY (python) and SMB_DATA_DIR (data root) so it
# works both in the main checkout and in a cub worktree. Exits 0 iff all outputs are stable.
set -uo pipefail
cd "$(dirname "$0")/.."          # repo root
PY="${SMB_PY:-./.venv/bin/python}"

SCRIPTS=(
  "analysis/chargeoff-by-naics/analyze_chargeoff.py"
  "analysis/vintage-vs-industry/analyze.py"
  "analysis/survival/km_competing_risks.py"
  "analysis/geography/analyze_geography.py"
  "analysis/acquisition-subset/analyze_acquisition.py"
  "analysis/severity/analyze_severity.py"
  "analysis/required-return/required_return_model.py"
  "analysis/wisconsin/analyze_wisconsin.py"
  "analysis/hazard-model/fit_hazard.py"
  "analysis/lenders/analyze_lenders.py"
  "analysis/lender-fe/fit_lender_fe.py"
  "analysis/sector-vintage/fit_sector_vintage.py"
  "analysis/rdd-guarantee/fit_rdd.py"
  "analysis/predictive/fit_predictive.py"
  "analysis/macro-hpi/fit_macro_hpi.py"
  "analysis/program-504/analyze_504.py"
  "analysis/ppp-linkage/fit_ppp_linkage.py"
  "analysis/macro-mechanism/fit_macro_mechanism.py"
  "analysis/macro-triplediff/fit_macro_triplediff.py"
  "analysis/macro-variance/fit_macro_variance.py"
  "analysis/underwriting-proxy/fit_underwriting_proxy.py"
  "analysis/macro-stress/fit_macro_stress.py"
  "analysis/external-validation/validate.py"
  "analysis/required-return/c5_benchmark.py"
  "analysis/entity-resolution-fl/fit_fl_c4.py"
  "analysis/arra-did/fit_arra_did.py"
  "analysis/hazard-tvc/fit_hazard_tvc.py"
  "analysis/survival-ml/fit_survival_ml.py"
  "analysis/fine-gray/fit_fine_gray.py"
  "analysis/dml-hetfx/fit_dml.py"
  "analysis/sensitivity/fit_sensitivity.py"
  "analysis/bds-benchmark/fetch_bds.py"
  "analysis/bds-benchmark/fit_bds_benchmark.py"
  "analysis/frailty-hazard/fit_frailty.py"
  "analysis/bartik-iv/fetch_cbp.py"
  "analysis/bartik-iv/fit_bartik.py"
  "analysis/entity-resolution-tx/fit_tx_c4.py"
)

hash_csvs() { find analysis -name '*.csv' -type f | sort | xargs shasum -a 256; }

fail=0
for s in "${SCRIPTS[@]}"; do
  echo "[verify] $s"
  "$PY" "$s" >/dev/null 2>&1 || { echo "  RUN FAILED: $s"; fail=1; continue; }
  h1="$(hash_csvs)"
  "$PY" "$s" >/dev/null 2>&1 || { echo "  RERUN FAILED: $s"; fail=1; continue; }
  h2="$(hash_csvs)"
  if [ "$h1" = "$h2" ]; then echo "  OK (CSV outputs stable)"; else echo "  MISMATCH after rerun"; fail=1; fi
done

if [ "$fail" -eq 0 ]; then echo "[verify] PASS — all analysis outputs reproduce."; else echo "[verify] FAIL"; fi
exit "$fail"
