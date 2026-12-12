# ROG15–20 · ConvNeXt graph paths, links and pruning

## Decision

No candidate met the required +0.005 gain with zero added false traces on calib_60. All six kept the nine protected matches, the recovered curve at 803c8cd5 row 59,200 and the lock at 3b5e6289 row 20,800. No test inference or Kaggle submission was made.

The comparator is routed entry 59474961, public 0.7978. Its official local replay is 0.809113 on the 60 wells and 0.806287 on the nested 55. Each full-well score weights wells equally. Paired 95% intervals use 5,000 well resamples stratified by batch. Reuse of this calibration set for research limits generalization. Local changes are not public leaderboard estimates.

| Run | Group | Curve-PQ | Change | 95% interval | Gained / lost | Added false | Better / worse wells |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ROG15 | calib_60 | 0.808969 | -0.000145 | [-0.000561, +0.000280] | 21 / 0 | 45 | 6 / 9 |
| ROG15 | other_55 | 0.806155 | -0.000132 | [-0.000588, +0.000308] | 16 / 0 | 37 | 5 / 6 |
| ROG16 | calib_60 | 0.808969 | -0.000145 | [-0.000561, +0.000280] | 21 / 0 | 45 | 6 / 9 |
| ROG16 | other_55 | 0.806155 | -0.000132 | [-0.000588, +0.000308] | 16 / 0 | 37 | 5 / 6 |
| ROG17 | calib_60 | 0.808832 | -0.000281 | [-0.000621, +0.000050] | 18 / 0 | 47 | 6 / 11 |
| ROG17 | other_55 | 0.806056 | -0.000231 | [-0.000576, +0.000096] | 15 / 0 | 37 | 6 / 7 |
| ROG18 | calib_60 | 0.807698 | -0.001415 | [-0.004139, +0.000356] | 21 / 8 | 45 | 14 / 10 |
| ROG18 | other_55 | 0.804801 | -0.001486 | [-0.004447, +0.000414] | 16 / 6 | 37 | 13 / 7 |
| ROG19 | calib_60 | 0.809006 | -0.000107 | [-0.000366, +0.000143] | 6 / 0 | 11 | 4 / 7 |
| ROG19 | other_55 | 0.806180 | -0.000107 | [-0.000356, +0.000156] | 5 / 0 | 9 | 3 / 5 |
| ROG20 | calib_60 | 0.808750 | -0.000363 | [-0.000726, -0.000052] | 16 / 0 | 41 | 5 / 10 |
| ROG20 | other_55 | 0.805928 | -0.000359 | [-0.000755, -0.000038] | 12 / 0 | 33 | 4 / 7 |

Added false traces sum increases in unmatched predictions per scoring window. Improvements in other windows do not cancel them. The count does not identify a swap of one unmatched ID for another. The unchanged control remains an option on every window. Each physical candidate passes through the official parser. Edited wells are checked against full official scoring to 1e-8 on all four components, with identical plans sharing the same score.

| Run | Experiment | Proposed chains | Additions | Removals | Edited wells |
| --- | --- | --- | --- | --- | --- |
| ROG15 | Calibrated greedy edges | 10371 | 82 | 0 | 18 |
| ROG16 | Open-end assignment | 10291 | 83 | 0 | 19 |
| ROG17 | Restricted signed multicut | 10853 | 86 | 0 | 21 |
| ROG18 | Assignment plus ranked pruning | 10291 | 83 | 37 | 32 |
| ROG19 | Curvelet GNN | 8042 | 62 | 0 | 14 |
| ROG20 | Transformer pointer | 12802 | 93 | 0 | 16 |

## Why none reached the gate

**The main failure was fragmentation.** Across 2,097 unlocked scoring windows with usable raw pieces, the original ConvNeXt grouping scored 0.712417. Rebuilding identities with the best new solver, ROG16, scored 0.506259. False traces rose from 2.23 to 10.34 per window. Strict same-row exclusion, the 320-row limit and choosing whether to terminate each piece all restrict which paths can be reassembled. This experiment does not isolate the individual effects of those constraints.

ROG16 changed the greedy partition in 423 scan windows. It improved raw grouping on 30 wells and hurt none. After the insertion verifier, the only differing edit was one additional chain on d4712206 at row 27,200. That edit changed neither score nor match counts. The small improvement over greedy linking did not reach the deployed score.

ROG18 removed 37 incumbent sections. Compared with ROG16 it helped ten wells and hurt four. Removing two sections in e0ad880c at rows 3,200 and 8,000 lost two matches and reduced that well’s score by 0.080240. Retaining at least one trace in every active depth band could not protect individual identities. This single well cost 0.001337 of the overall mean, more than the net loss against ROG16.

ROG19 finished closest to the incumbent, with six newly matched annotations and 11 added false traces. The GNN’s keep head had weak held-well ranking. ROG20 recovered 16 matches but added 41 false traces. Neither neural objective directly estimated the whole-well value of rejecting all alternatives.

### Paired effect of changing one policy

| Comparison | Raw grouping change | Final change | Wells with different physical plans |
| --- | ---: | ---: | ---: |
| Global assignment versus greedy | +0.002593 | +0.000000 | 1 |
| Restricted multicut versus global assignment | −0.009236 | −0.000136 | 13 |
| Ranked pruning versus global assignment | +0.000000 | −0.001270 | 21 |
| GNN versus global assignment | −0.006191 | +0.000038 | 21 |
| Pointer versus global assignment | −0.040996 | −0.000218 | 18 |

These are descriptive differences on the same 60 wells. The neural comparisons change the model as well as its grouping decisions. [Machine-readable contrasts for both cohorts](../runs/rog15/contrasts.json)

### Next test

Keep the original raw identities intact by default. On original training wells, mine short, ambiguous intervals inside individual pieces where embedding direction changes and two distinct tracks separate again. Compare the unchanged incumbent with a local split and reconnection using both flanks. Learn the full-window score change and match losses directly. Reject edits without strong evidence that all existing identities survive. Measure whether the candidate pool itself contains at least +0.005 of safe recoverable score before training a larger model. The mixed-support count motivates this test and does not establish its achievable gain.

## Which ideas were new?

Previous work tried [edge ordering, maximum-link assignment and ranked removal](experiments.md), [fixed ink-based links](convnext-window-fragment-links.md), [coverage floors](phase1c-report.md), [endpoint ranking](rog12-14-research.md) and [a GNN window selector](dead-ends.md). Those older policies were not rerun. Here the tokens are raw ConvNeXt components separated at existing nulls. The trees use explicit termination costs. The neural models see the actual fragment graph or set and predict grouping decisions.

## Purity before learning

The check uses original pre-filter paths, clipped inside a 1,600-row window and restricted to pieces at least 50 arc pixels long. Every fourth arc sample is assigned when an annotation in the same zone is within four pixels and beats its nearest rival by more than one pixel. A path or piece needs at least 15 such samples. The mixed flag requires two IDs with at least 12 samples each and at least 20% share each. Counts are path-window observations. A flag is evidence of mixed support, not proof of an erroneous merge.

| Group | All paths | Assessable | Mixed | Share | Assessable pieces | Mixed pieces | Share |
| --- | --- | --- | --- | --- | --- | --- | --- |
| fit | 764 | 596 | 106 | 17.8% | 2140 | 288 | 13.5% |
| threshold | 205 | 151 | 32 | 21.2% | 784 | 131 | 16.7% |
| calib_60 | 14079 | 10384 | 1750 | 16.9% | 34030 | 4714 | 13.9% |
| other_55 | 11884 | 8627 | 1384 | 16.0% | 28890 | 3823 | 13.2% |

The training audit ran before fitting. Evaluation purity was measured after plans were fixed. No method can separate identities fused within a single retained piece. No method paints a connecting segment across a gap.

## Training and decisions

All runs used the Mac CPU and cached native ConvNeXt fields. The 110 wells are from the 5,018 backbone training wells, separate from calib_60. The 88/22 split is independent for fitting these new models and choosing thresholds. The backbone saw these wells. The reserved linker wells, untouched reserve, tier 1 and batch 12 were excluded. We used the 110-well manifest instead of opening a sealed cohort. One selected training chip per well limits the range of layouts.

Only training outcomes and evaluation use annotation rectangles. Giving their coverage as an inference feature would leak labels. Endpoints with ambiguous ownership or incompatible zones are excluded from link supervision. Positive links share a truth ID, including explicit gaps between parts of that ID. Different IDs and off-track tips are negatives. Crossing evidence is a feature, not a separately annotated class.

- ROG15 predicts link odds from 16D endpoint and pooled embedding distances, endpoint confidence, gap and tangent error, bridge color and chroma, width, ink autocorrelation, phase differences, junction density and overlap with the incumbent. A greedy pass accepts positive-benefit links with one predecessor and successor at most.
- ROG16 solves a maximum-weight bipartite assignment over a depth-ordered graph with free dummy choices. For both methods, the link advantage equals calibrated log odds plus two avoided open-tip costs (0.25 + 0.35 × tip vote each), less 1.55 and gap divided by 160. The constants are fixed design choices. Only edges advancing strictly in depth by at most 320 rows are allowed. Two independent tracks may cross, but no connected group can reuse a fragment or contain competing same-row pieces.
- ROG17 optimizes signed within-group scores with an exact integer set-packing solver on a restricted menu. The three highest outgoing benefits above −1.25 and a five-fragment cap bound the search. Nonconsecutive observed pair weights can veto attractive local chains. Singleton groups remain available. This is a restricted multicut, not a claim of optimality over unrestricted partitions.
- ROG18 starts with ROG16. A second classifier ranks incumbent deletions by their likelihood of improving the actual Hungarian assignment without losing any old match. Only one deletion is allowed per core. Every occupied 50-row depth band must still contain another trace. There is no simultaneous addition and deletion in the same window.
- ROG19 performs two rounds of directed, edge-conditioned message passing. Its two heads predict link and keep probabilities. Assignment uses its calibrated links. Low-confidence grouped paths are suppressed only with full depth-band coverage remaining.
- ROG20 uses two layers of four-head self-attention, query-key successor logits, a learned edge bias and an explicit STOP choice. Targets select the earliest eligible same-ID destination. A stop target requires all candidate destinations to have observable negative labels. Only 73 fit wells and 21 held wells had usable pointer targets. Assignment enforces capacity. Its successor objective is narrower than same-ID classification.

The edge fit contained 5,029 connected same-ID examples, 177 same-ID gaps, 4,566 different-ID examples and 2,884 off-track examples. The 22 held wells supplied 5,331 observed edges. Logistic calibration was checked by leaving each held well out of the probability fit before freezing on all held examples. Lower Brier scores are better. Probability calibration did not improve every model.

| Head | Examples | Positive | AUROC | Average precision | Raw Brier | Calibrated Brier |
| --- | --- | --- | --- | --- | --- | --- |
| Boosted edge | 5331 | 2082 | 0.8178 | 0.7046 | 0.1635 | 0.1670 |
| GNN edge | 5331 | 2082 | 0.8039 | 0.7003 | 0.1806 | 0.1741 |
| GNN node | 985 | 712 | 0.5700 | 0.7419 | 0.2587 | 0.2025 |
| Pointer successor | 5176 | 601 | 0.9149 | 0.6771 | 0.0576 | 0.0569 |

The pointer got 435 of 695 held decisions right, including 418 of 601 successor choices and 17 of 94 stops. The low stop recall shows why high edge AUROC alone cannot authorize joining paths.

## Guarded application to the incumbent

The insertion verifier learns from four-fold out-of-well graph predictions on the fit wells. It pools chains assembled by ROG15–17 and compares their actual marginal Curve-PQ, change to unmatched counts and retention of the incumbent matches. It uses shape, depth, sampled image and embedding support, and competitor overlap. A separate removal model learns from deleting one visible incumbent section. Training uses native chip predictions while final replay uses the routed control. The neural policies reuse the same insertion verifier. This makes their score sensitive to a change in proposal distribution.

| Action | Fit | Safe fit | Held | Safe held | Held AP | Threshold | Held accepted |
| --- | --- | --- | --- | --- | --- | --- | --- |
| addition | 744 | 97 | 304 | 17 | 0.3700 | 0.619053 | 1 |
| removal | 410 | 56 | 107 | 16 | 0.3904 | 0.663737 | 0 |

The threshold is at least 0.20 and strictly higher than all unsafe top-ranked eligible held examples. The held sample is small. Only one chain with at least two pieces can be added per unlocked core, subject to the 300-ID limit. Candidate counts include proposals that can turn out to be outside the scored region.

## Raw grouping diagnostic

The diagnostic scores the raw grouping before the addition verifier or incumbent pruning. It compares identical clipped pieces and reports mean official window components within each well. It covers 2097 unlocked scored windows with usable fragments in 60 wells. The other 55 contribute 1819 such windows in 55 wells. Links count all unlocked scan windows, including unscored regions. ROG18 shares ROG16’s underlying assembly. These are local segment diagnostics without a whole-well curve budget. They cannot be submitted as scores.

| Group | Grouping | Links | Curve-PQ | TP/window | FN/window | FP/window |
| --- | --- | --- | --- | --- | --- | --- |
| calib_60 | Original grouping | — | 0.712417 | 2.929 | 1.546 | 2.231 |
| calib_60 | ROG15 | 26617 | 0.503666 | 2.809 | 1.666 | 10.553 |
| calib_60 | ROG16 | 27304 | 0.506259 | 2.811 | 1.664 | 10.344 |
| calib_60 | ROG17 | 28611 | 0.497023 | 2.760 | 1.715 | 10.220 |
| calib_60 | ROG19 | 22625 | 0.500068 | 2.717 | 1.758 | 10.202 |
| calib_60 | ROG20 | 20902 | 0.465263 | 2.671 | 1.804 | 12.589 |
| other_55 | Original grouping | — | 0.734386 | 2.790 | 1.111 | 2.243 |
| other_55 | ROG15 | 23704 | 0.512920 | 2.647 | 1.255 | 10.902 |
| other_55 | ROG16 | 24328 | 0.515443 | 2.649 | 1.252 | 10.694 |
| other_55 | ROG17 | 25592 | 0.506540 | 2.604 | 1.298 | 10.551 |
| other_55 | ROG19 | 19929 | 0.511130 | 2.558 | 1.343 | 10.300 |
| other_55 | ROG20 | 18273 | 0.473808 | 2.513 | 1.388 | 12.925 |

## Reproduction and checks

Run the following from the project root with the project Python environment and one BLAS thread. Both input caches must be complete before replay. Each ID has its own frozen record and plan per well. The first five share a single graph pass. The two-worker variant used in this study splits wells by alternating index and produces the same per-well files.

~~~sh
python runs/rog15/common15.py
python runs/rog15/extract.py train
python runs/rog15/extract.py blind 0 1
python runs/rog15/learn_edges.py
python runs/rog15/paths15.py
python runs/rog15/replay.py freeze
python runs/rog15/replay.py run 0 1
python runs/rog15/replay.py finish
python runs/rog20/pointer.py train
python runs/rog20/pointer.py replay
python runs/rog15/contrasts.py
python runs/rog15/document.py
~~~

| Run | Frozen settings SHA-256 | Result SHA-256 |
| --- | --- | --- |
| [ROG15](../runs/rog15/results.json) | b68d1eb5b01dc0fa5994395584eeed44967a5fb81ca9172c9239a9db541a1ad6 | 2924cb30e696f4091a5829fa742466b176da41e4e3c85c45680380b50972e5e5 |
| [ROG16](../runs/rog16/results.json) | d07cb02b3f932b165ecdc090a8d03e5a46f00d8cbb21ba7a5d10a32192e220fd | 2924cb30e696f4091a5829fa742466b176da41e4e3c85c45680380b50972e5e5 |
| [ROG17](../runs/rog17/results.json) | 4716a3eafafdd29936e079c512718e77ef9a3fbfd6e2d9c398113376ea027e66 | 5fffc803d828441518f8e178a7075e8b1cdb6b7b7a4ce1ef4495214e73bfcc9f |
| [ROG18](../runs/rog18/results.json) | dd2b097a6f62d22a238e726d233b5871bd29f78cbdd5f76132fab54f2f8040db | c52bd65f312f72665c320e46c487e30f3056fb5eaf97ee4c7bec23b335540720 |
| [ROG19](../runs/rog19/results.json) | 00f98ea80a300735896ee09bd9d59dc3ffa624c99ece94122510ec2a0475b96c | f9c2b0263d6c9aa40a32946778f42cbb08db3d0daf5882a3762898410eded1b6 |
| [ROG20](../runs/rog20/results.json) | cf4c297bc934ce1fc6eb77a74545ea82cd76d5d92341e5c00308ba02e24491ee | 35345be5d64f2c92f03470159efb4ee8f7dea22a92e367dd483cfae8e98729b9 |

[Candidate register](submission-candidates.md) · [Edge diagnostics](../runs/rog15/edges.json) · [Raw grouping and purity](../runs/rog15/diagnostics.json)
