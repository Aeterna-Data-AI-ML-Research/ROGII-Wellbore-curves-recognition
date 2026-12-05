# ConvNeXt v2 and Curve2Former crowded-window hybrid

The control is ConvNeXt v2 from Kaggle submission 59322094 (0.7771 public). The experiment compares adding a distinct Curve2Former fragment with using Curve2Former as a donor to fill a gap in an existing ConvNeXt trace. Both methods preserve the original ConvNeXt vertices and allow at most one change per 1,600-row core.

The rule uses predicted trace density, spatial agreement across both models, nearby parallel traces, ink and local contrast, vertical span, and continuity. Labels serve only to measure the paired outcome and to select thresholds during fitting.

## Paired evaluation

The replay covers 60 calibration wells and 2,175 scored windows. For each held-out well group, supervised routing thresholds and the Curve2Former presence threshold come from the other four folds. The per-window reconstruction agrees with official native scoring on every baseline replay well within 1e-8.

ConvNeXt replay Curve-PQ was **0.77394**. It averaged 2.784 matches, 1.690 misses, and 0.462 false traces per scored window, averaged by well.

| Rule | Hybrid Curve-PQ | Paired delta | 95% batch-stratified interval | Active windows | Affected wells | Windows with more false traces | Better / worse wells |
|---|---:|---:|---|---:|---:|---:|---:|
| paired | 0.77396 | +0.00002 | [-0.00007, +0.00012] | 6 | 3 | 2 | 1 / 2 |
| conservative | 0.77396 | +0.00002 | [-0.00007, +0.00012] | 6 | 3 | 2 | 1 / 2 |
| fixed | 0.77387 | -0.00007 | [-0.00082, +0.00061] | 46 | 11 | 24 | 5 / 5 |
| bridge | 0.77400 | +0.00006 | [+0.00002, +0.00011] | 19 | 8 | 0 | 7 / 1 |
| fixed_bridge | 0.77398 | +0.00004 | [+0.00000, +0.00008] | 11 | 4 | 0 | 4 / 0 |

The intervals use 10,000 bootstrap samples, resampling wells within batches. The distinct-trace experiment and the two-anchor experiment share the same calibration wells.

A label-informed diagnostic accepted only a beneficial distinct fragment with no increase in false traces in each window. This upper bound gained +0.00447 Curve-PQ across 160 windows on 21 wells. Of 712 scored proposals in predicted crowded windows, 447 added a false trace when tried individually. The upper bound uses annotations and cannot be used for routing.

Selected rule **bridge**. Paired changes in matches, misses, and false traces per window were +0.000273, -0.000273, and -0.000273. The final thresholds were fitted on all 60 wells after held-out scoring.

The deployment rule needs at least 4 Curve2Former traces in the window. The donor must align within 4 px on at least 80% of the samples on each flank of the gap, and at least 72% of the missing segment must have visible ink. The fill stays under the existing ConvNeXt identity.

Among the 19 held-out gap fills, 16 improved window Curve-PQ, 1 lowered it, and 2 tied. The fills recovered 1 previously missed match. The others chiefly changed geometric coverage. Selected spans ranged from 64 to 296 pixels.

## Test archive

The hybrid changed 161 of 1,000 wells across 445 windows and added 0 curve identities. The archive contains one CSV and all 1,000 nonempty rows in official sample order, including 60 leading-zero IDs. SHA-256 is d9de54a7311bf41ecf4cb5db9a0199a7fce2d521954eb6660c4cd729cc867b81.

The first CLI transfer stalled. The retry checked official history and used acknowledged chunks with the same archive and description. Kaggle registered one entry.

## Kaggle verification

Kaggle entry **59388180** is **COMPLETE**. Public Curve-PQ **0.7771**. [Official submissions](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/submissions)

The public delta against the 0.7771 ConvNeXt control is **+0.0000**.

## Runpod

Runpod confirmed **EXITED** on pod etbj87l8pbubq2. The RTX PRO 4500 Blackwell rate was $0.72/hour. Posted charges at the latest read were $0.219. The GPU charge estimated from provider lifecycle events is $0.341.
