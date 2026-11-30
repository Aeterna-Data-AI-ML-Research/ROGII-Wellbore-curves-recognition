"""Development-only diagnostic of the curve identity encoded in the training PNGs."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from skimage.measure import approximate_polygon

from benchmark import clip_zones, load_metric, validation_spans
from research.experiment import COLUMNS, score_window, select_wells


def instance_centerlines(mask):
    """Reconstruct a centerline separately for each nonzero value inside this window."""
    predictions = []
    for value in np.unique(mask):
        if value == 0:
            continue
        y, x = np.where(mask == value)
        rows, starts = np.unique(y, return_index=True)
        ends = np.r_[starts[1:], len(y)]
        # np.where visits each row from left to right, so choose its median column.
        center = (x[(starts + ends - 1) // 2] + x[(starts + ends) // 2]) / 2
        points = np.column_stack([center, rows])
        parts = []
        for piece in np.split(points, np.flatnonzero(np.diff(rows) > 1) + 1):
            if len(piece) >= 2:
                if parts:
                    parts.append(None)
                parts.extend(np.rint(approximate_polygon(piece, tolerance=0.75)).astype(int).tolist())
        if parts:
            predictions.append(parts)
    return predictions


def mask_diagnostic(data, metric=None):
    labels = pd.read_csv(data / 'train_curves_b12.csv', dtype={'id': str})
    if metric is None:
        metric = load_metric(data / 'metric.py')
    results, purities = [], []
    multiple = 0
    for row in select_wells(labels, 'development').itertuples(index=False):
        with Image.open(data / 'train_masks_b12' / f'{row.id}.png') as png:
            mask = np.asarray(png)
        truth = metric._parse_curves(row.curves, ValueError, 'truth')
        modes = set()
        for instance in truth:
            xy = np.rint(np.vstack(instance)).astype(int)
            x, y = xy.T
            inside = (x >= 0) & (x < mask.shape[1]) & (y >= 0) & (y < mask.shape[0])
            hits = mask[y[inside], x[inside]]
            if len(hits):
                count = np.bincount(hits, minlength=2)
                mode = 1 + int(np.argmax(count[1:]))
                purities.append(float(count[mode] / len(hits)))
                if count[mode]:
                    modes.add(mode)
        multiple += len(modes) > 1
        zones = json.loads(row.zone)
        measurements = []
        for start, end in validation_spans(zones, len(mask), 3):
            pred = instance_centerlines(mask[start:end])
            zone = np.asarray(clip_zones(zones, [(start, end)]))
            score = score_window(metric, truth, pred, zone, start)
            if score is not None:
                measurements.append(score)
        results.append(np.mean(measurements, axis=0))
    return {'wells': len(results), 'wells_with_multiple_dominant_ids': multiple,
            'curves_probed': len(purities), 'median_vertex_purity': float(np.median(purities)),
            'summary': dict(zip(COLUMNS, np.mean(results, axis=0).tolist()))}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=Path('data'))
    parser.add_argument('--output', type=Path, default=Path('runs/multibatch/mask-diagnostic.json'))
    args = parser.parse_args()
    report = mask_diagnostic(args.data)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
