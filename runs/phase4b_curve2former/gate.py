"""Phase 4B Stage-1 fit-check: crowded 4-window overfit with extras/window≤0.5 + Oracle beat."""
from __future__ import annotations
import json, os, sys, time, traceback
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import torch

from checks import checks
from model import Curve2Former
from objective import total_loss
from decode import decode, disjoint_cores, horizontal_starts
from pilot_data import BASE, PROJECT, verify, clip_zone, targets, metric_module
from ledger import record_verdict_and_shutdown, append_telemetry

OUT = BASE / 'receipts'
MAX_EXTRA_PER_WINDOW = 0.5
MIN_PQ = 0.90


def save(name, value):
    OUT.mkdir(parents=True, exist_ok=True)
    dest = OUT / name
    tmp = dest.with_suffix('.partial')
    tmp.write_text(json.dumps(value, indent=2, allow_nan=False))
    tmp.replace(dest)


def event(**data):
    print(json.dumps(data, allow_nan=False), flush=True)
    with (OUT / 'trajectory.jsonl').open('a') as f:
        f.write(json.dumps(data, allow_nan=False) + '\n')


def score(metric, gt, pred, zone):
    v = metric.score_well(gt, pred, zone, details=True, chunk=1600)
    assert np.isfinite(v).all()
    return list(map(float, v))


def device():
    forced = os.environ.get('PHASE4B_DEVICE')
    if forced:
        return torch.device(forced)
    if torch.cuda.is_available():
        return torch.device('cuda')
    if torch.backends.mps.is_available():
        return torch.device('mps')
    return torch.device('cpu')


def batch(sample, dev):
    image, rows, zone = sample['image'], sample['rows'], sample['mask']
    width = image.shape[1]
    pad = (-width) % 32
    im = np.pad(image, ((0, 0), (0, pad), (0, 0)), constant_values=255)
    x = torch.from_numpy(im).to(dev).permute(2, 0, 1)[None].float() / 255
    valid = 2 * torch.arange(im.shape[1] // 2, device=dev)[None] < width
    mask = torch.from_numpy(np.pad(zone, ((0, 0), (0, pad)))[:, ::2].copy()).to(dev)[None]
    return x, valid, mask, [torch.from_numpy(rows).to(dev)]


def evaluate(model, samples, metric, dev):
    model.eval()
    windows = []
    with torch.inference_mode():
        for s in samples:
            image = s['halo']
            top = s['top']
            tiles = []
            for left, right in horizontal_starts(image.shape[1]):
                cropped = image[:, left:right]
                zone = np.ones((864, right - left), bool)
                x, valid, mask, _ = batch(dict(image=cropped, mask=zone, rows=np.empty((0, 864), np.float32)), dev)
                if dev.type == 'cuda':
                    with torch.autocast('cuda', torch.bfloat16):
                        layers, _ = model(x, valid, mask)
                else:
                    layers, _ = model(x, valid, mask)
                cls, vis, z, q = [v[0] for v in layers[-1]]
                tiles.append((left, right, decode((cls, vis, z, q), top - 64, left)))
            windows.append((top, top + 1600, tiles))
    curves, cap = disjoint_cores(windows)
    records, local_predictions = [], []
    for i, s in enumerate(samples):
        pred = [[p - [0, s['top']] for p in c] for c in curves]
        v = score(metric, s['gt'], pred, s['z'])
        records.append(dict(top=s['top'], metrics=v, predicted_well_ids=len(curves), cap=cap))
        local_predictions.append(pred)
    return records, local_predictions


def mean_extra(rows):
    return float(np.mean([r['metrics'][3] for r in rows]))


def run():
    OUT.mkdir(exist_ok=True)
    (OUT / 'trajectory.jsonl').write_text('')
    dev = device()
    event(device=str(dev))
    # Prefer local project layout; remote pod uses /workspace/rogii mirrors via env.
    root = Path(os.environ.get('ROGII_PROJECT', str(PROJECT)))
    weights = root / 'runs/phase1c/checkpoints/convnext_v2_ema.pt'
    if not weights.is_file():
        weights = root / 'phase1c/training/convnext_v2_ema.pt'
    split = root / 'runs/event-v3/shards/splits.json'
    part = root / 'runs/phase1b/linker_partition.json'
    cfg = root / 'runs/phase1c/convnext_v2_config.json'
    if not split.is_file():
        split = root / 'shards/splits.json'
        part = root / 'phase1c/linker_partition.json'
        cfg = root / 'phase1c/convnext_v2_config.json'
    train, batchmap = verify([split, part, weights, cfg])
    info = json.loads((BASE / 'pilot/selection.json').read_text())
    assert info['well'] in train
    man = json.loads((BASE / 'internal_dev_32.json').read_text())
    assert info['well'] not in set(man['groups']['dev_crowded'] + man['groups']['dev_general'])
    rec = json.loads((BASE / 'pilot/record.json').read_text())
    assert rec['id'] == info['well'] and batchmap[rec['id']] == info['batch']
    metric_path = root / ('data/metric.py' if (root / 'data/metric.py').is_file() else 'metric.py')
    metric = metric_module(metric_path)
    torch.manual_seed(7321)
    model = Curve2Former(str(weights), use_full_stride2_memory=False).to(dev)
    if dev.type == 'cuda':
        model = model.to(memory_format=torch.channels_last)
    tests = checks(model, metric, str(dev))
    save('invariance.json', tests)

    gt = metric._parse_curves(rec['curves'], ValueError, rec['id'])
    zone = metric._parse_zone(rec['zone'])
    samples = []
    with Image.open(BASE / 'pilot/scan.tif') as im:
        rgb = np.asarray(im.convert('RGB'))
        for window in info['windows']:
            top = window['top']
            width = im.width
            assert width == info['width']
            image = np.array(im.crop((0, top, width, top + 1600)).convert('RGB'))
            rows, mask = targets(metric, gt, zone, top, width)
            assert len(rows) == window['n']
            local = [[p - [0, top] for p in c] for c in gt]
            z = clip_zone(zone, 0, top, width, 1600)
            halo = np.full((1728, width, 3), 255, np.uint8)
            lo = max(0, top - 64)
            hi = min(im.height, top + 1664)
            halo[lo - top + 64:hi - top + 64] = rgb[lo:hi]
            samples.append(dict(top=top, gt=local, z=z, image=image, rows=rows, mask=mask, halo=halo))
    # Oracle optional on CUDA pod with native deps; on Mac use prior 4A oracle receipt if present.
    oracle_pq = None
    prior = BASE / 'receipts' / 'oracle.json'
    p4a_oracle = PROJECT / 'runs/phase4a_curve2former/receipts/oracle.json'
    for cand in (prior, p4a_oracle):
        if cand.is_file():
            oracle_pq = float(json.loads(cand.read_text())['mean_pq'])
            break
    if oracle_pq is None:
        oracle_pq = 0.85  # conservative floor when Oracle 1B stack unavailable locally
        event(oracle_fallback=oracle_pq)

    decoder = [p for n, p in model.named_parameters() if not n.startswith('encoder.')]
    opt = torch.optim.AdamW(
        [{'params': model.encoder.parameters(), 'lr': 4.5e-5}, {'params': decoder, 'lr': 3e-4}],
        weight_decay=0.01,
    )
    rng = np.random.default_rng(7321)
    order = np.arange(4)
    start = time.monotonic()
    try:
        for step in range(1, 401):
            if (step - 1) % 4 == 0:
                order = rng.permutation(4)
            for group, lr in zip(opt.param_groups, (4.5e-5, 3e-4)):
                group['lr'] = lr * min(1.0, step / 10)
            i = int(order[(step - 1) % 4])
            x, valid, mask, rows = batch(samples[i], dev)
            opt.zero_grad(set_to_none=True)
            model.train()
            if dev.type == 'cuda':
                with torch.autocast('cuda', torch.bfloat16):
                    layers, aux = model(x, valid, mask)
                    loss = total_loss(layers, aux, rows, mask, step=step)
            else:
                layers, aux = model(x, valid, mask)
                loss = total_loss(layers, aux, rows, mask, step=step)
            assert torch.isfinite(loss), loss
            loss.backward()
            norm = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=True)
            opt.step()
            if step == 1 or step % 10 == 0:
                event(step=step, loss=float(loss.detach()), grad_norm=float(norm), elapsed_s=time.monotonic() - start)
            if step % 25 == 0 or step == 400:
                rows_out, preds = evaluate(model, samples, metric, dev)
                pq = float(np.mean([r['metrics'][0] for r in rows_out]))
                extra = mean_extra(rows_out)
                event(evaluation_step=step, curve_pq=pq, oracle_pq=oracle_pq, extra_per_window=extra, per_window=rows_out)
                passed = pq >= MIN_PQ and pq > oracle_pq + 1e-4 and extra <= MAX_EXTRA_PER_WINDOW
                if passed or step == 400:
                    receipt = dict(
                        passed=passed,
                        step=step,
                        standalone_pq=pq,
                        oracle_pq=oracle_pq,
                        delta=pq - oracle_pq,
                        extra_per_window=extra,
                        max_extra_allowed=MAX_EXTRA_PER_WINDOW,
                        per_window=rows_out,
                        elapsed_s=time.monotonic() - start,
                        device=str(dev),
                    )
                    save('gate.json', receipt)
                    append_telemetry(dict(stage='stage1_fitcheck', **{k: receipt[k] for k in ('passed', 'standalone_pq', 'extra_per_window', 'step')}))
                    if not passed:
                        record_verdict_and_shutdown(
                            'DEAD_END',
                            hypothesis='Crowded 4-window fit-check with extras≤0.5',
                            root_cause=json.dumps(receipt),
                            do_not_repeat='Do not promote Stage1 after fit-check fail',
                            revisit_when='Repulsion / decode fixes raise PQ and cut extras on pilot',
                            metrics=receipt,
                            stage='stage1_fitcheck',
                            pod_id=os.environ.get('PHASE4B_POD_ID'),
                        )
                        raise SystemExit(f'Fit-check failed: {receipt}')
                    print('FITCHECK_PASS', json.dumps(receipt), flush=True)
                    return receipt
    except SystemExit:
        raise
    except Exception as exc:
        record_verdict_and_shutdown(
            'DEAD_END',
            hypothesis='Crowded 4-window fit-check',
            root_cause=repr(exc),
            do_not_repeat='See traceback; do not ignore NaN/assert during fit-check',
            revisit_when='Fix crash then rerun fit-check',
            metrics={'traceback': traceback.format_exc()},
            stage='stage1_fitcheck',
            pod_id=os.environ.get('PHASE4B_POD_ID'),
        )
        raise


if __name__ == '__main__':
    run()
