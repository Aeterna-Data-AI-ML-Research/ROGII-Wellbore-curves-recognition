# ConvNeXt loop and retrace removal

The canonical Phase 1C integer polylines were edited directly on the Mac. The paired comparison uses entry 59390142, public Curve-PQ 0.7783, and the fold-held-out recovery reference. Unedited ConvNeXt curves and retained legacy identities use their verified archived scorer rows. The other 55 exclude the five previously named crowded wells. All protected cohorts stayed closed.

## Geometry rules

Repeated-edge removal discards a closed section only when every removed nonzero edge still exists elsewhere in the same part. Short-return removal also drops one-vertex backtracks whose anchors are within two pixels and span at most two depth rows. The ribbon rules replace sustained left-right sweeps within individual depth rows by their center. The narrow rule allows a width of ten pixels and requires 14 of 17 rows to show the pattern. The wide rule allows 24 pixels and requires 11 of 17 rows.

Short-return and ribbon edits use original neighboring ConvNeXt geometry to protect crossings, including interpolated segments. Ribbon edits leave two unedited rows beside a protected crossing, turn or depth gap. Existing multipart breaks are preserved. All edits retain curve order, identity, part count and part endpoints. Each modified identity passes the official parser. Scoring resamples the edited whole part and includes all 2,175 windows.

An independent check on the 18-window well `e11aadc1` matched all four aggregate metric components from the official full-well scorer to 1e-10 for each cleanup rule.

The earlier recovery in well `803c8cd5`, row 59,200, was tested against the same annotated identity. It was recovered by Repeated edges + narrow ribbon, Repeated edges + wide ribbon.

## Public 0.7783 entry replay

| Rule | Wells | Curve-PQ | Paired gain [95% CI] | Net matched traces | Windows with more false traces | Edited curves |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Repeated edges only | 60 | 0.780849 | +0.000012 [+0.000003, +0.000025] | +0 | 0 | 905 |
| Repeated edges only | 55 | 0.801865 | +0.000012 [+0.000002, +0.000026] | +0 | 0 | 830 |
| Repeated edges + short returns | 60 | 0.780484 | -0.000353 [-0.000676, -0.000029] | +3 | 2 | 1,202 |
| Repeated edges + short returns | 55 | 0.801615 | -0.000238 [-0.000572, +0.000102] | +3 | 2 | 1,105 |
| Repeated edges + narrow ribbon | 60 | 0.780765 | -0.000072 [-0.000303, +0.000118] | +0 | 1 | 1,088 |
| Repeated edges + narrow ribbon | 55 | 0.801788 | -0.000065 [-0.000299, +0.000141] | +0 | 1 | 1,000 |
| Repeated edges + wide ribbon | 60 | 0.780843 | +0.000005 [-0.000294, +0.000323] | +1 | 1 | 1,131 |
| Repeated edges + wide ribbon | 55 | 0.801879 | +0.000026 [-0.000291, +0.000373] | +1 | 1 | 1,041 |

## Fold-held-out recovery reference

| Rule | Wells | Curve-PQ | Paired gain [95% CI] | Net matched traces | Windows with more false traces | Edited curves |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Repeated edges only | 60 | 0.778496 | +0.000012 [+0.000003, +0.000025] | +0 | 0 | 905 |
| Repeated edges only | 55 | 0.800215 | +0.000012 [+0.000002, +0.000026] | +0 | 0 | 830 |
| Repeated edges + short returns | 60 | 0.778125 | -0.000359 [-0.000682, -0.000036] | +3 | 2 | 1,202 |
| Repeated edges + short returns | 55 | 0.799963 | -0.000240 [-0.000574, +0.000099] | +3 | 2 | 1,105 |
| Repeated edges + narrow ribbon | 60 | 0.778413 | -0.000072 [-0.000304, +0.000118] | +0 | 1 | 1,088 |
| Repeated edges + narrow ribbon | 55 | 0.800138 | -0.000065 [-0.000299, +0.000141] | +0 | 1 | 1,000 |
| Repeated edges + wide ribbon | 60 | 0.778489 | +0.000004 [-0.000296, +0.000323] | +1 | 1 | 1,131 |
| Repeated edges + wide ribbon | 55 | 0.800229 | +0.000026 [-0.000292, +0.000373] | +1 | 1 | 1,041 |

The three more aggressive rules lost the same borderline match in well `3b5e6289` at row 20,800. Its original pair F was 0.51228. Short returns, narrow ribbon and wide ribbon reduced that pair to 0.46940, 0.46672 and 0.45907 respectively, below the official 0.50 minimum. Short returns also moved a second pair from 0.50012 to 0.49226 in `4e611938`, row 12,800.

The 95% interval uses 20,000 paired well bootstrap draws stratified by batch. Promotion requires at least +0.002 Curve-PQ, a positive lower bound, at least five improved wells, fewer misses, zero false-trace increases and zero empty-well regressions on both 60-well references.

With access to annotations, choosing the best logged result from the four variants in each window, without adding misses or false traces, gives +0.000615 on all 60 and +0.000644 on the other 55. These are selections among recorded full-part outcomes. Applying a subset of those edits can change the scores.

**No cleanup policy qualified for Kaggle submission.**
