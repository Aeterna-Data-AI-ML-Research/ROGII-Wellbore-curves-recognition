"""Attribute the official mean loss to misses, extra predictions, and matched geometry."""

import numpy as np


def curve_pq_breakdown(metric, annotations, predictions, zones):
    """Return equal-window means for one supervised well, using the official matcher.

    Annotations, predictions and scoring rectangles may be Python lists or JSON
    strings. Each component is on the Curve-PQ scale. Adding the three losses to the
    score gives one, including windows where the model matches zero curves.
    """
    truth = metric._Parts(metric._parse_curves(annotations, ValueError, "annotations"))
    predicted = metric._Parts(metric._parse_curves(predictions, metric.ParticipantVisibleError, "predictions"))
    zones = metric._parse_zone(zones)
    window_rows = 1600
    first = int(np.floor(zones[:, 1].min() / window_rows)) * window_rows
    stop = int(np.ceil(zones[:, 3].max()))
    windows = []
    for start in range(first, stop, window_rows):
        clipped = zones.copy()
        clipped[:, 1] = np.maximum(clipped[:, 1], start)
        clipped[:, 3] = np.minimum(clipped[:, 3], start + window_rows)
        clipped = clipped[clipped[:, 3] > clipped[:, 1]]
        if not len(clipped):
            continue
        visible = truth.window(clipped)
        if not visible:
            continue
        pq, matched, missed, extra = metric._match(visible, predicted.window(clipped))
        denominator = 2 * matched + missed + extra
        windows.append((pq, missed / denominator, extra / denominator,
                        2 * matched / denominator - pq))
    if not windows:
        return None
    names = ["curve_pq", "missed_curve_loss", "extra_curve_loss", "matched_geometry_loss"]
    means = dict(zip(names, np.mean(windows, axis=0).tolist()))
    return {"windows": len(windows), **means}
