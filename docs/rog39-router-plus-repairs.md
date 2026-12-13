# ROG39: ROG37 routing with ROG07 curve repairs

**13 December 2026. ROG39 scored 0.7996 public as entry 59778450, the highest in this project and +0.0018 over entry 59474961. It passed the submission gate on calib_60 with +0.006713 and zero added false traces. Two wells supply 91% of that local gain.**

ROG37 changes which model is used in 69 test wells. ROG07 repairs individual curves. Both scored 0.7987 public. ROG39 applies the frozen ROG07 policy on top of ROG37's routing, with no new training or tuning.

## Paired scores

Routing is held out: each calib_60 well is routed by a model that did not train on it, using the five folds behind the 0.809113 control. The refit also trains on the 223 `phase2_linker_fit` wells. Replaying the control folds matched the stored predictions to 2e-16.

| Candidate | calib_60 (gain) [95% CI] | Other 55 (gain) [95% CI] | Added false |
| --- | ---: | ---: | ---: |
| Control 59474961 | 0.809113 | 0.806287 | 0 |
| ROG07 | 0.810073 (+0.000960) | 0.807305 (+0.001018) | 0 |
| ROG37 | 0.815236 (+0.006123) [0, +0.017028] | 0.812967 (+0.006679) [0, +0.017113] | 0 |
| **ROG39** | **0.815826 (+0.006713)** [+0.000444, +0.017101] | **0.813581 (+0.007294)** [+0.000463, +0.017712] | 0 |

ROG39 improves 17 wells and lowers two by 0.0006 each. Its gain over ROG07 is +0.005753 [0, +0.015920].

## What limits the result

- **The new routing changes only two of the 60 wells.** `1eb7cc1b` rises from 0.391 to 0.678 and `dd7da201` from 0.485 to 0.566. Without both, the mean gain is +0.00061.
- **The gain comes from fewer false traces.** In those wells spurious traces fall from 481 to 75, while matches fall from 503 to 399.
- **The repairs do not add up fully.** ROG07's repair gain on `1eb7cc1b` (+0.022) disappears because the rerouted windows now use Curve2Former.
- **calib_60 overstates transfer.** ROG37 gained +0.0061 here, +0.0021 on 197 fresh wells and +0.0009 public.

**Public result: 0.7996.** The estimate before submission was 0.799–0.800. The public gains of ROG07 and ROG37 (+0.0009 each) added in full. The public score covers about 30% of the test wells and is rounded to four decimals, so it does not settle how much the private score will gain.

## Test archive

The 931 wells with unchanged routing reuse ROG07's submitted cells. The policy was rerun on the 69 rerouted wells: 49 received 142 edits, and five protected wells kept their ROG37 curves. On six unchanged wells the same code reproduced ROG07's output exactly. All 1,000 rows passed the official parser in sample order. SHA-256 `150928bd03bb925284140cca98e269d972eb3bea34b6a391b8373845f393ce11`.

Code, per-well scores and the archive are in `runs/rog39/` (Git-ignored). [ROG37](rog37-38-router-scaleup.md) · [ROG07](rog07-match-recovery.md)
