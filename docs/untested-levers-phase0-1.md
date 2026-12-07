# Untested levers study · Phase 0 and Phase 1 (6 Dec 2026)

Mac-only (CPU plus Metal GPU), `calib_60` only, no upload, no spend, no sealed cohort touched. Protocol and trial ledger are in `runs/untested-levers-2026-12/protocol.md`. The frozen split hash `54faca5ec6ccbcd9f3f7188c21988596c764846445122dd805c4eefc696115d8` matches `runs/phase1b/calib_60_manifest.json`.

## Verdicts

- **Entry 59453002 scored 0.7805 public** (Kaggle history read-only, saved in `runs/untested-levers-2026-12/submission-history.json`). Its replay gain over 59390142 was +0.002002 and the public gain was +0.0022, so direction and size agree. Replay-to-public pairs are in `runs/untested-levers-2026-12/lb-pairs.json`. One caution from that file: the step from the frozen standalone (59322094) to 59390142 gained +0.0069 in replay and +0.0012 public, so calibration gains can overstate public gains.
- **Parity gate passes at the stored-score level.** It does not pass at the polyline level, which cannot be checked locally.
- **Local Metal GPU works and is fast enough for calibration-scale work, not obviously for two-model test inference.**
- **Lever E (ConvNeXt v2 plus HRNet-W32) as well-level routing: no-go.** Pixel-level fusion was measured and is also no-go (see the fusion section below).
- **Lever R (output geometry): not measurable locally, not built.**
- **Lever L3: a wide-scan gap exists but rests on 5 wells and its mechanism is untested. Not built.**

## Parity gate

| Check | Result |
| --- | --- |
| 59390142 replay recomputed from `runs/decoder-routing/window_scores.npz` (60 wells, 2,175 windows) | 0.7808371795 vs recorded 0.780837, difference 1.8e-07 |
| 59453002 per-well mean recomputed from `runs/missed-ink-recovery/control.json` | 0.7828392028329162 vs stored 0.7828392028329161, difference 1.1e-16; the artifact records official window and well parity as true |
| Paired per-well change, 59453002 minus 59390142 | mean +0.002002, 33 wells better, 21 worse, largest single-well loss 0.001016 |

Limit: the deployed calibration polylines are not stored locally, so the official scorer could not be rerun on them. The native scoring kernel did not load in the new environment, so the pure Python scorer would be used. Treat parity as verified on stored scores only.

## Device phase

Environment: `~/.venvs/rogii` (Python 3.14, torch 2.15.0 with MPS, pinned `requirements.txt` plus `timm`). The external volume was too slow for a venv.

Benchmark `runs/untested-levers-2026-12/device_bench.py`, well `01889e1d` (22,392 x 1,700 px, 38.1 MP), ConvNeXt v2 EMA checkpoint `db65a37c...`:

| Mode | Seconds per 1,152 px tile | Max foreground diff vs CPU fp32 | Selected pixels (threshold 0.23) that flip |
| --- | ---: | ---: | ---: |
| CPU fp32 | 14.52 | reference | reference |
| MPS fp32 | 0.78 | 2.3e-05 (mean 2.5e-07; embedding 1.6e-05) | 0 of 59,719 |
| MPS bf16 autocast | 0.82 | 0.059 (mean 1.4e-04; embedding 0.014) | 159 |

Decision: use MPS fp32. bf16 is not faster and drifts. Whole well on MPS fp32: 33.98 s for 44 tiles, 0.893 s per megapixel, excluding image decoding. CPU is about 19 times slower.

The drift reference is CPU fp32, not archived CUDA output, because no archived ConvNeXt calibration fields exist (the `/tmp` cache is gone).

## Test archive audit (`runs/untested-levers-2026-12/tiff_audit.py`, headers only)

| Item | Value |
| --- | --- |
| Wells | 1,000 |
| RGB 8-bit | 569 |
| Palette (P) 8-bit | 184 |
| Bilevel (mode 1) | 192 |
| RGBA 8-bit | 51 (alpha is 255 everywhere on the three smallest checked; the RGB conversion is safe there) |
| Grayscale (L) | 4 |
| Pages per file | 1 |
| Compression | LZW (808 files) and CCITT group 4 (192 files) |
| Width range | 385 to 5,100 px; 78 wells above 2,048; 14 at or above 2,400 |
| Megapixels | total 98,122; mean 98.1; median 61.5; maximum 594.9 |

Runtime consequence: ConvNeXt v2 on all 1,000 test wells at 0.893 s per megapixel is about 24.3 hours of GPU time before decoding. The calibration well I timed was 38 MP, far below the test mean, so earlier per-well intuition from calibration wells understates test cost by about 2.5 times. A second model for fusion would roughly double that.

## Strata and importance weights (`strata-weights.json`)

The calibration cohort underrepresents non-RGB scans.

| Group | Test share | calib_60 share | Raw weight | Capped weight (3) | Deployed replay mean in calib_60 |
| --- | ---: | ---: | ---: | ---: | ---: |
| RGB and RGBA | 0.620 | 0.883 (53 wells) | 0.70 | 0.70 | 0.7771 |
| Palette | 0.184 | 0.050 (3 wells) | 3.68 | 3.00 | 0.8726 |
| Bilevel and grayscale | 0.196 | 0.067 (4 wells) | 2.94 | 2.94 | 0.7610 |

Effective sample size 38.3 (floor 30). The image-mode weighted replay of the deployed pipeline is 0.7887 against 0.7808 unweighted. With 3 and 4 wells in the two upweighted groups, treat that as a sensitivity check only. Width shares match well (5 of 60 calibration wells above 2,048, 8.3%, against 7.8% in test).

## Phase 1 ceilings

- **E as well-level routing.** Deployed replay 0.78084, HRNet out-of-fold 0.76262, label-chosen best-of-two 0.79091 (+0.01007). HRNet wins by more than 0.02 on 9 wells and loses by more than 0.02 on 22. Five wells carry 0.00666 of the 0.01007. A label-free router would have to find those 9 wells while avoiding the 22 harmful ones, and the router experiments in [decoder-routing.md](decoder-routing.md) failed in the same way. Verdict: no-go; recorded in [dead-ends.md](dead-ends.md).
- **E as pixel-level fusion.** Measured later the same day: +0.00435 over ConvNeXt alone, CI crossing zero, five wells carry 59% (section below). The Phase 3 scaffolding exists (`Cache` with an ensemble mode in `/Users/mz/Documents/Codex/2026-11-30/can/work/phase3/phase3_calibrate.py`, fed by `cache_ensemble` in `phase3_infer.py`), and had no recorded result before this measurement.
- **R (geometry).** The deployed replay loses 0.0404 Curve-PQ to F below 1 among matched pairs (median per-well mean matched F 0.962, 10th percentile 0.863, 18 wells below 0.90). That is an upper bound for any smoothing or trimming. The planned bar needs per-pair F values for the deployed predictions, which are not stored locally. Not built.
- **L3 (wide scans).** The five wells above 2,048 px average 0.6832 against 0.7897 for the other 55 (gap 0.1065). True curves per window are similar (4.39 vs 4.48). A linear fit of per-well Curve-PQ on true curves per window and a wide indicator gives a wide effect of -0.110, but three of the five wells drive it (0.509, 0.566, 0.479; the other two score 0.976 and 0.886). With 5 wells this cannot establish a width effect, and deployed inference already tiles at native resolution with a 64 px halo, so a track-aligned strip variant has no obvious mechanism without retraining. Not built.

## Fusion ceiling measurement (completed, 7 Dec 2026): no-go

You approved measuring pixel-level fusion on `calib_60`. Setup: a staging view at `/Users/mz/rogii-e1` (source copied from the original work directory, data symlinked), `runs/untested-levers-2026-12/e1_cache.py` (Metal fp32 port of the Phase 3 ensemble cache) and `e1_eval.py` (same decoder and section folds for all three conditions). Results are in `runs/untested-levers-2026-12/e1-validation/`.

| Condition (same decoder, same section folds) | Out-of-fold Curve-PQ |
| --- | --- |
| HRNet-W32 alone (recorded 0.762619) | 0.762581 |
| ConvNeXt v2 alone, regenerated on this Mac | 0.767030 (recorded 0.76509; +0.0019 from fresh fields and fp32 Metal) |
| Fusion: foreground weight 0.65, embedding weight 0.5, scale 1.45, threshold 112 | **0.771375** |

- Fusion minus ConvNeXt alone: **+0.00435**, well-level 95% bootstrap CI [-0.0086, +0.0182], 26 wells better and 23 worse (±0.001).
- Five wells carry 59% of the positive gain (c3fd7c55 +0.209, e0ad880c +0.185, a9cb5ac1 +0.068, 72836494 +0.064, e11aadc1 +0.062). Without them the mean change is **-0.0059**. The worst wells lose 0.089, 0.132 and 0.154.
- The fusion setting was chosen from a six-cell grid on the same 60 wells, so +0.00435 is optimistic. The pre-declared bar was +0.01 and not concentrated in five wells. It fails both.
- Test-time cost would have been 40 to 100 hours of local compute for a gain that does not clear zero. **Verdict: no-go.** Recorded in [dead-ends.md](dead-ends.md). No rented GPU or sealed cohort was used.

## Reproduction

- Environment: `~/.venvs/rogii/bin/python`.
- `runs/untested-levers-2026-12/device_bench.py 01889e1d b01` writes `device-bench.json`.
- `runs/untested-levers-2026-12/tiff_audit.py` writes `tiff-audit.json`.
- Strata, weights and cheap ceilings are written to `strata-weights.json` and `ceilings-cheap.json` by inline scripts reading `runs/decoder-routing/window_scores.npz`, `runs/convnext-track-layout/replay-pairs/` and `runs/phase3a-retry/calib-backup/inputs/`.
- The submission history read used the Kaggle API client only for `competition_submissions`.

## Caveats

- Per-well routing numbers compare the deployed replay (with the 59390142 edits) to standalone HRNet out-of-fold scores; the two are not identical pipelines.
- All results are on `calib_60`, a selection set used by many earlier studies. No gate has been run yet and nothing here is a promoted improvement.
- The sealed cohorts were not touched. `phase2_linker_fit` was not used.
