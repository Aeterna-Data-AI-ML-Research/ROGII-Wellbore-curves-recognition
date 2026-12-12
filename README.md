# ROGII Wellbore Curve Tracing

This project traces individual curves on scanned well logs. **ROG05 and ROG07 share the highest recorded public Curve-PQ of 0.7987** as of 12 December 2026. Both refine the crowding router in entry 59474961, the fixed comparison model at 0.7978 public. [Scored entries](docs/README.md#scored-entries) · [Candidate register](docs/submission-candidates.md)

[ROG31](docs/rog31-fused-path-oracle.md) tested where to split and reconnect fused paths. With labels available, its best whole-well replay gained +0.004223 on 60 wells. It fell short of the +0.005 target even with that advantage. The next research question is whether two complementary fragments can recover a missing exit from a crossing. [What worked](docs/strategies.md) · [What to avoid repeating](docs/dead-ends.md)

Start with the [project handoff and submission status](docs/README.md). The [contest guide](docs/competition.md) covers the rules and official links. Setup and reproduction commands are in the [data guide](docs/data.md) and [experiment log](docs/experiments.md).

The [validation notebook](notebooks/01_curve_pq_benchmark.ipynb) retains benchmark versions 1–7, including both learned pruning policies for embedding predictions. The U-Net and skeleton decoder are adapted from the organizer’s Apache-2.0 baseline. [Public benchmark](https://www.kaggle.com/code/moranzavdi/rogii-curve-pq-validation-benchmark) · [Original model](https://www.kaggle.com/code/asimandia/rogii-baseline-unet-2gpu-local?scriptVersionId=371505682) · [License](LICENSE)
