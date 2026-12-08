"""Shared research-ledger writer and Runpod shutdown verifier for Phase 4B."""
from __future__ import annotations
import json
import os
import traceback
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECT = Path('/Volumes/pics/kaggle/oil')
LEDGER = ROOT / 'research_ledger.json'
TELEMETRY = ROOT / 'telemetry.jsonl'
DOCS = PROJECT / 'docs'


def _utc():
    return datetime.now(timezone.utc).isoformat()


def _atomic(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + '.partial')
    tmp.write_text(json.dumps(obj, indent=2, allow_nan=False, sort_keys=True))
    tmp.replace(path)


def append_telemetry(record: dict):
    record = dict(record)
    record.setdefault('utc', _utc())
    TELEMETRY.parent.mkdir(parents=True, exist_ok=True)
    with TELEMETRY.open('a') as f:
        f.write(json.dumps(record, allow_nan=False) + '\n')
    print(json.dumps({'telemetry': record.get('stage'), 'verdict': record.get('verdict'), 'utc': record['utc']}, allow_nan=False), flush=True)


def update_ledger(entry: dict):
    history = []
    if LEDGER.is_file():
        history = json.loads(LEDGER.read_text())
        if isinstance(history, dict):
            history = history.get('entries', [history])
    history.append(entry)
    _atomic(LEDGER, {'updated_utc': _utc(), 'entries': history})


def append_docs(verdict: str, markdown: str):
    target = DOCS / ('strategies.md' if verdict in ('SUCCESS', 'PARTIAL_WIN') else 'dead-ends.md')
    stamp = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    block = f"\n\n## Phase 4B Curve2Former v2 · {stamp} · {verdict}\n\n{markdown.rstrip()}\n"
    with target.open('a') as f:
        f.write(block)
    return str(target)


def stop_pod_and_verify(pod_id: str | None = None):
    """Stop via Runpod MCP/API if a pod id is known; always return a receipt."""
    pod_id = pod_id or os.environ.get('PHASE4B_POD_ID')
    receipt = {'pod_id': pod_id, 'action': None, 'desiredStatus': None, 'utc': _utc()}
    if not pod_id:
        receipt['action'] = 'skipped_no_pod_id'
        return receipt
    try:
        # Prefer local runpodctl if present; otherwise leave for supervise hook.
        import subprocess
        subprocess.check_call(['runpodctl', 'stop', 'pod', pod_id], timeout=120)
        receipt['action'] = 'runpodctl_stop'
        out = subprocess.check_output(['runpodctl', 'get', 'pod', pod_id, '-o', 'json'], text=True, timeout=60)
        info = json.loads(out) if out.strip().startswith('{') else {'raw': out}
        receipt['desiredStatus'] = info.get('desiredStatus') or info.get('desired_status')
        receipt['readback'] = info
    except Exception as exc:
        receipt['action'] = 'failed'
        receipt['error'] = repr(exc)
        receipt['traceback'] = traceback.format_exc()
    return receipt


def record_verdict_and_shutdown(
    verdict: str,
    *,
    hypothesis: str,
    root_cause: str,
    do_not_repeat: str,
    revisit_when: str,
    metrics: dict | None = None,
    stage: str = 'unknown',
    pod_id: str | None = None,
    docs_body: str | None = None,
):
    """Single abort/success path: ledger + docs + optional pod stop + EXITED verify."""
    assert verdict in {
        'SUCCESS', 'PARTIAL_WIN', 'REGRESSION_CROWDED', 'INCONCLUSIVE', 'DEAD_END',
        'NMS_OFF', 'STAGE_PASS',
    }, verdict
    entry = {
        'verdict': verdict,
        'stage': stage,
        'hypothesis': hypothesis,
        'root_cause': root_cause,
        'do_not_repeat': do_not_repeat,
        'revisit_when': revisit_when,
        'metrics': metrics or {},
        'utc': _utc(),
    }
    update_ledger(entry)
    append_telemetry({'stage': stage, 'verdict': verdict, 'metrics': metrics or {}})
    body = docs_body or (
        f"- Hypothesis: {hypothesis}\n"
        f"- Root cause: {root_cause}\n"
        f"- Do NOT repeat: {do_not_repeat}\n"
        f"- Revisit when: {revisit_when}\n"
        f"- Metrics: `{json.dumps(metrics or {}, allow_nan=False)}`\n"
    )
    docs_path = None
    if verdict in ('SUCCESS', 'PARTIAL_WIN', 'DEAD_END', 'REGRESSION_CROWDED', 'INCONCLUSIVE'):
        docs_path = append_docs(verdict if verdict in ('SUCCESS', 'PARTIAL_WIN') else 'DEAD_END', body)
    shutdown = stop_pod_and_verify(pod_id)
    result = {'entry': entry, 'docs_path': docs_path, 'shutdown': shutdown}
    _atomic(ROOT / 'last_verdict.json', result)
    print(json.dumps({'record_verdict_and_shutdown': result}, allow_nan=False, indent=2), flush=True)
    return result
