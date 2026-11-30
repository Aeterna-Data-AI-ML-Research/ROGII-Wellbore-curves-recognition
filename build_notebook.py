"""Build the documented Kaggle notebook from source and versioned study results."""

import ast
import json
from pathlib import Path
from textwrap import dedent

from benchmark import NOTEBOOK, reference_nodes
from research.experiment import CANDIDATES


def cell(cell_id, content, kind="markdown"):
    item = {
        "cell_type": kind,
        "id": cell_id,
        "metadata": {},
        "source": dedent(content).strip().splitlines(keepends=True),
    }
    if kind == "code":
        item.update(execution_count=None, outputs=[])
    return item


def source_functions(path, names):
    source = Path(path).read_text()
    functions = {node.name: node for node in ast.parse(source).body if isinstance(node, ast.FunctionDef)}
    lines = source.splitlines()
    return "\n\n\n".join(
        "\n".join(lines[min([f.lineno, *(d.lineno for d in f.decorator_list)]) - 1:f.end_lineno])
        for f in (functions[name] for name in names)
    )


def read_history():
    history = json.loads(Path("research/history.json").read_text())
    confirmation = history["confirmation"]
    conclusion = (
        "The interval excludes zero on these sampled wells."
        if confirmation["ci95"][0] > 0
        else "The interval includes zero, so the gain against the published control remains uncertain."
    )
    return f"""
## Recorded results

The first notebook release compared thresholds at a minimum trace size of 100 skeleton pixels. On 12 wells and three windows per well, thresholds **0.15**, **0.25**, and **0.35** scored **{history['v1']['0.15']:.4f}**, **{history['v1']['0.25']:.4f}**, and **{history['v1']['0.35']:.4f}**.

| Paired comparison | Wells | Control Curve-PQ | Candidate Curve-PQ | Delta | 95% well bootstrap interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| Threshold 0.35, 100 → 175 pixels | {history['holdout']['wells']} | {history['holdout']['control']:.4f} | {history['holdout']['candidate']:.4f} | {history['holdout']['delta']:+.4f} | [{history['holdout']['ci95'][0]:+.4f}, {history['holdout']['ci95'][1]:+.4f}] |
| Threshold 0.15, 100 → 175 pixels | {confirmation['wells']} | {confirmation['control']:.4f} | {confirmation['candidate']:.4f} | {confirmation['delta']:+.4f} | [{confirmation['ci95'][0]:+.4f}, {confirmation['ci95'][1]:+.4f}] |

The first holdout isolated length at 0.35. A separate set of fresh wells repeated that test at the published threshold of 0.15. {conclusion} These values use sampled-window decoding, where the curves are reconstructed independently within each scored window. The organizer's full-well baseline and the Kaggle leaderboard use different evaluations.

Horizontal-flip averaging matched the development control to four decimal places. The junction and greedy row trackers created too many extra traces. Passing the official binary masks into the reference decoder raised Curve-PQ to **{history['dev']['oracle_reference']:.4f}**. The remaining gap motivates both larger-data segmentation and a decoder that can maintain curve identity across disconnected pieces.
"""


def main():
    reference = "\n\n".join(
        "\n".join(source.splitlines()[node.lineno - 1:node.end_lineno])
        for source, node in reference_nodes(Path("references") / NOTEBOOK)
    )
    setup = """
    import argparse
    import hashlib
    import importlib.util
    import json
    import math
    from pathlib import Path
    from types import FunctionType

    import numpy as np
    import pandas as pd
    from PIL import Image
    import torch

    # TIFFs can exceed Pillow's default pixel-count limit.
    Image.MAX_IMAGE_PIXELS = None
    WINDOW_ROWS = 1600
    TILE = 512
    MODE = "quick"

    # The quick mode requires only the first three development TIFFs.
    # Full study modes restore the exact split, methods, and depth sampling used in the report.
    PROFILES = {
        "quick": ("development", 3, 2, ["baseline15", "long_track15"]),
        "v1_development": ("development", 12, 3, ["baseline15", "baseline25", "baseline35"]),
        "holdout_035": ("holdout", 24, 3, ["baseline15", "baseline35", "long_track35"]),
        "confirmation_015": ("confirmation", 24, 3, ["baseline15", "long_track15"]),
    }
    """
    inputs = """
    kaggle_root = Path("/kaggle/input")
    local_root = Path.cwd().resolve()
    if local_root.name == "notebooks":
        local_root = local_root.parent

    def locate(name, local_folder):
        if not kaggle_root.is_dir():
            path = local_root / local_folder / name
            if path.exists():
                return path
            raise FileNotFoundError(f"Missing local input: {path}")
        matches = sorted(kaggle_root.rglob(name))
        if len(matches) != 1:
            raise FileNotFoundError(f"Expected one attached Kaggle input named {name}; found {len(matches)}")
        return matches[0]

    images = locate("train_images_b12", "data")
    labels_file = locate("train_curves_b12.csv", "data")
    metric_file = locate("metric.py", "data")
    weights = locate("unet.pt", "references")
    output_root = Path("/kaggle/working") if kaggle_root.is_dir() else local_root / "runs"
    # The hash makes checkpoint changes visible when two runs are compared.
    checkpoint = hashlib.sha256(weights.read_bytes()).hexdigest()
    labelled_wells = pd.read_csv(labels_file, dtype={"id": str})
    split, wells, windows, methods = PROFILES[MODE]
    selected = select_wells(labelled_wells, split).head(wells)
    device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
    print(f"{MODE}: {len(selected)} wells, up to {windows} windows per well, device {device}")
    print(f"Checkpoint SHA-256: {checkpoint}")
    """
    run = """
    metric = load_metric(metric_file)
    model = UNet().to(device).eval()
    model.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True))
    # Change only the length cutoff. Both decoders see identical probability maps.
    decoders = {
        "reference": curves_from_mask,
        "long_track": with_parameters(curves_from_mask, MIN_TRACK=175),
    }

    # evaluate() expects the shared validation folder structure.
    args = argparse.Namespace(data=images.parent, windows=windows, tile=TILE, device=device,
                              methods=methods, oracle=False)
    per_well = {}
    windows_examined = 0
    for row in selected.itertuples(index=False):
        per_well[row.id], count = evaluate(args, row, decoders, model, metric)
        windows_examined += count
        print(f"Scored {len(per_well)}/{len(selected)} wells", flush=True)
    """
    summary = """
    columns = ("curve_pq", "matched", "missed", "spurious")
    results = {
        name: dict(zip(columns, np.mean([row[name] for row in per_well.values()], axis=0).tolist()))
        for name in methods
    }

    # Choose the control at the same segmentation threshold for the length-filter ablation.
    comparisons = {}
    for candidate in methods[1:]:
        control = "baseline35" if candidate == "long_track35" else "baseline15"
        comparisons[f"{candidate}_vs_{control}"] = paired_summary(per_well, control, candidate)

    output_root.mkdir(parents=True, exist_ok=True)
    report_path = output_root / f"curve_pq_{MODE}.json"
    report = {
        "profile": MODE,
        "split": split,
        "wells": len(selected),
        "windows_examined": windows_examined,
        "windows_per_well": windows,
        "device": device,
        "tile_size": TILE,
        "checkpoint_sha256": checkpoint,
        "kaggle_input": kaggle_root.is_dir(),
        "versions": {"numpy": np.__version__, "pandas": pd.__version__, "torch": torch.__version__},
        "summary": results,
        "paired_comparisons": comparisons,
    }
    # This artifact contains aggregates only. The raw images and annotations stay in their inputs.
    report_path.write_text(json.dumps(report, indent=2) + "\\n")
    print(f"Wrote {report_path}")
    print(pd.DataFrame.from_dict(results, orient="index").round(4).to_string())
    print(json.dumps(comparisons, indent=2))
    """
    used_methods = ("baseline15", "baseline25", "baseline35", "long_track15", "long_track35")
    registry = "CANDIDATES = " + repr({name: CANDIDATES[name] for name in used_methods})
    utilities = "\n\n\n".join([
        source_functions("benchmark.py", ["load_metric", "validation_spans", "clip_zones",
                                         "predict_window", "offset_curves"]),
        source_functions("research/experiment.py", ["select_wells", "score_window", "paired_summary", "evaluate"]),
        source_functions("research/reference_variants.py", ["with_parameters"]),
    ])

    cells = [
        cell("overview", """
        # ROGII Curve Tracing · Curve-PQ benchmark

        **Question.** Can we reduce spurious traces by filtering small skeletons while keeping the detector fixed?

        **What runs here.** The organizer's U-Net produces a probability map from each scanned well log. A post-processor reconstructs separate curves, and the official Curve-PQ scorer evaluates those curves. The metric matches predictions and annotations one to one within 1,600-row windows, with a 4-pixel tolerance. The report includes the counts of matched, missed, and spurious traces per window.

        [Competition overview and metric](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/overview)
        """),
        cell("history", """
        ## Version history

        | Version | Date | Experiment |
        | --- | --- | --- |
        | 1 | 2026-11-30 | Reproduced the organizer's checkpoint and decoder. Compared thresholds 0.15, 0.25, and 0.35 on 12 development wells. |
        | 2 | 2026-11-30 | Added decoder and precision ablations, a labeled-mask diagnostic, and two independent 24-well comparisons for minimum trace size. Kept the version 1 result and rerun profile. |
        """),
        cell("recorded-results", read_history()),
        cell("inputs-guide", """
        ## Inputs and execution

        Attach the organizer's training dataset, test and tools dataset, and baseline notebook output. Only labeled batch-12 wells, `metric.py`, and `unet.pt` are read. The competition's public notebook setup uses the dataset mirrors.

        [Training data](https://www.kaggle.com/datasets/asimandia/rogii-wellbore-train) · [Test and tools](https://www.kaggle.com/datasets/asimandia/rogii-wellbore-test) · [Checkpoint output](https://www.kaggle.com/code/asimandia/rogii-baseline-unet-2gpu-local)

        Start with `MODE = "quick"`. Use the larger profiles to reproduce the recorded comparisons. A GPU shortens the larger profiles. The notebook chooses CUDA, MPS, or CPU based on availability. Seeds apply to well selection and bootstrap resampling. Every profile runs inference and validation with fixed model weights.

        For local use, run from the repository root or the `notebooks/` directory with the documented data layout. [Repository and research notes](https://github.com/Aeterna-Data-AI-ML-Research/ROGII-Wellbore-curves-recognition)
        """),
        cell("settings", setup, "code"),
        cell("helpers-guide", """
        ## Validation helpers

        The development wells and first holdout come from a single fixed draw. The confirmation draw excludes those 36 IDs. Annotation rectangles identify evaluation windows, while model inference sees the full image width and context around each tile. The official scorer averages windows within a well and then gives each well equal weight.
        """),
        cell("helpers", registry + "\n\n\n" + utilities, "code"),
        cell("reference-guide", """
        ## Reference model and decoder

        This cell loads the Apache 2.0 U-Net and skeleton decoder from the organizer's baseline. Their source comments are preserved. The experiment changes only the minimum accepted trace size in the comparison decoder. It uses the same checkpoint and pixel probabilities for all methods at a given window.

        [Pizzaboi's baseline notebook, version 2](https://www.kaggle.com/code/asimandia/rogii-baseline-unet-2gpu-local?scriptVersionId=371505682)
        """),
        cell("reference", "nn = torch.nn\nF = torch.nn.functional\n\n" + reference, "code"),
        cell("locate", inputs, "code"),
        cell("execute", run, "code"),
        cell("report-guide", """
        ## Read the output

        A positive paired delta means the candidate outscored its control on these wells. The bootstrap samples wells with replacement, preserving every within-well comparison. It reflects sampling uncertainty within this validation design. Use the quick profile to check that inputs and execution work. Use the full paired profiles to assess a change.

        Start the next research round by comparing the same decoder with a detector trained across batches 01–11. Record Curve-PQ and the matched, missed, and spurious counts on fresh full wells.
        """),
        cell("summary", summary, "code"),
        cell("license", "## Apache 2.0 license\n\n```text\n" + Path("LICENSE").read_text().strip() + "\n```"),
    ]
    notebook = {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    output = Path("notebooks/01_curve_pq_benchmark.ipynb")
    output.write_text(json.dumps(notebook, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
