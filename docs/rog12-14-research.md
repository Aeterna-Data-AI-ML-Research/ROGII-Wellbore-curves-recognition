# ROG12–14 · Recovering missing curves and preserving identities

## Paired validation against entry 59474961

The routed baseline scored 0.809113 locally on calib_60 and 0.806287 on the other 55. Its recorded public score is 0.7978. The 55 exclude the five previously audited wells and overlap the 60. Local scores on a reused calibration set do not predict the leaderboard reliably.

| Run | Cohort | Curve-PQ | Change | Paired 95% interval | Matches gained / lost | Added false | Better / worse wells |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ROG12 | calib_60 | 0.809179 | +0.000065 | [-0.000131, +0.000325] | 2 / 0 | 5 | 2 / 3 |
| ROG12 | other_55 | 0.806359 | +0.000071 | [-0.000143, +0.000350] | 2 / 0 | 5 | 2 / 3 |
| ROG13 | calib_60 | 0.808223 | -0.000891 | [-0.002292, +0.000000] | 0 / 0 | 5 | 0 / 3 |
| ROG13 | other_55 | 0.805316 | -0.000972 | [-0.002501, +0.000000] | 0 / 0 | 5 | 0 / 3 |
| ROG14 | calib_60 | 0.808585 | -0.000528 | [-0.001044, -0.000131] | 14 / 26 | 19 | 3 / 9 |
| ROG14 | other_55 | 0.805837 | -0.000450 | [-0.001009, -0.000042] | 11 / 21 | 17 | 2 / 5 |

Promotion required at least +0.005 on calib_60 and zero added false traces. No candidate passed. No test inference or Kaggle upload was run. Each retained the nine protected matches, the recovered curve at 803c8cd5 row 59,200 and the lock at 3b5e6289 row 20,800.

The control replay covers 2,175 scored windows. The official parser and whole-well scorer check changes to 1e-8 on all four components. Unchanged windows use cached control scores. Added false traces sum positive increases in spurious counts per window. An improvement elsewhere cannot cancel a regression. A change of unmatched identity without a count increase does not appear in this statistic. The interval uses 5,000 paired well resamples stratified by batch. Repeated experimentation on the cohort adds uncertainty beyond that interval.

## ROG12 · Discarded ConvNeXt graph paths

On the Mac, the frozen ConvNeXt v2 EMA rebuilt 1,600-row training cores with up to 640 rows of context on each side. Training compared insertions with the archived final native geometry on each chip. Full calibration wells used the archived pre-filter graph and the routed 59474961 control. This change of incumbent can affect duplication rates.

Each path stays inside one scoring window. The model sees geometry, fragmentation, overlap with two existing IDs, distances to all incumbents and foreground votes. Reciprocal overlap above 0.995 removes nearly exact copies. A positive increases Curve-PQ and Hungarian matches, keeps prior matches and adds no spurious trace. Unscored proposals supply no training evidence.

| Split | Scored paths | Safe gains | Added false | Of which contested matches |
| --- | --- | --- | --- | --- |
| Fit, 88 wells | 288 | 48 | 240 | 27 |
| Threshold, 22 wells | 63 | 8 | 55 | 7 |

An Extra Trees classifier and a histogram gradient booster vote equally. Held-well average precision was 0.2984 and AUROC was 0.8045. The cutoff of 0.776378 retained 0 held winners. The cutoff accepts the longest fully safe prefix of held-well winners. If the first fails, the score must exceed that winner.

## ROG13 · Weak foreground by scan layout

The native-resolution branch links narrow colored or dark ridges across at least three adjacent 128-row bands. It measures color stability, flank contrast, stripe width, drift and periodic neighbors. It retains up to 18 paths per family per core. Training targets indicate eligibility for any annotation at the official pair cutoff. A separate veto requires less than 50% voted foreground support within four pixels and less than 35% coverage by any single incumbent.

| Split | Line family | Visible | Eligible | Shift −12 / +12 px | Weak after veto | Safe weak additions |
| --- | --- | --- | --- | --- | --- | --- |
| train | color | 271 | 42 | 4 / 5 | 145 | 2 |
| train | monochrome | 1123 | 3 | 8 / 9 | 1089 | 0 |
| held | color | 130 | 5 | 1 / 1 | 102 | 1 |
| held | monochrome | 195 | 0 | 0 / 0 | 184 | 0 |

Shifted paths are registration controls. The families describe pixel appearance. Optical average precision was 0.4709. The F0.5 cutoff was 0.645394. Requiring a score above all unsafe held additions after the veto gave 0.645394 and retained 0 held proposals.

## How many useful paths survive ranking?

| ID | Proposals | Scored | Safe | Windows with safe option | Top-ranked safe | Kept | Wells edited | Menu bound | Top-ranked bound |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ROG12 | 7785 | 4715 | 385 | 258 | 148 | 8 | 7 | +0.007056 | +0.003618 |
| ROG13 | 38546 | 27164 | 49 | 46 | 35 | 11 | 5 | +0.008104 | +0.007093 |

These retrospective bounds choose safe gains using labels, at most one per unlocked window. The first chooses any proposed path. The second may only accept or reject the top path. Both relax the total well ID budget after checking initial capacity. The deployed policies enforce the budget. ROG11’s +0.013160 ceiling preceded integer clipping and duplicate screening.

## ROG14 · Directed identity through close tracks

A gradient booster compared two destinations at the same depth using 16D ConvNeXt features, lateral displacement and depth. The 57,637 original fit comparisons came from 71 contributing wells and were doubled by reversing the two choices. Training used inverse square-root well counts. The held split supplied 11,286 comparisons. The model averages both orderings at inference.

Both owners must prefer the exchanged suffixes in both directions. The required mean confidence was 0.850, calibrated for at least 98% selective accuracy on individual annotated near pairs. Actual swap precision can differ. Only one switch per unlocked window is permitted. The changed fragment extends from the cut to the last interior row. Clipping leaves pieces disconnected at boundaries. Full-well ID count stays fixed.

| Cohort | Depth gap | Rival distance | Pairs | Nearest | Learned | Well mean nearest | Well mean learned |
| --- | --- | --- | --- | --- | --- | --- | --- |
| calib_60 | 32 | (4, 24] | 49879 | 88.68% | 89.21% | 91.26% | 91.67% |
| calib_60 | 32 | (24, 80] | 25741 | 97.13% | 98.20% | 94.85% | 97.02% |
| calib_60 | 160 | (4, 24] | 48782 | 84.47% | 84.75% | 89.26% | 86.80% |
| calib_60 | 160 | (24, 80] | 25271 | 95.00% | 95.67% | 94.90% | 95.09% |
| other_55 | 32 | (4, 24] | 31823 | 90.16% | 90.41% | 92.16% | 92.47% |
| other_55 | 32 | (24, 80] | 23045 | 97.12% | 98.23% | 94.35% | 96.83% |
| other_55 | 160 | (4, 24] | 31227 | 86.88% | 87.15% | 90.83% | 87.84% |
| other_55 | 160 | (24, 80] | 22614 | 95.01% | 95.79% | 94.86% | 95.20% |

Inference considered 355,118 cut hypotheses and made 271 swaps in 12 wells. The diagnostic uses visible annotated triplets on the ROG11 grid after the physical decisions. Comparisons share anchors and wells.

## What to do next

ROG12 had the highest measured score of the three. It improved only two wells and regressed on three. A useful follow-up should keep the five highest-scoring graph paths per window and compare them jointly with the incumbent and an explicit option to leave the window unchanged. Train this comparison against the deployed router on additional original training wells. Weight the loss by the change in well-level Curve-PQ and retain a separate constraint on false additions. Avoid fitting a threshold to these 60 wells.

### Graph ranking loses useful alternatives

The 88 fit wells contributed 48 safe additions. The 22 threshold wells contributed just eight. All three highest-scoring threshold examples were false. Of the eight additions selected on calib_60, seven were scored. Two gained matches, one competed for an existing match and four could not match any annotation. The eighth lay outside scoring visibility. This is weak evidence for the extreme tail of a learned confidence score.

| Maximum number of ranked paths available per window | Windows with at least one safe gain | Optimistic local gain |
| ---: | ---: | ---: |
| 1 | 148 | +0.003618 |
| 2 | 203 | +0.005012 |
| 3 | 227 | +0.005477 |
| 5 | 251 | +0.006551 |
| All | 258 | +0.007056 |

Paths are ranked before checking annotation visibility. Only the best safe gain is counted in each window, using labels retrospectively. Top two would leave almost no room for selection errors. Top five retained about 93% of the available gain. A perfect rejector of unsafe top choices still falls short of promotion.

### Scan layout is concentrated in two wells

Of 11 ROG13 additions, six were invisible to the scorer and all five scored additions missed every annotation. The median confidence of those five was 0.661 versus 0.203 for the 49 safe proposals. Of those safe proposals, 33 were colored and 16 were dark. The two highest-contributing wells, d4712206 and b4350b0c, supplied +0.005414 and +0.001687 respectively, or 87.6% of the menu bound.

A post-replay check found 19 safe options among 971 colored paths having same-family candidates within six pixels of the same column in both adjacent windows. All 19 came from those two wells. For dark paths the same check found four safe options among 18,333. Continuity alone would also admit printed gridlines. Collect more original training scans with independently verified colored curves near gridlines before revisiting this approach.

Only six windows contain safe options from both ROG12 and ROG13. The 298-window union has a label-assisted ceiling of +0.014687, choosing at most one addition per window. The union shares the same relaxed ID-budget assumption as the separate bounds. It was never deployed as a candidate.

### Endpoint accuracy is an unreliable switch criterion

The counts and original nearest-embedding wins exactly reproduce the ROG11 probe in every well. At 160 rows, near-pair accuracy improved by 0.28 percentage points when pooling comparisons, but declined by 2.46 points when weighting each contributing well equally. The 95% interval for that well-mean change was −9.16 to +1.21 points across 5,000 well resamples. A few densely sampled wells can dominate pooled comparisons.

| Endpoint gap | Switched windows | Gained | Lost | Added false |
| ---: | ---: | ---: | ---: | ---: |
| 32 | 63 | 4 | 7 | 4 |
| 160 | 208 | 10 | 19 | 15 |

Even the 111 switches with mean confidence of at least 0.95 gained six matches and lost nine. The training task presents an annotated anchor and two visible destinations. The deployed decision must decide whether an entire existing suffix belongs to a different owner after searching many cuts. Future training should use proposed physical edits and their full-window outcomes, with a strong unchanged option. Raising confidence alone has little support here.

[Graph ranking](../runs/rog12/rank-all.json) · [Layout concentration](../runs/rog13/concentration.json) · [Neighbor counts](../runs/rog13/context.json) · [Identity checks](../runs/rog14/comparison-check.json)

## Reproduction

The 110 original training wells belong to the 5,018 backbone training wells. The 22 threshold wells were withheld for these new policies only. Sealed cohorts were excluded. The Mac used Apple Metal for field inference and CPU for classification and scoring.

From the project root run runs/rog12/mine.py, then runs/rog12/rog12_core.py train, runs/rog12/rog12_core.py blind, runs/rog13/layout.py blind and runs/rog12/sequence.py in the project Python environment. The sequence runs paired experiments in ID order and stops if a candidate qualifies. Run runs/rog12/check_outcomes.py rog12 rog13 rog14 for the independent checks.

| Run | Frozen settings SHA-256 | Results SHA-256 |
| --- | --- | --- |
| [ROG12](../runs/rog12/results.json) | 56a8548b5159f0d63588534c5bcddd005ab78fd14d78a66a0feefc08588e5f02 | c93b912342eec52da57850db2274c5bcd7df9001e2402d67813e09ac10b241a9 |
| [ROG13](../runs/rog13/results.json) | 6ce7e25e44b2f207d4db2ac1fa7001afb4b8adc58d4904db492b11b91a33dae5 | d5e26ef69b99b40d8cbfd49e7bfc85be0dcc85efa65a89bc950f406fe29aa548 |
| [ROG14](../runs/rog14/results.json) | a13675ec8877b922172b92eb59f429c25a84fd65d44517228932c777eb49256c | ec94314cccea3e9c9c981b0ad6170de7957b28944adf239453e73355b843319f |

Training manifest SHA-256 fc60b3652835cd0af1c14bace1846b9e2e133f1c783e70bae6486d77b50f80e4.

[Candidate register](submission-candidates.md) · [ROG11 evidence](rog11-convnext-audit.md)
