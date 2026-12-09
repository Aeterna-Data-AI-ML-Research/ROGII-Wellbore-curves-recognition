"""Visualization-driven ink verifier for unmatched Curve2Former extras in router windows.

Hypothesis (viz/data engineer): unmatched C2F extras sit on low-ink / blank paper more than
matched curves. Drop alt curves whose sampled ink occupancy is below a threshold before assemble.

Gates vs ungated router on calib_60 (same as overnight protocol):
  eq60 Δ ≥ +0.0035, ≥3 improved wells, max share of positive ≤ 0.50, extras not worse.
LOWO chooses the ink threshold; no label-assisted keep at test time.
"""
from __future__ import annotations
import gzip, json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.optimize import linear_sum_assignment

HERE = Path(__file__).resolve().parent
C2F = HERE.parents[1] / 'router' / 'c2f'
sys.path[:0] = [str(C2F), str(C2F.parent)]
from parity import M, gt_for, RUN, sm  # noqa: E402
from e2e_replay import load_base, load_c2f, window_choice  # noqa: E402
from assemble import assemble  # noqa: E402
from ceiling_cleanup import prepared, fmatrix  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
OUT = HERE
CHUNK = 1600
THRESHOLDS = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50]


def ink_mask(rgb: np.ndarray) -> np.ndarray:
    """Darker-than-paper pixels (same spirit as prior CN ink probes)."""
    return rgb.mean(2) < 0.85 * 255


def sample_curve_ink(parts, ink: np.ndarray, step: int = 4) -> float:
    h, w = ink.shape
    hits = tot = 0
    for part in parts:
        p = np.asarray(part, float)
        if len(p) < 2:
            continue
        # densify along edges
        for a, b in zip(p[:-1], p[1:]):
            n = max(1, int(np.linalg.norm(b - a) // step))
            for t in np.linspace(0, 1, n + 1):
                x, y = a + t * (b - a)
                xi, yi = int(round(x)), int(round(y))
                if 0 <= yi < h and 0 <= xi < w:
                    tot += 1
                    hits += int(ink[yi, xi])
    return hits / tot if tot else 0.0


def curve_length(parts) -> float:
    s = 0.0
    for part in parts:
        p = np.asarray(part, float)
        if len(p) >= 2:
            s += float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum())
    return s


def matched_mask_for_window(Pb, G, Fb) -> np.ndarray:
    keep = np.zeros(len(Pb), bool)
    if not len(Pb) or not len(G):
        return keep
    r, c = linear_sum_assignment(-Fb)
    ok = Fb[r, c] >= M.PAIR_F_MIN
    keep[r[ok]] = True
    return keep


def filter_alt(alt, ink, thr: float):
    kept = []
    dropped = 0
    scores = []
    for curve in alt:
        frac = sample_curve_ink(curve, ink)
        scores.append(frac)
        if frac >= thr:
            kept.append(curve)
        else:
            dropped += 1
    return kept, dropped, scores


def well_payload(w, gains, tops):
    base, bscore = load_base(w)
    alt = load_c2f(w)
    gt, zone = gt_for(w)
    tiff = RUN / 'phase3a-retry/calib-backup/inputs' / f'train_images_{sm[w]}' / f'{w}.tif'
    with Image.open(tiff) as im:
        rgb = np.asarray(im.convert('RGB'))
        height = im.height
    ink = ink_mask(rgb)
    ch = window_choice(w, gains, tops, height, .03, .124)
    return dict(base=base, alt=alt, gt=gt, zone=zone, rgb=rgb, ink=ink, height=height, ch=ch, bscore=bscore)


def score_mixed(base, alt, ch, gt, zone):
    if not (ch == 'alt').any():
        return np.array(M.score_well(gt, base, zone, chunk=CHUNK, details=True), float)
    mixed = assemble(base, alt, ch)
    return np.array(M.score_well(gt, mixed, zone, chunk=CHUNK, details=True), float)


def atlas_panel(rgb, gt_parts, pred_parts, top, title, path):
    """One 1600-row window overlay: scan / GT / pred."""
    bot = min(rgb.shape[0], top + CHUNK)
    crop = rgb[top:bot].copy()
    panels = []
    for label, curves, color in (
        ('scan', [], None),
        ('GT', gt_parts, (0, 180, 0)),
        ('pred', pred_parts, (220, 40, 40)),
    ):
        img = Image.fromarray(crop).copy()
        draw = ImageDraw.Draw(img)
        for curve in curves:
            for part in curve:
                p = np.asarray(part, float)
                # shift to window-local y
                pts = [(float(x), float(y - top)) for x, y in p if top <= y <= bot]
                if len(pts) >= 2:
                    draw.line(pts, fill=color, width=2)
        img.thumbnail((480, 480))
        canvas = Image.new('RGB', (480, 505), 'white')
        canvas.paste(img, (0, 25))
        ImageDraw.Draw(canvas).text((5, 5), f'{label} · {title}', fill='black')
        panels.append(canvas)
    out = Image.new('RGB', (1440, 505), 'white')
    for i, p in enumerate(panels):
        out.paste(p, (i * 480, 0))
    path.parent.mkdir(parents=True, exist_ok=True)
    out.save(path)


def main():
    z = np.load(C2F.parent / 'router2-cv.npz')
    ids = list(z['ids'])
    idx = z['idx']
    gain = z['v0_five_gain']
    OUT.mkdir(parents=True, exist_ok=True)
    atlas = OUT / 'atlas'
    atlas.mkdir(exist_ok=True)

    # --- collect per-well router scores + curve ink features ---
    rows = []
    feature_rows = []
    for i, w in enumerate(ids):
        if not (C2F / 'calib' / f'{w}.json.gz').is_file():
            continue
        r = json.load(gzip.open(RUN / f'convnext-track-layout/replay-pairs/{w}.json.gz', 'rt'))
        tops = [row['top'] for row in r['windows']]
        g = gain[idx == i]
        pay = well_payload(w, g, tops)
        ungated = score_mixed(pay['base'], pay['alt'], pay['ch'], pay['gt'], pay['zone'])
        # Label-assisted match tags for atlas / diagnostics only
        GA, PB = M._Parts(pay['gt']), M._Parts(pay['alt'])
        for ya in np.arange(math.floor(pay['zone'][:, 1].min() / CHUNK) * CHUNK, pay['zone'][:, 3].max(), CHUNK):
            k = int(ya // CHUNK)
            if k >= len(pay['ch']) or pay['ch'][k] != 'alt':
                continue
            zc = pay['zone'].copy()
            zc[:, 1] = np.maximum(zc[:, 1], ya)
            zc[:, 3] = np.minimum(zc[:, 3], ya + CHUNK)
            zc = zc[zc[:, 3] > zc[:, 1]]
            if not len(zc):
                continue
            G, _ = prepared(GA, zc)
            Pb, owners = prepared(PB, zc)
            if not Pb:
                continue
            Fb = fmatrix(Pb, G) if G else np.zeros((len(Pb), 0))
            keep = matched_mask_for_window(Pb, G, Fb) if len(G) else np.zeros(len(Pb), bool)
            for j, oi in enumerate(owners):
                frac = sample_curve_ink(pay['alt'][oi], pay['ink'])
                feature_rows.append(dict(
                    well=w, window=k, curve=oi, ink=frac, length=curve_length(pay['alt'][oi]),
                    matched=bool(keep[j]),
                ))
        # thr grid scores (reuse same ink)
        thr_scores = {}
        for thr in THRESHOLDS:
            filtered, dropped, _ = filter_alt(pay['alt'], pay['ink'], thr)
            s = score_mixed(pay['base'], filtered, pay['ch'], pay['gt'], pay['zone'])
            thr_scores[str(thr)] = dict(metrics=s.tolist(), dropped=dropped)
        rows.append(dict(
            well=w, ungated=ungated.tolist(), thr=thr_scores,
            n_alt_windows=int((pay['ch'] == 'alt').sum()),
        ))
        print(f'{w} ungated={ungated[0]:.4f} alt_win={(pay["ch"]=="alt").sum()}', flush=True)

    # Separation: matched vs unmatched ink
    matched_ink = [f['ink'] for f in feature_rows if f['matched']]
    unmatched_ink = [f['ink'] for f in feature_rows if not f['matched']]
    sep = dict(
        n_matched=len(matched_ink), n_unmatched=len(unmatched_ink),
        matched_ink_mean=float(np.mean(matched_ink)) if matched_ink else None,
        unmatched_ink_mean=float(np.mean(unmatched_ink)) if unmatched_ink else None,
        matched_ink_p10=float(np.percentile(matched_ink, 10)) if matched_ink else None,
        unmatched_ink_p90=float(np.percentile(unmatched_ink, 90)) if unmatched_ink else None,
    )

    # LOWO threshold selection
    wells = [r['well'] for r in rows]
    best = None
    lowo_detail = []
    for thr in THRESHOLDS:
        hold_deltas = []
        for hold in wells:
            # pick thr on train wells only by mean Δ
            train = [r for r in rows if r['well'] != hold]
            # fixed thr — still report LOWO Δ at this thr (threshold not re-fit per fold beyond using train mean sign)
            # Actually: choose among THRESHOLDS using train mean Δ, apply to hold
            scores = []
            for t in THRESHOLDS:
                d = np.mean([r['thr'][str(t)]['metrics'][0] - r['ungated'][0] for r in train])
                scores.append((d, t))
            t_star = max(scores)[1]
            hold_row = next(r for r in rows if r['well'] == hold)
            d_hold = hold_row['thr'][str(t_star)]['metrics'][0] - hold_row['ungated'][0]
            hold_deltas.append(dict(well=hold, thr=t_star, delta=d_hold))
        deltas = np.array([h['delta'] for h in hold_deltas])
        pos = deltas[deltas > 1e-9]
        share = float(pos.max() / pos.sum()) if len(pos) and pos.sum() > 0 else 0.0
        summary = dict(
            thr_policy='LOWO_argmax_train_mean',
            eq60=float(deltas.mean()),
            n_improved=int((deltas > 1e-9).sum()),
            max_share=share,
            extras_delta=float(np.mean([
                next(r for r in rows if r['well'] == h['well'])['thr'][str(h['thr'])]['metrics'][3]
                - next(r for r in rows if r['well'] == h['well'])['ungated'][3]
                for h in hold_deltas
            ])),
            hold=hold_deltas,
        )
        lowo_detail.append(summary)
        key = (summary['eq60'], -summary['max_share'], summary['n_improved'])
        if best is None or key > best[0]:
            best = (key, summary)

    # Fixed-threshold diagnostic (all-60, not LOWO)
    fixed = []
    for thr in THRESHOLDS:
        d = np.array([r['thr'][str(thr)]['metrics'][0] - r['ungated'][0] for r in rows])
        de = np.array([r['thr'][str(thr)]['metrics'][3] - r['ungated'][3] for r in rows])
        pos = d[d > 1e-9]
        fixed.append(dict(
            thr=thr, eq60=float(d.mean()), n_improved=int((d > 1e-9).sum()),
            max_share=float(pos.max() / pos.sum()) if len(pos) and pos.sum() > 0 else 0.0,
            extras_delta=float(de.mean()),
        ))

    gates = best[1]
    passed = (
        gates['eq60'] >= 0.0035
        and gates['n_improved'] >= 3
        and gates['max_share'] <= 0.50
        and gates['extras_delta'] <= 0.0 + 1e-9
    )

    # Atlas: top unmatched low-ink windows
    feat_u = sorted([f for f in feature_rows if not f['matched']], key=lambda f: f['ink'])[:8]
    for n, f in enumerate(feat_u):
        w = f['well']
        pay = None
        # reload light for atlas
        i = ids.index(w)
        r = json.load(gzip.open(RUN / f'convnext-track-layout/replay-pairs/{w}.json.gz', 'rt'))
        tops = [row['top'] for row in r['windows']]
        pay = well_payload(w, gain[idx == i], tops)
        top = f['window'] * CHUNK
        # window-local GT / that single pred curve
        gt_local = [[p for p in c] for c in pay['gt']]
        pred_one = [pay['alt'][f['curve']]]
        atlas_panel(pay['rgb'], gt_local, pred_one, top,
                    f"{w} w{f['window']} ink={f['ink']:.2f} unmatched",
                    atlas / f'{n:02d}_{w}_{f["window"]}.png')

    report = dict(
        experiment='viz_ink_cleanup_c2f_router',
        separation=sep,
        fixed_threshold=fixed,
        lowo=best[1],
        lowo_all=lowo_detail,
        gates_passed=passed,
        gate_bar=dict(eq60=0.0035, n_improved=3, max_share=0.50, extras_delta_max=0.0),
        n_wells=len(rows),
        n_feature_curves=len(feature_rows),
    )
    (OUT / 'result.json').write_text(json.dumps(report, indent=2))
    (OUT / 'features.jsonl').write_text('\n'.join(json.dumps(f) for f in feature_rows) + '\n')
    (OUT / 'REPORT.md').write_text(
        f"# Viz ink cleanup of router C2F extras\n\n"
        f"**LOWO eq60 Δ = {gates['eq60']:+.5f}** · improved {gates['n_improved']} · "
        f"max share {gates['max_share']:.3f} · extras Δ {gates['extras_delta']:+.4f}\n\n"
        f"Gates passed: **{passed}** (need +0.0035 / ≥3 wells / share≤0.5 / extras≤0).\n\n"
        f"## Ink separation (label-assisted diagnostic)\n\n"
        f"- matched mean ink `{sep['matched_ink_mean']}` (n={sep['n_matched']})\n"
        f"- unmatched mean ink `{sep['unmatched_ink_mean']}` (n={sep['n_unmatched']})\n"
        f"- matched p10 `{sep['matched_ink_p10']}` · unmatched p90 `{sep['unmatched_ink_p90']}`\n\n"
        f"Atlas: `{atlas}/` (lowest-ink unmatched C2F curves).\n"
    )
    print(json.dumps({k: report[k] for k in ('gates_passed', 'lowo', 'separation', 'fixed_threshold')}, indent=2), flush=True)
    return report


if __name__ == '__main__':
    main()
