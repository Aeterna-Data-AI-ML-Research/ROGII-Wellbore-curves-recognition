#!/bin/bash
set -euo pipefail
export PYTHONPATH=/tmp/phase4b:/workspace/rogii/track-ab:/workspace/rogii/phase1c:/workspace/rogii/phase1b:/workspace/rogii/scripts:${PYTHONPATH:-}
export ROGII_PROJECT=/workspace/rogii
export PHASE4B_OUT=/tmp/phase4b-results
export CURVE4_CACHE=/workspace/rogii/curve4a1-shards
mkdir -p "$PHASE4B_OUT"
cd /tmp/phase4b/scaleup
/opt/phase4a/bin/python -u stage1_remote.py 2>&1 | tee "$PHASE4B_OUT/stage1.log"
echo $? > "$PHASE4B_OUT/exit-code"
