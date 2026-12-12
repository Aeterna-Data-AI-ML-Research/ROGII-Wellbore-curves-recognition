# Overnight cross-decoder curve repair

This Mac CPU experiment used the archived local replay of crowding-router entry `59474961` (0.7978 recorded public Curve-PQ). It checked whether replacing or repairing one matched curve can recover geometry where the two experts disagree. The existing Metal router scale-up ran independently.

## Candidate generation

The experiment fixed the router choices and paired nearby tracks by their depth overlap, lateral agreement and separation from the next-best match. It tested full path substitutions, partial repairs between reliable anchors, and isolated two-to-one or one-to-two disagreements. Edits preserve actual upstream polyline parts. A curve sharing touched geometry with a protected window was ineligible.

The official matcher evaluated 2,175 windows across 60 wells. 590 physical windows used Curve2Former in the reconstructed router. The two models supplied coordinates. Cached CN-graph ensemble coordinates served as an additional diagnostic source.

## Annotation-assisted candidate check

For each scoring window, the matcher priced the edits using annotations. A safe diagnostic edit kept all currently matched annotation identities and created zero added false traces. The joint check greedily combined disjoint, individually safe edits and retained the stronger single-edit result if necessary. These gains assume the geometry outside each analyzed window is fixed.

| Repair or source | Calib_60 gain | Improved wells | Largest share of gain | Other 55 gain |
| --- | ---: | ---: | ---: | ---: |
| One-to-one path replacement | +0.006469 | 54 | 23% | +0.006870 |
| Bounded patch between shared anchors | +0.001445 | 48 | 26% | +0.001532 |
| Two-to-one merge or one-to-two split | +0.002145 | 20 | 31% | +0.002323 |
| Alternate router decoder only | +0.006174 | 51 | 24% | +0.006550 |
| CN-graph expert only | +0.004433 | 47 | 33% | +0.004719 |
| Best single edit in each window | +0.007949 | 55 | 19% | +0.008469 |
| Best of the single-edit or disjoint greedy check | +0.008591 | 55 | 18% | +0.009118 |
| Single edits in Curve2Former windows | +0.002590 | 10 | 59% | +0.002623 |
| Single edits in ConvNeXt windows | +0.005359 | 45 | 24% | +0.005846 |

## Frozen label-free repair selector

The selector trained on 88 original training wells and chose cutoffs on 22 separate original training wells. It had 478 labeled options and 215 safe gains. The training proposals use previously cached ConvNeXt and Curve2Former crops. The evaluated router uses full-well expert predictions. Only the two trained decoder directions entered the frozen replay. A policy selects at most one edit per window and edits each incumbent at most once per well. Each changed well was rebuilt and independently checked against the full-well metric.

| Policy | Cohort | Curve-PQ | Gain [95% CI] | Added false | Edited windows | Wells won / lost |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| strict | calib_60 | 0.809694 | +0.000581 [-0.001137, +0.002717] | 13 | 182 | 13 / 11 |
| gain | calib_60 | 0.809694 | +0.000581 [-0.001137, +0.002717] | 13 | 182 | 13 / 11 |
| strict | other_55 | 0.806884 | +0.000597 [-0.001245, +0.002729] | 12 | 156 | 10 / 9 |
| gain | other_55 | 0.806884 | +0.000597 [-0.001245, +0.002729] | 12 | 156 | 10 / 9 |

| Policy | Net window matches on calib_60 | Windows changed beyond edit locations | False increases outside edit locations |
| --- | ---: | ---: | ---: |
| strict | +10 | 178 | 0 |
| gain | +10 | 178 | 0 |

## False-trace attribution

False increases affected 13 windows. Their exact scored assignments lost 5 previously matched annotation identities. Of those, 5 had no eligible pair after the edit. The number of visible predicted traces changed in 8 affected windows.

| Repair | Added false traces |
| --- | ---: |
| One-to-one path replacement | 11 |
| Two-to-one merge or one-to-two split | 1 |
| Bounded patch between shared anchors | 1 |

## Protection and submission

The nine earlier protected matches and the recovered curve survived the locked-window checks.
No frozen policy met the +0.005 gain and zero-added-false-trace gate.
No Kaggle submission was made.

Code, per-well scores and the frozen selector are in `runs/overnight-identity-repair/`.
