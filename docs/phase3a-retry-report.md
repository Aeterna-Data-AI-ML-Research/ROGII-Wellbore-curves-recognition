# Phase 3A retry · standalone HRNet-W32

Standalone HRNet-W32 scored **0.76262** Curve-PQ in the five-fold calibration evaluation, **-0.00247** against the registered ConvNeXt v2 reference of **0.76509**.

The experiment tests EMA warmup and training-only BatchNorm refresh. It reuses the archived 10.74 GB native-width shards and starts the training schedule at step 0. The control is standalone ConvNeXt v2 at 0.76509 calib_60 OOF Curve-PQ and −0.262 historical chromatic Spearman ρ.

## Verified scope

The 5,018 training wells are disjoint from all 60 calibration wells and 455 sealed well IDs. The training shard inventory has 112,977 crops.

| Frozen artifact | SHA-256 |
| --- | --- |
| split | 54faca5ec6ccbcd9f3f7188c21988596c764846445122dd805c4eefc696115d8 |
| partition | 6646003a10b31cc6058319de55d688c7bdd2174661b5e748eaa804321686dd32 |
| ema | db65a37c232d554a989d3c26de66de5a503000b8f2e5da958dc8f37c9fbfac9e |
| config | 5c536a91de4756307fe6ab9ae95ba5939c79ae5f35c6ffc8ce6f1bb03e5dc19b |
| archive | 984285e6ea04f0722b594438b8d2f7c410ef930b0645d5a40a0e34a51a7eb788 |

## Pre-training checks

[Verbatim preflight assertions](../runs/phase3a-retry/preflight-verbatim.log)

The repaired 10k EMA changed 915 BatchNorm buffers, giving 0.991820 FG PR-AUC and 85.84% Recall@128 on four fixed calibration crops. The PR-AUC floor is 0.985.

The raw 10k reference yielded Annotation Touch AUROC 0.879068 on 36 crops. Pair-order and endpoint-order permutation assertions passed at atol=0.0001, and shuffled-label AUROC was 0.497105.

The 20-optimizer-step parity check **passed**. EMA logit std was 0.192868, EMA FG PR-AUC was 0.320868, raw FG PR-AUC was 0.344356, and raw minus EMA was +0.023488. The guard requires std > 0.1 and raw minus EMA ≤ 0.03.

## Training checkpoint trajectory

| Stage | Micro-step | Weights | Recall@128 | FG PR-AUC | Annotation Touch | Graph Touch | Graph Gap | Logit std |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 5000 | ema | 0.910683 | 0.991774 | 0.861978 | 0.874964 | 0.881348 | 2.013068 |
| 1 | 5000 | raw | 0.890699 | 0.990646 | 0.860670 | 0.880043 | 0.850356 | 2.106145 |
| 1 | 10000 | ema | 0.893680 | 0.992039 | 0.883881 | 0.866907 | 0.856533 | 2.388709 |
| 1 | 10000 | raw | 0.800137 | 0.983765 | 0.874097 | 0.882074 | 0.855100 | 2.031947 |
| 1 | 15000 | ema | 0.893045 | 0.990864 | 0.891785 | 0.871834 | 0.855208 | 2.505370 |
| 1 | 15000 | raw | 0.908020 | 0.990751 | 0.882254 | 0.876660 | 0.844235 | 2.355534 |
| 1 | 20000 | ema | 0.891945 | 0.990835 | 0.894352 | 0.874376 | 0.863329 | 2.523402 |
| 1 | 20000 | raw | 0.820365 | 0.987101 | 0.887004 | 0.896562 | 0.873980 | 2.381969 |
| 1 | 25000 | ema | 0.896489 | 0.990613 | 0.898705 | 0.891002 | 0.851887 | 2.458201 |
| 1 | 25000 | raw | 0.916400 | 0.990974 | 0.900440 | 0.889591 | 0.855450 | 2.564085 |
| 1 | 30000 | ema | 0.893484 | 0.990765 | 0.900659 | 0.892869 | 0.865149 | 2.531232 |
| 1 | 30000 | raw | 0.888965 | 0.990530 | 0.899682 | 0.883787 | 0.861734 | 2.511663 |
| 1 | 35000 | ema | 0.886400 | 0.990178 | 0.902648 | 0.892151 | 0.858844 | 2.588986 |
| 1 | 35000 | raw | 0.893655 | 0.991164 | 0.902964 | 0.895560 | 0.861139 | 2.651282 |
| 1 | 40000 | ema | 0.891726 | 0.990774 | 0.905901 | 0.895496 | 0.861765 | 2.582825 |
| 1 | 40000 | raw | 0.899152 | 0.990243 | 0.904765 | 0.895733 | 0.862295 | 2.659139 |
| 2 | 5000 | ema | 0.895317 | 0.990949 | 0.898665 | 0.893826 | 0.853066 | 2.541285 |
| 2 | 5000 | raw | 0.896245 | 0.991105 | 0.896322 | 0.886464 | 0.855349 | 2.715008 |
| 2 | 10000 | ema | 0.887157 | 0.990354 | 0.902993 | 0.890542 | 0.856943 | 2.664787 |
| 2 | 10000 | raw | 0.851807 | 0.983600 | 0.902141 | 0.904642 | 0.877847 | 2.581570 |
| 2 | 15000 | ema | 0.877483 | 0.988674 | 0.901595 | 0.895937 | 0.858269 | 2.604563 |
| 2 | 15000 | raw | 0.868468 | 0.987504 | 0.896954 | 0.902160 | 0.863781 | 2.617766 |
| 2 | 20000 | ema | 0.874185 | 0.987915 | 0.901541 | 0.897463 | 0.856461 | 2.615155 |
| 2 | 20000 | raw | 0.865463 | 0.987118 | 0.899528 | 0.897516 | 0.865803 | 2.632916 |

Step 10,000 gate **passed**. Conditions triggering a stop were none.

Step 20,000 gate **passed**. Conditions triggering a stop were none.

The optimizer-step loss, gradient norm, and proxy training curves were saved in [the training plots](../runs/phase3a-retry/terminal-evidence/training-curves.png).

## Full-well checkpoint selection

| EMA | Prefilter PQ | Chromatic recall@112 | Touch AUROC | Gap AUROC | SHA-256 |
| --- | --- | --- | --- | --- | --- |
| best_stage1 | 0.709060 | 0.976605 | 0.861069 | 0.880062 | 1b8a7b1ff150d378463d532a0ebdb3c78fc18391c1db0c6f6b7061ac372f73ff |
| stage2_10000 | 0.711044 | 0.972900 | 0.861807 | 0.882395 | e57dad2ebd772abc0046843210d58a0066114123bf9c8ee6df8e85cd6ef86228 |
| stage2_20000 | 0.720300 | 0.968505 | 0.865440 | 0.882482 | df76b2f3fe3b276729fc5f1f14a8db17f67ef109fc85cd6d98c229ca81ae7b65 |

The frozen checkpoint is stage2_20000 with SHA-256 df76b2f3fe3b276729fc5f1f14a8db17f67ef109fc85cd6d98c229ca81ae7b65.

## Standalone calib_60 results

[Full per-well results and fold receipts](../runs/phase3a-retry/terminal-evidence/validation/standalone-calibration.json)

Evaluation used calib_60 only. Tier 1, the Phase 2 linker-fit cohort, the untouched reserve, and the batch-12 lockbox stayed sealed. Standalone results are ready for DS Lead review.

## Portable metric check

The official Linux native and portable NumPy scorers had a maximum absolute difference of 0 across Curve-PQ, matches, misses, and extras on shifted-curve probes from three allowlisted calibration wells. Local CPU validation uses the portable implementation. [Scorer parity evidence](../runs/phase3a-retry/terminal-evidence/metric-backend-parity.jsonl)

The [selected checkpoint](../runs/phase3a-retry/hrnet_v1_ema.pt) was copied locally and its SHA-256 was verified against the Runpod checkpoint selection record.

Under the common prefilter graph, the winner averaged 2.92578 matches, 1.54795 misses, and 1.93455 extra curves per window.

## Full-well foreground logits

| Logit statistic | Value |
| --- | --- |
| min | -17.625 |
| p10 | -10.875 |
| p50 | -9.5 |
| p90 | -6.59375 |
| max | 12.1875 |
| std | 2.51032 |

These logits cover 5,937,512,282 full-well pixels stored as float16.

## Paired calibration results

| Model | Curve-PQ | Matched/window | Missed/window | Extra/window |
| --- | --- | --- | --- | --- |
| HRNet-W32 section OOF | 0.76262 | 2.81832 | 1.65542 | 0.73291 |
| ConvNeXt v2 Track B replay | 0.77394 | 2.78376 | 1.68998 | 0.46230 |
| Paired change | -0.01132 | +0.03456 | -0.03456 | +0.27061 |

Spearman ρ with chromatic ink fraction was -0.2125 for the HRNet minus ResNet score delta, -0.2620 for the ConvNeXt minus ResNet delta, and +0.1084 for HRNet minus ConvNeXt.

| Model | Event | Retained | Inconsistent | Unresolved | Retention |
| --- | --- | --- | --- | --- | --- |
| HRNet-W32 | Crossing | 792 | 171 | 4117 | 15.59% |
| HRNet-W32 | Gap | 1574 | 124 | 3662 | 29.37% |
| ConvNeXt v2 Track B replay | Crossing | 896 | 133 | 4051 | 17.64% |
| ConvNeXt v2 Track B replay | Gap | 1658 | 147 | 3555 | 30.93% |

| Track B well | Batch | ConvNeXt PQ | HRNet PQ | Paired change |
| --- | --- | --- | --- | --- |
| 64f8e6f3 | b05 | 0.80332 | 0.84225 | +0.03892 |
| 724bc836 | b06 | 0.77577 | 0.76045 | -0.01532 |
| d4712206 | b10 | 0.02638 | 0.13526 | +0.10889 |
| b4350b0c | b09 | 0.86678 | 0.94946 | +0.08269 |
| 4f889154 | b04 | 0.95755 | 0.99666 | +0.03912 |

HRNet recovered more curves per window and improved four of the five Track B wells. Extra traces were more frequent, crossing and gap retention fell, and the chromatic correlation stayed negative against ResNet. The registered ConvNeXt v2 remains the higher-scoring standalone model.

## Full-well decoder details

Section model and cutoff selection are out of fold. Checkpoint selection and graph calibration use pooled calib_60.

The L4 generated the frozen fields. The Mac CPU completed the original decoder grid and section cross-fitting with those fields and the official metric.

The selected policy used blend 0.25, smoothing σ 1.25, foreground threshold 112, and Euclidean scale 1.45. Selected dimensions on a grid boundary were distance. Both smoothing choices were endpoints of their two-point grid.

The selected graph reached 0.732538 prefilter Curve-PQ across the 60 wells, and the final pooled section cutoff was 0.25. [Full decoder grid](../runs/phase3a-retry/terminal-evidence/validation/graph-grid.json)

The minimum held-out band coverage was 97.40%, with 0 whole-well match collapses. The model SHA-256 is df76b2f3fe3b276729fc5f1f14a8db17f67ef109fc85cd6d98c229ca81ae7b65 and the decoder SHA-256 is 964a50c1dd7f3d0b6b76f28b1e308ac0d5e68fb439305c61bb49df74ae126d2d.

## Runpod and GPU budget

Replacement pod pyxt8lyx277swi used an NVIDIA L4 at USD 0.69/hour in EU-RO-1 with volume frdqygv5fj. The requested RTX PRO 4000 Blackwell was out of stock when provisioned. The archive owner-metadata failure on the first boot was fixed before preflight and both boots count toward the USD 6 GPU cap.

Runpod API confirmed **EXITED** at 2026-12-04T18:49:03Z. It also returned **EXITED** for the original pod a2kx5avwo3xd15.

The decoder sweep was interrupted around the configured watchdog deadline at 2026-12-04T18:48:22Z. The supervisor recorded SIGTERM (−15) and its generic validation-failed state. The log reached 15 of 60 wells and the pod had yet to emit a complete decoder grid. [Runpod validation log](../runs/phase3a-retry/terminal-evidence/validation.log)

As of 2026-12-05T00:58:38Z, Runpod posted USD 5.92996 for 8.594144 GPU hours and USD 0.03815 for container disk on the replacement. The original Blackwell attempt posted USD 0.00911 for 0.015991 GPU hours. The retry total was **USD 5.93907 GPU spend** across 8.610135 GPU hours.

The watchdog estimated 8.613953 GPU hours across both replacement boots, or USD 5.94363, when it began shutdown.
