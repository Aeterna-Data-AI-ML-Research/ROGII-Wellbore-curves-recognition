"""Label-free lateral NMS for Curve2Former tracks.

Near-duplicate suppression: shared rows with |dx| <= max_dist (default **2 px**),
fraction = shared / min(len_a, len_b). Suppress lower-score track when overlap >= 0.60.

Note: a 4 px gate would delete true 3 px-separated braided curves (Phase 4A seam fixture).
Duplicates from seam/query copies sit at |dx|≲1–2 px; crowded ink often sits at 3–4 px.
"""
from __future__ import annotations
import numpy as np
from decode import Track, key


def row_overlap(a: np.ndarray, b: np.ndarray, max_dist: float = 2.0):
    """Return (shared_count, overlap_fraction, mean_|dx|_on_close)."""
    if len(a) < 2 or len(b) < 2:
        return 0, 0.0, float('inf')
    ya, yb = a[:, 1], b[:, 1]
    y, ia, ib = np.intersect1d(ya, yb, return_indices=True)
    if not len(y):
        return 0, 0.0, float('inf')
    d = np.abs(a[ia, 0] - b[ib, 0])
    close = d <= max_dist
    shared = int(close.sum())
    frac = shared / float(min(len(a), len(b)))
    mean_d = float(d[close].mean()) if shared else float('inf')
    return shared, frac, mean_d


def lateral_nms(
    tracks: list[Track],
    *,
    max_dist: float = 2.0,
    min_overlap: float = 0.60,
    min_shared_rows: int = 2,
) -> list[Track]:
    ranked = sorted(tracks, key=lambda t: (-t.score, key(t)))
    kept: list[Track] = []
    for t in ranked:
        drop = False
        for k in kept:
            shared, frac, _ = row_overlap(t.xy, k.xy, max_dist=max_dist)
            if shared >= min_shared_rows and frac >= min_overlap:
                drop = True
                break
        if not drop:
            kept.append(t)
    return sorted(kept, key=key)


def nms_curves(curves: list, scores: list[float] | None = None, **kwargs):
    """Apply NMS to list-of-parts curves using median-x track proxies."""
    tracks = []
    for i, curve in enumerate(curves):
        pts = np.concatenate([np.asarray(p, float) for p in curve if len(p)]) if curve else np.empty((0, 2))
        if len(pts) < 2:
            continue
        score = 1.0 if scores is None else float(scores[i])
        tracks.append(Track(pts, np.eye(4)[i % 4], score))
    kept = lateral_nms(tracks, **kwargs)
    return [[t.xy] for t in kept]


def fixture_3px_seam_ok() -> bool:
    """Two true tracks 3 px apart across a seam must both survive (default NMS)."""
    y = np.arange(0, 256, 2.0)
    a = Track(np.c_[np.full(len(y), 1660.0), y], np.array([1., 0, 0, 0]), 0.9)
    b = Track(np.c_[np.full(len(y), 1663.0), y], np.array([0., 1, 0, 0]), 0.85)
    out = lateral_nms([a, b])  # default max_dist=2
    xs = sorted(float(t.xy[:, 0].mean()) for t in out)
    # Near-duplicate at 1 px must collapse
    c = Track(np.c_[np.full(len(y), 1660.5), y], np.array([0., 0, 1, 0]), 0.8)
    collapsed = lateral_nms([a, c])
    return (
        len(out) == 2 and abs(xs[0] - 1660) < 1e-6 and abs(xs[1] - 1663) < 1e-6
        and len(collapsed) == 1
    )
