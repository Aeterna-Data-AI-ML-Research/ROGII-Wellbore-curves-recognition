# Count-aware joint selection for Curve2Former

Mac CPU replay over all 2,175 scored windows on 60 calibration wells. The control is Kaggle entry 59390142, 0.7783 public Curve-PQ and 0.780837 in the exact local replay. The prior precision verifier scored 0.80809 with false-trace increases in 190 windows. [Previous verifier and audit](curve2former-verifier-v2.md)

## How the selector chooses a set

The count model fitted 280 native cores from 184 training wells. Its target is the number of distinct annotated identities the raw proposals can match in the official one-to-one assignment. It uses raw count, visibility, query confidence, competing peak margins, lateral spread, spacing and depth coverage before any scoring-zone clipping. The 32 cutoff-selection wells were outside that fit.

The selector maximizes the sum of unary match confidences minus penalties for competing pairs. It forbids pairs with estimated duplicate probability of at least 0.92. It checks every valid subset through 13 available proposals and uses a width-32 beam for larger cores. The count-only comparison ranks the same unary scores independently. Both variants enforce a count cap and a confidence floor. An empty selection uses the incumbent. The count, confidence and pair penalties were selected on 96 development windows.

## Paired calibration result

| Policy | Local Curve-PQ | Gain [95% CI], all 60 | False increases, all 60 | Gain [95% CI], other 55 | False increases, other 55 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Count cap with independent ranking | 0.80943 | +0.02859 [+0.00692, +0.05239] | 239 | +0.00526 [-0.00602, +0.01728] | 115 |
| Joint count and duplicate selection | 0.80928 | +0.02845 [+0.00682, +0.05214] | 232 | +0.00523 [-0.00610, +0.01729] | 106 |
| Joint selection with a precision cutoff | 0.80618 | +0.02535 [+0.00534, +0.04738] | 158 | +0.00342 [-0.00638, +0.01366] | 51 |
| Joint cutoff with zero development false traces | 0.78084 | +0.00000 [+0.00000, +0.00000] | 0 | +0.00000 [+0.00000, +0.00000] | 0 |

On the other 55 wells, the incumbent replay scored 0.801853. The five crowded wells were preidentified in the earlier research. The intervals use 20,000 paired well-bootstrap draws within batches. Both the exact deployment and fold-held-out baseline are recorded per well in the validation artifact.

## What happened to the 11-query concentration

| Output before scoring-zone clipping | Scored routed windows with 11 queries | Mean absolute error against annotation count |
| --- | ---: | ---: |
| Unfiltered proposals | 475 | 1.96 |
| Count cap with independent ranking | 283 | 1.40 |
| Joint count and duplicate selection | 282 | 1.41 |
| Joint selection with a precision cutoff | 172 | 2.09 |
| Joint cutoff with zero development false traces | 0 | 9.92 |

The annotations contained exactly 11 curves in 252 of the 559 scored routed windows. The joint policy brought the number of 11-query outputs closer to that count. The precision setting reduced false traces further and increased count error through undercounting. The zero-error development rule abstained on every routed calibration window.

Among policies with a positive gain, joint selection with a precision cutoff had the fewest false-trace increases. It resolved 106 of the 264 windows flagged in the original verifier audit and added 0 regressions outside that set. Against the fold-held-out recovery reference its gain was +0.02632 with 156 false-trace increases. It recovered 1,618 net window matches against the exact deployed reference.

The query geometry was stitched across adjacent cores, parsed with the official parser and scored as complete query wells. At windows retained by the incumbent, the comparison used the archived exact official scores. A mixed submission archive still needs direct geometry verification. The experiment read the original training partition and calib_60 only. [Incumbent record](convnext-edit-study.md)

**No submission.** No candidate met the clear-gain and zero-added-false-traces gate against both paired references. The public score remains 0.7783.

The local `runs/curve2former-joint-selector/` directory contains the source, protocol, frozen count models, development sweep, per-well validation and per-window count audit.
