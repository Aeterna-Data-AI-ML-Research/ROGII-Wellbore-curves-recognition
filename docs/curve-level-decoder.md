# Curve-level scoring opportunities

The public incumbent is Kaggle entry 59390142 at 0.7783. Its exact local replay scores 0.780837 across 60 wells and 2,175 windows. This Mac-only study measures how much current candidate geometry could recover and checks three individual-curve editing policies. It uses only the pinned calibration wells and leaves all sealed cohorts closed. [Previous router results](safe-replacement-router.md)

## How much could individual curves recover?

| Curves eligible for hindsight selection | All 60 Curve-PQ | Paired gain [95% CI] | Other 55 Curve-PQ | Other 55 gain [95% CI] | Crowded five gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Incumbent traces only | 0.80413 | +0.02329 [+0.01495, +0.03282] | 0.82689 | +0.02504 [+0.01619, +0.03531] | +0.00411 |
| Incumbent and legacy | 0.83486 | +0.05402 [+0.03880, +0.07014] | 0.85724 | +0.05538 [+0.03919, +0.07244] | +0.03905 |
| Incumbent and raw Curve2Former | 0.84328 | +0.06245 [+0.04011, +0.08677] | 0.84016 | +0.03831 [+0.02372, +0.05459] | +0.32794 |
| All three sets | 0.87008 | +0.08924 [+0.06497, +0.11479] | 0.86917 | +0.06732 [+0.04806, +0.08792] | +0.33040 |

Each row allows a label-informed subset of curves in every window. A fractional assignment solver maximizes the exact official score over that subset. The solver agreed with exhaustive enumeration on 180 seeded matrices. The curve subsets can vary between neighboring windows. Legacy curves cover the full scored cohort. Raw query geometry is limited to the previously routed cache. The ceiling applies to this candidate pool. It cannot estimate Kaggle performance or the ceiling after generating new curves.

| Unmatched annotation diagnosis | All 60 | Other 55 | Crowded five |
| --- | ---: | ---: | ---: |
| Total incumbent misses | 3,996 | 2,285 | 1,711 |
| Eligible incumbent edge lost in assignment | 2,547 | 1,119 | 1,428 |
| Eligible edge from legacy only | 205 | 198 | 7 |
| Eligible edge from raw query only | 318 | 176 | 142 |
| Eligible edges from both alternatives | 85 | 51 | 34 |
| No eligible edge in the cached pool | 841 | 741 | 100 |

The cache has scoreable raw query geometry in 559 of 2,175 windows. 56 of the misses without an eligible edge had a query pair F of at least 0.25. The eligibility cutoff is 0.50. The availability counts are per annotation and can include several annotations competing for one prediction. In particular, the incumbent-edge count is a conflict flag. It does not mean that changing the official matching would recover those misses. The subset table accounts for that competition. All four baseline score components replayed within 1e-10. The maximum reproduced query error was 0.

## Can a router safely edit an individual curve?

The models compare single whole-well edits using geometry, ink support, duplicate evidence, and agreement between the frozen decoders. A replacement exchanges one emitted ConvNeXt trace for one legacy trace. Each proposed edit is rescored with official one-to-one matching in every scored window. The learned policies choose one action at most per well. Cutoffs were selected in four inner well folds and applied to five outer well folds. Thresholds optimize gains and false-trace safety against the deployed and fold-held-out references. The calibration wells have been used in earlier research.

| Edit | All 60 gain [95% CI] | Windows with added false traces | Other 55 gain [95% CI] | Other 55 windows with added false traces |
| --- | ---: | ---: | ---: | ---: |
| Delete one, strict | +0.00000 [+0.00000, +0.00000] | 0 | +0.00000 [+0.00000, +0.00000] | 0 |
| Delete one, relaxed | +0.00000 [+0.00000, +0.00000] | 0 | +0.00000 [+0.00000, +0.00000] | 0 |
| Delete one, hindsight | +0.00954 [+0.00406, +0.01657] | 0 | +0.01040 [+0.00455, +0.01807] | 0 |
| Add one, strict | +0.00000 [+0.00000, +0.00000] | 0 | +0.00000 [+0.00000, +0.00000] | 0 |
| Add one, relaxed | +0.00000 [+0.00000, +0.00000] | 0 | +0.00000 [+0.00000, +0.00000] | 0 |
| Add one, hindsight | +0.00522 [+0.00172, +0.00941] | 0 | +0.00415 [+0.00123, +0.00770] | 0 |
| Replace one, strict | +0.00000 [+0.00000, +0.00000] | 0 | +0.00000 [+0.00000, +0.00000] | 0 |
| Replace one, relaxed | +0.00000 [+0.00000, +0.00000] | 0 | +0.00000 [+0.00000, +0.00000] | 0 |
| Replace one, hindsight | +0.00454 [+0.00251, +0.00682] | 0 | +0.00490 [+0.00275, +0.00732] | 0 |
| Best single edit with hindsight | +0.01548 [+0.00901, +0.02329] | 0 | +0.01532 [+0.00868, +0.02339] | 0 |

The replay compared 1,258 single deletions, 822 additions, and 1,116 replacements. The gate requires mean gain of at least +0.002, a positive paired 95% lower bound, five improved wells, fewer missed curves and zero windows with added false traces under both references. A submission also needs a verified archive assembled from the selected coordinates.

All learned edit policies abstained in every outer test fold.

**No learned policy passed.** No Kaggle submission was made.

## Wider query coverage

The frozen Curve2Former checkpoint ran on the Mac GPU for 44 previously unrouted windows outside the crowded five. The pilot selected four distinct wells per batch by the difference between image-predicted crowding and the number of ConvNeXt traces in the window. It froze the choices before opening their annotations.

The extra queries raised hindsight scores in 19 of 44 windows, yielding 28 net matches and the first eligible prediction for 18 annotations. The sampled expansion added +0.00146 to the all-60 ceiling and +0.00159 to the other-55 ceiling. All untested windows retain their original ceiling.

Using the expanded raw queries directly changed the sampled-window mean by -0.15389 with added false traces in 33 windows. This is a targeted proposal-coverage diagnostic. A submission requires a label-free selector that passes paired validation on complete wells.

## Development priorities

**Train a section-level identity selector first.** The incumbent-only subset ceiling gains +0.02504 on the other 55 by removing low-value sections. A single whole-trace edit trades away evidence at other depths. Use predicted geometry to split traces into overlapping depth intervals, then learn to suppress a section only when a stronger peer persists on both sides. Train on original training-well proposal outcomes and mine the duplicate and same-color parallel-line failures. Freeze the model before the calibration replay. Verify that different section decisions still assemble into valid whole-well identities. This study uses archived ConvNeXt pair matrices. For a section replay, regenerate the raw calibration curves locally and reconcile their scores to the archived reference before evaluating edits.

**Generate additional traces where the pool runs out.** 21.0% of incumbent misses have no eligible geometry in the cached pool, rising to 32.4% on the other 55. Expand the cheap specialist only where it supplies new one-to-one matches. Otherwise use automatic native-resolution anchors and continuation through crossings, with an occlusion state that carries identity through gaps. Separate candidate generation from selection in the ablation. [Automatic anchor research](seeded-tracing-research.md)

**Use the ceiling to size the next bet.** A perfect subset of the cached pool gains +0.08924 locally. Set +0.010 paired Curve-PQ as the next research milestone. Keep the +0.002 promotion floor, positive lower confidence bound, and zero added false-trace windows. Hold the full-well ConvNeXt baseline fixed and measure each change independently before combining them.

Run coverage.py, edits.py, expand_query.py, then summarize.py from the experiment directory. The protocol, full scores, chosen edits and thresholds are in the local experiment artifacts.
