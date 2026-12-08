"""Stage 3 training stub — full train only after Stage1 pass; kill gates + ledger helper."""
from __future__ import annotations
import json, os, sys
from pathlib import Path

ROOT4B = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT4B))
from ledger import record_verdict_and_shutdown, append_telemetry


def main():
    stage1 = Path(os.environ.get('PHASE4B_OUT', ROOT4B / 'stage1')) / 'stage1_receipt.json'
    if not stage1.is_file() or not json.loads(stage1.read_text()).get('passed'):
        record_verdict_and_shutdown(
            'DEAD_END',
            hypothesis='Stage3 train requires Stage1 pass',
            root_cause='stage1_receipt missing or passed=false',
            do_not_repeat='Do not start Stage3 without Stage1 matched-budget pass',
            revisit_when='Stage1 gates all true on frozen internal_dev_32',
            stage='stage3',
            pod_id=os.environ.get('PHASE4B_POD_ID'),
        )
        raise SystemExit(2)
    # Real training loops live in train.py (forked); this entry enforces the gate.
    append_telemetry(dict(stage='stage3', event='launch_authorized'))
    print('Stage3 authorized — invoke train.py with measured step budget', flush=True)


if __name__ == '__main__':
    main()
