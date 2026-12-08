#!/usr/bin/env bash
set -eu -o pipefail
export ROGII_PROJECT=/workspace/rogii
export CURVE4_CACHE=/workspace/rogii/curve4a1-shards
export CURVE4_OUT=/tmp/curve4-results
export PYTHONPATH=/workspace/rogii/track-ab:/workspace/rogii/phase1c:/workspace/rogii/phase1b:/workspace/rogii/scripts
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 MKL_NUM_THREADS=1
cd /tmp/curve4-code/scaleup
mkdir -p "$CURVE4_OUT"
trap 'result=$?; echo "$result" > "$CURVE4_OUT"/exit.new; mv "$CURVE4_OUT"/exit.new "$CURVE4_OUT"/exit-code' EXIT
(cd "$CURVE4_CACHE" && sha256sum --quiet -c shard-sha256.txt)
echo "Verified all 1,232 input archive hashes"
/opt/phase4a/bin/python -Bu train.py
# The Mac stages data concurrently after the training gate passes.
while [[ ! -f /tmp/curve4-test/ready.json ]]; do
  if [[ -e /tmp/curve4-test/failed ]]; then echo "Test input staging failed" >&2; exit 31; fi
  sleep 15
done
export CURVE4_TEST=/tmp/curve4-test
/opt/phase4a/bin/python -Bu inference.py
