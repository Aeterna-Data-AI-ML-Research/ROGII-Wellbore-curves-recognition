# Strategies and next experiments

**12 December 2026 · through ROG36.** The largest recent public gain came from assigning entire crowded windows to Curve2Former. Further cross-decoder repairs added at most 0.0009 publicly. Preserve the routed entry as the fixed paired control. Use ROG07 as the strongest tested reference for a repair that retains all six new matches without adding false traces locally.

[Public history](README.md#scored-entries) · [All ROG candidates](submission-candidates.md) · [Experiments by problem](experiments.md#research-index-through-rog36) · [Dead ends](dead-ends.md)

## What worked on Kaggle

Public changes below compare the listed submission with its stated parent. They describe complete pipelines, so the differences alone cannot isolate the effect of one layer or hyperparameter.

| Submission or change | Public Curve-PQ | Change from parent | What to retain |
| --- | ---: | ---: | --- |
| [Color-aware U-Net](experiments.md#color-aware-trace-splitting) · 59178334 | 0.4454 | First score | Split a merged trace only when two inks remain separated at shared depths. The 24-well paired gain was +0.0288. |
| [Embedding graph and ranked pruning](experiments.md#outside-pool-comparison-of-pruning-and-gap-length) · 59201185 | 0.6818 | +0.2364 | Keep explicit gap markers, native geometry, and a coverage constraint when removing weak traces. |
| [Depth-local reconstruction](decoder-research-report.md) · 59218588 | 0.7369 | +0.0551 | Rebuild and filter sections at 6,400 rows while scoring at 1,600 rows. |
| [Nonlinear pruning and centerline voting](top-five-research.md) · 59219448 then 59235683 | 0.7404 then 0.7521 | +0.0035 then +0.0117 | Evaluate section quality and vote toward curve centers before graph linking. |
| [Continuity and optical gap joins](false-ink-and-curve-identity.md) · 59253722 | 0.7535 | +0.0014 | Keep as the donor for later selective recovery. |
| [Standalone ConvNeXt v2](track-a-b-report.md) · 59322094 | 0.7771 | +0.0236 | Retain the EMA backbone, masked supervision, centerline offsets and recalibrated graph. Its [Tier 1 comparison](phase1c-report.md) gained +0.01335 with an interval crossing zero. The public run had explicit approval. |
| [Selected whole-trace recovery](convnext-edit-study.md) · 59390142 | 0.7783 | +0.0012 | Use the legacy decoder selectively to recover missing identities. |
| [Same-track fragment grouping](convnext-missing-curves.md) · 59453002 | 0.7805 | +0.0022 | Group distinct parts that follow one Curve2Former trajectory. The complete pipeline gained +0.002002 locally against 59390142. |
| [Crowding router](router-test-assembly.md) · 59474961 | 0.7978 | +0.0173 | Use incumbent-side geometry to switch 5,939 of 39,259 windows in 122 of 1,000 wells. Keep ConvNeXt elsewhere. |

### Three scored repairs of 59474961

| Probe | Public | Public gain | Gain on 60 / other 55 | Added false on 60 | What worked |
| --- | ---: | ---: | ---: | ---: | --- |
| [ROG05](rog05-replacement-veto.md) | 0.7987 | +0.0009 | +0.000819 / +0.000844 | 4 | Learned visibility and match veto retained six of six ROG02 recoveries. It removed only one of five false increases. |
| [ROG06](rog06-visibility-guard.md) | 0.7985 | +0.0007 | +0.000882 / +0.000954 | 0 | Scorer visibility checks removed all five false increases but retained only three recoveries. |
| [ROG07](rog07-match-recovery.md) | 0.7987 | +0.0009 | +0.000960 / +0.001018 | 0 | Ink and track evidence reinstated nine rejected edits, recovering the other three matches without any newly unmatched ID. |

The three probes were authorized exceptions below the +0.005 gain requirement. They share the same ROG02 nominations, and ROG06 and ROG07 made identical predictions on 895 test wells. Their gains overlap. Treat the ROG05 and ROG07 public scores as tied at Kaggle's displayed precision. [Archive checks](rog05-07-kaggle.md) · [Score audit](rog-public-score-audit.md)

## Signals worth reusing

| Evidence | Practical implication | Limitation |
| --- | --- | --- |
| [ROG11](rog11-convnext-audit.md) found 511 of 1,663 misses competed for an eligible prediction. Another 239 had less than half coverage from both foreground and final geometry. | Separate contested assignments from genuinely missing ink. Audit availability before changing a threshold. | The 239 low-coverage misses account for 0.037537 of local PQ deficit. This is an error attribution, not an achievable gain. |
| [ROG12–13](rog12-14-research.md) had safe graph and optical options together in only six windows. Their union offered +0.014687 with labels. | Keep multiple candidates from each source until comparing joint assignments with the unchanged window. | This oracle relaxes the final ID budget. Two wells supplied 87.6% of the optical opportunity. [ROG29](rog28-30-ranking.md) accepted no optical paths. |
| [ROG24](rog21-27-visual.md) improved its RGB parent by +0.009333. The multiplicity head achieved 0.5758 average precision and 0.8782 AUROC on threshold chips. | Use multiplicity as evidence that two tracks can legitimately share ink. | The full decoder scored 0.689311 against 0.809113. It would regress the control. |
| [ROG30](rog28-30-ranking.md) vetted complete suffix changes, retaining five of 271 candidates with no lost matches or added false traces. | Evaluate the actual effect of an edit on all matches and keep the option to abstain. | Its +0.00000172 change was effectively flat. Only 76 switches were safe improvements even with labels. |
| [ROG31](rog31-fused-path-oracle.md) found different annotations across 565 of 703 identifiable crossing events with an embedding jump, versus 4 of 478 without one. | Search inside continuous parts and examine both flanks. Compare with an identical cut that retains the original ownership. | Only 39 of 164 fully distinguishable jump encounters showed a reciprocal swap. This diagnostic cannot choose the new owner unaided. |

The [public score audit](rog-public-score-audit.md) attributed 44.1% of the local deficit to misses, 32.3% to false traces and 23.6% to geometry. Fifteen wells accounted for 67.4% of the deficit. Report sensitivity to the largest contributors before extrapolating a pooled gain.

## What transferred from the duplicate detector

[ROG33](rog33-duplicate-assignment.md) recovered the historical +0.011492 first-choice oracle in the audit. Adding ROG24 crossing evidence improved grouped duplicate AUROC from 0.9255 to 0.9453. Average precision for safe edits fell from 0.5762 to 0.5690. Keep crossing evidence for comparison and evaluate both outcomes independently. The 39-well experiment trained on graph and optical insertions. ROG34 tested the paired-fragment selector separately.

Three switched fit wells supplied 124 of 128 graph duplicates, while all 11 threshold wells stayed on ConvNeXt. Sample both positive and negative outcomes separately for each decoder route. Require safe held-out examples after proposal filtering. Of 94 useful optical fit proposals, only three reached the top five.

## Complementary fragments and the next experiment

[ROG32](rog32-fragment-oracle.md) tested two raw pieces on opposite sides of an embedding jump. Relative to the [ROG31 split oracle](rog31-fused-path-oracle.md), two-sided actions alone gained +0.003147 and recovered 153 more matches. The broader oracle reached 0.816783 on 60 and 0.813628 on the other 55. All choices used evaluation labels. Those decisions and their features must stay out of training.

**Learn when to leave the path unchanged.** Only 1,063 of 25,998 paired actions passed the isolated checks. Both pieces beat the simpler local alternatives on 126 of 263 accepted pairs. The selector would need to retain at least 65.2% of the combined observed gain to reach +0.005 if it incurred no losses.

[ROG34](rog34-fragment-selector.md) trained on full routed wells and selected 146 fragment repairs. It scored 0.809041 (-0.000072) on the 60 and 0.806269 (-0.000018) on the other 55. It added five false traces locally. Only the partial probe with eight changed test wells was submitted. Entry 59755275 (complete) scored 0.7978 publicly.

The assignment-risk model separated unsafe options better than the model for PQ decreases on threshold wells (AUROC 0.8687 versus 0.5540). Only two threshold wells supplied safe ROG32 actions. Both accepted edits came from one of them. Keeping the number of curve IDs fixed still allowed a replacement to lose a match.

[ROG35](rog35-joint-shortlist.md) retained five alternatives per event and tested compatible pairs. Its label-assisted replay reached 0.816165 on the 60 (+0.007052) and 0.812872 on the other 55 (+0.006585). These results measure headroom. ROG35 has no submission score. The extra two ranks over top three recovered 28 more matches and +0.000763 on the 60.

ROG36’s learned joint selector kept every original curve. The local scores remained 0.809113 on all 60 wells and 0.806287 on the other 55. The threshold wells offered no cutoff that improved PQ without admitting an unsafe edit. [ROG36 report](rog36-joint-selector.md)

## Validation protocol

- Keep public scores separate from local comparisons and retrospective oracles. Use **59474961** at 0.809113 on `calib_60` and 0.806287 on the other 55. For older studies the corresponding scores are 0.782839 / 0.803427 for 59453002 and 0.780837 / 0.801853 for 59390142. Compare paired differences only within a common reference and cohort.
- Run on the Mac. Generate features and fit on training wells. Use disjoint wells for threshold selection, and freeze before the calibration replay. The later small studies used 88 fit and 22 threshold wells from the 5,018-well backbone training manifest. Training scores on these chips are not full-well confirmation.
- Use 2,175 scored 1,600-row windows across the 60 wells and report the nested 55 separately. Give wells equal weight. Report batch-stratified paired intervals, recovered and lost annotations, new unmatched IDs, and positive increases in unmatched count by window. Never cancel an added false trace with a removal elsewhere.
- Preserve all nine protected assignments, the recovered curve in `803c8cd5` at row 59,200 and the lock in `3b5e6289` at row 20,800. Validate integer geometry with the official parser. Check the full-well score and all three count components against the incremental calculation to 1e−8.
- The promotion rule is **at least +0.005 on calib_60 and zero added false traces**, with all protections intact. Only a policy that works without labels can qualify. The reused 60 and overlapping 55 cannot establish independent confirmation. Keep the 35 batch-12 lockbox wells sealed. Check the [partition](phase1b-1c-report.md) and [later exposure history](router-test-assembly.md#sealed-cohort-unsealing-started-7-december-2026) before describing any other group as unseen.
- Reserve the next free ROG ID in the [local register](submission-candidates.md). Save the policy, cohort hashes and paired per-well results. Label diagnostic-only runs and exclude them from submission rankings.

## Historical strategy notes

The following records explain earlier model choices. Their proposed experiments, control entries and thresholds belong to their original dates. The protocol above governs the current series.

### Earlier decoder routing study

The Mac CPU router gained +0.02635 against the 59390142 calibration replay and increased false traces in 366 windows. Five crowded wells accounted for 89.9% of its gain. That finding motivated the [verifier studies](decoder-routing.md) and the later [test router](router-test-assembly.md).

### Earlier crossing proposal

Against 59390142, filtering 19 fixed winners preserved 15 recoveries, ten from one donor identity. Their safe oracle was +0.000395. Considering all eligible alternatives in those windows raised that estimate to +0.00467. This led to broader proposal generation and joint assignment experiments. [Crossing positions](convnext-exact-crossings.md) · [Three-window audit](convnext-crossing-veto.md) · [Wider selection](wide-query-selection.md)

## False ink and curve identity

The 0.7535 donor’s `continuity-neighbor + optical gap join` setting changed Curve-PQ by +0.00608 across its selection checks and +0.00090 on 44 independent wells. [False ink and curve identity](false-ink-and-curve-identity.md)

<!-- top-five-study -->
## December 1 model decisions

When this update was written, the best official entry was centerline voting at 0.7521, rank 76 of 223. Fifth scored 0.8922. The frozen nonlinear pruning model changed Curve-PQ by +0.00362 versus the logistic filter on 40 previously unused wells (paired 95% interval +0.00083 to +0.00643). The separate dual-tracer audit did not qualify either method for submission. The 440-well instance tracer changed Curve-PQ by +0.01814 versus nonlinear pruning on 32 other wells. Centerline voting gained +0.01487 on 44 unused wells across all 11 earlier batches. The missed-curve and spurious-curve components account for 0.27442 points of error in the 32-well audit. Use paired complete scans when evaluating changes to curve identity. [Comparisons and score estimates](top-five-research.md)
<!-- end top-five-study -->

The sections below preserve the decisions behind the first U-Net, the 0.6818 embedding entry and the later depth-local decoder. [Scored entries](README.md#scored-entries)

## First-submission model

Use the organizer’s U-Net in evaluation mode, with checkpoint SHA-256 `16d157fefe61a5ef6b108a200667e88f448496fecb0032345d9ca9e09f4ee7d1`. Infer at native resolution with 512-pixel tiles and 32 pixels of context. Threshold the probability map at 0.15. Link the skeleton across the complete well, retain tracks with at least 175 skeleton pixels, then test each retained trace for an ink-color split. The split needs two color groups that stay horizontally separated over shared depths. A scan that changes color farther down a single trace can keep its original identity. [Prediction entry point](../research/submit_file.py) · [Split implementation](../research/ink_split.py)

| Change | Paired evidence | Decision |
| --- | --- | --- |
| Increase the trace minimum from 100 to 175 pixels | At threshold 0.15 on 24 fresh wells with three sampled windows each, Curve-PQ rose from 0.4415 to 0.4483. Spurious predictions fell from 2.14 to 1.58 per window, with 1.73 matches for both methods. | Keep the size filter. This comparison used sampled-window decoding. |
| Split a merged trace when distinct inks persist at the same depths | On 24 additional complete wells, Curve-PQ rose from 0.5252 to 0.5540. The paired change was +0.0288, with a 95% well-bootstrap interval of +0.0056 to +0.0567. Missed traces fell from 2.05 to 1.75 per window. Extra traces rose from 1.72 to 1.97. | Keep the split. Eight wells improved, six declined and ten tied. |
| Combine the selected fine-tune with the color split | On the same 12 development wells the combination scored 0.6606, against 0.6784 for the published weights with color splitting. | Use published weights for the first submission. |

The per-well audit points to a specific precision problem. All six wells that declined gained spurious traces. Four kept the same number of matches and two gained matches. Across those six, the split added 0.53 spurious traces per window on average and reduced Curve-PQ by 0.0162. All eight improving wells gained matches, with an average Curve-PQ increase of 0.0986. For a stricter split rule, measure how many extra traces it removes and how many recovered matches it costs. These groups were defined after scoring and are suitable for diagnosis. Reserve fresh wells for validating the rule. The per-well counts are reproducible from the `per_well` entries in `runs/multibatch/decoder-audit.json`. [Whole-well audit script](../research/decoder_audit.py)

The numerical record and reproduction commands are versioned together. [Aggregate results](../research/history.json) · [Experiment log](experiments.md) · [Baseline submission status](README.md#first-leaderboard-entry)

## How to compare the next candidate

The organizer’s published training recipe draws detector-training wells from batch 01. The project’s fine-tune pilot uses batches 02, 04, 06, 08 and 10. Batch 12 supplies local evaluation for both models. [Organizer’s training notebook](https://www.kaggle.com/code/asimandia/rogii-baseline-unet-2gpu-local?scriptVersionId=371505682) · [Fine-tune sampling](../research/finetune.py)

The 12 development wells, two groups of 24 sampled-window evaluation wells, 24 complete detector-audit wells and 24 separate complete decoder-audit wells account for **108 distinct batch-12 wells**. Treat these as historical evidence. Of the 415 wells in batch 12, 307 were outside those historical cohorts. The predeclared embedding comparison reserves 24 of those, leaving 283 before the stricter-confidence study. Its independent confirmation used 24 further wells, leaving 259. The coverage-fallback study used eight additional wells and 17 historical wells, leaving 251 outside the recorded project cohorts. Record new IDs and the seed before examining candidate scores. Use earlier batches for detector training. The small validity classifier uses a designated 24-well batch-12 fit split. Exclude it when evaluating that classifier. [Split selection](../research/experiment.py) · [Detector audit](../research/model_study.py) · [Decoder audit](../research/decoder_audit.py)

1. Name the failure mode and set a control. For a new decoder, freeze the checkpoint, probability threshold, tile settings and 175-pixel filter. For a new detector, freeze the production decoder.
2. Start with the development sample. Compare matched, missed and spurious traces alongside Curve-PQ. Inspect failures across multiple wells. A label-mask oracle is a diagnostic and must be identified as such.
3. Freeze the candidate and run both methods over the same complete scans. Give the official scorer the full-well curves. Record the mean paired difference, the 95% interval resampled by well, and counts of improved and worse wells.
4. Save the commit, checkpoint hash, split IDs, seeds, device, settings and per-well scores. Keep the first public score as a reference for later entries. Use independent local evidence to choose further changes.

## Priorities after the first submission

| Priority | Hypothesis and first test | Evidence for continuing |
| --- | --- | --- |
| 1. Recover curve identity in crossings and gaps | Train a local same-curve association model from the PNG instance values or training polylines. Start with ambiguous chains inside an already detected trace. Compare with the current color split, especially on same-color crossings. A development label diagnostic retained identities and reached 0.9681 versus 0.7796 after binarization. Those figures used ground truth as input. | More matched curves on full wells, with an acceptable spurious-curve tradeoff under Curve-PQ. |
| 2. Link broken pieces across depth | Compare global assignment of candidate chain endpoints against the current greedy links. Represent gaps explicitly. Development labels had a median gap of 72 rows and a 90th percentile of 334. Compare performance on dashed and steep traces separately. | Lower missed-curve counts without the fragmentation observed in the row tracker. |
| 3. Scale detector training in a controlled comparison | Vary training coverage and zone masking separately. Keep the model architecture, decoder and development selection fixed. The earlier 80-well pilot changed several factors together. | A positive paired whole-well result against the published checkpoint, including a same-threshold comparison. |

The first identity-model pilot is complete. On the three full wells shared with a public pixel-embedding notebook, its model scored **0.7012** against **0.4520** for the project’s selected pipeline. The embedding model gained matches on this sample, with more extra curves. On the larger 24-well Kaggle CPU comparison, raw embeddings scored 0.71069 against 0.43772 for the project model. Replacing only the probability maps scored 0.46736. [Frozen cohort and results](experiments.md#predeclared-24-well-embedding-comparison) [Three-well comparison and reproduction details](experiments.md#public-pixel-embeddings-on-shared-validation-wells)

For an embedding-based entry, retain the 0.80 whole-curve confidence filter as a candidate. It raised Curve-PQ by 0.00369 on 24 separate complete wells, with 13 improving and 11 tied. The matched-curve count held steady on every well. [Filter definition, controls and uncertainty](experiments.md#local-confidence-filtering-on-the-embedding-model)

A 0.95 confidence floor selected on development lost all matches on three of 24 separate wells. Keep 0.80 as the control for subsequent confidence work. [Calibration study](experiments.md#stricter-curve-confidence-calibration)

The leading embedding-filter candidate uses 0.95 only if it preserves 80% of the 0.80 set’s curve-depth coverage. On a separate 25-well check it scored 0.64825 against 0.63813 for fixed 0.80. A 21-well CPU audit outside the public author’s validation pool confirmed a gain of +0.07784 against the first-submission model and +0.00825 against fixed 0.80. A further frozen check on the 24-well hosted cohort scored 0.72661, a gain of +0.01594 over its locally reproduced raw embedding control. [Hosted-cohort filter and replay variance](experiments.md#frozen-filter-on-the-24-well-hosted-cohort) [Coverage rule](experiments.md#preserve-curve-coverage-when-filtering-confidence) · [Independent 21-well audit](experiments.md#independent-checkpoint-replay-and-21-well-audit)

Spurious curves account for 0.20686 points of the leading model’s 0.35175-point score deficit on the 25-well cohort. Prioritize precision in crowded windows, and verify that a new filter or link preserves real curves. [Window-level score breakdown](experiments.md#where-the-embedding-model-loses-curve-pq)

Increasing the embedding graph’s maximum gap from 300 to 600 rows raised average Curve-PQ on two disjoint cohorts. The second gain was small and its interval crossed zero. On the outside-pool replay the longer gap gained 0.00147, with a paired interval of −0.01450 to +0.01442. Keep the 300-row horizon. [Gap study](experiments.md#longer-links-on-two-feature-file-cohorts)

A learned curve-validity filter trained on 24 wells and selected on a different 24 raised 25-well holdout Curve-PQ from 0.64825 to 0.68440. It removed false curves while dropping some real matches. On 21 wells outside the public feature files the fixed 0.40 operating point gained 0.02394 over coverage alone at a 300-row horizon. [Learned filter study](experiments.md#learn-which-predicted-curves-to-retain)

The reusable inference helper accepts the raw graph curves, their native uint8 foreground map, the official scorer module and the fitted JSON parameters. It preserves curve order and gap markers. Passing `learned=False` reproduces the coverage-only control. The packaged helper reproduced all four recorded 25-well holdout metrics. [Filter implementation](../research/embedding_filter.py) · [Fitted parameters and feature order](../research/embedding_validity.json) · [Notebook usage](../notebooks/01_curve_pq_benchmark.ipynb)

The priorities are hypotheses for new experiments. Earlier trials, including the generic junction decoder and five-batch training pilot, have measured failure modes that should inform their design. [Dead ends](dead-ends.md) · [Mask diagnostic](../research/mask_identity.py) · [Label geometry](../research/label_geometry.py)

## Candidate selected for entry two

Entry two used the 300-row embedding graph with ranked pruning. The first submission stays on the frozen color-aware project decoder. Ranked pruning improved on its version 4 control by 0.02749 on 27 wells excluded from classifier fitting, selection and previous holdout. On the 21 outside-pool wells ranked pruning scored 0.70933 against 0.67034 for version 4 and 0.56856 for the first-entry decoder. It improved on version 4 in seven wells and tied in 14. Spurious traces fell from 1.7926 to 0.7308 per window. Matches dipped from 2.5356 to 2.4739. [Paired replay and uncertainty](experiments.md#outside-pool-comparison-of-pruning-and-gap-length) [Ranked-pruning study](experiments.md#rank-curve-removals-within-a-depth-coverage-budget)

The fixed candidate gained 0.27764 against the original decoder on the 24 formerly reserved batch-12 wells. These IDs have now been evaluated. The ledger reconciles all 164 previously exposed wells across the project and public feature sets. It also records the seed. At that point 227 wells were unallocated. After the December audits, 35 remain. [Validation cohorts](validation-cohorts.json)

Keep the greedy graph for now. Joint endpoint assignment with a maximum-link-count objective reduced Curve-PQ by 0.00493 on 24 paired complete wells and added spurious traces. [Graph ablation](experiments.md#joint-assignment-of-endpoints-across-gaps) Kato et al. formulated chart tracing from segmentation maps as a minimum-cost-flow problem. The local experiment tested that constraint with the existing embedding costs. A longer-term detector experiment could vary synthetic curve styles and background artifacts, as explored by VeerNet. Judge both on whole-well Curve-PQ. [Kato et al., WACV 2022](https://openaccess.thecvf.com/content/WACV2022/html/Kato_Parsing_Line_Chart_Images_Using_Linear_Programming_WACV_2022_paper.html) · [Nasim et al., Journal of Imaging 2023](https://www.mdpi.com/2313-433X/9/7/136)

Keep the embedding predictions as a single-model candidate. On 24 complete wells, adding eight apparently novel project traces recovered no matches. Choosing the project decoder on the two scans with very little colored ink also lowered Curve-PQ. [Curve recovery](experiments.md#recover-missing-curves-from-the-project-decoder) · [Ink-based routing](experiments.md#choose-a-decoder-from-the-scans-ink-color)

## Decision after the independent 32-well audit

Use the ranked embedding pipeline to reproduce entry two. The original baseline remains reproducible in the quick notebook profile. For a higher-scoring future entry, work on assigning disconnected fragments to the correct trace while rejecting off-curve geometry. In the annotation-assisted study, reassigning existing parts before filtering scored 0.83568 on 21 wells. The full-well ranked pipeline scored 0.70933 on those wells.

The runnable research variant adds the parallel-track merge rule and learned section pruning. The locked 32-well comparison averaged +0.00892, with interval −0.00556 to +0.02271. Record whether a proposed change recovers true matches as well as reducing false curves. The 24 earlier evaluation wells and the locked 32 are exposed. That left 195 batch-12 wells unallocated. Later audits have reduced this to 35. Preserve them for a materially different candidate. The regularized window model, fitted feature order and cutoff are versioned with the inference helper. [Experiments](experiments.md#paired-evidence-across-56-evaluation-wells) · [Cohort ledger](validation-cohorts.json) · [Weights](../research/window_validity.json)

On the 32-well diagnostic, the second model lost 0.1633 Curve-PQ to missed traces, 0.1111 to extra traces and 0.0420 to imperfect geometry of matched traces. Use those numbers to judge the value of a new detector, association method or confidence rule. The all-candidate section model preserved more matches than the restricted classifier in the 32-well post-hoc comparison. A new independent check would be necessary before spending a submission on this combined model. [Score decomposition](experiments.md#where-the-score-is-lost) · [Candidate results](experiments.md#further-local-comparisons)

For the next association experiment, sample pairs of distinct, closely spaced annotations and same-curve continuations from earlier training batches. Compare a learned decision to keep tracks separate against the submitted graph on crowded and uncrowded held-out wells. Count recovered matches and false splits separately. The strict hand-built optical ridge detector recovered no new matches on its 24-well confirmation.

## Fresh depth-local decoder audit

Kaggle scored this frozen candidate as entry 59218588 at **0.7369** public Curve-PQ, above the 0.7139 local estimate. The 16 audit IDs are exposed. The ledger now has 35 unallocated batch-12 wells. [Full paired results and estimate](decoder-research-report.md) · [Cohort ledger](validation-cohorts.json)

## Untested levers, Phase 0 and 1 (6 Dec 2026)

Entry 59453002 scored 0.7805 public, matching its +0.0020 replay gain. The test archive is much larger than the calibration wells (98,122 MP in total, median 61.5 MP, 37.6% non-RGB scans), so local ConvNeXt v2 inference on all test wells is about 24 hours on the Metal GPU. Image-mode importance weights for `calib_60` have an effective sample size of 38.3. Well-level routing to HRNet-W32 is rejected; pixel-level fusion was then measured on `calib_60` (0.77138 against 0.76703 for ConvNeXt alone, five wells carry 59% of the gain) and rejected. The crowding router was rebuilt with incumbent-side features only and a mixed test archive was assembled and validated locally; it switches 122 of 1,000 test wells and scored 0.7978 public as entry 59474961. [Study](untested-levers-phase0-1.md), [router build](router-test-assembly.md)
