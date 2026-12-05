# Why the fixed crossing rule added three false traces

The width-scaled filter retained all **15 original window matches** and removed all **three additional false traces** in the 0.7783 baseline replay. The paired gain was **+0.000395 Curve-PQ** across 4 of 60 wells, with a 95% interval of **[+0.000021, +0.000989]**. This falls short of the +0.002 and five-improved-well gate. **No submission was made.**

## What the scorer saw

The Mac CPU reconstructed the 19 chosen fragments from the two frozen decoders’ archived integer coordinates. For each scoreable fragment, its uncensored precision and recall use the official annotation rectangles, arc-length sampling, and four-pixel tolerance. The thresholded pair scores and all four per-window metric deltas reproduced to within 1e-8. The score-neutral fragment in b15bdab4 at row 54,400 had no scoreable samples after clipping.

| Well and window start | Cause | Best pair F | Precision / recall | Evidence |
|---|---|---:|---:|---|
| [9bf40035 · 19,200](../runs/convnext-crossing-veto/9bf40035-19200.png) | already matched annotation | 0.962 | 96.1% / 96.3% | ConvNeXt identity 43 already matched the same annotation at F = 0.570. Adding a better geometry changed the one-to-one assignment and left one extra prediction. The window’s Curve-PQ actually rose by 0.00924 despite the extra trace. |
| [6a80b721 · 12,800](../runs/convnext-crossing-veto/6a80b721-12800.png) | wrong location | 0.039 | 4.6% / 3.5% | The proposal followed the adjacent nearly vertical line. Its median distance to any annotation was 8.0 px. A non-partner prediction lay within four lateral pixels on 99% of its unambiguous sampled depths. |
| [b15bdab4 · 68,800](../runs/convnext-crossing-veto/b15bdab4-68800.png) | wrong location | 0.006 | 2.1% / 0.3% | Only a nearly horizontal fragment was inside the scoring zone. The in-zone samples span 116.0 px horizontally and 3.0 rows vertically. The median distance to any annotation was 59.5 px. The full query path included a 226 px lateral jump. |

The fixed rule required optical support and a crossing between two predictions. The duplicate met both conditions, and the other two paths followed visible marks while missing their intended annotations. The original novelty check used proximity to ConvNeXt, so strong overlap with a different predicted peer could still pass.

## Filter and paired validation

Apply the veto only after the fixed rule has chosen its single fragment. Reject it if another predicted curve, excluding its paired decoder counterpart, lies within four lateral pixels on at least 80% of sampled candidate depths. Also reject it if a connected segment moves laterally by at least 10% of the scan width within four vertical pixels. The jump measurement never bridges pen lifts. All features come from predictions and scan dimensions.

The overlap condition alone kept all 15 recoveries and removed the duplicate and the adjacent vertical line. The width-scaled jump condition then removed the third false trace. Its jump was 13.7% of scan width. The largest such jump among the 15 recovered matches was 7.6%. The neutral fragment passed the combined filter, producing 16 edits and 15 scored matches.

The 10% and 12.5% width cutoffs both retained 15/15 with zero added false traces. A 7.5% cutoff retained 14. A 15% cutoff admitted one false trace. These cutoffs were tested after inspecting the failures. Pairing against the fold-held-out baseline verifies the result against a second baseline policy on the same wells. It provides no independent test of these diagnosis-informed cutoffs.

A separate leave-one-well-out test fixed the overlap veto and calibrated the jump limit from the other wells’ recoveries. It removed all three errors and retained 13/15. Both losses occurred in b8b6191f, which contained larger genuine lateral jumps than its training wells.

| Veto on the fixed winner | Original matches retained | Added false-trace windows | Δ Curve-PQ vs. deployed control | 95% paired interval | Improved wells |
|---|---:|---:|---:|---:|---:|
| Original fixed rule | 15/15 | 3 | +0.000355 | [-0.000032, +0.000957] | 4/60 |
| Require agreement in both adjacent cores | 13/15 | 0 | +0.000359 | [+0.000000, +0.000948] | 3/60 |
| 80% peer overlap alone | 15/15 | 1 | +0.000371 | [-0.000014, +0.000976] | 4/60 |
| Peer overlap or 40 px jump | 12/15 | 0 | +0.000321 | [+0.000021, +0.000847] | 4/60 |
| Peer overlap or unsupported 40 px jump | 14/15 | 0 | +0.000370 | [+0.000021, +0.000959] | 4/60 |
| Peer overlap or 10%-width jump | 15/15 | 0 | +0.000395 | [+0.000021, +0.000989] | 4/60 |
| Five-fold fitted veto | 13/15 | 2 | +0.000314 | [-0.000051, +0.000908] | 3/60 |
| Five-fold fitted overlap and jump veto | 13/15 | 1 | +0.000325 | [-0.000021, +0.000919] | 4/60 |
| Leave-one-well-out jump calibration | 13/15 | 0 | +0.000349 | [+0.000021, +0.000933] | 4/60 |
| Best possible zero-false subset, using annotations | 15/15 | 0 | +0.000395 | [+0.000021, +0.000989] | 4/60 |

The denominator was 60 wells and 2,175 windows. The deployed 0.7783 Kaggle entry 59390142 replayed at 0.780837 Curve-PQ. Both the deployed and fold-held-out baseline produced the same edits and aggregates for the combined filter. The paired bootstrap resampled wells within batches 20,000 times. All 15 recoveries came from four wells, ten of them from a single donor identity in a9cb5ac1. With a veto on these 19 edits, the best possible zero-false gain is +0.000395.

## Reproduction

From the run directory, execute audit.py, measure.py, discontinuity.py, filters.py, and report.py in that order with the local project Python environment. The study uses the archived exact geometry and scorer from the parent crossing run. Only calib_60 records were opened. All computation ran on the Mac CPU.

[Per-edit diagnosis](../runs/convnext-crossing-veto/diagnosis.json) · [Per-well paired results and threshold sweeps](../runs/convnext-crossing-veto/validation.json) · [Initial protocol](../runs/convnext-crossing-veto/protocol.json) · [Parent crossing study](convnext-exact-crossings.md)
