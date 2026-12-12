# ROG05 · Visibility and match-preserving veto for ROG02 swaps

The Mac CPU replay compared ROG05 with entry 59474961 and reproduced ROG02 using the official scorer. It covered all 60 calibration wells. The other 55 exclude the five previously designated audit wells. The nine protected matches and the previously recovered curve were retained.

## Root cause audit

| Well | Window top | ROG02 action | Reason for false increase | ROG05 kept edit | False increase under ROG05 |
| --- | ---: | --- | --- | --- | ---: |
| `1edb022d` | 142400 | replace | new visible trace | yes | 1 |
| `2559e1f3` | 84800 | component | new visible trace | no | 0 |
| `64f8e6f3` | 51200 | patch | new visible trace | yes | 1 |
| `64f8e6f3` | 118400 | replace | new visible trace | yes | 1 |
| `b4350b0c` | 35200 | replace | new visible trace | yes | 1 |

ROG05 fixed 1 of the 5 false-increase windows. The comparison also checks for newly unmatched curve IDs when the false count is unchanged.

## Frozen veto

ROG05 keeps the ROG02 nomination fixed and either accepts it or restores the original physical curve. The veto uses bidirectional geometric agreement, depth coverage, local visibility probes, part lengths and competing tracks. ExtraTrees used 445 examples (380 safe) from 88 original backbone training wells. The safety cutoff of 0.675 was selected on 22 separate original training wells. It retained 15 of 15 held-out nominations with zero added false traces, newly unmatched donor traces, or lost matches. No calib_60 outcome was used to select the cutoff.

## Paired Mac scores

| Cohort | 59474961 | ROG02 | ROG05 | Gain vs 59474961 [95% CI] | Gain vs ROG02 | ROG02 / ROG05 added false |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| calib_60 | 0.809113 | 0.809899 | 0.809932 | +0.000819 [+0.000158, +0.001677] | +0.000033 | 5 / 4 |
| other_55 | 0.806287 | 0.807137 | 0.807131 | +0.000844 [+0.000122, +0.001734] | -0.000006 | 4 / 4 |

The 95% intervals use 20,000 batch-stratified paired well resamples. On calib_60, ROG05 kept 130/138 edits, retained 6/6 new annotation matches from ROG02 and kept the full ROG02 score gain in 162/175 improved windows. It introduced 5 newly unmatched curve IDs.

## Annotation-assisted rollback

Keeping the better safe state independently in each scoring window would give +0.001149 on calib_60 and +0.001203 on the other 55. This diagnostic assumes access to annotations for the rollback decision and evaluates the existing ROG02 edits only.

## Submission decision

The initial validation decision was to hold ROG05. Its gain fell below +0.005, with four added false traces on calib_60. The user subsequently authorized a public probe. Entry **59733235** completed at **0.7987 public Curve-PQ**. [Submission record](rog05-07-kaggle.md) · [Comparison with 59474961](rog-public-score-audit.md)

Frozen policy, per-well scores and audit data are in `runs/rog05/`.
