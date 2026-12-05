# Frozen ConvNeXt v2 submission and calibration audit

## Scope and frozen artifacts

The user approved the official submission after the original Phase 1C Tier 1 promotion interval crossed zero. The published Phase 1C summary recorded +0.01335 paired Curve-PQ, 95% CI [−0.00135, +0.02804], 51 wins to 29 losses, zero empty-well regressions, crossing retention 568 → 1,137, and extra traces per window 0.469 → 0.363. [Phase 1C report](phase1c-report.md)

For this run, labeled scores and diagnostics used `calib_60` only. No scans, annotations, predictions, or per-well score artifacts from `tier1_80` (80), `phase2_linker_fit` (223), `untouched_reserve_117` (117), or the batch-12 lockbox (35) were opened or evaluated. The split and partition metadata were read to verify hashes, counts and disjointness. The official 1,000 test scans supplied inputs for Track A. The frozen graph used DeepFlux blend 0.25, sigma 1.25, FG threshold 112/255, embedding-distance cutoffs at 1.15× Youden, and ranked section cutoff 0.40 with an 80% floor on occupied 50-row depth bands.

| Verified artifact | SHA-256 |
| --- | --- |
| Immutable split manifest | `54faca5ec6ccbcd9f3f7188c21988596c764846445122dd805c4eefc696115d8` |
| Linker partition | `6646003a10b31cc6058319de55d688c7bdd2174661b5e748eaa804321686dd32` |
| Frozen ConvNeXt v2 EMA | `db65a37c232d554a989d3c26de66de5a503000b8f2e5da958dc8f37c9fbfac9e` |
| Frozen standalone config | `5c536a91de4756307fe6ab9ae95ba5939c79ae5f35c6ffc8ce6f1bb03e5dc19b` |

## Track A · Frozen test inference and Kaggle

### CUDA parity

Production CUDA output matched the independently replayed Phase 1C graph parts and features after applying the frozen section classifier. Maximum absolute error was **0e+00** over Curve-PQ and matched, missed and extra curves on all three wells, against a tolerance of **≤ 1e-8**. All integer curves matched exactly after applying the same encoder to the archived graph replay. Phase 1C retained grouped out-of-fold scores and archived graph inputs. The per-well numeric references below come from that replay.

| Well | Batch | True curves | Curve-PQ | Matched/window | Missed/window | Extra/window | Max absolute error | Integer ΔPQ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 7ebbec86 | b06 | 1 | 0.99877 | 1.00000 | 0.00000 | 0.00000 | 0e+00 | +1.67e-06 |
| e11aadc1 | b11 | 4 | 0.88626 | 2.00000 | 0.11111 | 0.16667 | 0e+00 | +1.12e-05 |
| 5503f06f | b04 | 22 | 0.68795 | 7.42308 | 3.53846 | 0.84615 | 0e+00 | -8.69e-07 |

### Throughput and archive

The first ten scans in lexicographic order in `test_images_01` ran with 2 workers in 170.04 s at **5.870 MP/s** and **6.816 native tiles/s**. The slower estimate across 98.12 GP and 116,933 tiles projected **4.765 hours** and **$2.754** at $0.578/hour, below the **$12** stop threshold.

| Archive check | Observed |
| --- | --- |
| ZIP contents | One `submission.csv` with header `id,curves` in official sample order |
| ZIP SHA-256 | `984285e6ea04f0722b594438b8d2f7c410ef930b0645d5a40a0e34a51a7eb788` |
| ZIP bytes | 956,982,028 |
| Expanded CSV bytes | 3,048,176,112 |
| Sample IDs | 1000 |
| Nonempty wells | 1,000/1,000 (control 999/1,000) |
| Empty IDs | None |
| Total curves | 19,777 |
| Median / maximum curves per well | 11 / 185 |
| Total vertices | 252,893,690 |
| Encoding | Raw integer coordinates |

Each well passed the official parser for curve count, vertex count, finite bounded coordinates and continuous part arc length. The integer encoder splits overlong parts at a shared existing vertex to preserve every segment and the curve ID.

The Mac validated and cached individual CSV rows, then streamed them in original sample order. It verified the single ZIP member and recorded 60 well IDs with leading zeros. The sanitizer dropped 0 singleton vertices and 0 short curves. Two truncated transferred copies were replaced with verified Runpod originals and passed validation. The uploader independently rehashed the completed archive before transfer.

The mounted-drive writer stalled, so the Mac assembled an identical ZIP on its internal SSD. The mounted drive then recovered and briefly opened a second storage transfer. That transfer was stopped before registration. The SSD completed the only registration for frozen v2.

### Official public result

Kaggle submission **59322094** scored **0.7771** public Curve-PQ, a change of **+0.0236** vs. **0.7535** (submission 59253722). [Official leaderboard](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/leaderboard)

The 2026-12-04T00:25:55+00:00 export put the team **80 of 272** with its best score of **0.7771**. On that same snapshot this entry's score implies rank **80**, compared with rank **91** at 0.7535. Fifth scored **0.8997**, a gap of **0.1226** from this entry. First scored **0.9029**, a gap of **0.1258**. [Official leaderboard](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/leaderboard)

Eighth scored **0.8952**, a gap of **0.1181**. The archived export includes one unranked row with rank 0. Rank targets use the published positive ranks. [Official leaderboard](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/leaderboard)

### Compact control verification submission

The separately requested compact control uses the earlier 0.7535 control archive with 0.5 px RDP. The ZIP contains 1,000 IDs in official sample order, including 60 with leading zeros. It is 1,263,351,568 bytes with SHA-256 `32f08dd6e67b66144d18200ca734249cb1fd69f84fe9fa0ea39f078ddc20ff8b`.

Kaggle accepted the compact control as submission **59319834** with the requested description. The override asked to continue without waiting for this score. [Competition submissions](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/submissions)

## Track B · Calibration-only diagnostics

### Foreground, association and deletion oracles

`oracle12` was drawn deterministically with seed **31415926**, one well per batch b01–b11 and an extra well from b09. The 12 well IDs and batch assignments are recorded in `runs/track-b/oracle12_manifest.json`.

| Condition | Curve-PQ | Δ vs. v2 | Matched/window | Missed/window | Extra/window | Missed loss | Extra loss | Matched geometry loss | Crossings retained | Gaps retained |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Frozen v2 | 0.87242 | +0.00000 | 2.68420 | 0.82302 | 0.19896 | 0.08033 | 0.01944 | 0.02781 | 179/665 | 316/1184 |
| 1A · Add true foreground | 0.91519 | +0.04277 | 2.86419 | 0.64303 | 0.18939 | 0.04699 | 0.01644 | 0.02138 | 229/665 | 321/1184 |
| 1B · Perfect foreground | 0.93706 | +0.06463 | 2.93208 | 0.57514 | 0.05827 | 0.04208 | 0.00658 | 0.01428 | 390/665 | 553/1184 |
| 2A · True IDs, post-filter | 0.86994 | -0.00248 | 2.68529 | 0.82193 | 0.32686 | 0.07751 | 0.02810 | 0.02445 | 185/665 | 296/1184 |
| 2B · True IDs, pre-filter | 0.80344 | -0.06898 | 2.81945 | 0.68777 | 1.17206 | 0.05739 | 0.11235 | 0.02681 | 227/665 | 335/1184 |
| 3 · Optimal deletion, post-filter | 0.88849 | +0.01606 | 2.68420 | 0.82302 | 0.00000 | 0.08207 | 0.00000 | 0.02944 | 175/665 | 315/1184 |
| 3 · Optimal deletion, pre-filter | 0.89818 | +0.02576 | 2.83671 | 0.67051 | 0.00000 | 0.06620 | 0.00000 | 0.03562 | 190/665 | 323/1184 |

The three losses sum to `1 − Curve-PQ`. Each window contributes half the missed count and half the extra count divided by its PQ denominator, plus the loss in F-scores of matched curves. Windows with no annotated curve are omitted as in the official metric. Each well has equal weight. Counts are the average per scored 1,600-row window, then per well. Crossing and gap counts are diagnostic event totals.

The foreground oracles change pixels inside annotated zones and withhold true identities. They read frozen 16-D embeddings at every added foreground pixel, then use the existing graph and section filter. The identity conditions relabel existing continuous parts by a majority of nearby annotated-curve samples. They preserve missing strokes and cannot repair switches within a single indivisible part. The deletion oracle optimizes the allowed subset separately per scored window. Its continuity statistics are computed by stitching selected pieces under their original curve IDs.

With ideal labels before filtering, crossing retention rose from 179 to 227 and misses fell from 0.823 to 0.688 per window. Extra curves rose from 0.199 to 1.172 per window. The pre-filter identity result includes this false-positive burden. The deletion result on that pre-filter pool reached 0.89818 and isolates the potential value of pruning.

### Batch regressions and scan traits

| Batch | Wells | Control PQ | v2 PQ | Δ | Matched/window | Missed/window | Extra/window | Crossing misses | Merged flank | Identity inconsistency |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| b01 | 5 | 0.92897 | 0.95291 | +0.02394 | 2.445 → 2.501 | 0.074 → 0.018 | 0.263 → 0.191 | 25 → 28 | 0 → 0 | 0 → 1 |
| b02 | 6 | 0.70095 | 0.71265 | +0.01170 | 3.740 → 3.784 | 3.269 → 3.225 | 0.526 → 0.448 | 299 → 262 | 3 → 17 | 2 → 6 |
| b08 | 6 | 0.67892 | 0.80075 | +0.12182 | 2.081 → 2.278 | 1.804 → 1.607 | 0.749 → 0.316 | 238 → 166 | 5 → 12 | 1 → 8 |
| b09 | 5 | 0.86254 | 0.83581 | -0.02674 | 2.599 → 2.528 | 1.063 → 1.134 | 0.185 → 0.274 | 169 → 134 | 1 → 2 | 3 → 11 |

| Trait across all 60 | Spearman ρ | Unadjusted p |
| --- | --- | --- |
| Chromatic ink fraction | -0.262 | 0.0431 |
| Grayscale ink fraction | 0.262 | 0.0431 |
| Scan width | 0.098 | 0.4575 |
| Annotated curves per window | 0.317 | 0.0135 |
| Annotated gaps per curve | 0.044 | 0.7357 |

Ink chroma is the share of in-zone annotated vertices with RGB channel range over 12 levels. Grayscale is its complement. Gaps are observable annotated part breaks 16–720 rows long. The correlations describe paired well scores on the selected calibration cohort.

| Worst well | Batch | Control PQ | v2 PQ | Δ | Misses added by filter/window | Contrast missed / retained | Dominant error |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 64f8e6f3 | b05 | 0.94727 | 0.80332 | -0.14394 | 0.017 | 170.0 / 170.0 | Dashed blue trace fragments before pruning. The filter removes a long, correctly located fragment visible in the pre-filter overlay. |
| 724bc836 | b06 | 0.90746 | 0.77577 | -0.13169 | 0.000 | 148.7 / 170.0 | False-positive traces. V2 follows the blue vertical track through the scored crop although the annotation and control follow the green curves. Extra traces rise by 0.917 per window. |
| d4712206 | b10 | 0.13923 | 0.02638 | -0.11286 | 0.154 | 128.0 / 170.0 | Missed colored ink compounded by pruning. The pre-filter graph already misses the red track on the right. The final filter removes traces in the central blue/black overlap. |
| b4350b0c | b09 | 0.96337 | 0.86678 | -0.09659 | 0.000 | 118.3 / 202.8 | Thin green track absent in the pre-filter graph. The control follows it and v2 still misses it after filtering. |
| 4f889154 | b04 | 0.99894 | 0.95755 | -0.04139 | 0.000 | — / 106.2 | Incomplete abrupt lateral excursions. V2 follows the main green curve, while a horizontal section followed by the control is only partly traced before pruning and loses that fragment afterward. Whole-curve misses stay at zero. |

Manual review examined 5 paired scan overlays with the annotation, reproduced control, pre-filter graph and frozen output. The overlays and coordinates are under `runs/track-b/worst-crops` and `runs/track-b/worst-crop-index.json`.

### DeepFlux vote and Stage 2 checkpoint audit

The frozen settings scored **0.76509149** in five well-grouped out-of-fold (OOF) folds. The audit re-fit the section classifier for each higher-recall variant with the same cutoff search, 80% depth-band coverage guard and zero whole-well match collapses. The graph's touch and gap embedding cutoffs stayed frozen.

| FG threshold /255 | Section cutoff | OOF Curve-PQ | Matched/window | Missed/window | Extra/window | Δ vs. frozen OOF | Match collapses | Min coverage |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 96 | 0.40 | 0.76315 | 2.71161 | 1.76212 | 0.50033 | -0.00195 | 0 | 0.926 |
| 112 | 0.35 | 0.76037 | 2.74892 | 1.72481 | 0.58759 | -0.00472 | 0 | 0.926 |

| σ | Blend α | Pixel PR-AUC | Recall @64 | Recall @80 | Recall @96 | Recall @112 | Recall @128 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0.0 | 0.0 | 0.9930923 | 0.9297712 | 0.9262394 | 0.9230248 | 0.9200071 | 0.9169035 |
| 0.0 | 0.25 | 0.9945220 | 0.9297712 | 0.9262394 | 0.9230248 | 0.9200071 | 0.9169035 |
| 0.0 | 0.5 | 0.9915512 | 0.9297715 | 0.9262394 | 0.9230248 | 0.9200071 | 0.9169035 |
| 0.0 | 0.75 | 0.9916556 | 0.9297715 | 0.9262397 | 0.9230252 | 0.9200071 | 0.9169035 |
| 0.75 | 0.25 | 0.9945528 | 0.9297759 | 0.9262414 | 0.9230279 | 0.9200078 | 0.9169045 |
| 0.75 | 0.5 | 0.9917908 | 0.9297809 | 0.9262465 | 0.9230306 | 0.9200115 | 0.9169052 |
| 0.75 | 0.75 | 0.9921312 | 0.9297840 | 0.9262522 | 0.9230339 | 0.9200189 | 0.9169082 |
| 1.25 | 0.25 | 0.9946311 | 0.9358376 | 0.9310474 | 0.9269830 | 0.9233704 | 0.9198517 |
| 1.25 | 0.75 | 0.9930411 | 0.9459289 | 0.9423547 | 0.9384170 | 0.9346702 | 0.9312679 |

`vote_mass` deposits only from source pixels with FG probability above 0.55, rounding a bounded offset to the nearest destination. `vote_map` applies peak-normalized Gaussian smoothing and maps accumulated mass to `0.9 × sigmoid(2 × (mass − 2.5))`. `blend` adds `α × max(vote − FG, 0)` to FG. Narrow kernels concentrate support around already-confident centerline peaks. At other annotated vertices the vote is often below FG or too small after blending and 8-bit rounding to cross a tested threshold. The near ties follow from sparse deposition and the max rule. The table exposes any small threshold crossings obscured by display rounding.

Across 2,966,502 annotated vertices, the largest narrow-kernel recall change was 38 newly recovered vertices at a threshold. Against frozen 0.25 blending at the same sigma of 1.25, blend 0.75 gained 1.143 and 1.130 percentage points of vertex recall at thresholds 96 and 112. Pixel PR-AUC moved from 0.994631 to 0.993041.

Stage 2 checkpoint inventory on the mounted workspace contained `stage2-step20000.pt`. There was no saved ~10,000-step checkpoint for a full-well comparison. The earlier gap AUROC decline from 0.8936 to 0.8748 comes from the fixed crop diagnostic. Save periodic step checkpoints in Phase 3 to test whether this representation change affects full-well Curve-PQ. [Phase 1C report](phase1c-report.md)

### Next phase

**Phase 3 first.** Ideal pre-filter part IDs changed Curve-PQ by **-0.06898**. Additive true foreground gained **+0.04277**, and perfect foreground gained **+0.06463**. These are paired calibration diagnostics on 12 wells. Use them to prioritize the next experiment while preserving the sealed evaluation cohorts.

Prioritize a diverse backbone and higher-recall foreground supervision. Measure false ink and missed true strokes at fixed identity cutoffs, and retain periodic checkpoints to isolate the effect of the later training stage.

## Runpod shutdown and spend

| Workload | Measured pod hours | GPU allocation at $0.570/h (estimate) | Combined allocation at $0.578/h (estimate) |
| --- | --- | --- | --- |
| A · test pilot through archive | 4.118833 | $2.347735 | $2.380686 |
| B · calibration diagnostics | 0.465961 | $0.265598 | $0.269326 |

Runpod API read-back at **2026-12-04T00:10:40.806Z** reported pod `ybhrlv05pppcgq` as **EXITED**. The session used one NVIDIA RTX PRO 4000 Blackwell and the existing 55 GB network volume mounted at `/workspace`.

As of **2026-12-04T00:11:02Z**, Runpod posted **3.661022 GPU hours** and **$2.086782** in GPU charges for the pod, plus **$0.010185** in container disk charges. Posted total **$2.096968**. Provider entries cover the pod, so the per-track dollar amounts above are allocations from recorded wall-clock intervals. The CPU-only batch, association and deletion audits overlapped Track A and added no separate GPU interval. Provisioning, parity, transfers and any time outside the measured windows are outside the work rows. Persistent network storage is billed separately.
