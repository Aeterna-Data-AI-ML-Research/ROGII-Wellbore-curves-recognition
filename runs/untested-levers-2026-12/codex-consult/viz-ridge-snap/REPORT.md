# Viz ridge-snap + dual-ink split — aborted

## Result: STOP (early abort)

First 3/60 wells on ungated router assembly:

| well | ungated | oracle_lateral Δ | ink_split Δ | snap_r5_c12 Δ |
| --- | --- | --- | --- | --- |
| 01889e1d | 0.9886 | −0.9886 | 0 | −0.0118 |
| 0bc2f85b | 0.9022 | −0.8887 | −0.0201 | −0.0087 |
| 10db1e23 | 0.9788 | −0.9788 | 0 | −0.0108 |

Naive darkest-pixel lateral snap systematically hurts match geometry. Label-assisted
row-nearest-GT oracle also collapses (cross-identity collisions on shared rows).
Process killed; no LOWO. Pivot to horizontal-junk slope filter (`viz-horiz-junk/`).
