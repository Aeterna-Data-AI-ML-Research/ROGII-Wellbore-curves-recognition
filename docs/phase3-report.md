# Phase 3A · HRNet-W32 chromatic backbone

## Frozen ConvNeXt v2 control

Kaggle submission **59322094** scored **0.7771**. The team ranked **80 of 272**, 0.1181 behind eighth and 0.1258 behind first. The same frozen control scored **0.78629** on Tier 1 and **0.76509** in five calibration folds. [Track A/B report](track-a-b-report.md) · [Kaggle leaderboard](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/leaderboard)

| Verified artifact | SHA-256 |
| --- | --- |
| Immutable split | `54faca5ec6ccbcd9f3f7188c21988596c764846445122dd805c4eefc696115d8` |
| Linker partition | `6646003a10b31cc6058319de55d688c7bdd2174661b5e748eaa804321686dd32` |
| ConvNeXt v2 EMA | `db65a37c232d554a989d3c26de66de5a503000b8f2e5da958dc8f37c9fbfac9e` |
| Frozen graph and filter | `5c536a91de4756307fe6ab9ae95ba5939c79ae5f35c6ffc8ce6f1bb03e5dc19b` |
| Official v2 ZIP | `984285e6ea04f0722b594438b8d2f7c410ef930b0645d5a40a0e34a51a7eb788` |

## Data scope and native-width shards

Training uses 5,018 allowlisted wells. Calibration and threshold selection use the 60 calibration wells. The eligible frozen models can be evaluated once on the 80 Tier 1 wells. The 223 linker-fit wells, 117 untouched reserve wells and 35 batch-12 lockbox wells were kept sealed.

The shard pilot built 455 native crops from 24 training wells. Native width is 1,024 pixels. A 1,536-row lossless crop supports either training height. Narrow scans are padded white and the padding is outside all loss masks.

The full set contains **5,018 wells** and **112,977 crops**, occupying **10.74 GB** of the **23.0 GB** shard allowance. Tile count scales with annotated height and caps at 64 per well. Selection and per-well sampling raise the weight of chromatic ink and shared centerline pixels.

Synthetic crossing augmentation composites a real donor trace in the recipient annotation zone. Shared ink keeps foreground supervision and both centerlines for offset supervision. Ambiguous pasted pixels have no instance ID. Training uses mild HSV jitter and 15% faint-ink attenuation.

## CUDA checks and training

The backbone uses pretrained RGB HRNet-W32 features, a 24-channel stride-1 and 32-channel stride-2 chromatic stem, and a stride-4 vertical BiGRU. Foreground BCE gives extra weight to weak and chromatic true ink and mines the hardest 5% of in-zone background pixels. Dice, DeepFlux offsets and unit-sphere embeddings retain the Phase 1C target definitions. [Pretrained HRNet-W32 checkpoint](https://huggingface.co/timm/hrnet_w32.ms_in1k)

| Head | Maximum absolute gradient outside zone | Nonzero gradients inside zone |
| --- | --- | --- |
| fg | 0.0 | 2700 |
| offset | 0.0 | 5400 |
| emb | 0.0 | 43200 |

| Training crop | Seconds per micro-step | Peak reserved VRAM | Projected hours |
| --- | --- | --- | --- |
| 768 × 1024 | 0.199 | 5.84 GB | 2.21 |
| 1536 × 1024 | 0.279 | 11.18 GB | 1.55 |

The measured pilot uses 2 crops per micro-step and 8 accumulated steps. Projected training time was 3.76 hours. The $20 GPU cap applies to the full run including remaining sharding and evaluation.

| Stage | Micro-step | Recall @128 | Graph-touch AUROC | EMA SHA-256 |
| --- | --- | --- | --- | --- |
| 1 | 5,000 | 0.26719 | 0.65137 | `cd1a263f5558a9ff319979f99e22916762b425249c156d58995f6ffe3fef32ce` |
| 1 | 10,000 | 0.03550 | 0.81721 | `f272dea5bbe3350aaa16aaab8c592f99f47d349c84999db734f983f159781433` |

At step 10,000 the run stops if recall@128 falls below 0.820, touch AUROC falls below 0.800, or both FG PR-AUC and touch AUROC decline against the step-5,000 values. At step 20,000 the floors are 0.870 and 0.855. The revised floors account for the new decoder, BiGRU, and embedding head starting without the ConvNeXt v1 warm-start.

The fixed 12-well gate at step 10,000 **FAILED** with recall@128 **0.0355**, graph-touch AUROC **0.8172**, and FG PR-AUC **0.6081**.

Stop conditions observed were Recall@128 below floor.

## Calibration and Tier 1

The registered Stage 1 kill gate ended Phase 3A before checkpoint selection or Tier 1 evaluation.

## Runpod and handoff

In the original attempt, the supervisor, watchdog, and shard builder exited before writing a terminal state or shutdown request. The container recorded zero OOM kills.

The Runpod network volume returned `Disk quota exceeded` on both a small file transfer and report creation. The shard directory held 16 empty partial files. The volume quota prevented writing a report there, so this report was saved locally before stopping the pod.

Runpod confirmed pod `l1shrmyyg5dqal` was **EXITED** at 2026-12-04T03:03:44Z. At 2026-12-04T03:03:44Z, Runpod posted 1.477018 GPU hours and **$0.841900** in GPU charges. Posted pod total including container disk was **$0.848567**. Phase 3B requires DS lead approval.

Runpod volume `frdqygv5fj` grew from **55 to 90 GB** in place. Pod `a2kx5avwo3xd15` resumed the workflow at **$0.57/hour**. The watchdog, process locks, and stop client run on the container disk. The estimate reserves 2.5 GPU hours for the original attempt under the $20 cap.

Quota fault-injection tests exercise the stop request with a full volume and failed receipts. Runpod authentication and pod identity were verified separately against the running pod.

The recorded outcome is **registered Stage 1 gate failed**. This pod ran for **1.306233 hours** through report generation. Total estimated Phase 3A GPU charges were **$2.1696**. Provider billing and the pod status are recorded separately.

Runpod confirmed the replacement pod `a2kx5avwo3xd15` was **EXITED** at 2026-12-04T07:55:22+00:00. The run stopped at the 10,000-step gate. The 20,000-step gate, Stage 2, calibration, and Tier 1 evaluation were not reached.
