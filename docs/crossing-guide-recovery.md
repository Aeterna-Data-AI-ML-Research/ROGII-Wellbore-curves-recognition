# Distinct raw Curve2Former guides at crossings

The Mac replay used Kaggle entry `59453002` as the physical control on all 60 calibration wells and 2,175 scoring windows. The control scored 0.782839203 on calib_60 and 0.803426867 on the other 55.

## Guide-screen change

The screen compares lateral positions along shared depth. It keeps a raw Query path when separate branches have ink support around the crossing or when a path separates from a shared incumbent segment. A path can survive the old whole-window overlap veto. The final check removes candidates that are covered almost entirely by one incumbent with little distinctive depth. A two-path split can replace a merged incumbent only when the entire replaced curve lies inside that core. Candidate shapes keep their raw integer coordinates after clipping to the core.

The fit used 202 proposed actions from 20 original training wells contributing examples. An independent set of 25 original training wells contributed 111 threshold examples. Training used native ConvNeXt geometry and a second version with independent legacy donor occupancy. Confirmation used the version with donor occupancy. These are training proxies for the submitted incumbent. The risk and gain models and their operating points were frozen before paired calibration scoring.

The precision operating point (0.875) accepted 8 confirmation actions, with 0 new unmatched curves. The gain operating point (0.875) accepted 8, with 0 new unmatched curves.

## Paired Mac replay

The same 380 full-depth windows from the label-free joint-tracing screen were replayed with the pinned Query proposals. The official parser and full-well scorer independently checked predictions. Added spurious traces were counted per window. The gate also checked individual new curves in the scoring zone. All nine protected matches and the earlier recovered curve stayed matched.

| Policy | Cohort | Candidate Curve-PQ | Gain [95% CI] | Net matches | Added false traces | New unmatched curves |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Crossing geometry alone | calib_60 | 0.780485 | -0.002354 [-0.005310, +0.000146] | +121 | 174 | 146 |
| Crossing geometry alone | other_55 | 0.800112 | -0.003315 [-0.006249, -0.000781] | +75 | 144 | 130 |
| Crossing geometry alone | crowded_5 | 0.564588 | +0.008214 [+0.005721, +0.010706] | +46 | 30 | 16 |
| Trained precision | calib_60 | 0.784349 | +0.001510 [+0.000533, +0.002636] | +89 | 4 | 3 |
| Trained precision | other_55 | 0.804148 | +0.000722 [+0.000037, +0.001606] | +41 | 3 | 2 |
| Trained precision | crowded_5 | 0.566556 | +0.010181 [+0.007616, +0.012747] | +48 | 1 | 1 |
| Trained gain | calib_60 | 0.784349 | +0.001510 [+0.000533, +0.002636] | +89 | 4 | 3 |
| Trained gain | other_55 | 0.804148 | +0.000722 [+0.000037, +0.001606] | +41 | 3 | 2 |
| Trained gain | crowded_5 | 0.566556 | +0.010181 [+0.007616, +0.012747] | +48 | 1 | 1 |

Both training objectives selected the same cutoff and made identical edits.

The trained selector recovered 89 new matches and preserved all existing matches. It added 4 false traces across 4 windows.

### False-trace attribution

The audit reconstructed the official assignment for each false increase. Three queries were eligible only for an already matched annotation. One of those queries took the match and made its incumbent trace spurious. The fourth query had no eligible match.

| Well | Core start | Best pair F | Assignment outcome |
| --- | ---: | ---: | --- |
| `3cb9e4b0` | 43200 | 0.577 | Unmatched query near an incumbent |
| `4e611938` | 44800 | 0.678 | Displaced the incumbent |
| `4e611938` | 86400 | 0.000 | Unmatched query with no eligible annotation |
| `9b151143` | 44800 | 0.799 | Unmatched query near an incumbent |

## Replay of the 51 previously audited misses

Of 45 misses with an eligible raw Query, 26 retained an eligible guide after crossing screening, up from 4. The diagnostic covers all 16 conflict windows selected with knowledge of the misses. The blind paired results use the fixed route above.

| Policy | Conflicts recovered | Added false traces |
| --- | ---: | ---: |
| Crossing geometry alone | 5 | 7 |
| Trained precision | 5 | 0 |
| Trained gain | 5 | 0 |

Selecting at most one admitted action per window with labels, zero added false traces and all incumbent matches retained yielded +0.004803 on calib_60 and +0.003949 on the other 55. 193 of 315 scoring windows with admitted candidates had a safe gain. The earlier unrestricted raw-Query oracle on the same routed windows gained +0.017042 and +0.008675. This comparison shows how much headroom remains outside the current crossing screen and single-action limit.

## Submission gate

No policy met the +0.005 gate with zero added false traces. No Kaggle upload was attempted.

## Reproduce the paired replay

From `runs/crossing-guide-recovery/`, use the project Python environment and the frozen `frozen-model.json`, `crossing-action-model.joblib` and `frozen-policy.json`. The physical control lives in `../missed-ink-recovery/control/`. The routed windows and frozen Query caches live under `../joint-anchor-tracing/`.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python crossing_replay.py
python stress.py
python oracle.py
python report.py /tmp/rogii-crossing-guide-replay.md
```

The paired decisions and cohort results are in `validation.json`. The diagnostic artifacts are `crossing-stress.json`, `retained-guide-oracle.json` and `false-trace-diagnostic.json`. Training data provenance and the training-only operating points are recorded in `training-manifest.json`, `training-query-receipt.json` and `frozen-model.json`.
