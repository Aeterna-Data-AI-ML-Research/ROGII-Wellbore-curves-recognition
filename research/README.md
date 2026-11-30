# Curve-PQ experiments

We kept the organizer’s U-Net checkpoint fixed and changed how its output became curves. The published threshold of 0.15 is the control. All scores use the organizer’s Curve-PQ implementation.

## Validation setup

We drew 36 batch-12 wells with seed 0. The first 12 were used to compare methods and diagnose errors. The next 24 were reserved to validate the selected candidate at threshold 0.35. A second draw used seed 1 on the remaining wells to confirm the length effect at the published 0.15 threshold. Each well contributes up to three evenly spaced, aligned 1,600-row windows that intersect the annotated depth ranges. The scorer averages scored windows within a well and then averages wells equally. We use paired bootstrap intervals resampled at the well level.

These are local sampled-window results. A full-well run can behave differently because it lets the decoder use evidence across window boundaries. Both holdouts are within batch 12 and may share scan styles with the development wells.

## Results

| Method | Development Curve-PQ |
| --- | ---: |
| Published decoder, threshold 0.15 | 0.6263 |
| Published decoder, threshold 0.35 | 0.6281 |
| Horizontal-flip average | 0.6263 |
| Tangent and color junction decoder | 0.4428 |
| Flip average with junction decoder | 0.4533 |
| Greedy depth tracker | 0.2584 |
| Graph order within reference chains | 0.6232 |
| Gap cap at 500 rows | 0.6144 |
| Minimum trace size of 175 pixels | 0.6431 |
| Minimum trace size of 65 pixels | 0.6245 |
| Remove short, low-confidence traces | 0.6286 |
| Mask hysteresis | 0.6263 |

| Confirmatory comparison | Control | Candidate | Delta | 95% paired interval |
| --- | ---: | ---: | ---: | ---: |
| Threshold 0.35, first 24 fresh wells | 0.4610 | 0.4729 | +0.0120 | [+0.0045, +0.0209] |
| Threshold 0.15, next 24 fresh wells | 0.4415 | 0.4483 | +0.0069 | [+0.0013, +0.0143] |

The length filter helped 10 wells at threshold 0.35 and 7 wells at threshold 0.15. The remaining wells tied within each paired test. With the published 0.15 threshold, matched curves stayed at 1.73 per window while spurious curves fell from 2.14 to 1.58. Keep the 175-pixel cutoff as a candidate for full-well validation.

## What the diagnostics showed

- Feeding the published decoder the official label masks raised development Curve-PQ from **0.6263 to 0.7796**. Extra predicted curves per window fell from **1.36 to 0.11**, while missed curves went from **1.53 to 1.47**. The binary masks still discard curve identity, and the published decoder leaves substantial room for recovering it.
- Re-expressing the annotated polylines as one x-coordinate per depth row scored **1.0000** on this sample. Depth ordering is a useful prior, with two important details. On average, **35.1%** of annotated arc length moves more than 3 columns per row. The median labeled gap was **72 rows**, and the 90th percentile was **334 rows**. These measurements motivate flexible lateral transitions and explicit gap states.
- The generic junction decoder and the greedy row tracker produced **7.75** and **10.97** spurious curves per scored window, respectively. Both passed a clean crossing check. Real scans require stronger evidence for starting and continuing a trace.

## Next model experiments

1. Compare the existing one-batch checkpoint with a model trained across batches 01–11. Keep the decoder fixed and mask the segmentation loss outside annotated rectangles. Measure missed and spurious curves alongside Curve-PQ on fresh full wells.
2. Compare connected-component linking with a global path assignment over depth-ordered candidates. Use model confidence, ink appearance, and continuity as transition costs. Explicitly represent gaps, retain steep moves, and allow multiple traces to pass through a crossing. [Kato et al., WACV 2022](https://openaccess.thecvf.com/content/WACV2022/papers/Kato_Parsing_Line_Chart_Images_Using_Linear_Programming_WACV_2022_paper.pdf)
3. Test a model that predicts each trace as an instance once the larger training split and decoder control are established. Use overlapping depth windows with consistent instance linkage. [Lal et al., LineFormer](https://arxiv.org/abs/2305.01837)

## Reproduce

Use the pinned dependencies in the repository root and the organizer’s checkpoint and notebook under `references/`. Place the batch-12 labels and official scorer under `data/`. The initial split comes from `pd.read_csv(...).sample(36, random_state=0)`. The confirmation set samples 24 of the remaining IDs with seed 1. Use the corresponding TIFF files in `data/train_images_b12/` and the first 12 PNG masks in `data/train_masks_b12/`. See the [data guide](../data/README.md) for the Kaggle download command.

```sh
python -m research.experiment --split development --oracle --output runs/curve-decoding/development.json
python -m research.experiment --split development --methods baseline15 baseline35 row_tracker ordered35 short_gap35 long_track35 short_track35 --output runs/curve-decoding/ablation.json
python -m research.experiment --split development --methods baseline15 confidence15 hysteresis15 --output runs/curve-decoding/precision.json
python -m research.label_geometry --output runs/curve-decoding/label-geometry.json
python -m research.experiment --split holdout --methods baseline15 baseline35 long_track35 --output runs/curve-decoding/holdout.json
python -m research.experiment --split confirmation --methods baseline15 long_track15 --output runs/curve-decoding/confirmation.json
```

The commands use MPS by default. Use `--device cuda` or `--device cpu` on other systems. The detailed reports are stored locally under `runs/curve-decoding/`.
