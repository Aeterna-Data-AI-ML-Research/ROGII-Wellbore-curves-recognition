# ROG36 joint fragment selector

ROG36 tested whether a learned selector could use ROG35's top-five shortlist on unlabeled wells. ROG35's +0.007052 gain on 60 wells used annotations to choose the edits. ROG36 used annotations only to produce training and threshold outcomes.

| Cohort | 59474961 | ROG36 | Gain | Edits | Added false traces |
| --- | ---: | ---: | ---: | ---: | ---: |
| calib_60 | 0.809113 | 0.809113 | 0.000000 | 0 | 0 |
| Other 55 | 0.806287 | 0.806287 | 0.000000 | 0 | 0 |

The selector compared single edits and compatible pairs. It used the existing out-of-fold ROG34 scores, shortlist ranks and action metadata as inputs. Two gradient-boosted classifiers trained on 14,889 options from 27 routed training wells estimated safe improvement and assignment risk. The other 12 training wells supplied 59 top choices for threshold selection. Their inherited first-stage fold scores can share upstream training data with the selector's fit wells, so the threshold result is a development diagnostic.

No cutoff on the threshold wells retained a positive mean gain above the highest unsafe choice. The frozen policy kept the original curves throughout calibration. The nine protected matches and recovered curve were preserved. The other 55 are a subset of the 60. No Kaggle slot was used.

The local artifacts are under `runs/rog36/`. The policy and its model hash are in `policy.json`. The paired results are in `results.json`.
