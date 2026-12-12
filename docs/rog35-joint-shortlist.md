# ROG35 • Ranking fragment repairs at each cut

**Retain five alternatives per event for the next training study.** On 60 wells, the five-option search reached **0.816165** (+0.007052) with 337 newly matched annotations, zero lost annotations and zero increases in window false counts. Three options reached 0.815402 (+0.006288). The additional two ranks improved 18 wells and hurt none. The other 55 showed almost the same incremental gain.

**No ROG35 submission.** These are label-assisted results. The ranking was blind, but the final selection used annotations. A usable selector would need to capture 70.9% of the observed top-five gain on the 60 to meet the +0.005 requirement, while adding no false traces. With three options it would need 79.5%. ROG34's separate authorized Kaggle probe uses its original frozen model.

## Rebuilt whole wells

The comparison is against entry **59474961** at 0.809113 on 60 and 0.806287 on the other 55 (0.7978 public). Every score below reflects the physical replay of the oracle choices. Counts refer to annotation matches gained and lost. A new unmatched ID can appear when another prediction takes its assignment, even if the total number of false traces stays flat.

| Cohort | Options per event | PQ | Gain | 95% paired interval | Gained / lost | False added / removed | Newly unmatched IDs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 60 | 1 | 0.813410 | +0.004297 | [+0.002727, +0.005967] | 223 / 1 | 0 / 110 | 9 |
| 60 | 3 | 0.815402 | +0.006288 | [+0.004044, +0.008817] | 309 / 0 | 0 / 168 | 8 |
| 60 | 5 | 0.816165 | +0.007052 | [+0.004415, +0.010023] | 337 / 0 | 0 / 199 | 8 |
| Other 55 | 1 | 0.810244 | +0.003957 | [+0.002248, +0.005840] | 187 / 1 | 0 / 87 | 0 |
| Other 55 | 3 | 0.812109 | +0.005821 | [+0.003372, +0.008591] | 253 / 0 | 0 / 133 | 0 |
| Other 55 | 5 | 0.812872 | +0.006585 | [+0.003681, +0.009764] | 279 / 0 | 0 / 160 | 0 |

- At five options, 27 of 60 wells improved and none worsened. Removing the two largest contributions (`1eb7cc1b` and `dd7da201`) leaves +0.005469 over 58 wells. The equivalent sensitivity on the other 55 leaves +0.004836 over 53. The interval for the 60 still includes gains below +0.005.
- All nine protected matches, the recovered curve at `803c8cd5` row 59,200 and the lock at `3b5e6289` row 20,800 survived. The official per-well and recomputed scores agreed exactly across all four components. The 60 contain 2,175 scoring windows and the 55 contain 1,877.
- No chosen plan exceeded the available ID budget. The best replay used 757 actions in 521 windows. Of these actions, 385 came from the complementary fragment search. The others came from the earlier split and reconnection menu.

## Separating ranking and assignment

The first two gain columns measure isolated windows on the 60 wells. The single column permits only the best one-action change or keeping the original. The joint column also allows a compatible two-action change. Each row uses a wider shortlist at the same 9,177 events.

| Options | Singles | Singles and pairs tested | Best single gain | Joint gain | Extra from pairing | Two-edit windows |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 9,177 | 29,909 | +0.003802 | +0.004296 | +0.000494 | 134 |
| 3 | 20,061 | 135,217 | +0.005440 | +0.006287 | +0.000848 | 215 |
| 5 | 26,899 | 238,830 | +0.005971 | +0.007050 | +0.001079 | 236 |

The fourth and fifth ranks raised the physical gain by +0.000763 on 60 (95% paired interval +0.000329 to +0.001322) and +0.000764 on 55. They recovered 28 and 26 more matches respectively. This required 76.6% more scored alternatives on 60 than top three. Three is a useful comparison for cost. Five provides more room for imperfect selection.

## Why whole-well checks matter

After freezing the results, repeat the eight prediction-ID changes in the top-five replay with just the affected window's edits. All eight disappear in isolation. Five occurred in windows with no selected action. In the other three, the local choice alone retained the previous matches. Splitting and rebuilding a longer curve elsewhere can change its sampled points and the global assignment in a different window.

| Well | Window starts with a newly unmatched prediction ID at five options | Count |
| --- | --- | ---: |
| `1c958db5` | 57,600 | 1 |
| `2559e1f3` | 46,400, 48,000, 73,600, 75,200, 89,600 | 5 |
| `3cb9e4b0` | 35,200, 81,600 | 2 |

These are prediction–window incidences. No window gained a false count. At one option, `177c9c19` row 33,600 lost annotation 3 and gained annotation 4 despite having no local edit. Three and five options preserved all originally matched annotations, including the protected assignments.

**Recommendation for ROG36.** Keep five actions per event and an explicit keep choice. Train a joint ranker against the full assignment on separate routed training wells. Include examples where a strong pair displaces a neighboring curve and where editing a long part changes an adjacent window. Compare against the unchanged prediction after rebuilding the full well. Do not use calibration oracle decisions as training targets.

## Design and limits

**ROG35 is a diagnostic.** The model ranked proposals without seeing the target labels. An oracle then used annotations to choose edits. All reported improvements include that advantage. They do not predict a public Kaggle score.

1. Start with the unmodified routed predictions. On training, reuse the 39 complete ROG33 wells, with one Curve2Former-routed well in each of three folds. Fit the ROG34 ranking models on the other folds and score every held-out action. On calibration use the previously frozen ROG34 scores before thresholding. No new rejection model was fitted on these outcomes.
2. Index an event by 1,600-row window, focal curve ID and cut row. Pool the ROG31 and ROG32 actions for that event, then take the highest one, three or five by the ROG34 utility. This retains several events within a window. ROG34's earlier +0.002638 diagnostic retained only one winner per action group across each entire window.
3. Compare with leaving the original unchanged. Test each shortlisted action alone, then each compatible pair from different events. A pair must have disjoint edited incumbent IDs and distinct primary donor fragments. Solve the complete one-to-one prediction–annotation assignment again for the simultaneous edit. Account for new curve IDs separately and enforce the 300-curve limit.
4. Require positive PQ beyond both the unchanged prediction and the corresponding cut-only operation by more than 0.000001, with no lost annotation, increased false count or newly unmatched ID. Prefer the highest safe gain in each window. If the whole well would run out of IDs, give higher-gain windows priority. These choices use labels.
5. Rebuild the full well in depth order. Parse its integer curves, including all retained sections and gaps, then recompute the official score and assignment changes in every scored window. Do not retune after physical replay. All reported intervals use 5,000 paired well resamples stratified by batch with seed 59474961. They are descriptive because the calibration wells were reused.

The 55 exclude the same five crowded wells as ROG34. The 39 training wells were seen by the backbone and their routed replay omits older donor and recovery changes. The calibration baseline is the exact archived 59474961 replay. Neither set represents a fresh holdout. The Mac ran this research locally. No sealed cohort or test label entered the experiment.

## Training-well checks

| Options per event | Single or paired choices tested | Best single gain | Joint gain in isolation | Full-well gain | Matches gained | Two-edit windows |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 3,592 | +0.005843 | +0.006224 | +0.006225 | 46 | 17 |
| 3 | 14,317 | +0.006555 | +0.007293 | +0.007291 | 59 | 27 |
| 5 | 23,208 | +0.006719 | +0.007466 | +0.007465 | 60 | 27 |

All three full-well replays retained the matches in all 265 scored windows, with no extra false traces or newly unmatched IDs. On the three switched wells, moving from one to three options increased the full-well gain from +0.008522 to +0.014515. It rose to +0.014731 with five. The other 36 moved from +0.006034 to +0.006689 and +0.006859. The switched sample is too small to establish how reliably this benefit transfers.

## Reproducibility

The local `runs/rog35/` directory contains the split, frozen out-of-fold scores, per-window comparisons, physical replays, exception audit, `per-well.csv` and `results.json`. The study used the existing ROG34 control and features. It requested no Kaggle test inference or additional submission for ROG35.

| Artifact | SHA-256 |
| --- | --- |
| `manifest.json` | `44e2eb2fe821af747ac562ed0b1d6677338e495e7ea18892f69e807ca7a2b856` |
| `sealed-oof.json` | `6ce939b7a4ea3da502e814db65b3eb8b12bbee1de34165f7861f73c38e5c38fc` |
| `design.json` | `62cbbaaad9836f4fef8316c0014932a3cb55435438b801cfa0d4297ea3a90ec4` |
| `results.json` | `9630024b78ea5d2a6575a20126ed01141e0bf65bf14d5a0670d60c8ffef08f3c` |

[ROG34 selector](rog34-fragment-selector.md) · [Candidate register](submission-candidates.md) · [Research history](experiments.md)
