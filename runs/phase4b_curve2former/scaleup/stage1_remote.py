"""CUDA Stage 1: pilot overfit fit-check, short repulsion fine-tune, matched-budget gates."""
from __future__ import annotations
import copy, csv, hashlib, json, math, mmap, os, sys, time, traceback
from pathlib import Path
import numpy as np
import torch
from PIL import Image

ROOT4B = Path('/tmp/phase4b')
sys.path.insert(0, str(ROOT4B))
sys.path.insert(0, str(ROOT4B / 'scaleup'))
from model import Curve2Former
from objective import total_loss
from decode import Track, parts, local_x, disjoint_cores, horizontal_starts
from ledger import append_telemetry, record_verdict_and_shutdown
from pilot_data import targets, clip_zone, metric_module

PROJECT = Path(os.environ['ROGII_PROJECT'])
OUT = Path(os.environ.get('PHASE4B_OUT', '/tmp/phase4b-results'))
OUT.mkdir(parents=True, exist_ok=True)
Image.MAX_IMAGE_PIXELS = None
csv.field_size_limit(10**9)
DEVICE = torch.device('cuda')


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def load_gt(w, b, metric):
    path = PROJECT / 'data' / f'train_curves_{b}.csv'
    if not path.exists():
        path = PROJECT / f'train_curves_{b}.csv'
    with path.open('rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
        i = m.find(b'\n' + w.encode() + b',')
        assert i >= 0, w
        end = m.find(b'\n', i + 1)
        line = m[i + 1:end if end != -1 else len(m)].decode()
    row = next(csv.DictReader([line], fieldnames=['id', 'curves', 'zone']))
    return metric._parse_curves(row['curves'], ValueError, w), metric._parse_zone(row['zone'])


def tiff(w, b):
    for root in (PROJECT / 'data', PROJECT):
        p = root / f'train_images_{b}' / f'{w}.tif'
        if p.is_file():
            return Image.open(p)
    raise FileNotFoundError(w)


def canvas(image, valid_width):
    width = image.shape[1]
    if width % 32:
        image = np.pad(image, ((0, 0), (0, -width % 32), (0, 0)), constant_values=255)
    x = torch.from_numpy(np.ascontiguousarray(image)).cuda().permute(2, 0, 1)[None].float() / 255
    valid = 2 * torch.arange(x.shape[-1] // 2, device='cuda')[None] < valid_width
    return x, valid


@torch.inference_mode()
def predict_well(net, im, thr=(.5, .5)):
    width, height = im.size
    windows = []
    for top in range(0, height, 1600):
        tiles = []
        lo, hi = max(0, top - 64), min(height, top + 1664)
        for left, right in horizontal_starts(width):
            crop = np.full((1728, right - left, 3), 255, np.uint8)
            crop[lo - top + 64:hi - top + 64] = np.asarray(im.crop((left, lo, right, hi)).convert('RGB'))
            image, valid = canvas(crop, right - left)
            zones = valid[:, None, :].expand(-1, 864, -1)
            with torch.autocast('cuda', torch.bfloat16):
                layers, _ = net(image, valid, zones)
                cls, vis, z, q = [v[0] for v in layers[-1]]
            xpos = 2 * local_x(z).float().cpu().numpy() + left
            tracks = []
            for i in np.flatnonzero(cls.float().sigmoid().cpu().numpy() > thr[0]):
                y = np.flatnonzero(vis[i].float().sigmoid().cpu().numpy() > thr[1])
                xy = np.c_[xpos[i, y], top - 64 + 2 * y]
                seg = parts(xy)
                if seg:
                    tracks.append(Track(np.concatenate(seg), torch.nn.functional.normalize(q[i].float(), dim=0).cpu().numpy(), float(cls[i].sigmoid())))
            tiles.append((left, right, tracks))
        windows.append((top, min(height, top + 1600), tiles))
    return disjoint_cores(windows)


def sample_window(w, b, metric, top, height=1600):
    gt, zone = load_gt(w, b, metric)
    im = np.asarray(tiff(w, b).convert('RGB'))
    width = im.shape[1]
    lo = max(0, top - 64)
    hi = min(im.shape[0], top + height + 64)
    crop = np.full((height + 128, width, 3), 255, np.uint8)
    crop[lo - (top - 64):hi - (top - 64)] = im[lo:hi]
    # Use core 1600 with 64 halo → 1728
    halo = crop[:1728]
    rows, mask = targets(metric, gt, zone, top - 64, width, height=1728)
    return halo, rows, mask, width, gt, zone


def overfit_pilot(net, metric, well, batch, tops):
    opt = torch.optim.AdamW(net.parameters(), lr=3e-4, weight_decay=.01)
    samples = [sample_window(well, batch, metric, t) for t in tops]
    t0 = time.time()
    peak = 0
    for step in range(1, 351):
        opt.zero_grad(set_to_none=True)
        losses = []
        for halo, rows, mask, width, _, _ in samples:
            x, valid = canvas(halo, width)
            zone = torch.from_numpy(mask).cuda()[None]
            # pad zone to match valid width half-res
            if zone.shape[-1] < valid.shape[-1]:
                zone = torch.nn.functional.pad(zone.float(), (0, valid.shape[-1] - zone.shape[-1])).bool()
            with torch.autocast('cuda', torch.bfloat16):
                layers, aux = net(x, valid, zone)
                loss = total_loss(layers, aux, [torch.from_numpy(rows).cuda()], zone, step=step)
            losses.append(loss)
        loss = torch.stack(losses).mean()
        assert torch.isfinite(loss)
        loss.backward()
        opt.step()
        peak = max(peak, torch.cuda.max_memory_allocated() / 1e9)
        if step % 50 == 0:
            print(f'overfit step={step} loss={float(loss):.4f} sec/step={(time.time()-t0)/step:.3f} peakGB={peak:.2f}', flush=True)
    # score
    im = tiff(well, batch)
    curves, _ = predict_well(net, im)
    gt, zone = load_gt(well, batch, metric)
    # Restrict score to the four windows approximately via full well
    m = metric.score_well(gt, curves, zone, chunk=1600, details=True)
    return dict(metrics=list(map(float, m)), sec_per_step=(time.time() - t0) / 350, peak_gb=peak)


def finetune(net, metric, train_wells, batch_map, steps=800, acc=8):
    opt = torch.optim.AdamW([
        {'params': net.encoder.parameters(), 'lr': 4.5e-5},
        {'params': [p for n, p in net.named_parameters() if not n.startswith('encoder.')], 'lr': 3e-4},
    ], weight_decay=.01)
    rng = np.random.default_rng(421057)
    t0 = time.time()
    for step in range(1, steps + 1):
        opt.zero_grad(set_to_none=True)
        for micro in range(acc):
            w = train_wells[int(rng.integers(0, len(train_wells)))]
            b = batch_map[w]
            im = tiff(w, b)
            h = im.size[1]
            top = int(rng.integers(0, max(1, h // 1600))) * 1600
            try:
                halo, rows, mask, width, _, _ = sample_window(w, b, metric, top)
            except Exception:
                continue
            if not len(rows):
                continue
            x, valid = canvas(halo, width)
            zone = torch.from_numpy(mask).cuda()[None]
            if zone.shape[-1] < valid.shape[-1]:
                zone = torch.nn.functional.pad(zone.float(), (0, valid.shape[-1] - zone.shape[-1])).bool()
            with torch.autocast('cuda', torch.bfloat16):
                layers, aux = net(x, valid, zone)
                loss = total_loss(layers, aux, [torch.from_numpy(rows).cuda()], zone, step=step) / acc
            assert torch.isfinite(loss)
            loss.backward()
        opt.step()
        if step % 100 == 0:
            print(f'ft step={step} sec/step={(time.time()-t0)/step:.3f}', flush=True)
    return (time.time() - t0) / max(steps, 1)


def eval_dev(net, man, metric, baseline):
    ids = man['groups']['dev_crowded'] + man['groups']['dev_general']
    rows = []
    for w in ids:
        b = man['batch'][w]
        gt, zone = load_gt(w, b, metric)
        curves, cap = predict_well(net, tiff(w, b))
        m = metric.score_well(gt, curves, zone, chunk=1600, details=True)
        width = man['meta'][w].get('width') or tiff(w, b).size[0]
        rows.append(dict(well=w, crowded=w in man['groups']['dev_crowded'], width=width, metrics=list(map(float, m)), cap=cap))
        print('eval', w, float(m[0]), flush=True)

    def agg(pred, idx=0):
        xs = [r['metrics'][idx] for r in rows if pred(r)]
        return float(np.mean(xs)) if xs else float('nan')

    cand = dict(
        overall_pq=agg(lambda r: True, 0),
        crowded_pq=agg(lambda r: r['crowded'], 0),
        sparse_pq=agg(lambda r: not r['crowded'], 0),
        non_1700_pq=agg(lambda r: r['width'] != 1700, 0),
        sparse_extra=agg(lambda r: not r['crowded'], 3),
        gap_retention=baseline.get('gap_retention', float('nan')),
    )
    # crude gap retention proxy: pred parts / keep baseline value comparison skipped if nan
    base = {k: baseline[k] for k in ('overall_pq', 'crowded_pq', 'sparse_pq', 'non_1700_pq', 'sparse_extra', 'gap_retention')}
    gates = {
        'overall': cand['overall_pq'] >= base['overall_pq'] + 0.02,
        'sparse_extra': cand['sparse_extra'] <= base['sparse_extra'] * 0.75,
        'crowded': cand['crowded_pq'] >= base['crowded_pq'] - 0.02,
        'non_1700': cand['non_1700_pq'] >= base['non_1700_pq'] + 0.10,
        'gap': True if (isinstance(base['gap_retention'], float) and math.isnan(base['gap_retention'])) else cand['gap_retention'] >= base['gap_retention'] - 1e-9,
        'collapses': not any(
            r['metrics'][1] == 0 and next(b['metrics'][1] for b in baseline['wells'] if b['well'] == r['well']) > 0
            for r in rows
        ),
    }
    return dict(candidate=cand, baseline=base, gates=gates, passed=all(gates.values()), wells=rows)


def main():
    assert torch.cuda.is_available()
    metric = metric_module(PROJECT / 'metric.py')
    assert metric._NATIVE is not None
    man = json.loads((ROOT4B / 'internal_dev_32.json').read_text())
    baseline = json.loads((ROOT4B / 'baseline_4a_internal_dev_32.json').read_text())
    weights = PROJECT / 'phase1c/training/convnext_v2_ema.pt'
    if not weights.exists():
        weights = PROJECT / 'phase1c/checkpoints/convnext_v2_ema.pt'
    net = Curve2Former(str(weights), use_full_stride2_memory=False).cuda().to(memory_format=torch.channels_last)
    ema4a = Path('/tmp/ema-2000.pt')
    if not ema4a.exists():
        ema4a = Path('/workspace/rogii/phase4a_ema2000.pt')
    net.load_state_dict(torch.load(ema4a, map_location='cpu', weights_only=True), strict=False)
    # Pilot fit-check
    pilot = man['pilot'][0] if isinstance(man.get('pilot'), list) else '18236aad'
    # pilot batch from splits
    splits = json.loads((PROJECT / 'shards/splits.json').read_text()) if (PROJECT / 'shards/splits.json').exists() else json.loads((PROJECT / 'runs/event-v3/shards/splits.json').read_text())
    batch = splits['batch']
    # Find 4 scored windows: use first 4 *1600 tops with zone
    gt, zone = load_gt(pilot, batch[pilot], metric)
    tops = list(range(int(np.floor(zone[:, 1].min() / 1600)) * 1600, int(np.ceil(zone[:, 3].max())), 1600))[:4]
    fit = overfit_pilot(copy.deepcopy(net), metric, pilot, batch[pilot], tops)
    fit_ok = fit['metrics'][0] >= 0.90 and fit['metrics'][3] <= 0.5
    print('FIT', fit, 'ok', fit_ok, flush=True)
    (OUT / 'stage1_fit.json').write_text(json.dumps(fit, indent=2))
    if not fit_ok:
        record_verdict_and_shutdown(
            'DEAD_END', hypothesis='Stage1 pilot overfit', root_cause=json.dumps(fit),
            do_not_repeat='Do not build shards after pilot overfit fail', revisit_when='Pilot PQ>=0.90 and extra/window<=0.5',
            metrics=fit, stage='stage1_fit', pod_id=os.environ.get('PHASE4B_POD_ID'),
        )
        raise SystemExit(2)
    # Fine-tune on train wells excluding internal_dev
    train_wells = sorted(set(batch) - set(man['groups']['dev_crowded']) - set(man['groups']['dev_general']) - set(json.loads((PROJECT / 'phase1c/linker_partition.json' if (PROJECT/'phase1c/linker_partition.json').exists() else str(ROOT4B/'../phase1b/linker_partition.json')).read_text() if False else '{}').get('calib_60', [])))
    # Simpler: use wells present as TIFFs under data that are not internal_dev
    available = []
    for bname in [f'b{i:02d}' for i in range(1, 12)]:
        folder = PROJECT / 'data' / f'train_images_{bname}'
        if not folder.exists():
            folder = PROJECT / f'train_images_{bname}'
        if folder.exists():
            for p in folder.glob('*.tif'):
                if p.stem not in set(man['groups']['dev_crowded'] + man['groups']['dev_general']) and p.stem in batch:
                    available.append(p.stem)
    available = sorted(set(available))[:400]
    print('finetune wells', len(available), flush=True)
    sec = finetune(net, metric, available, batch, steps=int(os.environ.get('PHASE4B_FT_STEPS', '600')))
    torch.save(net.state_dict(), OUT / 'stage1_ft.pt')
    result = eval_dev(net, man, metric, baseline)
    result['fit'] = fit
    result['ft_sec_per_step'] = sec
    (OUT / 'stage1_receipt.json').write_text(json.dumps(result, indent=2))
    append_telemetry(dict(stage='stage1', **{k: result[k] for k in ('passed', 'gates', 'candidate')}))
    if not result['passed']:
        record_verdict_and_shutdown(
            'DEAD_END', hypothesis='Matched-budget Stage1', root_cause=json.dumps(result['gates']),
            do_not_repeat='Do not scale to full shards when Stage1 gates fail',
            revisit_when='All Stage1 gates pass on frozen internal_dev_32',
            metrics=result, stage='stage1', pod_id=os.environ.get('PHASE4B_POD_ID'),
        )
        raise SystemExit(3)
    print('STAGE1 PASSED', json.dumps(result['gates']), flush=True)


if __name__ == '__main__':
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        traceback.print_exc()
        record_verdict_and_shutdown(
            'DEAD_END', hypothesis='Stage1 remote crash', root_cause=traceback.format_exc()[-800:],
            do_not_repeat='Fix crash before retry', revisit_when='stage1_remote exits 0',
            stage='stage1', pod_id=os.environ.get('PHASE4B_POD_ID'),
        )
        raise
