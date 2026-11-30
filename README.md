# ROGII Wellbore Curve Tracing

Reproducible experiments for the [ROGII Kaggle competition](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/overview). The first experiment uses the official checkpoint, decoder, and Curve-PQ scorer to measure the effect of a segmentation threshold.

- [Data layout and Kaggle inputs](data/README.md)
- [01 · Curve-PQ validation benchmark](notebooks/01_curve_pq_benchmark.ipynb)
- [Experiment design, scores, and reproduction](research/README.md)

## Local benchmark

Use Python 3.11 and the dependencies in `requirements.txt`. From the repository root, fetch the published baseline and checkpoint:

```sh
python -m kaggle kernels pull asimandia/rogii-baseline-unet-2gpu-local/2 -p references
python -m kaggle kernels output asimandia/rogii-baseline-unet-2gpu-local/2 -p references --file-pattern '^unet\.pt$'
```

Place the files described in the [data guide](data/README.md) in `data/`. To match the initial run, download these 12 batch-12 TIFFs in addition to `train_curves_b12.csv` and `metric.py`:

```text
fde67e61 f7056751 f8e9202e fce59a97 fc0579f5 fc041068
f5f09b2c f08db1c4 f107033c faa07c27 fd72976d f2c09b3b
```

Fetch a competition file with `python -m kaggle competitions download -c rogii-2-wellbore-curve-tracing -f <file> -p <destination>`. Place each TIFF in `data/train_images_b12/`.

```sh
python benchmark.py --wells 12 --windows 3
```

The run writes `runs/baseline.json`. The initial run averaged 0.6263, 0.6270, and 0.6281 Curve-PQ at thresholds 0.15, 0.25, and 0.35 across 36 sampled windows. At 0.35, the decoder missed 1.50 curves per window on average and added 1.44 spurious ones. The sweep is a small diagnostic sample. Use a larger full-well validation run to measure improvement. This benchmark decodes inside each sampled window.

The notebook retains both releases in its version history. Its quick profile compares the control with the 175-pixel minimum. The validation profiles reproduce the recorded threshold and length studies. Rebuild it with `python build_notebook.py` from the repository root.

The U-Net and skeleton decoder are adapted from [Pizzaboi’s Apache-2.0 Kaggle baseline](https://www.kaggle.com/code/asimandia/rogii-baseline-unet-2gpu-local?scriptVersionId=371505682). See [LICENSE](LICENSE) for the code license.
