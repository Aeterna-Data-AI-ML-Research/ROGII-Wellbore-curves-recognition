"""Build the documented Kaggle notebook from source and versioned study results."""

import ast
import json
from pathlib import Path
from pprint import pformat
from textwrap import dedent

from benchmark import NOTEBOOK, reference_nodes
from research.experiment import CANDIDATES
from research.finetune import BATCH_SIZE, CROP, CROPS_PER_WELL, LR, SEED, STEPS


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

Horizontal-flip averaging matched the development control to four decimal places. The junction and greedy row trackers created too many extra traces. Binarizing the supplied PNG masks and passing them into the reference decoder raised Curve-PQ to **{history['dev']['oracle_reference']:.4f}**. The gap after binarization motivates both larger-data segmentation and a decoder that can maintain curve identity across disconnected pieces.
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
    import tempfile
    from functools import partial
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
    MODE = "quick_ink"
    # Enable to train both snapshots, select on the development wells and run the whole-well audit.
    RUN_DETECTOR_STUDY = False
    RUN_INK_AUDIT = False

    # The quick mode requires only the first three development TIFFs.
    # Full study modes restore the exact split, methods, and depth sampling used in the report.
    PROFILES = {
        "quick_ink": ("development", 3, 2, ["baseline15", "long_track15", "ink_split15"]),
        "ink_development": ("development", 12, 3, ["baseline15", "long_track15", "ink_split15"]),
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

    decoders["ink_split"] = partial(decode_ink_split, decoders["long_track"])

    decoders["partition_ink"] = partial(partition_ink, decoders["long_track"])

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
        if candidate == "ink_split15":
            control = "long_track15"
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
    used_methods = ("baseline15", "baseline25", "baseline35", "long_track15", "long_track35", "ink_split15")
    registry = "CANDIDATES = " + repr({name: CANDIDATES[name] for name in used_methods})
    utilities = "\n\n\n".join([
        source_functions("benchmark.py", ["load_metric", "validation_spans", "clip_zones",
                                         "predict_window", "offset_curves"]),
        source_functions("research/experiment.py", ["select_wells", "score_window", "paired_summary", "evaluate"]),
        source_functions("research/reference_variants.py", ["with_parameters"]),
        source_functions("research/ink_split.py", ["split_trace", "split_merged_ink", "decode_ink_split", "partition_ink"]),
    ])

    training = "import random\n" + "\n".join(
        f"{name} = {value!r}" for name, value in (
            ("SEED", SEED), ("CROP", CROP), ("CROPS_PER_WELL", CROPS_PER_WELL),
            ("STEPS", STEPS), ("BATCH_SIZE", BATCH_SIZE), ("LR", LR),
        )
    ) + "\n\n" + source_functions("research/finetune.py", [
        "training_ids", "audit_ids", "well_crops", "build_crops", "zone_loss", "fit_detector"
    ])
    model_study = source_functions("research/submit_file.py", ["full_well_probability"]) + "\n\nCOLUMNS = ('curve_pq', 'matched', 'missed', 'spurious')\n\n" + source_functions(
        "research/model_study.py", ["score_models", "write_json", "run_study"]
    )
    v3 = json.loads(Path("research/history.json").read_text())["v3"]
    results_v3 = f"""
    ## Detector study · whole-well results

    | Configuration | Curve-PQ | Matched | Missed | Spurious |
    | --- | ---: | ---: | ---: | ---: |
    | Current control | {v3['control'][0]:.4f} | {v3['control'][1]:.2f} | {v3['control'][2]:.2f} | {v3['control'][3]:.2f} |
    | Selected detector | {v3['candidate'][0]:.4f} | {v3['candidate'][1]:.2f} | {v3['candidate'][2]:.2f} | {v3['candidate'][3]:.2f} |

    The selected checkpoint used **{v3['step']} optimizer steps** and threshold **{v3['threshold']:.2f}**.
    On {v3['wells']} fresh wells the paired change was **{v3['delta']:+.4f}**,
    with a 95% well-bootstrap interval of **[{v3['ci95'][0]:+.4f}, {v3['ci95'][1]:+.4f}]**.
    Matched, missed and spurious counts are per scoring window, averaged within each well.
    {v3['decision']} These wells are now part of the experiment history.
    """

    ledger = json.loads(Path("docs/validation-cohorts.json").read_text())
    budget = json.loads(Path("research/history.json").read_text())["v5"]["comparisons"]["confirmation"]
    budget_note = f"""
    ## Rank weak curves within the coverage budget

    Version 5 keeps the version 4 fit, probability cutoff and 80% minimum depth coverage.
    It considers the weakest predicted curve first. If that curve fits the available budget,
    remove it and debit its occupied depth bands. Otherwise try the next curve. Ties follow
    the original curve order. The classifier uses only information available at inference.

    On {budget['n']} complete scans outside classifier fitting, cutoff selection and the earlier
    holdout, the version 4 and ranked policies scored **{budget['control'][0]:.5f}** and
    **{budget['candidate'][0]:.5f}**. The paired gain was **{budget['delta'][0]:+.5f}**
    (95% well-bootstrap interval {budget['ci95'][0][0]:+.5f} to {budget['ci95'][0][1]:+.5f}).
    Six wells improved, and 21 tied. These are historical project wells drawn from the public
    embedding feature files. The subsequent 24-well audit used a separate draw from previously unexamined wells.

    ```python
    paths = filter_embedding_curves(raw_graph_curves, probability_uint8, metric,
                                    EMBEDDING_VALIDITY_MODEL, ranked_pruning=True)
    ```

    The cohort ledger below identifies reused wells, records each classifier split, and lists
    the completed independent audit cohorts. Use it to exclude previously exposed wells when drawing a new comparison.
    """

    history = json.loads(Path("research/history.json").read_text())
    official = history["first_submission"]
    outside = history["v5"]["outside_pool_21"]["ranked"]
    leaderboard_note = f"""
    ## First official submission and subsequent validation

    Kaggle scored the first entry at **{official['public_score']} public Curve-PQ**
    (submission {official['submission_id']}). It used the version 3 project decoder with the
    published U-Net. The archive contained 1,000 test wells. The 24-well validation
    estimate for that submitted decoder was 0.55398.

    On the same 21 complete validation scans outside the public embedding feature set,
    the project decoder scored **{outside['means']['project'][0]:.5f}**, the version 4 filter
    **{outside['means']['v4'][0]:.5f}**, and version 5 ranked pruning **{outside['means']['v5'][0]:.5f}**.
    The paired ranked-versus-version-4 change was **{outside['primary']['delta'][0]:+.5f}**
    (95% well-bootstrap interval {outside['primary']['ci95'][0][0]:+.5f} to {outside['primary']['ci95'][0][1]:+.5f}).
    The embedding models’ scores in this comparison are local validation results.

    [Official Kaggle submission history](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/submissions) · [Compared pipelines and uncertainty](https://github.com/Aeterna-Data-AI-ML-Research/ROGII-Wellbore-curves-recognition/blob/main/docs/experiments.md#outside-pool-comparison-of-pruning-and-gap-length)
    """

    second = history.get("second_submission")
    fresh = history["v7"]["first_fresh_24"]["means"]
    locked = history["v7"]["locked_32"]
    paired = locked["comparisons"]["guard_window-v5"]
    official_summary = "The second leaderboard result is pending."
    if second is not None:
        official_summary = f"""Kaggle scored the ranked embedding pipeline at **{second['receipt']['public_score']}**,
    a change of **{float(second['score_change']):+.4f}** from the first entry. The team's
    rank went from **{second['before']['rank']} of {second['before']['teams']}** to
    **{second['after']['rank']} of {second['after']['teams']}** in the recorded public snapshots."""
    loss = history["v7"]["scoring_loss_32"]
    pooled = history["v7"]["both_submitted_models"]["56"]
    second_note = f"""
    ## Second leaderboard entry and local research

    {official_summary}

    On 24 previously unused batch-12 wells, the first model scored **{fresh['project'][0]:.5f}** and
    the second scored **{fresh['ranked'][0]:.5f}**. A later 32-well audit locked the sample and
    candidate before looking at its scans. On those wells the second model scored
    **{locked['means']['v5'][0]:.5f}**. Preventing persistent side-by-side tracks from merging and
    pruning weak sections of individual curves scored **{locked['means']['guard_window'][0]:.5f}**.
    The paired gain was **{paired['delta'][0]:+.5f}**, with a 95% well-bootstrap interval
    **[{paired['ci'][0][0]:+.5f}, {paired['ci'][0][1]:+.5f}]**. The research variant has local
    validation evidence only. Its threshold and weights were frozen before the 32-well comparison.

    Across both disjoint local samples, the first model averaged **{pooled['first'][0]:.5f}** and
    the ranked model **{pooled['second'][0]:.5f}** on 56 wells. The second won {pooled['wins']},
    lost {pooled['losses']} and tied one. In the 32-well audit its residual loss came from
    **{loss['second'][1]:.5f}** in missed curves, **{loss['second'][2]:.5f}** in extra curves and
    **{loss['second'][3]:.5f}** in imperfect geometry among matched curves. The final diagnostic
    cell computes these three terms from the official matches on any labeled scan.

    [Leaderboard](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/leaderboard) · [Experiments and failure analysis](https://github.com/Aeterna-Data-AI-ML-Research/ROGII-Wellbore-curves-recognition/blob/main/docs/experiments.md)
    """

    cells = [
        cell("overview", """
        # ROGII Curve Tracing · Curve-PQ benchmark

        **Submitted models.** Entry one used the organizer’s U-Net and color-aware splitting. Entry two used a ResNet-34 U-Net with pixel embeddings and ranked curve pruning. The quick profile reproduces the original benchmark. The final inference section runs either the ranked model or the local research variant on a complete RGB scan.

        **Questions.** How much does filtering short traces help? Do five additional training batches or splitting merged traces by ink color improve Curve-PQ on new, complete well logs?

        **What runs here.** The organizer's U-Net produces a probability map from each scanned well log. A post-processor reconstructs separate curves, and the official Curve-PQ scorer evaluates those curves. The metric matches predictions and annotations one to one within 1,600-row windows, with a 4-pixel tolerance. The report includes the counts of matched, missed, and spurious traces per window.

        [Competition overview and metric](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/overview)
        """),
        cell("history", """
        ## Version history

        | Version | Date | Experiment |
        | --- | --- | --- |
        | 1 | 2026-11-30 | Reproduced the organizer's checkpoint and decoder. Compared thresholds 0.15, 0.25, and 0.35 on 12 development wells. |
        | 2 | 2026-11-30 | Added decoder and precision ablations, a labeled-mask diagnostic, and two independent 24-well comparisons for minimum trace size. Kept the version 1 result and rerun profile. |
        | 3 | 2026-11-30 | Added zone-masked detector fine-tuning, development-only checkpoint selection and a paired audit on 24 fresh complete wells. Tested color-aware trace splitting on 24 more complete wells. |
        | 4 | 2026-11-30 | Added a fitted, optional validity filter for raw pixel-embedding graph predictions and a reproducible account of its well-level evaluation. |
        | 5 | 2026-12-01 | Confirmed ranked pruning under a coverage budget on 27 wells. Recorded split overlap and reserved 24 unexamined wells. |
        | 6 | 2026-12-01 | Recorded the official first score and independently replayed pruning policies and gap lengths on 21 complete scans. |
        | 7 | 2026-12-01 | Added the second entry record, independent audits on 24 and 32 wells, and a complete-scan embedding inference example. |

        **Subsequent local research, 30 November 2026.** On 24 complete wells, filtering the public pixel-embedding model’s curves at mean support 0.80 raised Curve-PQ from 0.69585 to 0.69954. An unconditional 0.95 cutoff lost every match on three other wells. A follow-up retained 0.80 on scans where the stricter cutoff removed too much curve coverage. On 25 separate wells, this raised Curve-PQ from 0.63813 to 0.64825, with a paired 95% interval for the gain of +0.00005 to +0.02397. On 21 further complete scans outside the public author’s validation set, the coverage-filtered embedding model scored 0.64640 against 0.56856 for the project decoder. The paired gain was +0.07784 (95% interval +0.00117 to +0.15756). These studies ran on the Mac. The first Kaggle entry uses the version 3 project decoder.

        [Full research history, cohorts and reproduction steps](https://github.com/Aeterna-Data-AI-ML-Research/ROGII-Wellbore-curves-recognition/blob/main/docs/experiments.md#preserve-curve-coverage-when-filtering-confidence) · [First-submission record](https://github.com/Aeterna-Data-AI-ML-Research/ROGII-Wellbore-curves-recognition/blob/main/docs/README.md#first-leaderboard-entry)
        """),
        cell("second-entry-and-local-research", second_note),
        cell("leaderboard-and-replay", leaderboard_note),
        cell("recorded-results", read_history()),
        cell("inputs-guide", """
        ## Inputs and execution

        Attach the organizer's training dataset, test and tools dataset, and baseline notebook output. The decoder profiles use batch-12 wells, `metric.py`, and `unet.pt`. The optional detector study also reads the training manifest and images, masks and zone tables from batches 02, 04, 06, 08 and 10. The competition's public notebook setup uses the dataset mirrors.

        [Training data](https://www.kaggle.com/datasets/asimandia/rogii-wellbore-train) · [Test and tools](https://www.kaggle.com/datasets/asimandia/rogii-wellbore-test) · [Checkpoint output](https://www.kaggle.com/code/asimandia/rogii-baseline-unet-2gpu-local)

        Start with `MODE = "quick_ink"` to compare three decoders on six windows. The original `quick` profile remains available. Use the larger profiles to reproduce the recorded comparisons. A GPU shortens the larger profiles. The notebook chooses CUDA, MPS, or CPU based on availability. Seeds apply to well selection and bootstrap resampling. The decoder profiles run with fixed weights. Set `RUN_DETECTOR_STUDY = True` on an accelerator to run the training and whole-well evaluation cells.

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

        This cell loads the Apache 2.0 U-Net and skeleton decoder from the organizer's baseline. Their source comments are preserved. The length comparison changes the minimum accepted trace size. The ink splitter then examines color and depth within a trace. All decoder variants receive the same checkpoint probabilities at each window.

        [Pizzaboi's baseline notebook, version 2](https://www.kaggle.com/code/asimandia/rogii-baseline-unet-2gpu-local?scriptVersionId=371505682)
        """),
        cell("reference", "nn = torch.nn\nF = torch.nn.functional\n\n" + reference, "code"),
        cell("locate", inputs, "code"),
        cell("execute", run, "code"),
        cell("report-guide", """
        ## Read the output

        A positive paired delta means the candidate outscored its control on these wells. The bootstrap samples wells with replacement, preserving every within-well comparison. It reflects sampling uncertainty within this validation design. Use the quick profile to check that inputs and execution work. Use the full paired profiles to assess a change.

        The detector study below switches from independently decoded windows to whole-well predictions. Compare each candidate with its paired control within the same evaluation design.
        """),
        cell("summary", summary, "code"),
        cell("detector-design", """
        ## Fine-tune the detector

        Draw 16 wells from each of five training batches, then sample 32 native-resolution crops per well. Half the crop centers come from labeled ink and half from the annotated area. Both the binary cross-entropy and Dice losses ignore pixels outside the labeled rectangles. Keep the original BatchNorm running statistics while updating its affine parameters and convolution weights.

        Zero loss weight on unlabeled pixels is a sparse-supervision technique. Here the training rectangles define which pixels contribute to each loss. [Çiçek et al., *3D U-Net*, section 2](https://arxiv.org/pdf/1606.06650)

        Start from the published weights, train with AdamW, and save snapshots at 120 and 360 steps. The study uses fixed sampling seeds. Hardware and library versions can affect the fitted weights. The local report records both the source and resulting checkpoint hashes.

        Use 12 development wells to compare the snapshots at thresholds 0.15 and 0.35. Choose the adapted configuration with the highest mean well Curve-PQ. The control uses the organizer checkpoint, threshold 0.15 and a 175-pixel minimum trace. Freeze the choice before opening the audit results.
        """),
        cell("detector-training", training, "code"),
        cell("detector-audit", model_study, "code"),
        cell("detector-run", """
        if RUN_DETECTOR_STUDY:
            training_data = images.parent
            manifest_file = locate("train_manifest.csv", "data")
            study_root = output_root / "multibatch"
            fit_detector(training_data, weights, UNet, study_root, device, manifest_file)
            for phase in ("development", "audit"):
                options = argparse.Namespace(phase=phase, data=training_data, output=study_root, device=device)
                run_study(options, UNet, curves_from_mask, weights, metric)
        """, "code"),
        cell("detector-results", results_v3),
        cell("instance-guide", f"""
        ## What the training masks retain

        The original binary-mask oracle scored {json.loads(Path('research/history.json').read_text())['dev']['oracle_reference']:.4f}
        on the development wells. Treating each nonzero mask value as a separate trace and estimating its median
        column per depth row scored {v3['mask']['summary']['curve_pq']:.4f}. The calculation uses training labels as input.
        Across {v3['mask']['curves_probed']} development curves, the median share of vertices carrying a curve’s dominant
        nonzero mask value was {v3['mask']['median_vertex_purity']:.1%}. The audit and test inference see RGB alone.
        Rerun this diagnostic with `mask_diagnostic(images.parent, metric)` after executing the function definitions below.
        """),
        cell("instance-code", source_functions("research/mask_identity.py", ["instance_centerlines", "mask_diagnostic"]), "code"),
        cell("ink-guide", f"""
        ## Split merged traces using ink color

        The baseline can join two curves where they touch. Group the existing skeleton chains by chromaticity,
        then accept a split only if both groups have sustained support at different x positions in the same depth rows.
        This preserves entire chains and limits the result to 300 curves per well.

        On 12 development wells this raised window-level Curve-PQ from **{v3['ink']['dev_control']:.4f}** to
        **{v3['ink']['dev_candidate']:.4f}**. Combining the adapted detector and this splitter scored
        **{v3['ink']['combined_development']:.4f}** on the same wells. A frozen comparison on **24 additional complete wells**
        scored **{v3['ink']['control']:.4f}** for the existing decoder and **{v3['ink']['candidate']:.4f}** for
        the color-aware decoder. The paired change was **{v3['ink']['delta']:+.4f}** with 95% interval
        **[{v3['ink']['ci95'][0]:+.4f}, {v3['ink']['ci95'][1]:+.4f}]**. Both used the published detector,
        threshold 0.15 and the 175-pixel minimum. {v3['ink']['decision']}
        Set `MODE = "ink_development"` for the development comparison or `RUN_INK_AUDIT = True` for the full-well replication.
        """),
        cell("ink-audit", source_functions("research/decoder_audit.py", ["decoder_audit_ids", "run_decoder_audit"]), "code"),
        cell("ink-run", """
        if RUN_INK_AUDIT:
            run_decoder_audit(images.parent, output_root / "multibatch", UNet, curves_from_mask,
                              weights, metric, device)
        """, "code"),
        cell("production-guide", """
        ## Write competition predictions

        The helper below enables the validated color split by default and uses the audit's whole-well tiling. Supply the sample submission,
        both test directories, the fitted model in evaluation mode, the validated threshold and
        `with_parameters(curves_from_mask, MIN_TRACK=175)`. The writer validates each set of curves and
        writes the ZIP after it processes every requested well.
        """),
        cell("production-code", "import csv\nimport io\nimport os\nimport tempfile\nimport zipfile\n\n" +
             source_functions("research/submit_file.py", ["write_predictions"]), "code"),
        cell("embedding-validity-guide", """
        ## Apply the learned filter to embedding predictions

        Use the foreground map and raw graph curves from the same scan and the published
        ResNet-34 embedding checkpoint. The map must be a two-dimensional uint8 array at native
        resolution. Supply the polylines returned by the public notebook’s `curves_v2`.
        The filter first removes weakly supported curves and then estimates which remaining
        curves are likely to match a label. Both stages preserve a minimum amount of predicted
        coverage on each scan. Inference uses the scan’s predictions and the fitted parameters.

        ```python
        paths = filter_embedding_curves(raw_graph_curves, probability_uint8, metric, EMBEDDING_VALIDITY_MODEL)
        control = filter_embedding_curves(raw_graph_curves, probability_uint8, metric, EMBEDDING_VALIDITY_MODEL, learned=False)
        ```

        We fitted the classifier on 24 wells and selected its 0.40 cutoff on a different 24.
        On 25 held-out wells, Curve-PQ rose from **0.64825 to 0.68440** (paired gain **+0.03616**,
        95% well-bootstrap interval **+0.01537 to +0.06082**). It reduced both spurious curves
        and some valid matches. The first project submission uses the version 3 decoder.

        [Source embedding model and graph](https://www.kaggle.com/code/mufasasimon/rogii-u-net-pixel-embeddings-lb-0-5999?scriptVersionId=375944065) · [Study protocol and results](https://github.com/Aeterna-Data-AI-ML-Research/ROGII-Wellbore-curves-recognition/blob/main/docs/experiments.md#learn-which-predicted-curves-to-retain)
        """),
        cell("embedding-validity", "import json\nimport numpy as np\nfrom scipy.special import expit\n\n"
             + "EMBEDDING_VALIDITY_MODEL = " + pformat(json.loads(Path("research/embedding_validity.json").read_text()), sort_dicts=False, width=88)
             + "\n\n" + source_functions("research/embedding_filter.py",
                                            ["embedding_curve_features", "ranked_coverage_mask", "filter_embedding_curves"]), "code"),
        cell("ranked-pruning-guide", budget_note),
        cell("validation-cohorts", "# Batch 12 IDs and study roles. The reserved wells have no recorded results.\n"
             + "VALIDATION_COHORTS = " + pformat(ledger, sort_dicts=False, compact=True, width=100), "code"),
        cell("complete-embedding-guide", """
        ## Trace a complete scan with the second model

        Download Simon Makumi's public notebook and its output `model.pt`. The loader verifies
        the graph cell and checkpoint against the exact revisions used for validation. It reads
        only the graph definitions. The RGB forward pass uses 1,024-pixel cores with 64 pixels of
        context and a six-dimensional identity vector per foreground pixel. The graph links
        gaps of up to 300 rows. Ranked pruning applies the fitted 0.40 curve threshold while
        preserving at least 80% of the selected curves' occupied depth bands.

        The experimental switch additionally checks for repeated side-by-side tracks and applies
        a trained window classifier to 1,600-row sections. A removed section leaves an explicit
        gap under the original curve ID. The official second entry used the default settings.

        Set the three paths in the example cell to a public notebook source file, its checkpoint
        and one TIFF. Set `RUN_EMBEDDING_SCAN = True` to execute it. The cell produces polylines
        ready for the competition's `curves` column. For local use, install torchvision compatible
        with the installed PyTorch and OpenCV; the project data guide lists the tested versions.

        [Upstream notebook and weights](https://www.kaggle.com/code/mufasasimon/rogii-u-net-pixel-embeddings-lb-0-5999?scriptVersionId=375944065) · [Input setup](https://github.com/Aeterna-Data-AI-ML-Research/ROGII-Wellbore-curves-recognition/blob/main/docs/data.md)
        """),
        cell("embedding-graph-source", Path("research/embedding_graph.py").read_text(), "code"),
        cell("depth-window-filter", Path("research/window_pruning.py").read_text().replace(
            "from research.embedding_filter import embedding_curve_features", "# embedding_curve_features is defined above.") +
             "\nWINDOW_VALIDITY_MODEL = " + pformat(json.loads(Path("research/window_validity.json").read_text())), "code"),
        cell("embedding-network", "\n".join(line for line in Path("research/embedding_inference.py").read_text().splitlines()
             if not line.startswith("from research.")), "code"),
        cell("embedding-scan-example", """
        RUN_EMBEDDING_SCAN = False
        EXPERIMENTAL_GEOMETRY = False
        GRAPH_NOTEBOOK = None
        EMBEDDING_CHECKPOINT = None
        WELL_SCAN = None

        if RUN_EMBEDDING_SCAN:
            if not all((GRAPH_NOTEBOOK, EMBEDDING_CHECKPOINT, WELL_SCAN)):
                raise ValueError("Set GRAPH_NOTEBOOK, EMBEDDING_CHECKPOINT and WELL_SCAN first.")
            device = "cuda" if torch.cuda.is_available() else ("mps" if torch.backends.mps.is_available() else "cpu")
            graph = load_embedding_graph(GRAPH_NOTEBOOK, parallel_guard=EXPERIMENTAL_GEOMETRY)
            network = load_embedding_checkpoint(EMBEDDING_CHECKPOINT, device, EMBEDDING_VALIDITY_MODEL)
            with Image.open(WELL_SCAN) as scan:
                rgb = np.asarray(scan.convert("RGB"))
            embedding_prediction = trace_embedding_scan(
                network, rgb, device, graph, metric, EMBEDDING_VALIDITY_MODEL,
                window_model=WINDOW_VALIDITY_MODEL if EXPERIMENTAL_GEOMETRY else None,
            )
            print(len(embedding_prediction), "curves")
        """, "code"),
        cell("window-loss-guide", """
        ## Diagnose the remaining error on one labeled scan

        A missed annotation and an extra prediction each cost one divided by the window's
        denominator, `2 × matches + misses + extras`. Imperfect placement of matched curves
        accounts for the remaining loss. The four reported values, including Curve-PQ, sum to
        one. The breakdown uses the same visible geometry, matching tolerance and 1,600-row
        windows as the official scorer. The optional example runs only when the TIFF above
        has a training annotation.
        """),
        cell("window-loss-diagnostic", Path("research/score_components.py").read_text() + "\n" + dedent("""
        if RUN_EMBEDDING_SCAN:
            annotated = labelled_wells[labelled_wells["id"] == Path(WELL_SCAN).stem]
            if len(annotated) == 1:
                row = annotated.iloc[0]
                print(curve_pq_breakdown(metric, row["curves"], embedding_prediction, row["zone"]))
        """), "code"),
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
