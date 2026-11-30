"""Filter raw pixel-embedding graph curves using their native-resolution foreground map."""

import json

import numpy as np
from scipy.special import expit


def embedding_curve_features(parts, probability, metric):
    """Return eight observable features and the number of occupied 50-row bands."""
    height, width = probability.shape
    points = np.concatenate([metric._sample(part)[::4] for part in parts])
    x = np.rint(points[:, 0]).astype(np.int64).clip(0, width - 1)
    y = np.rint(points[:, 1]).astype(np.int64).clip(0, height - 1)
    # The graph can retrace a section. Count each sampled pixel once across all parts.
    y, x = np.divmod(np.unique(y * width + x), width)
    peaks = np.zeros(len(y), dtype=np.uint8)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            neighbors = probability[(y + dy).clip(0, height - 1), (x + dx).clip(0, width - 1)]
            np.maximum(peaks, neighbors, out=peaks)
    confidence = peaks.astype(np.float64) / 255
    bands = np.unique(y // 50)
    spread = np.quantile(x, 0.90) - np.quantile(x, 0.10)
    values = [
        confidence.mean(), np.quantile(confidence, 0.10), (confidence >= 0.95).mean(),
        np.log1p(len(y)), np.log1p(len(bands)), len(bands) / (bands[-1] - bands[0] + 1),
        np.log1p(len(parts)), np.log1p(spread),
    ]
    return values, len(bands)


def filter_embedding_curves(curves, probability, metric, model, *, learned=True):
    """Preserve the input order and null gaps of each retained raw curve.

    The graph and foreground map must come from the same scan and embedding detector.
    Pass the official scorer module and the fitted parameters from embedding_validity.json.
    Set learned=False to reproduce the confidence-and-coverage control.
    """
    probability = np.asarray(probability)
    if probability.ndim != 2 or probability.dtype != np.uint8 or probability.size == 0:
        raise ValueError("Expected a nonempty native-resolution uint8 probability map.")
    parsed = metric._parse_curves(curves, metric.ParticipantVisibleError, "embedding predictions")
    if not parsed:
        return []
    if isinstance(curves, str):
        curves = json.loads(curves)
    feats, bands = zip(*(embedding_curve_features(parts, probability, metric) for parts in parsed))
    feats, bands = np.asarray(feats), np.asarray(bands)
    confidence = feats[:, 0]
    ordinary = confidence >= model["confidence_floor"]
    strict = confidence >= model["strict_confidence_floor"]
    minimum_coverage = model["minimum_coverage"]
    ordinary_bands = bands[ordinary].sum()
    use_strict = ordinary_bands > 0 and bands[strict].sum() / ordinary_bands >= minimum_coverage
    keep = np.flatnonzero(strict if use_strict else ordinary)
    if learned and len(keep):
        beta = np.asarray(model["beta"])
        standardized = (feats[keep] - model["mu"]) / model["std"]
        probability_matched = expit(beta[0] + standardized @ beta[1:])
        proposed = keep[probability_matched >= model["score_threshold"]]
        # Preserve the coverage control on low-confidence scans where pruning is pervasive.
        if bands[proposed].sum() >= minimum_coverage * bands[keep].sum():
            keep = proposed
    return [curves[i] for i in keep]
