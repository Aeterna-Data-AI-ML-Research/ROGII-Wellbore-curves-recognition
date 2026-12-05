# ROGII Phase 1C report

Phase 1C was explicitly approved after Phase 1B. The comparisons use the archived 80-well control and Phase 1B-1 scores. ConvNeXt v1 was not re-evaluated on Tier 1. All v2 model selection used the fixed 60 calibration wells.

## Results

Standalone v2 scored **0.78629** on 80 Tier 1 wells, against **0.77294** for the control. The paired gain was **+0.01335** with a 95% CI of **[-0.00135, +0.02804]** and **0** empty-well regressions. The confidence requirement was not met.

The hybrid scored **0.73768** out of fold on calibration, a delta of **-0.02742** against standalone v2. The Tier 1 entry requirement was **+0.00500**.

## Data scope and integrity

| Scope | Wells | Access |
| --- | --- | --- |
| Backbone training | 5,018 | Training tiles and corresponding polyline labels |
| Calib 60 | 60 | Proxy diagnostics, vote and graph sweeps, grouped section-filter fitting |
| Tier 1 | 80 | One evaluation per frozen finalist |
| Phase 2 linker fit | 223 | Sealed. No well data accessed |
| Untouched reserve | 117 | Sealed. No well data accessed |
| Batch-12 lockbox | 35 | Sealed. No well data accessed |

| Artifact | SHA-256 |
| --- | --- |
| Immutable split | 54faca5ec6ccbcd9f3f7188c21988596c764846445122dd805c4eefc696115d8 |
| Linker partition | 6646003a10b31cc6058319de55d688c7bdd2174661b5e748eaa804321686dd32 |
| Warm-start v1 EMA | a54bf4af6bd91d75ae8f9fb1e67336bf9e1c25a3257915f4e82e871e9879f021 |
| Archived ResNet control | 37d2af42466c24ef037080a34cb9df34a5cf3f3df7c1f88cbb61be55d01ec8c2 |

## Training and fixed-well diagnostics

The foreground loss uses BCE plus Dice against the nonzero PNG mask. Offset targets point to the nearest one-pixel line within 12 native pixels. The offset loss weights pixels near two distinct lines by 1.5. The discriminative embedding loss uses Euclidean margins 0.15 and 0.85 with triple push weights for distinct in-zone curve pairs within 24 pixels.

| CUDA gradient test | Nonzero in-zone | Nonzero outside zone |
| --- | --- | --- |
| fg | 1024 | 0 |
| emb | 16384 | 0 |
| offset | 1600 | 0 |

The synthetic copy-paste test verified the new identity, edited ink, and updated zone-masked targets.

| Crop height | Without paste, s/batch | With paste, s/batch | Loading slowdown |
| --- | --- | --- | --- |
| 768 | 0.09128 | 0.10175 | +11.5% |
| 1536 | 0.10288 | 0.12154 | +18.1% |

Training copy-paste enabled. Faint-ink attenuation probability 15%.

| Checkpoint | Crop | Micro-steps | Optimizer steps | Elapsed hours | SHA-256 |
| --- | --- | --- | --- | --- | --- |
| stage1_ema.pt | 768×512 | 40000 | 10000 | 3.423 | efe4875877e705ab7dabc5203d3219d34e2896ccd359b3ac380f75013599e8a7 |
| convnext_v2_ema.pt | 1536×512 | 20000 | 5000 | 3.467 | db65a37c232d554a989d3c26de66de5a503000b8f2e5da958dc8f37c9fbfac9e |

![Training losses and fixed-well proxy trajectory](../runs/phase1c/training-curves.png)

| Stage | Micro-step | Fixed crops | Voted FG PR-AUC | Recall at 128 | Labeled touch AUROC | Labeled gap AUROC | Graph touch AUROC | Graph gap AUROC | Touch Diff p10/Same p50 | Gap Diff p10/Same p50 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 36 | 0.99080 | 89.95% | 0.90059 | 0.44469 | 0.89192 | 0.86882 | 0.394/0.200 | 0.519/0.377 |
| 1 | 5000 | 36 | 0.98856 | 90.85% | 0.90300 | 0.50693 | 0.89514 | 0.86435 | 0.321/0.134 | 0.429/0.292 |
| 1 | 10000 | 36 | 0.98851 | 91.30% | 0.90984 | 0.49755 | 0.90031 | 0.86231 | 0.296/0.116 | 0.384/0.272 |
| 1 | 15000 | 36 | 0.98898 | 91.23% | 0.91330 | 0.49499 | 0.91113 | 0.86201 | 0.289/0.103 | 0.371/0.262 |
| 1 | 20000 | 36 | 0.98901 | 91.34% | 0.91586 | 0.47368 | 0.91277 | 0.87758 | 0.281/0.100 | 0.391/0.228 |
| 1 | 25000 | 36 | 0.98968 | 91.30% | 0.91691 | 0.48050 | 0.91117 | 0.88310 | 0.292/0.102 | 0.385/0.223 |
| 1 | 30000 | 36 | 0.98981 | 91.36% | 0.92094 | 0.49329 | 0.91544 | 0.88231 | 0.289/0.102 | 0.390/0.237 |
| 1 | 35000 | 36 | 0.99000 | 91.07% | 0.92180 | 0.50352 | 0.91653 | 0.88051 | 0.285/0.105 | 0.395/0.238 |
| 1 | 40000 | 36 | 0.98938 | 90.83% | 0.92134 | 0.48988 | 0.91874 | 0.88723 | 0.284/0.100 | 0.392/0.230 |
| 2 | 5000 | 36 | 0.99030 | 90.84% | 0.92136 | 0.51566 | 0.91901 | 0.88424 | 0.267/0.101 | 0.388/0.232 |
| 2 | 10000 | 36 | 0.98962 | 90.55% | 0.92090 | 0.50821 | 0.92901 | 0.89361 | 0.281/0.094 | 0.412/0.227 |
| 2 | 15000 | 36 | 0.98895 | 90.34% | 0.91954 | 0.50629 | 0.92878 | 0.88445 | 0.266/0.090 | 0.395/0.231 |
| 2 | 20000 | 36 | 0.98855 | 89.96% | 0.91869 | 0.52185 | 0.92611 | 0.87477 | 0.259/0.092 | 0.379/0.224 |

The 12-well proxy uses fixed crops. The full-well calibration audit gives the directly comparable Phase 1B representation measures.

## Calibration on calib_60

Voting policy selected from the foreground PR-AUC sweep. Blend **0.25**, Gaussian sigma **1.25**.

| Blend | Sigma | PR-AUC | Threshold / 255 | Vertex recall | Background FPR |
| --- | --- | --- | --- | --- | --- |
| 0.0 | 0.0 | 0.99309 | 64 | 92.98% | 0.30% |
| 0.0 | 0.0 | 0.99309 | 80 | 92.62% | 0.29% |
| 0.0 | 0.0 | 0.99309 | 96 | 92.30% | 0.29% |
| 0.0 | 0.0 | 0.99309 | 112 | 92.00% | 0.28% |
| 0.0 | 0.0 | 0.99309 | 128 | 91.69% | 0.27% |
| 0.25 | 0.0 | 0.99452 | 64 | 92.98% | 0.30% |
| 0.25 | 0.0 | 0.99452 | 80 | 92.62% | 0.29% |
| 0.25 | 0.0 | 0.99452 | 96 | 92.30% | 0.29% |
| 0.25 | 0.0 | 0.99452 | 112 | 92.00% | 0.28% |
| 0.25 | 0.0 | 0.99452 | 128 | 91.69% | 0.27% |
| 0.5 | 0.0 | 0.99155 | 64 | 92.98% | 0.30% |
| 0.5 | 0.0 | 0.99155 | 80 | 92.62% | 0.29% |
| 0.5 | 0.0 | 0.99155 | 96 | 92.30% | 0.29% |
| 0.5 | 0.0 | 0.99155 | 112 | 92.00% | 0.28% |
| 0.5 | 0.0 | 0.99155 | 128 | 91.69% | 0.27% |
| 0.75 | 0.0 | 0.99166 | 64 | 92.98% | 0.30% |
| 0.75 | 0.0 | 0.99166 | 80 | 92.62% | 0.29% |
| 0.75 | 0.0 | 0.99166 | 96 | 92.30% | 0.29% |
| 0.75 | 0.0 | 0.99166 | 112 | 92.00% | 0.28% |
| 0.75 | 0.0 | 0.99166 | 128 | 91.69% | 0.27% |
| 0.25 | 0.75 | 0.99455 | 64 | 92.98% | 0.30% |
| 0.25 | 0.75 | 0.99455 | 80 | 92.62% | 0.29% |
| 0.25 | 0.75 | 0.99455 | 96 | 92.30% | 0.29% |
| 0.25 | 0.75 | 0.99455 | 112 | 92.00% | 0.28% |
| 0.25 | 0.75 | 0.99455 | 128 | 91.69% | 0.27% |
| 0.5 | 0.75 | 0.99179 | 64 | 92.98% | 0.30% |
| 0.5 | 0.75 | 0.99179 | 80 | 92.62% | 0.29% |
| 0.5 | 0.75 | 0.99179 | 96 | 92.30% | 0.29% |
| 0.5 | 0.75 | 0.99179 | 112 | 92.00% | 0.28% |
| 0.5 | 0.75 | 0.99179 | 128 | 91.69% | 0.27% |
| 0.75 | 0.75 | 0.99213 | 64 | 92.98% | 0.30% |
| 0.75 | 0.75 | 0.99213 | 80 | 92.63% | 0.29% |
| 0.75 | 0.75 | 0.99213 | 96 | 92.30% | 0.29% |
| 0.75 | 0.75 | 0.99213 | 112 | 92.00% | 0.28% |
| 0.75 | 0.75 | 0.99213 | 128 | 91.69% | 0.27% |
| 0.25 | 1.25 | 0.99463 | 64 | 93.58% | 0.32% |
| 0.25 | 1.25 | 0.99463 | 80 | 93.10% | 0.31% |
| 0.25 | 1.25 | 0.99463 | 96 | 92.70% | 0.30% |
| 0.25 | 1.25 | 0.99463 | 112 | 92.34% | 0.29% |
| 0.25 | 1.25 | 0.99463 | 128 | 91.99% | 0.28% |
| 0.5 | 1.25 | 0.99284 | 64 | 94.25% | 0.36% |
| 0.5 | 1.25 | 0.99284 | 80 | 93.78% | 0.34% |
| 0.5 | 1.25 | 0.99284 | 96 | 93.38% | 0.33% |
| 0.5 | 1.25 | 0.99284 | 112 | 92.96% | 0.31% |
| 0.5 | 1.25 | 0.99284 | 128 | 92.49% | 0.29% |
| 0.75 | 1.25 | 0.99304 | 64 | 94.59% | 0.39% |
| 0.75 | 1.25 | 0.99304 | 80 | 94.24% | 0.37% |
| 0.75 | 1.25 | 0.99304 | 96 | 93.84% | 0.35% |
| 0.75 | 1.25 | 0.99304 | 112 | 93.47% | 0.33% |
| 0.75 | 1.25 | 0.99304 | 128 | 93.13% | 0.32% |

| Probe | Link | AUROC | Same p10/50/90 | Diff p10/50/90 | Youden cutoff | F1 cutoff |
| --- | --- | --- | --- | --- | --- | --- |
| annotation | touch | 0.91010 | 0.034/0.090/0.335 | 0.148/0.834/1.310 | 0.29751 | 0.49243 |
| annotation | gap | 0.81409 | 0.103/0.292/0.805 | 0.301/0.812/1.248 | 0.47385 | 0.82407 |
| graph | touch | 0.87506 | 0.051/0.188/0.553 | 0.318/0.601/0.860 | 0.37784 | 0.53908 |
| graph | gap | 0.88830 | 0.087/0.257/0.690 | 0.412/0.839/1.185 | 0.53648 | 0.67254 |

At 128/255, raw recall **91.69%**, selected voted recall **91.99%**, and best tested recall **93.13%**. The control recall benchmark is **93.86%**.

Phase 1B graph-component touch AUROC **0.8493** and gap AUROC **0.8770**.

### Standalone graph sweep

| FG threshold | Cutoff scale | Control embedding weight | Curve-PQ | Matched/window | Missed/window | Extra/window |
| --- | --- | --- | --- | --- | --- | --- |
| 80 | 0.95 | 0.0 | 0.75728 | 2.67399 | 1.79974 | 0.54537 |
| 80 | 1.15 | 0.0 | 0.76380 | 2.72274 | 1.75099 | 0.55688 |
| 80 | 1.3 | 0.0 | 0.76233 | 2.70589 | 1.76784 | 0.55070 |
| 80 | 1.45 | 0.0 | 0.76146 | 2.70405 | 1.76968 | 0.54715 |
| 96 | 0.95 | 0.0 | 0.75692 | 2.68751 | 1.78622 | 0.55789 |
| 96 | 1.15 | 0.0 | 0.76293 | 2.72176 | 1.75197 | 0.54329 |
| 96 | 1.3 | 0.0 | 0.76309 | 2.72519 | 1.74854 | 0.55431 |
| 96 | 1.45 | 0.0 | 0.76296 | 2.71437 | 1.75937 | 0.53755 |
| 112 | 0.95 | 0.0 | 0.75545 | 2.68033 | 1.79341 | 0.56039 |
| 112 | 1.15 | 0.0 | 0.76407 | 2.71506 | 1.75868 | 0.52262 |
| 112 | 1.3 | 0.0 | 0.76379 | 2.71404 | 1.75970 | 0.51051 |
| 112 | 1.45 | 0.0 | 0.76248 | 2.71055 | 1.76318 | 0.51450 |
| 128 | 0.95 | 0.0 | 0.75630 | 2.68941 | 1.78432 | 0.55394 |
| 128 | 1.15 | 0.0 | 0.76357 | 2.73191 | 1.74182 | 0.53555 |
| 128 | 1.3 | 0.0 | 0.76321 | 2.72799 | 1.74574 | 0.53432 |
| 128 | 1.45 | 0.0 | 0.76110 | 2.72072 | 1.75301 | 0.52238 |

| OOF cutoff | Curve-PQ | Minimum coverage | Whole-well match collapses | Empty wells |
| --- | --- | --- | --- | --- |
| 0.0 | 0.71436 | 100.00% | 0 | 0 |
| 0.2 | 0.76235 | 94.80% | 0 | 0 |
| 0.25 | 0.76379 | 94.80% | 0 | 0 |
| 0.3 | 0.76471 | 94.80% | 0 | 0 |
| 0.35 | 0.76474 | 92.57% | 0 | 0 |
| 0.4 | 0.76509 | 92.57% | 0 | 0 |
| 0.45 | 0.76506 | 92.57% | 0 | 0 |
| 0.5 | 0.76427 | 92.57% | 0 | 0 |

Frozen standalone SHA-256 **5c536a91de4756307fe6ab9ae95ba5939c79ae5f35c6ffc8ce6f1bb03e5dc19b**. Section cutoff **0.4** with an 80% 50-row coverage floor.

Selected foreground threshold **112/255** and Euclidean scale **1.15×** Youden. The scale was interior to the evaluated grid.

### Hybrid graph sweep

| FG threshold | Cutoff scale | Control embedding weight | Curve-PQ | Matched/window | Missed/window | Extra/window |
| --- | --- | --- | --- | --- | --- | --- |
| 112 | 1.15 | 0.0 | 0.76142 | 2.79159 | 1.68214 | 0.69600 |
| 112 | 1.15 | 0.25 | 0.76300 | 2.80040 | 1.67333 | 0.68003 |
| 112 | 1.15 | 0.4 | 0.76452 | 2.81130 | 1.66243 | 0.68992 |

| OOF cutoff | Curve-PQ | Minimum coverage | Whole-well match collapses | Empty wells |
| --- | --- | --- | --- | --- |
| 0.0 | 0.69479 | 100.00% | 0 | 0 |
| 0.2 | 0.75071 | 86.43% | 1 | 0 |
| 0.25 | 0.75448 | 86.43% | 1 | 0 |
| 0.3 | 0.75641 | 86.43% | 1 | 0 |
| 0.35 | 0.75463 | 80.90% | 1 | 0 |
| 0.4 | 0.75319 | 80.90% | 1 | 0 |
| 0.45 | 0.75183 | 80.90% | 1 | 0 |
| 0.5 | 0.75748 | 80.90% | 1 | 0 |
| 0.05 | 0.73768 | 97.31% | 0 | 0 |
| 0.1 | 0.74333 | 97.31% | 1 | 0 |
| 0.15 | 0.74712 | 97.31% | 1 | 0 |
| 0.175 | 0.74897 | 96.98% | 1 | 0 |

Hybrid OOF delta **-0.02742** versus standalone, with a **+0.00500** minimum. Tier 1 hybrid skipped.

## Tier 1 paired evaluation

### Standalone ConvNeXt v2

| Model | Curve-PQ | Matched/window | Missed/window | Extra/window | Empty |
| --- | --- | --- | --- | --- | --- |
| Control | 0.77294 | 3.00782 | 1.78434 | 0.46934 | 0 |
| Phase 1B-1 ConvNeXt v1 | 0.77395 | 3.09694 | 1.69522 | 0.54388 | 0 |
| Phase 1C ConvNeXt v2 | 0.78629 | 3.06973 | 1.72243 | 0.36291 | 0 |

Paired delta **+0.01335**. Batch-stratified 95% CI **[-0.00135, +0.02804]** from **20,000** resamples. Wins/losses/ties **51/29/0**. Empty-well regressions **0**. Tier 1 gate **failed**.

| Batch | Wells | Control PQ | Phase 1B-1 PQ | Phase 1C PQ | v2 minus control |
| --- | --- | --- | --- | --- | --- |
| b01 | 7 | 0.78902 | 0.78251 | 0.77954 | -0.00948 |
| b02 | 8 | 0.85069 | 0.84183 | 0.83386 | -0.01683 |
| b03 | 7 | 0.75376 | 0.78502 | 0.79481 | +0.04106 |
| b04 | 7 | 0.68488 | 0.69836 | 0.72563 | +0.04075 |
| b05 | 7 | 0.77340 | 0.75878 | 0.79660 | +0.02320 |
| b06 | 8 | 0.83762 | 0.83443 | 0.84195 | +0.00433 |
| b07 | 7 | 0.77675 | 0.82651 | 0.84148 | +0.06473 |
| b08 | 7 | 0.73002 | 0.72360 | 0.71616 | -0.01386 |
| b09 | 7 | 0.65250 | 0.62393 | 0.63427 | -0.01823 |
| b10 | 8 | 0.83256 | 0.81874 | 0.84412 | +0.01155 |
| b11 | 7 | 0.79225 | 0.79495 | 0.81779 | +0.02554 |

| Model | Crossings retained | Inconsistent | Unresolved | Miss | Merged | Duplicate | Gap retained | Inconsistent | Unresolved |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Control | 568 | 20 | 7153 | 6552 | 137 | 0 | 1577 | 39 | 4073 |
| Phase 1B-1 | 1063 | 79 | 6599 | 5243 | 767 | 0 | 2313 | 157 | 3219 |
| Phase 1C | 1137 | 56 | 6548 | 5507 | 629 | 0 | 2292 | 138 | 3259 |

## Kaggle and Runpod

No candidate qualified for Kaggle test inference. Test GPU spend **$0.00**. Official public benchmark **0.7535**, submission **59253722**. Phase 2 remained sealed.

Runpod **qr7opskyhmfa9m** status **EXITED**. NVIDIA RTX PRO 4000 Blackwell, CUDA PyTorch image **runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404**, existing 55 GB workspace mounted at /workspace. Quoted combined rate **$0.578/hour**.

Provider stop read-back at **2026-12-03T18:37:58Z**. Observed elapsed time **9.563104 hours**.

Runpod had posted **8.812316 billable pod hours** and **$5.0476** as of **2026-12-03T18:54:59Z**, including **$5.0230** for GPU and **$0.0245** for container disk. The posted amount may update.

Estimated cost through shutdown at the quoted combined rate **$5.5275**. This estimate uses elapsed time and includes shared storage at the quoted rate.

The shared 55 GB volume had **$0.0481** posted for the billed buckets from **2026-12-03T09:00:00Z** through **2026-12-03T18:00:00Z**. The volume is retained and billed separately from the pod.

Host memory pressure interrupted the six-worker hybrid calibration pass. It resumed with three workers from complete, unchanged per-well calibration records. The standalone Tier 1 gate was already finalized and its predictions were reused only through the recorded score artifacts.
