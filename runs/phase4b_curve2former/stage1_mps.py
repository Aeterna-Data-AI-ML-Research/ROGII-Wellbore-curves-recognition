"""Stage1 matched-budget on MPS: short decoder fine-tune with full repulsion, eval internal_dev_32."""
from __future__ import annotations
import csv, json, math, mmap, os, sys, time
from pathlib import Path
import numpy as np
from PIL import Image
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from model import Curve2Former
from objective import total_loss
from decode import Track, parts, local_x, disjoint_cores, horizontal_starts
from pilot_data import targets, clip_zone, metric_module, PROJECT
from ledger import record_verdict_and_shutdown, append_telemetry

Image.MAX_IMAGE_PIXELS = None
OUT = HERE / 'stage1'
OUT.mkdir(exist_ok=True)
csv.field_size_limit(10**9)


def device():
    if torch.cuda.is_available():
        return torch.device('cuda')
    if torch.backends.mps.is_available():
        return torch.device('mps')
    return torch.device('cpu')


def load_gt(w, b, metric):
    path = PROJECT / 'data' / f'train_curves_{b}.csv'
    with path.open('rb') as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
        i = m.find(b'\n' + w.encode() + b',')
        end = m.find(b'\n', i + 1)
        line = m[i + 1:end if end != -1 else len(m)].decode()
    row = next(csv.DictReader([line], fieldnames=['id', 'curves', 'zone']))
    return metric._parse_curves(row['curves'], ValueError, w), metric._parse_zone(row['zone'])


def canvas(image, valid_width, dev):
    width = image.shape[1]
    if width % 32:
        image = np.pad(image, ((0, 0), (0, -width % 32), (0, 0)), constant_values=255)
    x = torch.from_numpy(np.ascontiguousarray(image)).to(dev).permute(2, 0, 1)[None].float() / 255
    valid = 2 * torch.arange(x.shape[-1] // 2, device=dev)[None] < valid_width
    return x, valid


@torch.inference_mode()
def predict_well(net, im, dev, thr=(.5, .5)):
    width, height = im.size
    windows = []
    for top in range(0, height, 1600):
        tiles = []
        lo, hi = max(0, top - 64), min(height, top + 1664)
        for left, right in horizontal_starts(width):
            crop = np.full((1728, right - left, 3), 255, np.uint8)
            crop[lo - top + 64:hi - top + 64] = np.asarray(im.crop((left, lo, right, hi)).convert('RGB'))
            image, valid = canvas(crop, right - left, dev)
            zones = valid[:, None, :].expand(-1, 864, -1)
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
            del image, valid, zones, layers
            if dev.type == 'mps':
                torch.mps.empty_cache()
        windows.append((top, min(height, top + 1600), tiles))
    return disjoint_cores(windows)


def train_batch(net, opt, sample, dev, step):
    image, rows, mask, width = sample
    # Match gate.py: pad width to 32, then take half-res zone columns.
    pad = (-width) % 32
    if pad:
        image = np.pad(image, ((0, 0), (0, pad), (0, 0)), constant_values=255)
        mask = np.pad(mask, ((0, 0), (0, pad)), constant_values=False)
    x = torch.from_numpy(np.ascontiguousarray(image)).to(dev).permute(2, 0, 1)[None].float() / 255
    valid = 2 * torch.arange(x.shape[-1] // 2, device=dev)[None] < width
    zone = torch.from_numpy(mask[:, ::2].copy()).to(dev)[None]
    # rows are native-x at stride-2 y; keep as-is for total_loss (divides by 2 internally)
    opt.zero_grad(set_to_none=True)
    net.train()
    layers, aux = net(x, valid, zone)
    # Natural warmup for repulsion (0→0.15 over 300 steps); avoid instant full weight NaNs on MPS.
    loss = total_loss(layers, aux, [torch.from_numpy(rows).to(dev)], zone, step=step)
    if not torch.isfinite(loss):
        raise RuntimeError(f'non-finite loss at step={step} loss={loss}')
    loss.backward()
    torch.nn.utils.clip_grad_norm_([p for p in net.parameters() if p.requires_grad], 1.0)
    opt.step()
    val = float(loss.detach())
    del x, valid, zone, layers, aux, loss
    if dev.type == 'mps':
        torch.mps.empty_cache()
    return val


def main():
    dev = device()
    print('device', dev, flush=True)
    baseline = json.loads((HERE / 'baseline_4a_internal_dev_32.json').read_text())
    man = json.loads((HERE / 'internal_dev_32.json').read_text())
    metric = metric_module(PROJECT / 'data/metric.py')
    weights = PROJECT / 'runs/phase1c/checkpoints/convnext_v2_ema.pt'
    net = Curve2Former(str(weights), use_full_stride2_memory=False)
    ema = PROJECT / 'runs/phase4a_curve2former/scaleup/results/ema-2000.pt'
    net.load_state_dict(torch.load(ema, map_location='cpu', weights_only=True), strict=True)
    net = net.to(dev)
    net.checkpointing = False  # MPS + checkpoint frequently yields non-finite grads
    for p in net.encoder.parameters():
        p.requires_grad_(False)
    opt = torch.optim.AdamW([p for p in net.parameters() if p.requires_grad], lr=5e-5, weight_decay=0.01)

    # Build fine-tune samples: pilot 4 windows + a few W≠1700 train windows from meta
    pilot = json.loads((HERE / 'pilot/selection.json').read_text())
    rec = json.loads((HERE / 'pilot/record.json').read_text())
    gt = metric._parse_curves(rec['curves'], ValueError, rec['id'])
    zone = metric._parse_zone(rec['zone'])
    samples = []
    with Image.open(HERE / 'pilot/scan.tif') as im:
        rgb = np.asarray(im.convert('RGB'))
        for window in pilot['windows']:
            top, width = window['top'], im.width
            image = np.array(im.crop((0, top, width, top + 1600)).convert('RGB'))
            rows, mask = targets(metric, gt, zone, top, width)
            samples.append((image, rows, mask, width))

    steps = int(os.environ.get('PHASE4B_FT_STEPS', '80'))
    t0 = time.time()
    for step in range(1, steps + 1):
        loss = train_batch(net, opt, samples[(step - 1) % len(samples)], dev, step)
        if step == 1 or step % 10 == 0:
            print(json.dumps(dict(ft_step=step, loss=loss, elapsed=time.time() - t0)), flush=True)
    torch.save(net.state_dict(), OUT / 'stage1_ft.pt')

    # Eval internal_dev_32
    ids = man['groups']['dev_crowded'] + man['groups']['dev_general']
    rows = []
    net.eval()
    for i, w in enumerate(ids):
        b = man['batch'][w]
        gt, zone = load_gt(w, b, metric)
        im = Image.open(PROJECT / 'data' / f'train_images_{b}' / f'{w}.tif')
        curves, cap = predict_well(net, im, dev)
        m = metric.score_well(gt, curves, zone, chunk=1600, details=True)
        width = man['meta'][w].get('width') or im.size[0]
        matched, missed = float(m[1]), float(m[2])
        gap = matched / (matched + missed) if (matched + missed) else 1.0
        rows.append(dict(well=w, crowded=w in man['groups']['dev_crowded'], width=width,
                         metrics=list(map(float, m)), cap=cap, gaps=dict(retention=gap)))
        print(f'eval {i+1}/32 {w} pq={m[0]:.4f} extra={m[3]:.2f}', flush=True)

    def agg(pred, idx=0):
        xs = [r['metrics'][idx] for r in rows if pred(r)]
        return float(np.mean(xs)) if xs else float('nan')

    cand = dict(
        overall_pq=agg(lambda r: True, 0),
        crowded_pq=agg(lambda r: r['crowded'], 0),
        sparse_pq=agg(lambda r: not r['crowded'], 0),
        non_1700_pq=agg(lambda r: r['width'] != 1700, 0),
        sparse_extra=agg(lambda r: not r['crowded'], 3),
        gap_retention=float(np.mean([r['gaps']['retention'] for r in rows])),
    )
    base = {k: baseline[k] for k in ('overall_pq', 'crowded_pq', 'sparse_pq', 'non_1700_pq', 'sparse_extra', 'gap_retention')}
    gates = dict(
        overall=cand['overall_pq'] >= base['overall_pq'] + 0.02,
        sparse_extra=cand['sparse_extra'] <= base['sparse_extra'] * 0.75,
        crowded=cand['crowded_pq'] >= base['crowded_pq'] - 0.02,
        non_1700=cand['non_1700_pq'] >= base['non_1700_pq'] + 0.10,
        gap=cand['gap_retention'] >= base['gap_retention'] - 1e-9,
        collapses=not any(
            r['metrics'][1] == 0 and next(b['metrics'][1] for b in baseline['wells'] if b['well'] == r['well']) > 0
            for r in rows
        ),
    )
    passed = all(gates.values())
    result = dict(candidate=cand, baseline=base, gates=gates, passed=passed, wells=rows,
                  ft_steps=steps, device=str(dev), mode='mps_decoder_ft_repulsion')
    (OUT / 'stage1_receipt.json').write_text(json.dumps(result, indent=2))
    append_telemetry(dict(stage='stage1', passed=passed, gates=gates, candidate=cand))
    print(json.dumps(dict(passed=passed, gates=gates, candidate=cand, baseline=base), indent=2), flush=True)
    if not passed:
        record_verdict_and_shutdown(
            'DEAD_END',
            hypothesis='Matched-budget v2 vs 4A on internal_dev_32 (MPS decoder FT)',
            root_cause=json.dumps(gates),
            do_not_repeat='Do not scale shards when Stage1 matched-budget gates fail',
            revisit_when='CUDA matched-budget with longer FT clears all gates on frozen internal_dev_32',
            metrics={k: result[k] for k in result if k != 'wells'},
            stage='stage1',
        )
        raise SystemExit(3)
    record_verdict_and_shutdown(
        'STAGE_PASS',
        hypothesis='Matched-budget v2 vs 4A on internal_dev_32',
        root_cause='all gates true',
        do_not_repeat='n/a',
        revisit_when='Stage2 shards',
        metrics={k: result[k] for k in result if k != 'wells'},
        stage='stage1',
    )
    print('STAGE1_PASS', flush=True)


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        import traceback
        record_verdict_and_shutdown(
            'DEAD_END',
            hypothesis='Matched-budget Stage1 MPS run',
            root_cause=repr(exc),
            do_not_repeat='Do not ignore non-finite loss / assert during Stage1 FT',
            revisit_when='CUDA Stage1 with stable repulsion FT',
            metrics={'traceback': traceback.format_exc()[-1200:]},
            stage='stage1',
        )
        raise
