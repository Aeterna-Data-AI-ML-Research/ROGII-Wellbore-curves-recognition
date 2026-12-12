# Competition data

Use the [official ROGII data page](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/data) for field definitions and access. The table gives paths relative to the repository’s `data/` directory. Git tracks the guide and excludes the competition files.

| Path | Contents |
| --- | --- |
| `train_manifest.csv` | Records the batch of every labeled well. |
| `train_images_b01/` through `train_images_b12/` | TIFF scans for the 12 training batches. |
| `train_masks_b01/` through `train_masks_b12/` | PNG label rasters. Nonzero values identify foreground and can distinguish curves within a well. |
| `train_curves_b01.csv` through `train_curves_b12.csv` | Well IDs, separate curves, and labeled rectangles for each batch. |
| `test_images_01/` and `test_images_02/` | The two unlabeled test parts. |
| `sample_submission.csv` | Submission IDs and column layout. |
| `metric.py` and `metric_native.rs` | The official Curve-PQ scorer and its native kernel source. |

The default notebook profile uses `train_images_b12/`, `train_curves_b12.csv`, and `metric.py`. A local copy of the organizer’s checkpoint belongs in `references/unet.pt` at the repository root. The local benchmark uses batch 12 exclusively for validation.

For Kaggle execution, attach the organizers’ [train dataset](https://www.kaggle.com/datasets/asimandia/rogii-wellbore-train), [test and tools dataset](https://www.kaggle.com/datasets/asimandia/rogii-wellbore-test), and [baseline notebook output](https://www.kaggle.com/code/asimandia/rogii-baseline-unet-2gpu-local). Competition data is licensed for non-commercial use under the competition rules.


The five-batch fine-tune reads 16 wells each from batches 02, 04, 06, 08 and 10. `training_ids()` in `research/finetune.py` reproduces the IDs from the manifest. For each selected batch, supply its zone CSV and the selected TIFF/PNG pairs. The whole-well audit needs 24 additional batch-12 TIFFs. `audit_ids()` draws them after excluding earlier development, holdout and confirmation wells. The Kaggle training dataset mount supplies these paths directly.

To populate a fresh checkout with all inputs for the recorded studies, install the Kaggle Python package alongside the pinned modeling dependencies and configure the account locally. Run the following from the repository root.

```sh
python -m research.fetch_inputs --download
```

The command fetches the training and validation study inputs and handles individual zipped CSVs. For full test inference, also supply the official sample CSV and both test-image folders. Once the manifest and batch-12 label table are present, omit `--download` to print the exact file list. The second 24-well audit excludes the previous 84 wells with seed 2403.

## Local benchmark

Use Python 3.11 and the dependencies in `requirements.txt`. From the repository root, fetch the published baseline and checkpoint:

```sh
python -m kaggle kernels pull asimandia/rogii-baseline-unet-2gpu-local/2 -p references
python -m kaggle kernels output asimandia/rogii-baseline-unet-2gpu-local/2 -p references --file-pattern '^unet\.pt$'
```

Place the files described above in `data/`. To match the initial run, download these 12 batch-12 TIFFs in addition to `train_curves_b12.csv` and `metric.py`:

```text
fde67e61 f7056751 f8e9202e fce59a97 fc0579f5 fc041068
f5f09b2c f08db1c4 f107033c faa07c27 fd72976d f2c09b3b
```

Fetch a competition file with `python -m kaggle competitions download -c rogii-2-wellbore-curve-tracing -f <file> -p <destination>`. Place each TIFF in `data/train_images_b12/`.

```sh
python benchmark.py --wells 12 --windows 3
```

The run writes `runs/baseline.json`. The initial run averaged 0.6263, 0.6270, and 0.6281 Curve-PQ at thresholds 0.15, 0.25, and 0.35 across 36 sampled windows. At 0.35, the decoder missed 1.50 curves per window on average and added 1.44 spurious ones. The sweep is a small diagnostic sample. Use a larger full-well validation run to measure improvement. This benchmark decodes inside each sampled window.

The [notebook](../notebooks/01_curve_pq_benchmark.ipynb) retains the first four benchmark releases in its version history. The default quick profile also demonstrates color-aware splitting. The historical `quick` profile reproduces the 175-pixel comparison. The validation profiles reproduce the recorded threshold and length studies. Rebuild it with `python build_notebook.py` from the repository root.

## Inputs for the optional embedding filter

The filter consumes raw polylines from the public embedding graph and its foreground map for the same scan. Use the `prob` array from a published validation `.npz` file, or generate it with the author’s checkpoint. The probabilities are uint8 values on the native image grid. Inference uses the model’s shipped parameters, without labels or validation zones. The original submission and its `research.submit_file` entry point continue to use the version 3 U-Net pipeline. [Public notebook, checkpoint and validation files](https://www.kaggle.com/code/mufasasimon/rogii-u-net-pixel-embeddings-lb-0-5999?scriptVersionId=375944065) · [Filter and model files](strategies.md) · [Notebook example](../notebooks/01_curve_pq_benchmark.ipynb)

The notebook includes the batch-12 cohort ledger and both learned pruning policies. Use the selected graph’s native-resolution uint8 foreground map. Pass `ranked_pruning=True` for the version 5 policy. [Usage and fitted parameters](../notebooks/01_curve_pq_benchmark.ipynb) · [Cohort IDs](validation-cohorts.json)

## Reproduce the second embedding entry

The notebook's complete-scan example uses the published model output and upstream source. On the local machine we used PyTorch 2.15.0, torchvision 0.29.2, and opencv-python-headless 4.11.0.86. Select a torchvision build compatible with your existing PyTorch installation. Retrieve the two upstream artifacts into ignored local directories.

```bash
python -m kaggle kernels pull mufasasimon/rogii-u-net-pixel-embeddings-lb-0-5999 -p references/embedding-source
python -m kaggle kernels output mufasasimon/rogii-u-net-pixel-embeddings-lb-0-5999 -p references/embedding-weights --file-pattern '^model[.]pt$'
```

Set `GRAPH_NOTEBOOK`, `EMBEDDING_CHECKPOINT` and `WELL_SCAN` in the final example of the benchmark notebook, then enable `RUN_EMBEDDING_SCAN`. The notebook verifies the graph cell and checkpoint digest. Its default returns the ranked graph curves for the TIFF. To replay the 32-well experimental candidate, enable `EXPERIMENTAL_GEOMETRY`. Scoring requires the organizer's `metric.py` and the training annotations. Inference accepts an RGB scan alone. The manifest must retain all test IDs as strings, including leading zeros.

The scorer limits each continuous part independently. The serializer introduces a gap at a shared existing vertex if a part would exceed two million pixels of arc length. It preserves every segment and the curve ID. [Pinned source and weights](https://www.kaggle.com/code/mufasasimon/rogii-u-net-pixel-embeddings-lb-0-5999?scriptVersionId=375944065) · [Benchmark notebook](../notebooks/01_curve_pq_benchmark.ipynb)

## Reproduce the latest entry

The December 12 probes use the same routed parent, entry 59474961. For ROG05, ROG06 and ROG07, inspect the corresponding `runs/rog-submissions/ROGXX/` directory on the mounted project volume. Compare `submission.csv.zip` with the digest in `archive-validation.json` and `official-submission.json`. The latest submission by time was ROG06. ROG05 and ROG07 tied for the best recorded public score. [Archive hashes and counts](rog05-07-kaggle.md) · [Parent assembly](router-test-assembly.md)

The shared policy and packaging code is in `runs/rog-submissions/policies.py` and `package_test.py`. The saved `parity.json` covers eight calibration wells. Reproducing scores does not require a new upload. [ROG05](rog05-replacement-veto.md) · [ROG06](rog06-visibility-guard.md) · [ROG07](rog07-match-recovery.md)

## Reproduce the 0.7805 entry

Entry **59453002** (0.7805 public) groups ConvNeXt fragments that follow one Curve2Former track. Its Mac packaging directory is `runs/convnext-missing-curves/query-id-links/test-candidate/`. Use `export_test.py` and `check_archive.py` in the parent directory with the pinned source archives on the mounted project volume. [Validation and packaging record](convnext-missing-curves.md)

| Local artifact | What to verify |
| --- | --- |
| `submission.csv.zip` | SHA-256 `ad6da8685c833bc0e6e7fc2951c631e18e1438f3bb3f57a80a19227732548097`. All 1,000 rows were nonempty, in sample submission order, and 60 IDs retained leading zeros. |
| `archive-validation.json` | Official parser and archive checks for all 1,000 wells. |
| `official-submission.json` | Initial registration receipt. The completed 0.7805 score was verified in Kaggle submission history. |
| `runs/missed-ink-recovery/control.json` | Physical control reconstruction for the 60 calibration wells, pinned to the submitted archive digest. |

## Reproduce the 0.7783 entry

For entry **59390142** (0.7783 public), the local run directory is `runs/convnext-edit-study/`. The deployed recovery policy combines the frozen ConvNeXt v2 archive in `runs/convnext-v2-submission/` with the donor archive in `runs/ink-links-submission/`. The packager uses the test scans, fitted models and deployment settings on the mounted project volume. [Validation and packaging record](convnext-edit-study.md)

| Local artifact | What to verify |
| --- | --- |
| `deployment.json` and `models.joblib` | Fitted whole-trace recovery policy used for test predictions. |
| `package.py` and `archive.json` | Packaging procedure, input digests and output counts. The recovery added 909 traces across 311 wells. |
| `submission.csv.zip` | SHA-256 `06a0bff9137fb06db7ec0b96a544503beb179c628e7d7b766483f8361d380d4e`. All 1,000 rows were nonempty and 60 IDs had leading zeros. |
| `submission.json` and `leaderboard.json` | Kaggle's completed entry, public score and timestamped leaderboard snapshot. |

## Reproduce the 0.7535 donor

Entry 59253722 (0.7535) adds centerline voting, continuity-neighbor links and an optical gap join to the depth-local decoder. Its notebook, research scripts and reproduction notes are in the Git-ignored `runs/top-five-research/work/top5/ink-links/` directory. Start with `REPRODUCING.md` there. The scored archive and receipt are in `runs/ink-links-submission/`. The notebook expects the upstream embedding checkpoint above as an input. [False ink and curve identity](false-ink-and-curve-identity.md)
