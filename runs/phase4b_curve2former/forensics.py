"""Extra-trace forensics for Phase 4B Stage 0 — diagnose duplicates / seams / off-ink."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent


def classify_extra(pred_xy: np.ndarray, gt_curves: list, ink_mask: np.ndarray | None = None, seam_xs: list[float] | None = None):
    """Crude taxonomy for a predicted polyline (Nx2)."""
    if len(pred_xy) < 2:
        return 'degenerate'
    # nearest GT lateral distance on shared rows
    best = float('inf')
    for curve in gt_curves:
        for part in curve:
            part = np.asarray(part, float)
            if len(part) < 2:
                continue
            y, ia, ib = np.intersect1d(pred_xy[:, 1], part[:, 1], return_indices=True)
            if not len(y):
                continue
            d = np.abs(pred_xy[ia, 0] - part[ib, 0]).mean()
            best = min(best, float(d))
    if best <= 2.0:
        return 'near_duplicate'
    if seam_xs and any(abs(float(pred_xy[:, 0].mean()) - sx) < 8 for sx in seam_xs):
        return 'seam_split'
    if ink_mask is not None:
        h, w = ink_mask.shape
        xs = np.clip(pred_xy[:, 0].astype(int), 0, w - 1)
        ys = np.clip(pred_xy[:, 1].astype(int), 0, h - 1)
        if ink_mask[ys, xs].mean() < 0.05:
            return 'off_ink'
    if best < 8:
        return 'identity_switch_suspect'
    return 'other_extra'


def deletion_headroom(matched: float, missed: float, extra: float):
    """Upper bound if all extras deleted with zero match loss (not aggregate-mean)."""
    # PQ ≈ matched / (matched + missed + extra); perfect deletion → extra=0
    denom = matched + missed
    return float(matched / denom) if denom > 0 else 0.0


def write_receipt(path: Path | None = None):
    path = path or (ROOT / 'forensics_stage0.json')
    if path.is_file():
        return json.loads(path.read_text())
    receipt = dict(note='Run stage0_run.py / baseline forensics to populate')
    path.write_text(json.dumps(receipt, indent=2))
    return receipt


if __name__ == '__main__':
    assert classify_extra(np.c_[np.arange(10), np.arange(10)], []) in {'other_extra', 'off_ink', 'degenerate'}
    print('forensics helpers ok', deletion_headroom(5, 1, 3))
