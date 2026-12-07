# ROGII Wellbore Curve Tracing

This project traces individual curves on scanned well logs. The current Kaggle baseline is **0.7978 public Curve-PQ** (59474961), a gain of 0.0173 over entry 59453002 (0.7805). A crowding router selects Curve2Former curves in 15% of the 1,600-row windows (122 of 1,000 wells) and keeps the ConvNeXt entry elsewhere. [Router build and result](docs/router-test-assembly.md) · [Previous entry](docs/convnext-missing-curves.md) · [Kaggle submission history](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/submissions)

The latest Mac study retained distinct raw Curve2Former paths at crossings. It gained **+0.001510** on calib_60 and **+0.000722** on the other 55 wells. It preserved all nine protected matches and the earlier recovered curve. Four added false traces and a gain below +0.005 kept the candidate local. [Crossing-guide validation](docs/crossing-guide-recovery.md)

Start with the [project handoff and submission status](docs/README.md). The [contest guide](docs/competition.md), [strategies](docs/strategies.md) and [dead ends](docs/dead-ends.md) explain the rules, what to run and what previous experiments ruled out. Setup and reproduction commands are in the [data guide](docs/data.md) and [experiment log](docs/experiments.md).

The [validation notebook](notebooks/01_curve_pq_benchmark.ipynb) retains benchmark versions 1–7, including both learned pruning policies for embedding predictions. The U-Net and skeleton decoder are adapted from the organizer’s Apache-2.0 baseline. [Public benchmark](https://www.kaggle.com/code/moranzavdi/rogii-curve-pq-validation-benchmark) · [Original model](https://www.kaggle.com/code/asimandia/rogii-baseline-unet-2gpu-local?scriptVersionId=371505682) · [License](LICENSE)
