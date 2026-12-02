# ROGII Wellbore Curve Tracing

The latest submission scored **0.7535 public Curve-PQ**, rank **77 of 234** on the 2 December 2026 snapshot. The gap to fifth place was 0.1387. [Scored research and handoff](docs/false-ink-and-curve-identity.md)

This project traces individual curves on scanned well logs for ROGII’s Kaggle competition. The second Kaggle submission scored **0.6818 public Curve-PQ** (entry `59201185`), compared with **0.4454** for the first. Public rank moved from 152 to 89 in the pre-upload and post-score snapshots. [Competition overview](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/overview)

Start with the [project handoff and submission status](docs/README.md). The [contest guide](docs/competition.md), [strategies](docs/strategies.md) and [dead ends](docs/dead-ends.md) explain the rules, what to run and what previous experiments ruled out. Setup and reproduction commands are in the [data guide](docs/data.md) and [experiment log](docs/experiments.md).

The [validation notebook](notebooks/01_curve_pq_benchmark.ipynb) retains benchmark versions 1–7, including both learned pruning policies for embedding predictions. The U-Net and skeleton decoder are adapted from the organizer’s Apache-2.0 baseline. [Public benchmark](https://www.kaggle.com/code/moranzavdi/rogii-curve-pq-validation-benchmark) · [Original model](https://www.kaggle.com/code/asimandia/rogii-baseline-unet-2gpu-local?scriptVersionId=371505682) · [License](LICENSE)
