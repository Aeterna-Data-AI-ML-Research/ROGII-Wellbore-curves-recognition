"""Build the first Kaggle notebook from the local benchmark and public reference."""

import ast
import json
from pathlib import Path
from textwrap import dedent

from benchmark import NOTEBOOK, reference_definitions


def cell(cell_id, content, kind="markdown"):
    item = {"cell_type": kind, "id": cell_id, "metadata": {},
            "source": dedent(content).strip().splitlines(keepends=True)}
    if kind == "code":
        item.update(execution_count=None, outputs=[])
    return item


def main():
    script = Path("benchmark.py").read_text()
    excluded = {"main", "reference_definitions", "load_reference"}
    benchmark_nodes = [
        node for node in ast.parse(script).body
        if not isinstance(node, ast.If)
        and (not isinstance(node, ast.FunctionDef) or node.name not in excluded)
    ]
    benchmark_code = ast.unparse(ast.Module(body=benchmark_nodes, type_ignores=[]))
    reference_code = ast.unparse(reference_definitions(Path("references") / NOTEBOOK))
    config = """
    WELLS = 3
    WINDOWS = 2
    THRESHOLDS = [0.15, 0.25, 0.35]
    TILE = 512
    BATCH_SIZE = 2
    """
    run = """
    kaggle_root = Path("/kaggle/input")
    local_root = Path.cwd().resolve()
    if local_root.name == "notebooks":
        local_root = local_root.parent

    def locate(name, local_folder):
        if not kaggle_root.is_dir():
            path = local_root / local_folder / name
            if path.exists():
                return path
            raise FileNotFoundError(path)
        matches = sorted(kaggle_root.rglob(name))
        if not matches:
            raise FileNotFoundError(f"Attach the documented Kaggle input containing {name}")
        return matches[0]

    output_root = Path("/kaggle/working") if kaggle_root.is_dir() else local_root / "runs"
    args = argparse.Namespace(
        images=locate("train_images_b12", "data"),
        labels=locate("train_curves_b12.csv", "data"),
        metric=locate("metric.py", "data"),
        weights=locate("unet.pt", "references"),
        output=output_root / "curve_pq_benchmark.json",
        device="auto",
        wells=WELLS,
        windows=WINDOWS,
        thresholds=THRESHOLDS,
        tile=TILE,
        batch_size=BATCH_SIZE,
    )
    run_benchmark(args, UNet, curves_from_mask)
    """
    cells = [
        cell("overview", """
        # ROGII Curve Tracing · Curve-PQ benchmark

        Trace scanned well logs as independent polylines. This notebook holds model weights fixed and compares three probability thresholds with the official Curve-PQ scorer. It reports the mean score and the numbers of matched, missed, and spurious curves per scored window.

        Run with the organizer’s [training dataset](https://www.kaggle.com/datasets/asimandia/rogii-wellbore-train), [test and tools dataset](https://www.kaggle.com/datasets/asimandia/rogii-wellbore-test), and [baseline notebook output](https://www.kaggle.com/code/asimandia/rogii-baseline-unet-2gpu-local) attached. The notebook reads only batch-12 scans and labels, the official scorer, and the published checkpoint.

        [ROGII competition overview and evaluation](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/overview)
        """),
        cell("settings", config, "code"),
        cell("benchmark", benchmark_code, "code"),
        cell("attribution", """
        ## Reference model and decoder

        The next cell contains the U-Net and skeleton decoder from [Pizzaboi’s baseline notebook, version 2](https://www.kaggle.com/code/asimandia/rogii-baseline-unet-2gpu-local?scriptVersionId=371505682), licensed under Apache 2.0. The definitions have been extracted from the notebook and reformatted. Training and submission code are omitted. This notebook uses the same checkpoint.
        """),
        cell("reference", "nn = torch.nn\nF = torch.nn.functional\n\n" + reference_code, "code"),
        cell("run", run, "code"),
        cell("readout", """
        ## First local run

        With 12 batch-12 wells and three windows per well, the thresholds 0.15, 0.25, and 0.35 scored 0.6263, 0.6270, and 0.6281 Curve-PQ. The 0.35 run averaged 1.50 missed and 1.44 spurious curves per window. Window sampling, window-level decoding, and tile size differ from the organizer’s full-well run.

        The next experiment compares a decoder that preserves separate identities at curve crossings while keeping the checkpoint fixed.
        """),
        cell("license", "## Apache 2.0 license\n\n```text\n" + Path("LICENSE").read_text().strip() + "\n```"),
    ]
    notebook = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python",
                                                          "name": "python3"}},
                "nbformat": 4, "nbformat_minor": 5}
    output = Path("notebooks") / "01_curve_pq_benchmark.ipynb"
    output.write_text(json.dumps(notebook, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
