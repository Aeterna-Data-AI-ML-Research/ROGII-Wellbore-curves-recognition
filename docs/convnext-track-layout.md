# Track layout and neighboring curves for consensus recovery

2026-12-05. Paired validation on `calib_60`, 60 wells and 2,175 scored windows. Kaggle entry **59390142** is the frozen **0.7783** public baseline and scores **0.780837** in the exact local replay.

The best recipe with zero false-trace increases in both comparisons was the track-layout ranker. It gained **+0.00009** in the exact replay across 2 improved wells. Its paired interval starts at zero. The strongest exploratory recipe gained **+0.00159** and added false traces in **44 windows**. **No policy passed the gate and no Kaggle submission was made.**

## Track layout and neighboring curves

The original pool pairs legacy and Curve2Former tracks one-to-one within each 1,600-row core. The optical control uses agreement, depth span, local ridge and color, overlap, and the prior whole-trace recovery score. The layout ranker adds distance to persistent printed rules, track width, lateral position, and ink and chroma density from the local TIFF scan. The neighbor ranker adds depth overlap, crowding, distance to the closest retained curves, and whether they bracket the candidate in the same track.

The scan-derived layout uses horizontal profiles sampled every eight rows. The archived ConvNeXt and legacy descriptions contain whole-trace horizontal medians and vertical extents, so lateral candidate and neighbor positions inside each core are approximate. This limits the test near crossings and wherever curves move laterally over depth.

The screened pass’s extra depth, agreement and novelty filters left hindsight recoveries in 67 windows, with **+0.00183** of oracle headroom from 295 retained proposals. The exploratory wide pool restored the original **+0.01399** annotation-informed ceiling in 431 windows from 12,978 proposals. It also tested whether the same legacy identity, and sometimes the same Curve2Former identity, recurred with strong agreement within two adjacent cores in either direction. The oracle measures available geometry with hindsight.

## Paired validation

Both references preserve every existing predicted curve and can add at most one consensus fragment per core. Paired scores reuse the official metric’s cached curve-to-annotation matches. All 28,032 stored candidate options across both Curve2Former settings retained identical scoring inputs after adding context. Each learned policy trains separate models for a safe recovery and for an extra false trace. Five outer well folds use the archived Curve2Former splits. Four nested well folds fit cutoffs. The cross-fitted reference uses a baseline recovery model trained without the outer wells and the matching held-out Curve2Former threshold. Strict cutoffs allow zero inner-fold windows with added false traces. The relaxed cutoffs show the precision trade-off and face the same promotion gate.

The gate requires at least +0.002 mean Curve-PQ, a strictly positive lower bound from 20,000 paired well bootstraps stratified by batch, at least five improved wells, fewer missed curves, and zero windows with added false traces on both references. These wells have been used in earlier development. The partition and split hashes were verified and the sealed cohorts stayed closed.

### Screened consensus pool

| Ranker | Exact Δ Curve-PQ [95% CI] | Exact Δ missed/window | Exact false increases | Exact wins / losses | Cross-fitted Δ Curve-PQ [95% CI] | Cross-fitted false increases |
|---|---:|---:|---:|---:|---:|---:|
| optical | +0.00004 [+0.00000, +0.00010] | -0.00046 | 0 | 2 / 0 | +0.00004 [+0.00000, +0.00010] | 0 |
| layout | +0.00009 [+0.00000, +0.00021] | -0.00105 | 0 | 2 / 0 | +0.00006 [+0.00000, +0.00015] | 0 |
| neighbor | +0.00000 [+0.00000, +0.00000] | +0.00000 | 0 | 0 / 0 | +0.00000 [+0.00000, +0.00000] | 0 |
| combined | +0.00006 [+0.00000, +0.00015] | -0.00079 | 1 | 2 / 0 | +0.00006 [+0.00000, +0.00015] | 0 |
| fixed | +0.00005 [+0.00000, +0.00013] | -0.00049 | 0 | 2 / 0 | +0.00005 [+0.00000, +0.00013] | 0 |
| optical (relaxed) | +0.00078 [-0.00033, +0.00221] | -0.00950 | 7 | 5 / 4 | +0.00097 [-0.00004, +0.00234] | 6 |
| layout (relaxed) | +0.00047 [+0.00003, +0.00114] | -0.00454 | 3 | 5 / 1 | +0.00046 [+0.00002, +0.00113] | 4 |
| neighbor (relaxed) | -0.00119 [-0.00541, +0.00163] | -0.00771 | 36 | 2 / 2 | -0.00109 [-0.00511, +0.00163] | 36 |
| combined (relaxed) | +0.00018 [+0.00001, +0.00038] | -0.00191 | 1 | 4 / 0 | +0.00018 [+0.00001, +0.00038] | 1 |

### Wide pool with adjacent-core continuity

| Ranker | Exact Δ Curve-PQ [95% CI] | Exact Δ missed/window | Exact false increases | Exact wins / losses | Cross-fitted Δ Curve-PQ [95% CI] | Cross-fitted false increases |
|---|---:|---:|---:|---:|---:|---:|
| optical | +0.00000 [+0.00000, +0.00000] | +0.00000 | 0 | 0 / 0 | +0.00000 [+0.00000, +0.00000] | 0 |
| layout | -0.00002 [-0.00005, +0.00000] | +0.00000 | 2 | 0 / 1 | +0.00000 [+0.00000, +0.00000] | 0 |
| neighbor | +0.00000 [+0.00000, +0.00000] | +0.00000 | 0 | 0 / 0 | +0.00000 [+0.00000, +0.00000] | 0 |
| combined | +0.00000 [+0.00000, +0.00000] | +0.00000 | 0 | 0 / 0 | +0.00000 [+0.00000, +0.00000] | 0 |
| continuity | +0.00000 [+0.00000, +0.00000] | +0.00000 | 0 | 0 / 0 | +0.00000 [+0.00000, +0.00000] | 0 |
| all context | -0.00002 [-0.00005, +0.00000] | +0.00000 | 3 | 0 / 2 | -0.00000 [-0.00000, +0.00000] | 1 |
| fixed | +0.00005 [+0.00000, +0.00013] | -0.00049 | 0 | 2 / 0 | +0.00005 [+0.00000, +0.00013] | 0 |
| optical (relaxed) | +0.00004 [-0.00004, +0.00016] | -0.00167 | 4 | 1 / 2 | +0.00006 [-0.00003, +0.00023] | 2 |
| layout (relaxed) | +0.00022 [-0.00009, +0.00060] | -0.01066 | 26 | 4 / 2 | +0.00015 [-0.00011, +0.00044] | 21 |
| neighbor (relaxed) | -0.00007 [-0.00032, +0.00016] | -0.00209 | 7 | 2 / 2 | +0.00024 [+0.00000, +0.00059] | 2 |
| combined (relaxed) | +0.00015 [-0.00001, +0.00034] | -0.00656 | 17 | 4 / 2 | +0.00041 [+0.00008, +0.00088] | 10 |
| continuity (relaxed) | +0.00065 [+0.00022, +0.00112] | -0.01280 | 11 | 11 / 1 | +0.00086 [-0.00044, +0.00260] | 20 |
| all context (relaxed) | +0.00159 [+0.00020, +0.00328] | -0.03222 | 44 | 9 / 5 | +0.00110 [+0.00006, +0.00271] | 44 |

### Candidate-level ranking

| Ranker | Screened pool held-out average precision | Wide pool held-out average precision |
|---|---:|---:|
| optical | 0.759 | 0.408 |
| layout | 0.699 | 0.517 |
| neighbor | 0.481 | 0.392 |
| combined | 0.562 | 0.494 |
| continuity | — | 0.521 |
| all context | — | 0.543 |

Wide-pool candidate labels had an 8.8% safe-hit rate across the 12,143 scoreable held-out options. Layout and adjacent-core continuity improved average precision over the optical control. Neighbor positions alone slightly reduced it. Combining all features gave the best average precision, but its strict cutoff on the exact policy added three false traces and recovered no missed ones. The large gap between ranking average precision and zero-false recovery is the bottleneck shown by this replay.

## Compute and artifacts

The replay ran on the Mac CPU using two scan workers and at most two OpenMP threads for ranking. No experiment ran on Runpod or on a GPU. A cloud pod was briefly started before the local-only instruction, then stopped before the replay launched. Runpod returned `EXITED`.

To rerun from the project’s `runs/convnext-track-layout` directory, use Python 3.11 with NumPy 2.2.6, SciPy 1.15.3, Pillow 13.0.0, pandas 2.2.3, scikit-learn 1.6.1, and joblib 1.6.0. The run includes the cached `calib_60` scorer inputs and extracted context.

```bash
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=2
python -B rank.py
python -B rank.py --broad-pool
python -B report.py
```

[Paired results, screened pool](../runs/convnext-track-layout/validation.json) · [Paired results, wide pool](../runs/convnext-track-layout/validation-broad.json) · [Experiment protocol](../runs/convnext-track-layout/protocol.json) · [Previous consensus diagnosis](convnext-consensus.md)
