# Training-well verifier for Curve2Former curves

The incumbent is entry 59390142 at 0.7783 public Curve-PQ. Its archived deployment replay scores 0.780837 over 2,175 scored windows in 60 wells. The local router selected 561 scan windows in ten wells, including 559 scored windows. Each evaluation averages all scored windows in a well and gives every well the same weight. [Incumbent](convnext-edit-study.md) · [Router study](decoder-routing.md)

**Submission gate failed.** No Kaggle submission was made. Promotion required at least +0.002 paired Curve-PQ, a positive lower bound on the paired 95% interval, at least five improved wells, fewer misses and zero windows with an increase in false traces against both baseline policies.

## Training and cutoff selection

Curve2Former step 2,000 generated the proposals on the Mac GPU. The verifier fitted 1,212 scoreable proposals from a 96-well sample of the original backbone training partition and selected its cutoff using 32 other wells in that partition. The frozen Curve2Former model drew its original training data from the pool that supplied the 96 verifier-training wells. Its training excluded the 32 cutoff-selection wells and all 60 calibration wells. The split and model digests were checked before inference.

The classifier sees query presence, visibility, separation between competing spatial peaks, geometry, color, contrast, overlap, and the horizontal offsets and support of nearby traces. Labels use the official one-to-one assignment. A duplicate is an unmatched query that could match a truth already claimed by a peer, or that closely overlaps a matched peer. A parallel negative follows a similar path 4–32 pixels to the side of a matched peer, or runs 5–45 pixels to the side of an annotation for at least 120 rows. The hard-negative fit weights these groups 3× and 2.5× respectively. Both fits select a cutoff to maximize unmatched-query rejection while retaining at least 90% of previously matched queries on the 32 wells.

| Verifier | Cutoff | Average precision | Matched proposals retained | Unmatched proposals rejected | Duplicate / parallel rejected |
| --- | ---: | ---: | ---: | ---: | ---: |
| Match verifier | 0.50 | 0.935 | 90.8% | 141 | 45 / 1 |
| Verifier with hard-negative weighting | 0.40 | 0.930 | 91.6% | 138 | 44 / 1 |

## Paired full-well aggregate results

The table compares each policy with the deployed 0.7783 entry replay. Confidence intervals use 20,000 paired resamples of wells within batches. The five crowded wells were identified by the earlier research. The other 55 include the remaining five routed wells. Per-well results and the fold-held-out reference are in the local validation artifact.

| Cohort | Policy | Baseline | Curve-PQ | Paired gain [95% CI] | Improved / declined wells | Net window matches | Windows with more false traces |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All 60 | Unfiltered Curve2Former | 0.78084 | 0.80629 | +0.02545 [+0.00217, +0.05023] | 8 / 2 | +2,213 | 359 |
| All 60 | Match verifier | 0.78084 | 0.80912 | +0.02828 [+0.00685, +0.05188] | 8 / 2 | +2,114 | 276 |
| All 60 | Verifier with hard-negative weighting | 0.78084 | 0.80917 | +0.02834 [+0.00679, +0.05200] | 9 / 1 | +2,110 | 264 |
| Other 55 | Unfiltered Curve2Former | 0.80185 | 0.80378 | +0.00193 [-0.01203, +0.01495] | 3 / 2 | +724 | 209 |
| Other 55 | Match verifier | 0.80185 | 0.80693 | +0.00508 [-0.00594, +0.01688] | 3 / 2 | +656 | 139 |
| Other 55 | Verifier with hard-negative weighting | 0.80185 | 0.80705 | +0.00519 [-0.00607, +0.01723] | 4 / 1 | +664 | 129 |
| Previously identified crowded five | Unfiltered Curve2Former | 0.54966 | 0.83380 | +0.28414 [+0.24899, +0.31929] | 5 / 0 | +1,489 | 150 |
| Previously identified crowded five | Match verifier | 0.54966 | 0.83320 | +0.28353 [+0.24925, +0.31782] | 5 / 0 | +1,458 | 137 |
| Previously identified crowded five | Verifier with hard-negative weighting | 0.54966 | 0.83259 | +0.28292 [+0.24846, +0.31739] | 5 / 0 | +1,446 | 135 |

### Fold-held-out recovery check

| Policy | All 60 paired gain [95% CI] | All 60 windows with more false traces | Other 55 gain | Other 55 windows with more false traces |
| --- | ---: | ---: | ---: | ---: |
| Unfiltered Curve2Former | +0.02643 [+0.00275, +0.05163] | 358 | +0.00212 | 208 |
| Match verifier | +0.02926 [+0.00739, +0.05327] | 269 | +0.00527 | 132 |
| Verifier with hard-negative weighting | +0.02931 [+0.00727, +0.05340] | 261 | +0.00538 | 126 |

## Which proposals survived the verifier?

Categories come from the unfiltered query assignment before stitching and quota enforcement. A retained duplicate can become the matched geometry after other proposals are removed.

| Policy | Matched | Duplicate | Parallel | Other unmatched |
| --- | ---: | ---: | ---: | ---: |
| Unfiltered Curve2Former | 4,978 | 633 | 7 | 296 |
| Match verifier | 4,824 | 459 | 4 | 132 |
| Verifier with hard-negative weighting | 4,828 | 434 | 4 | 128 |

The weighted verifier rejected 199 of 633 duplicate proposals, three of seven parallel proposals and 168 of 296 other unmatched proposals. It retained 4,828 of 4,978 originally matched proposals before quota enforcement. Parallel-line negatives were rare in both the training and calibration proposals, so the experiment gives much stronger evidence about duplicate rejection. The weighted verifier reduced windows with added false traces from 359 to 264. The paired interval for the other 55 wells still crossed zero.

## Score and archive verification

The original deployed ConvNeXt vertices for calibration are unavailable locally. The reference was reproduced for every scored window from its archived official pair scores. For Curve2Former, actual integer pieces from Metal were linked across adjacent cores using overlap and scored as complete query wells with the official parser and scorer. Each well’s per-window metrics reconciled with that full-well score within 1e-8. The mixed result combines those query scores with the exact archived scores for the retained incumbent windows. It covers all 60 wells. The mixed geometry archive and its seams have yet to be verified directly.

To stay within the 300-curve limit after reserving room for the incumbent, the assembler dropped 246 query identities for the unfiltered policy, 0 for the ordinary verifier, and 0 for the hard-negative verifier across the 60 wells. The incumbent was used whenever no verified query geometry remained in a routed window.

The experiment ran on the Mac, with Metal inference and CPU training and scoring. The verifier used training-well labels and the router retained its historical well-held-out folds on calib_60. The run files, protocol, proposals, model, per-well validation and query-only assemblies are in the local `runs/curve2former-verifier/` directory.
