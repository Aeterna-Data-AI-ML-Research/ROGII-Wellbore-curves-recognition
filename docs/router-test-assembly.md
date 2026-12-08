# Crowding router: reduced build and test-time assembly

**7 December 2026.** No rented GPU and no test labels. The window router in [decoder-routing.md](decoder-routing.md) (+0.02635 on `calib_60`, strict gate failed) was rebuilt for the test set, assembled into a mixed archive, and submitted as entry **59474961** (0.7978 public). A guarded variant followed as **59476717** (0.7963). Labelled Metal Curve2Former polylines and an end-to-end router replay were added the same day.

## What changed from the original router

| Item | Original | Reduced build | Reason |
| --- | --- | --- | --- |
| Experts | deployed, earlier graph, Curve2Former | deployed and Curve2Former | the earlier graph contributed +1 net match; its full test output is not stored locally |
| Trace features | incumbent and legacy blocks, including the cross-decoder `other_cover4` | incumbent block only, five columns (`depth_fraction`, `x_extent`, `self_cover4`, `gap_fraction`, `vertical`) plus count and summed depth | removes everything that needs the legacy decode or pixel sampling |
| Thumbnail block | 46 style values per window | dropped | it added nothing (+0.0266 without it) |
| Curve2Former thresholds | cls 0.50, vis 0.50 | cls 0.45, vis 0.55 | these are the thresholds of the test archive; calibration stores that setting too |
| Crowding estimate | 100-tree forest on 1,200 training wells | same, rebuilt | parity: maximum difference from the stored calibration values **0.0** |

Pre-registered rule (fixed before any test window was scored): ExtraTrees 96 trees, max_features 0.7, min_leaf 12, seed 61208, weights 1/windows-per-well, target = Curve2Former window Curve-PQ minus bare ConvNeXt, pick Curve2Former when predicted gain ≥ 0.03.

One quirk to keep in mind: the well-level block slices `features.json['full'][:11]`, which keeps 9 of the 10 bitmap values (the third colour share is dropped). The test path applies the same slice, so the two paths match.

## Calibration result (`calib_60`, out-of-fold, against the deployed replay 0.780837)

| Split | Δ Curve-PQ | 95% interval | Wells improved / declined | Windows with more false traces | Δ without the five crowded wells |
| --- | ---: | ---: | ---: | ---: | ---: |
| Five-well folds | +0.02678 | +0.0032 to +0.0523 | 8 / 2 | 375 | +0.00187 |
| Leave one batch out | +0.03159 | +0.0117 to +0.0543 | 8 / 1 | 349 | +0.00712 |

- The router changed 10 wells (9 in the batch split). The wins were +0.139 to +0.457 per well. The losses were **1eb7cc1b −0.290** and **dd7da201 −0.080** (the batch split lost only dd7da201, −0.082).
- Missed curves fell by 0.64 per window and extra curves rose by 0.21 per window (five-well folds), weighted equally by well.
- The same five crowded wells carry about 76% of the gain, as in the original router. The pre-registered gate fails on the false-trace clause, and the relaxed plan gate fails on the −0.02 per-well floor (−0.290).
- Other thresholds (0.01 to 0.05) and the original configuration give +0.025 to +0.033. The result is not sensitive to the cutoff.
- Result files: `runs/untested-levers-2026-12/router/*-router-results.json`, code `reduced_router_cv.py`.

## Test-time pipeline (all local, about 30 minutes of CPU)

1. `extract_test.py` read the native ConvNeXt v2 archive (59322094, sha `984285e6…eb7a788`) and all 1,000 TIFFs: thumbnails per 1,600-row window and per well, plus trace aggregates computed with the project's own `geometry.features`. On calibration the same code reproduced the stored feature columns with maximum difference **0.0** on three wells.
2. `fit_apply.py` fitted the router on all 2,175 calibration windows and scored the 39,259 test windows.
3. `build_mixed.py` took the 59453002 archive (sha `ad6da868…8097`) and the Curve2Former archive (sha `09f77989…c93b`) and wrote `mixed/submission.csv.zip` (sha `84cb6625260450f31be84c88dc96cc6c2f4eded57763d6ca9933ee236bb6602b`).

### Selection on the test set

| Item | Test | Calibration |
| --- | ---: | ---: |
| Wells with at least one Curve2Former window | 122 of 1,000 (12.2%) | 10 of 60 (16.7%) |
| Windows switched | 5,939 of 39,259 (15.1%) | 591 of 2,175 (27.2%) |
| Of the 122 wells: RGB / RGBA / palette / bilevel / grey | 107 / 14 / 1 / 0 / 0 | all RGB |

The 376 palette and bilevel test wells are 37.6% of the test set and almost never switch, because the crowding estimate was fitted on colour scans and does not see crowding in them. The router abstains there, which is safe but leaves any gain in those wells uncollected. Whether Curve2Former works on them has not been measured.

### Assembly checks

- **Mechanics against the official matcher.** On three calibration wells with real ground truth (01889e1d, 0bc2f85b, 177c9c19), random window assignments between the verified ConvNeXt polylines and a deterministic variant of them gave per-window match, miss and extra counts identical to the chosen source in all 183 windows. The largest score difference was 5.7e-4, from resampling phase at cut points. A first version that assigned vertices instead of edges failed this test (differences of 1 to 2 curves per window) because the polylines contain long two-vertex segments and many vertices on window-edge rows; it was replaced by exact clipping at window edges.
- **Archive checks.** All 1,000 ids in the original order, 878 untouched wells byte-identical to 59453002, all 122 switched wells inside the official parser limits (at most 300 curves, point and length caps), none empty. Curves in switched wells: 3,967 before, 3,883 after.
- **Window counts.** In 7,163 switched-well windows the number of curves reaching the window equals the chosen source's count in all but one (224f09b3, window 26: 3 vs 2).
- Report files: `mixed/build-report.json`, `mixed/validation.json`.

## What was not verified at upload time

- At upload, no Curve2Former calibration polylines existed, so the mixed archive had not been scored end to end against labels. That gap is closed below (Metal polylines + e2e replay).
- The 59453002 base includes edits that the 59390142 calibration replay does not, so base window scores on test differ slightly from the replay used to train the targets.
- Calibration is a selection set with prior project exposure, and the five crowded wells were found before the router was designed. Without them the gain is +0.002 to +0.007. A test set with a similar share of crowded wells could gain a few hundredths; one with fewer gains close to nothing, and a loss like 1eb7cc1b (−0.29) in a handful of wells would erase it.
- Fraction of the test set that is crowded is not known. 12.2% of wells switched against 16.7% in calibration is the only available indication.

## Public result

You approved one public submission as an out-of-sample probe (7 December 2026, after the gate failure described above). The upload used the resumable uploader already used for earlier entries (4 of 5 daily submissions remained afterwards).

| Entry | Submission | Public Curve-PQ | Change |
| --- | ---: | ---: | ---: |
| Crowding router probe | **59474961** | **0.7978** | **+0.0173** over 59453002 (0.7805) |

- The calibration replay predicted +0.027 (five-well folds) and +0.032 (batch folds), so the public gain is smaller, about two thirds of the five-well estimate. Calibration was dominated by five crowded wells, and the public half holds about 37 of the 122 switched wells.
- The submission is a real out-of-sample measurement: no test label entered the router, its thresholds or the archive. It does not clear the pre-registered strict gate (false traces) and one calibration loss (1eb7cc1b, -0.29) shows the downside, but the leaderboard sign and size are positive.
- 70% of the test wells are private. The public gain says nothing about the 85 or so switched wells that fall in the private half beyond being consistent with calibration. A hedge is to keep 59453002 or 59474961 as the second final entry; decide by the Dec 18 portfolio rule.
- The 376 palette and bilevel wells were almost never switched. Any crowded wells among them are uncollected headroom.
- Remaining checks that need labels cannot be run locally; the leaderboard is the only label source for this archive.

## Guarded variant (7 December 2026, entry 59476717)

You asked for one submission combining two additions. Both were examined on `calib_60` first.

**1. Headroom in palette, bilevel and grey scans: no headroom exists for Curve2Former.** Curve2Former is worse than the deployed entry on all 7 non-RGB calibration wells (3 bilevel, 3 palette, 1 grey): per-well mean change -0.035, -0.125, -0.232, -0.297, -0.325, -0.479 and -0.499 (mean -0.28). The router's predicted gain was negative on every window of those wells, so abstaining there is correct. I did not add any switching for them. The one palette test well that the probe had switched was removed by a hard rule (Curve2Former only in RGB and RGBA scans). No other source for these wells was tested.

**2. Safeguard against single-well losses.** The two calibration losers (1eb7cc1b, dd7da201) had lower well-level confidence than every winner. Mean predicted window gain over the whole well was 0.072 and 0.118 (0.097 in the batch split) for the losers, against 0.130 to 0.281 for the eight winners. Rule: in a well, switch only when the mean predicted gain over all its windows is at least **0.124** (between 0.118 and 0.130), then keep the per-window cutoff of 0.03.

| Calibration, out of fold | Δ Curve-PQ | 95% interval | Wells improved / declined | Worst well | Extra curves per window |
| --- | ---: | ---: | ---: | ---: | ---: |
| Five-well folds, no gate | +0.0268 | +0.0032 to +0.0523 | 8 / 2 | -0.290 | +0.207 |
| Five-well folds, gate 0.124 | +0.0329 | +0.0134 to +0.0554 | 8 / 0 | 0 | +0.094 |
| Batch folds, gate 0.124 | +0.0329 | +0.0134 to +0.0554 | 8 / 0 | 0 | +0.094 |

The 0.124 value was read off 10 switched calibration wells including two losers, so these gated numbers are optimistic. A gate of 0.16 keeps only 4 to 5 calibration wells (+0.016 to +0.019).

On the test set the gate keeps **80 wells and 4,771 windows** (probe: 122 wells, 5,939 windows). It dropped 41 low-confidence RGB wells and the one palette well. Archive sha256 `8c9873bcc01739a68d77b88e1132f5d5f8cbcd185683ce92b65ae315af6aa4e1`; 920 wells byte-identical to 59453002, 0 curve-count mismatches over 4,780 switched windows.

### Public result

| Entry | Submission | Public Curve-PQ | Wells switched |
| --- | ---: | ---: | ---: |
| 59453002 | 59453002 | 0.7805 | 0 |
| Probe, no gate | 59474961 | **0.7978** | 122 |
| Guarded, gate 0.124, RGB/RGBA only | 59476717 | 0.7963 | 80 |

The 42 wells that the gate removed carried **+0.0015 public Curve-PQ** (0.7978 minus 0.7963), so on the public half the gate gave up a small gain instead of avoiding a loss. About a third of those wells fall in the public set, so this is a noisy signal; it does not show the gate is wrong, only that the low-confidence wells were not net-negative there. The calibration losses (-0.29, -0.08) are real in that set, but the removed test wells were net positive on the public half (individual losses among them cannot be seen). For the private half the choice is a risk trade, not a measured win: the probe has the higher public score; the guarded archive limits exposure to a repeat of 1eb7cc1b.


## Local Curve2Former replay and cleanup ceiling (Dec 7)

Curve2Former polylines for all 60 `calib_60` wells were regenerated locally on Metal
(`runs/untested-levers-2026-12/router/c2f/c2f_mac.py`, fp32, same checkpoint and thresholds
.45/.55). Parity against the stored CUDA results over 60 wells: mean dPQ −0.0002, mean |dPQ|
0.0016, max |dPQ| 0.0225.

End-to-end replay of the router against labels, with the physical 59453002 polylines as base
(`c2f/e2e_replay.py`, `e2e-results.json`):

| Config | Gain over 60 wells | Wells changed | Wins / losses | Worst well |
|---|---|---|---|---|
| Ungated, thr 0.03 | +0.02627 | 10 | 8 / 2 | −0.287 |
| Gate τ=0.124, RGB/RGBA only | +0.03240 | 8 | 8 / 0 | none |

The gate threshold was tuned on these same wells, so the +0.0324 is optimistic.

Label-assisted ceiling for removing unmatched Curve2Former curves inside router windows
(`c2f/ceiling_cleanup.py`, `ceiling-cleanup.json`): router +0.03196, router plus perfect
removal +0.03697. That is at most +0.0050 over 60 wells. There were 511 unmatched curves out
of 5,247 in router windows. A real per-curve verifier will recover only a fraction of this
(roughly +0.001 to +0.002), and it risks deleting true curves. **Verdict: not worth building as
a primary lever.** Remaining headroom in router windows is mostly mislocated or merged curves,
not false extras.

Codex's recovery-edit/veto lever overlaps the router wells (92% of its gain) and does not stack.

## Sealed-cohort unsealing (started 7 December 2026)

You authorized opening the three sealed evaluation cohorts for confirmation (batch-12 lockbox of 35 wells stays sealed):

| Cohort | Wells | Local TIFFs at start | Status |
| --- | ---: | ---: | --- |
| `tier1_80` | 80 | 80 / 80 | Curve2Former on Metal running (`runs/untested-levers-2026-12/router/unseal/`) |
| `phase2_linker_fit` | 223 | 181 / 223 | Missing 42 TIFFs downloading from Kaggle |
| `untouched_reserve_117` | 117 | 0 / 117 | All 117 TIFFs downloading from Kaggle |

Router confirmation still needs ConvNeXt-side base polylines on those wells (the public archive used 59453002 as base). No new test archive and no further Kaggle upload from this unsealing yet.

## Path to 0.8001 (7 Dec evening, Codex-gated)

Goal +0.0023 public from 0.7978. Three tracks consulted with Codex (`runs/untested-levers-2026-12/codex-consult/`) before each step:

| Track | Verdict | Evidence |
| --- | --- | --- |
| 1 Residual stack of oracle-veto / wide-query on router-base windows | **STOP** | Residual +0.000228 / +0.000005 vs gate +0.0035; oracle ceiling +0.000628 |
| 2 Additive router band [0.02,0.03) with well mean ≥ 0.13 (preserve probe) | **STOP** | Only **1** new test window on 1 well; cannot deliver +0.0023 |
| 3 Non-RGB best-of (59453002 / bare ConvNeXt / legacy) ceiling | **STOP** | Test-mix oracle feasibility **+0.00134** < +0.0023; fixed-per-mode expert negative |
| Recurring zero-match failure → legacy selector | **STOP** | Slice 9 wells / 52 windows; legacy expert ceiling +0.00384 on flagged windows; calib LOWO depth-2 falsifier **+0.000879** eq60 (fail +0.0035; max share 0.80). [Falsifier](../runs/untested-levers-2026-12/codex-consult/failures-legacy-selector-falsifier.json) |
| Ensemble CN-graph expert (fields/ensemble) | **STOP selector** | Window oracle **+0.01092** eq60 vs ungated 59474961 (gates clear); LOWO pred-only depth-2 stitched falsifier **−0.00279**. Ink-uncovered alone anti-correlated. [Ceiling](../runs/untested-levers-2026-12/codex-consult/cn-graph-expert/ceiling.json) |
| Overnight witness CN selector + blind cues | **STOP** | LOWO abstain eq60 0; blind cue best 8/12 < 10. [Report](../runs/untested-levers-2026-12/codex-consult/overnight/REPORT.md) |
| Mirrored C2F horizontal flip | **STOP** | Oracle +0.000886 eq60 < +0.0035. [Report](../runs/untested-levers-2026-12/codex-consult/overnight-mirror-c2f/REPORT.md) |
| HRNet add-one (map2 unmatched) | **STOP selector** | Oracle **+0.009645** clears gates; LOWO map2 cutoff **−0.000045**. Residual 3px-suppress ceiling **+0.002415** fails. [Report](../runs/untested-levers-2026-12/codex-consult/hr-addone/REPORT.md) |
| Median-11 smooth of ungated traces | **STOP** | eq60 **−0.0663**. [Report](../runs/untested-levers-2026-12/codex-consult/median-smooth/REPORT.md) |

Verify re-upload of ungated archive scored **59529036 / 59529144 = 0.7978**. Sealed C2F stays paused at 27/80 `tier1_80`. Empty wells `63fae5bf` / `d0ea76a6` remain parked.
