#!/bin/bash
# Run every check of this repository that needs Python only.
#
#   bash scripts/check_all.sh
#
# The script stops at the first failing check. It starts no prover.
# The checks need Python 3.11 or later. Set PYTHON to choose an interpreter,
# for example PYTHON=python3.12 bash scripts/check_all.sh.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.."
PYTHON="${PYTHON:-python3}"
"$PYTHON" -B scripts/verify_evidence.py
"$PYTHON" -B scripts/recompute_paper_numbers.py | tail -1
"$PYTHON" -B scripts/recompute_validation_numbers.py --check validation/expected_counts.tsv
"$PYTHON" -B scripts/count_comparisons.py --check validation/expected_comparisons.tsv
"$PYTHON" -B scheduler/lemma2/check_premises.py | tail -1
"$PYTHON" -B scripts/check_model_hashes.py
"$PYTHON" -B scripts/check_kudos_models.py
"$PYTHON" -B corpus/recompute_morio.py
"$PYTHON" -B exporter/index_regression.py
"$PYTHON" -B validation/linear_followup/check_instrumentation.py | tail -1
"$PYTHON" -B validation/V2-random/public_derivation_followup/rerun_validation_binary/compare_runs.py --no-write | tail -1
"$PYTHON" -B validation/common/compare_runs.py validation/V1-families/reveal_followup --no-write | tail -1
"$PYTHON" -B validation/common/compare_runs.py validation/V1-families/public_derivation_followup --no-write | tail -1
"$PYTHON" -B validation/monotonic_rerun/compare_rerun.py --no-write | tail -1
"$PYTHON" -B validation/linear_followup/gsverif_probe/check_probe.py | tail -1
echo "All checks of scripts/check_all.sh passed."
