# Joint selection on the wider raw Curve2Former pool

The Mac replay used the physical control of Kaggle entry `59453002` (0.7805 public). The control scored 0.782839 on calib_60 and 0.803427 on the other 55 wells. All 60 complete wells and 2,175 scoring windows were compared with the official metric. All nine protected matches and the earlier recovered curve survived.

## Candidate pool and selection

The original label-free router nominated 380 windows. Of 4274 cached raw Query paths, 4274 could be clipped into the core. The crossing-screen experiment admitted 2115 distinct guide instances on this same route. The wider pool also offered 39 candidate replacements for existing curves fully contained in the scoring core. The raw proposal cache used score and visibility cutoffs of 0.5. Its coordinates were clipped to the core and otherwise retained.

A one-edit policy and a beam search with up to four edits used the same feature model. The beam prevented selecting a raw path twice, competing replacements for one owner, and near-identical raw paths together. Partial overlap reduced a pair's estimated gain. An exact full-well replay verified that edits stayed within the scheduled cores.

The fit used 544 actions from 33 original training wells, including 179 competing negatives and 122 unsupported negatives. An independent 33-well subset of the original training split contributed 290 actions to select thresholds. The incumbent for threshold selection used image-supported donor occupancy as a proxy for the registered entry. Calibration scores did not set the policies. The fit resumed after a missing cache-directory error, reusing 53 verified training records under the same input and code fingerprints and recomputing the 13 missing wells.

| Frozen policy | Cutoff | Maximum edits | Training holdout edits | Holdout added false |
| --- | ---: | ---: | ---: | ---: |
| One edit, training precision cutoff | 0.775 | 1 | 16 | 0 |
| Joint selection, same cutoff | 0.775 | 4 | 33 | 1 |
| Joint selection, training precision cutoff | 0.850 | 4 | 24 | 0 |
| Joint selection, training gain cutoff | 0.600 | 4 | 39 | 2 |

## Paired validation

| Policy | Cohort | Curve-PQ | Gain [95% CI] | Net matches | Added false | New unmatched | Multi-edit windows |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| One edit, training precision cutoff | calib_60 | 0.785229 | +0.002390 [+0.000986, +0.004001] | +143 | 20 | 18 | 0 |
| One edit, training precision cutoff | other_55 | 0.804242 | +0.000815 [+0.000108, +0.001676] | +61 | 20 | 18 | 0 |
| One edit, training precision cutoff | crowded_5 | 0.576089 | +0.019714 [+0.016151, +0.023277] | +82 | 0 | 0 | 0 |
| Joint selection, same cutoff | calib_60 | 0.786596 | +0.003757 [+0.001511, +0.006260] | +276 | 60 | 44 | 100 |
| Joint selection, same cutoff | other_55 | 0.804771 | +0.001344 [+0.000082, +0.002898] | +127 | 45 | 32 | 51 |
| Joint selection, same cutoff | crowded_5 | 0.586667 | +0.030292 [+0.026021, +0.034564] | +149 | 15 | 12 | 49 |
| Joint selection, training precision cutoff | calib_60 | 0.784304 | +0.001465 [+0.000495, +0.002637] | +104 | 16 | 12 | 30 |
| Joint selection, training precision cutoff | other_55 | 0.804246 | +0.000820 [+0.000015, +0.001792] | +63 | 13 | 9 | 21 |
| Joint selection, training precision cutoff | crowded_5 | 0.564938 | +0.008563 [+0.005371, +0.011754] | +41 | 3 | 3 | 9 |
| Joint selection, training gain cutoff | calib_60 | 0.788190 | +0.005351 [+0.001936, +0.009166] | +453 | 167 | 129 | 194 |
| Joint selection, training gain cutoff | other_55 | 0.805326 | +0.001899 [-0.000307, +0.004542] | +238 | 145 | 113 | 121 |
| Joint selection, training gain cutoff | crowded_5 | 0.599693 | +0.043318 [+0.041958, +0.044678] | +215 | 22 | 16 | 73 |

All four frozen policies emitted additions only. They selected none of the proposed replacements.
The broad joint policy left 129 added traces unmatched and displaced 38 incumbent trace assignments. Both effects count toward its false-trace increase.

At the shared cutoff, the joint policy changed the all-60 gain by +0.001367 relative to the one-edit policy and changed the number of added false traces by +40. Intervals use 20,000 paired bootstrap draws stratified by batch.

The earlier label-assisted raw Query study on this route found gains of +0.017042 on calib_60 and +0.008675 on the other 55. Those retrospective choices use annotations.

## Submission decision

No policy achieved at least +0.005 with zero added false traces. No upload was attempted.

The frozen policies and per-well replays are in `runs/wide-query-selection/`. Run `python replay_wide.py` and then `python report_wide.py /tmp/wide-query-selection.md` from that directory with the project Python environment and the pinned input caches.
