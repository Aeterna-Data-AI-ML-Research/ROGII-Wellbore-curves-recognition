"""Memory-light Stage1 fit-check: warm-start 4A EMA, freeze encoder, train decoder on MPS/CUDA."""
from __future__ import annotations
import json, os, sys, time, traceback
from pathlib import Path
import numpy as np
from PIL import Image
import torch

from model import Curve2Former
from objective import total_loss
from decode import decode, disjoint_cores, horizontal_starts
from pilot_data import BASE, PROJECT, verify, clip_zone, targets, metric_module
from ledger import record_verdict_and_shutdown, append_telemetry

OUT = BASE / 'receipts'
MIN_PQ, MAX_EXTRA = 0.90, 0.5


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
    x = torch.from_numpy(np.ascontiguousarray(im)).to(dev).permute(2, 0, 1)[None].float() / 255
    valid = 2 * torch.arange(im.shape[1] // 2, device=dev)[None] < width
    mask = torch.from_numpy(np.pad(zone, ((0, 0), (0, pad)))[:, ::2].copy()).to(dev)[None]
    return x, valid, mask, [torch.from_numpy(rows).to(dev)]


@torch.inference_mode()
def evaluate(model, samples, metric, dev):
    model.eval()
    windows = []
    for s in samples:
        image, top = s['halo'], s['top']
        tiles = []
        for left, right in horizontal_starts(image.shape[1]):
            cropped = image[:, left:right]
            zone = np.ones((864, right - left), bool)
            x, valid, mask, _ = batch(dict(image=cropped, mask=zone, rows=np.empty((0, 864), np.float32)), dev)
            layers, _ = model(x, valid, mask)
            cls, vis, z, q = [v[0] for v in layers[-1]]
            tiles.append((left, right, decode((cls, vis, z, q), top - 64, left)))
            del x, valid, mask, layers
            if dev.type == 'mps':
                torch.mps.empty_cache()
        windows.append((top, top + 1600, tiles))
    curves, cap = disjoint_cores(windows)
    rows = []
    for s in samples:
        pred = [[p - [0, s['top']] for p in c] for c in curves]
        v = list(map(float, metric.score_well(s['gt'], pred, s['z'], details=True, chunk=1600)))
        rows.append(dict(top=s['top'], metrics=v, cap=cap))
    return rows


def run():
    OUT.mkdir(exist_ok=True)
    dev = device()
    print('device', dev, flush=True)
    weights = PROJECT / 'runs/phase1c/checkpoints/convnext_v2_ema.pt'
    verify([
        PROJECT / 'runs/event-v3/shards/splits.json',
        PROJECT / 'runs/phase1b/linker_partition.json',
        weights,
        PROJECT / 'runs/phase1c/convnext_v2_config.json',
    ])
    info = json.loads((BASE / 'pilot/selection.json').read_text())
    rec = json.loads((BASE / 'pilot/record.json').read_text())
    metric = metric_module(PROJECT / 'data/metric.py')
    oracle_pq = float(json.loads((OUT / 'oracle.json').read_text())['mean_pq']) if (OUT / 'oracle.json').is_file() else 0.85

    net = Curve2Former(str(weights), use_full_stride2_memory=False)
    ema = PROJECT / 'runs/phase4a_curve2former/scaleup/results/ema-2000.pt'
    missing, unexpected = net.load_state_dict(torch.load(ema, map_location='cpu', weights_only=True), strict=False)
    print('warm4a missing', len(missing), 'unexpected', len(unexpected), flush=True)
    net = net.to(dev)
    for p in net.encoder.parameters():
        p.requires_grad_(False)
    opt = torch.optim.AdamW([p for p in net.parameters() if p.requires_grad], lr=3e-4, weight_decay=0.01)

    gt = metric._parse_curves(rec['curves'], ValueError, rec['id'])
    zone = metric._parse_zone(rec['zone'])
    samples = []
    with Image.open(BASE / 'pilot/scan.tif') as im:
        rgb = np.asarray(im.convert('RGB'))
        for window in info['windows']:
            top, width = window['top'], im.width
            image = np.array(im.crop((0, top, width, top + 1600)).convert('RGB'))
            rows, mask = targets(metric, gt, zone, top, width)
            local = [[p - [0, top] for p in c] for c in gt]
            z = clip_zone(zone, 0, top, width, 1600)
            halo = np.full((1728, width, 3), 255, np.uint8)
            lo, hi = max(0, top - 64), min(im.height, top + 1664)
            halo[lo - top + 64:hi - top + 64] = rgb[lo:hi]
            samples.append(dict(top=top, gt=local, z=z, image=image, rows=rows, mask=mask, halo=halo))

    steps = int(os.environ.get('PHASE4B_FIT_STEPS', '120'))
    rng = np.random.default_rng(7321)
    order = np.arange(4)
    t0 = time.monotonic()
    try:
        for step in range(1, steps + 1):
            if (step - 1) % 4 == 0:
                order = rng.permutation(4)
            i = int(order[(step - 1) % 4])
            x, valid, mask, rows = batch(samples[i], dev)
            opt.zero_grad(set_to_none=True)
            net.train()
            layers, aux = net(x, valid, mask)
            loss = total_loss(layers, aux, rows, mask, step=step)
            assert torch.isfinite(loss), loss
            loss.backward()
            torch.nn.utils.clip_grad_norm_([p for p in net.parameters() if p.requires_grad], 1.0)
            opt.step()
            del x, valid, mask, rows, layers, aux, loss
            if dev.type == 'mps':
                torch.mps.empty_cache()
            if step == 1 or step % 10 == 0:
                print(json.dumps(dict(step=step, elapsed=time.monotonic() - t0)), flush=True)
            if step % 40 == 0 or step == steps:
                rows_out = evaluate(net, samples, metric, dev)
                pq = float(np.mean([r['metrics'][0] for r in rows_out]))
                extra = float(np.mean([r['metrics'][3] for r in rows_out]))
                print(json.dumps(dict(eval_step=step, pq=pq, extra=extra, oracle=oracle_pq)), flush=True)
                passed = pq >= MIN_PQ and pq > oracle_pq + 1e-4 and extra <= MAX_EXTRA
                if passed or step == steps:
                    receipt = dict(passed=passed, step=step, standalone_pq=pq, oracle_pq=oracle_pq,
                                   extra_per_window=extra, per_window=rows_out, mode='encoder_frozen_4a_warm')
                    (OUT / 'gate.json').write_text(json.dumps(receipt, indent=2))
                    append_telemetry(dict(stage='stage1_fitcheck_light', **{k: receipt[k] for k in ('passed', 'standalone_pq', 'extra_per_window', 'step')}))
                    if not passed:
                        record_verdict_and_shutdown(
                            'INCONCLUSIVE' if dev.type != 'cuda' else 'DEAD_END',
                            hypothesis='Light fit-check (frozen encoder, 4A warm) — full CUDA gate still required on non-CUDA',
                            root_cause=json.dumps(receipt),
                            do_not_repeat='Do not treat Mac light fit-check as Stage1 pass',
                            revisit_when='Funded CUDA pod runs full gate.py fit-check + matched-budget',
                            metrics=receipt,
                            stage='stage1_fitcheck_light',
                        )
                        raise SystemExit(2 if not passed else 0)
                    print('FITCHECK_PASS', json.dumps(receipt), flush=True)
                    return receipt
    except Exception as exc:
        if 'OutOfMemory' in type(exc).__name__ or 'OutOfMemory' in repr(exc):
            record_verdict_and_shutdown(
                'INCONCLUSIVE',
                hypothesis='Stage1 fit-check',
                root_cause=repr(exc),
                do_not_repeat='Do not run full unfrozen overfit on MPS; use CUDA pod',
                revisit_when='Runpod balance > 0 and CUDA gate.py',
                metrics={'device': str(dev)},
                stage='stage1_fitcheck_light',
            )
        raise


if __name__ == '__main__':
    run()
