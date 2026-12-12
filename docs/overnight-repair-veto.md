# Match-preserving veto for whole-path replacements

The Mac CPU replay used the physical local replay of entry `59474961`. The controls scored 0.809113 on calib_60 and 0.806287 on the other 55. All nine protected identities and the previously recovered curve survived. The veto can remove a parent edit and leaves the original geometry in place at that location.

## Audit of the 11 false whole-path replacements

Each event was reproduced against the exact physical assignments. The table groups each false increase by its primary scoring mechanism. The detailed archive records any annotation identities that also lost a match.

| Primary scoring mechanism | Windows |
| --- | ---: |
| Increase in the number of traces in the scoring zone | 6 |
| Previously matched annotation lost its last eligible path | 5 |

5 previous annotation assignments were lost across the 11 windows. 5 had no eligible path after replacement.

## Frozen veto and paired scores

The fit used 499 examples from 88 original training wells. It set thresholds on 22 separate original training wells. The learned veto used bidirectional geometric coverage, depth span, nearby competing paths and the earlier selector scores. The geometry veto required bilateral four-pixel agreement before replacing a whole path. The shortlist of parent edits stayed fixed, so declining one edit did not admit an alternative. Each changed well was independently verified with the complete-well scorer. Intervals use 20,000 batch-stratified paired well resamples.

| Policy | Cohort | Curve-PQ | Gain [95% CI] | Added false traces | Net window matches | Vetoes |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| learned | calib_60 | 0.809694 | +0.000581 [-0.001137, +0.002717] | 13 | +10 | 0 |
| learned | other_55 | 0.806884 | +0.000597 [-0.001245, +0.002729] | 12 | +8 | 0 |
| geometry | calib_60 | 0.809899 | +0.000786 [+0.000114, +0.001658] | 5 | +5 | 44 |
| geometry | other_55 | 0.807137 | +0.000850 [+0.000125, +0.001738] | 4 | +4 | 43 |

## Submission decision

No veto met +0.005 Curve-PQ with zero added false traces. No Kaggle submission was made.

Run artifacts and per-window assignments are in `runs/overnight-repair-veto/`.
