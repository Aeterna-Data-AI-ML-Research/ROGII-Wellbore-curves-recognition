# ROGII Wellbore Curve Tracing

This project traces individual curves on scanned well logs. **[ROG39](docs/rog39-router-plus-repairs.md) has the highest recorded public Curve-PQ, 0.7996**, as of 13 December 2026. It combines the refit crowding router (ROG37) with the ROG07 curve repairs, each 0.7987 alone. The fixed comparison model is entry 59474961 at 0.7978 public. [Scored entries](docs/README.md#scored-entries) · [Candidate register](docs/submission-candidates.md)

[ROG32](docs/rog32-fragment-oracle.md) extended the [ROG31 split search](docs/rog31-fused-path-oracle.md) to complementary fragments on opposite sides of embedding jumps. Its best label-assisted replay gained +0.007670 on 60 wells and +0.007341 on the other 55. These results measure research headroom. ROG32 used labels to choose edits. [What worked](docs/strategies.md) · [What to avoid repeating](docs/dead-ends.md)

[ROG33](docs/rog33-duplicate-assignment.md) tested separate rankings and a duplicate detector for graph and optical additions. It gained 23 matches and added 367 false traces, so the control remains unchanged.

[ROG34](docs/rog34-fragment-selector.md) trained on full routed wells and selected 146 fragment repairs. It scored 0.809041 (-0.000072) on the 60 and 0.806269 (-0.000018) on the other 55. It added five false traces locally. Only the partial probe with eight changed test wells was submitted. Entry 59755275 scored 0.7978 public, level with the control.

[ROG35](docs/rog35-joint-shortlist.md) retained five alternatives per event and tested compatible pairs. Its label-assisted replay reached 0.816165 on the 60 (+0.007052) and 0.812872 on the other 55 (+0.006585). These results measure headroom. ROG35 has no submission score.

Start with the [project handoff and submission status](docs/README.md). The [contest guide](docs/competition.md) covers the rules and official links. Setup and reproduction commands are in the [data guide](docs/data.md) and [experiment log](docs/experiments.md).

The [validation notebook](notebooks/01_curve_pq_benchmark.ipynb) retains benchmark versions 1–7, including both learned pruning policies for embedding predictions. The U-Net and skeleton decoder are adapted from the organizer’s Apache-2.0 baseline. [Public benchmark](https://www.kaggle.com/code/moranzavdi/rogii-curve-pq-validation-benchmark) · [Original model](https://www.kaggle.com/code/asimandia/rogii-baseline-unet-2gpu-local?scriptVersionId=371505682) · [License](LICENSE)
