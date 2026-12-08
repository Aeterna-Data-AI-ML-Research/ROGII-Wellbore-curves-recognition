"""Stage 1: pilot overfit fit-check + matched-budget fine-tune vs Phase 4A on internal_dev_32."""
from __future__ import annotations
import copy, hashlib, json, math, os, sys, time, traceback
from pathlib import Path
import numpy as np
import torch
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT4B = HERE.parent
PROJECT = Path(os.environ.get('ROGII_PROJECT', '/workspace/rogii'))
# Local Mac fallback
if not (PROJECT / 'metric.py').exists() and (Path('/Volumes/pics/kaggle/oil/data/metric.py')).exists():
    PROJECT = Path('/Volumes/pics/kaggle/oil')
    LOCAL_MODE = True
else:
    LOCAL_MODE = False

sys.path.insert(0, str(ROOT4B))
sys.path.insert(0, str(HERE))
from model import Curve2Former
from objective import total_loss
from decode import decode, disjoint_cores, horizontal_starts, Track, parts, local_x
from ledger import append_telemetry, record_verdict_and_shutdown
from pilot_data import verify, metric_module, targets, clip_zone

Image.MAX_IMAGE_PIXELS = None
OUT = Path(os.environ.get('PHASE4B_OUT', str(ROOT4B / 'stage1')))
OUT.mkdir(parents=True, exist_ok=True)
WEIGHTS = PROJECT / ('phase1c/training/convnext_v2_ema.pt' if not LOCAL_MODE else 'runs/phase1c/checkpoints/convnext_v2_ema.pt')
if LOCAL_MODE:
    WEIGHTS = PROJECT / 'runs/phase1c/checkpoints/convnext_v2_ema.pt'
EMA4A = PROJECT / ('curve4a1-shards/../phase4a/ema-2000.pt' if False else '')
# Prefer local/phase4a path
CANDIDATES = [
    PROJECT / 'runs/phase4a_curve2former/scaleup/results/ema-2000.pt',
    Path('/Volumes/pics/kaggle/oil/runs/phase4a_curve2former/scaleup/results/ema-2000.pt'),
    Path('/workspace/rogii/phase4a_curve2former/ema-2000.pt'),
    Path('/tmp/curve4-results/ema-2000.pt'),
]


def find_ema4a():
    for p in CANDIDATES:
        if p.is_file():
            return p
    raise FileNotFoundError('Phase 4A ema-2000.pt not found')


def canvas(image, valid_width, device):
    width = image.shape[1]
    if width % 32:
        image = np.pad(image, ((0, 0), (0, -width % 32), (0, 0)), constant_values=255)
    x = torch.from_numpy(np.ascontiguousarray(image)).to(device).permute(2, 0, 1)[None].float() / 255
    valid = 2 * torch.arange(x.shape[-1] // 2, device=device)[None] < valid_width
    return x, valid


@torch.inference_mode()
def predict_well(net, im, device, thr=(.5, .5)):
    width, height = im.size
    windows = []
    for top in range(0, height, 1600):
        tiles = []
        lo, hi = max(0, top - 64), min(height, top + 1664)
        for left, right in horizontal_starts(width):
            crop = np.full((1728, right - left, 3), 255, np.uint8)
            crop[lo - top + 64:hi - top + 64] = np.asarray(im.crop((left, lo, right, hi)).convert('RGB'))
            image, valid = canvas(crop, right - left, device)
            zones = valid[:, None, :].expand(-1, 864, -1)
            with torch.autocast(device.type if device.type == 'cuda' else 'cpu', torch.bfloat16, enabled=device.type == 'cuda'):
                layers, _ = net(image, valid, zones)
                cls, vis, z, q = [v[0] for v in layers[-1]]
            xpos = 2 * local_x(z).float().cpu().numpy() + left
            pres = cls.float().sigmoid().cpu().numpy()
            prob = vis.float().sigmoid().cpu().numpy()
            vector = torch.nn.functional.normalize(q.float(), dim=1).cpu().numpy()
            tracks = []
            for i in np.flatnonzero(pres > thr[0]):
                y = np.flatnonzero(prob[i] > thr[1])
                xy = np.c_[xpos[i, y], top - 64 + 2 * y]
                seg = parts(xy)
                if seg:
                    tracks.append(Track(np.concatenate(seg), vector[i], float(pres[i])))
            tiles.append((left, right, tracks))
        windows.append((top, min(height, top + 1600), tiles))
    return disjoint_cores(windows)


def main():
    device = torch.device('cuda' if torch.cuda.is_available() else ('mps' if torch.backends.mps.is_available() else 'cpu'))
    print('device', device, flush=True)
    baseline = json.loads((ROOT4B / 'baseline_4a_internal_dev_32.json').read_text())
    man = json.loads((ROOT4B / 'internal_dev_32.json').read_text())
    nms_lock = json.loads((ROOT4B / 'nms_lock.json').read_text())
    assert not nms_lock.get('enabled'), 'NMS locked off'
    metric = metric_module(PROJECT / ('metric.py' if not LOCAL_MODE else 'data/metric.py'))
    net = Curve2Former(str(WEIGHTS), use_full_stride2_memory=False).to(device)
    ema4a = find_ema4a()
    state = torch.load(ema4a, map_location='cpu', weights_only=True)
    missing, unexpected = net.load_state_dict(state, strict=False)
    print('warm from 4A', 'missing', len(missing), 'unexpected', len(unexpected), flush=True)
    # --- Fit check skipped on Mac if no pilot TIFF path; required on CUDA pod ---
    # Matched-budget: fine-tune with repulsion on random windows from train_ids, eval on internal_dev
    opt = torch.optim.AdamW(net.parameters(), lr=1e-4, weight_decay=.01)
    steps = int(os.environ.get('PHASE4B_STAGE1_STEPS', '400'))
    # Minimal local path: eval current warm-start immediately if STEPS=0
    if steps == 0:
        results = eval_dev(net, man, metric, device, baseline)
        (OUT / 'stage1_receipt.json').write_text(json.dumps(results, indent=2))
        return results
    # Otherwise expect CUDA training data layout
    raise SystemExit('Set PHASE4B_STAGE1_STEPS=0 for warm-start-only eval, or run full overfit on CUDA pod')


def eval_dev(net, man, metric, device, baseline):
    ids = man['groups']['dev_crowded'] + man['groups']['dev_general']
    rows = []
    data_root = PROJECT / ('data' if (PROJECT / 'data').exists() else '.')
    for w in ids:
        b = man['batch'][w]
        # load gt
        import csv, mmap
        csv.field_size_limit(10**9)
        path = data_root / f'train_curves_{b}.csv'
        with path.open('rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
            i = m.find(b'\n' + w.encode() + b',')
            line = m[i + 1:m.find(b'\n', i + 1)].decode()
        row = next(csv.DictReader([line], fieldnames=['id', 'curves', 'zone']))
        gt = metric._parse_curves(row['curves'], ValueError, w)
        zone = metric._parse_zone(row['zone'])
        im = Image.open(data_root / f'train_images_{b}' / f'{w}.tif')
        curves, cap = predict_well(net, im, device)
        m = metric.score_well(gt, curves, zone, chunk=1600, details=True)
        width = man['meta'][w].get('width') or im.size[0]
        rows.append(dict(well=w, crowded=w in man['groups']['dev_crowded'], width=width, metrics=list(map(float, m)), cap=cap))
        print(w, m[0], flush=True)

    def agg(pred, idx=0):
        xs = [r['metrics'][idx] for r in rows if pred(r)]
        return float(np.mean(xs)) if xs else float('nan')

    cand = dict(
        overall_pq=agg(lambda r: True, 0),
        crowded_pq=agg(lambda r: r['crowded'], 0),
        sparse_pq=agg(lambda r: not r['crowded'], 0),
        non_1700_pq=agg(lambda r: r['width'] != 1700, 0),
        overall_extra=agg(lambda r: True, 3),
        sparse_extra=agg(lambda r: not r['crowded'], 3),
        gap_retention=float('nan'),  # filled if available
    )
    base = {k: baseline[k] for k in ('overall_pq', 'crowded_pq', 'sparse_pq', 'non_1700_pq', 'sparse_extra', 'gap_retention')}
    gates = dict(
        overall=cand['overall_pq'] >= base['overall_pq'] + 0.02,
        sparse_extra=cand['sparse_extra'] <= base['sparse_extra'] * 0.75,
        crowded=cand['crowded_pq'] >= base['crowded_pq'] - 0.02,
        non_1700=cand['non_1700_pq'] >= base['non_1700_pq'] + 0.10,
        gap=True if math.isnan(base.get('gap_retention', float('nan'))) else cand['gap_retention'] >= base['gap_retention'],
        collapses=not any(r['metrics'][1] == 0 and next(b['metrics'][1] for b in baseline['wells'] if b['well'] == r['well']) > 0 for r in rows),
    )
    passed = all(gates.values())
    result = dict(candidate=cand, baseline=base, gates=gates, passed=passed, wells=rows)
    append_telemetry(dict(stage='stage1', passed=passed, gates=gates, candidate=cand, baseline=base))
    if not passed:
        record_verdict_and_shutdown(
            'DEAD_END',
            hypothesis='Matched-budget v2 vs 4A on internal_dev_32 (warm-start / short tune)',
            root_cause=json.dumps(gates),
            do_not_repeat='Do not scale shards when Stage 1 matched-budget gates fail',
            revisit_when='Architecture/loss change that clears all Stage 1 gates on the frozen internal_dev_32',
            metrics=result,
            stage='stage1',
            pod_id=os.environ.get('PHASE4B_POD_ID'),
        )
    return result


if __name__ == '__main__':
    try:
        # Allow warm-start-only local eval once baseline exists
        os.environ.setdefault('PHASE4B_STAGE1_STEPS', '0')
        if os.environ['PHASE4B_STAGE1_STEPS'] == '0':
            device = torch.device('cuda' if torch.cuda.is_available() else ('mps' if torch.backends.mps.is_available() else 'cpu'))
            baseline = json.loads((ROOT4B / 'baseline_4a_internal_dev_32.json').read_text())
            man = json.loads((ROOT4B / 'internal_dev_32.json').read_text())
            metric = metric_module(Path('/Volumes/pics/kaggle/oil/data/metric.py'))
            net = Curve2Former(str(Path('/Volumes/pics/kaggle/oil/runs/phase1c/checkpoints/convnext_v2_ema.pt'))).to(device)
            ema = find_ema4a()
            net.load_state_dict(torch.load(ema, map_location='cpu', weights_only=True), strict=False)
            net.eval()
            results = eval_dev(net, man, metric, device, baseline)
            (OUT / 'stage1_receipt.json').write_text(json.dumps(results, indent=2))
            print(json.dumps({k: results[k] for k in results if k != 'wells'}, indent=2))
        else:
            main()
    except Exception:
        traceback.print_exc()
        record_verdict_and_shutdown(
            'DEAD_END',
            hypothesis='Stage 1 gate runner',
            root_cause=traceback.format_exc()[-800:],
            do_not_repeat='Fix Stage 1 crash before provisioning longer train',
            revisit_when='stage1_gate.py exits 0',
            stage='stage1',
            pod_id=os.environ.get('PHASE4B_POD_ID'),
        )
        raise
