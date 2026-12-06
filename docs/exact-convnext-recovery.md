# Original Phase 1C coordinates and Mac section replay

Recovered all 60 original Phase 1C section files and settings from Runpod volume `frdqygv5fj`. The allowlisted export contained 998,965,234 uncompressed bytes. Its tarball SHA-256 was `2a7aa9f4c51fe42b0ba715016cad9a00b094e96b89655aae6eaf6ca75745f14b`. Temporary pod `i1ygjew2pnf7wd` in EU-RO-1 used 2 vCPUs at the quoted $0.06/hr CPU rate for file transfer. Runpod returned HTTP 204 on deletion and HTTP 404 on the follow-up read. All coordinate reconstruction and scoring ran on the Mac.

## Coordinate and reference parity

The recovered settings match the immutable ConvNeXt graph. I reran the frozen CPU section filter and joiner on those sections, preserved the integer coordinates, and verified the original geometric descriptors, ConvNeXt IDs, and complete official pair matrices across all 2,175 windows. 22 sampled derivative or optical descriptors differed from the archived values with maximum absolute difference 0.001345895. These sampled differences were recorded separately from the coordinate invariants and exact official pair rows. Windows from the sealed cohorts and Kaggle test set were outside the experiment.

| Reference | All 60 Curve-PQ | Other 55 Curve-PQ |
| --- | ---: | ---: |
| Public 0.7783 entry replay | 0.780837 | 0.801853 |
| Fold-held-out recovery reference | 0.778485 | 0.800203 |

## Full-well section replay

The selector and cutoffs were frozen in the earlier training-well study. The primary policy checks bidirectional path overlap, reciprocal identity agreement with an adjacent window, and the absence of a conflicting association. The replay replaces ConvNeXt sections using legacy and Curve2Former proposals. It physically clips and reassembles each edited ConvNeXt identity before scoring every window it can affect, including neighboring windows. Retained legacy identities from the incumbent contribute their original unedited archived scorer rows. The other 55 exclude the five previously identified crowded wells.

An independent full-well scorer check on `e11aadc1` matched all four aggregate metric components to 1e-10 on an 18-window no-op and a nonzero splice at row 6,400.

The false-trace column counts scorer windows whose unmatched-prediction count increased. A decrease elsewhere cannot offset an increase for the submission gate.

### Public 0.7783 entry replay

| Policy | Wells | Curve-PQ | Paired gain [95% CI] | Improved wells | Net matched traces | Windows with more false traces | Empty-well regressions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Overlap only, diagnostic | 60 | 0.769095 | -0.011742 [-0.021629, -0.003423] | 25 | -127 | 205 | 0 |
| Overlap only, diagnostic | 55 | 0.788765 | -0.013088 [-0.023135, -0.004543] | 22 | -115 | 183 | 0 |
| Learned overlap and adjacent agreement | 60 | 0.776222 | -0.004615 [-0.008415, -0.001111] | 23 | -22 | 43 | 0 |
| Learned overlap and adjacent agreement | 55 | 0.796834 | -0.005019 [-0.008802, -0.001420] | 21 | -17 | 37 | 0 |
| Fixed overlap and adjacent agreement | 60 | 0.779305 | -0.001532 [-0.002580, -0.000630] | 14 | +1 | 2 | 0 |
| Fixed overlap and adjacent agreement | 55 | 0.800200 | -0.001653 [-0.002752, -0.000728] | 12 | +1 | 2 | 0 |

### Fold-held-out recovery reference

| Policy | Wells | Curve-PQ | Paired gain [95% CI] | Improved wells | Net matched traces | Windows with more false traces | Empty-well regressions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Overlap only, diagnostic | 60 | 0.766758 | -0.011727 [-0.021600, -0.003403] | 25 | -127 | 205 | 0 |
| Overlap only, diagnostic | 55 | 0.787112 | -0.013091 [-0.023147, -0.004539] | 22 | -116 | 184 | 0 |
| Learned overlap and adjacent agreement | 60 | 0.773900 | -0.004584 [-0.008371, -0.001095] | 23 | -21 | 42 | 0 |
| Learned overlap and adjacent agreement | 55 | 0.795237 | -0.004966 [-0.008735, -0.001375] | 21 | -16 | 36 | 0 |
| Fixed overlap and adjacent agreement | 60 | 0.776962 | -0.001523 [-0.002572, -0.000619] | 14 | +1 | 2 | 0 |
| Fixed overlap and adjacent agreement | 55 | 0.798560 | -0.001642 [-0.002738, -0.000716] | 12 | +1 | 2 | 0 |

Uncertainty uses a 20,000-replicate paired bootstrap, stratified by batch. The gate requires +0.002 on both references, a positive lower interval, an improvement on at least five wells, fewer misses, zero empty-well regressions and zero windows with an increased false-trace count.

**No policy qualified for submission.** The public score remains 0.7783.

The fixed rule recorded a lower score with identical match, miss and false-trace counts in 1,148 windows. False-trace increases under the fixed rule are listed below.

- `b0c5c69b` at row 22,400 gained 1 false trace with a Curve-PQ delta of -0.193938. The edit came from independent legacy.
- `b15bdab4` at row 35,200 gained 1 false trace with a Curve-PQ delta of -0.042143. The edit came from independent legacy.

The local transfer receipt, coordinate hashes, and full scored-window results are retained in the experiment directory.
