# ROG34 • Learning fragment repairs on full routed wells

**12 December 2026 · Local gate failed.** The selector accepted 146 repairs. It gained 16 matches and lost 13, but Curve-PQ fell by 0.000072 and five windows gained a false trace. Both submission conditions failed. All nine protected assignments and the recovered curve survived. The paired reference is entry **59474961** (0.7978 public). The user later authorized a partial scoring probe. See the [submission record](#authorized-scoring-probe).

## Paired full-well replay

| Cohort | Windows | 59474961 | ROG34 | Change | 95% paired interval | Matches gained / lost | False added / removed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| calib_60 | 2,175 | 0.809113 | 0.809041 | −0.000072 | [−0.000237, +0.000080] | 16 / 13 | 5 / 8 |
| Other 55 | 1,877 | 0.806287 | 0.806269 | −0.000018 | [−0.000156, +0.000101] | 12 / 10 | 4 / 6 |

The 55 are nested within the 60 and exclude the same five crowded wells. The official 1,600-row metric averages windows within wells and gives wells equal weight. The intervals use 5,000 batch-stratified paired well resamples with seed 59474961. Repeated calibration use makes these descriptive. The gate requires a gain of at least +0.005 on the 60, zero positive window-level false-count increases, all nine protected matches and the recovered curve. Removing eight false traces elsewhere does not cancel the five additions.

- The model chose 146 edits across ten wells from 55,264 alternatives, of which 38,348 were from [ROG32](rog32-fragment-oracle.md). Five wells improved and four worsened. The other 55 contained 93 edits across seven wells, with four improving and two worsening.
- The plans were hashed before paired scoring. Changed wells went through the official integer parser and a complete rescore, including adjacent windows. The largest discrepancy in any of the four score components was zero. The other 50 wells kept the same predictions and verified cached control scores. Locks preserved `803c8cd5` at 59,200 (matches 0 and 2) and `3b5e6289` at 20,800.
- Dropping the two largest improvements, `dd7da201` and `4e611938`, gives −0.000129 on the remaining 58 and −0.000079 on the remaining 53. Dropping the two largest declines within each cohort gives +0.000023 and +0.000062 respectively. Neither sensitivity test approaches the gate.

## Why the repairs fell short

| Edit | Choices | Better / worse windows | Gained / lost | Added false | Contribution to PQ on 60 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Lower fragment | 90 | 34 / 47 | 12 / 9 | 4 | −0.0000190 |
| Upper fragment | 55 | 22 / 31 | 4 / 4 | 1 | −0.0000461 |
| Both fragments | 1 | 0 / 1 | 0 / 0 | 0 | −0.0000073 |
| Effects outside edited windows | — | 136 / 114 | 0 / 0 | 0 | +0.0000007 |

Better and worse use an absolute change above 0.000001 per window. In total, 79 directly edited windows worsened, 56 improved and 11 were essentially unchanged. The small net increase in matches did not cover the loss of geometric agreement. Upper replacements contributed most of the decline.

The selector never added a curve ID. Each of the five extra false traces coincided with losing a matched annotation. The window-level assignment changed which prediction went unmatched 28 times in total, including three outside the edited windows. This count includes ID changes at unchanged false counts. The other 55 had 13 newly unmatched IDs.

### Five additional false traces

For each prediction that became unmatched in a window with an increased false count, measure its best pair F against any annotation before and after editing. Pair F uses the official four-pixel tolerance. The scorer requires at least 0.5 and then solves a one-to-one assignment. A prediction's best possible partner may differ from its actual partner. Prediction and annotation indices are local to the replay.

| Well | Window start | Edit | Unmatched prediction | Lost annotation | Best F before → after | Eligible partners after |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| `3cb9e4b0` | 78,400 | Lower | 6 | 0 | 0.8558 → 0.7062 | 2 |
| `6a80b721` | 38,400 | Upper | 74 | 5 | 0.6072 → 0.4961 | 0 |
| `9bf40035` | 6,400 | Lower | 31 | 8 | 0.5075 → 0.5075 | 1 |
| `9bf40035` | 67,200 | Lower | 24 | 9 | 0.7820 → 0.5721 | 2 |
| `dd7da201` | 52,800 | Lower | 133 | 3 | 0.6051 → 0.5557 | 1 |

**Four of five still had an eligible partner.** The one-to-one assignment gave their possible partners to competing predictions. In `6a80b721` the best pair dropped below 0.5 with recall 0.3524 despite precision 0.8376. A per-curve overlap test would miss the other four conflicts.

## How much headroom survived ranking?

After freezing all plans, score each group's first choice in isolation on the original control. Of 3,164 group winners, 2,999 belonged to scored windows. These quantities count competing options. They cannot be summed into a physical submission.

| Group | Scored winners | Safe gains | Safe recoveries | Unsafe | Accepted |
| --- | ---: | ---: | ---: | ---: | ---: |
| Create an ID | 1,311 | 134 | 134 | 1,001 | 0 |
| ROG31 without a new ID | 909 | 107 | 21 | 213 | 0 |
| ROG32 without a new ID | 779 | 108 | 26 | 145 | 146 |

Of the accepted edits, 36 beat both the original and the matched cut control safely, eight safely recovered matches and 33 were unsafe when evaluated individually. The remaining 77 met neither definition.

Retrospectively choosing the best safe group winner or keeping the original yielded **+0.002638** in 282 windows with 158 gained matches on the 60. For the 55 the figures were **+0.002528**, 213 windows and 131 matches. These label-assisted estimates use isolated window effects and omit interactions. They are diagnostic only. Even the first estimate covers just 52.8% of the required gain. The broader ROG32 oracle reached +0.007670 under different rules, including sequential repairs and label-based choices.

**Next experiment.** Measure how much safe gain survives keeping one, three or five options per event on out-of-fold routed training wells. Test the full competing assignment around each proposed cut, including the unchanged solution. Only invest in another veto if the retained alternatives clear the gain target with room for ranking errors and the benefit spans multiple switched wells.

## Training and separation

ROG32's 0.816783 replay relied on labels twice. It started from ROG31 repairs chosen with annotations and used labels to select complementary fragments. ROG34 starts with the unchanged routed prediction and ranks both sets of blind proposals together against keeping it. This avoids inheriting any of the earlier oracle choices. The tradeoff is a maximum of one edit per 1,600-row window. The earlier oracle could compose multiple edits.

- On the Mac, restore the sparse 16-dimensional embedding field on the 39 full routed training wells from ROG33. All 519 tiles reproduced the archived foreground-vote maps exactly after assembly. Local Metal handled ConvNeXt v2. The selector and scoring ran on CPU.
- All 39 wells came from the 5,018 backbone training IDs, separate from calibration and the sealed groups. Although the selector uses disjoint wells for fitting and threshold selection, the backbone has seen these scans. The training replay includes the project router and Curve2Former. It omits the legacy donor and fragment edits from 59453002. The evaluation uses the archived full 59474961 replay including those edits.
- Before generating labels, reserve 12 wells to choose cutoffs. The middle-length switched well, `85c88501`, joined the previous 11. This puts 34 Curve2Former windows on the fit side and 17 on the threshold side. No calibration labels, oracle selections, IDs or batch numbers are model features.
- Score each training edit and a control that cuts the same segments without reassigning them. An improvement must beat both the unchanged prediction and that control by more than 0.000001 PQ, lose no match, add no false count and introduce no newly unmatched prediction ID. Training targets use assignment changes in the affected window. The final paired test replays complete wells.
- Each proposal has 319 inputs describing the cut, edited and original geometry, changes in coverage, foreground support, embedding continuity and overlap with other curves. Extra Trees and histogram gradient boosting receive equal weight on four outcomes. Each well's total fitting weight grows with its candidate count to the power 0.6.
- Rank by `(P(safe gain) + 2 × P(safe recovery)) × (1 − P(assignment risk))² × (1 − P(PQ loss))`. The PQ-loss target flags a drop beyond 0.00001. For each action group, consider its top choice in a window. Retain only a threshold prefix above every unsafe threshold winner with positive aggregate gain and at least one safe improvement. A group without support abstains. The highest qualifying score wins subject to the curve limit. Otherwise keep the original.

### How many examples supported the policy?

| Split | Wells | Scored windows | All options | Safe gains | Unsafe | Safe recoveries | Wells with a safe gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fit | 27 | 186 | 4,943 | 352 | 3,339 | 210 | 11 |
| Threshold | 12 | 79 | 2,092 | 124 | 1,149 | 73 | 4 |

Only 29 of 39 wells supplied scoreable actions. Counts measure alternatives, so multiple positives can describe the same match. ROG32 supplied 3,406 fit alternatives with 189 safe improvements across nine wells. The threshold set contained 1,437 ROG32 alternatives, with all 83 safe improvements concentrated in two wells. The one switched well supplied 70 of those 83.

| Prediction on the threshold set | Prevalence | Average precision | AUROC |
| --- | ---: | ---: | ---: |
| Safe PQ improvement | 0.0593 | 0.1314 | 0.7602 |
| Assignment risk | 0.5492 | 0.8771 | 0.8687 |
| Safe match recovery | 0.0349 | 0.0858 | 0.7837 |
| PQ decrease | 0.8351 | 0.8520 | 0.5540 |

| Action group | Top choices | Unsafe choices | Highest unsafe score | Frozen cutoff | Accepted |
| --- | ---: | ---: | ---: | ---: | ---: |
| Create an ID from either menu | 59 | 35 | 0.146561 | Disabled | 0 |
| Reassign ROG31 without creating an ID | 36 | 8 | 0.128178 | Disabled | 0 |
| Repair ROG32 without creating an ID | 31 | 2 | 0.033161 | 0.044250 | 2 |

Both accepted threshold choices came from `85c88501`. One recovered a match. Their combined effect over all 12 wells was +0.000065 in isolation and +0.000063 after complete physical replay. The threshold set selected the policy, so it cannot confirm generalization.


## Evidence

The local `runs/rog34/` directory holds the source, per-well results and frozen artifacts. `verified.json` records the supporting hashes and sensitivity calculations. `failures.json` lists the unthresholded best F for the 28 newly unmatched predictions. `support.json` identifies which training wells supplied usable examples.

| Artifact | SHA-256 |
| --- | --- |
| `manifest.json` | `e91dfdbb78dfce873a8c3b5e89aff71afe0b595dd53275a2dea4276e9ba01f41` |
| `model.pkl` | `b3590b57c0aa497aa9624cb6c2bb103e5d6db7ae7c61bcfdf91bceed84579f90` |
| `sealed-policy.json` | `188589a97fc49a568d2daaa51a47a45b316712924fd776953fb2fcff587d0900` |
| `sealed-plans.json` | `908d778e40229b1210f2b923bc201707b7ddb98ea07d7d667260f98224ffde8e` |
| `results.json` | `b3213da5d52f2021d8ab999a63c9a3bbb4d03d6b5fac9ebad760f174efebc719` |
| `decision.json` | `0ab85868fc782be2f9c4234c433f0d7978edb3bb61bca6f735a8349d0960433c` |

The local study used the Mac only. It left the sealed cohorts untouched.

## Authorized scoring probe

**Partial ROG34 only.** Entry 59755275 (complete) scored 0.7978 publicly. The paired local table describes the full selector. The submitted file applies a snapshot of its test decisions, so this public score cannot establish how the full policy would perform.

The test implementation reproduced the selected edits and all four metric components on three calibration wells, with zero error. Before inference, the Mac checked the archived 59474961 ZIP and the SHA-256 of each of the 1,000 staged rows. The 53 wells with legacy recoveries and no recorded lock coordinates kept their original predictions.

The submitted snapshot contains 70 newly decoded wells. Eight changed, with 117 edits. Another 62 retained the control. The 53 preserved wells and 877 awaiting inference also retained the control, giving 992 rows identical to 59474961. The full test run continues locally. Its automatic upload was disabled before this registration.

| Check | Result |
| --- | --- |
| Kaggle entry | [59755275](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/submissions) |
| ZIP member | One `submission.csv` with `id,curves` |
| Rows | 1,000 nonempty wells in exact sample order, string IDs preserved |
| Official parser | All 1,000 passed. At most 233 curves and 1,385,153 points per well |
| Archive size | 775,036,317 bytes |
| Archive SHA-256 | `4ce74a36ee61c81f85a22736b2956b7220defe9503c4a708f598454784ff1d35` |

The CLI checked official submission history and team allowance before uploading. The archive, snapshot, validation report, pre-upload receipt, progress and official registration are under `runs/rog-submissions/rog34/partial/`. The local-only packager has no submission step. No final leaderboard entry was selected.

[Candidate register](submission-candidates.md) · [ROG32 oracle](rog32-fragment-oracle.md) · [ROG33 training provenance](rog33-duplicate-assignment.md)
