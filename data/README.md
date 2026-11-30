# Competition data

Use the [official ROGII data page](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/data) for field definitions and access. Git tracks this guide. The competition files stay on disk under this directory.

| Path | Contents |
| --- | --- |
| `train_manifest.csv` | Records the batch of every labeled well. |
| `train_images_b01/` through `train_images_b12/` | TIFF scans for the 12 training batches. |
| `train_masks_b01/` through `train_masks_b12/` | PNG label rasters. Nonzero values identify foreground and can distinguish curves within a well. |
| `train_curves_b01.csv` through `train_curves_b12.csv` | Well IDs, separate curves, and labeled rectangles for each batch. |
| `test_images_01/` and `test_images_02/` | The two unlabeled test parts. |
| `sample_submission.csv` | Submission IDs and column layout. |
| `metric.py` and `metric_native.rs` | The official Curve-PQ scorer and its native kernel source. |

The default notebook profile uses `train_images_b12/`, `train_curves_b12.csv`, and `metric.py`. A local copy of the organizer’s checkpoint belongs in `../references/unet.pt`. The local benchmark uses batch 12 exclusively for validation.

For Kaggle execution, attach the organizers’ [train dataset](https://www.kaggle.com/datasets/asimandia/rogii-wellbore-train), [test and tools dataset](https://www.kaggle.com/datasets/asimandia/rogii-wellbore-test), and [baseline notebook output](https://www.kaggle.com/code/asimandia/rogii-baseline-unet-2gpu-local). Competition data is licensed for non-commercial use under the competition rules.


The five-batch fine-tune reads 16 wells each from batches 02, 04, 06, 08 and 10. `training_ids()` in `research/finetune.py` reproduces the IDs from the manifest. For each selected batch, supply its zone CSV and the selected TIFF/PNG pairs. The whole-well audit needs 24 additional batch-12 TIFFs. `audit_ids()` draws them after excluding earlier development, holdout and confirmation wells. The Kaggle training dataset mount supplies these paths directly.

To populate a fresh checkout with all inputs for the recorded studies, install the Kaggle Python package alongside the pinned modeling dependencies and configure the account locally. Run the following from the repository root.

```sh
python -m research.fetch_inputs --download
```

The command fetches missing files and handles individual zipped CSVs. Once the manifest and batch-12 label table are present, omit `--download` to print the exact file list. The second 24-well audit excludes the previous 84 wells with seed 2403.
