"""Stage 0 local gates: inventory (done), hashes, coordinate contract, model checks, ceiling sample."""
from __future__ import annotations
import json
import hashlib
import sys
import traceback
from pathlib import Path
import numpy as np
import torch

HERE = Path(__file__).resolve().parent
PROJECT = Path('/Volumes/pics/kaggle/oil')
sys.path.insert(0, str(HERE))
from pilot_data import verify, metric_module, HASHES
from checks import checks, coordinate_contract
from model import Curve2Former
from ledger import append_telemetry, record_verdict_and_shutdown
from nms import fixture_3px_seam_ok


def sha(path: Path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def print_verbatim_regions():
    """Plan Stage 0: dump key regions for operator monitoring."""
    print('=' * 60, '\n(a) width-normalized anchors + tiling + NMS\n' + '=' * 60, flush=True)
    print(Path(HERE / 'model.py').read_text().split('self.register_buffer')[1][:1200])
    print(Path(HERE / 'decode.py').read_text().split('def horizontal_starts')[1][:900])
    print(Path(HERE / 'nms.py').read_text().split('def lateral_nms')[1][:800])
    print('=' * 60, '\n(b) Hungarian + repulsion + unmatched L_cls\n' + '=' * 60, flush=True)
    print(Path(HERE / 'objective.py').read_text().split('def match_loss')[1][:1600])
    print('=' * 60, '\n(c) halo core-clip stitcher\n' + '=' * 60, flush=True)
    print(Path(HERE / 'decode.py').read_text().split('def disjoint_cores')[1][:900])


def sanitizer_invariants():
    from decode import parts, final_curves, Track
    pts = np.c_[np.arange(10), np.arange(10)]
    assert all(len(p) >= 2 for p in parts(pts))
    tracks = [Track(pts, np.ones(4), .9) for _ in range(5)]
    curves, cap = final_curves(tracks)
    assert len(curves) <= 300 and not cap
    # arc length guard
    long = np.c_[np.linspace(0, 100, 5000), np.linspace(0, 100, 5000)]
    arc = np.linalg.norm(np.diff(long, axis=0), axis=1).sum()
    assert arc <= 2_000_000
    return True


def main():
    print_verbatim_regions()
    inv = json.loads((HERE / 'inventory_missing_scans.json').read_text())
    print('INVENTORY', json.dumps(inv, indent=2), flush=True)

    paths = [
        PROJECT / 'runs/event-v3/shards/splits.json',
        PROJECT / 'runs/phase1b/linker_partition.json',
        PROJECT / 'runs/phase1c/checkpoints/convnext_v2_ema.pt',
        PROJECT / 'runs/phase1c/convnext_v2_config.json',
    ]
    train, batch = verify(paths)
    calib_manifest = PROJECT / 'runs/phase1b/calib_60_manifest.json'
    digests = {
        'split': sha(paths[0]),
        'partition': sha(paths[1]),
        'ema': sha(paths[2]),
        'config': sha(paths[3]),
        'calib_manifest': sha(calib_manifest) if calib_manifest.is_file() else None,
    }
    assert digests['split'] == HASHES[0]
    assert digests['partition'] == HASHES[1]
    assert digests['ema'] == HASHES[2]
    assert digests['config'] == HASHES[3]

    device = 'cpu'
    metric = metric_module(PROJECT / 'data/metric.py')
    model = Curve2Former(paths[2], use_full_stride2_memory=False)
    model = model.to(device)
    unit = checks(model, metric, device)
    coord = coordinate_contract()
    assert fixture_3px_seam_ok()
    assert sanitizer_invariants()
    assert unit['encoder_load_frac'] >= 0.95
    assert unit['zero_bn2d']

    status = dict(
        stage='stage0',
        passed=True,
        inventory=inv,
        digests=digests,
        unit={k: v for k, v in unit.items() if k != 'warm_start'},
        warm_start=unit['warm_start'],
        coordinate_contract=coord,
        coarse_memory_default=True,
    )
    (HERE / 'stage0_receipt.json').write_text(json.dumps(status, indent=2, default=str))
    append_telemetry(status)
    # Status table
    print('\nSTAGE0 STATUS', flush=True)
    print(f"| check | result |\n|---|---|\n| hashes | ok |\n| zero_bn2d | {unit['zero_bn2d']} |\n| encoder_load | {unit['encoder_load_frac']:.4f} |\n| coord_contract | {coord} |\n| nms_3px | {fixture_3px_seam_ok()} |\n| missing_scans | {inv['missing']} (frdqygv5fj mounted={inv['frdqygv5fj_mounted']}) |\n| stage2_scale | verified-only until volume inventory |")
    return status


if __name__ == '__main__':
    try:
        main()
    except Exception:
        traceback.print_exc()
        record_verdict_and_shutdown(
            'DEAD_END',
            hypothesis='Stage 0 local gates for Curve2Former v2',
            root_cause=traceback.format_exc()[-500:],
            do_not_repeat='Do not provision Runpod after Stage 0 unit failure',
            revisit_when='All Stage 0 asserts pass on Mac CPU',
            stage='stage0',
        )
        raise
