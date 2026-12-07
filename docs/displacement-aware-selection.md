# Replacing displaced incumbents and filtering unmatched Query additions

The Mac replay used the physical output of Kaggle entry `59453002` (0.7805 public). The paired baseline scored 0.782839 on calib_60 and 0.803427 on the other 55. All 60 wells and 2,175 scoring windows entered the paired analysis. All nine protected matches and the earlier recovered curve stayed matched.

## Fit and replacement geometry

The route reused 4,274 raw Curve2Former paths from 380 label-free windows and admitted 4,640 path-to-owner replacement candidates. The three-class addition model estimated separate probabilities for a novel match, competition for an existing match, and an unsupported path. The replacement model required a gain with the same annotation still assigned to a new path when its owner was already matched.

The replacement keeps the incumbent ID and preserves its parts outside the edited core. The rule clips a part crossing either boundary and keeps an explicit break. An intersecting original part that also touches a protected core is ineligible. Replacements were limited to one per incumbent per well. The official replay measures adjacent-window effects from the edit and from resampling.

The original training split contributed 534 fit additions (201 novel, 175 competing, 158 unsupported) and 530 fit replacement candidates (106 safe). Threshold selection used 33 separate original training wells. Training reused cached pair matrices and used the scorable owners in those matrices for replacement labels. Production routing sees every incumbent in the core. The cutoffs were frozen before scoring calib_60.

| Policy | Novelty minimum | Unsupported maximum | Replacement minimum | Training replacements | Training added false |
| --- | ---: | ---: | ---: | ---: | ---: |
| Addition filter only | 0.95 | 0.12 | 1.01 | 0 | 0 |
| Replacement only | 1.01 | 0.12 | 0.55 | 18 | 0 |
| Joint precision | 0.95 | 0.12 | 1.01 | 0 | 0 |
| Joint gain | 0.60 | 1.01 | 0.55 | 11 | 3 |
| Joint gain with unsupported-path filter | 0.70 | 0.22 | 0.55 | 13 | 1 |

## Paired Mac validation

| Policy | Cohort | Curve-PQ | Gain [95% CI] | Net matches | Added false | New unmatched | Replacements |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Addition filter only | calib_60 | 0.783144 | +0.000304 [+0.000062, +0.000610] | +19 | 5 | 4 | 0 |
| Addition filter only | other_55 | 0.803647 | +0.000220 [+0.000000, +0.000506] | +14 | 4 | 3 | 0 |
| Addition filter only | crowded_5 | 0.557606 | +0.001231 [+0.000232, +0.002229] | +5 | 1 | 1 | 0 |
| Replacement only | calib_60 | 0.783632 | +0.000793 [+0.000294, +0.001377] | +9 | 4 | 12 | 115 |
| Replacement only | other_55 | 0.804097 | +0.000670 [+0.000142, +0.001282] | +8 | 4 | 11 | 81 |
| Replacement only | crowded_5 | 0.558513 | +0.002138 [+0.001486, +0.002790] | +1 | 0 | 1 | 34 |
| Joint precision | calib_60 | 0.783144 | +0.000304 [+0.000062, +0.000610] | +19 | 5 | 4 | 0 |
| Joint precision | other_55 | 0.803647 | +0.000220 [+0.000000, +0.000506] | +14 | 4 | 3 | 0 |
| Joint precision | crowded_5 | 0.557606 | +0.001231 [+0.000232, +0.002229] | +5 | 1 | 1 | 0 |
| Joint gain | calib_60 | 0.787318 | +0.004479 [+0.001232, +0.008052] | +399 | 161 | 126 | 59 |
| Joint gain | other_55 | 0.804515 | +0.001088 [-0.000862, +0.003404] | +197 | 141 | 113 | 46 |
| Joint gain | crowded_5 | 0.598158 | +0.041783 [+0.040278, +0.043288] | +202 | 20 | 13 | 13 |
| Joint gain with unsupported-path filter | calib_60 | 0.787373 | +0.004534 [+0.001533, +0.007789] | +321 | 95 | 77 | 82 |
| Joint gain with unsupported-path filter | other_55 | 0.804713 | +0.001286 [-0.000432, +0.003158] | +130 | 79 | 69 | 65 |
| Joint gain with unsupported-path filter | crowded_5 | 0.596628 | +0.040253 [+0.039282, +0.041223] | +191 | 16 | 8 | 17 |

Intervals use 20,000 batch-stratified paired well bootstrap draws.
The previous broad addition policy gained +0.005351 on calib_60 with 167 added false traces.

| Policy | Changed windows outside edits | Their contribution to calib_60 gain |
| --- | ---: | ---: |
| Addition filter only | 0 | +0.00e+00 |
| Replacement only | 72 | +3.34e-08 |
| Joint precision | 0 | +0.00e+00 |
| Joint gain | 17 | -3.79e-08 |
| Joint gain with unsupported-path filter | 29 | -4.32e-08 |

## Replay of the previously observed false traces

The previous policy had 129 unmatched additions in 123 audited windows. It displaced 38 incumbent assignments and restored 0, a net displacement of 38. The counts below track raw Query IDs and physical replacement owners. Paired false counts above measure the resulting assignments.

| Policy | Prior unmatched Query paths omitted | Displacing paths omitted | Exact displaced-owner replacements |
| --- | ---: | ---: | ---: |
| Addition filter only | 125 | 37 | 0 |
| Replacement only | 125 | 27 | 9 |
| Joint precision | 125 | 37 | 0 |
| Joint gain | 40 | 10 | 1 |
| Joint gain with unsupported-path filter | 71 | 15 | 2 |

The combined filter reduced added false traces from 167 to 95 relative to the prior broad addition policy. Its paired gain fell from +0.005351 to +0.004534. The replacement-only policy reproduced 9 of the 38 displaced-owner pairs and lost 18 unprotected window matches.

## Submission decision

No policy reached +0.005 with zero added false traces. No Kaggle upload was attempted.

Artifacts are in `runs/displacement-aware-selection/`. Reproduce with `train_displacement.py`, `replay_displacement.py`, `audit_displacements.py`, and `report_displacement.py /tmp/displacement-aware-selection.md` in the project Python environment.
