# Curve-PQ experiments

## Research index through ROG36

**12 December 2026.** [Scores and estimates](rog-scorecard.md) · [Candidate register](submission-candidates.md) · [Strategies](strategies.md) · [Dead ends](dead-ends.md). Only scores in the [submission history](README.md#scored-entries) are recorded leaderboard results. Research reports use paired local controls named in each study.

| Research question | Evidence and outcome |
| --- | --- |
| Which recent repairs transferred publicly? | [ROG01 repair](overnight-identity-repair.md), [ROG02 veto](overnight-repair-veto.md) and [ROG03–04 bounded patches](bounded-cross-decoder.md) led to [ROG05](rog05-replacement-veto.md), [ROG06](rog06-visibility-guard.md) and [ROG07](rog07-match-recovery.md). The three approved probes scored 0.7987, 0.7985 and 0.7987. [Receipts](rog05-07-kaggle.md) · [Transfer audit](rog-public-score-audit.md) |
| Can the existing detector recover misses? | [ROG08–10](rog08-10-research.md) tested foreground residuals, joint trajectory selection and scan mode. [ROG11](rog11-convnext-audit.md) separated the 1,663 misses by first failure. [ROG12–14](rog12-14-research.md) tested graph paths, optical rails and local switches. None cleared the submission gate. |
| Can global association or a visual decoder replace the incumbent? | [ROG15–20](rog15-20-curvelets.md) exposed fragmentation. [ROG21–27](rog21-27-visual.md) showed a useful crossing signal but poorer full-well results for all seven models. |
| What happens if the replacement competes with keeping the existing curve? | [ROG28–30](rog28-30-ranking.md) measured actual assignment outcomes. [ROG31](rog31-fused-path-oracle.md) then allowed splits inside a continuous part and multiple non-overlapping edits. Its label-assisted +0.004223 missed the target. |
| Can complementary pieces on opposite sides of an embedding jump recover more matches? | [ROG32](rog32-fragment-oracle.md) gained +0.003147 over ROG31 with paired repairs alone. The expanded label-assisted replay gained +0.007670 over 59474961 on the 60 and +0.007341 on the other 55. No training or submission. |
| Can duplicate risk and crossing evidence enable safe additions? | [ROG33](rog33-duplicate-assignment.md) trained on 28 complete routed wells and set thresholds on 11 others. Validation gained 23 matches and added 367 false traces. No submission. |
| Can a trained selector recover ROG32's oracle gain? | [ROG34](rog34-fragment-selector.md) trained on full routed wells and selected 146 fragment repairs. It scored 0.809041 (-0.000072) on the 60 and 0.806269 (-0.000018) on the other 55. It added five false traces locally. Only the partial probe with eight changed test wells was submitted. Entry 59755275 (complete) scored 0.7978 publicly. |
| Does retaining more actions per cut improve the result? | [ROG35](rog35-joint-shortlist.md) retained five alternatives per event and tested compatible pairs. Its label-assisted replay reached 0.816165 on the 60 (+0.007052) and 0.812872 on the other 55 (+0.006585). These results measure headroom. ROG35 has no submission score. |
| Can a learned policy select the joint shortlist safely? | ROG36’s learned joint selector kept every original curve. The local scores remained 0.809113 on all 60 wells and 0.806287 on the other 55. [ROG36 report](rog36-joint-selector.md) |
| How did the earlier 59453002 studies evolve? | [Missing ink](missed-ink-recovery.md) → [automatic anchors](joint-anchor-tracing.md) → [distinct crossing guides](crossing-guide-recovery.md) → [wider queries](wide-query-selection.md) → [displacement](displacement-aware-selection.md) → [assignment veto](assignment-veto.md) → [expanded oracle training](oracle-veto-expansion.md). No policy combined +0.005 with zero added false traces. |
| Why did routing work better than standalone queries? | [Architecture fork](phase4-gm-fork-audit.md) · [train regimes](phase4-train-regime-audit.md) · [overfit pilot](phase4a0-preflight-report.md) · [standalone result](phase4a1-submission-report.md) · [forensic audit](phase4a1-forensic-audit.md) · [hybrid](curve2former-hybrid-report.md) · [crowding router](router-test-assembly.md). The ungated router changed 122 wells and gained +0.0173 publicly. |
| How did the dense backbones compare? | [Phase 1B](phase1b-1c-report.md) · [Phase 1C](phase1c-report.md) · [public result](track-a-b-report.md) · [HRNet stop](phase3-report.md) · [BatchNorm audit](phase3a-audit.md) · [corrected retry](phase3a-retry-report.md) · [fusion](untested-levers-phase0-1.md). The standalone ConvNeXt v2 public score was 0.7771. |

The dated records below preserve the original controls and decision criteria. For new work use the [current paired protocol](strategies.md#validation-protocol).

## December 7 router probe

Entry 59474961 (0.7978 public) submitted the reduced crowding router: 59453002 curves plus Curve2Former curves in 5,939 of 39,259 test windows, 122 wells. Calibration had predicted +0.027 (five-well folds) and +0.032 (batch folds); the public gain was +0.0173. [Build, checks and result](router-test-assembly.md)

Entry 59476717 (0.7963 public) gated the router to RGB/RGBA scans and wells with mean predicted gain at least 0.124 (80 wells). It scored 0.0015 below the ungated probe, so the 42 removed wells added +0.0015 public. Curve2Former is worse than the deployed entry on all 7 non-RGB calibration wells. [Details](router-test-assembly.md#guarded-variant-7-december-2026-entry-59476717)

Metal Curve2Former polylines for all 60 `calib_60` wells match the stored CUDA run (mean |dPQ| 0.0016). End-to-end labelled router replay against the physical 59453002 base: ungated +0.02627 (8 wins / 2 losses), gated τ=0.124 +0.03240 (8 / 0, optimistic). Label-assisted removal of unmatched Curve2Former curves inside router windows adds at most +0.0050; rejected as a primary lever. Sealed-cohort unsealing of `tier1_80`, `phase2_linker_fit` and `untouched_reserve_117` started the same day. [Replay and ceiling](router-test-assembly.md#local-curve2former-replay-and-cleanup-ceiling-dec-7)

## December 6 recovery experiments

Entry 59453002 scored **0.7805 public Curve-PQ** after same-track fragment merges. The three follow-ups used its physical replay as a control on 60 wells and 2,175 scoring windows. The control scored 0.782839 on calib_60 and 0.803427 on the other 55, which exclude the five crowded diagnostic wells. Each follow-up preserved the nine protected matches and the earlier recovered curve. [Scored merge](convnext-missing-curves.md) · [Control reconstruction](missed-ink-recovery.md)

| Follow-up | Calib_60 gain | Other 55 gain | Added false traces on calib_60 | Result |
| --- | ---: | ---: | ---: | --- |
| Foreground recovery | +0.000000 | +0.000000 | 0 | No foreground-dependent candidate passed the filters. [Missed-ink audit](missed-ink-recovery.md) |
| Joint tracing, precision | -0.000157 | -0.000184 | 14 | Added four net matches and lowered Curve-PQ. [Assignment and anchor study](joint-anchor-tracing.md) |
| Distinct raw crossing guides, trained selector | +0.001510 | +0.000722 | 4 | Added 89 net matches, including 41 on the other 55, and missed both submission requirements. [Crossing-guide validation](crossing-guide-recovery.md) |

For the trained crossing selector, the paired 95% interval was [+0.000533, +0.002636] on calib_60 and [+0.000037, +0.001606] on the other 55. No follow-up cleared the +0.005 gate with zero added false traces. [Per-policy results](crossing-guide-recovery.md#paired-mac-replay)

## December 5 recovery experiments

The deployed ConvNeXt v2 recovery policy scored **0.7783 on Kaggle** (+0.0012 over standalone ConvNeXt). Its **0.780837** local score uses the final policy fitted on all 60 calibration wells. The original out-of-fold recovery estimate was **0.77911**. Subsequent studies paired each candidate against both the deployed and fold-held-out policies. The table gives deltas against the deployed replay on the same 60 wells and 2,175 windows. [Scored recovery policy](convnext-edit-study.md) · [Control replay](convnext-donor-filter.md)

| Candidate | Paired Δ Curve-PQ | Windows with more false traces | Decision |
| --- | ---: | ---: | --- |
| Donor addition at 54% optical support | +0.00162 | 67 | 66 proposals missed every annotation and one duplicated a match. [Donor filtering](convnext-donor-filter.md) |
| Strict two-decoder consensus | +0.00107 | 1 | Four wells improved. [Consensus validation](convnext-consensus.md) |
| Track-layout ranker, screened pool | +0.00009 | 0 | Two wells improved. [Layout and neighboring curves](convnext-track-layout.md) |
| Fixed rule at exact crossings | +0.000355 | 3 | Recovered 15 window matches. [Exact crossings](convnext-exact-crossings.md) |
| Fixed rule with peer-overlap and width-scaled jump veto | +0.000395 | 0 | Retained all 15 matches across four improved wells. [Veto validation](convnext-crossing-veto.md) |

The last row reached the zero-false ceiling for those 19 edits. Its 95% paired interval was [+0.000021, +0.000989]. The veto thresholds were explored after inspecting the three failures. A leave-one-well-out jump calibration retained 13 of 15 matches with zero additional false traces. None of these follow-ups qualified for submission. [Per-filter comparison](convnext-crossing-veto.md#filter-and-paired-validation)

## False ink and curve identity

Twelve graph and ink settings and four optical postprocessing settings were screened on 16 complete wells. `continuity-neighbor + optical gap join` scored 0.7535 on Kaggle after a final 44-well tie-break measured an incremental +0.00035 for adding the optical join. A separate prospective 44-well replication measured +0.00090 Curve-PQ (-0.00147 to +0.00315). [False ink and curve identity](false-ink-and-curve-identity.md)

<!-- top-five-study -->
## December 1 full-well experiments

The frozen nonlinear pruning model changed Curve-PQ by +0.00362 versus the logistic filter on 40 previously unused wells (paired 95% interval +0.00083 to +0.00643). The separate dual-tracer audit did not qualify either method for submission. The 440-well instance tracer changed Curve-PQ by +0.01814 versus nonlinear pruning on 32 other wells. Centerline voting gained +0.01487 on 44 unused wells across all 11 earlier batches. The study includes instance tracing, fragment grouping, hard-example adaptation, curve pruning and sensitivity to the public test mix. [Methods, cohort sizes and results](top-five-research.md)
<!-- end top-five-study -->

The first two releases held the organizer’s U-Net fixed and changed how its output became curves. The third release also trained a detector and audited detector and decoder changes on complete wells. The published threshold of 0.15 is the control. All scores use the organizer’s Curve-PQ implementation.

## Original sampled-window validation

We drew 36 batch-12 wells with seed 0. The first 12 were used to compare methods and diagnose errors. The next 24 were reserved to validate the selected candidate at threshold 0.35. A second draw used seed 1 on the remaining wells to confirm the length effect at the published 0.15 threshold. Each well contributes up to three evenly spaced, aligned 1,600-row windows that intersect the annotated depth ranges. The scorer averages scored windows within a well and then averages wells equally. We use paired bootstrap intervals resampled at the well level.

These are local sampled-window results. A full-well run can behave differently because it lets the decoder use evidence across window boundaries. Both holdouts are within batch 12 and may share scan styles with the development wells.

## Sampled-window results

| Method | Development Curve-PQ |
| --- | ---: |
| Published decoder, threshold 0.15 | 0.6263 |
| Published decoder, threshold 0.35 | 0.6281 |
| Horizontal-flip average | 0.6263 |
| Tangent and color junction decoder | 0.4428 |
| Flip average with junction decoder | 0.4533 |
| Greedy depth tracker | 0.2584 |
| Graph order within reference chains | 0.6232 |
| Gap cap at 500 rows | 0.6144 |
| Minimum trace size of 175 pixels | 0.6431 |
| Minimum trace size of 65 pixels | 0.6245 |
| Remove short, low-confidence traces | 0.6286 |
| Mask hysteresis | 0.6263 |

| Confirmatory comparison | Control | Candidate | Delta | 95% paired interval |
| --- | ---: | ---: | ---: | ---: |
| Threshold 0.35, first 24 fresh wells | 0.4610 | 0.4729 | +0.0120 | [+0.0045, +0.0209] |
| Threshold 0.15, next 24 fresh wells | 0.4415 | 0.4483 | +0.0069 | [+0.0013, +0.0143] |

The length filter helped 10 wells at threshold 0.35 and 7 wells at threshold 0.15. The remaining wells tied within each paired test. With the published 0.15 threshold, matched curves stayed at 1.73 per window while spurious curves fell from 2.14 to 1.58. This result selected the 175-pixel control used in the later complete-well audits.

## What the diagnostics showed

- Feeding the published decoder the official label masks raised development Curve-PQ from **0.6263 to 0.7796**. Extra predicted curves per window fell from **1.36 to 0.11**, while missed curves went from **1.53 to 1.47**. This oracle collapsed all nonzero PNG values to foreground. The later mask audit below shows how much identity information this operation discarded.
- Re-expressing the annotated polylines as one x-coordinate per depth row scored **1.0000** on this sample. Depth ordering is a useful prior, with two important details. On average, **35.1%** of annotated arc length moves more than 3 columns per row. The median labeled gap was **72 rows**, and the 90th percentile was **334 rows**. These measurements motivate flexible lateral transitions and explicit gap states.
- The generic junction decoder and the greedy row tracker produced **7.75** and **10.97** spurious curves per scored window, respectively. Both passed a clean crossing check. Real scans require stronger evidence for starting and continuing a trace.


## Multi-batch detector review · 2026-11-30

Three findings changed the experiment design. The original detector had seen a single training batch. Its segmentation loss included pixels outside the rectangles where annotations were recorded. Previous project scores came from independently decoded 1,600-row windows, so they could miss long-range merges and fragmentation.

We warm-started from the organizer checkpoint and drew 16 wells per batch from 02, 04, 06, 08 and 10. Each provided 32 native-resolution 224-pixel crops, half centered on labeled ink. We restricted weighted BCE and soft Dice to labeled rectangles, kept the pretrained BatchNorm statistics and trained all affine and convolution parameters with AdamW at 0.0002, batch size 12. This comparison measures the combined training changes. Their individual effects require separate ablations.

### Selection and audit

The 12 existing development wells selected the checkpoint and probability threshold. Each candidate used the 175-pixel decoder. Development Curve-PQ was 0.6377 for the incumbent and 0.6398 for the selected detector at 360 steps and threshold 0.35. Selection used three annotated windows per well.

The final comparison used 24 randomly drawn batch-12 wells disjoint from the previous 60. Inference used every row and column of each scan, and the decoder linked traces across its full depth. The official metric clipped predictions to the annotation zones, matched curves in all eligible 1,600-row windows and weighted each well equally.

| Complete-well audit | Curve-PQ | Matched | Missed | Spurious |
| --- | ---: | ---: | ---: | ---: |
| Organizer checkpoint, threshold 0.15, minimum 175 | 0.3954 | 2.12 | 3.43 | 2.31 |
| Selected fine-tune, threshold 0.35, minimum 175 | 0.3814 | 2.13 | 3.42 | 3.10 |

The mean paired change was **-0.0139** with a 95% well-bootstrap interval of **[-0.0335, +0.0064]** (15,000 resamples). The candidate improved 7 wells and declined on 17. The median paired change was -0.0105. Counts in the table are per-window means, averaged within well. Retain the existing detector as the local incumbent. The audit did not establish a positive gain. The interval covers sampling variation across wells in batch 12. At the same threshold (0.35), the original weights scored 0.3844, a change of -0.0030 attributable to the checkpoint on these wells. The audit provides one validation batch and one training seed. Reserve new wells for subsequent model selection.

### Curve identity in the PNGs

Across 79 development curves, the median fraction of polyline vertices sharing the dominant nonzero mask value was 99.9%. Taking one median x per depth row for each mask value scored **0.9681** on the same development windows where binarization plus the reference decoder scored **0.7796**. Crossings and overwritten labels can break this mapping. The high score used ground-truth identities. A learned instance model must infer them from the RGB scan.

### Reproduce the detector study

Use the pinned environment, the organizer checkpoint and the files in the data guide. Fit and evaluate from the repository root. On a CUDA machine, replace `mps` with `cuda`.

```sh
python -m research.finetune --device mps
python -m research.model_study development --device mps
python -m research.model_study audit --device mps
python -m research.mask_identity
python -m unittest discover -s tests
```

The detailed reports and both checkpoint hashes are in `runs/multibatch/`. Development and audit reports include per-well scores. Completed well evaluations can be reused for the same protocol and checkpoint hashes. The production default uses the organizer's checkpoint, threshold **0.15**, a **175-pixel** minimum and the color-aware split. This configuration had the highest development Curve-PQ of the tested RGB-only pipelines and an independent complete-well gain. Supply both test folders and the competition sample submission before running the prediction writer.

```sh
python -m research.submit_file --device mps
```

The command writes `runs/submission.csv.zip` and checks every row with the organizer's prediction parser. The ZIP stays local until submitted separately.


## Color-aware trace splitting

On a binary label-mask diagnostic, globally separating ink colors raised the number of matched traces but also raised spurious traces from 0.11 to 1.94 per window. Development Curve-PQ fell from 0.7796 to 0.7154. We then restricted splitting to existing traces whose skeleton chains had two distinct ink colors with sustained, simultaneous support at different x positions. The conservative rule raised the label-mask diagnostic to 0.8436.

On RGB-only predictions with the published checkpoint, the frozen rule raised development window Curve-PQ from **0.6377 to 0.6784**. With the selected adapted weights and threshold 0.35, the same splitter scored 0.6606 on these development wells. We drew a separate sample of 24 batch-12 wells with seed 2403, excluding all 84 earlier wells. The audit uses the entire scan, including cross-window links, with identical probabilities and the 175-pixel decoder for the paired comparison.

| Fresh full-well decoder audit | Curve-PQ | Matched | Missed | Spurious |
| --- | ---: | ---: | ---: | ---: |
| Existing decoder | 0.5252 | 2.04 | 2.05 | 1.72 |
| Color-aware split | 0.5540 | 2.34 | 1.75 | 1.97 |

The paired change was **+0.0288** with a 95% well-bootstrap interval of **[+0.0056, +0.0567]**. It improved 8 wells and declined on 6. Use the color-aware decoder with the published detector. The detector and decoder audits used different cohorts. Compare deltas within each study.

```sh
python -m research.experiment --split development --methods baseline15 long_track15 ink_split15 --output runs/multibatch/ink-development.json
python -m research.experiment --split development --weights runs/multibatch/step-360.pt --methods baseline15 long_track35 ink_split35 --output runs/multibatch/combined-development.json
python -m research.decoder_audit --device mps
python -m research.experiment --split development --oracle --methods baseline15 long_track15 ink_split15 --output runs/multibatch/ink-oracle.json
```

## Further model experiments

1. Scale the five-batch pilot to batches 01–11 and separate training-set size from zone masking in a controlled ablation. Keep the decoder fixed and mask the segmentation loss outside annotated rectangles. Measure missed and spurious curves alongside Curve-PQ on fresh full wells.
2. Compare connected-component linking with a global path assignment over depth-ordered candidates. Use model confidence, ink appearance, and continuity as transition costs. Explicitly represent gaps, retain steep moves, and allow multiple traces to pass through a crossing. [Kato et al., WACV 2022](https://openaccess.thecvf.com/content/WACV2022/papers/Kato_Parsing_Line_Chart_Images_Using_Linear_Programming_WACV_2022_paper.pdf)
3. Test a model that predicts each trace as an instance once the larger training split and decoder control are established. Use overlapping depth windows with consistent instance linkage. [Lal et al., LineFormer](https://arxiv.org/abs/2305.01837)

## Reproduce

Use the pinned dependencies in the repository root and the organizer’s checkpoint and notebook under `references/`. Place the batch-12 labels and official scorer under `data/`. The initial split comes from `pd.read_csv(...).sample(36, random_state=0)`. The confirmation set samples 24 of the remaining IDs with seed 1. Use the corresponding TIFF files in `data/train_images_b12/` and the first 12 PNG masks in `data/train_masks_b12/`. See the [data guide](data.md) for the Kaggle download command.

```sh
python -m research.experiment --split development --oracle --output runs/curve-decoding/development.json
python -m research.experiment --split development --methods baseline15 baseline35 row_tracker ordered35 short_gap35 long_track35 short_track35 --output runs/curve-decoding/ablation.json
python -m research.experiment --split development --methods baseline15 confidence15 hysteresis15 --output runs/curve-decoding/precision.json
python -m research.label_geometry --output runs/curve-decoding/label-geometry.json
python -m research.experiment --split holdout --methods baseline15 baseline35 long_track35 --output runs/curve-decoding/holdout.json
python -m research.experiment --split confirmation --methods baseline15 long_track15 --output runs/curve-decoding/confirmation.json
```

The commands use MPS by default. Use `--device cuda` or `--device cpu` on other systems. The detailed reports are stored locally under `runs/curve-decoding/`.

## Public pixel embeddings on shared validation wells

On 30 November 2026, we evaluated Simon Makumi’s published batch-12 validation outputs from a ResNet-34 U-Net with a six-dimensional curve embedding. Its graph decoder groups chains using geometry and learned identity. The three wells below are the complete intersection of the author’s 100 validation wells and our 24-well decoder audit. We chose the intersection before scoring. [Pinned public notebook and outputs](https://www.kaggle.com/code/mufasasimon/rogii-u-net-pixel-embeddings-lb-0-5999?scriptVersionId=375944065)

| Batch-12 well | Project color-aware decoder | Public graph, geometry only | Public graph with embeddings |
| --- | ---: | ---: | ---: |
| `f507c301` | 0.1461 | 0.0116 | 0.5736 |
| `fbc5973b` | 0.6934 | 0.2552 | 0.8533 |
| `f3367d36` | 0.5164 | 0.2763 | 0.6767 |
| Mean well Curve-PQ | **0.4520** | **0.1810** | **0.7012** |

The public graph with embeddings recovered 3.86 matches per window on average, against 2.06 for the project model. It also produced more spurious traces, 3.31 against 1.84. The geometry-only ablation uses the public model’s probability map and passes no embeddings to its decoder. The public implementation also disables embedding-dependent candidate links in that mode. Comparing the two end-to-end models changes both the detector and the decoder.

To reproduce, use the notebook version linked above and its `valdump/<well>.npz` outputs for these three IDs. With the published default `P2` settings, call `curves_v2(prob, (y, x, e))` and `curves_v2(prob, None)`. Parse each result with the official scorer and call `score_well(..., details=True, chunk=1600)` using that well’s batch-12 labels and zones. Obtain the project controls from `per_well[id]["ink_split"]` in `runs/multibatch/decoder-audit.json`. The local comparison is saved in `runs/public-embedding-audit/comparison.json`. [Data and scorer](competition.md) · [Project audit](../research/decoder_audit.py)

**Decision.** Evaluate the two full pipelines on a larger, predeclared cohort with frozen thresholds. The observed mean gain of 0.2492 is exploratory and comes from three wells. The author’s own run log reports 0.6655 on their 100-well validation group. The title’s leaderboard figure of 0.5999 is author-reported. The first project submission uses the previously validated decoder.

## Predeclared 24-well embedding comparison

The follow-up protocol was fixed on 30 November 2026 before running the comparison. From the public notebook’s 100 saved batch-12 validation wells, exclude the project’s 108 previously evaluated wells. This leaves 56 eligible IDs. Sample 24 without replacement from their sorted IDs using Python’s `random.Random(30112026)`. All 24 are new to the project. The external author previously used the 100-well pool for validation. [External inputs and notebook](https://www.kaggle.com/code/mufasasimon/rogii-u-net-pixel-embeddings-lb-0-5999?scriptVersionId=375944065) · [Validation job, account access required](https://www.kaggle.com/code/moranzavdi/rogii-paired-embedding-validation)

The primary comparison is the published embedding pipeline against the project’s frozen production pipeline. Run both on the same complete wells and use the official 1,600-row-window scorer. Report mean paired Curve-PQ change and a percentile 95% interval from 20,000 well-level bootstrap resamples with seed 30112026. The two secondary arms use the public probability maps with either the project color-aware decoder at its existing 0.15 threshold or the public geometry-only graph. They diagnose the contribution of the probability maps and the learned identity cues. All settings remain fixed for the cohort.

The IDs in evaluation order are:

```text
f9ef7e29 fe2dbcbc f214cd83 f4597a02 f606f969 fb39fad0
f29e0022 fe652f42 faebf28d fb02dad8 f301a88d f54e49c7
f505f7ee f0ff31f5 f0380104 f8c2e24d fef976a7 f73d7155
fc47a1d1 fbaf8c72 f30fad58 f77f6fa6 f4c6b153 f2c15f2a
```


| Hosted 24-well comparison | Curve-PQ | Matches | Missed | Spurious |
| --- | ---: | ---: | ---: | ---: |
| Project detector and color-aware decoder | 0.43772 | 1.8462 | 2.1815 | 2.6706 |
| Public probability maps and project decoder | 0.46736 | 1.9048 | 2.1228 | 2.3811 |
| Public probability maps and geometry-only graph | 0.49651 | 1.1806 | 2.8471 | 0.8284 |
| Public graph with learned embeddings | **0.71069** | **2.6454** | **1.3822** | **2.1612** |

The raw embedding pipeline gained **+0.27297 Curve-PQ** over the project control on these 24 wells (paired 95% interval **+0.16913 to +0.38218**). Twenty-one wells improved and three declined. With the same probability maps, enabling the embedding-based graph links raised the mean from 0.49651 to 0.71069. Merely replacing the project probability maps raised 0.43772 to 0.46736. The learned identity cues account for an important part of the gain on this cohort. Its large effect size came from the external author’s validation pool. [Results on 21 scans outside that pool](#independent-checkpoint-replay-and-21-well-audit)

The downloaded report’s IDs and scoring-code SHA-256 matched the frozen local plan and scorer. All four aggregate rows were independently recomputed from its 24 per-well records in `runs/public-embedding-audit/embedding-audit.json`.


### Frozen filter on the 24-well hosted cohort

Once the four-way controls were available, the Mac decoded the same saved public feature maps and tested the previously frozen coverage fallback. The raw local graph scored 0.71067, fixed 0.80 scored 0.71432, and the coverage fallback scored **0.72661**. Its paired change versus the local raw graph was **+0.01594** (95% interval +0.00671 to +0.02813), with 15 improvements and nine ties. Against fixed 0.80 it gained **+0.01229** (interval +0.00455 to +0.02225). Seventeen wells used the stricter threshold. Spurious counts fell from 2.1619 to 1.8792 per window versus raw, while matches moved from 2.6454 to 2.6408.

**Replay check.** The local raw mean differed from the hosted raw mean by 0.000015. Nine individual wells exceeded the original per-well tolerance of 0.0001, with a maximum absolute difference of 0.000982. We then supplied identical serialized local curves to the Mac scorer and the official Linux x86-64 kernel in a local container. Their raw scores agreed on all 24 wells. The end-to-end hosted decoding discrepancy remains unexplained. All filter deltas above compare methods using the same locally decoded curves. The native comparison is recorded in `runs/public-embedding-audit/hosted-filter-check/linux-native/summary.json`.

## Local confidence filtering on the embedding model

On 30 November 2026, the Mac evaluated a filter that removes an entire predicted curve when the detector gives it weak support. We kept the published embedding model, its graph decoder and its probability maps fixed. For each polyline part, take every fourth point from the official one-pixel resampling, round to the nearest pixel and deduplicate pixel coordinates across the curve. At each unique pixel take the highest detector probability in its 3×3 neighborhood. Keep a curve if the mean of those values is at least 0.80. This uses predicted probabilities alone. [Source model and validation features](https://www.kaggle.com/code/mufasasimon/rogii-u-net-pixel-embeddings-lb-0-5999?scriptVersionId=375944065)

On the three pilot wells, filtering all curves raised Curve-PQ from 0.7012 to 0.7039. Applying the same filter only to curves spanning fewer than 512 rows scored 0.7024. We selected the all-curve rule, froze it, then evaluated it on all 24 wells from the project’s historical sampled-window holdout, this time processing the complete wells. These 24 wells are disjoint from the three pilot wells and from the 24 wells in the hosted head-to-head comparison. They were in the external author’s validation pool. [Holdout selection](../research/experiment.py)

| Complete-well confirmation | Published embedding pipeline | With 0.80 filter |
| --- | ---: | ---: |
| Curve-PQ | 0.695850 | 0.699536 |
| Matched curves per window | 2.5551 | 2.5551 |
| Missed curves per window | 1.1088 | 1.1088 |
| Spurious curves per window | 3.0332 | 2.9655 |
| Predicted curves across all 24 complete scans | 2,534 | 2,350 |

The paired gain was **+0.003686 Curve-PQ**, with a 95% well-bootstrap interval of **+0.000831 to +0.008598** (20,000 resamples, seed 30112027). Thirteen wells improved and eleven tied. Every well retained its original match count. Keep the filter as a candidate for an embedding-based entry. Its effect on the public leaderboard is unmeasured.

The project volume contains the frozen IDs, per-well scores and aggregate result in `runs/public-embedding-audit/local-confidence/`. From the repository root, run `python runs/public-embedding-audit/local-research/local_confidence.py all --manifest runs/public-embedding-audit/local-confidence/confirmation-plan.json`, then `python runs/public-embedding-audit/local-research/summarize.py`. The local runner needs NumPy, SciPy and OpenCV. These scripts read the published `valdump` files and local batch-12 labels without GPU or network access.

## Local detector blend

On the three pilot wells, the Mac generated the project model’s native-resolution probabilities in FP32 and combined them with the published embedding model’s probabilities. The blend used 75% embedding-model probability and 25% project-model probability, rounded to uint8. Embeddings, graph settings and all labels for evaluation were held fixed. The public pipeline alone scored 0.70118, the blend scored 0.68674, and the project pipeline scored 0.45197. The blend reduced Curve-PQ on two wells and raised it by 0.00104 on the third. Keep the original probability map for the embedding candidate. A calibrated or learned blend would require separate validation. Per-well results are in `runs/public-embedding-audit/local-blend/`. [Pinned source model](https://www.kaggle.com/code/mufasasimon/rogii-u-net-pixel-embeddings-lb-0-5999?scriptVersionId=375944065)

## Stricter curve-confidence calibration

On the 24 wells used to confirm the 0.80 rule, thresholds of 0.80, 0.85, 0.90 and 0.95 scored 0.69954, 0.70437, 0.71475 and 0.72595 respectively. We selected 0.95 by mean Curve-PQ. Before tuning, seed 30112028 fixed a separate sample of 24 from the 32 public-feature wells outside the historical project cohorts and the hosted comparison. We evaluated only the selected 0.95 threshold and the 0.80 control on those wells. [Feature definition](#local-confidence-filtering-on-the-embedding-model)

| Independent local confirmation | 0.80 control | 0.95 candidate |
| --- | ---: | ---: |
| Curve-PQ | 0.62498 | 0.60211 |
| Matches per window | 2.7257 | 2.5291 |
| Missed curves per window | 1.4708 | 1.6674 |
| Spurious curves per window | 2.8804 | 2.0820 |

The paired mean change was **−0.02286**, with a 95% well-bootstrap interval of **−0.07814 to +0.02015** (20,000 resamples, seed 30112029). Fifteen wells improved, five tied and four declined. Three wells lost every match, falling from 0.4584, 0.3517 and 0.1599 to zero. Those three losses outweighed the gains elsewhere. Keep the 0.80 rule. Test any future change against the frequency of entire wells losing their matches, alongside average Curve-PQ. The frozen plan, development selection and separate confirmation report are in `runs/public-embedding-audit/threshold-study/`.

## Preserve curve coverage when filtering confidence

After the 0.95 cutoff lost every match on three wells, we froze a per-well fallback before evaluating a new cohort. First build the 0.80 and 0.95 curve sets. For each curve, count the distinct 50-row depth bands hit by its four-pixel samples. Sum those counts over each set, allowing distinct curves in the same depth band to count separately. Use the 0.95 set only when its sum retains at least 80% of the 0.80 set’s sum. Otherwise use the 0.80 set. The decision uses predictions from that scan alone. [Probability sampling and confidence definition](#local-confidence-filtering-on-the-embedding-model)

The 24 wells used to diagnose the failure improved from 0.62498 to 0.63797 under this rule, and no well lost every match. That sample informed the safeguard. Confirmation used all 25 remaining wells from the public author’s feature set after excluding the pilot, both threshold-study cohorts and the hosted audit. The rule and cohort were fixed before scoring. Seventeen of the 25 had appeared in older project experiments with different decoders. These wells were unseen by this confidence-filter study. The public author had used all 25 for validation.

| Separate 25-well confirmation | Fixed 0.80 | Coverage fallback |
| --- | ---: | ---: |
| Curve-PQ | 0.63813 | 0.64825 |
| Matches per window | 3.1147 | 3.0813 |
| Missed curves per window | 1.4847 | 1.5181 |
| Spurious curves per window | 2.7961 | 2.6436 |

The paired gain was **+0.01011 Curve-PQ**. Its 95% well-bootstrap interval was **+0.00005 to +0.02397** (20,000 resamples, seed 30112030). The rule chose the stricter threshold on 14 of 25 wells. Nine scores improved, one declined and fifteen tied. No well lost all its matches. The candidate traded a small drop in matches for fewer spurious curves. Carry this rule forward for independent validation of the embedding pipeline. The original 0.80 study and this study used different cohorts, so their gains cannot be added.

On the project volume, `runs/public-embedding-audit/coverage-study/` holds the frozen plan, per-well coverage ratios and scores. Run `python runs/public-embedding-audit/local-research/coverage.py confirmation` from the repository root with the stored public validation features. [Public source and feature files](https://www.kaggle.com/code/mufasasimon/rogii-u-net-pixel-embeddings-lb-0-5999?scriptVersionId=375944065)

## Independent checkpoint replay and 21-well audit

The published feature files cover 100 wells the external author had already used for validation. A second local check loads the author’s published model weights and generates predictions directly from the RGB TIFFs outside those 100. The audit takes all 21 wells from the project’s original 24-well decoder audit that fall outside the public feature set. These wells already have scored project predictions. The confidence rule was fixed before this run. [Published model](https://www.kaggle.com/code/mufasasimon/rogii-u-net-pixel-embeddings-lb-0-5999?scriptVersionId=375944065) · [Project control cohort](../research/decoder_audit.py)

The Mac uses FP32 CPU inference with one 1,024-pixel tile at a time and 64 pixels of context. Its checkpoint SHA-256 is `37d2af42466c24ef037080a34cb9df34a5cf3f3df7c1f88cbb61be55d01ec8c2`. On replay well `f507c301`, the raw embedding model scored **0.57442** locally against **0.57361** from the published feature files. Foreground decisions differed on 0.00094% of pixels at the graph threshold. The run met the prespecified tolerances of 0.01 absolute Curve-PQ and 0.5% mask disagreement.

The primary comparison is the coverage fallback against the original project decoder. Secondary paired comparisons use fixed 0.80 and the raw embedding decoder as controls. The local plan, replay and resumable per-well results are under `runs/public-embedding-audit/external-validation/`. The paired 95% interval uses 20,000 well resamples with seed 30112031. The fixed IDs in processing order are below.

```text
f26c04e8 fc3cf389 f2cd1f3c f39b0955 f3057a62 f4ef50bd f44ec56e
f2b36553 f6c50757 f475e74d f7d05600 fa96019f fb61d7bd ff6ac779
f257c504 f377fc26 f34cde77 fc78d8e5 f409d3c4 f4f159ef fbbb3808
```


| Complete-well mean, n = 21 | Curve-PQ | Matches | Missed | Spurious |
| --- | ---: | ---: | ---: | ---: |
| Project color-aware decoder | 0.56856 | 2.3793 | 1.6243 | 1.9839 |
| Raw public embedding decoder | 0.63533 | 2.6631 | 1.3405 | 2.5373 |
| Fixed 0.80 confidence filter | 0.63815 | 2.6631 | 1.3405 | 2.4929 |
| Embedding model with coverage fallback | **0.64640** | **2.6364** | **1.3673** | **2.3561** |

The coverage fallback beat the project decoder by **+0.07784 Curve-PQ** (paired 95% interval **+0.00117 to +0.15756**), with 13 wells improving and eight declining. Against the raw embedding decoder it gained **+0.01106** (interval +0.00229 to +0.02629). Against fixed 0.80 it gained **+0.00825** (interval +0.00058 to +0.02179). The full audit ran locally in about 58 minutes of per-well inference and scoring. Its result is in `runs/public-embedding-audit/external-validation/summary.json`.

**Decision.** Advance the coverage-filtered embedding model as the candidate for a subsequent entry. The eight wells favoring the project model make curve-level recovery worth testing. Choosing the higher-scoring model separately for each well *using the labels* would average 0.68028. That retrospective calculation quantifies differing failure modes. A usable selector must operate on observable scan or prediction features and pass a separate evaluation.

## Recover missing curves from the project decoder

This local experiment freezes the embedding model’s coverage fallback and preserves every retained curve. The project U-Net proposes additional traces. A proposal must average at least 0.80 foreground support on the embedding detector’s probability map, visit at least four distinct 50-row depth bands, and have at least 80% of its unique sampled points farther than four pixels from all accepted traces. Samples use the same spacing and rounding as the confidence study. Examine proposals in decreasing support, breaking ties by sample count, and recheck novelty after each addition. The official per-well output caps also apply. [Coverage-fallback control](#preserve-curve-coverage-when-filtering-confidence)

The three shared pilot wells check execution. The fixed rule then runs on all 24 original sampled-window holdout wells, scored as complete wells. These are historical project wells. All 27 scans, RGB-model outputs and annotations are on the Mac. The primary outcome is paired Curve-PQ against the unchanged embedding predictions. Secondary outcomes count recovered matches, additional spurious curves, and scans that change. The frozen plan and reusable project-curve cache are in `runs/public-embedding-audit/curve-recovery/`. The initial file-level baseline continues to use the version 3 project decoder.

The three-well pilot added no curves. On the fixed 24-well comparison, the rule added **eight curves to five wells**. It recovered **zero additional matches**. Curve-PQ fell from **0.71606 to 0.71521** (paired change **−0.00085**, 95% interval **−0.00168 to −0.00018**). All five affected wells declined and 19 tied. Spurious curves increased by 0.0241 per window. Omit additive recovery with this rule. A later attempt would need a way to distinguish a missing labeled trace from visually plausible clutter.

## Choose a decoder from the scan’s ink color

The project decoder won eight of the 21 outside-pool audit wells. We tested whether a single image feature could predict which decoder to run. Resize each RGB scan by nearest-neighbor sampling to at most 512 columns and 4,096 rows. Among pixels whose minimum RGB channel is below 160, measure the fraction with a maximum-minus-minimum channel difference of at least 32. This gives an ink-color fraction using only the input image.

The first hypothesis favored the color-aware project decoder on color-rich scans. Switching to it above the 25th, 50th or 75th percentile of development ink color scored 0.53911, 0.57199 or 0.62510, below 0.64640 for always using the coverage-filtered embedding model. We rejected that direction.

The development data suggested a different hypothesis for very low-color scans. Switching to the project decoder below **0.06662767545** color fraction scored 0.67584 on those same 21 development wells. We froze this cutoff before testing it on the 24 separate curve-recovery confirmation wells. The candidate uses the embedding pipeline on all other scans. Its development gain is exploratory. Source measurements and selection are under `runs/public-embedding-audit/color-routing/`.

The separate 24-well comparison switched only two wells to the project model. Both declined and the remaining 22 tied. Mean Curve-PQ fell from **0.71606 to 0.71008**, a paired change of **−0.00598** (95% interval **−0.01738 to 0.00000**). The development advantage did not replicate. Use the embedding model throughout for this candidate family.

## Where the embedding model loses Curve-PQ

For the 25 coverage-fallback confirmation wells, capture the official scorer’s results on each eligible 1,600-row window. For a window with `m` matches, `u` missed curves and `v` spurious curves, write `D = m + 0.5u + 0.5v`. Its score deficit splits exactly into `0.5u/D` for missed curves, `0.5v/D` for spurious curves and `m/D − Curve-PQ` for imperfect geometry among matched pairs. Average windows within each well and then weight wells equally. Unmatched curves can reflect geometry, identity or detection errors. [Scorer definition](competition.md#how-curve-pq-rewards-a-trace)

| Across 1,230 eligible windows in 25 wells | Curve-PQ points |
| --- | ---: |
| Achieved score | 0.64825 |
| Penalty from spurious curves | 0.20686 |
| Penalty from missed curves | 0.09610 |
| Penalty from imperfect geometry on matched pairs | 0.04880 |

Spurious curves accounted for 58.8% of the observed 0.35175-point deficit. The three penalties are accounting terms. Removing one prediction or joining two traces can also change which pairs match. In windows with at least four annotated curves, the score averaged 0.51380 (15 contributing wells, 705 windows). Single-curve windows averaged 0.76063 (nine contributing wells, 178 windows). Each subgroup weights its contributing wells equally. We verified that reconstructing all 25 complete-well scores reproduced the original study to within `1e-9`. The local breakdown is in `runs/public-embedding-audit/error-budget/summary.json`.

A local follow-up tests whether longer embedding-guided links can join fragments. It changes only the public graph’s maximum candidate gap from 300 to 600 rows. Other graph settings and the coverage filter stay fixed. The training-label diagnostic found that 10% of annotated gaps exceeded 334 rows. Compare the existing 24- and 25-well coverage-study cohorts separately, with fixed inputs and 20,000 well-level resamples using seed 30112034. Neither the deficit calculation nor the gap experiment uses test labels.

### Longer links on two feature-file cohorts

| Complete wells | 300-row control | 600-row candidate | Paired change and 95% interval | Spurious per window, control → candidate |
| --- | ---: | ---: | --- | --- |
| 24 | 0.63797 | 0.65289 | +0.01492 [+0.00331, +0.02804] | 2.5153 → 2.2839 |
| Separate 25 | 0.64825 | 0.65208 | +0.00383 [−0.00572, +0.01273] | 2.6436 → 2.3681 |

The longer link raised the mean on both cohorts. On the second cohort, it reduced spurious traces by 0.2755 per window and also lost 0.0369 matches per window. The interval for its Curve-PQ gain includes zero. Keep the 300-row control available and replicate on the 21 wells outside the external author’s validation pool before selecting a horizon. The follow-up freezes both horizons, recomputes both decoders on the same local features, and records control replay drift. [Independent checkpoint study](#independent-checkpoint-replay-and-21-well-audit)

## Learn which predicted curves to retain

The spurious-curve penalty motivates a CPU-only model that ranks curves already retained by the coverage fallback. We separated 73 public-feature wells into 24 for fitting, 24 for choosing a cutoff and 25 for a final paired check. The eight model inputs are mean and tenth-percentile foreground support, the fraction of strong support samples, unique sample count, occupied depth-band count, fraction of the vertical span occupied, number of continuous parts, and horizontal spread. Counts and spread use log transforms.

Training targets come from the official one-to-one assignment in each eligible annotation window. A predicted curve contributes only where it is inside an annotated area and scoreable. Each training well contributes equal total weight. The classifier is a regularized logistic regression. Its cutoff is chosen on the selection wells from 0, 0.10, 0.20, 0.30 and 0.40 by mean Curve-PQ, with ties going to the smaller cutoff. Zero keeps the baseline. A per-well safeguard keeps the baseline if the classifier would remove over 20% of its occupied curve-depth bands.

Every cached window stores the pairwise F scores and the indices of scoreable predictions. For any proposed removal, rerun the official assignment on the retained rows. Before using a well, verify its reconstructed baseline score and all three count metrics against its previously recorded result within `1e-8`. The split and study artifacts are under `runs/public-embedding-audit/validity-study/`.

The training data contained 1,334 scored predictions. The selection cohort favored a match-probability cutoff of 0.40. On the separate 25-well holdout, the learned filter raised Curve-PQ from **0.64825 to 0.68440**, a paired gain of **+0.03616** (95% well-bootstrap interval **+0.01537 to +0.06082**, seed 30112037). Twelve wells improved, one declined and twelve tied. The filter reduced spurious curves per window from **2.6436 to 1.8637** while reducing matches from **3.0813 to 2.9500**. This is a precision–recall tradeoff with a positive net result on this holdout.

The frozen parameters and standardization are in `runs/public-embedding-audit/validity-study/model.json`. The follow-up applied the same parameters and the 0.40 cutoff to the 21 wells outside the public author’s validation set, reusing cached features from the independent long-gap experiment. The primary comparison uses the original 300-row horizon. Two secondary contrasts test whether the filter and the 600-row link work well together.

## Rank curve removals within a depth-coverage budget

Version 4 retained all curves whenever removing every curve below match probability 0.40 would exceed a 20% coverage budget. Version 5 keeps the same classifier, cutoff, graph and budget. Visit eligible curves from lowest predicted match probability upwards and remove a curve if its occupied 50-row depth bands fit the remaining budget. A curve that exceeds the remaining budget stays. Equal scores retain the original graph ordering for the decision. Return the retained curves in their original order.

| Complete-well cohort | Version 4 | Ranked pruning | Paired change and 95% interval | Improved / worse / tied |
| --- | ---: | ---: | --- | --- |
| Earlier selection, 24 | 0.68813 | 0.70291 | +0.01478 [+0.00338, +0.02852] | 6 / 0 / 18 |
| Earlier holdout, 25 | 0.68440 | 0.72100 | +0.03660 [+0.01694, +0.05949] | 10 / 0 / 15 |
| Confirmation, 27 | 0.75556 | 0.78305 | +0.02749 [+0.00746, +0.05251] | 6 / 0 / 21 |

The first two cohorts were reused for development. Their gains triggered the predeclared 27-well confirmation. It included the remaining wells in the external author’s 100 feature files, all outside the classifier’s 24 fitting, 24 selection and 25 prior holdout wells. These 27 had previously been scored with the project decoder. The rule changed six of them. On the full 27, spurious curves per window fell from **1.7844 to 0.7387**. Matches went from **2.6325 to 2.6244**. The candidate removed 797 additional full-well curve predictions. The interval uses 20,000 resamples of wells, seed 30112039.

The release helper reproduced every retain/remove decision on 73 cached wells. On three complete scans spanning a small change, a large change and no change, both policies reproduced all four official metrics within `1e-8`. The predeclared plan, per-well scores and summaries remain in `runs/public-embedding-audit/pruning-budget/`. The public source includes the full-well confidence filter and fitted parameters. [Filter](../research/embedding_filter.py) · [Notebook](../notebooks/01_curve_pq_benchmark.ipynb) · [Machine-readable results](../research/history.json)

## Cohort overlap and the reserved audit

The 108 historical project wells and the public author’s 100 feature-file wells cover **164 distinct wells** in batch 12. The 21 outside-pool replays all belong to the original project decoder audit. The 27 ranked-pruning confirmation wells comprise 24 original sampled-window holdout wells and three complete decoder-audit wells. Each confirmation has a precise scope. The ledger records every overlap relevant to fitting, selection and these comparisons.

Among the 415 batch-12 wells, 251 fall outside both histories. Using only their identifiers, we selected 24 with Python’s `random.Random(20261201).sample(sorted(eligible_ids), 24)` for a future audit. Leave these out of fitting and threshold selection. The other 227 are unallocated. [Cohort ledger and reserved IDs](validation-cohorts.json)

## Joint assignment of endpoints across gaps

The public embedding graph sorts candidate links by cost and processes them greedily. We tested a sparse bipartite matching step for gap edges. It maximizes the number of eligible links first, then minimizes their total existing cost. Each lower endpoint and upper endpoint can participate in one gap link. The original checks for similarity between curve groups still run and all touching or within-junction candidates retain their original behavior. The graph uses the 300-row limit and the coverage filter. The learned pruning stage is disabled in both arms to isolate the change.

On three pilot wells joint matching scored 0.70780 against 0.71428. The separate, predeclared 24-well comparison scored **0.63304 against 0.63797**, a paired change of **−0.00493** (95% well-bootstrap interval **−0.01166 to +0.00143**, seed 2026120102). Four wells improved, 13 declined and seven tied. Matches rose from 2.6848 to 2.7062 per window, but spurious traces rose from 2.5153 to 2.7655. Keep greedy gap matching. This trial tested the priority given to the number of eligible links. A model that estimates a calibrated cost for leaving a gap open would test a different hypothesis. The local plan and paired records are in `runs/public-embedding-audit/global-assignment/`. [Original chart-tracing research](https://openaccess.thecvf.com/content/WACV2022/html/Kato_Parsing_Line_Chart_Images_Using_Linear_Programming_WACV_2022_paper.html)

## Outside-pool comparison of pruning and gap length

This comparison generated embedding features directly from the published checkpoint and full-resolution training TIFFs. The 21 wells are outside the external author’s 100 feature files and were used in the original project decoder audit. Classifier weights, cutoff, horizon choices and ranked retention policy were fixed before their respective comparisons. The subsequent 24-well audit is recorded below. [Cohort IDs](validation-cohorts.json)

| Model on the same 21 complete scans | Curve-PQ | Matched | Missed | Spurious |
| --- | ---: | ---: | ---: | ---: |
| Project first-submission decoder | 0.56856 | 2.3793 | 1.6243 | 1.9839 |
| Coverage only, 300-row gap | 0.64640 | 2.6364 | 1.3673 | 2.3561 |
| Coverage only, 600-row gap | 0.64786 | 2.6481 | 1.3555 | 2.2627 |
| Version 4 classifier, 300-row gap | 0.67034 | 2.5356 | 1.4681 | 1.7926 |
| Version 4 classifier, 600-row gap | 0.66777 | 2.5604 | 1.4432 | 1.7564 |
| Version 5 ranked pruning, 300-row gap | 0.70933 | 2.4739 | 1.5297 | 0.7308 |

The paired change for **version 5 against version 4 at 300 rows** was **+0.03899 [+0.01500, +0.06632]**. 7 wells improved, 0 declined and 14 tied. Against the project’s first-submission decoder the change was **+0.14077 [+0.06731, +0.21896]**, with 16 improving, 5 declining and 0 tied. The brackets give 95% paired bootstrap intervals, resampling complete wells 20,000 times.

At 300 rows, version 4 against the coverage-only control changed Curve-PQ by **+0.02394 [+0.01187, +0.03773]**. At 600 rows, version 4 against its corresponding coverage-only control changed it by **+0.01991 [+0.00860, +0.03359]**. In the separately frozen gap comparison, increasing the horizon at fixed coverage filtering changed Curve-PQ by **+0.00147 [-0.01450, +0.01442]**. The maximum absolute change when replaying the original control was 0.00000000 Curve-PQ. The local per-well records are in `runs/public-embedding-audit/external-gap/`, `external-validity/` and `external-ranked/`. The final audit independently recomputed all six reported paired intervals from these records. [Aggregate results](../research/history.json)

## First official Kaggle result

Submission **59178334** earned **0.4454 public Curve-PQ** using the version 3 project model at commit `2f1e056`. The archive contained all 1,000 test IDs and passed its input-format checks. The Kaggle score belongs to this submitted model. The embedding comparisons above use training-set validation wells. [Official submission history](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/submissions) · [Archive details](README.md#first-leaderboard-entry)

## Second entry and previously unused validation wells

The second entry freezes the public embedding checkpoint, 300-row gap graph and ranked-pruning filter at revision `950d091`. On the 24 batch-12 wells drawn before inspecting either scans or scores, the first model scored **0.44636**, raw embeddings **0.62395**, the version 4 filter **0.68607**, and ranked pruning **0.72400**. All four used the same complete wells and official Curve-PQ. The first model ran on the Mac GPU. The embedding model used local FP32 CPU inference.

| Ranked-pruning comparison | Paired change, 95% well-bootstrap interval | Improved / worse / tied |
| --- | --- | --- |
| Against submitted version 3 | +0.27764 [+0.16810, +0.39174] | 21 / 3 / 0 |
| Against version 4 | +0.03793 [+0.01295, +0.06729] | 7 / 1 / 16 |
| Against raw embeddings | +0.10005 [+0.06778, +0.13491] | 23 / 1 / 0 |

Against version 3, matched curves per window rose from 2.6437 to 3.1137, missed curves fell from 2.3917 to 1.9217 and spurious curves fell from 2.9386 to 0.6478. These 24 wells have now been evaluated. Exclude them from future claims of first-use validation. The saved plan, per-well results and 20,000-resample paired analysis are in `runs/second-submission/fresh-audit/`. [Locked IDs](validation-cohorts.json)

### What filtering alone could recover

A diagnostic used annotation labels to find the best subset of predictions independently in each official scoring window. It maximizes twice the sum of matched pair F-scores divided by the number of annotations plus the number of kept predictions. The implementation uses fractional assignment and was checked against exhaustive deletion on small matrices. On the earlier 25-well holdout, ranked pruning scored 0.72100. Perfect window-specific deletion of its remaining curves reached 0.78236. Allowing selection from all curves admitted by the coverage stage reached 0.79756. Both are optimistic ceilings for pure deletion on this fixed pool. Recovering missing paths or repairing geometry can exceed them. The corresponding figures on 24 selection wells were 0.70291, 0.74019 and 0.74925.

### Additional graph and classifier experiments

| Experiment | Outcome and decision |
| --- | --- |
| Recalibrate ranked-pruning cutoff | The 24-well selection moved from 0.40 to 0.50. On 25 separate wells it fell from 0.72100 to 0.71737, losing 0.0456 matches per window. Retain 0.40. |
| Restore high-confidence rejected curves | A fitted match probability of at least 0.80, at least four depth bands and foreground support between 0.80 and 0.95 restored zero curves on 24 development wells. |
| Change graph foreground threshold | Cutoffs 96, 128 and 160 scored 0.69932, 0.70291 and 0.69239 on the same 24 wells. Retain 128. |
| Correct the sign of the upper endpoint slope | A least-squares slope is invariant to reversing both coordinate arrays. Removing the extra minus sign improved 25-well Curve-PQ by 0.00541, with interval −0.00257 to +0.01263. On 21 outside-pool scans it changed Curve-PQ by −0.00208, with interval −0.01370 to +0.00816. No promotion. |
| Use embeddings close to gap endpoints | Blending the first or last 32 rows with the whole-fragment embedding failed the development comparison against the slope-corrected control. |
| Learn a distance from within-curve variation | A covariance adjustment fitted on 24 labeled wells gained 0.00874 on 24 selection wells. On 25 confirmation wells it lost 0.00748 and 0.1093 matches per window. Retain the original Euclidean distance. |

Local scripts, frozen settings and signed comparisons are in `runs/second-submission/research/` and the corresponding study directories under `runs/second-submission/`.

## Paired evidence across 56 evaluation wells

The first and second submitted pipelines ran on two disjoint samples of complete batch-12 wells. The 24-well audit used local CPU embedding inference and the 32-well audit used MPS embedding inference. The older U-Net used MPS in both. The 32-well baseline replay followed the frozen geometry comparison. The combined interval resamples complete wells within each cohort and preserves the 24/32 allocation.

| Wells | First model | Second model | Paired change and 95% interval |
| ---: | ---: | ---: | --- |
| 24 | 0.44636 | 0.72400 | +0.27764 [+0.16990, +0.38932] |
| 32 | 0.41917 | 0.68359 | +0.26442 [+0.18036, +0.35190] |
| 56 | 0.43082 | 0.70091 | +0.27009 [+0.20367, +0.33862] |

Across 56 wells the embedding pipeline won 49, lost 6 and tied 1. Matched traces per window rose from 2.369 to 2.923, misses fell from 2.491 to 1.936, and spurious traces fell from 3.028 to 0.886. Sampling, selection and decisions are recorded by well. [Cohort ledger](validation-cohorts.json) · [Aggregate history](../research/history.json)

### Curve identity and local filtering

The foreground audit used 931 official windows on 21 wells. At the production threshold, 97.39% of annotated curve samples had a predicted foreground pixel within four pixels, averaging within wells. This measures coverage and leaves foreground precision and identity open. An annotation-assisted diagnostic reassigned existing geometry to the closest true curve by majority vote within the annotated area. It scored 0.73982 when assigning whole ranked curves, 0.80943 when assigning their individual parts, and 0.83568 when assigning parts before filtering. The ordinary ranked decoder scored 0.70933 on those same scans. The diagnostic uses labels and provides no test-time prediction.

The merge guard keeps two components separate when their horizontal spans are more than eight pixels apart at three consecutive 16-row samples. The window classifier combines eight whole-curve features with the same eight computed locally. Its regularized logistic fit used 2,641 labeled curve-window observations from 24 fitting wells, with equal total weight per well. We selected its 0.40 cutoff on 24 other wells. The classifier removes weak 1,600-row sections and keeps the identities of surviving parts.

| Evidence | Ranked control | Guard only | Window filter only | Guard and filter | Combined paired change, 95% interval |
| --- | ---: | ---: | ---: | ---: | --- |
| 21 historical wells | 0.70933 | 0.75685 | 0.71922 | 0.76782 | +0.05849 [+0.01438, +0.11421] |
| 24 prior audit wells | 0.72400 | 0.74521 | 0.73445 | 0.75689 | +0.03290 [+0.00782, +0.06947] |
| 32 previously unused wells | 0.68359 | 0.68574 | 0.68963 | 0.69251 | +0.00892 [-0.00556, +0.02271] |

The locked 32-well result is the most informative comparison for choosing a new entry. It gained 0.00892 on average with 18 wins, five losses and nine ties. It reduced spurious traces by 0.448 per window and lost 0.087 matches. The interval still includes zero. The public second entry uses the frozen ranked control.

Depth-local graph reconstruction used 6,400-row cores with a 256-row halo on both ends. The decoder matched neighboring traces one to one across the overlap at a minimum pair F of 0.65. Its paired gains against ranked pruning were +0.04469 on 24 development wells, +0.00159 on 25 confirmation wells, +0.02695 on the historical 21, and +0.02729 on the later 24. Combining that decoder with the guard reached 0.76277 on the later 24, compared with 0.72400 for the ranked control. The 32-well locked protocol tested the guard and window classifier. Its results cannot establish the benefit of the depth-local graph.

### Models and alternatives evaluated on the Mac

| Trial | Result on held-out complete wells | Decision |
| --- | --- | --- |
| Refine the six embedding output filters on labeled instance crops | +0.00225 on 21 wells, interval −0.03342 to +0.03083, with unchanged foreground maps | Keep the published weights. |
| Train identities across different depths | A residual model learned from 640 pairs of crops on 64 earlier-batch wells. On 160 pairs from 16 other wells, same-ID distance fell from 0.657 to 0.461 while distinct IDs below distance one increased from 6.2% to 14.4%. Full-well delta on the 24 confirmation wells was +0.00073 [-0.01705, +0.01522]. | The distance improvement did not yield a reliable Curve-PQ gain. |
| Learn graph-edge order | A regularized model fitted on 88,628 labeled links gained 0.00142 on 24 development wells and lost 0.00494 on 25 confirmation wells. | Keep original ordering. |
| Center moderately thick strokes | 0.69584 versus 0.70291 on 24 development wells. | Keep the original polyline geometry. |
| Select maximum-depth nonoverlapping branches | The best mode from 24 development wells gained 0.02524, then lost 0.01598 on 25 confirmation wells. | Retire this path-selection rule. |
| Reflect the scan and concatenate the two views' identity features | +0.00010 on 21 wells and −0.00290 on the 24 confirmation wells. | Keep single-view inference. |
| Add observed ink chromaticity to neural embeddings | The two added-color scales scored 0.70875 and 0.70817 against 0.70933 on 21 wells. | Keep the original distance. |

The in-repository helper loads the pinned upstream graph by SHA-256, verifies the supplied model weights, and traces one scan at original resolution. Its four combinations of guard and window pruning reproduced all four metric components on 45 wells within `1e-8`. On one scan the foreground map, sparse coordinates and embeddings also matched the saved CPU arrays bit for bit. The notebook example uses the frozen entry settings by default. [Inference](../research/embedding_inference.py) · [Window model](../research/window_validity.json) · [Data and execution](data.md#reproduce-the-second-embedding-entry)

## Second official Kaggle result

Submission **59201185** scored **0.6818 public Curve-PQ**, up **+0.2364** from 0.4454. The team moved from **152 of 203** in the pre-upload snapshot to **89 of 206** in the post-score public snapshot. When inference was first launched the team had been 150th of 200. Other teams continued submitting during inference. [Official submission history](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/submissions) · [Public leaderboard](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/leaderboard)

| Submission artifact | Verified value |
| --- | --- |
| Frozen model revision | `950d091febd6520afb06e0924054c97974a3376e` |
| Test wells / nonempty predictions | 1000 / 1000 |
| Archive bytes | 1,034,782,068 |
| SHA-256 | `9cbf864d855482c207343bb53acdea41cda0f30533a82ae852a177fcd0b83ce1` |
| Before snapshot | `rogii-2-wellbore-curve-tracing-publicleaderboard-2026-12-01T09:51:24.csv` |
| After snapshot | `rogii-2-wellbore-curve-tracing-publicleaderboard-2026-12-01T10:55:11.csv` |

The first inference attempt stopped before upload when a continuous part exceeded two million pixels. The successful run split such parts at existing vertices, preserved their curve ID and all drawn segments, and checkpointed each well. The archive passed validation for all 1,000 test IDs. The initial single-request transfer disconnected before Kaggle registered an entry. The transfer recovery used acknowledged byte ranges and checked the submission history before registration. The submitted predictions contain 303,924,756 vertices, a median of 12 curves per well, and a maximum of 232. The release includes a regression test for the original failure. [Embedding inference](../research/embedding_inference.py) · [Geometry tests](../tests/test_embedding_geometry.py)

### Where the score is lost

On the 32 evaluation wells, the per-window denominator is twice the number of matches plus missed and extra curves. A missed reference contributes one divided by the denominator to the score loss. An extra prediction contributes the same amount. The remaining loss is imperfect alignment of matched curves. These three losses and Curve-PQ add to one in each official window. We checked all 984 windows and verified both aggregate scores against the earlier paired run.

| Pipeline | Curve-PQ | Loss from missed curves | Loss from extra curves | Loss on matched geometry |
| --- | ---: | ---: | ---: | ---: |
| First submission | 0.41917 | 0.19929 | 0.27610 | 0.10544 |
| Second submission | 0.68359 | 0.16334 | 0.11108 | 0.04199 |

Crowded traces accounted for much of the remaining missed-curve loss. In an exploratory split of these 32 wells, the half with more annotation points within eight pixels of a second true curve scored 0.58433, compared with 0.78285 for the other half. Their respective loss from missed references was 0.24802 and 0.07866. Each group's 16 wells carry equal weight. Annotation proximity is a retrospective diagnostic and is unavailable on test scans.

### Further local comparisons

A classifier trained on **4,162** curve-window observations across all raw graph candidates allowed locally strong sections of globally rejected curves to return. Its selected threshold was 0.35. Compared with the unmodified second entry, its gains were +0.01119 on 24 selection wells, +0.00955 on 25 confirmation wells, +0.01258 on the 21-well historical replay, and +0.00892 on the 24-well audit. Against section pruning limited to the ranked survivors, the respective deltas were +0.00218, −0.00126, +0.00268 and −0.00154. The larger candidate pool changed the match/false-positive tradeoff without yielding a consistent advantage over the restricted classifier.

On the previously used 32-well cohort, the post-hoc combination of the depth-local graph, parallel-track guard and all-candidate window model scored **0.69391**. The frozen second model scored **0.68359**. The combination averaged 2.795 matched curves and 0.796 extra predictions per window, compared with 2.780 and 1.065 for the second entry. The corresponding depth-local graph with the restricted classifier scored 0.69236. These comparisons share the same wells as the original guard experiment.

Widening the touching-component embedding distance from 1.2 to 1.6 gained 0.00366 on 25 confirmation wells (interval −0.00864 to +0.01498), 0.00258 on the 21-well historical replay and 0.01655 on the 24-well audit. Removing small-component absorption and enforcing two alternative distance caps all lost on selection. Adding a half-resolution view gained 0.02442 on 21 development wells and lost 0.00038 on 24 confirmation wells. Preserving pairwise distances in the cross-depth embedding loss gained 0.00405 on 21 and lost 0.00315 on 24. [Machine-readable comparisons](../research/history.json)

### Follow the missed annotations

Across 984 official windows, the second model missed 2,312 annotated curve appearances. Of these, 1,741 had a qualifying pair that lost the one-to-one assignment. For 174 others, retained predictions covered at least 80% of the sampled annotation, but no individual curve met the pair threshold. For 323, the raw foreground covered at least 80% while retained curves fell below that level. The remaining 74 had less than 80% coverage in both. Distances were measured at every eighth official annotation sample with the scorer's four-pixel tolerance. These are appearance counts, so a long curve can occur in several windows. Among the 21 wells with misses, the mean per-well fraction that had an eligible competing prediction was 42.4%. The appearance-weighted fraction was 75.3%. The contrast shows why this diagnosis must also be checked well by well.

A frozen RGB follow-up looked for two sustained, distinct optical ridges next to a retained track, each with detector support. Selection added 8 curves across 21 wells and changed Curve-PQ by +0.00008 (95% interval -0.00006 to +0.00031). Confirmation added 6 curves across 24 wells and changed Curve-PQ by -0.00021 (95% interval -0.00061 to +0.00000).

## Untested levers study, Phase 0 and 1

Parity of stored replay scores: 59390142 at 0.7808371795 (difference 1.8e-07 from 0.780837) and 59453002 at 0.7828392028 (difference 1.1e-16). Device benchmark on well `01889e1d` (38.1 MP): MPS fp32 0.78 s per tile and 33.98 s per well (0.893 s per MP), CPU fp32 14.52 s per tile, MPS bf16 flips 159 selected pixels. Test archive header audit: 1,000 wells, 192 bilevel, 184 palette, 51 RGBA, 4 grayscale, 78 wider than 2,048 px. Routing ceiling: +0.01007 with labels, concentrated in five wells. Commands and files are listed in [untested-levers-phase0-1.md](untested-levers-phase0-1.md).
