# ROG11 · What ConvNeXt loses between foreground and whole-curve assignment

This experiment ran on the Mac CPU with the frozen ConvNeXt v2 checkpoint outputs. The production comparator was routed entry 59474961 (public 0.7978). The audits and paired replays below use the same 60 calibration wells. Ground truth supplied the forensic labels and oracle decisions. ROG11 inference used frozen votes, embeddings, existing geometry and the established protected-window list.

## Paired submission decision

| Cohort | Local control | ROG11 | Gain | Batch-stratified 95% interval | Added false | Gained / lost annotations |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| calib_60 | 0.809113 | 0.809107 | -0.000006 | [-0.000031, +0.000010] | 0 | 0 / 0 |
| other_55 | 0.806287 | 0.806280 | -0.000007 | [-0.000034, +0.000011] | 0 | 0 / 0 |

ROG11 tested whether a complete, disconnected part should belong to a neighboring incumbent identity. It uses both endpoint tangents, voted foreground and the saved 16D ConvNeXt embedding at each flank. Both owners need independent geometry in the same core. Original vertices, gaps and the number of well-level IDs are preserved. It examined 20,074 sections with usable endpoint descriptors. The shortlist contained 1,437 single-part moves in 370 image windows. The frozen rule made 12 moves in 5 wells. Scorer counts can change inside an annotation zone even when well-level counts stay fixed.

All nine protected matches and the previously recovered curve at 803c8cd5, row 59,200, were preserved. The comparator was checked at the four-component level in every one of the 2,175 scored windows. The gate is at least +0.005 with zero added false traces. The other 55 are nested within the 60. The reported confidence interval uses 5,000 paired well resamples stratified by batch. The policy and its embedding cutoffs were frozen before this replay. No thresholds were fitted to the calibration outcomes.

## Where the missing curves go

Each missed annotation-window instance appears once, in the first applicable row. Pair eligibility uses the exact official scorer at F ≥ 0.5 with four-pixel tolerance. Rough coverage diagnostics sample every fourth resampled arc point. The deficit column weights each miss by half the inverse official window denominator and then averages windows within wells and wells equally.

| First applicable condition | Misses | Share | Local Curve-PQ deficit |
| --- | ---: | ---: | ---: |
| An eligible prediction was assigned to another annotation | 511 | 30.7% | 0.018549 |
| Half the truth is covered collectively, spread across output IDs | 112 | 6.7% | 0.002198 |
| One output ID covers half the truth but misses the pair-F cutoff | 501 | 30.1% | 0.010250 |
| Voted foreground covers half, final geometry covers less | 300 | 18.0% | 0.015706 |
| Both voted foreground and final geometry cover less than half | 239 | 14.4% | 0.037537 |

The 1,663 misses are annotation-window instances, so one physical curve may contribute in several windows. Among the 511 assignment conflicts, the highest-F eligible incumbent’s assigned truth and missed truth had the following geometry.

| Conflict geometry | Instances |
| --- | ---: |
| distinct in overlapping depth | 197 |
| partly coincident | 167 |
| near coincident | 123 |
| depth separated | 24 |

Near-coincident means the two annotated traces have pair F ≥ 0.80. Partly coincident means 0.50–0.80. Among the remainder, depth-separated means a bounding depth overlap below one quarter of the shorter span. These criteria describe visible geometries and do not establish duplicate annotation errors.

## ConvNeXt graph provenance and attainable local gains

| Cohort | Pre-section graph | Final native ConvNeXt | Routed control | Safe one-part transfer oracle gain | Safe pre-section add-one oracle gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| calib_60 | 0.709396 | 0.773941 | 0.809113 | +0.000411 | +0.013160 |
| other_55 | 0.731462 | 0.798317 | 0.806287 | +0.000447 | +0.013943 |

Among current misses, 881 had at least one pre-section ConvNeXt path above the official pair threshold, 370 were actually matched by the pre-section graph, and 134 by final native ConvNeXt. Routing and previous refinements gained 2894 annotated instances over native ConvNeXt and displaced 134. These are counts on identical truth orderings.

The part-transfer oracle chooses among the frozen geometry shortlist, at most one operation per window. The pre-section oracle adds at most one archived graph path per unlocked window when it gains an annotation, preserves all previous matches and adds zero false traces. It improved 420 windows in 30 wells. Both are label-assisted window-level ceilings for their respective menus. Executable whole-well policies still need to choose useful operations without labels and preserve cross-window behavior.

The direct-addition menu by itself yielded +0.013123. Restricting the menu to indirect assignment changes yielded +0.000194. An indirect addition gives an already matched annotation a new owner and releases its incumbent to cover another annotation. The two menus can improve the same window. The largest single well contributed 0.001575 to the combined gain.

## Foreground, false traces and embedding discrimination

| Reference | Instances | Mean raw foreground coverage | Mean voted coverage | At least half covered by voted foreground |
| --- | ---: | ---: | ---: | ---: |
| Matched annotations | 9,828 | 99.2% | 99.2% | 99.9% |
| Missed annotations | 1,663 | 83.8% | 83.8% | 84.4% |
| Matched predictions | 9,828 | — | 99.1% | 99.8% |
| Unmatched predictions | 1,553 | — | 87.2% | 88.3% |

At the frozen 112/255 cutoff, voting moved 0 missed instances up across the 50% foreground-coverage boundary and 0 down. These figures measure available ink within four pixels. Coverage does not imply the identity, length or exclusivity needed for a match.

| Unmatched prediction geometry | Instances |
| --- | ---: |
| mostly away from annotations | 649 |
| competes for an eligible annotation | 598 |
| mostly on one annotation below pair cutoff | 179 |
| spans several annotations | 127 |

| Depth gap | Rival separation at destination | Comparisons | Correct nearest identity | Mean among contributing wells |
| ---: | --- | ---: | ---: | ---: |
| 32 rows | (4, 24] px | 49,879 | 88.7% | 91.3% (32 wells) |
| 32 rows | (24, 80] px | 25,741 | 97.1% | 94.9% (34 wells) |
| 160 rows | (4, 24] px | 48,782 | 84.5% | 89.3% (32 wells) |
| 160 rows | (24, 80] px | 25,271 | 95.0% | 94.9% (34 wells) |

For each labeled anchor, the true endpoint and a different-ID endpoint compete at exactly the same destination depth. The two alternatives are compared by Euclidean distance in the saved 16D field. Ties receive half credit. This conditional test requires visible voted foreground within four pixels at all three points and excludes ambiguous multi-valued truth positions. Comparisons reuse wells and curves. It probes discrimination, not end-to-end tracing accuracy.

## Why the weakest foreground cases matter

239 weak-foreground misses contribute 0.037537 of the 0.084239 missed-curve deficit under the official well weighting. The six highest-contributing wells account for 92.9% of that weak-foreground deficit. This is a targeted, label-assisted severity audit. The subset was selected after observing the current control.

| Well | Scan | Weak misses | Contribution to overall deficit | Mean coverage at 112 | At 64 | At 32 | Within 16 px at 112 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 63fae5bf | RGB | 2 | 0.012500 | 12.2% | 12.2% | 12.2% | 15.8% |
| d0ea76a6 | RGB | 145 | 0.009691 | 12.7% | 13.1% | 13.8% | 32.1% |
| d4712206 | RGB | 25 | 0.004447 | 4.7% | 5.1% | 5.5% | 18.1% |
| e0ad880c | L | 4 | 0.003571 | 33.8% | 38.2% | 44.0% | 59.2% |
| 5720af0e | RGB | 7 | 0.002593 | 6.2% | 8.2% | 12.1% | 8.5% |
| b4350b0c | RGB | 8 | 0.002083 | 2.3% | 3.0% | 3.3% | 3.2% |

Of 191 weak misses in those six wells, 0 crossed 50% coverage at 64/255 and 2 at 32/255. Widening the spatial tolerance to 16 pixels with the original threshold raised 41 above 50% coverage. Neither relaxation changes the official four-pixel tolerance. 148 had local luminance contrast of at least 30/255 near half their samples. That optical test can also pick up gridlines. [Per-instance records](../runs/rog11/weak-fields)

![Native scans, annotations and voted fields](../runs/rog11/weak-fields-examples.png)

In the sampled crop of 63fae5bf, the annotation travels through a visually blank header region. In the sampled crops of d4712206 and b4350b0c, the annotation lies along a nearly vertical line at or near the grid. These examples highlight different failure modes. A crop does not establish registration quality for an entire well.

A feasibility census searched one archived crop per original training well for narrow columns with persistent pigment. A 128–256-row labeled span was called aligned if at least 60% lay within four pixels of an annotation, unaligned if at most 10% did. Spans from one well can repeat the same physical trace.

| Original training split | Wells inspected | Aligned spans (wells) | Unaligned spans (wells) | Mixed spans |
| --- | ---: | ---: | ---: | ---: |
| fit | 88 | 235 (42) | 607 (48) | 298 |
| threshold | 22 | 66 (9) | 505 (11) | 412 |

[Training-only feasibility census](../runs/rog11/training-rail-census.json)

## Next research in priority order

1. **Train a verifier for paths discarded by the native decoder.** Recreate the pre-section graph on original training wells. Label proposed additions with their actual change in Hungarian matches, four-pixel Curve-PQ and spurious counts relative to the incumbent. Mine off-track paths inside annotated zones and duplicates of an existing match. Train and calibrate on disjoint original wells. Compare with the direct-addition oracle and require the same zero-false promotion gate on complete wells. Recovering 38% of the measured menu gain would reach +0.005 locally if it introduced no losses. Localization-aware confidence has a precedent in lane detection. [CLRerNet, WACV 2024](https://arxiv.org/abs/2305.08366)
2. **Audit registration and train targeted foreground recovery on rare scan layouts.** Use independently selected training wells with narrow colored traces over grid columns and visually verify image-to-label registration. Compare a native-resolution color branch with hard-negative grid columns on identical crops. Train on confirmed visible centers and measure path precision separately on scan headers, monochrome grids and colored gridlines before full-well replay. The weak-foreground audit below the representation table explains the limited effect of a looser threshold.
3. **Train directed continuation through crowded windows.** Use the frozen 16D features as input, nearby parallel tracks and crossings as hard negatives, and 32- and 160-row pairs from the same depth as controls. Measure identity ranking on identical held-out triplets, then actual Curve-PQ with the incumbent kept available. Split the 511 assignment conflicts by reference overlap so highly coincident annotations are evaluated separately from genuine crossing separations. [LaneAF](https://arxiv.org/abs/2103.12040)

## Reproduction

Run research.py, stages.py, weak_fields.py, examples.py, training_rails.py, then summarize.py from runs/rog11 using the project Python environment with one BLAS thread per worker. The archive loader uses raw and voted probabilities, sparse pixel positions and ConvNeXt embeddings. It does not read the HRNet embedding array. Native program outputs use archived exact pair matrices whose IDs and pair scores were verified against recovered integer coordinates. The section file supplies graph parts before pruning and joining. The native and current control are intentionally shown as distinct stages. This study did not open sealed cohorts or use Runpod.

[Frozen policy](../runs/rog11/frozen.json) · [Paired results](../runs/rog11/results.json) · [Diagnostic aggregates and scan-mode breakdown](../runs/rog11/diagnostics.json) · [Candidate register](submission-candidates.md)
