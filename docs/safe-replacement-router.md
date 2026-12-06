# Auditing safe decoder replacements

Public baseline 0.7783, Kaggle entry 59390142. Its exact deployment replay scored 0.780837 on all 2,175 windows in calib_60. The previous +0.03004 result chose replacements with hindsight and required zero added false traces under both baseline references. [Previous combined replay](combined-decoder.md)

## Where the hindsight gain came from

The audit reproduced 459 improving windows across 21 wells. Together they recovered 1,582 net matches and removed 106 false traces. The crowded five gained +0.22107 on their cohort mean. The other 55 gained +0.01267 on their cohort mean. The contributions in the table are weighted to sum to the all-well gain.

| Reason the window improved | Windows | Contribution to all-60 gain |
| --- | ---: | ---: |
| More matches with the same false count | 275 | +0.02384 |
| More matches and fewer false traces | 65 | +0.00424 |
| Fewer false traces without more matches | 21 | +0.00112 |
| Geometry or other assignment effects | 98 | +0.00084 |

| Hindsight choice | Improving windows | Contribution to all-60 gain |
| --- | ---: | ---: |
| raw | 138 | +0.01514 |
| legacy | 98 | +0.00341 |
| count | 56 | +0.00320 |
| verified | 52 | +0.00268 |
| verified precision | 54 | +0.00264 |
| joint | 33 | +0.00189 |
| joint precision | 14 | +0.00099 |
| incumbent | 13 | +0.00008 |
| auto trace | 1 | +0.00001 |

The unfiltered queries accounted for the largest share of the available recoveries. In 108 improving windows, seven alternatives simultaneously had a positive gain and zero false increases. The overlap means the source contributions cannot be reproduced by adding the standalone policy gains. The winning labels and actual count changes are available only for this diagnosis.

## Three prediction-only routing strategies

The legacy router can replace a full window in any of the 2,175 cores. The query router considers the prior routed Curve2Former geometry and uses agreement with the legacy decoder and with adjacent cores. The joint router compares both and requires its predicted change in unmatched counts to agree with the safety classifier. Its count estimate uses predictions before scorer clipping. On abstention, each strategy uses the incumbent with the previously verified compatible crossing and gap edits.

Features come from scans, the frozen decoder outputs, trace continuity, and geometry agreement at shared depths. None uses labels, scorer-clipped counts or observed scores at decision time. During training, actual paired changes in score, matches and false traces supervise the model. Four inner well folds selected cutoffs, then the fifth outer fold evaluated them. The historical query router was fixed before this study. Earlier research used calib_60, so this is a conditional held-out check on a reused development cohort.

| Policy | Paired gain [95% CI], all 60 | False increases, all 60 | Paired gain [95% CI], other 55 | False increases, other 55 |
| --- | ---: | ---: | ---: | ---: |
| Incumbent with compatible crossing and gap edits | +0.00038 [+0.00003, +0.00098] | 0 | +0.00011 [+0.00002, +0.00022] | 0 |
| Hindsight selection with expanded legacy coverage | +0.04213 [+0.02434, +0.06258] | 0 | +0.02576 [+0.01564, +0.03721] | 0 |
| Legacy replacement | -0.00018 [-0.00158, +0.00092] | 1 | -0.00051 [-0.00176, +0.00018] | 1 |
| Legacy replacement, relaxed cutoff | +0.00123 [-0.00253, +0.00618] | 2 | +0.00103 [-0.00294, +0.00635] | 2 |
| Query replacement with agreement features | +0.00038 [+0.00003, +0.00098] | 0 | +0.00011 [+0.00002, +0.00022] | 0 |
| Query replacement, relaxed cutoff | +0.00038 [+0.00003, +0.00098] | 0 | +0.00011 [+0.00002, +0.00022] | 0 |
| Joint replacement with count and safety estimates | +0.00005 [-0.00144, +0.00124] | 1 | -0.00026 [-0.00163, +0.00077] | 1 |
| Joint replacement, relaxed cutoff | -0.00245 [-0.01195, +0.00420] | 3 | -0.00314 [-0.01312, +0.00397] | 3 |

The strict legacy and joint routers selected five and 15 replacements, respectively. Both accepted the same legacy replacement that added one false trace on well b1acfaaf at row 14,400. The query router selected zero replacements. Its entire gain came from keeping the crossing and gap edits. Query agreement improved held-out average precision for ranking safe gains from a weighted base rate of 0.4775 to 0.5841, but the scores did not support safe acceptance at the required gain.

The same-window scores use exact archived incumbent and replacement scorer results. The gate required at least +0.002 mean gain, a positive lower confidence bound, at least five improved wells, fewer missed curves, and zero windows with added false traces under both baseline references. No test predictions were read. The paired interval resamples wells within batch 20,000 times. The 55-well subgroup excludes the five historically identified crowded wells. The validation artifact records both the deployed and fold-held-out references, each selected action, and every fitted fold cutoff.

**No submission.** None of the three strict routing strategies met the paired gain and zero-added-false-trace requirements on both references. The public baseline remains 0.7783.

The audit and experiments ran on the Mac CPU. The local run directory, runs/safe-replacement-router, contains the full audit, scored outputs, out-of-fold predictions and verification artifacts.
