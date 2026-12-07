# Assignment veto for false Curve2Former additions

The full-well Mac replay compared each policy against entry `59453002` (0.7805 public). The local control scored 0.782839 on calib_60 and 0.803427 on the other 55. The earlier joint filter added 95 false traces and recovered 321 net matches from 326 new and five lost window-level assignments. All nine protected matches and the previously recovered curve survived every replay.

## Audit of the 95 false increases

The official score and assignment were reconstructed in 71 windows. Counts below identify a newly spurious row relative to the baseline in the same window.

| Assignment outcome | Traces |
| --- | ---: |
| Addition eligible only for already-covered annotations | 41 |
| Previously matched incumbent became spurious | 27 |
| Addition with no eligible annotation | 24 |
| Replacement left unmatched | 4 |
| Unmatched addition eligible for an initially missed annotation | 1 |
| Previously spurious trace removed in those windows | -2 |
| Added false traces counted by the gate | 95 |

## Frozen veto policies

All vetoes started with the exact coordinate plan of the previous joint filter. The learned veto estimated whether withholding a planned action removes a false trace and whether the removal loses a currently matched annotation. A one-to-one proxy assignment used fitted Query-to-incumbent affinity and a private slot for each potentially novel curve. Its occupied-slot variant vetoed additions that had a sufficiently stronger claim on an incumbent.

Five well-grouped folds generated 985 out-of-fold action effects for fitting. Of these, 202 benefited from a veto without losing an annotation and 596 supported a match that would be lost. Cutoffs used 33 separate original training wells. Two policies also used a broader training-only proposal plan to measure candidate competition under heavier load. Calibration labels were used for scoring and diagnosis after the policies were fixed.

| Policy | Training holdout vetoes on the original plan | Holdout parent matches lost | Holdout added false traces |
| --- | ---: | ---: | ---: |
| Learned veto, preserve matches | 0 | 0 | 1 |
| Learned veto, training gain | 0 | 0 | 1 |
| Learned veto, zero false on training holdout | 16 | 13 | 0 |
| Learned veto, broader training plans | 0 | 0 | 1 |
| Occupied-slot veto | 0 | 0 | 1 |

## Paired validation against 59453002

| Policy | Cohort | Curve-PQ | Gain [95% CI] | Net matches | Earlier recoveries retained | Added false | Vetoes |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Parent joint filter | calib_60 | 0.787373 | +0.004534 [+0.001533, +0.007789] | +321 | 326/326 | 95 | 0 |
| Parent joint filter | other_55 | 0.804713 | +0.001286 [-0.000432, +0.003158] | +130 | 134/134 | 79 | 0 |
| Learned veto, preserve matches | calib_60 | 0.787370 | +0.004531 [+0.001532, +0.007787] | +321 | 326/326 | 95 | 1 |
| Learned veto, preserve matches | other_55 | 0.804713 | +0.001286 [-0.000432, +0.003158] | +130 | 134/134 | 79 | 0 |
| Learned veto, training gain | calib_60 | 0.787370 | +0.004531 [+0.001532, +0.007787] | +321 | 326/326 | 95 | 1 |
| Learned veto, training gain | other_55 | 0.804713 | +0.001286 [-0.000432, +0.003158] | +130 | 134/134 | 79 | 0 |
| Learned veto, zero false on training holdout | calib_60 | 0.784421 | +0.001581 [-0.000005, +0.003693] | +100 | 101/326 | 42 | 313 |
| Learned veto, zero false on training holdout | other_55 | 0.803736 | +0.000309 [-0.000573, +0.001184] | +46 | 46/134 | 39 | 157 |
| Learned veto, broader training plans | calib_60 | 0.787248 | +0.004409 [+0.001414, +0.007642] | +316 | 321/326 | 94 | 12 |
| Learned veto, broader training plans | other_55 | 0.804591 | +0.001164 [-0.000553, +0.003006] | +126 | 130/134 | 78 | 9 |
| Occupied-slot veto | calib_60 | 0.787723 | +0.004883 [+0.002013, +0.008066] | +318 | 323/326 | 68 | 33 |
| Occupied-slot veto | other_55 | 0.805087 | +0.001660 [+0.000214, +0.003411] | +127 | 131/134 | 53 | 32 |

The occupied-slot veto omitted 15 audited already-covered additions and 5 audited unsupported additions. It lowered added false traces from 95 to 68 and kept 323 of 326 original recoveries. The learned match-preserving rule kept all 326 and left 95 false increases.

The original plan exposed one added false trace on the training-only threshold set. The broader training proposal plan exposed five. This gave the cutoff search few examples of the errors observed in the full-well replay.

## Annotation-assisted diagnostic

Every subset of up to four parent actions per scored window was checked with the annotations. The highest-score zero-false subsets were then assembled into complete physical well predictions and scored again. The reconstruction covers interactions caused by clipping and resampling outside the selected windows. This diagnostic used scoring labels to decide which actions to retain.

| Cohort | Curve-PQ | Gain | Net matches | Retained earlier recoveries | Added false | New unmatched |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| calib_60 | 0.788752 | +0.005912 | +323 | 326/326 | 0 | 0 |
| other_55 | 0.806113 | +0.002687 | +132 | 134/134 | 0 | 0 |

## Submission decision

No frozen policy achieved +0.005 or more with zero added false traces and at least 321 net matches. No Kaggle upload was attempted.

The exact per-window audit, frozen artifacts, paired predictions and diagnostic replay are in `runs/assignment-veto/`.
