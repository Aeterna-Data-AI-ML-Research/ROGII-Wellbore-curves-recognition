# Decoder selection and curve verification on crowded well logs

*Follow-up, 7 December 2026: a reduced version of this router was rebuilt for the test set, submitted as 59474961 (0.7978) and 59476717 (0.7963), then replayed end to end on Metal Curve2Former calibration polylines. See [router-test-assembly.md](router-test-assembly.md).*

**6 December 2026.** On the Mac, a model that estimated the number of curves in a scan window and selected a decoder increased the 60-well replay from **0.780837 to 0.807192**. The paired gain was **+0.02635** (95% well-bootstrap interval **+0.00284 to +0.05141**). It recovered **2,215 net window matches** but increased the false-trace count in **366 of 2,175 windows**. The submission gate failed. Kaggle entry **59390142**, public **0.7783**, remains the baseline. [Scored baseline](convnext-edit-study.md)

## What changed

The router chooses between the deployed ConvNeXt v2 recovery model, the earlier embedding graph and Curve2Former for each 1,600-row window. A separate model learned crowding from 2,400 native-resolution training crops, two each from 1,200 training wells. It estimates the annotated curve count from the scan's printed layout and ink. On calibration its Spearman correlation with the true count was 0.842 across windows and 0.741 across well means. Mean absolute error was 1.75 curves per window, weighted equally by well.

The router sees image features, depth and the geometry of raw decoder outputs. It never receives the annotation zone, count of predictions inside that zone, annotation count or score. Separate models were fitted with whole wells held out. The primary comparison used five folds, and a second run held out one entire batch at a time. The target for training the window router used bare ConvNeXt and the two fixed alternatives. The evaluation used the stronger deployed recovery policy and repeated the comparison with its donor classifier fitted outside the target well's fold.

## Paired results

| Change | Δ Curve-PQ against deployed replay | 95% paired interval | Improved / declined wells | Windows with more false traces |
| --- | ---: | ---: | ---: | ---: |
| Switch an entire large, crowded well to Curve2Former using a fixed rule | +0.00921 | −0.01565 to +0.03311 | 6 / 2 | 303 |
| Learn which decoder to use for a whole well | +0.01897 | −0.00105 to +0.04016 | 8 / 3 | 370 |
| Switch all identities in selected lateral bands to the earlier graph | −0.00110 | −0.00331 to 0 | 0 / 1 | 21 |
| Choose a decoder per window from image and trace features | +0.02255 | +0.00104 to +0.04490 | 13 / 8 | 353 |
| Add the training-derived crowding estimate | **+0.02635** | **+0.00284 to +0.05141** | **14 / 8** | **366** |
| Same crowding model, hold out one batch at a time | +0.02981 | +0.00776 to +0.05452 | 15 / 7 | 366 |

The crowding-aware policy gained **+0.02733** against the fold-held-out recovery reference (95% interval +0.00345 to +0.05297), with 365 false-trace increases. Against the deployed reference it reduced missed curves by 0.609 per window and added 0.210 false traces per window, weighted equally by well. A conservative policy that abstained when it predicted appreciable false-trace risk gained −0.00071 and still produced two false-trace increases.

These are replays of official per-window scores. The mixed-window results use the scores for each selected decoder before assembling and rescoring a mixed full-well submission. The baseline replay reproduced the archived four-component result. Curve2Former used its original 0.50/0.50 thresholds and reproduced its archived default score. Calibration wells have prior project exposure and the base ConvNeXt section filter was historically fitted on these wells. The 95% intervals are pointwise, using 20,000 resamples of wells within batches.

## Where the gain comes from

| Decoder chosen | Windows | Net window matches gained | Net extra false traces | Windows with more false traces |
| --- | ---: | ---: | ---: | ---: |
| Keep deployed model | 1,372 | 0 | 0 | 0 |
| Earlier graph | 244 | +1 | −12 | 4 |
| Curve2Former | 559 | **+2,214** | **+751** | **362** |

Five crowded wells previously identified through the control's failures account for **89.9% of the total well-weighted gain**. Their mean improvement was +0.28417. On the other 55 wells the mean was +0.00292. Removing only the single largest winner leaves a +0.01942 mean gain. This concentration limits any estimate of the payoff on the public or private test set. [Original crowded-well evidence](phase4a1-submission-report.md)

## How much can existing predictions supply?

The following diagnostics select outputs using annotations. Each row measures a different candidate pool on the same calibration baseline. The gains cannot be added.

| Selection using annotations | Retrospective Δ Curve-PQ | Windows with more false traces |
| --- | ---: | ---: |
| Choose the best full decoder per well, requiring zero false increases in every window | +0.00574 | 0 |
| Choose the best full decoder per window under the same constraint | +0.03854 | 0 |
| Keep an optimal subset of the incumbent identities per window | +0.02329 | 0 |
| Keep an optimal subset of all ConvNeXt and legacy-graph identities per window | +0.05402 | 0 |
| Also allow Curve2Former with all its unmatched predictions removed, then choose the best eligible decoder per window | +0.06835 | 0 |

For the graph-subset diagnostics, the official Curve-PQ denominator simplifies to half the sum of the predicted and true curve counts. This permits optimizing the number of retained identities jointly with their one-to-one assignment. The implementation rechecks each selection with the official matcher and was checked against exhaustive subset enumeration on 60 small synthetic matrices. The last row is a separate decoder-choice experiment using baseline, legacy graph and label-cleaned Curve2Former predictions. Its score is an attainable window-level diagnostic under that hypothetical cleanup.

The joint per-identity classifier used 15,694 scoreable curve-window examples, raw trace features and image context. Its 0.50 decision cutoff lost 0.06360 Curve-PQ and increased false traces in 114 windows. Guarding both additions and deletions produced a tie. The learned classifier failed to reproduce the diagnostic selection.

## Can individual Curve2Former traces be verified?

A second experiment scored actual Mac-decoded integer polylines from 438 cached windows and trained a per-trace verifier on the other well folds. It used path color, contrast with neighboring pixels, geometry, peer overlap and estimated crowding. Of these windows, the density router selected Curve2Former in 124 windows on ten wells. The pilot switches only those 124 windows and uses the incumbent everywhere else. Its Mac cache uses 0.45/0.55 query thresholds. Compare each filter with the unfiltered row in this table.

| Minimum verifier probability | Previously matched queries retained | Previously unmatched queries retained | Windows with more false traces than incumbent | Δ Curve-PQ across all 60 wells |
| --- | ---: | ---: | ---: | ---: |
| All queries | 1,021 | 282 | 82 | +0.00449 |
| 0.35 | 1,010 | 242 | 78 | +0.00453 |
| 0.55 | 1,001 | 177 | 69 | +0.00487 |
| 0.75 | 896 | 59 | 33 | +0.00464 |

The held-out verifier had average precision 0.933 over 3,385 scored query fragments, with 57.2% positive examples. Even the strictest cutoff left 33 false-trace increases. The 438 cached windows were previously selected for a crossing and consensus study. Applying its measured rejection rate to all 559 routed windows would assume the remainder have the same distribution. [Source of the replay geometry](convnext-exact-crossings.md)

## Research decision

Keep 59390142 as the submitted baseline. The next high-impact experiment is to train Curve2Former's per-query match-confidence head on actual model proposals from the training wells. Give it local image features sampled along the query, the appearance of parallel competitors and the model's presence and visibility logits. Use hard negatives from duplicate and wrong-lane queries in densely predicted cores. The experiment should measure accepted matches and excess false traces at equal recall, with separate results outside the five historical crowded wells. CLRNet provides a precedent for sampling image features along predicted lanes at multiple scales. Its reported benchmarks cover road lanes. Its well-log performance would need to be measured here. [CLRNet, CVPR 2022](https://openaccess.thecvf.com/content/CVPR2022/html/Zheng_CLRNet_Cross_Layer_Refinement_Network_for_Lane_Detection_CVPR_2022_paper.html)

## Evidence and reproduction

All computation ran on the Mac CPU with one numerical-library thread per process. Training images came from the original backbone training partition. Evaluation read only the 60 calibration wells. The split and calibration partition were checked against the pinned SHA-256 digests. No test predictions or Kaggle submissions were generated.

The local directory `runs/decoder-routing/` contains the protocols, source, per-well outcomes and cached decisions. From that directory, run the scripts in this order using the project Python 3.11 environment.

| Scripts | Outputs |
| --- | --- |
| `prepare.py`, `experiment.py` | Scan features, whole-well and band comparisons in `results.json`, decoder window scores in `window_scores.npz`. |
| `window_features.py`, `window_test.py` | Training-derived crowding estimates, assignments and both cross-validation schemes in `window-results.json`. |
| `diagnosis.py`, `set_test.py` | Per-expert effects and concentration in `diagnosis.json`, joint-assignment ceilings and classifier results in `set-results.json`. |
| `query_check.py` | Per-query retention and paired metrics on cached geometry in `query-check.json`. |
