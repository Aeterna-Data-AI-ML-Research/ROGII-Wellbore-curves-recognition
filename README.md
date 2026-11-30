# ROGII Wellbore Curve Tracing

This project traces individual curves on scanned well logs for ROGII’s Kaggle competition. The first Kaggle submission earned **0.4454 public Curve-PQ** (entry `59178334`). Its pipeline uses the published U-Net and a color-aware decoder. On 24 held-out complete wells, color-aware splitting raised Curve-PQ from **0.5252 to 0.5540**. [Competition overview](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/overview)

Start with the [project handoff and submission status](docs/README.md). The [contest guide](docs/competition.md), [strategies](docs/strategies.md) and [dead ends](docs/dead-ends.md) explain the rules, what to run and what previous experiments ruled out. Setup and reproduction commands are in the [data guide](docs/data.md) and [experiment log](docs/experiments.md).

The [validation notebook](notebooks/01_curve_pq_benchmark.ipynb) retains benchmark versions 1–6, including both learned pruning policies for embedding predictions. The U-Net and skeleton decoder are adapted from the organizer’s Apache-2.0 baseline. [Public benchmark](https://www.kaggle.com/code/moranzavdi/rogii-curve-pq-validation-benchmark) · [Original model](https://www.kaggle.com/code/asimandia/rogii-baseline-unet-2gpu-local?scriptVersionId=371505682) · [License](LICENSE)
