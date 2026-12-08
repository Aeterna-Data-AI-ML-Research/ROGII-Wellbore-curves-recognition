"""Stage 0b: decode-only lateral NMS on frozen Phase 4A Metal calib polylines."""
from __future__ import annotations
import gzip, json, csv, mmap, sys
from pathlib import Path
import numpy as np  # used throughout

PROJECT = Path('/Volumes/pics/kaggle/oil')
HERE = Path(__file__).resolve().parent
CALIB = PROJECT / 'runs/untested-levers-2026-12/router/c2f/calib'
sys.path.insert(0, str(HERE))
from nms import lateral_nms, fixture_3px_seam_ok, Track
from pilot_data import metric_module
from ledger import append_telemetry, record_verdict_and_shutdown

csv.field_size_limit(sys.maxsize)
M = metric_module(PROJECT / 'data/metric.py')


def decode_encoded(values):
    """Inverse of runtime.encode integer polyline list with None gaps."""
    curves = []
    for curve in values:
        parts, cur = [], []
        for p in curve:
            if p is None:
                if len(cur) >= 2:
                    parts.append(np.asarray(cur, float))
                cur = []
            else:
                cur.append(p)
        if len(cur) >= 2:
            parts.append(np.asarray(cur, float))
        if parts:
            curves.append(parts)
    return curves


def load_gt(w, b):
    path = PROJECT / 'data' / f'train_curves_{b}.csv'
    with path.open('rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
        i = m.find(b'\n' + w.encode() + b',')
        assert i >= 0
        end = m.find(b'\n', i + 1)
        line = m[i + 1:end if end != -1 else len(m)].decode()
    row = next(csv.DictReader([line], fieldnames=['id', 'curves', 'zone']))
    return M._parse_curves(row['curves'], ValueError, w), M._parse_zone(row['zone'])


def curves_to_tracks(curves):
    tracks = []
    for i, curve in enumerate(curves):
        pts = np.concatenate([np.asarray(p, float) for p in curve if len(p) >= 2])
        if len(pts) < 2:
            continue
        tracks.append(Track(pts, np.eye(8)[i % 8], 1.0 - i * 1e-6))
    return tracks


def tracks_to_curves(tracks):
    from decode import parts
    out = []
    for t in tracks:
        ps = parts(t.xy)
        if ps:
            out.append(ps)
    return out


def main():
    assert fixture_3px_seam_ok(), '3px seam fixture failed'
    part = json.loads((PROJECT / 'runs/phase1b/linker_partition.json').read_text())
    calib = list(part['calib_60'])
    batches = json.loads((PROJECT / 'runs/event-v3/shards/splits.json').read_text())['batch']
    # Calib wells are not in train batch map — use calib-backup path batches from metal files
    rows = []
    promoted = True
    for w in calib:
        gz = CALIB / f'{w}.json.gz'
        if not gz.is_file():
            continue
        rec = json.loads(gzip.open(gz, 'rt').read())
        b = rec['batch']
        gt, zone = load_gt(w, b)
        curves = decode_encoded(rec['curves'])
        base = M.score_well(gt, curves, zone, chunk=1600, details=True)
        tracks = curves_to_tracks(curves)
        kept = lateral_nms(tracks)
        nms_curves = tracks_to_curves(kept)
        after = M.score_well(gt, nms_curves, zone, chunk=1600, details=True)
        row = dict(
            well=w, batch=b,
            before=list(map(float, base)), after=list(map(float, after)),
            n_before=len(curves), n_after=len(nms_curves),
            delta_pq=float(after[0] - base[0]),
            delta_extra=float(after[3] - base[3]),
            delta_matched=float(after[1] - base[1]),
            delta_missed=float(after[2] - base[2]),
        )
        rows.append(row)
        print(w, f"pq {base[0]:.4f}->{after[0]:.4f}", f"extra {base[3]:.2f}->{after[3]:.2f}", flush=True)
    assert rows, 'No calib polylines found'
    mean_dpq = float(np.mean([r['delta_pq'] for r in rows]))
    mean_dextra = float(np.mean([r['delta_extra'] for r in rows]))
    mean_dmatch = float(np.mean([r['delta_matched'] for r in rows]))
    # Promote only if PQ improves (or holds) and extras drop without match collapse
    collapses = sum(1 for r in rows if r['after'][1] == 0 and r['before'][1] > 0)
    promoted = mean_dpq >= -1e-4 and mean_dextra <= 0 and collapses == 0 and mean_dmatch >= -0.05
    # Stricter: require nonnegative mean PQ gain for promotion
    if mean_dpq < 0:
        promoted = False
    out = dict(
        stage='stage0b',
        fixture_3px=True,
        n_wells=len(rows),
        mean_delta_pq=mean_dpq,
        mean_delta_extra=mean_dextra,
        mean_delta_matched=mean_dmatch,
        collapses=collapses,
        promoted=promoted,
        wells=rows,
    )
    (HERE / 'stage0b_nms_receipt.json').write_text(json.dumps(out, indent=2))
    append_telemetry(out)
    if not promoted:
        record_verdict_and_shutdown(
            'NMS_OFF',
            hypothesis='Decode-only lateral NMS on frozen 4A calib',
            root_cause=f'NMS not promoted: mean_dpq={mean_dpq:.5f} mean_dextra={mean_dextra:.5f} collapses={collapses}',
            do_not_repeat='Do not enable whole-track lateral NMS for Stage 1–4 when calib replay drops PQ (often merges braided identities)',
            revisit_when='A fragment-level or score-gated decode rule improves PQ and cuts extras without match loss',
            metrics=dict(mean_delta_pq=mean_dpq, mean_delta_extra=mean_dextra, promoted=False, collapses=collapses),
            stage='stage0b',
        )
    else:
        append_telemetry(dict(stage='stage0b', verdict='NMS_ON', mean_delta_pq=mean_dpq))
    print('PROMOTED' if promoted else 'NMS_OFF', json.dumps({k: out[k] for k in out if k != 'wells'}, indent=2))
    (HERE / 'nms_lock.json').write_text(json.dumps(dict(enabled=promoted, max_dist=2.0, min_overlap=0.60), indent=2))
    return out


if __name__ == '__main__':
    main()
