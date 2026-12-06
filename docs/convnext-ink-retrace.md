# ConvNeXt retracing along continuous scan ink

The Mac replay used the verified integer ConvNeXt curves from Phase 1C and the prior distributed zigzag guard. The comparison uses Kaggle entry 59390142, public Curve-PQ 0.7783. Its local replay was 0.780837 on calib_60 and 0.801853 on the other 55. The other 55 exclude the five previously identified crowded wells.

## Retracing rules

Candidate intervals come from weak-ink excursions, abrupt changes of pigment between consistent flanks, or sustained weak runs with nearby ink. For each, nearby original vertices on ink serve as fixed endpoints. A dynamic program selects one x coordinate per depth row, favoring central darkness or chroma, matching endpoint pigment when reliable, short lateral moves, and proximity to the straight line between anchors. The corridor extends at most 23 pixels to each side of that line.

Accepted paths need ink support on at least 87% of rows and at most eight consecutive unsupported rows. They must improve mean direct ink by at least 0.12 on a normalized scale or meet a separate strong pigment-improvement criterion. Edits are rejected if the original or proposed route approaches another curve or falls in a window protected by the zigzag guard. Only intervals within one original part can be replaced. Curve IDs, endpoints and existing gaps are retained. No new curves are emitted.

Synthetic checks passed for rerouting onto a continuous ink line with fixed endpoints, following the matching pigment, reverse depth order, blocking an unsupported ink gap or nearby crossing, and preserving guarded windows and multipart gaps.

Both retracing rules matched the official full-well scorer to 1e-10 on all four aggregate components for well `1eb7cc1b` across 28 windows with four reroutes.

## Public 0.7783 entry replay

| Rule | Wells | Curve-PQ | Gain vs entry replay [95% CI] | Gain vs prior guard | Windows with more false traces | Accepted routes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Retrace detected excursions | 60 | 0.780913 | +0.000076 [-0.000000108, +0.000212275] | -0.000001 | 0 | 39 |
| Retrace detected excursions | 55 | 0.801940 | +0.000087 [+0.000005493, +0.000234724] | +0.000003 | 0 | 31 |
| Excursions and sustained weak-ink runs | 60 | 0.780907 | +0.000069 [-0.000009655, +0.000207256] | -0.000007 | 0 | 58 |
| Excursions and sustained weak-ink runs | 55 | 0.801933 | +0.000080 [-0.000005171, +0.000229466] | -0.000004 | 0 | 49 |

## Fold-held-out reference

| Rule | Wells | Curve-PQ | Gain vs entry replay [95% CI] | Gain vs prior guard | Windows with more false traces | Accepted routes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Retrace detected excursions | 60 | 0.778560 | +0.000076 [-0.000000193, +0.000212244] | -0.000001 | 0 | 39 |
| Retrace detected excursions | 55 | 0.800290 | +0.000087 [+0.000005510, +0.000234726] | +0.000003 | 0 | 31 |
| Excursions and sustained weak-ink runs | 60 | 0.778554 | +0.000069 [-0.000009499, +0.000207247] | -0.000007 | 0 | 58 |
| Excursions and sustained weak-ink runs | 55 | 0.800283 | +0.000080 [-0.000004889, +0.000229551] | -0.000004 | 0 | 49 |

## Audited recovery and submission decision

- Retrace detected excursions kept both audited annotation matches. The accepted routes had a median depth span of 58 rows (39 wrong color).
- Excursions and sustained weak-ink runs kept both audited annotation matches. The accepted routes had a median depth span of 43 rows (19 weak track, 39 wrong color).

The broader rule changed scores in 27 official windows relative to the prior guard. Of those, 7 improved and 20 declined. Matched, missed and false-trace counts stayed the same in every affected window.

Promotion requires +0.002 or more, a positive 95% lower bound from a paired batch-stratified bootstrap, at least five improved wells, fewer missed curves, no emptied wells, and zero added false traces versus the entry and the prior guard. The known recovery and the borderline match must both survive.

**No retracing rule qualified for Kaggle submission.**
