# ConvNeXt false-trace rejection and missed-curve recovery

The baseline is frozen ConvNeXt v2, Kaggle entry 59322094 with public Curve-PQ 0.7771. The recovery donor is the 0.7535 continuity-neighbor and optical gap-join entry 59253722. Both are replayed on the same immutable calibration wells. The test archive remains untouched until the paired gate passes.

The official scorer replay covered 60 wells and 2,175 eligible 1,600-row windows. All four components reproduced the native baseline scorer within 1e-8 on every well. The archived precision of the older decoder was verified against its calibration scores before rounding to submission coordinates.

The pruning candidate looks for short, unsupported tracks and overlapping duplicates. Recovery candidates are geometrically novel donor tracks with independent RGB evidence. Each model learns from the exact Curve-PQ effect of deleting or adding a single whole identity. It uses prediction agreement, profile geometry, trace length, local ink and color, and contrast against nearby scan pixels. The coverage guard retains at least one original identity and protects a lone long baseline trace at a depth.

Five outer folds evaluate held-out wells. Each outer fit chooses policies using four inner well-grouped folds. Batches are spread across folds. Threshold candidates include fixed rules, boosted score regression and classification, and logistic classification. The fixed policy uses the same model-independent thresholds in every fold. This cohort has been used for earlier research and provides a calibration estimate. The sealed cohorts stayed outside the experiment.

Before the replay, promotion required a paired mean gain of at least 0.002, a batch-stratified 95% interval with lower bound above zero, at least five improved wells, and zero empty-well regressions. Intervals use 20,000 stratified well bootstrap draws.

## Paired results

| Policy | Curve-PQ | Δ Curve-PQ | 95% interval | Δ matches/window | Δ missed/window | Δ false/window | Improved / declined wells | Deleted / added traces | Gate |
|---|---:|---:|---|---:|---:|---:|---:|---:|---|
| Frozen baseline | 0.77394 | | | 2.7838 actual | 1.6900 actual | 0.4623 actual | | | |
| prune | 0.77373 | -0.00021 | [-0.00049, +0.00000] | -0.00336 | +0.00336 | -0.00093 | 0 / 2 | 4 / 0 | fail |
| recover | 0.77911 | +0.00516 | [+0.00154, +0.00919] | +0.10711 | -0.10711 | +0.01938 | 9 / 5 | 0 / 43 | pass |
| joint | 0.77889 | +0.00495 | [+0.00130, +0.00902] | +0.10311 | -0.10311 | +0.01727 | 8 / 8 | 6 / 43 | pass |
| fixed | 0.77096 | -0.00298 | [-0.01015, +0.00296] | +0.00726 | -0.00726 | +0.03501 | 2 / 7 | 3 / 15 | fail |

**recover passed the paired gate.** The deployment recipe is fitted across all 60 wells after completing the outer evaluation. [Frozen configuration](../runs/convnext-edit-study/deployment.json)

The recovery mean was +0.00417 after dropping its largest-gain well. Its 98.75% bootstrap interval, a sensitivity check for the four compared policies, was [+0.00076, +0.01036].

The held-out recovery mean improved in 8 of 11 batches. It declined in b06. [Batch results](../runs/convnext-edit-study/by-batch.json)

## Score headroom with labels

Choosing at most one optimal whole-well edit with the benefit of labels raised mean Curve-PQ by +0.00955 for pruning and +0.01252 for donor recovery. The pruning oracle helped 27 wells. The donor oracle helped 22. This measures trace availability and does not estimate deployed performance.

## Submission archive

The archive contains 1000 verified rows in sample order. It changed 311 wells, dropped 0 traces, and added 909 traces. The archive SHA-256 is 06a0bff9137fb06db7ec0b96a544503beb179c628e7d7b766483f8361d380d4e.

Kaggle entry **59390142** has status **COMPLETE** and public Curve-PQ **0.7783**. [Official submissions](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/submissions)

The public gain was **+0.0012** over ConvNeXt. The team ranked **89** at the leaderboard read, 0.1234 below fifth place at 0.9017. [Public leaderboard](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/leaderboard)

## Compute

Runpod reported **EXITED** for etbj87l8pbubq2. Estimated GPU rental for this experiment was $0.109.

[Per-well paired results](../runs/convnext-edit-study/validation.json) · [Promotion protocol](../runs/convnext-edit-study/protocol.json)
