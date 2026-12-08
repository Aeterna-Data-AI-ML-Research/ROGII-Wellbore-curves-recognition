"""GT round-trip ceiling on carved internal_dev_32 using TIFF-header widths."""
from __future__ import annotations
import csv, json, mmap, sys
from pathlib import Path
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
PROJECT = Path('/Volumes/pics/kaggle/oil')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from pilot_data import targets, metric_module

csv.field_size_limit(sys.maxsize)
M = metric_module(PROJECT / 'data/metric.py')


def load_curves(w, b):
    path = PROJECT / 'data' / f'train_curves_{b}.csv'
    with path.open('rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
        i = m.find(b'\n' + w.encode() + b',')
        assert i >= 0
        end = m.find(b'\n', i + 1)
        line = m[i + 1:end if end != -1 else len(m)].decode()
    row = next(csv.DictReader([line], fieldnames=['id', 'curves', 'zone']))
    assert row['id'] == w
    return M._parse_curves(row['curves'], ValueError, w), M._parse_zone(row['zone'])


def parts(xy):
    if not len(xy):
        return []
    return [p for p in np.split(xy, np.flatnonzero(np.diff(xy[:, 1]) > 6) + 1) if len(p) >= 2]


def quantize(x):
    index = np.rint(x / 2)
    offset = x - 2 * index
    assert (np.abs(offset) <= 1.000001).all()
    return 2 * index + offset


def one(w, b):
    gt, z = load_curves(w, b)
    tiff = PROJECT / 'data' / f'train_images_{b}' / f'{w}.tif'
    with Image.open(tiff) as im:
        width, height = im.size
    first = int(np.floor(z[:, 1].min() / 1600)) * 1600
    last = int(np.ceil(z[:, 3].max()))
    pred = [[] for _ in gt]
    for top in range(first, last, 1600):
        for owner, c in enumerate(gt):
            local = [p for p in c if p[:, 1].min() <= top + 1664 and p[:, 1].max() >= top - 64]
            if not local:
                continue
            rows, _ = targets(M, [local], z, top - 64, width, height=1728)
            if len(rows):
                xs = rows[0, 32:832]
                iy = np.flatnonzero(np.isfinite(xs))
                pred[owner].append(np.c_[quantize(xs[iy]), top + 2 * iy])
    curves = [parts(np.concatenate(p)) for p in pred if p]
    curves = [c for c in curves if c]
    metrics = M.score_well(gt, curves, z, chunk=1600, details=True)
    assert np.isfinite(metrics).all()
    return dict(well=w, batch=b, width=width, metrics=list(map(float, metrics)), curves=len(curves))


def main():
    man = json.loads((HERE / 'internal_dev_32.json').read_text())
    ids = man['groups']['dev_crowded'] + man['groups']['dev_general']
    rows = []
    for w in ids:
        b = man['batch'][w]
        r = one(w, b)
        print(w, r['metrics'][0], r['width'], flush=True)
        rows.append(r)
    scores = [r['metrics'][0] for r in rows]
    mean_pq = float(np.mean(scores))
    passed = min(scores) >= 0.985 and mean_pq >= 0.985
    out = dict(wells=rows, mean_pq=mean_pq, min_pq=float(min(scores)), passed=passed)
    (HERE / 'ceiling_internal_dev_32.json').write_text(json.dumps(out, indent=2))
    print('mean', mean_pq, 'min', min(scores), 'passed', passed, flush=True)
    assert passed, out
    return out


if __name__ == '__main__':
    main()
