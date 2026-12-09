"""Viz/data levers on ungated router assembly: lateral ink-ridge snap + dual-ink split.

Hypothesis: remaining router-window error is mislocated / merged traces (not extras).
  1) Snap each polyline vertex laterally to the darkest pixel in ±R (optional contrast gate).
  2) Apply research/ink_split dual-color merge split on the assembled curves.
  3) Label-assisted oracle: move x toward nearest GT x at same row (ceiling for pure lateral fix).

Gates vs ungated router on calib_60: eq60 Δ≥+0.0035, ≥3 wells, max share≤0.50, extras Δ≤0.
"""
from __future__ import annotations

import gzip
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None

REPO = Path("/Volumes/pics/kaggle/oil").resolve()
OUT = REPO / "runs/untested-levers-2026-12/codex-consult/viz-ridge-snap"
sys.path[:0] = [
    str(REPO / "runs/untested-levers-2026-12/router/c2f"),
    str(REPO / "runs/untested-levers-2026-12/router"),
    str(REPO / "research"),
]
from assemble import assemble  # noqa: E402
from e2e_replay import load_base, load_c2f, window_choice  # noqa: E402
from ink_split import split_merged_ink  # noqa: E402
from parity import M, gt_for, RUN, sm  # noqa: E402

THR, TAU = 0.03, 0.0
RADII = [3, 5, 8, 12]
CONTRAST = [0.0, 12.0, 24.0]  # gray range inside window required to snap
GATES = dict(eq60=0.0035, n_improved=3, max_share=0.50)


def gray(rgb: np.ndarray) -> np.ndarray:
    return rgb.mean(2).astype(np.float32)


def snap_part(part: np.ndarray, g: np.ndarray, radius: int, min_contrast: float) -> np.ndarray:
    a = np.asarray(part, float)
    if len(a) < 2 or radius <= 0:
        return a.copy()
    h, w = g.shape
    out = a.copy()
    for i, (x, y) in enumerate(a):
        yi = int(round(y))
        xi = int(round(x))
        if not (0 <= yi < h):
            continue
        lo = max(0, xi - radius)
        hi = min(w, xi + radius + 1)
        if hi <= lo:
            continue
        row = g[yi, lo:hi]
        if float(row.max() - row.min()) < min_contrast:
            continue
        # darkest = ink; break ties toward original x
        j = int(np.argmin(row))
        out[i, 0] = lo + j
    return out


def snap_curves(curves, g, radius, min_contrast):
    return [[snap_part(p, g, radius, min_contrast) for p in parts] for parts in curves]


def curves_to_ink_split_format(curves):
    """ink_split expects None-separated int chains; router uses list-of-parts."""
    out = []
    for parts in curves:
        trace = []
        for i, p in enumerate(parts):
            if i:
                trace.append(None)
            arr = np.asarray(p, float)
            trace.extend([[int(round(x)), int(round(y))] for x, y in arr])
        out.append(trace)
    return out


def ink_split_to_curves(traces):
    curves = []
    for trace in traces:
        parts, cur = [], []
        for pt in trace:
            if pt is None:
                if len(cur) >= 2:
                    parts.append(np.asarray(cur, float))
                cur = []
            else:
                cur.append(pt)
        if len(cur) >= 2:
            parts.append(np.asarray(cur, float))
        if parts:
            curves.append(parts)
    return curves


def apply_ink_split(curves, rgb):
    traces = curves_to_ink_split_format(curves)
    split = split_merged_ink(traces, rgb)
    return ink_split_to_curves(split)


def oracle_lateral(curves, gt_parts, zone, chunk=1600):
    """Move each pred vertex x toward nearest GT x on the same integer row (diagnostic)."""
    # build per-row GT x lists from all GT parts
    row_xs = {}
    for parts in gt_parts:
        for p in parts:
            a = np.asarray(p, float)
            for x, y in a:
                yi = int(round(y))
                row_xs.setdefault(yi, []).append(float(x))
    for yi in row_xs:
        row_xs[yi] = np.asarray(row_xs[yi], float)

    out = []
    for parts in curves:
        new_parts = []
        for p in parts:
            a = np.asarray(p, float).copy()
            for i, (x, y) in enumerate(a):
                yi = int(round(y))
                xs = row_xs.get(yi)
                if xs is None or len(xs) == 0:
                    continue
                a[i, 0] = xs[np.argmin(np.abs(xs - x))]
            new_parts.append(a)
        out.append(new_parts)
    return out


def score(gt, curves, zone):
    return np.array(M.score_well(gt, curves, zone, chunk=1600, details=True), float)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    z = np.load(REPO / "runs/untested-levers-2026-12/router/router2-cv.npz")
    ids = list(map(str, z["ids"]))
    idx = z["idx"]
    gain = z["v0_five_gain"]
    batch = json.load(open(REPO / "runs/event-v3/shards/splits.json"))["batch"]

    rows = []
    t0 = time.time()
    for i, w in enumerate(ids):
        raw = json.load(gzip.open(RUN / f"convnext-track-layout/replay-pairs/{w}.json.gz", "rt"))
        tops = [r["top"] for r in raw["windows"]]
        g_gain = gain[idx == i]
        tiff = RUN / "phase3a-retry/calib-backup/inputs" / f"train_images_{batch[w]}" / f"{w}.tif"
        with Image.open(tiff) as im:
            rgb = np.asarray(im.convert("RGB"))
            height = im.height
        g = gray(rgb)
        ch = window_choice(w, g_gain, tops, height, THR, TAU)
        base, bscore = load_base(w)
        alt = load_c2f(w)
        gt, zone = gt_for(w)
        mixed = assemble(base, alt, ch) if (ch == "alt").any() else base
        ung = score(gt, mixed, zone)

        variants = {}
        # ridge snaps
        for R in RADII:
            for C in CONTRAST:
                key = f"snap_r{R}_c{C:g}"
                snapped = snap_curves(mixed, g, R, C)
                s = score(gt, snapped, zone)
                variants[key] = dict(metrics=s.tolist(), delta=float(s[0] - ung[0]),
                                     extras_delta=float(s[3] - ung[3]))
        # ink split
        split = apply_ink_split(mixed, rgb)
        s_split = score(gt, split, zone)
        variants["ink_split"] = dict(metrics=s_split.tolist(), delta=float(s_split[0] - ung[0]),
                                     extras_delta=float(s_split[3] - ung[3]),
                                     n_curves=(len(mixed), len(split)))
        # snap then split (best radius mid)
        snap5 = snap_curves(mixed, g, 5, 12.0)
        both = apply_ink_split(snap5, rgb)
        s_both = score(gt, both, zone)
        variants["snap5c12_then_split"] = dict(metrics=s_both.tolist(),
                                               delta=float(s_both[0] - ung[0]),
                                               extras_delta=float(s_both[3] - ung[3]))
        # oracle lateral
        ora = oracle_lateral(mixed, gt, zone)
        s_ora = score(gt, ora, zone)
        variants["oracle_lateral"] = dict(metrics=s_ora.tolist(),
                                          delta=float(s_ora[0] - ung[0]),
                                          extras_delta=float(s_ora[3] - ung[3]))

        rows.append(dict(well=w, ungated=ung.tolist(), variants=variants))
        print(
            f"{i+1}/60 {w} ung={ung[0]:.4f} "
            f"ora={variants['oracle_lateral']['delta']:+.4f} "
            f"split={variants['ink_split']['delta']:+.4f} "
            f"snap5c12={variants['snap_r5_c12']['delta']:+.4f}",
            flush=True,
        )

    # fixed-policy summaries
    keys = list(rows[0]["variants"].keys())
    fixed = []
    for k in keys:
        d = np.array([r["variants"][k]["delta"] for r in rows])
        de = np.array([r["variants"][k]["extras_delta"] for r in rows])
        pos = d[d > 1e-9]
        fixed.append(dict(
            variant=k,
            eq60=float(d.mean()),
            n_improved=int((d > 1e-9).sum()),
            max_share=float(pos.max() / pos.sum()) if len(pos) and pos.sum() > 0 else 0.0,
            extras_delta=float(de.mean()),
            n_hurt=int((d < -1e-9).sum()),
        ))
    fixed.sort(key=lambda x: (-x["eq60"], x["max_share"]))

    # LOWO among deployable (exclude oracle)
    deployable = [k for k in keys if k != "oracle_lateral"]
    hold_deltas = []
    for hold in [r["well"] for r in rows]:
        train = [r for r in rows if r["well"] != hold]
        scores = []
        for k in deployable:
            scores.append((np.mean([r["variants"][k]["delta"] for r in train]), k))
        k_star = max(scores)[1]
        hold_row = next(r for r in rows if r["well"] == hold)
        hold_deltas.append(dict(well=hold, variant=k_star, delta=hold_row["variants"][k_star]["delta"],
                                extras_delta=hold_row["variants"][k_star]["extras_delta"]))
    hd = np.array([h["delta"] for h in hold_deltas])
    he = np.array([h["extras_delta"] for h in hold_deltas])
    pos = hd[hd > 1e-9]
    lowo = dict(
        policy="LOWO_argmax_train_mean_deployable",
        eq60=float(hd.mean()),
        n_improved=int((hd > 1e-9).sum()),
        max_share=float(pos.max() / pos.sum()) if len(pos) and pos.sum() > 0 else 0.0,
        extras_delta=float(he.mean()),
        hold=hold_deltas,
    )
    passed = (
        lowo["eq60"] >= GATES["eq60"]
        and lowo["n_improved"] >= GATES["n_improved"]
        and lowo["max_share"] <= GATES["max_share"]
        and lowo["extras_delta"] <= 1e-9
    )
    ora_eq = next(f for f in fixed if f["variant"] == "oracle_lateral")["eq60"]

    report = dict(
        experiment="viz_ridge_snap_ink_split",
        gates_passed=passed,
        gate_bar=GATES,
        lowo=lowo,
        fixed_threshold=fixed,
        oracle_lateral_eq60=ora_eq,
        n_wells=len(rows),
        elapsed_s=time.time() - t0,
    )
    (OUT / "result.json").write_text(json.dumps(report, indent=2))
    (OUT / "per_well.json").write_text(json.dumps(rows))
    top = fixed[:6]
    (OUT / "REPORT.md").write_text(
        f"# Viz ridge-snap + dual-ink split on ungated router\n\n"
        f"**LOWO eq60 Δ = {lowo['eq60']:+.5f}** · improved {lowo['n_improved']} · "
        f"max share {lowo['max_share']:.3f} · extras Δ {lowo['extras_delta']:+.4f}\n\n"
        f"Gates passed: **{passed}** (need +0.0035 / ≥3 / share≤0.5 / extras≤0).\n\n"
        f"Oracle lateral (label-assisted) eq60 Δ = **{ora_eq:+.5f}** "
        f"(upper bound for pure x-snap).\n\n"
        f"## Top fixed variants\n\n"
        + "\n".join(
            f"- `{t['variant']}`: eq60 {t['eq60']:+.5f}, improved {t['n_improved']}, "
            f"share {t['max_share']:.3f}, extras {t['extras_delta']:+.4f}, hurt {t['n_hurt']}"
            for t in top
        )
        + "\n"
    )
    print(json.dumps({k: report[k] for k in ("gates_passed", "lowo", "oracle_lateral_eq60", "fixed_threshold")}, indent=2), flush=True)


if __name__ == "__main__":
    main()
