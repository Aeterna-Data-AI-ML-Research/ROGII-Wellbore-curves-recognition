# Assignment conflicts and automatic joint tracing

The comparison used the physical calibration replay of Kaggle entry `59453002`. The reference scored 0.782839203 across 60 wells and 2,175 scoring windows. Every changed complete well was parsed and independently scored with the official competition metric.

## Assignment audit

The 51 missed annotations came from 16 randomly audited windows in 16 wells. All 51 belonged to connected assignment components with fewer matchable predictions than annotated identities. Maximizing the number of matches in the existing eligibility graph recovered 0 additional matches. 28 misses had only one eligible submitted prediction. The forced-assignment counterfactual keeps the eligible prediction with the highest attainable total pair credit while requiring the missed annotation to be matched.

| Relation to the competing annotation | All 51 | Other 55 cohort |
| --- | ---: | ---: |
| Crossing or order change | 34 | 19 |
| Coincident over most shared depth | 12 | 6 |
| Close parallel curves | 5 | 2 |

Forcing the missed assignment cost a median 0.0732 of total pair credit per window. The categories use median x positions in shared eight-pixel depth bins. Coincident curves stay within 4 px for at least 70% of their shared depth. Order changes require lateral separation in both orders. The per-case audit preserves the competing IDs and F scores.

## Automatic anchors and paired validation

The native anchor detector fitted 161,525 points in 44 original training wells. 22 different training wells set the operating point. On those confirmation points AP was 0.838, precision 86.6%, and recall 62.5%. Fit and thresholds were frozen before paired scoring.

A full-depth, label-free screen routed 380 cores based on visible anchor evidence and the submitted geometry. 176 reused pinned Curve2Former proposals and 204 were generated on the Mac. The screen covered 10 of the 51 audited conflicts. Audit cases did not select the validation windows.

Automatic anchors were proposed every 80 rows. The joint policies assigned each observed anchor to one active guide, with skipped anchors for occlusions. The path solver uses appearance, tangent continuity, pen lifts, and a penalty for following neighboring paths away from crossings. Curve2Former and optical tracklets provide independent guide hypotheses. Incumbent overlap and inter-candidate overlap veto duplicate additions.

| Policy | Cohort | Control | Candidate | Paired gain [95% CI] | Net matches | Added false traces |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Independent anchor association | calib_60 | 0.782839 | 0.782557 | -0.000282 [-0.000613, -0.000016] | +4 | 16 |
| Independent anchor association | other_55 | 0.803427 | 0.803106 | -0.000321 [-0.000699, -0.000024] | +2 | 15 |
| Joint tracing, precision | calib_60 | 0.782839 | 0.782683 | -0.000157 [-0.000411, +0.000012] | +4 | 14 |
| Joint tracing, precision | other_55 | 0.803427 | 0.803243 | -0.000184 [-0.000464, +0.000000] | +2 | 13 |
| Joint tracing, broader coverage | calib_60 | 0.782839 | 0.782022 | -0.000817 [-0.002235, +0.000065] | +15 | 27 |
| Joint tracing, broader coverage | other_55 | 0.803427 | 0.802410 | -0.001017 [-0.002531, -0.000092] | +7 | 25 |

| Policy | Added curves | Audited conflicts recovered | Audited conflicts recovered, other 55 |
| --- | ---: | ---: | ---: |
| Independent anchor association | 28 | 0 | 0 |
| Joint tracing, precision | 25 | 0 | 0 |
| Joint tracing, broader coverage | 56 | 0 | 0 |

Within the blind route, raw Curve2Former supplied eligible curves for 9 of 10 audited conflicts. Adding raw queries with annotation-informed selection and zero added false traces gained +0.017042 on calib_60 and +0.008675 on the other 55. This diagnostic uses scoring labels to choose curves.

## Replay on all 51 audited conflicts

The frozen tracer was also run on all 16 conflict windows. This second replay selected windows because their conflicts were known. Raw Query curves had eligible matches for 45 of 51 conflicts, and hindsight recovered 45 of them.

| Policy | Conflicts recovered | Added false traces | Other 55 conflicts recovered |
| --- | ---: | ---: | ---: |
| Independent anchor association | 0 | 0 | 0 |
| Joint tracing, precision | 0 | 0 | 0 |
| Joint tracing, broader coverage | 0 | 0 | 0 |

Of the 45 misses with an eligible raw query, 4 retained an eligible guide after depth and overlap screening. 0 passed the precision anchor requirements and 1 passed the broader anchor requirements. Guide selection discarded most of the useful query geometry before path tracing.

The label-assisted choice of the best tested policy per window, limited to zero added false traces and no additional misses, improves the local score by +0.000324 on calib_60 and +0.000207 on the other 55. It measures the available gain in the tested outputs.

The official scorer confirmed the nine protected matches and the earlier recovered curve. False increases were counted within each scoring window before aggregating across wells.

## Submission gate

No policy met the +0.005 and zero-added-false-traces gate. No Kaggle upload was attempted.

The conflict cases, query receipts, frozen detector and per-well scores are in `runs/joint-anchor-tracing/`.
