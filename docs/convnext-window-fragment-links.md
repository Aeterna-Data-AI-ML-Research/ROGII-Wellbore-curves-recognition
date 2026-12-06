# Within-window links between same-ink ConvNeXt fragments

The Mac replay scored all 2,175 windows in calib_60 against Kaggle entry 59390142, public Curve-PQ 0.7783. Its local replay scored 0.780837 on all 60 and 0.801853 on the other 55. The other 55 exclude the five previously identified crowded wells. The incremental control includes the earlier same-ID gap fills and preserves the guarded recovery.

## Label-free linking rules

Both observed pieces must contribute within the same fixed 1,600-row depth window. A piece can belong to a longer curve with a different global endpoint. A proposed transfer must fill unoccupied depth in the recipient and leave the original owner's geometry outside this core in place. The pieces retain their existing ink and any explicit gap. Prediction IDs involved in guarded recovery edits are excluded.

Three initial rules required one continuous independent legacy guide or a visible ink route with compatible endpoint tangents. Two further rules allowed an explicit break when both fragments had the same independent legacy ID, or when both ends had tightly matching pigment and tangent. The proposals use reciprocal ranking and a competing-track veto.

The grouped-fragment rule considers all eligible short pieces belonging to each of two IDs inside the core. It uses their independently supported legacy track as a proxy for the official match. Each group must fall below 0.50 alone and their combined geometry must reach 0.54 with at least 0.12 additional recall against the proxy. The move uses observed pieces and keeps gaps explicit.

Synthetic checks passed for same-window grouping, excluding a scoring-window boundary link, blocking a competing crossing, preserving donor geometry outside the core, and merging two inked fragments across a blank break without emitting any connector. A synthetic bundle merge also recovered one match and removed two false traces in direct official scoring.

## Public 0.7783 entry replay

| Rule | Wells | Curve-PQ | Gain vs entry replay [95% CI] | Gain vs same-ID gap fills | Net matches vs control | Added false-trace windows | Accepted links |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Whole-part transfer with same continuous guide | 60 | 0.781072 | +0.000235 [+0.0000667, +0.0004501] | +0.000000 | +0 | 0 | 0 |
| Whole-part transfer with same continuous guide | 55 | 0.802110 | +0.000257 [+0.0000739, +0.0004878] | +0.000000 | +0 | 0 | 0 |
| Local transfer with same continuous guide | 60 | 0.781072 | +0.000235 [+0.0000667, +0.0004501] | +0.000000 | +0 | 0 | 0 |
| Local transfer with same continuous guide | 55 | 0.802110 | +0.000257 [+0.0000739, +0.0004878] | +0.000000 | +0 | 0 | 0 |
| Local transfer with visible ink and endpoint agreement | 60 | 0.781072 | +0.000235 [+0.0000667, +0.0004501] | +0.000000 | +0 | 0 | 0 |
| Local transfer with visible ink and endpoint agreement | 55 | 0.802110 | +0.000257 [+0.0000739, +0.0004878] | +0.000000 | +0 | 0 | 0 |
| Local transfer with independent ID across a break | 60 | 0.781102 | +0.000265 [+0.0000900, +0.0004847] | +0.000030 | +0 | 0 | 1 |
| Local transfer with independent ID across a break | 55 | 0.802143 | +0.000290 [+0.0000997, +0.0005247] | +0.000032 | +0 | 0 | 1 |
| Local transfer with matching pigment and tangents | 60 | 0.781102 | +0.000265 [+0.0000900, +0.0004847] | +0.000030 | +0 | 0 | 1 |
| Local transfer with matching pigment and tangents | 55 | 0.802143 | +0.000290 [+0.0000997, +0.0005247] | +0.000032 | +0 | 0 | 1 |
| Complementary groups supported by one independent track | 60 | 0.781072 | +0.000235 [+0.0000667, +0.0004501] | +0.000000 | +0 | 0 | 0 |
| Complementary groups supported by one independent track | 55 | 0.802110 | +0.000257 [+0.0000739, +0.0004878] | +0.000000 | +0 | 0 | 0 |

## Fold-held-out reference

| Rule | Wells | Curve-PQ | Gain vs entry replay [95% CI] | Gain vs same-ID gap fills | Net matches vs control | Added false-trace windows | Accepted links |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Whole-part transfer with same continuous guide | 60 | 0.778720 | +0.000235 [+0.0000668, +0.0004503] | +0.000000 | +0 | 0 | 0 |
| Whole-part transfer with same continuous guide | 55 | 0.800460 | +0.000257 [+0.0000739, +0.0004878] | +0.000000 | +0 | 0 | 0 |
| Local transfer with same continuous guide | 60 | 0.778720 | +0.000235 [+0.0000668, +0.0004503] | +0.000000 | +0 | 0 | 0 |
| Local transfer with same continuous guide | 55 | 0.800460 | +0.000257 [+0.0000739, +0.0004878] | +0.000000 | +0 | 0 | 0 |
| Local transfer with visible ink and endpoint agreement | 60 | 0.778720 | +0.000235 [+0.0000668, +0.0004503] | +0.000000 | +0 | 0 | 0 |
| Local transfer with visible ink and endpoint agreement | 55 | 0.800460 | +0.000257 [+0.0000739, +0.0004878] | +0.000000 | +0 | 0 | 0 |
| Local transfer with independent ID across a break | 60 | 0.778749 | +0.000265 [+0.0000901, +0.0004847] | +0.000030 | +0 | 0 | 1 |
| Local transfer with independent ID across a break | 55 | 0.800492 | +0.000289 [+0.0000997, +0.0005246] | +0.000032 | +0 | 0 | 1 |
| Local transfer with matching pigment and tangents | 60 | 0.778749 | +0.000265 [+0.0000901, +0.0004847] | +0.000030 | +0 | 0 | 1 |
| Local transfer with matching pigment and tangents | 55 | 0.800492 | +0.000289 [+0.0000997, +0.0005246] | +0.000032 | +0 | 0 | 1 |
| Complementary groups supported by one independent track | 60 | 0.778720 | +0.000235 [+0.0000668, +0.0004503] | +0.000000 | +0 | 0 | 0 |
| Complementary groups supported by one independent track | 55 | 0.800460 | +0.000257 [+0.0000739, +0.0004878] | +0.000000 | +0 | 0 | 0 |

## Observed link

Both break-tolerant rules selected the same transfer in `9b151143` at row 19,200. The fragments were separated by 41 rows. Grouping them removed one unmatched prediction in that window. The window retained the same number of matches and missed annotations, so this was a false-trace reduction.

## Missed-match diagnostic

On the original 0.7783 replay, 128 windows contained a missed annotation and at least two unmatched ConvNeXt predictions. The label-assisted diagnostic looked for predictions with complementary support of the same missed annotation. Pairing them recovered a match in 6 windows, for +0.000306 on all 60 and +0.000334 on the other 55. It chose at most one pair per window, kept existing matches, and added no false traces. It used scored point clouds and annotations for selection.

Of those 6 diagnostic cases, 0 passed the initial geometric pair construction on the original ConvNeXt paths. The remaining cases show why linking whole observed terminal pieces and finding complementarity in a scorer-clipped point cloud yield different candidate pools.

The submission gate requires at least +0.002, a positive batch-stratified paired 95% lower bound, at least five improved wells, fewer misses, no emptied wells, and zero added false traces against the entry and the same-ID control. Both audited annotations must remain matched.

**No within-window link rule qualified for Kaggle submission.**
