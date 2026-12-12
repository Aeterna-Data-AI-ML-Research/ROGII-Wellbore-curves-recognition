# ROG07 · Track-supported recovery after the ROG06 visibility guard

This Mac CPU comparison used the official scorer over 60 complete wells. The 55-well view excludes the five designated audit wells. All nine protected matches and the previously recovered curve stayed matched.

## Why ROG06 lost three ROG02 matches

| Well | Window top | Edit | Visible traces before → ROG02 | ROG06 veto | ROG07 decision | Recovered |
| --- | ---: | --- | ---: | --- | --- | ---: |
| `2559e1f3` | 94400 | replace | 11 → 11 | core side, core strip | restored | 1/1 |
| `3cb9e4b0` | 99200 | component | 11 → 12 | core count, core side, core strip | restored | 1/1 |
| `5e4d4372` | 92800 | component | 11 → 12 | core count, core side, core strip, tiled strip | restored | 1/1 |

Two edits were one-to-two splits. Each added a visible prediction and a true match in its original scoring window. The whole-path swap kept the visible and matched counts fixed but changed the annotation assignment. ROG06 rejected its larger exposure in rectangular probes.

## Frozen recovery rule

ROG07 keeps every edit already accepted by ROG06. For rejected one-to-two splits, it checks that both proposed paths reuse distinct samples of the incumbent, stay distinct, and avoid duplicating an existing neighboring trace. For a rejected whole-path swap, it requires unchanged full-window visibility and substantial shared depth support. The ranker uses local scan ink, branch support, competing curves and visibility measurements. The three audited labels were used to verify the cause and track recovery after inference. The model and cutoffs used original training wells only.

Training used 294 examples with 137 safe gains across the two edit types. The cutoff set contains rejected edits from 22 separate training wells. Split calibration also used five-fold, well-grouped out-of-fold training predictions because the holdout contained no positive splits.

| Edit | Cutoff examples | Safe gains | Approved on cutoff set | Probability cutoff |
| --- | ---: | ---: | ---: | ---: |
| split | 18 | 9 | 6 | 0.700 |
| swap | 21 | 6 | 7 | 0.500 |

## Paired scores

| Cohort | 59474961 | ROG06 | ROG07 | Gain vs 59474961 [95% CI] | Change vs ROG06 | Added false |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| calib_60 | 0.809113 | 0.809995 | 0.810073 | +0.000960 [+0.000327, +0.001801] | +0.000078 | 0 |
| other_55 | 0.806287 | 0.807241 | 0.807305 | +0.001018 [+0.000333, +0.001884] | +0.000064 | 0 |

The intervals use 20,000 batch-stratified paired well resamples. ROG07 restored 9 rejected edits, recovered 3 of the 3 target matches and produced 0 newly unmatched curve IDs.

## Annotation-assisted diagnostic

Reapplying just the three audited edits with annotation knowledge added +0.000044 on calib_60 and +0.000022 on the other 55 over ROG06. It produced 0 false trace increases and 0 newly unmatched curve IDs across the affected wells. The labeled diagnostic was kept separate from the ROG07 inference policy.

## Submission decision

The initial validation decision was to hold ROG07. Its gain fell below +0.005, with zero added false traces on calib_60. The user subsequently authorized a public probe. Entry **59733245** completed at **0.7987 public Curve-PQ**. [Submission record](rog05-07-kaggle.md) · [Comparison with 59474961](rog-public-score-audit.md)

The frozen training policy, exact audit and per-well validation are in `runs/rog07/`.
