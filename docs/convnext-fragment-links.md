# Linking different ConvNeXt fragment IDs along the same ink track

The Mac replay covered 2,175 windows in calib_60. Results use entry 59390142, with public Curve-PQ 0.7783 and local replay scores of 0.780837 on all 60 and 0.801853 on the other 55. The other 55 exclude the five previously identified crowded wells. The incremental control is the prior established-flank same-ID gap fill, which scored 0.781072 and 0.802110 respectively.

## Link rules

- Short links test facing endpoints of different original ConvNeXt identities up to 160 rows apart. They require a continuous ink route, compatible pigment and tangents, an established flank, and reciprocal best choices with a cost margin.
- The corroborated variant can also bridge up to 384 rows or merge two aligned fragment ends that overlap by 12–112 rows. For these additional cases, one independent legacy trace must uniquely support both endpoints and the bridge. The legacy trace supplies evidence for the link and keeps its original role in the replay.
- Interior linking tests a separate fragment inside a gap in a longer curve. It requires both ends of the fragment to connect to the existing curve through independently verified ink and compatible tangents.
- The sustained-overlap rule tests facing fragments that follow the same ink for 48–384 rows. At least 95% of the sampled overlap must agree within three pixels, and both paths must have visible ink support. Each fragment has to extend at least 72 rows beyond the overlap on its respective side.

Links near competing original curves or other accepted link paths are vetoed. Each ConvNeXt identity participates in at most one merge. The joined path and both fragments' remaining parts share one original identity. The other identity is removed. Curves containing prior guarded recovery edits are excluded from merging.

Synthetic checks passed for short links, corroborated long and overlapping fragments, two-sided interior connections, and rejection of parallel tracks, blank ink gaps, nearby crossings, and links involving a protected curve.

On a synthetic fragmented trace, the incremental replay matched the official full-well scorer to 1e-10. Merging the two fragments improved Curve-PQ from 0.4503 to 1.0000 and removed one unmatched prediction in that test.

## Public 0.7783 entry replay

| Method | Wells | Curve-PQ | Gain vs entry replay [95% CI] | Gain vs same-ID gap control | Windows with more false traces | Net matches vs control | Linked pairs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Reciprocal short ink links | 60 | 0.781072 | +0.000235 [+0.0000667, +0.0004501] | +0.000000 | 0 | +0 | 2 |
| Reciprocal short ink links | 55 | 0.802110 | +0.000257 [+0.0000739, +0.0004878] | +0.000000 | 0 | +0 | 2 |
| Short links plus independent-track corroboration | 60 | 0.781072 | +0.000235 [+0.0000667, +0.0004501] | +0.000000 | 0 | +0 | 2 |
| Short links plus independent-track corroboration | 55 | 0.802110 | +0.000257 [+0.0000739, +0.0004878] | +0.000000 | 0 | +0 | 2 |
| Interior fragment with two verified flanks | 60 | 0.781072 | +0.000235 [+0.0000667, +0.0004501] | +0.000000 | 0 | +0 | 0 |
| Interior fragment with two verified flanks | 55 | 0.802110 | +0.000257 [+0.0000739, +0.0004878] | +0.000000 | 0 | +0 | 0 |
| Sustained shared-ink overlap | 60 | 0.781072 | +0.000235 [+0.0000667, +0.0004501] | +0.000000 | 0 | +0 | 0 |
| Sustained shared-ink overlap | 55 | 0.802110 | +0.000257 [+0.0000739, +0.0004878] | +0.000000 | 0 | +0 | 0 |

## Fold-held-out reference

| Method | Wells | Curve-PQ | Gain vs entry replay [95% CI] | Gain vs same-ID gap control | Windows with more false traces | Net matches vs control | Linked pairs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Reciprocal short ink links | 60 | 0.778720 | +0.000235 [+0.0000668, +0.0004503] | +0.000000 | 0 | +0 | 2 |
| Reciprocal short ink links | 55 | 0.800460 | +0.000257 [+0.0000739, +0.0004878] | +0.000000 | 0 | +0 | 2 |
| Short links plus independent-track corroboration | 60 | 0.778720 | +0.000235 [+0.0000668, +0.0004503] | +0.000000 | 0 | +0 | 2 |
| Short links plus independent-track corroboration | 55 | 0.800460 | +0.000257 [+0.0000739, +0.0004878] | +0.000000 | 0 | +0 | 2 |
| Interior fragment with two verified flanks | 60 | 0.778720 | +0.000235 [+0.0000668, +0.0004503] | +0.000000 | 0 | +0 | 0 |
| Interior fragment with two verified flanks | 55 | 0.800460 | +0.000257 [+0.0000739, +0.0004878] | +0.000000 | 0 | +0 | 0 |
| Sustained shared-ink overlap | 60 | 0.778720 | +0.000235 [+0.0000668, +0.0004503] | +0.000000 | 0 | +0 | 0 |
| Sustained shared-ink overlap | 55 | 0.800460 | +0.000257 [+0.0000739, +0.0004878] | +0.000000 | 0 | +0 | 0 |

## Geometry effects and submission gate

- Reciprocal short ink links kept both audited annotation matches. The accepted links included 2 gaps, 0 overlaps, and 0 two-sided interior fragments. The median linked gap was 1 rows.
- Short links plus independent-track corroboration kept both audited annotation matches. The accepted links included 2 gaps, 0 overlaps, and 0 two-sided interior fragments. The median linked gap was 1 rows.
- Interior fragment with two verified flanks kept both audited annotation matches. The accepted links included 0 gaps, 0 overlaps, and 0 two-sided interior fragments.
- Sustained shared-ink overlap kept both audited annotation matches. The accepted links included 0 gaps, 0 overlaps, and 0 two-sided interior fragments.

Both reciprocal end-to-end links bridged a single row at a 1,600-row scoring boundary. They transferred identity across neighboring windows with effectively no change to window scores.

The submission gate requires at least +0.002 Curve-PQ, a positive batch-stratified paired 95% lower bound, at least five improved wells, fewer misses, zero emptied wells, zero added false traces versus both controls, and both recovered and borderline annotations still matched.

**No cross-identity linking method qualified for Kaggle submission.**
