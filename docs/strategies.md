# Strategies and next experiments

## What earns the production default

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

## Priorities for the next agent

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

Increasing the embedding graph’s maximum gap from 300 to 600 rows raised average Curve-PQ on two disjoint cohorts. The second gain was small and its interval crossed zero. An outside-pool replay tests whether fewer fragments compensate for any lost matches. [Gap study](experiments.md#longer-links-on-two-feature-file-cohorts)

A learned curve-validity filter trained on 24 wells and selected on a different 24 raised 25-well holdout Curve-PQ from 0.64825 to 0.68440. It removed false curves while dropping some real matches. Test the fixed 0.40 operating point outside the public author’s validation set before choosing it for submission. [Learned filter study](experiments.md#learn-which-predicted-curves-to-retain)

The reusable inference helper accepts the raw graph curves, their native uint8 foreground map, the official scorer module and the fitted JSON parameters. It preserves curve order and gap markers. Passing `learned=False` reproduces the coverage-only control. The packaged helper reproduced all four recorded 25-well holdout metrics. [Filter implementation](../research/embedding_filter.py) · [Fitted parameters and feature order](../research/embedding_validity.json) · [Notebook usage](../notebooks/01_curve_pq_benchmark.ipynb)

The priorities are hypotheses for new experiments. Earlier trials, including the generic junction decoder and five-batch training pilot, have measured failure modes that should inform their design. [Dead ends](dead-ends.md) · [Mask diagnostic](../research/mask_identity.py) · [Label geometry](../research/label_geometry.py)

## Candidate for the next comparison

Use the 300-row embedding graph with ranked pruning as the leading candidate for a subsequent entry. Keep the first submission on the frozen color-aware project decoder. Ranked pruning improved on its version 4 control by 0.02749 on 27 wells excluded from classifier fitting, selection and previous holdout. The 21-well replay compares the 300- and 600-row horizons and the version 4 filter. These two evaluations answer different questions. [Ranked-pruning study](experiments.md#rank-curve-removals-within-a-depth-coverage-budget)

For a fresh check, use the 24 reserved batch-12 wells and freeze the candidate before opening their scores. The ledger reconciles all 164 previously exposed wells across the project and public feature sets. It also records the seed and the remaining 227 unallocated wells. [Validation cohorts](validation-cohorts.json)

Keep the greedy graph for now. Joint endpoint assignment with a maximum-link-count objective reduced Curve-PQ by 0.00493 on 24 paired complete wells and added spurious traces. [Graph ablation](experiments.md#joint-assignment-of-endpoints-across-gaps) Kato et al. formulated chart tracing from segmentation maps as a minimum-cost-flow problem. The local experiment tested that constraint with the existing embedding costs. A longer-term detector experiment could vary synthetic curve styles and background artifacts, as explored by VeerNet. Judge both on whole-well Curve-PQ. [Kato et al., WACV 2022](https://openaccess.thecvf.com/content/WACV2022/html/Kato_Parsing_Line_Chart_Images_Using_Linear_Programming_WACV_2022_paper.html) · [Nasim et al., Journal of Imaging 2023](https://www.mdpi.com/2313-433X/9/7/136)

Keep the embedding predictions as a single-model candidate. On 24 complete wells, adding eight apparently novel project traces recovered no matches. Choosing the project decoder on the two scans with very little colored ink also lowered Curve-PQ. [Curve recovery](experiments.md#recover-missing-curves-from-the-project-decoder) · [Ink-based routing](experiments.md#choose-a-decoder-from-the-scans-ink-color)
