"""Split an existing merged trace when ink color and simultaneous depth support agree."""

import numpy as np


def split_trace(trace, image):
    # The reference decoder inserts null between its skeleton chains. Keep every
    # chain intact so a steep segment or a dashed line can stay with its parent.
    breaks = [-1, *(i for i, p in enumerate(trace) if p is None), len(trace)]
    parts = [np.asarray(trace[a + 1:b], dtype=int) for a, b in zip(breaks, breaks[1:]) if b > a + 1]
    if len(parts) < 2:
        return [trace]
    color, lengths, depths = [], [], []
    for p in parts:
        x, y = p.T
        # Source chains are depth ordered. Collapse duplicate rows before measuring overlap.
        rows, index, count = np.unique(y, return_inverse=True, return_counts=True)
        xs = np.bincount(index, weights=x) / count
        depths.append((rows, xs))
        samples = image[y, x].astype(float)
        chroma = samples - samples.mean(axis=1, keepdims=True)
        color.append(np.median(chroma, axis=0))
        lengths.append(np.hypot(*np.diff(p, axis=0).T).sum())
    colors = np.asarray(color)
    weights = np.maximum(lengths, 1)
    # Deterministic weighted two-means groups chains by chromaticity.
    mean = np.average(colors, weights=weights, axis=0)
    first = colors[np.argmax(np.sum((colors - mean) ** 2, axis=1))]
    second = colors[np.argmax(np.sum((colors - first) ** 2, axis=1))]
    centers = np.stack([first, second])
    for _ in range(6):
        group = ((colors[:, None] - centers) ** 2).sum(axis=2).argmin(axis=1)
        if group.min() == group.max():
            return [trace]
        updated = np.stack([np.average(colors[group == i], weights=weights[group == i], axis=0)
                            for i in (0, 1)])
        if np.allclose(centers, updated):
            break
        centers = updated
    if np.linalg.norm(centers[0] - centers[1]) < 26:
        return [trace]
    lo = min(r[0] for r, _ in depths)
    size = max(r[-1] for r, _ in depths) - lo + 1
    if size < 160:
        return [trace]
    positions = np.full((2, size), np.nan)
    for i, (rows, xs) in enumerate(depths):
        support = np.arange(rows[0], rows[-1] + 1)
        positions[group[i], support - lo] = np.interp(support, rows, xs)
    available = np.isfinite(positions)
    shorter = int(available.sum(axis=1).min())
    separated = np.sum((available[0] & available[1]) & (np.abs(positions[0] - positions[1]) >= 12))
    if shorter < 150 or separated < max(70, 0.20 * shorter):
        return [trace]
    out = [[], []]
    for k, part in zip(group, parts):
        if out[k]:
            out[k].append(None)
        out[k].extend(part.tolist())
    return out


def split_merged_ink(curves, image):
    result = []
    # The original decoder orders parents by support. Spend the remaining
    # competition curve budget on the longest qualified parents first.
    spare = 300 - len(curves)
    for curve in curves:
        parts = split_trace(curve, image) if spare > 0 else [curve]
        spare -= len(parts) - 1
        result.extend(parts)
    return result


def decode_ink_split(reference, mask, image):
    return split_merged_ink(reference(mask, image), image)


def partition_ink(reference, mask, image):
    """Development ablation that decodes ink classes separately within a labeled window."""
    from scipy.ndimage import uniform_filter

    rgb = image.astype(np.float32) / 255
    darkness = (1 - rgb.min(axis=2)) * mask
    total = uniform_filter(darkness, size=7) + 1e-6
    channels = [uniform_filter(darkness * rgb[:, :, i], size=7) / total for i in range(3)]
    r, g, b = channels
    opponent = np.stack([r - (b + g) / 2, g - (r + b) / 2, b - (r + g) / 2], axis=-1)
    kind = np.where(opponent.max(axis=-1) > 0.09, opponent.argmax(axis=-1) + 1, 0)
    curves = []
    for value in np.unique(kind[mask]):
        curves.extend(reference(mask & (kind == value), image))
    if len(curves) > 300:
        curves.sort(key=lambda curve: sum(point is not None for point in curve), reverse=True)
    return curves[:300]
