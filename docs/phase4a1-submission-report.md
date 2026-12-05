# Standalone Curve2Former on 1,200 wells

Training completed all 2,500 optimizer steps. The development-selected checkpoint was **step 2,000**, SHA-256 `dc9e0215b1bcc56c9e73359313088481a25a658a66a0bc1c82124c746d202fb5`.

The fixed sample contains 600 wells from the crowded pool and 600 from the general pool, drawn across all eleven training batches. Twelve native-resolution windows per well give 14,400 lossless training windows. The sampling seed was 421057. The pilot well was excluded. The sampling frame contained 2,305 locally available annotated scans from the original 5,018 training wells.

The 32 development wells comprise 16 crowded and 16 general wells. These wells were held out from Curve2Former updates. They belonged to the historical training split for the warm-started ConvNeXt encoder. The 60 calibration wells were outside that historical training split.

## Development checkpoints

| Optimizer step | All 32 Curve-PQ | Crowded 16 Curve-PQ | General 16 Curve-PQ | Empty predictions |
|---:|---:|---:|---:|---:|
| 1,000 | 0.61470 | 0.59747 | 0.63194 | 0 |
| 2,000 | 0.63109 | 0.62165 | 0.64053 | 0 |
| 2,500 | 0.62320 | 0.60870 | 0.63769 | 0 |

The 2,000-step gate **passed**. Crowded development Curve-PQ was 0.62165 against a minimum of 0.35000. Mean loss over the first 100 steps was 4.63703 and over the latest 100 was 2.25582.

Step 2,000 improved 22 of the 32 wells over step 1,000 and declined on 10. The paired mean gain was +0.01639. Its 95% batch-stratified well-bootstrap interval was [-0.01322, +0.04303].

## Calibration and held-out thresholds

The development-selected EMA checkpoint was step 2,000, SHA-256 `dc9e0215b1bcc56c9e73359313088481a25a658a66a0bc1c82124c746d202fb5`. On the 60 calibration wells it scored **0.63233** at 0.50/0.50 and **0.63298** with five-fold out-of-fold threshold selection. The comparison models scored 0.76509 for ConvNeXt v2 and 0.76262 for HRNet-W32 with their historical OOF procedures. The ConvNeXt per-well replay below uses its pooled section-validity model.

| Cohort | Wells | Candidate OOF | ConvNeXt replay | Delta | Matched/window | Missed/window | Extra/window | Miss loss | Extra loss | Geometry loss | Crossings retained | Gaps retained | Empty | Cap hits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All 60 | 60 | 0.63298 | 0.77394 | -0.14097 | 3.17305 | 1.30068 | 2.54166 | 0.09790 | 0.21492 | 0.05421 | 649/5080 | 986/5360 | 0 | 3 |
| Bottom 10 | 10 | 0.43811 | 0.35078 | 0.08733 | 5.44870 | 2.69110 | 5.31764 | 0.16056 | 0.34644 | 0.05489 | 265/1083 | 190/1904 | 0 | 0 |
| Small bottom 5 | 5 | 0.04647 | 0.19574 | -0.14927 | 0.75385 | 4.75804 | 9.45929 | 0.29559 | 0.63970 | 0.01824 | 0/323 | 4/109 | 0 | 0 |
| Crowded bottom 5 | 5 | 0.82976 | 0.50582 | 0.32394 | 10.14356 | 0.62416 | 1.17600 | 0.02553 | 0.05317 | 0.09154 | 265/760 | 186/1795 | 0 | 0 |
| Top 50 | 50 | 0.67195 | 0.85857 | -0.18663 | 2.71793 | 1.02259 | 1.98646 | 0.08537 | 0.18861 | 0.05407 | 384/3997 | 796/3456 | 0 | 3 |

The paired all-60 difference against the pooled ConvNeXt replay was -0.14097, with a batch-stratified 95% well-bootstrap interval of [-0.19968, -0.08324] across 10,000 resamples. The two pipelines used different historical section-filter and threshold fitting procedures.

| Bottom-10 well | Candidate OOF | ConvNeXt replay | Perfect-ink frozen decoder |
|---|---:|---:|---:|
| `63fae5bf` | 0.00000 | 0.00000 | 0.44811 |
| `d0ea76a6` | 0.00000 | 0.00000 | 0.41112 |
| `d4712206` | 0.06703 | 0.02638 | 0.95663 |
| `c3fd7c55` | 0.16530 | 0.47333 | 0.52231 |
| `a9cb5ac1` | 0.85334 | 0.47337 | 0.64556 |
| `1c958db5` | 0.91310 | 0.47700 | 0.49250 |
| `e0ad880c` | 0.00000 | 0.47898 | 0.72551 |
| `e3638132` | 0.81509 | 0.51990 | 0.62646 |
| `3cb9e4b0` | 0.70623 | 0.52149 | 0.60684 |
| `2559e1f3` | 0.86106 | 0.53734 | 0.64142 |

Curve2Former exceeded both the ConvNeXt replay and the frozen decoder supplied with perfect binary foreground on 5 of the five large crowded wells. Its mean was 0.82976 on these wells, against 0.50582 and 0.60256 respectively. These five wells were identified by an earlier control failure analysis. On the 50 higher-ranked control wells the standalone candidate lost ground.

### Does the result extend to other crowded wells?

This retrospective grouping uses the labeled mean number of true curves per scored window, calculated as matched plus missed and checked against both scorers. It cannot select a model for an unlabeled test well.

| Group | Wells | Wins | Curve2Former OOF | ConvNeXt replay | Curve2Former extras/window | ConvNeXt extras/window |
|---|---:|---:|---:|---:|---:|---:|
| Below six truths/window | 41 | 3 | 0.67183 | 0.86390 | 1.427 | 0.239 |
| At least six truths/window | 19 | 9 | 0.54914 | 0.57983 | 4.948 | 0.945 |
| At least six, excluding the five preselected crowded wells | 14 | 4 | 0.44891 | 0.60626 | 6.295 | 1.251 |

## Five fixed replay windows

- [63fae5bf raw, ground truth, ConvNeXt v2 and held-out Curve2Former](../runs/phase4a_curve2former/scaleup/results/overlays/63fae5bf.png)
- [d0ea76a6 raw, ground truth, ConvNeXt v2 and held-out Curve2Former](../runs/phase4a_curve2former/scaleup/results/overlays/d0ea76a6.png)
- [d4712206 raw, ground truth, ConvNeXt v2 and held-out Curve2Former](../runs/phase4a_curve2former/scaleup/results/overlays/d4712206.png)
- [c3fd7c55 raw, ground truth, ConvNeXt v2 and held-out Curve2Former](../runs/phase4a_curve2former/scaleup/results/overlays/c3fd7c55.png)
- [a9cb5ac1 raw, ground truth, ConvNeXt v2 and held-out Curve2Former](../runs/phase4a_curve2former/scaleup/results/overlays/a9cb5ac1.png)

The deployed classification and visibility thresholds were [0.45, 0.55]. The largest discrepancy across the four official metric components on three repeat CUDA replays was 0.

## Kaggle submission

The single-file archive contains 1,000 rows in sample-submission order, including 1,000 nonempty wells. Archive SHA-256 was `09f77989b5361c1cf69178b6845915cf62a9718e24604b3a45a3035a6f4ac93b`.

Kaggle entry 59383207 returned SubmissionStatus.COMPLETE. Public score 0.6426. Previous project best was 0.7771.

## Compute

Runpod API read-back confirmed pod `3349kz2zve9no0` reached **EXITED** at 2026-12-05T08:47:46.036858+00:00.

The RTX PRO 4500 Blackwell ran for 4.255 hours at $0.72/hour. Estimated GPU cost was $3.063. Posted GPU and disk charges at the billing read totaled $3.099.

The external project drive disconnected during test inference. The Mac internal SSD took over supervision and the official CLI upload. The Runpod process completed the original set of 1,000 wells. After the drive remounted, the archive and scoring receipts were restored to this project.

## Public leaderboard

The single Curve2Former entry scored **0.6426**, 0.1345 below the previous project best of 0.7771. The public fifth-place score was 0.9017 on 5 December 2026. The project best remains 0.1246 behind fifth. [Official submissions](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/submissions) · [Leaderboard](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/leaderboard)
