# Curve2Former false-trace audit and verifier retraining

The Mac replay reproduced all **264** windows where the first verifier increased false traces against Kaggle entry 59390142 (0.7783 public). The deployment replay scored 0.780837 over 2,175 scored windows on 60 calibration wells. [First verifier report](curve2former-verifier.md)

## Why there were 264 regressions

The 264 windows contained **463 unmatched output traces** and **424 more false traces than the incumbent in those windows**. The incumbent already had false traces in some of them. The query branch emitted more total predictions than the incumbent in 256 windows and recovered more matches in 218. Exactly 11 scoreable predictions survived in 192 of the 264 windows. These counts point to a query-set problem, where several individually plausible curves compete for one annotation.

| Cause among unmatched output traces | All 264 windows | Crowded five | Other 55 wells |
| --- | ---: | ---: | ---: |
| Multiple queries eligible for the same annotation | 327 | 209 | 118 |
| Away from the best annotation | 59 | 0 | 59 |
| Sustained offset beside an annotation | 10 | 1 | 9 |
| Broad or mixed path with low precision | 60 | 5 | 55 |
| Short or fragmented coverage | 0 | 0 | 0 |
| Other alignment errors | 7 | 0 | 7 |

The audit ran the official matcher against assembled output coordinates and reconciled each well against the first verifier. It measured precision and recall at four pixels before applying the 0.50 pair threshold. Each unmatched output is assigned one primary cause. Match-eligible duplicates take precedence. An offset case requires a similar path 5–65 pixels away through sustained shared depths. The diagnoses use labels.

## More training proposals and learned competition

Metal inference generated genuine proposals on **88 additional training wells**, sampled across all 11 training batches from crowded cores and cores near changes in the annotated curve count. The combined training set used 184 wells. The genuine proposals were 1,231 matches, 337 duplicates, 22 parallel negatives and 394 other negatives. The 88 additional wells supplied 11 genuine parallel negatives. A comparison used 55 supplemental curves shifted onto visible parallel ink in training scans. Each auxiliary curve had strong ridge support and fell below the match threshold for every annotation. Only genuine proposals were used for cutoff selection and evaluation.

The pair model learned from 458 pairs that shared their best annotation and 1,532 pairs which matched different annotated identities. It sees overlap at common depths, lateral separation, relative geometry and query-embedding similarity. It ranks survivors by the unary verifier’s match confidence. Unary and pair cutoffs were selected only on the same 32 held-out development wells.

## Paired calibration result

| Policy | Local score, all 60 | Gain [95% CI], all 60 | False increases, all 60 | Gain [95% CI], other 55 | False increases, other 55 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Expanded data, original features | 0.80807 | +0.02723 [+0.00497, +0.05142] | 328 | +0.00376 [-0.00871, +0.01623] | 185 |
| Parallel context, real proposals | 0.80886 | +0.02802 [+0.00623, +0.05196] | 316 | +0.00458 [-0.00667, +0.01673] | 175 |
| Parallel context, precision cutoff | 0.80773 | +0.02690 [+0.00582, +0.05004] | 192 | +0.00408 [-0.00657, +0.01542] | 78 |
| Parallel context, zero dev errors cutoff | 0.78084 | +0.00000 [+0.00000, +0.00000] | 0 | +0.00000 [+0.00000, +0.00000] | 0 |
| Parallel context and mined ridges | 0.80788 | +0.02704 [+0.00478, +0.05127] | 337 | +0.00357 [-0.00887, +0.01602] | 189 |
| Mined ridges, precision cutoff | 0.80809 | +0.02725 [+0.00632, +0.05026] | 191 | +0.00439 [-0.00618, +0.01550] | 76 |
| Mined ridges, zero dev errors cutoff | 0.78084 | +0.00000 [+0.00000, +0.00000] | 0 | +0.00000 [+0.00000, +0.00000] | 0 |
| Mined ridges and duplicate-pair model | 0.80862 | +0.02778 [+0.00568, +0.05186] | 309 | +0.00439 [-0.00767, +0.01693] | 165 |
| Mined ridges, precision cutoff and duplicate-pair model | 0.80809 | +0.02725 [+0.00635, +0.05024] | 190 | +0.00443 [-0.00618, +0.01553] | 75 |

The precision verifier with duplicate suppression recovered 1,850 net window matches. Compared with the first verifier, it reduced false-trace increases from 264 to 190 and lowered local Curve-PQ from 0.80917 to 0.80809. The change came mainly from the stricter unary cutoff. Adding pair suppression at that cutoff moved false-trace increase windows from 191 to 190. The zero-error development cutoff abstained on every routed calibration window. On the fold-held-out recovery replay, the precision verifier with pair suppression gained +0.02823 across all 60 wells with 187 false-trace increases. On the other 55 it gained +0.00462 with 72 increases.

Confidence intervals use 20,000 paired bootstrap draws of whole wells within batch. Both reference policies, per-well scores, retained categories and curve-cap counts are in the local run. The incumbent predictions use their exact archived window scores. The query outputs were assembled as integer polylines, checked by the official parser and scored as full wells. The mixed archive still needs direct geometry verification.

**No candidate passed the submission gate.** The Mac experiment made no new Kaggle submission. The gate requires a clear positive mean gain, fewer missed curves, improvement across wells and zero windows with increased false traces under both paired references.

The full per-window audit, frozen model digests, proposal caches and paired results are in the local `runs/curve2former-verifier-v2/` directory. The previously sealed cohorts stayed closed.
