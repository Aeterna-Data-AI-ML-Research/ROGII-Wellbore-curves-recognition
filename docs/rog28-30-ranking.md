# ROG28–30 • Choosing complete curve edits

**No submission.** ROG30 preserved the incumbent's match count, gained 0.00000172 and added zero false traces. The paired interval includes zero. The two addition policies recovered matches, but the extra false traces reduced Curve-PQ. All three failed the +0.005 requirement.

The [earlier experiments](rog12-14-research.md) scored individual paths, optical eligibility and local endpoint identity. These experiments change the decision to a comparison with leaving the window alone, a shared model of the actual assignment change, and a complete suffix exchange respectively.

All candidates ran locally on the Mac. The reference is routed entry 59474961, which scored 0.7978 on the public leaderboard. Its local mean Curve-PQ is 0.809113 on 60 wells and 0.806287 on the other 55. The second group excludes five previously studied crowded wells and overlaps the first. Neither group is a fresh holdout.

We scored 2,175 windows of 1,600 rows, averaged within each well and then equally across wells. Intervals use 5,000 paired well resamples stratified by batch. The match counts track assigned annotation IDs in each window. Added false traces sum positive increases in unmatched predictions per window, so a decrease elsewhere cannot erase one. The gate requires at least +0.005 on all 60 with zero added false traces. All nine protected assignments and the recovered curve at 803c8cd5, row 59,200, were retained. No sealed cohorts were used.

Training used one chip per well from 110 backbone-training wells, disjoint from the calibration wells. The split is 88 wells for fitting and 22 for setting thresholds. These are small downstream tests of frozen backbone features. The thresholds and models were fixed before the paired comparison. Repeated use of the calibration set makes the intervals descriptive.

All plans were written before loading the well's labels for evaluation. An insertion is confined to one open window and capped by the remaining curve budget. Switches reassign existing parts and preserve the number of IDs. Unchanged windows reuse the verified incumbent. For every edited well the official parser and full-well scorer corroborated all four components within 1e-8. The saved plans include actions outside the annotation zone because the inference policy has no access to those labels.

## All 60 calibration wells

| ID | Curve-PQ | Paired gain | 95% interval | Matches gained | Lost | Added false | Wells up / down |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ROG28 | 0.806910 | -0.002203 | [-0.003553, -0.001002] | 43 | 0 | 229 | 2 / 16 |
| ROG29 | 0.808781 | -0.000332 | [-0.000725, -0.000014] | 19 | 0 | 50 | 4 / 9 |
| ROG30 | 0.809115 | +0.000002 | [-0.000001, +0.000005] | 0 | 0 | 0 | 3 / 1 |

## Other 55 wells

| ID | Curve-PQ | Paired gain | 95% interval | Matches gained | Lost | Added false | Wells up / down |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ROG28 | 0.805047 | -0.001240 | [-0.002152, -0.000447] | 23 | 0 | 100 | 2 / 11 |
| ROG29 | 0.805946 | -0.000341 | [-0.000746, +0.000007] | 14 | 0 | 44 | 3 / 5 |
| ROG30 | 0.806287 | +0.000000 | [+0.000000, +0.000001] | 0 | 0 | 0 | 1 / 0 |

## ROG28 • Compare five graph paths with no change

The ROG12 classifier shortlists up to five discarded paths per window. During fitting, four folds grouped by well produce out-of-fold scores. A conditional logit ranks the list plus an explicit unchanged option. It uses rank, margin, overlap with rivals and features relative to the median candidate. Training rewards the largest positive Curve-PQ change that adds a match, keeps all incumbent matches and increases no false count. Unobserved alternatives are excluded from the training loss. A full list can contain them during inference.

Of 66 fit lists with usable labels, 29 had a safe edit. Only three of 13 scored winners on the threshold wells were safe. A cutoff of 0.928611 just above the most confident unsafe winner admitted none on that split.

The 7,785 graph paths became 5,471 alternatives in 1,573 groups. A path beat keeping the incumbent in 1,016 groups. After thresholding and the ID cap, 300 edits across 22 wells remained. Of 272 scorer-visible additions, 43 gained matches and 229 added false traces. Of those false traces, **212 met the pair threshold for an annotation already covered by another prediction** and 17 missed the threshold for every annotation. Even among the 66 visible edits scored at least 0.999, 60 added false traces. That ranking score cannot be interpreted as an empirical probability of success.

## ROG29 • Verify graph and optical alternatives together

The pooled model sees the existing geometry and foreground, native RGB, chroma, local contrast, direction, source and reciprocal support from the other decoder. An Extra Trees classifier and a gradient booster estimate safe insertion probability. A second booster predicts the change in Curve-PQ. The ranking combines 65% classifier output with 35% rescaled expected gain. Each training label comes from physically inserting the path and solving the full assignment again.

| Source | Fit safe / scored | Threshold safe / scored | First choices scored on 60 | Safe first choices | Edits accepted |
| --- | ---: | ---: | ---: | ---: | ---: |
| Graph | 48 / 288 | 8 / 63 | 905 | 118 | 81 |
| Optical | 2 / 1,234 | 1 / 286 | 539 | 0 | 0 |

Threshold-set average precision was 0.283. Five of 20 scored winners were safe. No winner cleared the frozen 0.644781 cutoff on that split. On calibration the model considered 46,331 paths across 2,283 windows. It edited 14 wells, with 69 of 81 insertions visible to the scorer. It added 19 matches and 50 false traces. Seventeen false traces competed for existing assignments and 33 missed every annotation. The optical branch had too few positive training examples for reliable joint ranking. The archived training incumbent also differs from the routed calibration incumbent. Both can affect transfer.

The number of new matches exceeds the strictly helpful edits by one in each addition run. In ROG28, well 5e4d4372 at row 27,200 gained a match but lost 0.01042 window PQ. In ROG29, well e3638132 at row 43,200 lost 0.01757 in the same way. Assignment count alone would incorrectly reward both actions.

## ROG30 • Score a complete curve switch

A candidate exchanges two suffixes from a proposed cut to the last interior row of the 1,600-row core. Features compare the full before and after geometry, continuity near the cut and one-to-one coverage by independent Curve2Former and raw ConvNeXt references. Labels use the actual official window change and require retention of the incumbent's assigned annotations with no added false count. The model combines a two-classifier vote and a gain regressor. It requires a positive predicted gain and a combined score of at least 0.50.

Fifty-one fit wells supplied 300 native proposals. Only six were beneficial and 269 reduced PQ. The 120 hard negatives received double weight. For fit wells only, 275 damaging or match-losing actions also generated reverse examples, physically rescored at 0.3 weight. Of these, 236 were beneficial. Fifteen threshold wells contributed 88 real switches, eight beneficial. Average precision was 0.107 and the cutoff retained none. The mined native training actions never reached ROG14's 0.85 confidence cutoff, while all 271 deployed proposals came through it. This distribution gap and the high share of synthetic positives limit generalization.

On calibration, all 271 ROG14 switches were evaluated. Of these, 76 were safe positive moves in isolation and 168 reduced PQ. The verifier kept five switches on four wells. Four improved their window, one hurt it, and no annotation changed match status. The other 55 had a single edit and a mean change of +0.00000032. Full-cohort mean change was +0.00000172 with a 95% interval of [−0.00000094, +0.00000508]. The original ROG14 policy lost 0.000528 and added 19 false traces.

## What remains attainable

This diagnostic uses the labels **after** replay. For additions it picks the best strictly safe candidate in each window, ignores the total ID budget after initial capacity checks and assumes perfect rejection of unsafe options. The switch estimate sums isolated beneficial core effects. These estimates cannot be submitted and do not predict leaderboard scores.

| Allowed choices | Windows with a safe gain | Optimistic mean gain |
| --- | ---: | ---: |
| ROG12 top five before joint ranking | 251 | +0.006551 |
| ROG28 first path even when keeping the incumbent won | 137 | +0.002963 |
| ROG29 first path before threshold | 118 | +0.002982 |
| Best of ROG28 and ROG29 first paths | 176 | +0.003962 |
| Best of the original separate ROG12 and ROG13 first paths | 182 | +0.010687 |
| Best of all four first paths | 235 | +0.011492 |
| All graph and optical proposals | 298 | +0.014687 |
| ROG30 safe isolated switches | 76 | +0.000170 |

**Next experiment.** Retain separate graph and optical rankings through the decision. Train on full routed wells with candidate groups that contain real duplicates. Predict whether an additional track has an unclaimed annotation using overlap with all incumbents, competing IDs and the crossing multiplicity signal from [ROG24](rog21-27-visual.md). Mine optical positives in additional training wells before fitting that branch. Two wells contributed 87.6% of the earlier optical opportunity, so report sensitivity to leaving each out. A higher threshold on either new first choice cannot recover the required gain.

## Reproduction

Run `runs/rog28/pools.py` and `blind.py` for proposal construction, then `rank.py` to fit ROG28 and ROG29. Use `replay28.py 28` and `replay28.py 29` for the frozen evaluations. ROG30 uses `runs/rog30/switches.py` then `run30.py`. Run `runs/rog28/postaudit.py` only after both addition evaluations. Each run directory stores `frozen.json`, plans, per-well scores, audits, `results.json` and `diagnostics.json`. The combined record `runs/rog28/checks.json` hashes all three frozen configurations and reports.

## Reproduction records

Split SHA-256 is `54faca5ec6ccbcd9f3f7188c21988596c764846445122dd805c4eefc696115d8`. The training manifest is `fc60b3652835cd0af1c14bace1846b9e2e133f1c783e70bae6486d77b50f80e4`. The official metric is `c60d1762e5a47b9041f31507e13c16a0c30b7d47fa5b03d495b885ba7135bd1c`.

| Experiment | Weights SHA-256 | Results SHA-256 |
| --- | --- | --- |
| ROG28 | `9a66db893491568f44c525c1227f5c9344bb3b2527a3a0b717bf02b721b0b70a` | `e801b0604bf96eb28ecb255b0a346553f841691a162f78c32a3e41532e7dde37` |
| ROG29 | `e8d0f3572c49a951557daa99bcab2d81879fd9b2c768df439172e68b53f714c4` | `4418873c121eac86a4f2dd2d515aa7c4ffbc0bb69b6d6800b03484abf39d536d` |
| ROG30 | `d406061ed91b87f335f8c91fbdfb3109c4388bbcb28f2db8b63f69bbb2944822` | `c47622674aadc5c1317e65a17c8df79216aaa9e952a1dbbf4804b484d820df9f` |
