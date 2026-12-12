# ROG06 · Visibility guard for ROG02

The Mac CPU replay compared entry 59474961, ROG02 and ROG06 across all 60 calibration wells. It used the official scorer and also reports the subset of 55 wells outside the five audit wells. All nine protected matches and the previously recovered curve stayed matched.

## Frozen visibility rule

ROG06 tests only edits nominated by ROG02. Each probe counts curves with a continuous run long enough to be visible to the scorer. The guard compares the incumbent and proposed edit across full-width windows, lateral half-planes and strips at least 96 pixels wide. It places horizontal edges on an eight-pixel grid and repeats the visibility check over full, half, quarter and overlapping depth spans. It always rejects increased full-window trace count. The additional exposure cutoffs allow small changes. Probe rectangles use native coordinates and do not require the true scoring zones.

Calibration used 445 candidate actions from 88 training wells and 15 ROG02 nominations from 22 separate training wells. The final rule retained 13/15 nominations on the cutoff set with zero false increases, unmatched donor traces, or lost matches. Calibration required at least 80% of the full-width-only holdout gain. The chosen rule kept 89.4% and minimized training false increases among eligible rules. The rule was frozen before the calib_60 replay.

| Exposure budget | Full depth | Depth probes |
| --- | ---: | ---: |
| Half-plane | 64 | 2048 |
| Wide strip | 16 | 384 |

Half-plane budgets are in pixels. Strip budgets are in pixel equivalents after normalizing the exposed rectangle-grid area by image width.

## The five ROG02 false-trace windows

| Well | Window top | ROG02 edit | ROG06 kept edit | ROG06 added false |
| --- | ---: | --- | --- | ---: |
| `1edb022d` | 142400 | replace | no | 0 |
| `2559e1f3` | 84800 | component | no | 0 |
| `64f8e6f3` | 51200 | patch | no | 0 |
| `64f8e6f3` | 118400 | replace | no | 0 |
| `b4350b0c` | 35200 | replace | no | 0 |

ROG06 eliminated 5 of the five original false increases. Across calib_60 it added 0 false traces by count and produced 0 newly unmatched curve IDs.

## Paired full-well scores

| Cohort | 59474961 | ROG02 | ROG06 | Gain vs 59474961 [95% CI] | Change vs ROG02 | Added false |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| calib_60 | 0.809113 | 0.809899 | 0.809995 | +0.000882 [+0.000279, +0.001676] | +0.000096 | 0 |
| other_55 | 0.806287 | 0.807137 | 0.807241 | +0.000954 [+0.000299, +0.001774] | +0.000104 | 0 |

The confidence intervals use 20,000 batch-stratified paired well resamples. On calib_60, ROG06 kept 107/138 edits and retained 3/6 annotation matches gained by ROG02. It preserved the full gain in 156/175 windows improved by ROG02.

## Submission decision

The initial validation decision was to hold ROG06. Its gain fell below +0.005, with zero added false traces on calib_60. The user subsequently authorized a public probe. Entry **59733404** completed at **0.7985 public Curve-PQ**. [Submission record](rog05-07-kaggle.md) · [Comparison with 59474961](rog-public-score-audit.md)

Frozen calibration, per-well scores and visibility audits are in `runs/rog06/`.
