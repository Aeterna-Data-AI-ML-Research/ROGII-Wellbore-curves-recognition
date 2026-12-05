# Ranking consensus curves at exact crossing positions

Kaggle entry **59390142** is the frozen **0.7783** public baseline. Its official paired replay scored **0.780837** on 60 calibration wells and 2,175 windows.

## Submission decision

**No policy passed both paired gates. No Kaggle submission was made.** The fixed crossing rule recovered 15 window-level matches and added false traces in three windows. The best policy with zero added false traces recovered three matches in one well and gained +0.000035 Curve-PQ. The strict learned crossing ranker abstained on every window.

## What counted as a crossing

Each event requires two connected predicted polylines to reverse left-right order with at least two pixels of separation on either side. The event location comes from piecewise-linear interpolation at the original vertex depths. Gaps, tangencies, and coincident paths do not count. This tests a crossing between predictions. Two predicted paths can intersect while following the same printed stroke. The ranker uses the crossing angle, color continuity through the crossing, lateral separation, and the fraction of common depths with a neighbor on each side. Common-depth context is sampled every four pixels. The event detector checks integer rows and interpolates subpixel intersection locations. Synthetic tests cover order reversal, parallel tracks, coincident tracks, tangencies, and pen lifts.

The Mac regenerated legacy paths for all 60 wells. Of 7,026 distinct archived legacy proposals counted per well and window across both threshold settings, 6,989 had a unique local match on depth span and optical measurements (99.5%). Ambiguous or unmatched candidates were excluded. Labels enter after identity matching. Both decoders kept their frozen weights. Among the fingerprint-matched legacy candidates, 0 had a sustained crossing with another legacy path. The Mac also decoded Curve2Former in 438 windows selected from predicted crowding, baseline overlap or observed legacy crossings. Every included candidate was rescored from the actual integer polyline.

The query replay includes candidate cores with an adjacent query track and at least 12% of donor samples farther than six pixels from ConvNeXt, or at least two visible query tracks and 20% such samples. Other cores were screened for crossings between legacy paths. Crossings outside these screens are unmeasured for the query branch.

The crossing curves are regenerated legacy and Curve2Former paths. The frozen ConvNeXt baseline contributes its archived overlap measurements and official reference score. Its raw vertex sequences were unavailable locally. The Curve2Former replay uses float32 Metal inference and decodes each core with its original margins. Candidate association is one-to-one within the core. This is a per-window recovery experiment. The historical +0.01399 oracle covers the entire prior consensus pool.

On the deployed reference, 1,484 eligible options crossed a peer in 344 windows. Testing every eligible option in confirmed crossing windows gave 2,726 options in 366 windows after baseline exclusions. An annotation-informed selector choosing at most one safe addition per window would gain **+0.00391** from crossing options (138 windows, 22 wells), or **+0.00467** from any option in the tested crossing windows (165 windows, 22 wells). These are retrospective ceilings for this replay.

Of the historical +0.01399 oracle, +0.00516 falls in the targeted query windows and +0.00474 falls in windows with an observed crossing under the deployed decoder settings. This uses the original candidates and gives a like-for-like coverage comparison.

## Paired validation

All 60 wells stayed in the denominator, including wells with no eligible crossings. Fold-specific candidates and acceptance thresholds used five well-level outer folds and four inner folds. Each setting was evaluated against the deployed baseline and a baseline whose donor ranker excluded the outer wells. Strict threshold selection required zero additional false-trace windows on the inner folds. Relaxed thresholds measure the trade-off and face the same final gate. Each policy could add one fragment per window while retaining all baseline predictions.

Promotion required +0.002 mean Curve-PQ or more, a strictly positive lower bound on the paired batch-stratified 95% interval (20,000 well bootstraps), improvements on five or more wells, fewer missed curves, and zero windows with an additional false trace in both comparisons. These are development wells reused in earlier experiments. The other partitions stayed sealed.

| Policy | Reference | Δ Curve-PQ | 95% paired interval | New matches | Windows with extra false traces | Wells improved / declined | Accepted windows |
|---|---|---:|---:|---:|---:|---:|---:|
| fixed | frozen | +0.000355 | [-0.000032, +0.000957] | 15 | 3 | 4 / 2 | 19 |
| fixed | crossfit | +0.000355 | [-0.000032, +0.000957] | 15 | 3 | 4 / 2 | 19 |
| optical | frozen | +0.000035 | [+0.000000, +0.000106] | 3 | 0 | 1 / 0 | 3 |
| optical | crossfit | +0.000023 | [+0.000000, +0.000070] | 2 | 0 | 1 / 0 | 2 |
| crossing | frozen | +0.000000 | [+0.000000, +0.000000] | 0 | 0 | 0 / 0 | 0 |
| crossing | crossfit | +0.000000 | [+0.000000, +0.000000] | 0 | 0 | 0 / 0 | 0 |
| separated | frozen | +0.000000 | [+0.000000, +0.000000] | 0 | 0 | 0 / 0 | 0 |
| separated | crossfit | +0.000000 | [+0.000000, +0.000000] | 0 | 0 | 0 / 0 | 0 |
| window | frozen | +0.000000 | [+0.000000, +0.000000] | 0 | 0 | 0 / 0 | 0 |
| window | crossfit | +0.000000 | [+0.000000, +0.000000] | 0 | 0 | 0 / 0 | 0 |
| optical relaxed | frozen | -0.000021 | [-0.000135, +0.000071] | 3 | 1 | 1 / 1 | 6 |
| optical relaxed | crossfit | -0.000072 | [-0.000231, +0.000071] | 3 | 3 | 1 / 2 | 7 |
| crossing relaxed | frozen | -0.000137 | [-0.000466, +0.000159] | 15 | 28 | 7 / 7 | 44 |
| crossing relaxed | crossfit | -0.000118 | [-0.000458, +0.000184] | 15 | 26 | 7 / 7 | 42 |
| separated relaxed | frozen | -0.000149 | [-0.000443, +0.000072] | 6 | 19 | 3 / 3 | 25 |
| separated relaxed | crossfit | -0.000118 | [-0.000387, +0.000092] | 9 | 19 | 4 / 3 | 28 |
| window relaxed | frozen | -0.000660 | [-0.002112, +0.000302] | 11 | 30 | 3 / 4 | 42 |
| window relaxed | crossfit | -0.000816 | [-0.002538, +0.000307] | 13 | 34 | 3 / 5 | 48 |

The optical control ranks crossing candidates using image support and decoder agreement. The crossing model adds measured positions and identity evidence. The separated model also requires six pixels of flank separation, angular separation and 12 rows of support around the intersection. The window model evaluates every eligible fragment in a confirmed crossing window. The fixed rule uses preset optical, agreement and angular thresholds.

All inference and scoring ran on the Mac. [Per-well results](../runs/convnext-exact-crossings/validation.json) · [Protocol](../runs/convnext-exact-crossings/protocol.json) · [Previous track-layout study](convnext-track-layout.md)

## Predicted crossing examples

The circles mark the first qualifying separated crossing in each of three wells, selected by well ID and depth without annotation labels. [Native scan crops with intersection coordinates](../runs/convnext-exact-crossings/crossing-examples.png)
