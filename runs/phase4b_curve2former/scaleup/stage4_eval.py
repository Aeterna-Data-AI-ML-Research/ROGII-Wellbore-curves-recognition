"""Stage 4: coarse threshold OP on internal_dev_32, then one calib_60 eval + ledger verdict."""
from __future__ import annotations
import json, os, sys
from pathlib import Path
import numpy as np

ROOT4B = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT4B))
from ledger import record_verdict_and_shutdown, append_telemetry

THRESH_GRID = [(a, b) for a in (0.40, 0.50, 0.60) for b in (0.40, 0.50, 0.60)]
TRACK_B = 0.77394
CROWDED5_4A = 0.82976


def pick_op(grid_rows, ref_040):
    """Freeze OP on internal_dev_32 with zero whole-well match-collapse vs 0.40/0.40."""
    best = None
    for row in grid_rows:
        # row: {cls, vis, overall_pq, wells:[{well, matched, ...}]}
        collapses = []
        for w in row['wells']:
            ref = next(r for r in ref_040['wells'] if r['well'] == w['well'])
            if ref['matched'] > 0 and w['matched'] == 0:
                collapses.append(w['well'])
        if collapses:
            continue
        key = (row['overall_pq'], -abs(row['cls'] - 0.5) - abs(row['vis'] - 0.5))
        if best is None or key > best[0]:
            best = (key, row)
    return None if best is None else best[1]


def classify(overall, ci_lo, crowded5, crowded5_4a=CROWDED5_4A, track_b=TRACK_B):
    if overall > track_b and ci_lo > 0 and crowded5 >= crowded5_4a - 0.02:
        return 'SUCCESS'
    if crowded5 >= 0.75 and crowded5 >= crowded5_4a - 0.05 and overall <= track_b:
        return 'PARTIAL_WIN'
    if overall > track_b and crowded5 < crowded5_4a - 0.02:
        return 'REGRESSION_CROWDED'
    if ci_lo <= 0 <= (overall - track_b):
        return 'INCONCLUSIVE'
    return 'DEAD_END'


def bootstrap_ci(per_well, n=20000, seed=0):
    rng = np.random.default_rng(seed)
    arr = np.asarray(per_well, dtype=float)
    # Preserve batch strata if provided as (batch, pq) pairs — here flat wells OK for stub.
    means = []
    for _ in range(n):
        idx = rng.integers(0, len(arr), size=len(arr))
        means.append(arr[idx].mean())
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(lo), float(hi)


def main():
    path = Path(os.environ.get('PHASE4B_CALIB_METRICS', ROOT4B / 'stage4_calib_metrics.json'))
    grid_path = Path(os.environ.get('PHASE4B_THRESH_GRID', ROOT4B / 'stage4_thresh_grid.json'))

    if grid_path.is_file():
        grid = json.loads(grid_path.read_text())
        ref = next(r for r in grid['rows'] if r['cls'] == 0.40 and r['vis'] == 0.40)
        op = pick_op(grid['rows'], ref)
        side = next(r for r in grid['rows'] if r['cls'] == 0.50 and r['vis'] == 0.50)
        (ROOT4B / 'stage4_primary_op.json').write_text(json.dumps(dict(primary=op, untuned_050=side), indent=2))
        append_telemetry(dict(stage='stage4_op', primary=op, untuned_050=side))

    if not path.is_file():
        print('No calib metrics yet — Stage4 waits for Stage3 checkpoint eval', flush=True)
        raise SystemExit(0)

    metrics = json.loads(path.read_text())
    if 'ci95' not in metrics and 'per_well_pq' in metrics:
        lo, hi = bootstrap_ci(metrics['per_well_pq'])
        metrics['ci95'] = [lo - TRACK_B, hi - TRACK_B]  # Δ vs Track B
        metrics['overall_pq'] = float(np.mean(metrics['per_well_pq']))
    verdict = classify(
        metrics['overall_pq'],
        metrics['ci95'][0],
        metrics['crowded5_pq'],
        crowded5_4a=metrics.get('crowded5_4a', CROWDED5_4A),
        track_b=metrics.get('track_b', TRACK_B),
    )
    append_telemetry(dict(stage='stage4', verdict=verdict, metrics={k: metrics[k] for k in metrics if k != 'per_well_pq'}))
    record_verdict_and_shutdown(
        verdict,
        hypothesis='Standalone Curve2Former v2 vs Track B 0.77394 on calib_60',
        root_cause=metrics.get('root_cause', verdict),
        do_not_repeat=metrics.get('do_not_repeat', 'See phase4b report'),
        revisit_when=metrics.get('revisit_when', 'New architecture or loss'),
        metrics=metrics,
        stage='stage4',
        pod_id=os.environ.get('PHASE4B_POD_ID'),
    )
    report = ROOT4B.parents[1] / 'docs' / 'phase4b-curve2former-report.md'
    report.write_text(
        f"# Phase 4B Curve2Former v2 report\n\nVerdict: **{verdict}**\n\n"
        f"Primary comparator: Track B `{TRACK_B}`. Crowded-5 4A wall `{CROWDED5_4A}`.\n\n"
        f"```json\n{json.dumps(metrics, indent=2)}\n```\n"
    )
    print('VERDICT', verdict, flush=True)


if __name__ == '__main__':
    main()
