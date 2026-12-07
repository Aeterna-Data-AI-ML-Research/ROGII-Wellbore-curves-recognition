# Oracle-trained assignment veto with expanded training wells

The Mac replay used the physical predictions of Kaggle entry `59453002` (0.7805 public). The local baseline scored 0.782839 on calib_60 and 0.803427 on the other 55 wells. All 60 wells and 2,175 scoring windows were paired. Every policy preserved all nine protected matches and the earlier recovered curve.

## Expanded oracle supervision

The Mac generated frozen ConvNeXt and legacy paths on 110 additional original training wells across 11 batches and built 127 usable core scenarios. It reused pinned Curve2Former proposals, selected one cached window per well, and capped the training scan width at 2,050 pixels. The native and legacy paths were decoded in crops with 640 rows of depth context where available. The legacy occupancy scenarios approximate the registered entry's incumbent mix.

88 new wells were assigned to fitting. 88 supplied action examples. Cutoffs used 22 separate new training wells and 33 earlier original-training confirmation wells. The fit excluded all calibration and sealed evaluation IDs.

The training oracle enumerated exact scorer assignments for 10,566 candidate subsets and labeled 4,299 actions. It required zero false increases and preserved as many parent assignments as possible before choosing the best local score. It recommended vetoing 1,705 action instances. The training candidate sets included previously declined proposals and competing replacement options. Affinity features were generated out of fold by well. Deployment thresholds and model weights were frozen before the full-well replay.

The action veto imitates individual oracle decisions and checks the predicted risk of losing an assignment after each removal. The joint veto compares all subsets of the at-most-four previously committed actions. Inference uses scan pixels and predicted paths at the same 380 routed windows. It can remove an existing action and cannot introduce an alternative path.

## Training-only operating points

| Policy | Vetoes on parent plan | Parent assignments lost | Added false | Stress-plan added false |
| --- | ---: | ---: | ---: | ---: |
| Oracle action veto, retention | 1 | 0 | 6 | 15 |
| Oracle action veto, gain | 1 | 0 | 6 | 15 |
| Oracle subset veto, retention | 1 | 0 | 6 | 19 |
| Oracle subset veto, gain | 1 | 0 | 6 | 19 |
| Oracle subset veto, precision | 1 | 0 | 6 | 19 |

The parent plan produced 5 added false traces in the new confirmation wells and 1 in the earlier confirmation wells. The broader stress plans produced 14 and 5, respectively.

## Paired Mac results

| Policy | Cohort | Curve-PQ | Gain [95% CI] | Net matches | Prior recoveries retained | Added false | New unmatched |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Prior joint filter | calib_60 | 0.787373 | +0.004534 [+0.001533, +0.007789] | +321 | 326/326 | 95 | 77 |
| Prior joint filter | other_55 | 0.804713 | +0.001286 [-0.000432, +0.003158] | +130 | 134/134 | 79 | 69 |
| Oracle action veto, retention | calib_60 | 0.787862 | +0.005023 [+0.002182, +0.008174] | +320 | 325/326 | 70 | 57 |
| Oracle action veto, retention | other_55 | 0.805247 | +0.001820 [+0.000379, +0.003556] | +129 | 133/134 | 54 | 49 |
| Oracle action veto, gain | calib_60 | 0.787862 | +0.005023 [+0.002182, +0.008174] | +320 | 325/326 | 70 | 57 |
| Oracle action veto, gain | other_55 | 0.805247 | +0.001820 [+0.000379, +0.003556] | +129 | 133/134 | 54 | 49 |
| Oracle subset veto, retention | calib_60 | 0.787314 | +0.004475 [+0.001473, +0.007753] | +319 | 324/326 | 95 | 76 |
| Oracle subset veto, retention | other_55 | 0.804650 | +0.001223 [-0.000505, +0.003113] | +128 | 132/134 | 79 | 68 |
| Oracle subset veto, gain | calib_60 | 0.787314 | +0.004475 [+0.001473, +0.007753] | +319 | 324/326 | 95 | 76 |
| Oracle subset veto, gain | other_55 | 0.804650 | +0.001223 [-0.000505, +0.003113] | +128 | 132/134 | 79 | 68 |
| Oracle subset veto, precision | calib_60 | 0.787315 | +0.004476 [+0.001474, +0.007754] | +319 | 324/326 | 95 | 76 |
| Oracle subset veto, precision | other_55 | 0.804650 | +0.001223 [-0.000505, +0.003113] | +128 | 132/134 | 79 | 68 |

Confidence intervals use 20,000 batch-stratified paired well resamples.

The earlier occupied-slot veto gained +0.004883 on calib_60 with 318 net matches and 68 added false traces. The annotation-assisted diagnostic on these same parent actions gained +0.005912 with 323 net matches and zero added false traces. Its choices used calibration labels and were excluded from fitting, cutoff selection and submission eligibility.

The strongest action veto removed Query 9 from well `6a80b721` at row 20,800. That path had pair F 1.000 against the previously recovered annotation. Removing it left that annotation unmatched and kept the window false count at 1. The frozen model assigned the action a veto probability of 0.751 and a match-preservation probability of 0.122.

## Submission decision

The frozen policies did not meet +0.005 Curve-PQ, zero added false traces, and 321 retained net matches together. No Kaggle upload was attempted.

## Reproduction

Run from `runs/oracle-veto-expansion/` with the project Python environment. The geometry stage uses the Mac Metal backend. The frozen-model replay and the report run on the CPU.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python mine_geometry.py select
python mine_geometry.py generate
python cache_labels.py
python build_scenes.py
python fit_oracle_distill.py
python replay_oracle_distill.py
python report_oracle_distill.py /tmp/oracle-veto-expansion.md
```

The expanded manifest, fit and cutoff receipts, frozen policies and full paired replays are in the same run directory.
