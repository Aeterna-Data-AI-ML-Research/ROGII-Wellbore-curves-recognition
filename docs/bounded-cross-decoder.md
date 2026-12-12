# Bounded cross-decoder patches

The Mac CPU replay used the physical local predictions for Kaggle entry `59474961`. The official scorer covered 60 wells and 2,175 windows. The other 55 are the previously defined subset with the five audit wells excluded. All nine protected matches and the previously recovered curve stayed intact.

## Patch construction

Two agreeing anchors bracket each edit. The decoders must identify each other as their best geometric peer. Every edit stays inside one existing incumbent part and retains the curve ID, number of parts, depth extent and original vertices outside the edited span. The part splice copies or blends the donor geometry for monotone pieces. Vertex displacement uses a tapered fraction of the donor's lateral offset while keeping the incumbent's traversal order and allowing local depth reversals.

Each patch requires unchanged visibility under four rectangular probes and at least 0.93 geometric pair F against the incumbent. These checks use predicted paths. The paired replay checks scoring visibility and the original incumbent's assignment. Only one patch per incumbent per well and one per scoring window are allowed.

| Generator | Fit wells | Fit candidates | Safe positive candidates | Cutoff wells | Cutoff scenes with candidates | Frozen selector |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| part splice | 88 | 4 | 0 | 22 | 0 | Fixed geometric agreement |
| vertex displacement | 88 | 652 | 228 | 22 | 36 | ExtraTrees |

Both training splits contain only original backbone training wells. Any generator with fewer than five safe positive examples uses geometric agreement. The frozen rules were applied without using `calib_60` labels to choose any edits.

## Annotation-assisted candidate check

| Generator | Candidates on the 60 | Gain on the 60 | Improved windows | Improved wells | Gain on the other 55 |
| --- | ---: | ---: | ---: | ---: | ---: |
| part splice | 33 | +0.000000 | 2 | 2 | +0.000000 |
| vertex displacement | 6324 | +0.000050 | 437 | 53 | +0.000049 |

The annotation-assisted check prices the best safe patch per window independently. Safety there means retaining scoring visibility and existing annotation matches, including the incumbent's assignment, with zero additional false traces by count.

## Paired physical replay

The unmodified control scored 0.809113 on calib_60 and 0.806287 on the other 55.

| Generator | Policy | Cohort | Curve-PQ | Gain [95% CI] | Patches | Added false | Newly unmatched IDs | Visibility changes | Incumbent matches lost / initially matched |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| part splice | both | calib_60 | 0.809105 | -0.000008 [-0.000022, +0.000000] | 8 | 0 | — | 0 | 0/7 |
| part splice | both | other_55 | 0.806279 | -0.000008 [-0.000024, +0.000000] | 8 | 0 | — | 0 | 0/7 |
| vertex displacement | both | calib_60 | 0.809116 | +0.000003 [+0.000000, +0.000007] | 34 | 0 | 1 | 0 | 0/33 |
| vertex displacement | both | other_55 | 0.806290 | +0.000002 [-0.000000, +0.000006] | 24 | 0 | 1 | 0 | 0/23 |

The confidence intervals use 20,000 batch-stratified well resamples. Added false is the sum of all increases in unmatched counts by scoring window. The vertex replay also measured newly unmatched curve IDs and compared the exact visible ID set. The part splice measured visible count.

## Submission decision

No frozen patch policy cleared the +0.005 gain and zero-added-false-trace gate with visibility and incumbent matches preserved. No Kaggle submission was made.

Per-well scores and frozen policy artifacts are in `runs/bounded-cross-decoder/`.
