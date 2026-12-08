"""Score frozen Phase 4A EMA-2000 on carved internal_dev_32 (MPS). Anchors Stage 1/3 gates."""
from __future__ import annotations
import hashlib, json, csv, mmap, sys, time
from pathlib import Path
import numpy as np
import torch
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
PROJECT = Path('/Volumes/pics/kaggle/oil')
HERE = Path(__file__).resolve().parent
P4A = PROJECT / 'runs/phase4a_curve2former'
sys.path.insert(0, str(P4A))
sys.path.insert(0, str(P4A / 'scaleup'))
from model import Curve2Former
from decode import Track, parts, local_x, disjoint_cores, horizontal_starts

DEV = 'mps' if torch.backends.mps.is_available() else 'cpu'
WEIGHTS = PROJECT / 'runs/phase1c/checkpoints/convnext_v2_ema.pt'
CKPT = P4A / 'scaleup/results/ema-2000.pt'
CKPT_SHA = 'dc9e0215b1bcc56c9e73359313088481a25a658a66a0bc1c82124c746d202fb5'
THRESH = (.50, .50)
PARTIAL = HERE / 'baseline_4a_internal_dev_32.partial.json'
FINAL = HERE / 'baseline_4a_internal_dev_32.json'


def load_net():
    with CKPT.open('rb') as f:
        assert hashlib.file_digest(f, 'sha256').hexdigest() == CKPT_SHA
    net = Curve2Former(WEIGHTS)
    net.load_state_dict(torch.load(CKPT, weights_only=True, map_location='cpu'))
    return net.to(DEV).eval()


def canvas(image, valid_width):
    width = image.shape[1]
    assert width == valid_width
    if width % 32:
        image = np.pad(image, ((0, 0), (0, -width % 32), (0, 0)), constant_values=255)
    x = torch.from_numpy(np.ascontiguousarray(image)).to(DEV).permute(2, 0, 1)[None].float().div_(255)
    valid = 2 * torch.arange(x.shape[-1] // 2, device=x.device)[None, :] < valid_width
    return x, valid


@torch.inference_mode()
def predict(net, im):
    width, height = im.size
    windows = []
    for top in range(0, height, 1600):
        tiles = []
        lo = max(0, top - 64)
        hi = min(height, top + 1664)
        for left, right in horizontal_starts(width):
            crop = np.full((1728, right - left, 3), 255, np.uint8)
            crop[lo - top + 64:hi - top + 64] = np.asarray(im.crop((left, lo, right, hi)).convert('RGB'))
            image, valid = canvas(crop, right - left)
            zones = valid[:, None, :].expand(-1, 864, -1)
            layers, _ = net(image, valid, zones)
            cls, vis, z, q = [v[0] for v in layers[-1]]
            xpos = 2 * local_x(z).cpu().numpy() + left
            pres = cls.float().sigmoid().cpu().numpy()
            prob = vis.float().sigmoid().cpu().numpy()
            vector = torch.nn.functional.normalize(q.float(), dim=1).cpu().numpy()
            tracks = []
            ct, vt = THRESH
            for i in np.flatnonzero(pres > ct):
                y = np.flatnonzero(prob[i] > vt)
                xy = np.c_[xpos[i, y], top - 64 + 2 * y]
                seg = parts(xy)
                if seg:
                    tracks.append(Track(np.concatenate(seg), vector[i], float(pres[i])))
            tiles.append((left, right, tracks))
        windows.append((top, min(height, top + 1600), tiles))
    return disjoint_cores(windows)


def load_gt(w, b, metric):
    path = PROJECT / 'data' / f'train_curves_{b}.csv'
    with path.open('rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
        i = m.find(b'\n' + w.encode() + b',')
        assert i >= 0
        end = m.find(b'\n', i + 1)
        line = m[i + 1:end if end != -1 else len(m)].decode()
    row = next(__import__('csv').DictReader([line], fieldnames=['id', 'curves', 'zone']))
    return metric._parse_curves(row['curves'], ValueError, w), metric._parse_zone(row['zone'])


def gap_retention(gt, pred):
    def n_parts(curves):
        return sum(len(c) for c in curves)
    g = n_parts(gt)
    p = n_parts(pred)
    return dict(gt_parts=g, pred_parts=p, retention=p / g if g else 1.0)


def summarize(rows):
    def mean(key, pred=lambda r: True):
        xs = [r['metrics'][0] if key == 'pq' else r['metrics'][{'matched': 1, 'missed': 2, 'extra': 3}[key]] for r in rows if pred(r)]
        return float(np.mean(xs)) if xs else float('nan')
    return dict(
        overall_pq=mean('pq'),
        crowded_pq=mean('pq', lambda r: r['crowded']),
        sparse_pq=mean('pq', lambda r: not r['crowded']),
        non_1700_pq=mean('pq', lambda r: r['width'] != 1700),
        overall_extra=mean('extra'),
        sparse_extra=mean('extra', lambda r: not r['crowded']),
        crowded_extra=mean('extra', lambda r: r['crowded']),
        gap_retention=float(np.mean([r['gaps']['retention'] for r in rows])) if rows else float('nan'),
        wells=rows,
    )


def main():
    csv.field_size_limit(10**9)
    import importlib.util
    spec = importlib.util.spec_from_file_location('m', PROJECT / 'data/metric.py')
    metric = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(metric)
    man = json.loads((HERE / 'internal_dev_32.json').read_text())
    ids = man['groups']['dev_crowded'] + man['groups']['dev_general']
    done = {}
    if PARTIAL.is_file():
        prev = json.loads(PARTIAL.read_text())
        for r in prev.get('wells', []):
            done[r['well']] = r
        print(f'resume {len(done)}/32 from partial', flush=True)
    net = load_net()
    rows = []
    t0 = time.time()
    for i, w in enumerate(ids):
        if w in done:
            rows.append(done[w])
            print(f'{i+1}/32 {w} RESUME pq={done[w]["metrics"][0]:.4f}', flush=True)
            continue
        b = man['batch'][w]
        gt, zone = load_gt(w, b, metric)
        im = Image.open(PROJECT / 'data' / f'train_images_{b}' / f'{w}.tif')
        curves, cap = predict(net, im)
        m = metric.score_well(gt, curves, zone, chunk=1600, details=True)
        gaps = gap_retention(gt, curves)
        width = man['meta'][w].get('width') or im.size[0]
        crowded = w in man['groups']['dev_crowded']
        row = dict(
            well=w, batch=b, width=width, crowded=crowded, cap=cap,
            metrics=list(map(float, m)), gaps=gaps,
        )
        rows.append(row)
        done[w] = row
        PARTIAL.write_text(json.dumps(dict(wells=list(done.values()), n=len(done)), indent=2))
        print(f'{i+1}/32 {w} pq={m[0]:.4f} matched={m[1]:.2f} miss={m[2]:.2f} extra={m[3]:.2f} W={width}', flush=True)
    summary = summarize(rows)
    summary.update(dict(elapsed_sec=time.time() - t0, device=DEV, thresholds=list(THRESH), n_wells=len(rows)))
    FINAL.write_text(json.dumps(summary, indent=2))
    if PARTIAL.is_file():
        PARTIAL.unlink()
    print(json.dumps({k: summary[k] for k in summary if k != 'wells'}, indent=2), flush=True)
    return summary


if __name__ == '__main__':
    main()
