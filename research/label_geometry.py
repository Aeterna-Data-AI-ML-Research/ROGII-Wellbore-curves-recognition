"""Measure how often an annotated curve departs from a single x per depth row."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

from benchmark import WINDOW_ROWS, clip_zones, load_metric, validation_spans


def one_x_per_row(part):
    """Average annotated x coordinates that round to the same y, then order by depth."""
    row = np.rint(part[:, 1])
    order = np.argsort(row, kind="stable")
    ordered = row[order]
    edges = np.r_[0, np.flatnonzero(np.diff(ordered)) + 1]
    counts = np.diff(np.r_[edges, len(row)])
    result = np.column_stack((np.add.reduceat(part[order, 0], edges) / counts, ordered[edges]))
    return result if len(result) >= 2 else None


def diagnose(data):
    metric = load_metric(data / "metric.py")
    rows = pd.read_csv(data / "train_curves_b12.csv", dtype={"id": str}).sample(12, random_state=0)
    report = {}
    depth_gaps = []
    for row in rows.itertuples(index=False):
        curves = metric._parse_curves(row.curves, ValueError, f"labels {row.id}")
        zone = json.loads(row.zone)
        with Image.open(data / "train_images_b12" / f"{row.id}.tif") as scan:
            spans = validation_spans(zone, scan.height, 3)

        projected = []
        distance = backward = horizontal = steep = 0.0
        for curve in curves:
            parts = []
            for before, after in zip(curve, curve[1:]):
                depth_gaps.append(float(abs(after[0, 1] - before[-1, 1])))
            for part in curve:
                mapped = one_x_per_row(part)
                if mapped is not None:
                    parts.append(mapped)
                steps = np.diff(part, axis=0)
                length = np.hypot(steps[:, 0], steps[:, 1])
                direction = 1 if part[-1, 1] >= part[0, 1] else -1
                distance += float(length.sum())
                backward += float(length[direction * steps[:, 1] < 0].sum())
                horizontal += float(length[steps[:, 1] == 0].sum())
                steep += float(length[np.abs(steps[:, 0]) > 3 * np.abs(steps[:, 1])].sum())
            if parts:
                projected.append(parts)
        clipped = np.array(clip_zones(zone, spans))
        score = metric.score_well(curves, projected, clipped, details=True, chunk=WINDOW_ROWS)
        report[row.id] = {
            "one_x_per_row_curve_pq": float(score[0]),
            "backward_arc_fraction": backward / distance,
            "horizontal_arc_fraction": horizontal / distance,
            "steep_arc_fraction": steep / distance,
            "curves": len(curves),
            "curves_with_gaps": sum(len(curve) > 1 for curve in curves),
        }
        print(row.id, report[row.id], flush=True)

    keys = ("one_x_per_row_curve_pq", "backward_arc_fraction", "horizontal_arc_fraction", "steep_arc_fraction")
    summary = {key: float(np.mean([entry[key] for entry in report.values()])) for key in keys}
    summary["share_of_curves_with_gaps"] = (
        sum(entry["curves_with_gaps"] for entry in report.values()) /
        sum(entry["curves"] for entry in report.values())
    )
    summary["depth_gaps"] = len(depth_gaps)
    summary["gap_rows_median_p90_p95"] = np.quantile(depth_gaps, [0.5, 0.9, 0.95]).tolist() if depth_gaps else []
    return {"summary": summary, "per_well": report}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = diagnose(args.data)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report["summary"], indent=2))


if __name__ == "__main__":
    main()
