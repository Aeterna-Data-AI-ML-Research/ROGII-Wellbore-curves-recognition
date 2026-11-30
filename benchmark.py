"""Benchmark the public ROGII checkpoint and decoder with the official scorer."""

import argparse
import ast
import importlib.util
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
import torch


WINDOW_ROWS = 1600
NOTEBOOK = "rogii-baseline-unet-2gpu-local.ipynb"
Image.MAX_IMAGE_PIXELS = None


def reference_nodes(path):
    """Yield the original source and location of each required baseline definition."""
    notebook = json.loads(path.read_text())
    decoder_imports = {"scipy.sparse", "scipy.sparse.csgraph", "skimage.measure", "skimage.morphology"}
    constants = {"MIN_LINK", "MIN_TRACK", "MAX_CURVES", "GAP_MAX", "COL_MAX"}
    functions = {"curves_from_mask", "block"}
    for cell in notebook["cells"]:
        if cell["cell_type"] != "code":
            continue
        source = "".join(cell["source"])
        for node in ast.parse(source).body:
            if isinstance(node, ast.ImportFrom) and node.module in decoder_imports:
                yield source, node
            elif isinstance(node, ast.Assign):
                names = {name.id for target in node.targets for name in ast.walk(target)
                         if isinstance(name, ast.Name)}
                if names and names <= constants:
                    yield source, node
            elif isinstance(node, ast.FunctionDef) and node.name in functions:
                yield source, node
            elif isinstance(node, ast.ClassDef) and node.name == "UNet":
                yield source, node


def reference_definitions(path):
    return ast.Module(body=[node for _, node in reference_nodes(path)], type_ignores=[])


def load_reference(path):
    namespace = {"np": np, "torch": torch, "nn": torch.nn, "F": torch.nn.functional}
    exec(compile(reference_definitions(path), str(path), "exec"), namespace)
    return namespace["UNet"], namespace["curves_from_mask"]


def load_metric(path):
    spec = importlib.util.spec_from_file_location("rogii_official_metric", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validation_spans(zones, height, max_windows):
    eligible = set()
    for _, top, _, bottom in zones:
        start = max(0, math.floor(top / WINDOW_ROWS))
        stop = min(math.ceil(height / WINDOW_ROWS), math.ceil(bottom / WINDOW_ROWS))
        eligible.update(range(start, stop))
    eligible = sorted(eligible)
    if not eligible:
        raise ValueError("No annotated windows intersect the image")
    if max_windows and len(eligible) > max_windows:
        # Pick the middle of evenly spaced bins so long wells contribute across depth.
        indices = (np.arange(max_windows) + 0.5) * len(eligible) / max_windows
        eligible = [eligible[int(index)] for index in indices]
    return [(index * WINDOW_ROWS, min((index + 1) * WINDOW_ROWS, height))
            for index in eligible]


def clip_zones(zones, spans):
    return [
        [left, max(top, start), right, min(bottom, stop)]
        for start, stop in spans
        for left, top, right, bottom in zones
        if max(top, start) < min(bottom, stop)
    ]


@torch.inference_mode()
def predict_window(model, image, start, stop, device, tile, overlap, batch_size):
    """Return native-resolution uint8 probabilities for one span with extra tile context."""
    height, width = image.shape[:2]
    positions = [(y, x) for y in range(start, stop, tile) for x in range(0, width, tile)]
    probability = np.empty((stop - start, width), dtype=np.uint8)
    side = tile + 2 * overlap
    for offset in range(0, len(positions), batch_size):
        tiles = positions[offset:offset + batch_size]
        inputs = np.full((len(tiles), side, side, 3), 255, dtype=np.uint8)
        for i, (y, x) in enumerate(tiles):
            y0, x0 = max(0, y - overlap), max(0, x - overlap)
            y1, x1 = min(height, y + tile + overlap), min(width, x + tile + overlap)
            dy, dx = y0 - y + overlap, x0 - x + overlap
            inputs[i, dy:dy + y1 - y0, dx:dx + x1 - x0] = image[y0:y1, x0:x1]
        inputs = torch.from_numpy(inputs).to(device).permute(0, 3, 1, 2).float().div_(255)
        pixels = (model(inputs).sigmoid().mul_(255).round_().byte().cpu().numpy())[:, 0]
        for (y, x), prediction in zip(tiles, pixels):
            rows, columns = min(tile, stop - y), min(tile, width - x)
            probability[y - start:y - start + rows, x:x + columns] = (
                prediction[overlap:overlap + rows, overlap:overlap + columns]
            )
    return probability


def offset_curves(curves, start):
    return [
        [None if point is None else [point[0], point[1] + start] for point in curve]
        for curve in curves
    ]


def score_span(metric, row, curves, zones):
    solution = pd.DataFrame([{"id": row.id, "curves": row.curves, "zone": json.dumps(zones)}])
    submission = pd.DataFrame([{"id": row.id, "curves": json.dumps(curves, separators=(",", ":"))}])
    return metric.score_per_well(solution, submission, "id", details=True, n_jobs=1)[row.id]


def evaluate_well(args, row, model, decode, metric, device):
    zones = json.loads(row.zone)
    with Image.open(args.images / f"{row.id}.tif") as scan:
        image = np.asarray(scan.convert("RGB"))
    spans = validation_spans(zones, image.shape[0], args.windows)
    results = {threshold: [] for threshold in args.thresholds}
    for start, stop in spans:
        region = clip_zones(zones, [(start, stop)])
        probability = predict_window(model, image, start, stop, device, args.tile, 32, args.batch_size)
        for threshold in args.thresholds:
            curves = decode(probability >= int(threshold * 255), image[start:stop])
            score = score_span(metric, row, offset_curves(curves, start), region)
            if score is not None:
                results[threshold].append(score)
    if not all(results.values()):
        raise ValueError(f"No scored spans for well {row.id}")
    return {threshold: np.mean(scores, axis=0).tolist() for threshold, scores in results.items()}


def run_benchmark(args, model_class, decode):
    if args.device == "auto":
        device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
    else:
        device = args.device
    print(f"Device {device}; {args.wells} wells, {args.windows or 'all'} windows per well", flush=True)
    model = model_class().to(device)
    weights = torch.load(args.weights, map_location="cpu", weights_only=True)
    model.load_state_dict(weights)
    model.eval()
    metric = load_metric(args.metric)

    labels = pd.read_csv(args.labels, dtype={"id": str})
    if len(labels) < args.wells:
        raise ValueError(f"Only {len(labels)} labeled wells available")
    selected = labels.sample(args.wells, random_state=0)
    per_well = {}
    for row in selected.itertuples(index=False):
        per_well[row.id] = evaluate_well(args, row, model, decode, metric, device)
        scores = ", ".join(f"{threshold:.2f}={value[0]:.4f}" for threshold, value in per_well[row.id].items())
        print(f"{row.id}  {scores}", flush=True)

    columns = ("curve_pq", "matched_per_window", "missed_per_window", "spurious_per_window")
    summary = {
        threshold: dict(zip(columns, np.mean([row[threshold] for row in per_well.values()], axis=0).tolist()))
        for threshold in args.thresholds
    }
    report = {
        "device": device,
        "seed": 0,
        "windows_per_well": args.windows,
        "tile_size": args.tile,
        "metrics": list(columns),
        "summary": summary,
        "per_well": per_well,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(summary, indent=2))



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--references", type=Path, default=Path("references"))
    parser.add_argument("--output", type=Path, default=Path("runs/baseline.json"))
    parser.add_argument("--wells", type=int, default=12, help="First N wells of the original seeded draw")
    parser.add_argument("--windows", type=int, default=3, help="Windows per well; 0 scores every annotated window")
    parser.add_argument("--thresholds", type=float, nargs="+", default=[0.15, 0.25, 0.35])
    parser.add_argument("--device", choices=("auto", "cpu", "mps", "cuda"), default="auto")
    parser.add_argument("--tile", type=int, default=512)
    parser.add_argument("--batch-size", type=int, default=2)
    args = parser.parse_args()
    if args.wells < 1 or args.windows < 0 or args.tile < 1 or args.batch_size < 1:
        parser.error("wells, tile and batch size must be positive and windows must be nonnegative")
    if len(set(args.thresholds)) != len(args.thresholds) or any(not 0 < t < 1 for t in args.thresholds):
        parser.error("provide unique thresholds strictly between 0 and 1")

    args.images = args.data / "train_images_b12"
    args.labels = args.data / "train_curves_b12.csv"
    args.metric = args.data / "metric.py"
    args.weights = args.references / "unet.pt"
    model_class, decode = load_reference(args.references / NOTEBOOK)
    run_benchmark(args, model_class, decode)


if __name__ == "__main__":
    main()
