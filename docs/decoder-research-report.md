# Wellbore curve tracing research report

## Decision

The submitted ranked embedding decoder earned **0.6818 public Curve-PQ**. On 16 newly sampled full wells, the depth-local candidate scored **0.83093**, compared with **0.79879** for the submitted decoder. The mean paired change was **+0.03214** (95% bootstrap interval **+0.00080 to +0.08828**). It improved 14 wells, lost 2, and tied 0 at a tolerance of 1e-8.

## Estimated public score

Adding this fresh paired change to the measured public baseline gives **0.7139**. Under the assumption that the batch-12 mean gain transfers exactly, the endpoints implied by local sampling uncertainty are **0.6826 to 0.7701**. Different scan distributions, public test sampling and device differences introduce additional uncertainty. This range describes uncertainty in a local mean and cannot serve as a calibrated leaderboard prediction interval. When this audit was written, only the two earlier project entries had measured public scores. Kaggle later scored this candidate at 0.7369, 0.0230 above the estimate. [Kaggle submission history](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/submissions)

For context, entry two improved over entry one by 0.2364 in public scoring, versus 0.26442 on the historical 32-well cohort and 0.27764 on the 24-well cohort. Applying those historical transfer ratios to this candidate gives 0.7105 and 0.7092, respectively. These are sensitivity checks from one earlier model change.

## Prospective validation

We drew 16 IDs without replacement (Python random seed 2026120161) from the 195 batch-12 wells outside the project's exposure ledger. We recorded the IDs and primary comparison before fetching the scans. The two methods shared a single local Metal inference pass per well and the same fixed pixel-embedding weights. The control used the submitted whole-scan graph with 300-row links and ranked pruning. The candidate decoded overlapping 6,400-row sections, used the parallel-track merge guard, stitched across section boundaries and evaluated the learned window classifier on all graph candidates at the frozen cutoff of 0.35. Labels entered only through the official whole-well scorer. Each well had equal weight. We resampled whole paired wells 50,000 times (seed 9173). Both decoders used identical evaluation zones. Component-level attribution would require a separate ablation.

| Metric | Submitted pipeline locally | Candidate locally | Paired change |
| --- | ---: | ---: | ---: |
| Curve-PQ | 0.79879 | 0.83093 | +0.03214 |
| Matches per scoring window | 1.94526 | 1.96463 | +0.01937 |
| Missed curves per window | 0.83707 | 0.81771 | -0.01937 |
| Spurious curves per window | 0.40522 | 0.30052 | -0.10471 |

The median well change was +0.00182. A two-sided exact sign test on the 16 non-tied paired results gives p = 0.004. Leaving out one well at a time moved the mean change between +0.00550 and +0.03544. The largest gain occurred on fc2f2e67 (+0.43172). Omitting that well gives an anchored estimate of 0.6873. The earlier, retrospectively examined 32 wells gave +0.01032 (95% interval −0.00053 to +0.02441). The public estimate above uses only the new sample.

## Can scan metadata decide when to prune?

We also evaluated a cheaper alternative using 77 previously scored wells. A ridge regression predicted the benefit of section pruning over the same merge-guard decoder without section pruning. Its three inputs were log width, log height, and log TIFF bytes per pixel. Each feature was standardized using the fit wells; the ridge penalty equaled the fitting sample size. The rule used pruning when predicted benefit was positive. The classifier never saw target labels for a well it was asked to route.

| Fit and evaluation | Wells routed to pruning | Gain over always pruning | Maximum extra gain with perfect hindsight |
| --- | ---: | ---: | ---: |
| Earlier 21 → audit 24 | 24/24 | 0.00000 | 0.00124 |
| Audit 24 → earlier 21 | 21/21 | 0.00000 | 0.00000 |
| Combined 45 → historical replay 32 | 32/32 | 0.00000 | 0.00570 |

Drop this routing rule. Even knowing both outcomes on every replay well would have yielded at most +0.00570 from the binary choice on that cohort. This result leaves open finer decisions about specific trace fragments.

## Research decision

Advance this frozen candidate to a scored comparison. Kaggle scored it as entry 59218588 at **0.7369** public Curve-PQ, +0.0551 over entry two. The 16 audit IDs are now exposed. This audit left 179 unused wells in the original pool. After the later December audits, 35 remain. [Cohort ledger](validation-cohorts.json)

## Per-well Curve-PQ

| Well | Control | Candidate | Change |
| --- | ---: | ---: | ---: |
| f43ed200 | 0.99805 | 0.99806 | +0.00001 |
| fc2f2e67 | 0.53766 | 0.96938 | +0.43172 |
| fc6bd4b4 | 0.49462 | 0.50914 | +0.01452 |
| f8706b95 | 0.99994 | 0.99995 | +0.00001 |
| fe4cb2fe | 0.83183 | 0.83445 | +0.00262 |
| f324f7bd | 0.99947 | 0.99947 | +0.00000 |
| fedd9acf | 0.99890 | 0.99895 | +0.00004 |
| f03a9c39 | 0.39136 | 0.39875 | +0.00738 |
| ff207787 | 0.99941 | 0.99941 | +0.00000 |
| feeeb13b | 0.87344 | 0.85607 | -0.01737 |
| fc6b883e | 0.71435 | 0.72497 | +0.01063 |
| fcd94718 | 0.84342 | 0.84235 | -0.00107 |
| f8fe6771 | 0.80777 | 0.80878 | +0.00101 |
| f923a14c | 0.97368 | 0.98153 | +0.00785 |
| fd17dc3a | 0.64168 | 0.69232 | +0.05064 |
| ff2f2f74 | 0.67509 | 0.68131 | +0.00622 |
