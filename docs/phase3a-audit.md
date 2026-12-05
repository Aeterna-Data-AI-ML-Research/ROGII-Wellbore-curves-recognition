# Phase 3A forensic audit

## Root cause and minimal fix

The step-10,000 foreground failure was caused by stale BatchNorm state in the EMA evaluator. The shadow model inherited pretrained BatchNorm running means, variances, and counters. The EMA helper updated parameters only. All 305 means, 305 variances, and 305 counters in both EMA checkpoints match the bootstrap byte for byte. All 915 changed with the live raw model.

With EMA weights fixed, putting only BatchNorm in train mode raised voted PR-AUC from **0.5297 to 0.9907** and Recall@128 from **4.494% to 83.598%**. Swapping stale EMA buffers into the raw model with its weights and evaluation mode fixed lowered voted PR-AUC from **0.9907 to 0.4737** and recall from **83.069% to 3.780%**.

Refresh BatchNorm statistics on the EMA network from training-only inputs before saving and evaluating the EMA checkpoint. Replay the checkpoint in eval mode. A single diagnostic forward on the two training crops refreshed the buffers without changing any parameter, then produced **0.9881 voted PR-AUC and 77.928% recall** on the four calibration crops. Directly copying the raw model's buffers produced **0.9828 and 64.155%**. The larger production calibration pass and the original 36-crop gate still need validation after approval. The audit changed no training code, checkpoints, thresholds, or gates.

The graph Touch AUROC measures components surviving a voted foreground threshold of 96. The measured population fell from **14,635 to 705 touching pairs**. On all 6,731 fixed annotation-defined touching pairs, AUROC was **0.7471 → 0.7572**. The graph result reflects the change in which pairs survived the foreground threshold as well as any change in embedding quality.

## Saved-checkpoint replay

The diagnostic uses CPU float32, production preprocessing, original 8-bit foreground quantization and offset voting. It uses the depth-0.2 crop of the first calibration well in each of batches b01–b04. The historical gate used 36 crops and CUDA BF16. Logit statistics are pooled across annotated-zone pixels. The sigmoid means, PR-AUC, and Recall@128 use the fixed proxy positive and negative samples. Every replay starts from the specified weights and buffer state.

| Well | Batch | Native crop box | Positive samples | Negative samples |
| --- | --- | --- | --- | --- |
| 01889e1d | b01 | 316, 4129, 1468, 5281 | 757 | 5000 |
| 177c9c19 | b02 | 269, 23824, 1421, 24976 | 2329 | 5000 |
| 3acbf287 | b03 | 0, 22625, 909, 23777 | 2618 | 5000 |
| 4e611938 | b04 | 82, 18125, 1234, 19277 | 1862 | 5000 |

| Weights and mode | Mean sigmoid FG | Mean sigmoid BG | Raw PR-AUC | Raw recall | Voted PR-AUC | Voted recall |
| --- | --- | --- | --- | --- | --- | --- |
| ema5_eval | 0.34567091 | 0.16277967 | 0.82174966 | 18.094% | 0.82208893 | 18.464% |
| ema10_eval | 0.13114105 | 0.060335193 | 0.52985739 | 4.481% | 0.52965912 | 4.494% |
| ema10_train | 0.70869766 | 0.026091385 | 0.99104582 | 83.254% | 0.990683 | 83.598% |
| ema10_bn_train_only | 0.70869766 | 0.026091385 | 0.99104582 | 83.254% | 0.990683 | 83.598% |
| raw10_eval | 0.80899914 | 0.0033765204 | 0.99216202 | 83.069% | 0.99070258 | 83.069% |
| raw10_train | 0.83123994 | 0.003859224 | 0.99042051 | 86.439% | 0.98886948 | 86.453% |
| ema10_eval_with_raw10_bn | 0.57532455 | 0.025518856 | 0.98320076 | 63.851% | 0.98284679 | 64.155% |
| raw10_eval_with_ema10_bn | 0.059954222 | 0.0086748648 | 0.46695094 | 3.740% | 0.473748 | 3.780% |
| ema10_eval_bn_refreshed_two_train_crops | 0.66843803 | 0.028869778 | 0.98839693 | 77.597% | 0.9881071 | 77.928% |

| Weights and mode | Min | P10 | P50 | P90 | Max | Std |
| --- | --- | --- | --- | --- | --- | --- |
| ema5_eval | -3.6921692 | -2.0749205 | -1.6687018 | -1.103232 | 1.1255562 | 0.42843175 |
| ema10_eval | -5.8668838 | -3.9780648 | -2.9448614 | -2.1351549 | 1.4131745 | 0.77860055 |
| ema10_train | -6.2130146 | -4.3579068 | -3.8085234 | -2.549089 | 3.9501886 | 1.2559884 |
| ema10_bn_train_only | -6.2130146 | -4.3579068 | -3.8085234 | -2.549089 | 3.9501886 | 1.2559884 |
| raw10_eval | -10.614852 | -7.6646528 | -6.8905487 | -5.8183696 | 8.5616093 | 2.1283758 |
| raw10_train | -10.988238 | -7.6203524 | -6.8962317 | -5.8085142 | 8.5127707 | 2.2055887 |
| ema10_eval_with_raw10_bn | -5.8380766 | -4.2984922 | -3.7972304 | -2.7532824 | 3.4911046 | 1.029257 |
| raw10_eval_with_ema10_bn | -11.513432 | -7.6588176 | -6.5383773 | -3.9127674 | 2.6391687 | 1.5452025 |
| ema10_eval_bn_refreshed_two_train_crops | -6.7550445 | -4.3377059 | -3.7430853 | -2.4795364 | 4.0940309 | 1.2144474 |

## Training shard and loss checks

The complete 5,018-well shard inventory equals the immutable training allowlist and is disjoint from calib_60. The audit opened two training shards and four calibration TIFF/PNG pairs. All sealed cohorts stayed untouched. Grayscale darkness is 255 minus Rec.601 grayscale. Chroma is max(R,G,B) minus min(R,G,B). Background means use in-zone negative pixels. Padding contains no zone, foreground, instance, or offset supervision.

| Well and tile | FG fraction in zone | FG fraction in whole crop | Darkness FG / BG | Chroma FG / BG | Padded white columns |
| --- | --- | --- | --- | --- | --- |
| 0018ca82 / 0000000_00101 | 0.042% | 0.011% | 154.98292 / 19.993792 | 215.14444 / 0.11290596 | 0 |
| 002c9114 / 0019968_00000 | 1.750% | 1.396% | 162.20393 / 27.238013 | 151.23497 / 1.615075 | 174 |

The loss audit uses one raw step-10,000 CPU float32 forward and one backward on the two fixed 768 × 1,024 training crops without augmentation. Gradient norms measure the foreground BCE + Dice objective before clipping. The ratio splits the BCE sum by class. Dice uses a joint denominator. OHEM raises the background contribution on this batch, while the raw saved model with live buffers retains strong foreground separation on the four proxy crops.

| Quantity | Scalar |
| --- | --- |
| unweighted_positive_bce_sum | 7380.87158203125 |
| unweighted_negative_bce_sum | 21160.626953125 |
| hard_negative_unweighted_top5_bce_sum | 20584.837890625 |
| chromatic_or_weak_positive_unweighted_bce_sum | 7309.9296875 |
| ohem_weighted_negative_bce_sum | 31453.046875 |
| chromatic_weak_weighted_positive_bce_sum | 11035.8359375 |
| weighted_negative_positive_bce_ratio | 2.8500828742980957 |
| bce_denominator | 866016.0 |
| normalized_bce | 0.049062468111515045 |
| dice | 0.3925263285636902 |
| negative_pixels | 829122.0 |
| positive_pixels | 11070.0 |
| zone_pixels | 840192.0 |
| difficult_positive_pixels | 10192.0 |
| hard_negative_pixels | 41456.0 |
| FG gradient L2 norm into fg_head | 0.15743809013702315 |
| FG gradient L2 norm into chromatic_skip | 1.0963323055753476 |
| FG gradient L2 norm into hrnet_backbone | 2.4585498490045468 |

## Logged training trajectory

Each loss entry averages the preceding 250 micro-steps. Step 0 and historical gradient norms were unlogged. The trainer invokes gradient clipping and discards the returned norm. Foreground BCE was stable around 0.07 after 5k and Dice loss continued to fall through 9k, even as the gate’s EMA foreground metrics later collapsed.

| Micro-step | FG BCE | FG Dice | Offset | Embedding | LR | Grad norm |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | Unlogged | Unlogged | Unlogged | Unlogged | Unlogged | Unlogged |
| 1000 | 0.29186639 | 0.92517525 | 0.17679352 | 0.21557321 | 0.0001512 | Unlogged |
| 2000 | 0.15723145 | 0.83080757 | 0.10800527 | 0.15230365 | 0.0003 | Unlogged |
| 3000 | 0.10194169 | 0.65622509 | 0.091675438 | 0.14843209 | 0.00029951329 | Unlogged |
| 4000 | 0.08348012 | 0.52109706 | 0.080947563 | 0.13440584 | 0.00029805649 | Unlogged |
| 5000 | 0.070616536 | 0.43425956 | 0.075568587 | 0.12363403 | 0.00029563954 | Unlogged |
| 6000 | 0.069479465 | 0.38170409 | 0.071520545 | 0.10198534 | 0.00029227896 | Unlogged |
| 7000 | 0.073330961 | 0.35961396 | 0.069042854 | 0.093284458 | 0.0002879977 | Unlogged |
| 8000 | 0.068427041 | 0.33717194 | 0.066210486 | 0.097684778 | 0.00028282501 | Unlogged |
| 9000 | 0.068611473 | 0.32165548 | 0.063232012 | 0.084021382 | 0.00027679622 | Unlogged |
| 10000 | 0.068729259 | 0.32338807 | 0.063326754 | 0.087309659 | 0.00026995252 | Unlogged |

## Provenance

| Artifact | SHA-256 |
| --- | --- |
| stage1-ema-05000.pt | cd1a263f5558a9ff319979f99e22916762b425249c156d58995f6ffe3fef32ce |
| stage1-ema-10000.pt | f272dea5bbe3350aaa16aaab8c592f99f47d349c84999db734f983f159781433 |
| Raw step-10,000 model export | 84dac7fd60fe3edad840e68a42d1e08237ca29f8608f21511eca0cdab18fb319 |
| Step-10,000 resume checkpoint | 324f8b6326639c431b30a51349df523879cb7df2fb49b792639dd52e9e6d234b |
| Pretrained bootstrap | 51e609b46cdb9f7e0fca9cdf4e35ffe3c7608b32def14d4d60e0948718e9c22e |

Runpod a2kx5avwo3xd15 opened at 2026-12-04T08:13:37.165Z for artifact retrieval and confirmed EXITED at 2026-12-04T08:14:35.780Z. The retrieval used 58 seconds of pod runtime. The diagnostic ran on the Mac. A new training run requires DS Lead approval.
