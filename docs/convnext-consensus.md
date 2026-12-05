# Why donor traces failed and how consensus changed recovery

Kaggle submission **59390142** is the frozen control at public Curve-PQ **0.7783**. Its exact deployed policy replays at 0.78084 on calib_60. The paired experiment uses 60 wells and 2,175 scored windows. [Kaggle submissions](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/submissions)

## Why the 66 traces failed

The 66 failed window predictions came from 16 distinct donor identities in 9 wells. The two most frequent identities caused 37 failures. Consecutive windows often repeated the same wrong path.

The replay uses the official annotation rectangles, resampling and four-pixel tolerance. Precision is the fraction of the proposed points near the truth. Recall is the fraction of the truth near the proposal. A match requires their harmonic mean to reach 0.50.

| Outcome | Windows | Definition |
|---|---:|---|
| Wrong location | 66 | Precision below one third against every annotated curve. Even full recall could not reach the match threshold. |
| Short fragment | 0 | One pair had at least 67% precision and recall below one third. The donor followed part of a real curve. |
| Mixed coverage or geometry | 0 | Both overlap and coverage limited the match. |
| Core boundary | 0 | Restoring the original donor geometry before the core clip recovered a match. |

The median best-pair F was 0.003. The median of each window’s median distance to any annotated trace was 26.2 pixels. Median image-ridge support was 83%, measured on the proposed in-zone centerline. [All 66 cases](../runs/convnext-consensus/diagnosis.json)

The representative cab8026a fragment follows the dashed orange line alongside the annotated green trace. Its median distance from an annotation is 27.5 px. The representative 9bf40035 fragment follows an adjacent red line with median distance 14.0 px. Strong image contrast supported both paths.

- [dominant 9bf40035 43200](../runs/convnext-consensus/images/dominant-9bf40035-43200.png)
- [dominant cab8026a 27200](../runs/convnext-consensus/images/dominant-cab8026a-27200.png)
- [wrong_location 3b5e6289 0](../runs/convnext-consensus/images/wrong_location-3b5e6289-0.png)

## Two-model consensus

The candidate generator pairs legacy and Curve2Former curves one-to-one within each 1,600-row core. Mutual geometric agreement, comparable depth coverage, and local contrast constrain selection. It can take either decoder’s geometry. The scorer retains all original 0.7783 predictions and evaluates additional fragments under their legacy identities. The rule excludes donors already selected by the baseline and rejects excessive overlap with existing traces.

Consensus found no pair for **65** of the 66 failed windows. It found a pair for 1. In 0 of those windows, the Curve2Former geometry reached the official match threshold.

The cross-fitted comparison retrains the baseline recovery ranker inside each outer training partition. It uses the Curve2Former threshold chosen with the matching outer fold excluded. Fixed recipes and a fold-tuned feature rule are paired against both references. The learned filter uses a second cross-validation loop for its acceptance cutoff.

The submission gate requires a gain of at least 0.002, the low end of the paired 95% interval above zero, improvements on at least five wells, fewer missed traces, and zero windows with increased false traces in both comparisons. The paired bootstrap resamples wells within batches 20,000 times. The 60 wells have been used in earlier development. The sealed cohorts remained closed.

| Recipe | Reference | Δ Curve-PQ | 95% interval | Δ missed/window | Δ false/window | Windows with more false traces | Improved / declined wells | Added windows | Gate |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| permissive | Exact 0.7783 policy | +0.00118 | [+0.00015, +0.00258] | -0.01245 | +0.00217 | 9 | 8 / 1 | 59 | Fail |
| permissive | Cross-fitted recovery | +0.00126 | [+0.00023, +0.00265] | -0.01309 | +0.00198 | 8 | 9 / 1 | 58 | Fail |
| strict | Exact 0.7783 policy | +0.00107 | [+0.00004, +0.00244] | -0.00936 | +0.00018 | 1 | 4 / 1 | 37 | Fail |
| strict | Cross-fitted recovery | +0.00107 | [+0.00004, +0.00244] | -0.00936 | +0.00018 | 1 | 4 / 1 | 37 | Fail |
| repeat | Exact 0.7783 policy | +0.00107 | [+0.00004, +0.00244] | -0.00936 | +0.00018 | 1 | 4 / 1 | 37 | Fail |
| repeat | Cross-fitted recovery | +0.00107 | [+0.00004, +0.00244] | -0.00936 | +0.00018 | 1 | 4 / 1 | 37 | Fail |
| calibrated | Exact 0.7783 policy | +0.00084 | [-0.00006, +0.00216] | -0.00915 | +0.00283 | 13 | 5 / 2 | 49 | Fail |
| calibrated | Cross-fitted recovery | +0.00085 | [-0.00005, +0.00217] | -0.00915 | +0.00264 | 12 | 5 / 2 | 48 | Fail |
| learned | Exact 0.7783 policy | +0.00007 | [+0.00000, +0.00015] | -0.00095 | +0.00000 | 0 | 3 / 0 | 3 | Fail |
| learned | Cross-fitted recovery | +0.00007 | [+0.00000, +0.00015] | -0.00095 | +0.00000 | 0 | 3 / 0 | 3 | Fail |

An annotation-informed selection of one beneficial consensus fragment per window had +0.01399 mean headroom across 431 windows. This measures the candidate pool’s coverage with hindsight.

**No candidate passed the paired gate. No new Kaggle entry was made.**

Runpod reported **EXITED** on the RTX PRO 4500 Blackwell. The estimated replay rental was $0.302.

[Paired per-well data](../runs/convnext-consensus/validation.json) · [Promotion protocol](../runs/convnext-consensus/protocol.json)
