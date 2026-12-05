# ROGII Wellbore Curve Tracing

This project traces individual curves on scanned well logs. Its best recorded Kaggle entry is **0.7783 public Curve-PQ** (59390142). It keeps the ConvNeXt v2 predictions and adds selected curves from an earlier decoder. The 5 December 2026, 13:10 UTC snapshot placed the team 89th, 0.1234 behind fifth place. [Scored experiment](docs/convnext-edit-study.md) · [Competition overview](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/overview)

The latest Mac validation kept all 15 recovered window matches and eliminated all three added false traces. The gain was +0.000395 across four improved wells, below the submission gate. Entry 59390142 remains the baseline. [Crossing filter results](docs/convnext-crossing-veto.md)

Start with the [project handoff and submission status](docs/README.md). The [contest guide](docs/competition.md), [strategies](docs/strategies.md) and [dead ends](docs/dead-ends.md) explain the rules, what to run and what previous experiments ruled out. Setup and reproduction commands are in the [data guide](docs/data.md) and [experiment log](docs/experiments.md).

The [validation notebook](notebooks/01_curve_pq_benchmark.ipynb) retains benchmark versions 1–7, including both learned pruning policies for embedding predictions. The U-Net and skeleton decoder are adapted from the organizer’s Apache-2.0 baseline. [Public benchmark](https://www.kaggle.com/code/moranzavdi/rogii-curve-pq-validation-benchmark) · [Original model](https://www.kaggle.com/code/asimandia/rogii-baseline-unet-2gpu-local?scriptVersionId=371505682) · [License](LICENSE)
