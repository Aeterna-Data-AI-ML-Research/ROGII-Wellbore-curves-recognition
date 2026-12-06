# Section-level curve selection

The deployed 0.7783 Kaggle entry 59390142 replayed at 0.780837 on the pinned 60-well calibration cohort. The experiment trained on genuine frozen ConvNeXt and legacy proposals generated on the Mac, then evaluated learned section removal, addition, and replacement on all 2,175 scored windows. [Previous curve-selection audit](curve-level-decoder.md)

## Exact reference and the Metal reconstruction

| Small full-scan control | Scored windows | CUDA replay Curve-PQ | Metal Curve-PQ | Largest absolute window score error | Match counts agree |
| --- | ---: | ---: | ---: | ---: | --- |
| e1916a48 | 6 | 0.98025375 | 0.98044753 | 0.00136598 | yes |
| 4f889154 | 8 | 0.95754717 | 0.95754776 | 0.00000907 | yes |
| 7f21fa71 | 12 | 0.99281946 | 0.99277336 | 0.00039188 | yes |

The scan check compares the integer ConvNeXt curves before the deployed legacy recoveries. Metal float32 and deterministic CPU voting produced a numerical difference from the archived CUDA run. Every archived incumbent window was therefore reconstructed directly with its original official pair-score rows. Training uses the Metal outputs, while candidate validation uses archived CUDA pairs for both frozen reference policies.

## Training and held-out ranking

The disjoint training and cutoff sets came from the original backbone-training IDs and were balanced by batch and crowding. Fitting uses the central and available adjacent scored portions and a broader proposal pool. Threshold selection uses the untouched central crop from disjoint training wells and the same structural guards as calibration. The models estimate marginal score gain, the chance of an added miss or false trace, and the chance of a safe improvement. Training upweights duplicate and parallel-line errors identified from the official labels. Selection features use optical evidence, full trace summaries, a candidate's depth support across neighboring windows, and direct competition from nearby active traces. Decisions are computed over the full image grid without consulting scorer window membership or labels.

| Training role | Wells | Windows | Deletions | Additions | Replacements | Hard duplicate or parallel examples |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| fit | 22 | 64 | 239 | 235 | 530 | 367 |
| threshold | 22 | 22 | 26 | 15 | 3 | 7 |

| Safe-edit ranking on cutoff wells | Test examples | Safe base rate | Average precision |
| --- | ---: | ---: | ---: |
| drop | 26 | 0.308 | 0.720 |
| add | 15 | 0.067 | 0.200 |
| swap | 3 | 0.000 | 0.000 |

## Complete-well paired validation

| Policy | All 60 gain [95% CI] | Windows adding false traces | Other 55 gain [95% CI] | Other 55 false-trace increases |
| --- | ---: | ---: | ---: | ---: |
| Section pruning, strict | +0.00000 [+0.00000, +0.00000] | 0 | +0.00000 [+0.00000, +0.00000] | 0 |
| Section pruning, diagnostic | -0.00399 [-0.00960, +0.00019] | 0 | -0.00429 [-0.01011, +0.00027] | 0 |
| One-for-one section replacement, strict | +0.00000 [+0.00000, +0.00000] | 0 | +0.00000 [+0.00000, +0.00000] | 0 |
| One-for-one section replacement, diagnostic | +0.00000 [+0.00000, +0.00000] | 0 | +0.00000 [+0.00000, +0.00000] | 0 |
| Prune, add, or replace, strict | +0.00000 [+0.00000, +0.00000] | 0 | +0.00000 [+0.00000, +0.00000] | 0 |
| Prune, add, or replace, diagnostic | -0.00399 [-0.00960, +0.00019] | 0 | -0.00429 [-0.01011, +0.00027] | 0 |
| Fixed duplicate guard | +0.00000 [+0.00000, +0.00000] | 0 | +0.00000 [+0.00000, +0.00000] | 0 |
| Positive-rank diagnostic | -0.00399 [-0.00960, +0.00019] | 0 | -0.00429 [-0.01011, +0.00027] | 0 |
| Best permissible edit with hindsight | +0.01993 [+0.01383, +0.02648] | 0 | +0.01914 [+0.01304, +0.02581] | 0 |

The paired intervals use 20,000 well-level bootstrap samples stratified by batch. The other 55 exclude the five historically crowded wells. Archived clipping and point sampling remain fixed for intact section rows. Removing an identity's emitted section can change resampling phase at a real boundary. This replay therefore measures section membership and leaves physical stitching and parser parity unverified. The proposal set uses the incumbent and legacy curves. A Curve2Former donor needs its own independent acceptance comparison.


## Why the relaxed selector lost score

Relaxed pruning improved 19 windows and caused 84 new misses. In 83 of those windows the model deleted the sole prediction that could match the annotation at the scorer's 0.50 pair-F cutoff. A nearby trace with reliable depth coverage was insufficient evidence that it could cover the same identity. This audit uses label-informed pair scores only after the policy decisions.

The cutoff set contained 3 eligible swap options and none was a safe gain. Hindsight picked 179 deletions, 304 additions, and 141 swaps on calib_60. The gap supports two changes before the next replay. Sample original training crops with more eligible actions, and use native section overlap and adjacent-band identity agreement to protect the only valid trace through a crossing. Raw ConvNeXt coordinate parity remains a dependency.

**No policy passed both references.** The paired gate requires at least +0.002, a positive lower confidence bound, five improved wells, fewer misses and no windows with more false traces. All sealed cohorts stayed closed. No test inference or Kaggle submission was made.

The fold-held-out incumbent is available in validation.json alongside the per-window edits and paired scores. The run also retains the model digest, threshold choices, production checkpoint checks and three Metal parity records.
