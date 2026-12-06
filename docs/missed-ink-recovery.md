# Missed-ink audit and foreground recovery

The comparison used Kaggle entry `59453002`. Its test archive SHA-256 was `ad6da8685c833bc0e6e7fc2951c631e18e1438f3bb3f57a80a19227732548097`. The complete physical calibration replay reproduced the archived window and well scores on 60 wells and 2,175 scoring windows. The equal-weight well score was **0.782839203**.

The Mac reconstructed the incumbent curves from archived coordinates and merge decisions. A separate Metal pass generated foreground proposals from the pinned ConvNeXt v2 model. Each candidate had to depend on newly admitted foreground and be distinct from both the unmodified Metal graph and the incumbent. The original curve coordinates stayed in every prediction. All existing protected windows were checked for the same matched annotation identities and four scorer components.

## Missed ink

Foreground coverage is the share of scorer-sampled annotation points with a foreground pixel within 4 px. A curve is foreground-deficient when fewer than half of its points are supported at 112/255. The audit reports the random nonselected windows separately from the windows chosen by the raster screen. The latter are enriched for residual visible ink. The percentages describe the sampled curves and use the Mac forward pass. An annotation that is well covered can still be missed when fragments fail to link or a competing prediction wins assignment.

| Cohort | Window sample | Windows | Missed annotations | Foreground-deficient misses | Mean coverage at 112, missed | Mean coverage at 112, matched |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| calib_60 | random nonselected | 59 | 93 | 19 (20.4%) | 80.9% | 98.8% |
| calib_60 | recovery screen | 150 | 278 | 59 (21.2%) | 79.9% | 98.5% |
| other_55 | random nonselected | 54 | 63 | 19 (30.2%) | 72.5% | 98.7% |
| other_55 | recovery screen | 135 | 175 | 59 (33.7%) | 68.2% | 98.4% |
| crowded_5 | random nonselected | 5 | 30 | 0 (0.0%) | 98.6% | 99.5% |
| crowded_5 | recovery screen | 15 | 103 | 0 (0.0%) | 99.7% | 99.0% |

The following traits can overlap. Faintness uses local optical contrast. Crowding uses other annotated curves within 12 px. Discontinuity counts gaps in the scorer-sampled annotation geometry.

| Trait in the random audit | Missed curves | Foreground-deficient |
| --- | ---: | ---: |
| faint | 14 | 14 |
| chromatic | 43 | 0 |
| crowded | 80 | 10 |
| discontinuous | 13 | 1 |

Each audited miss is assigned to the first matching category in the order shown. Coverage uses the union of submitted traces within 4 px of the scorer's annotation samples.

| Miss category | Random nonselected, all 60 | Recovery screen, all 60 | Random nonselected, other 55 | Recovery screen, other 55 |
| --- | ---: | ---: | ---: | ---: |
| An eligible submitted curve was assigned to another annotation | 51 | 125 | 27 | 56 |
| Foreground support below 50% | 19 | 59 | 19 | 59 |
| Foreground present, submitted curve coverage below 50% | 8 | 30 | 7 | 29 |
| Submitted coverage spread across multiple IDs | 2 | 9 | 2 | 7 |
| Submitted coverage present, single-path geometry insufficient | 13 | 55 | 8 | 24 |

## Training and paired replay

The classifier fitted 121,248 eligible pixels (109,631 positive) in 33 training wells. Threshold selection used 114,548 pixels (102,388 positive) in 22 different training wells. Pixel AP was 0.9490 against 0.8762 for uncorrected foreground ranking. AP uses the sampled class mix.

The precision cut was 0.999, with confirmation-pixel FPR 0.0658% and recall 3.01%. The higher-recall cut was 0.998, with FPR 0.7812% and recall 10.62%. The threshold-only ablation lowered foreground admission to 96/255. The graph, section filter, and path acceptance checks were shared.

A label-free full-depth raster screen nominated 163 cores. The screen looked for persistent ridge pixels outside the incumbent. It sent up to three cores per well to the frozen graph. The validation rescored complete wells, including unchanged windows. Confidence intervals resample entire wells within batches.

| Policy | Cohort | Control | Candidate | Gain [95% CI] | Net matches | Added false traces |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Lower foreground threshold | calib_60 | 0.782839 | 0.782839 | +0.000000 [+0.000000, +0.000000] | +0 | 0 |
| Lower foreground threshold | other_55 | 0.803427 | 0.803427 | +0.000000 [+0.000000, +0.000000] | +0 | 0 |
| Learned foreground, precision | calib_60 | 0.782839 | 0.782839 | +0.000000 [+0.000000, +0.000000] | +0 | 0 |
| Learned foreground, precision | other_55 | 0.803427 | 0.803427 | +0.000000 [+0.000000, +0.000000] | +0 | 0 |
| Learned foreground, higher recall | calib_60 | 0.782839 | 0.782839 | +0.000000 [+0.000000, +0.000000] | +0 | 0 |
| Learned foreground, higher recall | other_55 | 0.803427 | 0.803427 | +0.000000 [+0.000000, +0.000000] | +0 | 0 |

The threshold-only policy admitted one proposal in well `7ebbec86` at row 17,600. The proposal lay to the right of the annotated scoring rectangle and contributed no score. The two learned policies admitted zero proposals.

All nine protected matches and the earlier recovered curve remained matched. False traces were counted as increases in individual scoring windows before aggregation.

## Submission gate

No policy reached +0.005 with zero added false traces. No Kaggle upload was attempted.

The training allowlist, model digest, locked policy, per-well audit and scores are in `runs/missed-ink-recovery/`.
