# Extending ConvNeXt curves across inked gaps

The Mac scored all 2,175 windows from calib_60. The reference is entry 59390142 with a public Curve-PQ of 0.7783. Its local replay scored 0.780837 on all 60 and 0.801853 on the other 55. The other 55 exclude the five previously identified crowded wells. All variants start from the previously validated distributed zigzag guard.

## Extension rules

- Short gaps span 12–160 depth rows between adjacent parts of the same identity. Both endpoint tangents and the direction to the other endpoint must agree. Distinct pigments on confidently colored endpoints prevent a join.
- Medium gaps extend the search to 384 rows. The bridge has to match a stable endpoint pigment and meet a stronger continuous-ink requirement.
- Terminal extension follows a known colored track for 56, 96, or 160 additional rows. It requires an unambiguous ending ridge of the same pigment and stricter ink support along the full continuation.
- The established-flank guard additionally requires at least 56 pixels of attached existing arc inside each depth window touched by a bridge. The test uses prediction geometry and the scorer's depth-window size, without accessing annotation zones.

A rowwise dynamic program follows scanned ink in a narrow corridor around the endpoint tangent projections. The solver checks nearby original ConvNeXt tracks and rejects conflicts between simultaneous proposals. It joins only supported spans of an existing curve ID, leaving all other breaks in place. Parts that touch a recovery-guard window are protected. No new identity is emitted.

Synthetic checks passed for same-ID gap completion, reverse depth, terminal extension, and rejecting blank gaps, pigment mismatch, nearby crossings, and protected windows. Two individually valid crossing proposals were both rejected when tested simultaneously.

All three replay variants agreed with the official full-well scorer to 1e-10 on all four components for well `0bc2f85b` across 24 windows, with up to 14 extensions.

## Public 0.7783 entry replay

| Variant | Wells | Curve-PQ | Gain vs entry replay [95% CI] | Gain vs prior guard | Windows with more false traces | Net matches vs guard | Extensions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Short same-identity gaps | 60 | 0.781040 | +0.000203 [+0.0000565, +0.0003968] | +0.000127 | 1 | +0 | 354 |
| Short same-identity gaps | 55 | 0.802075 | +0.000222 [+0.0000632, +0.0004316] | +0.000138 | 1 | +0 | 351 |
| Short and medium same-identity gaps | 60 | 0.781072 | +0.000235 [+0.0000672, +0.0004530] | +0.000159 | 1 | +0 | 361 |
| Short and medium same-identity gaps | 55 | 0.802110 | +0.000257 [+0.0000734, +0.0004929] | +0.000173 | 1 | +0 | 358 |
| Same-identity gaps and visible ends | 60 | 0.780681 | -0.000156 [-0.0004668, +0.0001476] | -0.000232 | 18 | +0 | 405 |
| Same-identity gaps and visible ends | 55 | 0.801696 | -0.000157 [-0.0004966, +0.0001749] | -0.000241 | 17 | +0 | 401 |
| Same-identity gaps with an established flank | 60 | 0.781072 | +0.000235 [+0.0000667, +0.0004501] | +0.000159 | 0 | +0 | 349 |
| Same-identity gaps with an established flank | 55 | 0.802110 | +0.000257 [+0.0000739, +0.0004878] | +0.000173 | 0 | +0 | 346 |

## Fold-held-out recovery reference

| Variant | Wells | Curve-PQ | Gain vs entry replay [95% CI] | Gain vs prior guard | Windows with more false traces | Net matches vs guard | Extensions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Short same-identity gaps | 60 | 0.778687 | +0.000203 [+0.0000565, +0.0003966] | +0.000126 | 1 | +0 | 354 |
| Short same-identity gaps | 55 | 0.800425 | +0.000222 [+0.0000631, +0.0004313] | +0.000138 | 1 | +0 | 351 |
| Short and medium same-identity gaps | 60 | 0.778719 | +0.000235 [+0.0000673, +0.0004530] | +0.000158 | 1 | +0 | 361 |
| Short and medium same-identity gaps | 55 | 0.800460 | +0.000257 [+0.0000733, +0.0004926] | +0.000173 | 1 | +0 | 358 |
| Same-identity gaps and visible ends | 60 | 0.778323 | -0.000162 [-0.0004743, +0.0001421] | -0.000238 | 18 | +0 | 405 |
| Same-identity gaps and visible ends | 55 | 0.800039 | -0.000163 [-0.0005040, +0.0001701] | -0.000248 | 17 | +0 | 401 |
| Same-identity gaps with an established flank | 60 | 0.778720 | +0.000235 [+0.0000668, +0.0004503] | +0.000159 | 0 | +0 | 349 |
| Same-identity gaps with an established flank | 55 | 0.800460 | +0.000257 [+0.0000739, +0.0004878] | +0.000173 | 0 | +0 | 346 |

## Recovery and gate

The initial internal-gap rules added one false trace in `c6fe0f72` at row 97,600. A 12-row bridge connected two original parts of 37.94 and 34.06 pixels. The scorer dropped both unjoined pieces at its 50-pixel minimum. The joined span then counted as an unmatched prediction. This example motivated the retrospective established-flank guard.

- Short same-identity gaps preserved both audited annotation matches. It accepted 354 gap joins and 0 terminal extensions with a median span of 24 rows.
- Short and medium same-identity gaps preserved both audited annotation matches. It accepted 361 gap joins and 0 terminal extensions with a median span of 25 rows.
- Same-identity gaps and visible ends preserved both audited annotation matches. It accepted 361 gap joins and 44 terminal extensions with a median span of 27 rows.
- Same-identity gaps with an established flank preserved both audited annotation matches. It accepted 349 gap joins and 0 terminal extensions with a median span of 25 rows.

The established gate requires at least +0.002 Curve-PQ, a positive 95% paired batch-stratified bootstrap lower bound, at least five improved wells, fewer misses, no emptied wells, and zero additional false-trace windows against the entry and the prior guard. Both audited annotations must remain matched on both references.

**No extension variant qualified for Kaggle submission.**
