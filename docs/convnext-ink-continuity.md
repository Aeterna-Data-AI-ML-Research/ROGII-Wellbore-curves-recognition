# Pruning off-track ConvNeXt segments with ink and continuity

All scoring ran on the Mac using 2,175 windows across calib_60. The reference is entry 59390142, public Curve-PQ 0.7783. Its local replay scored 0.780837 on all 60 and 0.801853 on the other 55. The other 55 exclude the five previously identified crowded wells. Results also use the fold-held-out recovery reference.

## Geometry and ink evidence

All three variants start from exact repeated-edge removal and the previous three-quarter zigzag guard. The pruning rules sample at four-pixel intervals and measure both darkness and chroma in a small neighborhood around each sample. Image evidence and continuity along the existing polyline select the cuts.

- Interior pruning requires a weak-ink run at least 56 pixels long, strong ink on both sides, and a substantial detour or lateral jump between tracks. A short dark interruption can belong to the run, such as a printed grid crossing.
- Terminal pruning additionally tests weak ends at least 72 pixels long with a sharp direction change away from a strongly inked continuation.
- Pigment pruning also tests runs at least 80 pixels long whose strong chroma differs from both matching flanks, and requires the same continuity violation.

Cuts close to another predicted curve or inside an owner window accepted by the previous zigzag guard are vetoed. Internal cuts leave a break in the same curve. No connector or extra curve is emitted. Original gaps and curve identities are kept. Synthetic checks passed for an unsupported excursion, straight gap, protected crossing and owner window, and an abrupt color switch.

The incremental replay agreed with the official full-well scorer to 1e-10 on all four aggregate components for the 64-window well `11ea8ba7`, including ten pigment cuts.

## Public 0.7783 entry replay

| Rule | Wells | Curve-PQ | Gain vs 0.7783 replay [95% CI] | Gain vs prior guard | Windows with more false traces | Cuts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Weak-ink interior excursions | 60 | 0.780913 | +0.000076 [+0.000002, +0.000212] | +0.000000 | 0 | 15 |
| Weak-ink interior excursions | 55 | 0.801937 | +0.000084 [+0.000004, +0.000232] | +0.000000 | 0 | 14 |
| Interior excursions and weak ends | 60 | 0.780913 | +0.000076 [+0.000002, +0.000212] | +0.000000 | 0 | 15 |
| Interior excursions and weak ends | 55 | 0.801937 | +0.000084 [+0.000004, +0.000232] | +0.000000 | 0 | 14 |
| Weak ink and abrupt pigment switches | 60 | 0.780881 | +0.000043 [-0.000051, +0.000188] | -0.000033 | 0 | 684 |
| Weak ink and abrupt pigment switches | 55 | 0.801919 | +0.000066 [-0.000027, +0.000218] | -0.000018 | 0 | 657 |

## Fold-held-out reference

| Rule | Wells | Curve-PQ | Gain vs 0.7783 replay [95% CI] | Gain vs prior guard | Windows with more false traces | Cuts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Weak-ink interior excursions | 60 | 0.778561 | +0.000076 [+0.000003, +0.000212] | +0.000000 | 0 | 15 |
| Weak-ink interior excursions | 55 | 0.800287 | +0.000084 [+0.000004, +0.000232] | +0.000000 | 0 | 14 |
| Interior excursions and weak ends | 60 | 0.778561 | +0.000076 [+0.000003, +0.000212] | +0.000000 | 0 | 15 |
| Interior excursions and weak ends | 55 | 0.800287 | +0.000084 [+0.000004, +0.000232] | +0.000000 | 0 | 14 |
| Weak ink and abrupt pigment switches | 60 | 0.778527 | +0.000043 [-0.000053, +0.000188] | -0.000034 | 0 | 684 |
| Weak ink and abrupt pigment switches | 55 | 0.800269 | +0.000066 [-0.000027, +0.000218] | -0.000018 | 0 | 657 |

## Recovery and submission

- Weak-ink interior excursions kept the recovered match in `803c8cd5` and kept the borderline match in `3b5e6289`. The proposed geometry applied 15 weak internal.
- Interior excursions and weak ends kept the recovered match in `803c8cd5` and kept the borderline match in `3b5e6289`. The proposed geometry applied 15 weak internal.
- Weak ink and abrupt pigment switches kept the recovered match in `803c8cd5` and kept the borderline match in `3b5e6289`. The proposed geometry applied 15 weak internal, 669 wrong color.

Interior cuts changed 9 scorer windows versus the prior guard. Adding pigment cuts changed 103, including 70 whose score fell. The match, miss and false-trace counts stayed the same in every affected window.

The submission gate requires at least +0.002 with a positive lower 95% batch-stratified paired bootstrap limit, five or more improved wells, fewer misses, no empty-well regressions, and zero added false-trace windows versus either reference or the prior guard. Both audited annotations must remain matched.

**No pruning rule qualified for Kaggle submission.**
