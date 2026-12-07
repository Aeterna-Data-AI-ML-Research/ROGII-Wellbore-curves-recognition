# Strategies and next experiments

## Next recovery experiment

Entry **59474961** (0.7978 public, 7 December 2026) is the new best: the 59453002 curves with Curve2Former windows chosen by the crowding router ([result](router-test-assembly.md)). A labelled Metal Curve2Former replay of that router exists on `calib_60` (ungated +0.02627, gated τ=0.124 +0.03240). Use that replay when editing router windows; use the physical replay of entry **59453002** (0.7805 public) as the Mac control for edits that do not touch them. Keep all nine protected matches, the earlier recovered curve and the locked scoring windows. Compare complete wells with the official metric on calib_60 and report the other 55 separately. Fit and freeze decisions on original training wells. On 7 December you authorized unsealing `tier1_80`, `phase2_linker_fit` and `untouched_reserve_117` for confirmation; the batch-12 lockbox stays sealed. Submit only at **+0.005 Curve-PQ or more with zero added false traces** on calib_60, or as an approved public probe. [Control reconstruction](missed-ink-recovery.md) · [Router replay](router-test-assembly.md#local-curve2former-replay-and-cleanup-ceiling-dec-7)

Prioritize wider raw Query coverage and joint selection of distinct paths against incumbent curves. The crossing screen lifted eligible-guide retention from 4 to 26 of 45 recoverable audited misses. Within the admitted pool, annotation-assisted selection of one edit per window gained +0.004803 with zero added false traces and all incumbent matches retained. The broader raw Query diagnostic on the same routed windows gained +0.017042. The admitted pool and single-edit limit fell short of +0.005 even with annotations. [Crossing-screen diagnostics](crossing-guide-recovery.md#replay-of-the-51-previously-audited-misses) · [Raw Query diagnostic](joint-anchor-tracing.md#automatic-anchors-and-paired-validation)

Mine training-well examples where a high-confidence Query competes for an already-covered annotation, especially at crossings and across parallel lines. Include unsupported paths as negatives. Test candidate additions and replacements together so that a stronger Query can improve a covered identity without leaving a duplicate. Use the available raw paths to assess coverage before comparing selectors. [False-trace attribution](crossing-guide-recovery.md#false-trace-attribution)

### Earlier decoder routing study

A Mac CPU routing experiment gained **+0.02635** against entry 59390142's calibration replay and increased false traces in 366 windows. Five historically crowded wells accounted for 89.9% of the gain. This motivated training a verifier on model-generated proposals from training wells, including parallel lines and duplicates. [Router results and per-query verification](decoder-routing.md)

### Earlier crossing proposal

Start from the submitted ConvNeXt v2 recovery policy (59390142, **0.7783 public**). Work on the Mac using the 60 calibration wells and the archived 2,175 scored windows. Keep `tier1_80`, `phase2_linker_fit`, `untouched_reserve_117` and the 35 batch-12 lockbox wells sealed. [Deployed policy](convnext-edit-study.md) · [Paired validation protocol](convnext-track-layout.md#paired-validation)

The 19 edits selected by the fixed crossing rule cannot supply the required gain. A next test is to rank alternative fragments within the same crossing windows **before** choosing the winner. Use the existing peer-overlap and lateral-jump checks, and measure whether alternatives recover matches across additional wells. The annotation-informed ceiling for choosing one safe alternative from all eligible options in the tested crossing windows was +0.00467 across 22 wells. This is a retrospective upper bound. The proposed ranking experiment has yet to run. [Candidate pool and ceilings](convnext-exact-crossings.md) · [Why the original winners saturate](convnext-crossing-veto.md)

Freeze the candidate and compare it with both the exact deployed replay (0.780837) and the fold-held-out recovery replay on the same wells. On each reference, require a mean gain of at least +0.002 Curve-PQ, a positive lower bound on the batch-stratified paired 95% interval (20,000 well resamples), at least five improved wells, fewer missed curves, and zero scored windows with increased false traces. Report how many of the original 15 window matches survive and how many distinct wells and donor identities contribute the new recoveries. These calibration wells have been used for model selection. [Gate and sensitivity checks](convnext-crossing-veto.md)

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
