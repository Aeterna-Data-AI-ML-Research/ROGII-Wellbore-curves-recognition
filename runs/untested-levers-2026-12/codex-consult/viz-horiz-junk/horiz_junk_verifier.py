"""Drop near-horizontal C2F extras inside router alt windows (viz geometry lever).

Atlas of unmatched C2F curves shows dense horizontal red bars across VDL/SECTORS
tracks. On 9bf40035 w1: matched mean|dx/dy|≈1.38 vs unmatched ≈13.7.

Hypothesis: a prediction-only mean-edge-slope cutoff removes unmatched horizontals
without deleting real depth-following curves.

Gates vs ungated router on calib_60:
  eq60 Δ ≥ +0.0035, ≥3 improved wells, max share of positive ≤ 0.50, extras Δ ≤ 0.
LOWO chooses slope cutoff among SLOPES; no labels at test time.
"""
from __future__ import annotations

import gzip
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.optimize import linear_sum_assignment

HERE = Path(__file__).resolve().parent
C2F = HERE.parents[1] / "router" / "c2f"
sys.path[:0] = [str(C2F), str(C2F.parent)]
from assemble import assemble  # noqa: E402
from ceiling_cleanup import prepared, fmatrix  # noqa: E402
from e2e_replay import load_base, load_c2f, window_choice  # noqa: E402
from parity import M, gt_for, RUN, sm  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
OUT = HERE
CHUNK = 1600
# mean |Δx/Δy| along edges; higher = more horizontal
SLOPES = [1.5, 2.0, 3.0, 4.0, 6.0, 8.0, 12.0, 20.0]
GATES = dict(eq60=0.0035, n_improved=3, max_share=0.50)


def mean_abs_slope(parts) -> float:
    ratios = []
    for part in parts:
        a = np.asarray(part, float)
        if len(a) < 2:
            continue
        d = np.diff(a, axis=0)
        seg = np.linalg.norm(d, axis=1)
        m = seg > 1e-6
        if not m.any():
            continue
        ratios.append(np.abs(d[m, 0]) / np.maximum(np.abs(d[m, 1]), 1e-3))
    if not ratios:
        return 0.0
    return float(np.mean(np.concatenate(ratios)))


def curve_length(parts) -> float:
    s = 0.0
    for part in parts:
        p = np.asarray(part, float)
        if len(p) >= 2:
            s += float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum())
    return s


def filter_alt(alt, max_slope: float):
    kept, dropped, scores = [], 0, []
    for curve in alt:
        sl = mean_abs_slope(curve)
        scores.append(sl)
        if sl <= max_slope:
            kept.append(curve)
        else:
            dropped += 1
    return kept, dropped, scores


def score_mixed(base, alt, ch, gt, zone):
    if not (ch == "alt").any():
        return np.array(M.score_well(gt, base, zone, chunk=CHUNK, details=True), float)
    mixed = assemble(base, alt, ch)
    return np.array(M.score_well(gt, mixed, zone, chunk=CHUNK, details=True), float)


def atlas_panel(rgb, gt_parts, pred_parts, top, title, path):
    bot = min(rgb.shape[0], top + CHUNK)
    crop = rgb[top:bot].copy()
    panels = []
    for label, curves, color in (
        ("scan", [], None),
        ("GT", gt_parts, (0, 180, 0)),
        ("pred", pred_parts, (220, 40, 40)),
    ):
        img = Image.fromarray(crop).copy()
        draw = ImageDraw.Draw(img)
        for curve in curves:
            for part in curve:
                p = np.asarray(part, float)
                pts = [(float(x), float(y - top)) for x, y in p if top <= y <= bot]
                if len(pts) >= 2:
                    draw.line(pts, fill=color, width=2)
        img.thumbnail((480, 480))
        canvas = Image.new("RGB", (480, 505), "white")
        canvas.paste(img, (0, 25))
        ImageDraw.Draw(canvas).text((5, 5), f"{label} · {title}", fill="black")
        panels.append(canvas)
    out = Image.new("RGB", (1440, 505), "white")
    for i, p in enumerate(panels):
        out.paste(p, (i * 480, 0))
    path.parent.mkdir(parents=True, exist_ok=True)
    out.save(path)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    atlas = OUT / "atlas"
    atlas.mkdir(exist_ok=True)
    z = np.load(C2F.parent / "router2-cv.npz")
    ids = list(map(str, z["ids"]))
    idx = z["idx"]
    gain = z["v0_five_gain"]
    rows, feature_rows = [], []
    t0 = time.time()
    for i, w in enumerate(ids):
        if not (C2F / "calib" / f"{w}.json.gz").is_file():
            continue
        raw = json.load(gzip.open(RUN / f"convnext-track-layout/replay-pairs/{w}.json.gz", "rt"))
        tops = [r["top"] for r in raw["windows"]]
        g = gain[idx == i]
        base, bscore = load_base(w)
        alt = load_c2f(w)
        gt, zone = gt_for(w)
        # height without full RGB decode when possible
        tiff = RUN / "phase3a-retry/calib-backup/inputs" / f"train_images_{sm[w]}" / f"{w}.tif"
        with Image.open(tiff) as im:
            height = im.height
        ch = window_choice(w, g, tops, height, 0.03, 0.124)
        ungated = score_mixed(base, alt, ch, gt, zone)

        # label-assisted features on alt windows only
        GA, PB = M._Parts(gt), M._Parts(alt)
        for ya in np.arange(
            math.floor(zone[:, 1].min() / CHUNK) * CHUNK, zone[:, 3].max(), CHUNK
        ):
            k = int(ya // CHUNK)
            if k >= len(ch) or ch[k] != "alt":
                continue
            zc = zone.copy()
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
            keep = np.zeros(len(Pb), bool)
            if len(G):
                r, c = linear_sum_assignment(-Fb)
                ok = Fb[r, c] >= M.PAIR_F_MIN
                keep[r[ok]] = True
            for j, oi in enumerate(owners):
                feature_rows.append(
                    dict(
                        well=w,
                        window=k,
                        curve=oi,
                        slope=mean_abs_slope(alt[oi]),
                        length=curve_length(alt[oi]),
                        matched=bool(keep[j]),
                    )
                )

        thr_scores = {}
        for thr in SLOPES:
            filtered, dropped, _ = filter_alt(alt, thr)
            s = score_mixed(base, filtered, ch, gt, zone)
            thr_scores[str(thr)] = dict(metrics=s.tolist(), dropped=dropped)
        rows.append(
            dict(
                well=w,
                ungated=ungated.tolist(),
                thr=thr_scores,
                n_alt_windows=int((ch == "alt").sum()),
            )
        )
        print(
            f"{i+1}/60 {w} ung={ungated[0]:.4f} alt_win={(ch=='alt').sum()} "
            f"s2={thr_scores['2.0']['metrics'][0]-ungated[0]:+.5f} "
            f"s6={thr_scores['6.0']['metrics'][0]-ungated[0]:+.5f}",
            flush=True,
        )

    matched_s = [f["slope"] for f in feature_rows if f["matched"]]
    unmatched_s = [f["slope"] for f in feature_rows if not f["matched"]]
    sep = dict(
        n_matched=len(matched_s),
        n_unmatched=len(unmatched_s),
        matched_slope_mean=float(np.mean(matched_s)) if matched_s else None,
        unmatched_slope_mean=float(np.mean(unmatched_s)) if unmatched_s else None,
        matched_slope_p90=float(np.percentile(matched_s, 90)) if matched_s else None,
        unmatched_slope_p50=float(np.percentile(unmatched_s, 50)) if unmatched_s else None,
    )

    wells = [r["well"] for r in rows]
    best = None
    for thr in SLOPES:
        hold_deltas = []
        for hold in wells:
            train = [r for r in rows if r["well"] != hold]
            scores = []
            for t in SLOPES:
                d = np.mean([r["thr"][str(t)]["metrics"][0] - r["ungated"][0] for r in train])
                scores.append((d, t))
            t_star = max(scores)[1]
            hold_row = next(r for r in rows if r["well"] == hold)
            d_hold = hold_row["thr"][str(t_star)]["metrics"][0] - hold_row["ungated"][0]
            de = (
                hold_row["thr"][str(t_star)]["metrics"][3]
                - hold_row["ungated"][3]
            )
            hold_deltas.append(dict(well=hold, thr=t_star, delta=d_hold, extras_delta=de))
        deltas = np.array([h["delta"] for h in hold_deltas])
        extras = np.array([h["extras_delta"] for h in hold_deltas])
        pos = deltas[deltas > 1e-9]
        summary = dict(
            thr_policy="LOWO_argmax_train_mean",
            eq60=float(deltas.mean()),
            n_improved=int((deltas > 1e-9).sum()),
            max_share=float(pos.max() / pos.sum()) if len(pos) and pos.sum() > 0 else 0.0,
            extras_delta=float(extras.mean()),
            hold=hold_deltas,
        )
        key = (summary["eq60"], -summary["max_share"], summary["n_improved"])
        if best is None or key > best[0]:
            best = (key, summary)

    fixed = []
    for thr in SLOPES:
        d = np.array([r["thr"][str(thr)]["metrics"][0] - r["ungated"][0] for r in rows])
        de = np.array([r["thr"][str(thr)]["metrics"][3] - r["ungated"][3] for r in rows])
        pos = d[d > 1e-9]
        fixed.append(
            dict(
                thr=thr,
                eq60=float(d.mean()),
                n_improved=int((d > 1e-9).sum()),
                max_share=float(pos.max() / pos.sum()) if len(pos) and pos.sum() > 0 else 0.0,
                extras_delta=float(de.mean()),
            )
        )

    gates = best[1]
    passed = (
        gates["eq60"] >= GATES["eq60"]
        and gates["n_improved"] >= GATES["n_improved"]
        and gates["max_share"] <= GATES["max_share"]
        and gates["extras_delta"] <= 1e-9
    )

    # atlas: highest-slope unmatched
    feat_u = sorted([f for f in feature_rows if not f["matched"]], key=lambda f: -f["slope"])[:8]
    for n, f in enumerate(feat_u):
        w = f["well"]
        i = ids.index(w)
        raw = json.load(gzip.open(RUN / f"convnext-track-layout/replay-pairs/{w}.json.gz", "rt"))
        tops = [r["top"] for r in raw["windows"]]
        g = gain[idx == i]
        base, _ = load_base(w)
        alt = load_c2f(w)
        gt, zone = gt_for(w)
        tiff = RUN / "phase3a-retry/calib-backup/inputs" / f"train_images_{sm[w]}" / f"{w}.tif"
        with Image.open(tiff) as im:
            rgb = np.asarray(im.convert("RGB"))
            height = im.height
        ch = window_choice(w, g, tops, height, 0.03, 0.124)
        top = f["window"] * CHUNK
        atlas_panel(
            rgb,
            gt,
            [alt[f["curve"]]],
            top,
            f"{w} w{f['window']} slope={f['slope']:.1f} unmatched",
            atlas / f"{n:02d}_{w}_{f['window']}.png",
        )

    report = dict(
        experiment="viz_horiz_junk_c2f_router",
        separation=sep,
        fixed_threshold=fixed,
        lowo=gates,
        gates_passed=passed,
        gate_bar=GATES,
        n_wells=len(rows),
        n_feature_curves=len(feature_rows),
        elapsed_s=time.time() - t0,
        note_ridge_snap="aborted early: snap_r5_c12 Δ≈−0.01/well on first 3; oracle_lateral broken/aggressive",
    )
    (OUT / "result.json").write_text(json.dumps(report, indent=2))
    (OUT / "features.jsonl").write_text("\n".join(json.dumps(f) for f in feature_rows) + "\n")
    (OUT / "REPORT.md").write_text(
        f"# Viz horizontal-junk filter on router C2F extras\n\n"
        f"**LOWO eq60 Δ = {gates['eq60']:+.5f}** · improved {gates['n_improved']} · "
        f"max share {gates['max_share']:.3f} · extras Δ {gates['extras_delta']:+.4f}\n\n"
        f"Gates passed: **{passed}** (need +0.0035 / ≥3 / share≤0.5 / extras≤0).\n\n"
        f"## Slope separation (label-assisted)\n\n"
        f"- matched mean slope `{sep['matched_slope_mean']}` (n={sep['n_matched']})\n"
        f"- unmatched mean slope `{sep['unmatched_slope_mean']}` (n={sep['n_unmatched']})\n"
        f"- matched p90 `{sep['matched_slope_p90']}` · unmatched p50 `{sep['unmatched_slope_p50']}`\n\n"
        f"## Fixed thresholds\n\n"
        + "\n".join(
            f"- thr={t['thr']}: eq60 {t['eq60']:+.5f}, improved {t['n_improved']}, "
            f"share {t['max_share']:.3f}, extras {t['extras_delta']:+.4f}"
            for t in fixed
        )
        + f"\n\nAtlas: `{atlas}/`\n"
    )
    print(
        json.dumps(
            {k: report[k] for k in ("gates_passed", "lowo", "separation", "fixed_threshold")},
            indent=2,
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
