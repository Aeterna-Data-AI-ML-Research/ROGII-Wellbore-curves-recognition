# ROG33 • Duplicate assignments on routed wells

**No submission.** The independent graph and optical rankers, explicit duplicate detector and ROG24 crossing features produced 0.794919 on the 60 wells, a change of -0.014194 against 59474961. The model added 367 false traces. Optical additions accounted for 362 of them. All nine protected matches and the recovered curve were retained.

The [earlier ranking study](rog28-30-ranking.md) proposed this test. Its +0.011492 gain required the annotations to choose among four previous first choices and to reject bad additions. ROG33 trained on different full wells and made decisions without the calibration annotations. [ROG31](rog31-fused-path-oracle.md) already tested internal splits, crossings with diverging exits, alternative reconnections and keeping the original. [ROG32](rog32-fragment-oracle.md) extended that oracle to opposite fragments. Their label-assisted choices never entered this detector.

## Paired full-well results

| Group | 59474961 | ROG33 | Change | 95% interval | Matches gained / lost | False added | Wells up / down |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All 60 | 0.809113 | 0.794919 | -0.014194 | [-0.025022, -0.003681] | 23 / 0 | 367 | 3 / 20 |
| Other 55 | 0.806287 | 0.791079 | -0.015208 | [-0.026573, -0.003838] | 23 / 0 | 342 | 3 / 19 |

The reference scored 0.7978 publicly. The other 55 exclude the same five crowded wells and are a subset of the 60. The replay included 2,175 and 1,877 scored windows respectively. The official 1,600-row metric averages within wells and then across wells. Intervals use 5,000 paired well resamples stratified by batch with seed 59474961. Calibration reuse makes them descriptive. A submission would require at least +0.005, zero added false traces and preservation of protected assignments.

| Group | Source | Planned | Visible | New matches | Duplicates | No eligible match | PQ contribution |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All 60 | Graph | 15 | 8 | 3 | 1 | 4 | +0.000077 |
| All 60 | Optical | 565 | 382 | 20 | 1 | 361 | -0.014271 |
| Other 55 | Graph | 15 | 8 | 3 | 1 | 4 | +0.000084 |
| Other 55 | Optical | 506 | 357 | 20 | 1 | 336 | -0.015292 |

An addition counts as visible only when it enters a scored window. A duplicate reached the pair threshold for an already covered annotation and produced an extra unmatched prediction. A proposal with no eligible match failed to reach the threshold for every annotation. A window can accept only one addition. This makes source contributions additive, and their sums were checked against the complete physical replays.

## Did the detector recognize ROG28 errors?

| ROG28 outcome | Proposals | Mean duplicate score | Score at least 0.5 | Won graph ranking | Cleared graph cutoff | Same addition retained |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Duplicate | 212 | 0.9417 | 212 | 12 | 0 | 0 |
| Matched | 43 | 0.8865 | 41 | 2 | 0 | 0 |
| No eligible annotation | 17 | 0.4505 | 8 | 7 | 1 | 1 |

The 0.5 column isolates the detector. The frozen local policy discounts a candidate continuously by its estimated duplicate risk, reranks candidates and applies a threshold for each source. ROG33 kept none of those 212 duplicates and none of the 43 earlier matches. The detector assigned a score of at least 0.5 to 41 of the 43 matches. Pooled over all 1,323 eligible shortlisted proposals, its AUROC was 0.8559. The aggregate result hides this failure on high-ranking graph proposals. Three Curve2Former-routed fit wells supplied 124 of 128 graph duplicates. No threshold well exercised that route.

## How the detector was trained

The Mac used local Metal for ConvNeXt v2 and Curve2Former, then CPU inference for ROG24 and CPU training for the detector. No rented compute, test inference or upload was used. The original 110 chips used for the frozen rankers and ROG24 were excluded from the new detector sample. All 39 wells came from the 5,018 backbone training IDs. They are disjoint from calibration and the sealed cohorts. They are training data for the backbone and cannot establish generalization by themselves.

- Select two fit wells and one threshold well per batch across b01–b11 from shorter scans using image-based crowding, long straight lines and compute cost. These 33 wells all routed to ConvNeXt. Add six **fit-only** wells using training-only crowding and near-vertical annotation statistics. Three of the extra wells supplied all 51 Curve2Former windows. None of the threshold wells switched. This limits the evidence for transferring a cutoff to crowded windows.
- Run both routing stages on native full scans using the saved density and 0.03 crowding rule. The training base is locally regenerated ConvNeXt v2 with the saved project router and Curve2Former alternative. It omits the separate legacy donor and fragment edits from 59453002. The validation control uses the archived full 59474961 replay, including those edits and its out-of-fold routing. The training approximation and scan selection both matter when interpreting transfer.
- Across 266 full-scan windows, 203 fit and 62 threshold windows had scoreable annotations. For each visible candidate, insert it and solve the complete assignment again. A safe positive must gain a match and PQ with no lost assignment or increased false count. The duplicate detector learns only from proposals that have an eligible annotation. It uses overlap against all incumbent IDs, reciprocal coverage, changes of nearest owner, uncovered runs and crossing probabilities.
- Score graph and optical proposals separately with the frozen ROG12 and ROG13 models. Within each source retain up to five. Train separate alignment models and a shared duplicate classifier with equal votes from regularized logistic regression and Extra Trees. Rerank using the geometric mean of the original score and alignment probability, multiplied by one minus duplicate probability. Each source must beat its largest unsafe winner on the 11 threshold wells. Choose the largest normalized excess over cutoff per window, enforce the remaining 300-ID limit and retain the original when neither passes.

| Split | Source | Visible options | Duplicate labels | Safe insertions | Safe after source filter | Safe in top five |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Fit | Graph | 534 | 128 | 93 | 93 | 88 |
| Fit | Optical | 2,797 | 28 | 94 | 6 | 3 |
| Threshold | Graph | 50 | 1 | 15 | 15 | 15 |
| Threshold | Optical | 739 | 5 | 1 | 0 | 0 |

**Why the optical route failed.** Its inherited filter requires foreground support below 0.50 and incumbent coverage below 0.35. Among the 94 useful optical fit proposals, 88 failed the foreground rule and 66 failed coverage, with overlap between failures. Six remained and three reached the shortlist. No safe optical candidate survived on the threshold wells. The fitted cutoff of 0.043485 admitted zero visible threshold winners, yet it admitted 386 of 1530 visible optical winners on the 60 before source competition and the ID cap. The graph cutoff was 0.745581. Neither cutoff showed a positive accepted example on the threshold wells.

## Does ROG24 help?

| Evaluation | Crossing features | Duplicate positives / eligible | Duplicate AP | Duplicate AUROC | Safe positives / shortlist | Safe AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Fit wells, out of fold | Off | 156 / 344 | 0.9076 | 0.9255 | 91 / 1117 | 0.5762 |
| Fit wells, out of fold | On | 156 / 344 | 0.9278 | 0.9453 | 91 / 1117 | 0.5690 |
| Threshold wells | Off | 6 / 22 | 1.0000 | 1.0000 | 15 / 203 | 0.6933 |
| Threshold wells | On | 6 / 22 | 1.0000 | 1.0000 | 15 / 203 | 0.6511 |

AP denotes average precision. The four folds kept entire fit wells together. The ablation removed the 11 ROG24-derived features from the duplicate and alignment models. The crossing features helped distinguish duplicates in grouped validation but reduced average precision for safe edits. The 22 eligible threshold examples included just six duplicates. A perfect ranking on so few cases gives weak evidence for deployment.

## What remained reachable?

| Group | Source | Safe original winners | Safe new winners | Safe accepted | Original AP | New AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| All 60 | Graph | 148 | 140 | 3 | 0.2646 | 0.2635 |
| All 60 | Optical | 35 | 37 | 20 | 0.0588 | 0.0925 |
| Other 55 | Graph | 125 | 129 | 3 | 0.2719 | 0.2733 |
| Other 55 | Optical | 35 | 37 | 20 | 0.0596 | 0.0944 |

| Group | Earlier four first choices | Original top one per source | Top five per source | Reranked winner per source | Top five without two optical leaders |
| --- | ---: | ---: | ---: | ---: | ---: |
| All 60 | +0.011492 | +0.010687 | +0.014127 | +0.010999 | +0.007268 |
| Other 55 | +0.012215 | +0.011442 | +0.015009 | +0.011860 | +0.007536 |

The last table uses labels after replay and reports **gains**. The first column reproduces the old calculation over ROG12, ROG13, ROG28 and ROG29, before the remaining well ID budget. The new calculations allow at most one safe change per window, sort by local gain and enforce capacity. They assume perfect rejection, and cannot be used as public forecasts.

| Omitted optical leader | Individual ROG33 change | Remaining ROG33 change | Remaining optical top-five gain with labels |
| --- | ---: | ---: | ---: |
| `d4712206` | +0.152284 | -0.017016 | +0.002406 |
| `b4350b0c` | +0.049994 | -0.015282 | +0.006195 |

Without both optical leaders, the actual change was −0.018171 and the optical top-five gain with labels fell from +0.007779 to +0.000701. Strong results in two wells were insufficient to offset false additions elsewhere.

## Decision and next test

Keep 59474961 as the control. The two errors need separate tests. On the graph side, mine both genuinely missing paths and duplicates in each decoder route. Reserve crowded switched wells for threshold selection. Compare an explicit unclaimed-annotation model with the current duplicate score at equal match retention. On the optical side, generate proposals before the weak-foreground filter. Score hard negatives from repeated vertical grid lines and require evidence of safe optical wins on separate threshold wells before enabling the branch. Never set either cutoff from these 60 evaluation wells.

## Audit trail

All 60 plans were frozen before opening labels for paired scoring. Unchanged windows reused verified reference measurements. Edited wells passed the official parser and all four full-well components matched within 1e-8. The locked recovery at `803c8cd5` row 59,200 and the separate lock at `3b5e6289` row 20,800 were checked. The training, plan and score artifacts stay in the local `runs/rog33/` directory. The saved manifests fix the 33 original wells and six additional fit wells. The main steps are `decode33.py` and `decode_extra.py` for routing, `features33.py` for calibration features, `mine33.py` for assignment labels, `fit33.py` for estimation and `score33.py` for plan freezing and evaluation. `final33.py` and `attribute33.py` run only after scoring.

[Per-well scores](../runs/rog33/perwell.csv) · [Historical duplicates](../runs/rog33/rog28-diagnostic.csv) · [Source attribution](../runs/rog33/attribution.json) · [Verification index](../runs/rog33/study-index.json)

| File | SHA-256 |
| --- | --- |
| `../event-v3/shards/splits.json` | `54faca5ec6ccbcd9f3f7188c21988596c764846445122dd805c4eefc696115d8` |
| `manifest.json` | `241b3c8d86d676c80dc8185ffc27f921734f793cc5a7b85e86ebb05e34800f1b` |
| `more.json` | `d84c9bffa0554f436d75cca9babf9bdc7b0e70501ac1d9672d717270aa47a499` |
| `../../data/metric.py` | `c60d1762e5a47b9041f31507e13c16a0c30b7d47fa5b03d495b885ba7135bd1c` |
| `../rog24/weights.pt` | `e165342f872c77a10a832dbc9f953a67dfadde45dd160fd5081efd70a0a2ac87` |
| `models.pkl` | `26888d24157d0b1db85753187c5065f4b2a8a2df558d3d3d79343eea26e15b18` |
| `frozen.json` | `2c539ac931191bf9e7067013b2d6c9555936e48fdb4c053099914455739b6ece` |
| `sealed-plans.json` | `8ce831896d348296ed437ae0adc475bbc760a3cfb076dd4a94eb241b6018aa49` |
| `results.json` | `71dd63cf50fd8e6074b39f48c41ec50b8d38c4657de230d1576f6f18ae330e09` |
| `diagnostics.json` | `9e4bbd862ae7ef3cf95e56df169d7cf46a9c9941f2a125b6302e3b902cd7e5db` |
| `study-index.json` | `61e58d1359fc8732eef02a0d273779880f4af4f32e455ac490c83b4176a85d6a` |
