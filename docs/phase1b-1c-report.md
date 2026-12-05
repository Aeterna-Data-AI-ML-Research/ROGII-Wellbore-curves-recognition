# ROGII Phase 1B and 1C report

The control is Kaggle submission 59253722 with public Curve-PQ **0.7535**. On the fixed 80-well Tier 1 evaluation it scores **0.77294** and misses **1.784** curves per scored window. All paired assessments use official Curve-PQ and 1,600-row windows.

## Data and artifact integrity

| Cohort | Wells | Scope |
| --- | --- | --- |
| calib_60 | 60 | Previously used recovery wells, sampled 5–6 per batch from b01–b11 |
| phase2_linker_fit | 223 | Reserved for later linker fitting. 181 earlier exposures and 42 recovery wells |
| untouched_reserve_117 | 117 | Sealed wells with zero recorded exposure |
| Batch-12 lockbox | 35 | Sealed |
| tier1_80 | 80 | Paired score after each candidate freezes |
| Backbone train | 5018 | Original ConvNeXt training wells |

| Artifact | SHA-256 |
| --- | --- |
| Linker partition | 6646003a10b31cc6058319de55d688c7bdd2174661b5e748eaa804321686dd32 |
| Original split | 54faca5ec6ccbcd9f3f7188c21988596c764846445122dd805c4eefc696115d8 |
| ConvNeXt v1 EMA | a54bf4af6bd91d75ae8f9fb1e67336bf9e1c25a3257915f4e82e871e9879f021 |
| ResNet control | 37d2af42466c24ef037080a34cb9df34a5cf3f3df7c1f88cbb61be55d01ec8c2 |

Both earlier post-hoc section restoration policies failed confirmation with deltas of −0.01929 and −0.00369. This experiment calibrates foreground detection, embedding links and section validity inside the graph.

## Task 1. Diagnostics on calib_60

| Batch | Wells | Vertices | Zero PNG pixels | Zero share |
| --- | --- | --- | --- | --- |
| all | 60 | 2,966,502 | 7 | 0.000236% |
| b01 | 5 | 183,264 | 1 | 0.000546% |
| b02 | 6 | 531,160 | 0 | 0.000000% |
| b03 | 5 | 318,414 | 1 | 0.000314% |
| b04 | 6 | 288,849 | 0 | 0.000000% |
| b05 | 5 | 322,112 | 0 | 0.000000% |
| b06 | 6 | 183,674 | 1 | 0.000544% |
| b07 | 5 | 306,961 | 0 | 0.000000% |
| b08 | 6 | 201,867 | 2 | 0.000991% |
| b09 | 5 | 72,550 | 0 | 0.000000% |
| b10 | 6 | 269,898 | 0 | 0.000000% |
| b11 | 5 | 287,753 | 2 | 0.000695% |

The zero-mask share is below 2%. ConvNeXt v2 keeps PNG foreground supervision and uses the one-pixel polylines for DeepFlux targets.

| Model | PR-AUC | Average precision | Vertex p10 | Vertex p25 | Vertex median |
| --- | --- | --- | --- | --- | --- |
| control | 0.99410 | 0.99010 | 0.74902 | 0.96471 | 0.99216 |
| convnext | 0.99323 | 0.98762 | 0.76863 | 0.98431 | 0.99608 |

| Model | Threshold / 255 | Vertex recall | Background FPR |
| --- | --- | --- | --- |
| control | 64 | 96.01% | 0.57% |
| control | 80 | 95.54% | 0.52% |
| control | 96 | 95.06% | 0.49% |
| control | 112 | 94.52% | 0.46% |
| control | 128 | 93.86% | 0.42% |
| convnext | 64 | 93.57% | 0.37% |
| convnext | 80 | 93.19% | 0.36% |
| convnext | 96 | 92.83% | 0.34% |
| convnext | 112 | 92.47% | 0.33% |
| convnext | 128 | 92.10% | 0.32% |

Foreground scores use annotated-zone vertices and sampled zero-mask background over four pixels from annotations. PR metrics reflect the sampled class mix.

### Annotation probes

| Embedding | Link | Same/different pairs | Same p10/50/90 | Different p10/50/90 | Youden cutoff | F1 cutoff | AUROC | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| control | touch | 25,026/14,356 | 0.111/0.295/0.942 | 0.431/2.400/3.974 | 0.8865 | 1.3497 | 0.9085 | labeled probes |
| control | gap | 8,258/6,090 | 0.246/0.712/2.152 | 0.812/2.270/3.849 | 1.2950 | 2.2549 | 0.8363 | labeled probes |
| 0.0 | touch | 25,026/14,356 | 0.073/0.193/0.551 | 0.234/1.121/1.610 | 0.4975 | 0.7034 | 0.8889 | labeled probes |
| 0.0 | gap | 8,258/6,090 | 0.180/0.487/1.209 | 0.463/1.149/1.588 | 0.8007 | 1.1979 | 0.7993 | labeled probes |
| 0.25 | touch | 25,026/14,356 | 0.070/0.184/0.544 | 0.252/1.144/1.604 | 0.5121 | 0.7262 | 0.9022 | labeled probes |
| 0.25 | gap | 8,258/6,090 | 0.180/0.455/1.165 | 0.477/1.159/1.564 | 0.7440 | 1.1491 | 0.8165 | labeled probes |
| 0.4 | touch | 25,026/14,356 | 0.068/0.175/0.532 | 0.247/1.150/1.615 | 0.4529 | 0.7106 | 0.9060 | labeled probes |
| 0.4 | gap | 8,258/6,090 | 0.176/0.430/1.138 | 0.455/1.148/1.569 | 0.6788 | 1.1100 | 0.8221 | labeled probes |
| 0.5 | touch | 25,026/14,356 | 0.065/0.168/0.523 | 0.243/1.148/1.629 | 0.4681 | 0.7138 | 0.9078 | labeled probes |
| 0.5 | gap | 8,258/6,090 | 0.170/0.411/1.121 | 0.438/1.138/1.579 | 0.6534 | 1.0689 | 0.8244 | labeled probes |

### Graph-component probes

| Embedding | Link | Same/different pairs | Same p10/50/90 | Different p10/50/90 | Youden cutoff | F1 cutoff | AUROC | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| legacy | touch | 203,213/93,301 | 0.114/0.336/1.427 | 0.873/1.759/2.542 | 0.8170 | 1.4506 | 0.9145 | graph_chain_mean |
| legacy | gap | 232,992/156,169 | 0.196/0.518/1.830 | 1.078/2.676/3.783 | 1.4045 | 1.9507 | 0.9136 | graph_chain_mean |
| 0.0 | touch | 111,366/89,335 | 0.104/0.317/0.744 | 0.416/0.769/1.086 | 0.5008 | 0.7189 | 0.8493 | graph_chain_mean |
| 0.0 | gap | 173,585/137,909 | 0.158/0.416/0.931 | 0.560/1.094/1.476 | 0.7320 | 0.9139 | 0.8770 | graph_chain_mean |
| 0.25 | touch | 111,366/89,335 | 0.103/0.315/0.739 | 0.421/0.768/1.077 | 0.5176 | 0.7267 | 0.8525 | graph_chain_mean |
| 0.25 | gap | 173,585/137,909 | 0.155/0.400/0.909 | 0.564/1.103/1.480 | 0.7413 | 0.9162 | 0.8847 | graph_chain_mean |
| 0.4 | touch | 111,366/89,335 | 0.099/0.308/0.736 | 0.418/0.765/1.078 | 0.5202 | 0.7251 | 0.8518 | graph_chain_mean |
| 0.4 | gap | 173,585/137,909 | 0.149/0.385/0.901 | 0.558/1.103/1.490 | 0.7369 | 0.9216 | 0.8865 | graph_chain_mean |
| 0.5 | touch | 111,366/89,335 | 0.096/0.302/0.736 | 0.415/0.761/1.082 | 0.5042 | 0.7189 | 0.8504 | graph_chain_mean |
| 0.5 | gap | 173,585/137,909 | 0.144/0.373/0.895 | 0.550/1.100/1.503 | 0.7244 | 0.9200 | 0.8867 | graph_chain_mean |

| Legacy graph | Retained | Inconsistent | Unresolved | Miss | Merged | Duplicate | Other |
| --- | --- | --- | --- | --- | --- | --- | --- |
| control | 477 | 55 | 4548 | 4127 | 64 | 0 | 357 |
| convnext_legacy_graph | 653 | 83 | 4344 | 3379 | 622 | 0 | 343 |

Grouped out-of-fold logistic FG average precision **0.98757**. Control **0.98749**, ConvNeXt **0.98400**, max **0.98804**. Complementary-signal condition **passed**.

Hybrid calibration sampled **2,400,000** pixels across all 60 annotated-zone unions. PNG foreground prevalence **2.42%**. Grouped logistic Brier **0.00954** versus max Brier **0.01463**.

## Task 2. Standalone graph recalibration

Frozen FG threshold **80/255**, touching cutoff **0.5759**, gap cutoff **0.8417**, FG map **convnext**, control embedding weight **0.0**, fivefold section cutoff **0.25**.

| Section cutoff | Calib OOF Curve-PQ | Whole-well match collapses |
| --- | --- | --- |
| 0 | 0.69723 | 0 |
| 0.25 | 0.75219 | 0 |
| 0.35 | 0.75020 | 0 |
| 0.4 | 0.74857 | 1 |
| 0.45 | 0.74924 | 1 |
| 0.5 | 0.74679 | 1 |
| 0.6 | 0.73774 | 1 |
| 0.7 | 0.72078 | 1 |

| FG | Threshold / 255 | Control weight | Scale | Curve-PQ | Matched | Missed | Extra |
| --- | --- | --- | --- | --- | --- | --- | --- |
| convnext | 64 | 0.0 | 0.85 | 0.74321 | 2.61077 | 1.86296 | 0.57962 |
| convnext | 64 | 0.0 | 1.0 | 0.75176 | 2.66762 | 1.80611 | 0.58003 |
| convnext | 64 | 0.0 | 1.15 | 0.75754 | 2.68846 | 1.78528 | 0.57124 |
| convnext | 80 | 0.0 | 0.85 | 0.74457 | 2.60435 | 1.86938 | 0.57809 |
| convnext | 80 | 0.0 | 1.0 | 0.75404 | 2.66446 | 1.80927 | 0.58600 |
| convnext | 80 | 0.0 | 1.15 | 0.75887 | 2.68946 | 1.78427 | 0.57326 |
| convnext | 96 | 0.0 | 0.85 | 0.74635 | 2.60953 | 1.86420 | 0.57144 |
| convnext | 96 | 0.0 | 1.0 | 0.75414 | 2.67074 | 1.80299 | 0.55861 |
| convnext | 96 | 0.0 | 1.15 | 0.75831 | 2.69186 | 1.78187 | 0.57321 |
| convnext | 112 | 0.0 | 0.85 | 0.74479 | 2.61386 | 1.85987 | 0.58877 |
| convnext | 112 | 0.0 | 1.0 | 0.75428 | 2.67907 | 1.79466 | 0.56369 |
| convnext | 112 | 0.0 | 1.15 | 0.75853 | 2.70074 | 1.77299 | 0.58978 |
| convnext | 128 | 0.0 | 0.85 | 0.74400 | 2.60417 | 1.86956 | 0.57091 |
| convnext | 128 | 0.0 | 1.0 | 0.75363 | 2.67449 | 1.79924 | 0.56370 |
| convnext | 128 | 0.0 | 1.15 | 0.75842 | 2.69792 | 1.77581 | 0.56725 |

| Variant | Curve-PQ | Matched/window | Missed/window | Extra/window | Empty wells |
| --- | --- | --- | --- | --- | --- |
| control | 0.77294 | 3.00782 | 1.78434 | 0.46934 | 0 |
| candidate | 0.77395 | 3.09694 | 1.69522 | 0.54388 | 0 |

Paired delta **+0.00101**, 95% batch-stratified bootstrap CI **[-0.01109, +0.01350]**, 20,000 resamples. **44** wins, **36** losses, **0** ties and **0** empty-well regressions. Promotion gate **failed**.

| Variant | Crossing retained | Inconsistent | Unresolved | Miss | Merged | Duplicate | Gap retained | Inconsistent | Unresolved |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| control | 568 | 20 | 7153 | 6552 | 137 | 0 | 1577 | 39 | 4073 |
| candidate | 1063 | 79 | 6599 | 5243 | 767 | 0 | 2313 | 157 | 3219 |

Archived unmodified ConvNeXt retained **903** Tier 1 crossings and **1988** gaps. This candidate retained **1063** crossings and **2313** gaps.

Frozen configuration SHA-256 **fc5eb3d4c3ae3987c3d2a5b8a4c2dd58f807cd5d8a40ab3ee4fb7cc0eb44232f**.

| Tier 1 batch | Wells | Control Curve-PQ | Candidate Curve-PQ | Delta | Missed delta/window |
| --- | --- | --- | --- | --- | --- |
| b01 | 7 | 0.78902 | 0.78251 | -0.00650 | -0.13082 |
| b02 | 8 | 0.85069 | 0.84183 | -0.00886 | +0.08851 |
| b03 | 7 | 0.75376 | 0.78502 | +0.03126 | -0.07394 |
| b04 | 7 | 0.68488 | 0.69836 | +0.01348 | -0.09922 |
| b05 | 7 | 0.77340 | 0.75878 | -0.01462 | -0.21531 |
| b06 | 8 | 0.83762 | 0.83443 | -0.00319 | +0.00345 |
| b07 | 7 | 0.77675 | 0.82651 | +0.04976 | -0.02244 |
| b08 | 7 | 0.73002 | 0.72360 | -0.00642 | -0.13045 |
| b09 | 7 | 0.65250 | 0.62393 | -0.02856 | -0.11313 |
| b10 | 8 | 0.83256 | 0.81874 | -0.01382 | -0.03475 |
| b11 | 7 | 0.79225 | 0.79495 | +0.00270 | -0.29853 |

The control field-cache replay matched **70/80** wells within 1e-8 on all four components. Worst Curve-PQ difference **3.63e-06**, mean signed difference **+3.84e-08**. The paired gate used the archived control scores.

Phase 1C trigger **clear**.

## Task 3. Calibrated upstream hybrid

Frozen FG threshold **112/255**, touching cutoff **0.5176**, gap cutoff **0.7413**, FG map **max**, control embedding weight **0.25**, fivefold section cutoff **0.00**.

| Section cutoff | Calib OOF Curve-PQ | Whole-well match collapses |
| --- | --- | --- |
| 0 | 0.69245 | 0 |
| 0.25 | 0.74954 | 1 |
| 0.35 | 0.75255 | 1 |
| 0.4 | 0.75196 | 1 |
| 0.45 | 0.75031 | 1 |
| 0.5 | 0.74855 | 1 |
| 0.6 | 0.74112 | 1 |
| 0.7 | 0.72867 | 1 |

A zero cutoff retains all graph-proposed sections. Positive cutoffs were tested from 0.25 through 0.70. Their minimum whole-well match-collapse count was **1**.

### Foreground fusion comparison

| FG rule | Threshold / 255 | Curve-PQ | Matched | Missed | Extra |
| --- | --- | --- | --- | --- | --- |
| logistic | 64 | 0.72962 | 2.37004 | 2.10369 | 0.28998 |
| logistic | 80 | 0.72866 | 2.37551 | 2.09822 | 0.25332 |
| logistic | 96 | 0.72139 | 2.34380 | 2.12993 | 0.27111 |
| logistic | 112 | 0.71915 | 2.32185 | 2.15188 | 0.23462 |
| logistic | 128 | 0.70968 | 2.27985 | 2.19388 | 0.23779 |
| max | 64 | 0.75908 | 2.78310 | 1.69063 | 0.70369 |
| max | 80 | 0.75532 | 2.76857 | 1.70516 | 0.72452 |
| max | 96 | 0.76004 | 2.78100 | 1.69273 | 0.69245 |
| max | 112 | 0.76027 | 2.77781 | 1.69592 | 0.66017 |
| max | 128 | 0.76040 | 2.76131 | 1.71242 | 0.68086 |

### Embedding comparison on the selected foreground map

| FG | Threshold / 255 | Control weight | Scale | Curve-PQ | Matched | Missed | Extra |
| --- | --- | --- | --- | --- | --- | --- | --- |
| max | 64 | 0.0 | 1.0 | 0.75908 | 2.78310 | 1.69063 | 0.70369 |
| max | 80 | 0.0 | 1.0 | 0.75532 | 2.76857 | 1.70516 | 0.72452 |
| max | 96 | 0.0 | 1.0 | 0.76004 | 2.78100 | 1.69273 | 0.69245 |
| max | 112 | 0.0 | 1.0 | 0.76027 | 2.77781 | 1.69592 | 0.66017 |
| max | 128 | 0.0 | 1.0 | 0.76040 | 2.76131 | 1.71242 | 0.68086 |
| max | 64 | 0.25 | 1.0 | 0.75807 | 2.78653 | 1.68720 | 0.72192 |
| max | 80 | 0.25 | 1.0 | 0.75835 | 2.78690 | 1.68683 | 0.70407 |
| max | 96 | 0.25 | 1.0 | 0.76270 | 2.78617 | 1.68757 | 0.66674 |
| max | 112 | 0.25 | 1.0 | 0.76425 | 2.79520 | 1.67853 | 0.65340 |
| max | 128 | 0.25 | 1.0 | 0.76203 | 2.78421 | 1.68952 | 0.67015 |
| max | 64 | 0.4 | 1.0 | 0.75874 | 2.79586 | 1.67787 | 0.71212 |
| max | 80 | 0.4 | 1.0 | 0.76028 | 2.78937 | 1.68436 | 0.69810 |
| max | 96 | 0.4 | 1.0 | 0.76162 | 2.78871 | 1.68502 | 0.67628 |
| max | 112 | 0.4 | 1.0 | 0.76365 | 2.78253 | 1.69121 | 0.64640 |
| max | 128 | 0.4 | 1.0 | 0.76323 | 2.79533 | 1.67840 | 0.66244 |
| max | 64 | 0.5 | 1.0 | 0.75913 | 2.77929 | 1.69444 | 0.68707 |
| max | 80 | 0.5 | 1.0 | 0.75916 | 2.79308 | 1.68065 | 0.69305 |
| max | 96 | 0.5 | 1.0 | 0.75842 | 2.79556 | 1.67817 | 0.69252 |
| max | 112 | 0.5 | 1.0 | 0.76371 | 2.79295 | 1.68078 | 0.65210 |
| max | 128 | 0.5 | 1.0 | 0.76414 | 2.79322 | 1.68051 | 0.66327 |

| Variant | Curve-PQ | Matched/window | Missed/window | Extra/window | Empty wells |
| --- | --- | --- | --- | --- | --- |
| control | 0.77294 | 3.00782 | 1.78434 | 0.46934 | 0 |
| candidate | 0.70785 | 3.26249 | 1.52966 | 1.91048 | 0 |

Paired delta **-0.06509**, 95% batch-stratified bootstrap CI **[-0.08054, -0.05042]**, 20,000 resamples. **8** wins, **72** losses, **0** ties and **0** empty-well regressions. Promotion gate **failed**.

| Variant | Crossing retained | Inconsistent | Unresolved | Miss | Merged | Duplicate | Gap retained | Inconsistent | Unresolved |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| control | 568 | 20 | 7153 | 6552 | 137 | 0 | 1577 | 39 | 4073 |
| candidate | 704 | 154 | 6883 | 5533 | 582 | 0 | 2285 | 308 | 3096 |

Archived unmodified ConvNeXt retained **903** Tier 1 crossings and **1988** gaps. This candidate retained **704** crossings and **2285** gaps.

Frozen configuration SHA-256 **0005b66ac737ea3de901019e4155d0199f6737f4fd5158569210de839a8e0826**.

| Tier 1 batch | Wells | Control Curve-PQ | Candidate Curve-PQ | Delta | Missed delta/window |
| --- | --- | --- | --- | --- | --- |
| b01 | 7 | 0.78902 | 0.70653 | -0.08249 | -0.22180 |
| b02 | 8 | 0.85069 | 0.79406 | -0.05663 | -0.15479 |
| b03 | 7 | 0.75376 | 0.69597 | -0.05778 | -0.02122 |
| b04 | 7 | 0.68488 | 0.63545 | -0.04943 | -0.22608 |
| b05 | 7 | 0.77340 | 0.68220 | -0.09120 | -0.35845 |
| b06 | 8 | 0.83762 | 0.78992 | -0.04770 | -0.19317 |
| b07 | 7 | 0.77675 | 0.68389 | -0.09286 | -0.15472 |
| b08 | 7 | 0.73002 | 0.69197 | -0.03805 | -0.13293 |
| b09 | 7 | 0.65250 | 0.59810 | -0.05439 | -0.56484 |
| b10 | 8 | 0.83256 | 0.74692 | -0.08564 | -0.17527 |
| b11 | 7 | 0.79225 | 0.73172 | -0.06054 | -0.63250 |

The control field-cache replay matched **70/80** wells within 1e-8 on all four components. Worst Curve-PQ difference **3.63e-06**, mean signed difference **+3.84e-08**. The paired gate used the archived control scores.

## Task 4. ConvNeXt v2 and DeepFlux

CUDA verified exactly zero outside-zone gradients for all three heads, with nonzero gradients inside the zone.

| Synthetic CUDA check | Micro-batch | Peak allocated GiB | Seconds per micro-step |
| --- | --- | --- | --- |
| 768×512 | 4 | 10.19 | 0.304 |
| 1536×512 | 4 | 18.75 | 0.624 |

Model-only training estimate **6.85 GPU-hours**. This excludes data loading, checkpoints, calibration and evaluation.

The two-channel head learns displacements to the nearest annotated centerline and casts foreground-weighted votes before graph decoding. [DeepFlux paper](https://openaccess.thecvf.com/content_CVPR_2019/html/Wang_DeepFlux_for_Skeletons_in_the_Wild_CVPR_2019_paper.html)

The standalone model cleared both Phase 1C trigger thresholds.

## Runtime, Kaggle, and spend

Original CUDA control replay on three calibration wells had a maximum absolute error of **0** across four metrics. Tolerance **1e-8**.

Runpod pod **9davg9yeelvrvf** is **EXITED** on **NVIDIA RTX PRO 4000 Blackwell**. Metered rate **$0.578/hour**.

Elapsed billable time **3.271 hours**, estimated total **$1.89**.

Runpod stop confirmed at **2026-12-03T07:18:19Z** by a status read after the stop request.

Provider billing available at the final check **$1.30** across **3** reported buckets. This feed had a reporting lag.

Both candidates failed promotion. Kaggle test-set GPU spend was **$0.00**. Public benchmark **0.7535**, submission **59253722**.

Host memory pressure interrupted the first parallel hybrid pass. The sweep resumed from complete per-well calibration records at lower concurrency, then used five workers after standalone finished. The official paired gate used the archived control scores and the frozen candidate outputs for all 80 wells.
