# False ink and curve identity in scanned well logs

Kaggle scored entry **59253722** at **0.7535** on public Curve-PQ, up **0.0014** from 0.7521. Fifth place stayed at **0.8922**. The gap fell from **0.1401** to **0.1387**, closing **1.0%** of the starting gap. The team moved from **76/223** to **77/234**. On the later board the previous score would also rank about 77, before tie-breaking. [Official leaderboard](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/leaderboard) · [Submission history](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/submissions)

The deployed model corrected how endpoints were projected across gaps, favored consistent slopes at crossings, used adjacent depth sections to reject weak ink, and joined mutually compatible fragments. The forecast based on 60 historical wells was 0.7582. The two fresh 44-well cohorts gave a final estimate of **0.7544**, 0.0009 from the official result. The public snapshot was downloaded at 12:30 UTC on 2 December 2026.

![Previous and new public scores, fifth-place cutoff and paired validation effects](curve-identity-validation.png)

Intervals in the lower panel are 95% bootstrap intervals over wells, stratified by batch for the multi-batch cohorts. Each well contributes equally.

## Experiment design

All variants used the same frozen embedding checkpoint and centerline voting. We screened 12 combinations of graph and ink rules and four optical postprocessing settings on the same 16 development wells. Each family selected its highest-scoring setting. A setting qualified for submission only if it improved mean Curve-PQ on both the separate 16 batch-12 wells and 44 transfer wells from 11 earlier batches. Among qualifying settings, the decision used the well-weighted mean across those 60 wells. The optical model trained on 3,199 labeled curve sections from 21 other wells. The experiment reused historical validation groups. The two confirmation groups also contributed to choosing between families, which can make the winning estimate optimistic.

The graph study corrected the sign of the top-end slope used to project a fragment back toward a possible predecessor. The continuity variant also penalized changes in tangent angle at proposed links. The neighboring-section variant mixed 72% current detector logit with 28% adjacent-section evidence, then used a 0.40 retention cutoff. The optical study estimated how deleting a section would change the official matching score. It also tested joining endpoints that agreed on color, position and slope, requiring a mutual best match and a margin over alternatives. Joined segments kept an explicit gap.

## Development ablations

| Graph geometry | Standard, 0.35 | Strict, 0.50 | Neighbors, 0.40 | Lenient, 0.25 |
| --- | ---: | ---: | ---: | ---: |
| original | +0.00000 | -0.00924 | +0.00214 | +0.00107 |
| signed | -0.00318 | -0.00149 | -0.00014 | -0.00144 |
| continuity | -0.00050 | -0.00037 | +0.00234 | +0.00010 |

Each cell shows paired mean Curve-PQ change from the submitted 0.7521 decoder on the 16 development wells. The neighbor condition changes both the smoothing and the cutoff, so its effect cannot be attributed to either alone.

| Optical postprocessing | Curve-PQ change | Change in matches | Change in extra traces |
| --- | ---: | ---: | ---: |
| base | +0.00000 | +0.0000 | +0.0000 |
| join | +0.00011 | -0.0010 | -0.0020 |
| reject | -0.00381 | -0.0681 | -0.0554 |
| both | -0.00370 | -0.0691 | -0.0574 |

## Separate well comparisons

| Family and setting | Wells | Control PQ | Candidate PQ | Change | Paired 95% interval | Wins / losses | Δ missed | Δ extra |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| ink-links, continuity-neighbor | 16 | 0.76954 | 0.77542 | +0.00589 | +0.00167 to +0.01031 | 9 / 3 | -0.0084 | -0.0555 |
| ink-links, continuity-neighbor | 44 | 0.74476 | 0.74977 | +0.00501 | +0.00079 to +0.00997 | 17 / 16 | +0.0250 | -0.0627 |
| ink-stage, join | 16 | 0.76954 | 0.77122 | +0.00168 | +0.00041 to +0.00344 | 6 / 0 | +0.0059 | -0.0149 |
| ink-stage, join | 44 | 0.74476 | 0.74584 | +0.00108 | +0.00029 to +0.00204 | 10 / 1 | +0.0006 | -0.0124 |

For the selected model, the pooled gain across 60 wells was **+0.00608** (paired whole-well bootstrap interval +0.00265 to +0.00998). Matched traces changed by -0.0158, misses by +0.0158 and extra traces by -0.0699 per scored 1,600-row window, averaged equally across wells. The intervals describe validation variability. Public test composition adds further uncertainty.

## Combining both finalists

The combination applies the optical mutual-best gap join after continuity and neighboring-section filtering. Before evaluating this combination we fixed a decision rule requiring positive means on both historical groups, at least +0.001 Curve-PQ on the fresh group, and a positive lower bound for its batch-stratified 95% interval. The comparison below is incremental to the continuity decoder.

| Cohort | Wells | Additional PQ change | Paired 95% interval |
| --- | ---: | ---: | --- |
| confirmation | 16 | +0.00116 | +0.00011 to +0.00261 |
| transfer | 44 | +0.00073 | +0.00023 to +0.00130 |
| replication | 44 | +0.00046 | +0.00020 to +0.00075 |

The incremental gain on the first fresh sample was positive but missed the initial +0.001 target for a separate leaderboard entry. Kaggle GPU quota exhaustion changed the deployment choice to a single upload from two locally available outputs. One final 44-well tie-break, sampled after the previous results, used four as-yet-unused wells per earlier batch. Its fixed promotion rule required a positive lower bound for the paired two-sided 95% interval against continuity. The combined model changed Curve-PQ by +0.00035 on this final sample (+0.00004 to +0.00072), with 5 wins and 0 losses. The three mean scores were 0.76253 for the previous public model, 0.76581 for continuity and 0.76616 for the combination. The final anchored estimate, averaging the two distinct fresh cohorts for the deployed configuration, was **0.7544**. Both fresh comparisons informed deployment, and this score estimate assumes transfer to the hidden public split.

The competition entry used **continuity-neighbor + optical gap join**. The final fresh group informed the decision about the additional join. The earlier-family replication for continuity alone was +0.00044.

## Prospective replication on 44 additional wells

A second stratified sample took four additional wells from each of the eleven earlier batches. Sampling excluded known project IDs and the reconstructed training sample for the upstream checkpoint. The follow-up sample was fixed before inference. The comparison also served as the final gate for adding optical gap joining. The 35 remaining batch-12 wells were preserved. The control scored 0.73753 and the candidate scored 0.73843, a paired change of **+0.00090**. The batch-stratified 95% bootstrap interval was -0.00147 to +0.00315. The candidate improved 23 wells, regressed on 13 and improved the mean in 6 of 11 batches. Extra traces changed by -0.0271 and misses by +0.0303 per scored window. Anchored to 0.7521, this audit implies 0.7530 on the public board if the effect transfers unchanged.

## What happened at crossings and gaps

For annotated crossings, we looked for two curves exchanging lateral order with both curves visible and separated by at least 10 pixels at the two flanks, 32 rows either side. For an explicit annotation gap of 16–720 rows, we inspected the same curve 16 rows inside each visible end. On each flank the nearest predicted trace had to lie within four pixels with at least a two-pixel lead over the next choice. The table pools events across the 60 evaluation wells. It counts an event as retained only when each visible annotated curve keeps a distinct prediction identity across both flanks. Inconsistent includes assigning both crossing curves to one prediction. Unresolved means at least one flank lacked a confident prediction. These diagnostic counts cover events that satisfy the visibility, geometry and sampling criteria.

| Event | Decoder | Retained | Inconsistent | Unresolved | Retained rate |
| --- | --- | ---: | ---: | ---: | ---: |
| crossing | Previous | 801 | 37 | 4551 | 14.9% |
| crossing | Submitted | 861 | 32 | 4496 | 16.0% |
| gap | Previous | 799 | 43 | 1500 | 34.1% |
| gap | Submitted | 794 | 45 | 1503 | 33.9% |

## How much can rejecting extra ink recover?

On the 60 comparison wells the previous public model averaged 0.7514. Its shortfall from perfect Curve-PQ decomposes into **0.1366 from missed curves**, 0.0676 from extra curves and 0.0443 from geometry error on matched pairs. The decomposition uses the official denominator in each of 1,896 windows, then averages windows within wells. Holding every existing match fixed and removing all unmatched predictions would bring the validation mean to 0.7997, a label-assisted gain of 0.0484.

Of 941 unmatched predicted curve sections, 499 had at most 20% of sampled points within four pixels of any annotation, 362 had at least 80%, and 80 fell between. High overlap can arise from duplicates, fragments or identity errors. Removing every high-overlap section would discard potentially recoverable trace geometry. These counts use annotated zones and pool sections across wells.

## Where the next gain is likely to come from

On the 60 comparison wells the combined decoder retained both identities through 60 additional crossing events and retained identity through 5 fewer gap events. Missing curves cost the previous model 0.1366 validation points, compared with 0.0676 for spurious predictions. The next model experiment should target missed strokes and ambiguous fragments. Sample fragments that lie near annotated curves but fail the one-to-one match, train a continuation model with neighboring trace identities as hard negatives, and measure recovered matches alongside extra curves and crossing/gap flank retention. Reserve new wells before fitting or choosing cutoffs.

## Handoff

The portable continuity runner matched the saved four-component validation scores to absolute tolerance 1e-8 on two wells. The combined notebook’s inference path independently reproduced all four components on three labeled wells to the same tolerance. Kaggle rejected the hosted GPU launch at its 30-hour weekly quota. The final archive covered all 1,000 official test scans. Apple MPS generated 175 wells and Runpod CUDA generated 825. Predictions were assembled and uploaded locally. The submission ZIP passed checks for the CSV schema, curve lists and all 1,000 sample IDs in order. The decoder returned at least one trace on 999 wells. SHA-256 `3f5855e082b626d29fc86961fc7dc4c50206d255fb02542b3cf7cfc294b08218`. Keep the public leaderboard result and these validation estimates separate when comparing future runs. Save conditional identity counts and matched, missed and extra traces alongside Curve-PQ to see where a change helps.

On six complete labeled wells the largest absolute difference between CUDA and MPS for either candidate was 0.00000124 Curve-PQ. Both backends used the same model weights and decoder parameters. Runpod reported the A40 stopped after inference, with no persistent volume attached. The frozen runner, private notebook, per-well results, sampling plans and CUDA parity evidence live in `runs/top-five-research/work/top5/ink-links/` and the sibling `ink-stage/` and `pod-acceleration/` folders. The official archive and receipt live in `runs/ink-links-submission/`.
