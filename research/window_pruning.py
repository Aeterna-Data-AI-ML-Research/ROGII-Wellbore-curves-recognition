"""Optional depth-local pruning for curves that survive the whole-well ranked filter."""

import json

import numpy as np
from scipy.special import expit

from research.embedding_filter import embedding_curve_features


def clip_to_depth(curve, top, bottom):
    """Clip a curve to a closed depth range without bridging excursions or existing gaps."""
    pieces = []
    for part in curve:
        y = part[:, 1]
        if y.max() < top or y.min() > bottom:
            continue
        if y.min() >= top and y.max() <= bottom:
            pieces.append(part)
            continue

        a, b = part[:-1], part[1:]
        dy = b[:, 1] - a[:, 1]
        moving = dy != 0
        t, u = np.zeros(len(dy)), np.ones(len(dy))
        t[moving] = (top - a[moving, 1]) / dy[moving]
        u[moving] = (bottom - a[moving, 1]) / dy[moving]
        lo, hi = np.maximum(np.minimum(t, u), 0), np.minimum(np.maximum(t, u), 1)
        inside = (lo < hi) & (moving | ((a[:, 1] >= top) & (a[:, 1] <= bottom)))
        indices = np.flatnonzero(inside)
        if not len(indices):
            continue
        # A segment ending outside the range separates the points on either side.
        split = (np.diff(indices) > 1) | (hi[indices[:-1]] < 1) | (lo[indices[1:]] > 0)
        for group in np.split(indices, np.flatnonzero(split) + 1):
            first, last = group[0], group[-1]
            start = a[first] + lo[first] * (b[first] - a[first])
            end = a[last] + hi[last] * (b[last] - a[last])
            pieces.append(np.vstack((start, b[group[:-1]], end)))
    return pieces


def prune_depth_windows(curves, probability, metric, model):
    """Score 1,600-row sections from full-well and local evidence, retaining original IDs.

    Inputs are the ranked whole-well predictions, their native uint8 foreground map,
    the competition scorer and the fitted window model. A removed section divides one
    trajectory into explicit parts. Adjacent accepted windows retain continuous geometry.
    """
    if isinstance(curves, str):
        curves = json.loads(curves)
    parsed = metric._parse_curves(curves, metric.ParticipantVisibleError, "ranked input")
    width = model["window_rows"]
    beta, means, scales = (np.asarray(model[key]) for key in ("beta", "mu", "sd"))
    result = []
    for original, parts in zip(curves, parsed):
        global_features, _ = embedding_curve_features(parts, probability, metric)
        first = max(0, int(min(part[:, 1].min() for part in parts)) // width)
        end = max(part[:, 1].max() for part in parts)
        last = min((len(probability) - 1) // width, int(end) // width)
        rejected = []
        for index in range(first, last + 1):
            local = clip_to_depth(parts, index * width, (index + 1) * width)
            if local:
                local_features, _ = embedding_curve_features(local, probability, metric)
                x = (np.asarray(global_features + local_features) - means) / scales
                if expit(beta[0] + x @ beta[1:]) < model["threshold"]:
                    rejected.append(index)
        if not rejected:
            result.append(original)
            continue

        kept = []
        top = 0
        for index in rejected:
            if top < index * width:
                kept.extend(clip_to_depth(parts, top, index * width))
            top = (index + 1) * width
        if top < end:
            kept.extend(clip_to_depth(parts, top, end))
        if kept:
            points = []
            for part in kept:
                if points:
                    points.append(None)
                points.extend(part.tolist())
            result.append(points)
    return result
