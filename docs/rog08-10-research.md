# ROG08–ROG10 · Foreground, trajectory identity and native scan mode

These three sequential Mac CPU experiments compared independent frozen policies against Kaggle entry 59474961. Its public score is 0.7978. ROG05 and ROG07 remain the submitted benchmarks at 0.7987. The results below are local full-well measurements.

| ID | Cohort | Control | Candidate | Paired gain | 95% paired interval | Added false | New / lost annotation matches |
| --- | --- | ---: | ---: | ---: | --- | ---: | ---: |
| ROG08 | calib_60 | 0.809113 | 0.803828 | -0.005285 | [-0.009500, -0.001736] | 75 | 4 / 0 |
| ROG08 | other_55 | 0.806287 | 0.800521 | -0.005766 | [-0.010290, -0.001900] | 75 | 4 / 0 |
| ROG09 | calib_60 | 0.809113 | 0.809113 | +0.000000 | [+0.000000, +0.000000] | 0 | 0 / 0 |
| ROG09 | other_55 | 0.806287 | 0.806287 | +0.000000 | [+0.000000, +0.000000] | 0 | 0 / 0 |
| ROG10 | calib_60 | 0.809113 | 0.809113 | +0.000000 | [+0.000000, +0.000000] | 0 | 0 / 0 |
| ROG10 | other_55 | 0.806287 | 0.806287 | +0.000000 | [+0.000000, +0.000000] | 0 | 0 / 0 |

All 2,175 calibration windows were included in each whole-well mean. The other 55 exclude the five designated audit wells. Intervals use 5,000 paired well resamples within batch. Added false traces sum positive increases per scoring window. All nine protected matches and the earlier recovered curve at 803c8cd5, row 59,200, survived each replay. Physical edits were parsed with the official participant parser and changed wells were cross-checked against the official full-well scorer. Unchanged windows used score-verified control assignments.

## ROG08 · Recover missing foreground

On the control’s 15 lowest-scoring wells (462 windows), the control scored 0.485691. Supplying true missing foreground to the fixed branch extractor, with greedy label-assisted branch acceptance, scored 0.592618 (+0.106927). Assigning existing prediction points to their nearest true trajectory within four pixels, dropping farther points and allowing the original option, scored 0.677510 (+0.191819). This second intervention changes identity and removes off-track points. The diagnostics have different privileges and their gains cannot be added. These are residual-branch experiments around the physical router. They do not exactly reproduce a full ConvNeXt embedding graph rerun with a replaced input map.

Of 1,198 missed annotation instances in those wells, 238 (19.9%) had foreground coverage below 50% within four pixels of the annotated path at the frozen 112/255 threshold. The rest already had at least half of their path covered. This explains why detecting extra ink alone has limited specificity.

| Source mode on weakest wells | Wells | Baseline | Missing foreground oracle | Regrouping oracle |
| --- | ---: | ---: | ---: | ---: |
| 1 | 1 | 0.688136 | 0.776819 | 0.789731 |
| L | 1 | 0.478998 | 0.544556 | 0.487515 |
| P | 1 | 0.645020 | 0.672543 | 0.817514 |
| RGB | 12 | 0.456101 | 0.574613 | 0.672324 |

The failure modes separate by well. On 63fae5bf the baseline was 0.0000 and supplying missing foreground reached 0.7703. On 1eb7cc1b the same foreground intervention left the baseline at 0.3912, while point regrouping with labels reached 0.9024. These are diagnostics on wells selected by prior error. Neither value estimates a blind submission.

The small residual head trained on 550,565 sampled pixels from 88 original training wells. Another 22 training wells supplied 140,460 cutoff pixels. Inputs included local optical contrast, chroma, directional and row/column evidence. Training included hard ink negatives, foreground BCE, offsets and a centerline recall ablation. At the held-out pixel false-positive rate of 1.50%, centerline recall was 40.30% without the extra loss and 40.74% with it. The frozen residual decoder reused production run-branch extraction with the incumbent fixed. It searched optical nominations plus five evenly spaced cores per well.

The label-free policy admitted 139 paths across 417 scheduled cores. The calibration table measures whether those additions improved assignment. A favorable pixel operating point on sampled negatives is insufficient evidence for a favorable path operating point.

## ROG09 · Joint trajectory selection

Two-sided trajectory proposals used endpoint separation, tangent extrapolation, depth span, rival endpoints and reciprocal four-pixel agreement. A learned continuation classifier, a safe-edit classifier and a signed Curve-PQ regressor scored each option. A joint solver chose up to two nonconflicting complete paths per paired depth window. The incumbent could win at zero gain. The candidate could add a trace or replace an incumbent wholly contained in the pair. Every accepted replacement preserved the geometry of curves crossing the pair boundary.

The training split contained 323 eligible options and 140 held-out options mined from original training wells. There were 73 same-identity examples and 90 safe positive gains in the fit set. Training used native, legacy and Curve2Former geometry within the available halo. Calibration used native and Curve2Former whole-well geometry. The threshold required at least three held-out admissions with positive aggregate gain, zero added false traces and zero lost annotations. A threshold of 2 denotes abstention if no option qualified.

The frozen cutoff was 2.000000. The solver considered 1,266 options on calib_60, with 0 passing the cutoff. It added 0 paths and replaced 0 incumbent curves. The oracle on existing point geometry above is more permissive than this limited two-core decoder.

To separate model ranking from abstention, a diagnostic replay used the cutoff with the highest total signed gain on the held-out training trajectories. At 0.000500 it admitted 45 held-out options with 15 positive gains and 18 added false traces. On complete calibration wells this joint decoder scored 0.806200 (-0.002913, 91 added false). The other 55 scored 0.803106 (-0.003182, 90 added false). The registered ROG09 candidate kept its original safety cutoff. [Frozen diagnostic replay](../runs/rog09/utility-ablation/results.json)

## ROG10 · Palette and bilevel scans

Palette conversion was checked pixel-for-pixel against each stored color lookup table. Bilevel conversion was checked against the underlying bit array. Samples came from the top, middle and bottom of each native scan. The head used background polarity, local contrast, periodic-grid responses, palette color and bilevel indicators. Training augmentation used quantized color and thresholded scans, retaining native coordinates. The incumbent and residual branch decoder were fixed. Three replays cover identical native P and 1 windows.

| Native TIFF mode | Wells | Mean dark fraction | Mean chromatic fraction | Median periodic correlation |
| --- | ---: | ---: | ---: | ---: |
| P | 3 | 0.077 | 0.114 | 0.303 |
| 1 | 3 | 0.161 | 0.000 | 0.447 |
| L | 1 | 0.065 | 0.000 | 0.646 |

| Full-depth policy | Mode | Wells | Paired gain | Admitted paths | Added false |
| --- | --- | ---: | ---: | ---: | ---: |
| Original head | 1 | 3 | +0.000000 | 0 | 0 |
| Original head | P | 3 | +0.000000 | 0 | 0 |
| Mode-aware head | 1 | 3 | +0.000000 | 0 | 0 |
| Mode-aware head | P | 3 | +0.000000 | 0 | 0 |
| Mode-aware head with path guard | 1 | 3 | +0.000000 | 0 | 0 |
| Mode-aware head with path guard | P | 3 | +0.000000 | 0 | 0 |

Replaying the mode-aware head across all 129 eligible cores gave 377,040 positive residual mask pixels after centerline voting, grouped into 85,472 chains. The 140-row support check retained 1 of those chains before the final geometry checks. No complete candidate reached the guard. [Branch counts by well](../runs/rog10/branch-audit.json)

The adapted head used 1,073,806 fit pixels and 233,808 held-out pixels. At a 1.50% held-out sampled pixel false-positive rate, the centerline recall loss raised centerline recall from 34.92% to 40.25%. All native palette and bilevel audit patches had a white median background.

The training path guard saw 34 fit proposals (2 safe) and 7 cutoff proposals (0 safe). Of these, 0 fit and 0 cutoff proposals came from native palette or bilevel images. Synthetic examples supply the balance. Only one native palette and three native bilevel wells were available in the pixel-head fit split. The cutoff was 2.000000. A cutoff of 2 denotes training-set abstention if no threshold recovered two safe examples without adding a false trace. The small native validation cohorts limit generalization.

## Reproduction and promotion

Run the sequence from the project root with the local rogii Python environment. The immutable split and training/calibration disjointness were asserted. Fit, threshold and calibration wells were separate. The 55-well view overlaps calib_60 and cannot establish independent confirmation. A candidate needs at least +0.005 and zero added false traces for promotion. No leaderboard score is inferred from an oracle.

[Run sequence](../runs/rog08/sequence.sh) · [ROG08 freeze](../runs/rog08/freeze.json) · [ROG09 freeze](../runs/rog09/freeze.json) · [ROG10 pixel freeze](../runs/rog10/freeze.json) · [ROG10 path cutoff](../runs/rog10/guard-freeze.json) · [Candidate register](submission-candidates.md)

## Model and scorer fingerprints

| Artifact | SHA-256 |
| --- | --- |
| Immutable training split | `54faca5ec6ccbcd9f3f7188c21988596c764846445122dd805c4eefc696115d8` |
| Official metric | `c60d1762e5a47b9041f31507e13c16a0c30b7d47fa5b03d495b885ba7135bd1c` |
| ROG08 head | `6c233aa02bc91c72b5de7cdef9946ea862a406907a3b5ad430fc09450230f1af` |
| ROG09 trajectory models | `0b38d08bf663adb2f88142c6caede96fe13b48210d287217ab2369fed1a06422` |
| ROG10 head | `744b12a40b3f793474b1aa4ad6fcf81bba1fc8ffa7b0044ed3bd620a7e95ace8` |
| ROG10 path guard | `86eecd5394fe8a6c861273e226c3a86fb6db2b021c29cebb9367cd47d893f740` |
