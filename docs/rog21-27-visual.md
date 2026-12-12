# ROG21–27 • Visual curve tracking on ConvNeXt fields

**Keep 59474961.** ROG21 was the strongest of the new visual decoders at 0.694346. It gained 211 assignments, lost 2,394 and added 441 false traces. Further reducing the number of predictions would miss the main problem. A usable track has to preserve the same identity over its whole length.

All candidates ran locally on the Mac. The reference is routed entry 59474961, which scored 0.7978 on the public leaderboard. Its local mean Curve-PQ is 0.809113 on 60 wells and 0.806287 on the other 55. The second group excludes five previously studied crowded wells and overlaps the first. Neither group is a fresh holdout.

We scored 2,175 windows of 1,600 rows, averaged within each well and then equally across wells. Intervals use 5,000 paired well resamples stratified by batch. The match counts track assigned annotation IDs in each window. Added false traces sum positive increases in unmatched predictions per window, so a decrease elsewhere cannot erase one. The gate requires at least +0.005 on all 60 with zero added false traces. All nine protected assignments and the recovered curve at 803c8cd5, row 59,200, were retained. No sealed cohorts were used.

Training used one chip per well from 110 backbone-training wells, disjoint from the calibration wells. The split is 88 wells for fitting and 22 for setting thresholds. These are small downstream tests of frozen backbone features. The thresholds and models were fixed before the paired comparison. Repeated use of the calibration set makes the intervals descriptive.

## What changed

The [Phase 1C experiment](phase1c-report.md) already used offset voting, synthetic curve copy-paste and faint-ink attenuation. Phase 3A tested native chromatic features and jitter. [Curve2Former](phase4a0-preflight-report.md) tested dedicated queries with row distributions and visibility. [ROG15–20](rog15-20-curvelets.md) tested learned edges and joint selection. The new comparison focuses on depth-varying queries, overlap handling and the source of their starting positions.

ROG21 takes up to 32 raw ConvNeXt graph tracks before section filtering. At every fourth row it predicts a lateral distribution over 17 native columns, visibility and path quality. Four dilated depth convolutions update each track, and a soft penalty discourages adjacent predictions from coinciding. The decoder estimates position within two bins of the peak and rounds only for output. It sees full-width summary features and a 1,600-row context. Each query can move only eight pixels either way. That bound and the initial graph limit recovery. Adjacent windows use one-to-one endpoint matching with explicit gaps.

Training uses one-to-one assignment within each annotated chip. Masks exclude unannotated rows and columns and a backward test checked zero gradients on masked outputs. The supervised models used 12 epochs with the same seed and optimizer. Every arm keeps the full incumbent on 13 wells containing locked windows because row resampling could otherwise alter protected coordinates. That leaves 47 decoded wells with 1,349 scored windows. All wells were checked against the official full-well calculation within 1e-8 on all four outputs.

| ID | Single change |
| --- | --- |
| ROG21 | Depth-varying slots with ConvNeXt votes, geometry and context. |
| ROG22 | Add native RGB and max-minus-min chroma through a stride-one branch. |
| ROG23 | Sample from six RGB permutations during ROG22 training. |
| ROG24 | Predict two or more curves within three pixels of the query and reduce repulsion there. |
| ROG25 | Fuse rasterized Curve2Former proposal evidence into ROG22 before position decoding. This uses cached curves as a spatial prior, without access to raw query logits. |
| ROG26 | Update only ROG22's visual filters on unlabeled test agreement for one pass. |
| ROG27 | Use Curve2Former anchors in place of the raw graph in ROG22. The fit chips use cached proposal sets and the calibration wells use archived decoded curves, so the anchor pools can differ. |

## All 60 calibration wells

| ID | Curve-PQ | Paired gain | 95% interval | Matches gained | Lost | Added false | Wells up / down |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ROG21 | 0.694346 | -0.114768 | [-0.154307, -0.075670] | 211 | 2394 | 441 | 5 / 40 |
| ROG22 | 0.679979 | -0.129134 | [-0.169142, -0.089642] | 228 | 2391 | 671 | 5 / 40 |
| ROG23 | 0.674624 | -0.134490 | [-0.176225, -0.093153] | 211 | 2429 | 472 | 5 / 40 |
| ROG24 | 0.689311 | -0.119802 | [-0.158827, -0.081100] | 219 | 2397 | 513 | 5 / 40 |
| ROG25 | 0.657348 | -0.151765 | [-0.199477, -0.104353] | 178 | 2543 | 366 | 6 / 39 |
| ROG26 | 0.536397 | -0.272716 | [-0.350540, -0.194917] | 171 | 2948 | 446 | 4 / 41 |
| ROG27 | 0.657647 | -0.151466 | [-0.200693, -0.106025] | 121 | 927 | 632 | 4 / 41 |

## Other 55 wells

| ID | Curve-PQ | Paired gain | 95% interval | Matches gained | Lost | Added false | Wells up / down |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ROG21 | 0.704838 | -0.101449 | [-0.139876, -0.064688] | 196 | 1037 | 364 | 5 / 36 |
| ROG22 | 0.689272 | -0.117015 | [-0.156552, -0.079868] | 210 | 1046 | 552 | 5 / 36 |
| ROG23 | 0.683239 | -0.123048 | [-0.165363, -0.083567] | 196 | 1079 | 391 | 5 / 36 |
| ROG24 | 0.699248 | -0.107039 | [-0.145323, -0.070645] | 205 | 1049 | 421 | 5 / 36 |
| ROG25 | 0.664476 | -0.141812 | [-0.190383, -0.093755] | 163 | 1182 | 291 | 6 / 35 |
| ROG26 | 0.535139 | -0.271148 | [-0.353620, -0.191294] | 159 | 1509 | 369 | 4 / 37 |
| ROG27 | 0.642380 | -0.163907 | [-0.215989, -0.114918] | 110 | 893 | 610 | 4 / 37 |

## Which signals helped

| Model | Parent | Difference | 95% interval | Improved / worse |
| --- | --- | ---: | ---: | ---: |
| ROG22 | ROG21 | -0.014367 | [-0.019849, -0.009357] | 8 / 37 |
| ROG23 | ROG22 | -0.005355 | [-0.015186, +0.002345] | 29 / 16 |
| ROG24 | ROG22 | +0.009333 | [+0.006161, +0.012730] | 39 / 6 |
| ROG25 | ROG22 | -0.022631 | [-0.045846, -0.004506] | 20 / 25 |
| ROG26 | ROG22 | -0.143582 | [-0.201796, -0.089139] | 4 / 41 |
| ROG27 | ROG22 | -0.022332 | [-0.085416, +0.040110] | 25 / 20 |

ROG24 improved on ROG22 in 39 wells and worsened six. Its multiplicity prediction achieved average precision 0.5758 at 6.58% prevalence and AUROC 0.8782 on the 22 threshold chips. This is useful evidence for detecting conflicts. ROG24 still fell short of ROG21. Model comparisons include the effect of choosing each arm's own cutoffs.

On those chips, 12,564 labeled curve-row samples had another annotated curve within six pixels. Some ConvNeXt anchor was within eight pixels in 11,286 cases (89.8%). Requiring a single consistent one-to-one assignment over the window reduced coverage to 5,465 (43.5%). Curve2Former improved the latter to 10,303 (82.0%). These are label-assisted coverage diagnostics, not forecasts of Curve-PQ. Better anchor reach did not translate to a better final score. ROG27 lost fewer matches than ROG22, but it also recovered fewer new assignments and left one previously matched well with zero matches.

## Threshold and adaptation checks

| ID | 22-chip PQ | Path / visibility cutoffs | PQ on 47 decoded wells | New zero-match wells |
| --- | ---: | ---: | ---: | ---: |
| ROG21 | 0.675575 | 0.7 / 0.3 | 0.657561 | 0 |
| ROG22 | 0.656596 | 0.55 / 0.3 | 0.639221 | 0 |
| ROG23 | 0.666300 | 0.7 / 0.3 | 0.632384 | 0 |
| ROG24 | 0.673450 | 0.7 / 0.3 | 0.651135 | 0 |
| ROG25 | 0.641306 | 0.85 / 0.3 | 0.610330 | 0 |
| ROG26 | 0.506092 | 0.55 / 0.3 | 0.455925 | 8 |
| ROG27 | 0.529467 | 0.55 / 0.3 | 0.610712 | 1 |

The 47-well control averaged 0.804073. Without the learned head, resampled ConvNeXt and Curve2Former anchors averaged 0.550277 and 0.661139 respectively on all 60 with the same bypass. All seven tuned visibility thresholds landed at the bottom of the tested grid. ROG25 also reached the top of the path grid. These boundary hits limit conclusions about the best possible thresholds.

ROG26 verified both archived prediction hashes and all 1,000 test IDs in sample order. It required at least 93% agreement within three pixels in each direction and kept at most one unique segment per scan. Only isolated rows with a discrepancy of at most one pixel contributed. This left 253,353 rows from 735 wells. The adaptation data therefore omit the difficult crowded cases. Eight wells lost all matches after adaptation. The experiment does not separate this sampling bias from changes to the visual filter scale. Discard the adapted weights for deployment.

## Files

Local scripts under `runs/rog21/` build features, train, score and verify the results via `features.py`, `train.py`, `score_slots.py`, `collect.py` and `diagnose.py`. ROG26 preparation uses `consensus.py` and `pixels.py` in its own directory. ROG27 uses `queries.py` and `experiment.py`. The files `reach.json`, `checks.json` and `cases.json` contain the row coverage audit, paired contrasts and three selected examples. The examples illustrate failure modes and do not estimate their frequency.

## Reproduction records

Split SHA-256 is `54faca5ec6ccbcd9f3f7188c21988596c764846445122dd805c4eefc696115d8`. The training manifest is `fc60b3652835cd0af1c14bace1846b9e2e133f1c783e70bae6486d77b50f80e4`. The official metric is `c60d1762e5a47b9041f31507e13c16a0c30b7d47fa5b03d495b885ba7135bd1c`.

| Experiment | Weights SHA-256 | Results SHA-256 |
| --- | --- | --- |
| ROG21 | `c23d3326726c4277b262d31c18ca08abb3f5f4ac6b7370782504712aa16331f7` | `fbe698319c5a96de6522fbdea662c84950a8bde80529a6555134ac395c385205` |
| ROG22 | `0a2b514275e4c28e540b64c7fc5d07440cba70073758281307e804e6c1d457e6` | `22537f6f674c888510f6c427519f1234a333ae92ecdece53fc3676e57eae9295` |
| ROG23 | `f3e6462b420fff6990384f34ec3b299f884b22459a8f224b8312a64f33b85818` | `e23aacd303b00a60962e35d755e322b685b2b4478c0a4f20f73ec8c48f744f2d` |
| ROG24 | `e165342f872c77a10a832dbc9f953a67dfadde45dd160fd5081efd70a0a2ac87` | `dbe8f4e34aa7437bfbbef2e5d01233561555134cf90c08896fe1c1d3b502ee9e` |
| ROG25 | `ccde195c6313ad67a493f4496485d7b3fff1fd7aa7001b70c4f17f3072bbdf07` | `837f667b0d0a519e31b93f109d4b32bffdcb4e4aabddd1664bd1b577821d004f` |
| ROG26 | `ef4dd48e0dca8f40fe161c8c28fb791a4c5947adae204087703ff339cd5d7a7b` | `574288a3fc4e077e5ced61820342f7655a2fa18321b657db09662b20b6f09dac` |
| ROG27 | `281d8742fa2711215257b76cd46575410b4b8e025feb86b2652c86a6ee4b957a` | `249321701523c45b4f64474989aa0c45a177b2fc9450ff69ae25981cd682c6e1` |
