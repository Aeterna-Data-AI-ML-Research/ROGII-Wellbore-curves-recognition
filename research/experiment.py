"""Paired ROGII decoder and test-time augmentation experiment."""

import argparse
import hashlib
import json
from functools import partial
import time
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
import torch

from benchmark import (
    NOTEBOOK,
    WINDOW_ROWS,
    clip_zones,
    load_metric,
    load_reference,
    offset_curves,
    predict_window,
    validation_spans,
)
from research.decoder import decode_paths
from research.ink_split import decode_ink_split, partition_ink
from research.row_tracker import track_rows
from research.reference_variants import confidence_filter, hysteresis_mask, with_chain_order, with_parameters


# Values are (horizontal-flip averaging, segmentation threshold, decoder).
CANDIDATES = {
    "baseline15": (False, 0.15, "reference"),
    "baseline35": (False, 0.35, "reference"),
    "flip35": (True, 0.35, "reference"),
    "junction35": (False, 0.35, "junction"),
    "flip_junction35": (True, 0.35, "junction"),
}
ABLATIONS = {
    "row_tracker": (False, None, "row_tracker"),
    "confidence15": (False, None, "confidence"),
    "hysteresis15": (False, None, "hysteresis"),
    "baseline25": (False, 0.25, "reference"),
    "ordered35": (False, 0.35, "ordered"),
    "short_gap35": (False, 0.35, "short_gap"),
    "long_track35": (False, 0.35, "long_track"),
    "long_track15": (False, 0.15, "long_track"),
    "short_track35": (False, 0.35, "short_track"),
    "ink_split15": (False, 0.15, "ink_split"),
    "ink_split35": (False, 0.35, "ink_split"),
}
DEFAULT_METHODS = list(CANDIDATES)
CANDIDATES.update(ABLATIONS)
COLUMNS = ("curve_pq", "matched", "missed", "spurious")


def paired_summary(per_well, left, right):
    delta = np.array([scores[right][0] - scores[left][0] for scores in per_well.values()])
    pairs = np.random.default_rng(23).integers(len(delta), size=(15000, len(delta)))
    confidence = np.quantile(delta[pairs].mean(axis=1), [0.025, 0.975]).tolist()
    return {"delta": float(delta.mean()), "ci95": confidence, "improved_wells": int((delta > 0).sum()),
            "worse_wells": int((delta < 0).sum()), "wells": len(delta)}


def score_window(metric, truth, curves, zone, y0):
    pred = metric._parse_curves(offset_curves(curves, y0), ValueError, "prediction")
    return metric.score_well(truth, pred, zone, details=True, chunk=WINDOW_ROWS)


def evaluate(args, row, decoders, model, metric):
    with Image.open(args.data / "train_images_b12" / f"{row.id}.tif") as scan:
        image = np.asarray(scan.convert("RGB"))
    oracle_mask = None
    if args.oracle:
        with Image.open(args.data / "train_masks_b12" / f"{row.id}.png") as mask:
            oracle_mask = np.asarray(mask)
        if oracle_mask.ndim > 2:
            oracle_mask = oracle_mask[:, :, 0]
        if oracle_mask.shape != image.shape[:2]:
            raise ValueError(f"Mask and scan dimensions differ for {row.id}")
    truth = metric._parse_curves(row.curves, ValueError, f"labels {row.id}")
    zones = json.loads(row.zone)
    spans = validation_spans(zones, image.shape[0], args.windows)
    needs_flip = any(CANDIDATES[method][0] for method in args.methods)
    scores = {method: [] for method in args.methods}
    oracle_decoders = ["reference", "junction"]
    if any(method.startswith("ink_split") for method in args.methods):
        oracle_decoders.extend(["long_track", "partition_ink", "ink_split"])
    if args.oracle:
        scores.update({f"oracle_{name}": [] for name in oracle_decoders})
    for start, stop in spans:
        zone = np.asarray(clip_zones(zones, [(start, stop)]), dtype=float)
        rgb = image[start:stop]
        # Inference sees the full width and nearby rows. The annotation zone is used only for scoring.
        original = predict_window(model, image, start, stop, args.device, args.tile, 32, 2)
        ensemble = None
        if needs_flip:
            flipped = predict_window(model, image[:, ::-1], start, stop, args.device, args.tile, 32, 2)
            ensemble = ((original.astype(np.uint16) + flipped[:, ::-1] + 1) // 2).astype(np.uint8)
        # Every decoder receives the same checkpoint and the same pixels for this window.
        for method in args.methods:
            flip, threshold, name = CANDIDATES[method]
            probability = ensemble if flip else original
            decoder_input = probability if threshold is None else probability >= int(255 * threshold)
            curves = decoders[name](decoder_input, rgb)
            score = score_window(metric, truth, curves, zone, start)
            if score is not None:
                scores[method].append(score)
        if oracle_mask is not None:
            mask = oracle_mask[start:stop] > 0
            for name in oracle_decoders:
                decoder = decoders[name]
                score = score_window(metric, truth, decoder(mask, rgb), zone, start)
                if score is not None:
                    scores[f"oracle_{name}"].append(score)
    if not all(scores.values()):
        raise ValueError(f"No scored windows for well {row.id}")
    sample = {method: np.mean(values, axis=0).tolist() for method, values in scores.items()}
    return sample, len(spans)


def select_wells(labels, split):
    """Keep the development, initial holdout, and confirmation IDs disjoint."""
    initial = labels.sample(36, random_state=0)
    if split == "development":
        return initial.iloc[:12]
    if split == "holdout":
        return initial.iloc[12:]
    if split == "confirmation":
        return labels[~labels["id"].isin(initial["id"])].sample(24, random_state=1)
    raise ValueError(f"Unknown validation split {split!r}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=["development", "holdout", "confirmation"], required=True)
    parser.add_argument("--methods", nargs="+", choices=CANDIDATES, default=DEFAULT_METHODS)
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--refs", type=Path, default=Path("references"))
    parser.add_argument("--weights", type=Path, help="Checkpoint to evaluate; defaults to the published U-Net")
    parser.add_argument("--device", choices=["mps", "cpu", "cuda"], default="mps")
    parser.add_argument("--windows", type=int, default=3)
    parser.add_argument("--tile", type=int, default=512)
    parser.add_argument("--oracle", action="store_true", help="Diagnostic using provided validation masks")
    parser.add_argument("--limit", type=int, help="Use only the first N wells for a smoke test")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.split != "development" and args.oracle:
        parser.error("mask oracle is reserved for the development wells")
    if "baseline15" not in args.methods:
        parser.error("include baseline15 as the paired control")
    labels = pd.read_csv(args.data / "train_curves_b12.csv", dtype={"id": str})
    selected = select_wells(labels, args.split)
    if args.limit:
        selected = selected.head(args.limit)
    model_class, reference = load_reference(args.refs / NOTEBOOK)
    model = model_class().to(args.device).eval()
    weights = args.weights or args.refs / "unet.pt"
    model.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True))
    decoders = {
        "reference": reference,
        "junction": decode_paths,
        "row_tracker": track_rows,
        "confidence": partial(confidence_filter, reference),
        "hysteresis": partial(hysteresis_mask, reference),
        "ordered": with_chain_order(reference, args.refs / NOTEBOOK),
        "short_gap": with_parameters(reference, GAP_MAX=500),
        "long_track": with_parameters(reference, MIN_TRACK=175),
        "short_track": with_parameters(reference, MIN_TRACK=65),
    }
    decoders["ink_split"] = partial(decode_ink_split, decoders["long_track"])
    decoders["partition_ink"] = partial(partition_ink, decoders["long_track"])
    metric = load_metric(args.data / "metric.py")
    per_well = {}
    windows = 0
    start = time.monotonic()
    for row in selected.itertuples(index=False):
        per_well[row.id], count = evaluate(args, row, decoders, model, metric)
        windows += count
        scores = " ".join(f"{name}: {result[0]:.4f}" for name, result in per_well[row.id].items())
        print(f"{row.id}  {time.monotonic() - start:5.1f}s  {scores}", flush=True)
    methods = list(next(iter(per_well.values())))
    summary = {
        method: dict(zip(COLUMNS, np.mean([scores[method] for scores in per_well.values()], axis=0).tolist()))
        for method in methods
    }
    comparison = {
        method: paired_summary(per_well, "baseline15", method)
        for method in args.methods if method != "baseline15"
    }
    if "baseline35" in args.methods and "long_track35" in args.methods:
        comparison["long_track35_vs_baseline35"] = paired_summary(per_well, "baseline35", "long_track35")
    if "ink_split15" in args.methods and "long_track15" in args.methods:
        comparison["ink_split15_vs_long_track15"] = paired_summary(per_well, "long_track15", "ink_split15")
    if "ink_split35" in args.methods and "long_track35" in args.methods:
        comparison["ink_split35_vs_long_track35"] = paired_summary(per_well, "long_track35", "ink_split35")
    if args.oracle:
        comparison["oracle_junction_vs_oracle_reference"] = paired_summary(
            per_well, "oracle_reference", "oracle_junction"
        )
    if args.oracle and "ink_split15" in args.methods:
        comparison["oracle_ink_split_vs_long_track"] = paired_summary(
            per_well, "oracle_long_track", "oracle_ink_split"
        )
    report = {
        "split": args.split, "sampling_seed": 1 if args.split == "confirmation" else 0,
        "windows": windows, "windows_per_well": args.windows,
        "checkpoint_sha256": hashlib.sha256(weights.read_bytes()).hexdigest(),
        "tile": args.tile, "device": args.device, "methods": {name: CANDIDATES[name] for name in args.methods},
        "summary": summary, "paired_to_baseline15": comparison, "per_well": per_well,
        "seconds": round(time.monotonic() - start, 1),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"summary": summary, "comparison": comparison}, indent=2))


if __name__ == "__main__":
    main()
