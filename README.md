# ROGII Wellbore Curve Tracing

Reproducible experiments for the [ROGII Kaggle competition](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/overview). The first experiment uses the official checkpoint, decoder, and Curve-PQ scorer to measure the effect of a segmentation threshold.

- [Data layout and Kaggle inputs](data/README.md)
- [01 · Curve-PQ validation benchmark](notebooks/01_curve_pq_benchmark.ipynb)
- [Experiment design, scores, and reproduction](research/README.md)

## Current model evidence

The default prediction pipeline uses the published U-Net at threshold 0.15, filters traces below 175 skeleton pixels and splits merged traces when distinct ink colors stay separated at the same depths. On **24 fresh complete wells**, the split raised Curve-PQ from **0.5252 to 0.5540**. The mean paired gain was **+0.0288** with a 95% well-bootstrap interval of **[+0.0056, +0.0567]**.

A separate 24-well audit scored the five-batch fine-tune at **0.3814** against **0.3954** for its paired control. The notebook records both experiments, including the development-only comparison of combined changes. The research guide includes the production command and validation protocol.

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

The notebook retains all three releases in its version history. The default quick profile also demonstrates color-aware splitting. The historical `quick` profile reproduces the 175-pixel comparison. The validation profiles reproduce the recorded threshold and length studies. Rebuild it with `python build_notebook.py` from the repository root.

The U-Net and skeleton decoder are adapted from [Pizzaboi’s Apache-2.0 Kaggle baseline](https://www.kaggle.com/code/asimandia/rogii-baseline-unet-2gpu-local?scriptVersionId=371505682). See [LICENSE](LICENSE) for the code license.
