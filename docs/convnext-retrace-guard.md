# Guarding ConvNeXt zigzag cleanup

The experiment ran on the Mac using all 2,175 official scorer windows in calib_60. The primary reference is entry 59390142 with public Curve-PQ 0.7783. Its local replay is 0.780837 on all 60 and 0.801853 on the other 55. Those 55 exclude the five previously identified crowded wells.

## Why the match was lost

In `3b5e6289` at row 20,800, the unedited pair F was 0.51228, and the wide cleanup moved it to 0.45907. The official scorer samples every pixel of path length. Relative to removing exact repeated edges alone, the wide cleanup removed 650 net prediction samples. 607 of those had been within four pixels of the annotation. Precision fell from 34.87% to 30.15%. Recall stayed at 96.21%, with zero annotated points gaining or losing distance support. The edit shortened an already aligned portion, leaving the unmatched geometry with more weight in the precision denominator.

In `803c8cd5` at row 59,200, the wide cleanup removed 8,729 net prediction samples, of which 2,430 had official support. Precision increased from 32.74% to 40.82% with recall at 100%. Pair F rose from 0.49325 to 0.57980.

## Guards

The guard compares full unmasked curve arc length before and after the candidate cleanup in fixed 1,600-row depth windows. It keeps exact repeated-edge removal and selectively applies the wide ribbon edits. The distributed version additionally requires at least a 25% arc reduction in three 400-row quarters, each with at least 50 pixels of original arc.

The known loss had 7.41% proposed arc removal and zero qualifying quarters. The known recovery had 62.27% proposed arc removal and four qualifying quarters. These cases motivated a retrospective guard. The acceptance rule uses no ground truth, case ID, scan image or annotation zone. Existing gaps, identities and protected crossing rows carry through from the previous cleanup.

## Public 0.7783 entry replay

| Guard | Wells | Curve-PQ | Paired delta [95% CI] | Net matches | False-trace increases | Prior recovery kept |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| At least one-third of arc removed | 60 | 0.780911 | +0.000074 [+0.000000, +0.000210] | +1 | 0 | Yes |
| At least one-third of arc removed | 55 | 0.801935 | +0.000082 [+0.000001, +0.000229] | +1 | 0 | Yes |
| At least half of arc removed | 60 | 0.780907 | +0.000069 [+0.000004, +0.000189] | +1 | 0 | Yes |
| At least half of arc removed | 55 | 0.801928 | +0.000075 [+0.000003, +0.000205] | +1 | 0 | Yes |
| One-third overall and three supported quarters | 60 | 0.780913 | +0.000076 [+0.000002, +0.000212] | +1 | 0 | Yes |
| One-third overall and three supported quarters | 55 | 0.801937 | +0.000084 [+0.000004, +0.000232] | +1 | 0 | Yes |

The previously lost annotation was retained by At least one-third of arc removed, At least half of arc removed, One-third overall and three supported quarters.

## Fold-held-out reference

| Guard | Wells | Curve-PQ | Paired delta [95% CI] | Net matches | False-trace increases | Prior recovery kept |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| At least one-third of arc removed | 60 | 0.778559 | +0.000074 [+0.000000, +0.000210] | +1 | 0 | Yes |
| At least one-third of arc removed | 55 | 0.800285 | +0.000082 [+0.000001, +0.000229] | +1 | 0 | Yes |
| At least half of arc removed | 60 | 0.778554 | +0.000069 [+0.000004, +0.000189] | +1 | 0 | Yes |
| At least half of arc removed | 55 | 0.800278 | +0.000075 [+0.000003, +0.000205] | +1 | 0 | Yes |
| One-third overall and three supported quarters | 60 | 0.778561 | +0.000076 [+0.000003, +0.000212] | +1 | 0 | Yes |
| One-third overall and three supported quarters | 55 | 0.800287 | +0.000084 [+0.000004, +0.000232] | +1 | 0 | Yes |

The previously lost annotation was retained by At least one-third of arc removed, At least half of arc removed, One-third overall and three supported quarters.

The submission gate requires at least +0.002, a positive 95% batch-stratified paired bootstrap lower bound, at least five improved wells, fewer misses, preservation of the target recovery, zero false-trace increases and zero emptied wells on both references.

**No guard qualified for Kaggle submission.**
