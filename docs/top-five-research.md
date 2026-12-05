# Top-five leaderboard research

## Centerline voting result on 2 December 2026

The team's best is now **0.7535** (entry 59253722, rank 77 of 234). That entry added continuity-neighbor links and an optical gap join to centerline voting. [False ink and curve identity](false-ink-and-curve-identity.md)

Centerline voting scored **0.7521 public Curve-PQ**, up 0.0117 from nonlinear pruning. The 04:37 UTC leaderboard ranked the team **76 of 223**. Fifth scored **0.8922**, leaving 0.1401. Holding other teams fixed on this snapshot, the previous score would rank 78. The preceding snapshot had 212 teams and ranked 0.7404 at 75. [Official leaderboard](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/leaderboard)

The learned centerline votes improved all eleven batch means on the frozen 44-well transfer test. The larger 2,200-well joint model failed to improve on the voting model in its 12-well screen. In a separate 12-well diagnostic, giving the decoder true ink locations produced 0.8450 while withholding curve identities. These results identify errors in both foreground detection and stroke grouping. A top-five score remains unverified.

## Starting leaderboard target

The Kaggle export at 11:18 UTC on 1 December 2026 put the configured team, Moran Zavdi, at **89 of 206 with 0.6818 Curve-PQ**. Fifth place scored **0.8920**, twentieth scored **0.8634** and fiftieth scored **0.8003**. Reaching fifth from 0.6818 requires gaining 0.2102, about 66% of the remaining distance to a perfect score. At the same snapshot, 0.7139 would rank 81st. The private 70% of the test set determines the final standings. [Official leaderboard](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/leaderboard) · [Competition rules and metric](competition.md)

On 32 historical full wells, the ranked pipeline averaged 0.68359. The worst eight wells contributed 54.6% of its total error. Raising all eight to a perfect score would still leave that cohort at 0.85642. Its additive error decomposition attributed 0.16334 to missed curves, 0.11108 to spurious curves, and 0.04199 to imperfect matched geometry. These observations motivated tests on both curve recovery and false detections. [Error analysis](experiments.md#where-the-score-is-lost)

## Kaggle entry and estimates

The private depth-local notebook uses the public ResNet34 pixel-embedding checkpoint, a 6,400-row graph, a parallel-track merge guard, and a section classifier operating on all graph candidates. The standalone worker reproduced three stored full-well comparisons to 1e-8 before launch. The publication and scoring records are separate from the validation table below. [Private inference run](https://www.kaggle.com/code/moranzavdi/rogii-depth-local-curves) · [Scored submissions](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/submissions)

**Kaggle scored entry 59218588 at 0.7369 public Curve-PQ**, a change of +0.0551 against entry two.

Before submission, adding the paired gain from 16 new wells to 0.6818 gave 0.7139. One well contributed 84% of that gain. An independent sensitivity analysis used the submitted decoder's curve counts to poststratify a previously evaluated 32-well sample to the mix of all 1,000 unlabeled test predictions. That method gave **0.6909**. Its sample-only interval for the mean gain was +0.00029 to +0.01915. The same weighting estimated the already scored decoder at 0.68851, versus its actual 0.6818. Neither calculation captures the full uncertainty in public or private scoring. [Prospective 16-well audit](decoder-research-report.md)

| Curves predicted by entry two | Test wells | Historical validation wells | Slab change vs entry two |
| --- | ---: | ---: | ---: |
| 1–4 | 254 | 9 | -0.00008 |
| 5–12 | 264 | 7 | -0.00785 |
| 13–38 | 237 | 11 | +0.02560 |
| 39 or more | 245 | 5 | +0.02085 |

## Paired experiments

Each row compares methods on the same wells. Intervals resample whole wells. A crop or strip row measures performance inside annotation-centered regions. Full-well rows run the competition scorer over complete scans. The experiments reuse historical cohorts, so their apparent gains are correlated. Only a reserved prospective cohort tests a frozen new candidate on previously unused wells.

| Experiment | Evaluation units | Control PQ | Candidate PQ | Change | 95% paired interval | Interpretation |
| --- | --- | ---: | ---: | ---: | --- | --- |
| Fragment edge ranking and rejection | 24 | 0.70291 | 0.70270 | -0.00021 | -0.00578 to +0.00636 | Stopped after development |
| Shorter graph context, development | 16 | 0.77120 | 0.77222 | +0.00102 | -0.00335 to +0.00707 | Advanced to confirmation |
| Shorter graph context, confirmation | 16 | 0.61662 | 0.61665 | +0.00002 | -0.00239 to +0.00272 | Keep 6,400 rows |
| Detector adaptation, screen | 16 | 0.72786 | 0.73855 | +0.01069 | -0.00709 to +0.02644 | Advanced to confirmation |
| Detector adaptation, confirmation | 16 | 0.63932 | 0.59807 | -0.04126 | -0.09725 to +0.00072 | Independent half of the historical 32-well cohort |
| Query masks on 256-pixel crops | 16 wells, 64 crops | 0.76777 | 0.79000 | +0.02222 | -0.02778 to +0.07439 | Crop diagnostic |
| Query mask disagreement veto | 16 | 0.65429 | 0.65326 | -0.00103 | -0.00205 to -0.00011 | Reject |
| Standalone query masks, full-well screen | 8 | 0.57505 | 0.59717 | +0.02212 | -0.04400 to +0.08991 | Advanced to confirmation |
| Standalone query masks, confirmation | 8 | 0.73353 | 0.71390 | -0.01963 | -0.04613 to +0.01219 | Separate wells from the screen |
| Nonlinear depth pruning, development | 21 | 0.76797 | 0.77192 | +0.00395 | +0.00107 to +0.00728 | Selected a cutoff of 0.35 |
| Nonlinear depth pruning, confirmation | 32 | 0.69391 | 0.69693 | +0.00302 | -0.00077 to +0.00688 | Compared with the frozen submission candidate |
| Direct row coordinates on long strips | 16 wells, 64 strips | 0.80506 | 0.39084 | -0.41421 | -0.55878 to -0.26723 | Compare with slab predictions clipped to the same regions |
| Full-window fragment grouping, screen | 12 | 0.73961 | 0.74169 | +0.00209 | -0.03395 to +0.04115 | Whole-well comparison |
| Full-window fragment grouping, confirmation | 20 | 0.66649 | 0.66300 | -0.00349 | -0.02422 to +0.01604 | Separate wells from the screen |
| Two-model window selection | 24 | 0.77253 | 0.78455 | +0.01203 | -0.01015 to +0.03375 | Compared with the fixed slab decoder |
| Frozen candidate, prospective audit | 40 | 0.73839 | 0.74200 | +0.00362 | +0.00083 to +0.00643 | Primary new-well comparison |
| Optical scale 0.75, screen | 12 | 0.72621 | 0.70038 | -0.02584 | -0.07105 to +0.00494 | Same weights and graph at a different image scale |
| 440-well foreground model, screen | 12 | 0.69780 | 0.68827 | -0.00952 | -0.02591 to +0.00565 | Fixed checkpoint embeddings with a trained foreground correction |
| Learned curve-level additions | 24 | 0.77253 | 0.77802 | +0.00550 | +0.00057 to +0.01156 | Add complementary segments from the second tracer |
| 440-well direct instance tracer, screen | 12 | 0.73285 | 0.75516 | +0.02231 | -0.01035 to +0.05813 | Whole-scan comparison with nonlinear pruning |
| 440-well direct instance tracer, confirmation | 20 | 0.67538 | 0.68588 | +0.01050 | -0.01860 to +0.03870 | Held separately from the screen |
| 440-well direct instance tracer, prospective audit | 32 | 0.70364 | 0.72178 | +0.01814 | -0.01353 to +0.05003 | Previously unused wells against nonlinear pruning |
| Frozen broad instance tracer, final replication | 40 | 0.74650 | 0.72333 | -0.02317 | -0.05815 to +0.00881 | Separate replication after a positive but imprecise 32-well audit |
| Image-style model selection | 72 | 0.72745 | 0.73561 | +0.00816 | -0.00906 to +0.02508 | Exploratory; the independent 40-well component lost 0.00187 |
| Centerline voting, screen | 12 | 0.69890 | 0.70611 | +0.00721 | -0.00009 to +0.01511 | New centerline proposals and the frozen fourth-entry decoder |
| Centerline voting, confirmation | 20 | 0.69575 | 0.70665 | +0.01090 | -0.00055 to +0.02499 | Separate whole-well comparison |
| Centerline voting, independent cross-batch check | 44 | 0.72989 | 0.74476 | +0.01487 | +0.00732 to +0.02286 | Four previously unused wells from each of eleven batches |
| Vote-context background suppression, screen | 12 | 0.76372 | 0.76486 | +0.00115 | +0.00004 to +0.00262 | Compared directly with additive voting |
| Vote-context background suppression, confirmation | 20 | 0.67209 | 0.66942 | -0.00267 | -0.01556 to +0.00642 | Separate full wells |
| 2,200-well joint context and identity model, screen | 12 | 0.77710 | 0.77716 | +0.00007 | -0.00827 to +0.00861 | Compared with the 440-well voting model |
| 2,200-well optical head alone, screen | 12 | 0.77710 | 0.77742 | +0.00032 | -0.00787 to +0.00777 | Original embeddings retained |

## Transfer across training batches

The slab candidate scored 0.73846 against 0.70413 on 15 full wells, three each from batches 2, 4, 6, 8 and 10. The paired gain was +0.03434, with a five-batch stratified interval of -0.00258 to +0.08683. Reconstruction of the upstream notebook's seeded sampling identified 7/15 in its 2,200-well training sample. These wells test sensitivity to batch composition and cannot serve as an independent generalization estimate.

- b02 changed by +0.00489.

- b04 changed by +0.10973.

- b06 changed by +0.01004.

- b08 changed by +0.03332.

- b10 changed by +0.01370.

## What the new models test

- **Fragment affinity.** A regularized classifier used native embedding distances, endpoint geometry, widths and overlap, fitted on 112,047 labeled pairs from 24 wells. The selected policy recovered 0.038 more matches per window but added 0.067 more spurious curves.
- **Detector adaptation.** Forty wells across five earlier batches supplied 480 crops. The last two decoder blocks and output head learned from difficult foreground and background pixels, with an instance loss and distillation to the original checkpoint. The deployed experiment used halfway weight interpolation.
- **Instance masks.** A 12-query attention head learned separate masks from 1,056 crops on 88 wells across all 11 development batches. One integration vetoed high-confidence disagreements in the original graph. It rejected 1,190 of 3,140,793 candidate edges and recovered no additional matches. Another stitched independent masks between neighboring image tiles and was scored as a standalone tracer.
- **Nonlinear pruning.** A seven-leaf histogram boosting model blended equally with the existing logistic probabilities. Training used 4,162 labeled window candidates from 24 wells, with equal weight per well. A portable tree export reproduced the training-library probabilities on 4,290 rows including missing-value probes.
- **Row coordinates.** An annotation-only diagnostic on 32 wells collapsed each true curve to one lateral position per depth bin. Four-row bins scored 0.94759, eight-row bins 0.86362 and sixteen-row bins 0.61010. This measures information lost by the representation before any prediction error. The learned row model used 1,024-row strips and predicted lateral location and visibility from RGB-derived features.
- **Nonlocal fragment grouping.** Short pieces of detector ink served as tokens. A supervised query estimated which pieces across a full 1,600-row window belong to the same observed seed. Different queries produced trace proposals that were deduplicated and joined across adjacent windows.
- **Broader detector training.** A fixed sample of 40 wells from each of 11 batches supplies 5,280 crops, including 1,760 sampled uniformly in annotated rectangles. A separate convolutional head uses color and two decoder scales to correct foreground log odds by at most two, while preserving pretrained embeddings. The comparison uses complete wells and a fixed 12/20 split.
- **Model combination.** A separate selector learns the local score difference from agreement, depth coverage, counts and image confidence of the two tracers. Its inference inputs use only model outputs and the scan.

## Reproduction and exposure

Local artifacts are under the project's ignored `runs/top-five-research/work/top5/` directory. Each study records its cohort, per-well scores and fitted weights or parameter file. Training scans stay under `data/`. The official test-status check is hourly. Score estimates, label-assisted geometry diagnostics and competition receipts are recorded separately. [Cohort ledger](validation-cohorts.json) · [Strategies](strategies.md) · [Dead ends](dead-ends.md)

## Prospective audit on 40 wells

The previously scored decoder averaged 0.68186, the depth-local decoder 0.73839, and nonlinear pruning 0.74200. The pruning change against the depth-local decoder was +0.00362 (22 wins, 9 losses). Dropping any one well gave gains from +0.00292 to +0.00428. Against the 0.6818 entry, the depth-local decoder changed by +0.05652 and the nonlinear blend by +0.06014. Applying those paired differences to the scored entry gives preliminary public estimates of 0.7383 and 0.7419.

## How much the proposal pool can recover

On 24 wells, a label-informed choice of whole decoder per scoring window attained 0.81080. Within each annotated window, using true labels to retain the best individual curves from the slab decoder attained 0.81025. Pooling both sets of candidates and making the same label-informed selection attained 0.86522. The added proposal headroom was +0.05497 (paired interval +0.03184 to +0.08072). This diagnostic uses the answers and cannot be submitted.

The nonlinear-pruning version passed its promotion criteria. Its notebook reproduced all three stored replay scores before launch. [Private nonlinear-pruning run](https://www.kaggle.com/code/moranzavdi/rogii-nonlinear-section-pruning)

## Prospective estimate adjusted for the test mix

Applying the 1,000 test scans' curve-count proportions to the 40-well comparison gave anchored estimates of 0.7471 for depth-local and 0.7510 for nonlinear pruning. The weighted old model differed from its known public score by -0.0212. The within-stratum bootstrap interval for the tree model's gain over the scored entry was +0.0296 to +0.1137. This adjusts only for the measured distribution of predicted curve counts.

## Forecast across both prospective cohorts

Pooling the disjoint 16- and 40-well prospective comparisons gives 0.7314 for depth-local, anchored to the prior public score. It improved 48 of 56 wells. Removing the single largest gain still leaves +0.0423 on the other 55. Adding the independently frozen pruning difference measured on the 40 gives **0.7350 for nonlinear pruning**, equivalent to rank 74 in the original snapshot. The stratified paired-bootstrap range is 0.7073 to 0.7673. It quantifies sampling within these cohorts and excludes test-distribution shift and movement on the leaderboard.

## Independent ensemble comparison

Two frozen policies qualified on the 24 historical wells. The second prospective audit reserved 32 other wells, distinct from the 40 used to evaluate nonlinear pruning. Both policies are compared with that stronger tree pipeline. The decision requires a gain of at least 0.003, a positive leave-one-out minimum and a positive lower bound on its 97.5% marginal interval, adjusted for the two comparisons.

A historical replay found a confidence-map variable overwritten between windows in the combined inference wrapper. The wrapper was corrected before any of the 32 audit wells finished. Both policies then reproduced all three historical replay controls to 1e-8. The two fitted models and candidate-selection rule were frozen throughout.

- Fusion averaged 0.74930 versus 0.74688. The paired change was +0.00242 with adjusted interval -0.00535 to +0.00922, 11 wins and 6 losses.

- Route averaged 0.75287 versus 0.74688. The paired change was +0.00599 with adjusted interval -0.01128 to +0.02338, 14 wins and 16 losses.

## Broad instance tracer replication

The first prospective audit gained +0.01814 on 32 wells and its interval crossed zero. That result motivated one more fixed-model replication on 40 independent wells, which gained -0.02317. Across both cohorts the gain versus nonlinear pruning was -0.00481 (-0.02875 to +0.01805, 35 wins, 35 losses). The pooled interval describes these samples and the decision to extend followed the first result. Thirty-five batch-12 wells remain unallocated.

## Fourth-entry score estimate across 144 distinct wells

The exact frozen tree pipeline was scored on four disjoint cohorts of 40, 32, 32 and 40 wells. Their unweighted per-well mean was **0.7358**, with a stratified well-bootstrap interval of 0.6975 to 0.7729 for the batch-12 mean. This provides an absolute-score cross-check on the 0.7350 anchored forecast. Neither interval models public/private test shifts.

## Submitted test outputs

Across all 1,000 official test IDs, the second, third and fourth archives contained 30,182, 26,604 and 26,687 predicted curves. Compared with the third entry, the fourth produced fewer curves on 240 scans, more on 291 and equal counts on 469. Equal counts can still contain different geometries. These are archive checks and do not use hidden labels.

## How much a better foreground detector could buy

On the same 12 wells, the fourth-entry pipeline averaged 0.69890. Adding every labeled stroke inside the annotated zones while keeping the original detections gave 0.74919. Replacing the detected foreground in those zones entirely with rasterized true strokes gave 0.84503. Both interventions withheld curve identities from the decoder and retained its original image embeddings. These are label-assisted diagnostics of this decoder and rasterization.

The image-only centerline model used a convolutional head on color and frozen image features. Pixels within 12 native pixels of an annotated line learned an offset toward it. The model deposited weighted votes at the predicted positions and supplied additional foreground support before curve joining. Training used 5,280 crops from 440 wells across eleven batches. This local experiment adapts the idea of neighboring pixels supplying evidence for a skeleton. [Wang et al., DeepFlux, CVPR 2019](https://openaccess.thecvf.com/content_CVPR_2019/papers/Wang_DeepFlux_for_Skeletons_in_the_Wild_CVPR_2019_paper.pdf)

Across 44 previously unavailable scans outside batch 12 and outside the reconstructed upstream training sample, the packaged voting decoder changed PQ by +0.01487. It improved the average in 11 of 11 batches. The stratified 95% interval was +0.00732 to +0.02286. The predeclared rule required a gain of at least 0.003 and six positive batches for a leaderboard trial.

## Scaling the training set and learning curve identity

A joint head trained on 17,600 windows of 384 × 384 pixels sampled from 2,200 wells across eleven batches. It predicted centerline evidence, local offsets and bounded corrections to the six pretrained curve-identity features. The detector backbone stayed fixed. Training excluded the 44 transfer wells. After 4,000 optimizer steps, the whole-well change against the smaller voting model was +0.00007 on 12 wells, with interval -0.00827 to +0.00861. This missed the prespecified +0.003 threshold. The optical-only ablation holds the original identity features fixed.

## Submission decision and prospective score estimate

On the 40 previously unused wells, the third-entry pipeline changed Curve-PQ by +0.05652 against the second entry. The tree blend changed it by +0.00362 versus the third pipeline and by +0.06014 versus the second. The paired interval versus the third pipeline was +0.00083 to +0.00643. It improved 22 wells and regressed on 9.

Using the new public score of 0.7369 as the anchor, the paired 40-well estimate for nonlinear pruning is 0.7405. Its accuracy depends on how well batch 12 represents the public test subset.

Kaggle scored the nonlinear pruning entry 59219448 at **0.7404**, a change of +0.0035 versus the depth-local entry.

The follow-up leaderboard export placed Moran Zavdi at **75 of 212** with 0.7404. Fifth scored 0.8920. The export file was `rogii-2-wellbore-curve-tracing-publicleaderboard-2026-12-01T19:55:26.csv`.

## Final official scores

| Model | Submission ID | Public Curve-PQ | Gain over 0.6818 |
| --- | ---: | ---: | ---: |
| Depth-local | 59218588 | 0.7369 | +0.0551 |
| Nonlinear pruning | 59219448 | 0.7404 | +0.0586 |

The final snapshot ranked the team **75 of 212** with 0.7404. Fifth scored 0.8920, a gap of 0.1516.

## Centerline voting follow-up

Kaggle scored centerline voting at 0.7521 (submission 59235683). At that snapshot the team's best was 0.7521, rank 76 of 223. Fifth scored 0.8922. Entry 59253722 later raised the best to 0.7535. The paired change on independent wells was +0.01487, with a stratified interval of +0.00732 to +0.02286.
