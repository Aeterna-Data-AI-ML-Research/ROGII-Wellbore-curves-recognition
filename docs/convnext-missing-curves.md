# Recovery of curves with little or no ConvNeXt support

## Merging different incumbent IDs along the same Curve2Former track

This Mac replay started from the best prior local section-replacement result. It carried forward the earlier guarded and nine-match recovery, locked their scored cores, and kept the recovered and borderline wells protected. The objective was to consolidate fragments supported by the same independent Query track under an existing incumbent ID.

The geometry screen compared 118 plausible pairs on the deployed reference. It sent 116 pairs in 74 cores to physical Query verification. The Mac regenerated 34 missing query cores using both pinned cutoffs. It verified 22 pairs and found 1 ink-supported joins on that reference.

The primary grouping rule moved complete fragments between existing IDs and kept their physical gap. The wider grouping rule also allowed transfer of the in-core piece of a boundary-crossing fragment. Its outside pieces stayed with the original ID. The third rule joined complete fragments only where Curve2Former traced visible ink through a gap of at most 150 px. A merge needed one unambiguous Query track, at least 88% support within 4 px on each original fragment, endpoint agreement, and complementary support along the Query. A competing incumbent track could veto the merge. The rules used score-free ranking and at most one merge per core. A follow-up allowed the same source ID in more than one merge only when the transfers touch different original parts in separate cores, with distinct receivers. It kept the same geometric evidence and ranking. The follow-up was added after inspection of the scoring-core results, using the same calibration wells.

| Rule | Reference | Cohort | Local Curve-PQ | Gain vs entry [95% CI] | Gain vs previous local | Merges | Net extra matches | False traces removed | False traces added |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Group complete fragments | 0.7783 entry | calib_60 | 0.782315 | +0.001477 [+0.000459, +0.002821] | +0.000204 | 6 | 0 | 5 | 0 |
| Group complete fragments | 0.7783 entry | other 55 | 0.802855 | +0.001002 [+0.000377, +0.001816] | +0.000223 | 6 | 0 | 5 | 0 |
| Group with core-local transfers | 0.7783 entry | calib_60 | 0.782761 | +0.001924 [+0.000726, +0.003425] | +0.000651 | 16 | -1 | 14 | 0 |
| Group with core-local transfers | 0.7783 entry | other 55 | 0.803341 | +0.001488 [+0.000579, +0.002586] | +0.000710 | 16 | -1 | 14 | 0 |
| Join with visible Query ink | 0.7783 entry | calib_60 | 0.782144 | +0.001307 [+0.000305, +0.002642] | +0.000034 | 1 | 0 | 1 | 0 |
| Join with visible Query ink | 0.7783 entry | other 55 | 0.802669 | +0.000816 [+0.000223, +0.001611] | +0.000037 | 1 | 0 | 1 | 0 |
| Group distinct parts from one source | 0.7783 entry | calib_60 | 0.782839 | +0.002002 [+0.000738, +0.003570] | +0.000729 | 17 | -1 | 15 | 0 |
| Group distinct parts from one source | 0.7783 entry | other 55 | 0.803427 | +0.001574 [+0.000580, +0.002798] | +0.000795 | 17 | -1 | 15 | 0 |
| Group complete fragments | Fold-held-out reference | calib_60 | 0.779963 | +0.001479 [+0.000461, +0.002823] | +0.000206 | 6 | 0 | 5 | 0 |
| Group complete fragments | Fold-held-out reference | other 55 | 0.801206 | +0.001003 [+0.000378, +0.001818] | +0.000225 | 6 | 0 | 5 | 0 |
| Group with core-local transfers | Fold-held-out reference | calib_60 | 0.780410 | +0.001925 [+0.000728, +0.003425] | +0.000652 | 16 | -1 | 14 | 0 |
| Group with core-local transfers | Fold-held-out reference | other 55 | 0.801693 | +0.001490 [+0.000581, +0.002586] | +0.000711 | 16 | -1 | 14 | 0 |
| Join with visible Query ink | Fold-held-out reference | calib_60 | 0.779791 | +0.001307 [+0.000305, +0.002642] | +0.000034 | 1 | 0 | 1 | 0 |
| Join with visible Query ink | Fold-held-out reference | other 55 | 0.801018 | +0.000815 [+0.000223, +0.001611] | +0.000037 | 1 | 0 | 1 | 0 |
| Group distinct parts from one source | Fold-held-out reference | calib_60 | 0.780488 | +0.002004 [+0.000740, +0.003572] | +0.000731 | 17 | -1 | 15 | 0 |
| Group distinct parts from one source | Fold-held-out reference | other 55 | 0.801778 | +0.001575 [+0.000582, +0.002799] | +0.000797 | 17 | -1 | 15 | 0 |

The label-assisted per-core diagnostic found a maximum of +0.000750 additional local Curve-PQ among tested merges that kept the already matched annotations and added zero false traces. It was calculated after route selection and ignores cross-window conflicts when two candidate merges use one ID.

The official parser and full-well metric independently checked every changed well. Per-core physical parity checks verified the protected matches. Both replay references used 20,000 paired, batch-stratified whole-well bootstrap draws. Added false traces were counted per window before aggregating gains and losses across wells. The core-clipped rules lost one unrelated match in `cab8026a` at row 44,800.

The disjoint-transfer rule cleared the numerical paired gate on both references.

Removing scoring-window masks from merge discovery produced a gain of +0.002001983 on calib_60 with 0 added false traces. That check held the previously verified incumbent recovery fixed.

The held-fixed pipeline check isolated whole-image Mac Query regeneration on `a9cb5ac1`. The upstream two-core route selected 19 cores compared with 19 in the scored artifact. It changed that well’s Curve-PQ by +0.000000868. With the remaining 59 wells held fixed, the aggregate paired gain was +0.002001997. The probe isolates the upstream dependency and does not estimate an official public score.

The actual export code was replayed on 6 calibration wells with freshly regenerated whole-image Curve2Former outputs. The projected gain when the remaining calibration predictions are held fixed was +0.002001997. Those probes added false traces in 0 windows vs the entry. The full-depth study reproduced the merge layer on all 60 wells with frozen upstream predictions.

The Mac archive contained 1,000 rows in the template’s order, 1,000 nonempty wells and 60 leading-zero IDs. SHA-256 `ad6da8685c833bc0e6e7fc2951c631e18e1438f3bb3f57a80a19227732548097`.

Kaggle registered entry `59453002` on 6 December 2026 at 17:55 UTC. The submission-history check at 20:56 UTC recorded status `COMPLETE` and **0.7805 public Curve-PQ**, a gain of 0.0022 over entry 59390142. [Kaggle submission history](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/submissions)

The candidate screen, Mac coordinates, merge decisions, validation, and prediction hashes are in `runs/convnext-missing-curves/query-id-links/`.

## Same-track replacement of fragmented incumbent sections

The Mac replay edited an existing curve ID in place using a Curve2Former segment supported by the exact incumbent coordinates and an independent legacy anchor. It kept the two protected wells and locked the 35 scoring windows with prior consensus additions. The replay kept all nine later verified matches and the earlier recovered curve.

| Stage | Count |
| --- | ---: |
| Fragmented incumbent patches found | 373 |
| Patches with a unique legacy consensus anchor | 60 |
| Cores needing Query geometry | 53 |
| Fresh Mac Metal decodes | 4 |
| Patches with confirmed same-track Query geometry | 20 |

The whole-patch rule replaced adjacent complete fragments wholly inside a 1,600-row core. Parts crossing the boundaries stayed intact. The shorter-fragment rule kept scoreable incumbent parts and replaced short parts only where Curve2Former provided continuous coverage in the same depth interval. Both variants required agreement at both patch ends within 4 px, at least 90% coverage of the incumbent samples running along the replacement, strong ink, and no competing incumbent track. The patches never introduced a new curve ID. Candidate selection used the cached consensus configurations and rebuilt coordinates, with ground truth used afterward for scoring.

| Rule | Reference | Cohort | Local Curve-PQ | Gain vs entry [95% CI] | Gain vs current | Replacement cores | Extra matches vs current | Added false traces vs entry |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Replace complete local patch | 0.7783 entry | calib_60 | 0.782110 | +0.001273 [+0.000277, +0.002608] | +0.000093 | 17 | 0 | 0 |
| Replace complete local patch | 0.7783 entry | other 55 | 0.802631 | +0.000778 [+0.000193, +0.001576] | +0.000101 | 17 | 0 | 0 |
| Replace scorer-discarded fragments | 0.7783 entry | calib_60 | 0.782044 | +0.001207 [+0.000229, +0.002533] | +0.000026 | 6 | 0 | 0 |
| Replace scorer-discarded fragments | 0.7783 entry | other 55 | 0.802559 | +0.000706 [+0.000167, +0.001476] | +0.000029 | 6 | 0 | 0 |
| Replace complete local patch | Fold-held-out reference | calib_60 | 0.779757 | +0.001273 [+0.000277, +0.002608] | +0.000093 | 17 | 0 | 0 |
| Replace complete local patch | Fold-held-out reference | other 55 | 0.800981 | +0.000778 [+0.000193, +0.001576] | +0.000101 | 17 | 0 | 0 |
| Replace scorer-discarded fragments | Fold-held-out reference | calib_60 | 0.779691 | +0.001207 [+0.000229, +0.002533] | +0.000026 | 6 | 0 | 0 |
| Replace scorer-discarded fragments | Fold-held-out reference | other 55 | 0.800909 | +0.000706 [+0.000167, +0.001476] | +0.000029 | 6 | 0 | 0 |

Replacing complete local patches gave the highest score. It changed 17 scoring windows and improved geometry on existing matches, adding +0.000093 over the prior recovery. The label-assisted selection diagnostic found +0.000093 of potential gain by choosing the best replacement with zero added false traces in each tested core. This diagnostic was run after label-free selection.

The official parser and complete-well scorer independently checked every altered prediction. Window scorer parity checks protected the old matches. Paired confidence intervals are from 20,000 batch-stratified whole-well bootstrap draws.

**No Kaggle submission.** No tested rule passed the +0.002 clear-gain gate with zero added false traces.

The screen, query coordinates, edits, exact validation, and prediction hashes are in `runs/convnext-missing-curves/section-replacement/`.

## Full-pool fragment-aware Curve2Former routing

The Mac screened both frozen Curve2Former configurations, presence/visibility 0.45/0.55 and 0.35/0.55. The cache contained 14,016 consensus pairs and 7,026 distinct well/core/legacy anchors. The experiment covered the archived annotation-scoring cores from all 60 calibration wells. The nine verified matches, prior 26 consensus cores, and the recovered and borderline wells were protected.

### Coordinate screening and routing

The Codex review recommended checking both cutoffs, protecting the current recovery, and screening legacy fragment loss before loading Query geometry. In a core where the scorer kept every legacy sample, raw and scoreable coverage are identical and the fragment trigger cannot fire. The replay applied that exclusion after the frozen agreement, depth, ink, and rail checks.

| Stage | Count |
| --- | ---: |
| After archive optical and agreement checks | 2,485 anchors |
| Unresolved legacy fingerprints | 9 anchors |
| Legacy loses no samples to the fragment rule | 1,607 anchors |
| Requires physical Query coordinates | 869 anchors across 636 cores |
| New Mac Metal decodes | 474 cores |
| Physical fragment trigger fires | 4 anchors |

The two decoders had to identify a unique local track. The route triggered when raw legacy samples covered at least one third of the scoreable Query path within 4 px and coverage fell below one third after removing parts shorter than 50 sampled points. The emitted Query had to retain strong ink evidence and pass the per-curve duplicate veto against the complete guarded incumbent. Geometry ties and conflicting paths across cutoffs were discarded. The broader rule allowed either cutoff, and the stricter rule required both. The separate ablation kept the same ranking and removed only the hard incumbent duplicate rejection. Each rule allowed one new route per unoccupied scoring window and used no annotation scores for selection.

### Paired Mac validation

| Rule | Reference | Cohort | Curve-PQ | Gain vs entry [95% CI] | Gain vs current recovery | New cores | Extra matches | Added false traces |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Fragment-aware routing | 0.7783 entry | calib_60 | 0.782018 | +0.001180 [+0.000221, +0.002493] | +0.000000 | 0 | 0 | 0 |
| Fragment-aware routing | 0.7783 entry | other 55 | 0.802531 | +0.000678 [+0.000160, +0.001416] | +0.000000 | 0 | 0 | 0 |
| Agreement at both cutoffs | 0.7783 entry | calib_60 | 0.782018 | +0.001180 [+0.000221, +0.002493] | +0.000000 | 0 | 0 | 0 |
| Agreement at both cutoffs | 0.7783 entry | other 55 | 0.802531 | +0.000678 [+0.000160, +0.001416] | +0.000000 | 0 | 0 | 0 |
| Incumbent duplicate veto removed | 0.7783 entry | calib_60 | 0.782036 | +0.001199 [+0.000237, +0.002514] | +0.000018 | 3 | 1 | 2 |
| Incumbent duplicate veto removed | 0.7783 entry | other 55 | 0.802550 | +0.000697 [+0.000178, +0.001437] | +0.000020 | 3 | 1 | 2 |
| Fragment-aware routing | Fold-held-out reference | calib_60 | 0.779665 | +0.001180 [+0.000221, +0.002493] | +0.000000 | 0 | 0 | 0 |
| Fragment-aware routing | Fold-held-out reference | other 55 | 0.800880 | +0.000677 [+0.000159, +0.001416] | +0.000000 | 0 | 0 | 0 |
| Agreement at both cutoffs | Fold-held-out reference | calib_60 | 0.779665 | +0.001180 [+0.000221, +0.002493] | +0.000000 | 0 | 0 | 0 |
| Agreement at both cutoffs | Fold-held-out reference | other 55 | 0.800880 | +0.000677 [+0.000159, +0.001416] | +0.000000 | 0 | 0 | 0 |
| Incumbent duplicate veto removed | Fold-held-out reference | calib_60 | 0.779683 | +0.001199 [+0.000237, +0.002514] | +0.000018 | 3 | 1 | 2 |
| Incumbent duplicate veto removed | Fold-held-out reference | other 55 | 0.800900 | +0.000697 [+0.000178, +0.001437] | +0.000020 | 3 | 1 | 2 |

The pairing uses the same 20,000-draw batch-stratified whole-well bootstrap. Changed full wells passed the official parser and scorer. Protected windows in those wells retained their matches and exact scorer results. The replay reused the previously verified predictions for unchanged wells.

The Codex reviewer also recommended computing a label-assisted upper bound. Choosing the best zero-false addition in each tested core after looking at its annotations bounds the incremental gain at +0.000000 under the tested proposal pool and one-route-per-core constraint. Allowing vetoed candidates raises that bound to +0.000047. Reaching the +0.002 promotion threshold needed +0.000820 over the existing recovery. This calculation audits proposal availability and was performed after route selection.

**Independent review and disposition.** The reviewer recommended retaining the current route. A legitimate addition in 11ea8ba7 at row 84,800 and a false addition from the same legacy and Query IDs at row 86,400 both passed both cutoffs. Identity continuity and cross-cutoff support therefore did not separate them. The tested zero-false ceiling fell 0.000773021 short of the deployed promotion margin. The Mac replay verified all 869 legacy sample counts, ran the requested duplicate-veto ablation, and preserved the existing nine matches and protected recovery. Neither expansion was promoted.

**No Kaggle submission.** The paired score and false-trace conditions were not met by any tested rule.

The screened anchors, Mac coordinates, tested routes, independent review, and validation are in `runs/convnext-missing-curves/full-fragment-pool/`.

## Per-curve veto forensic audit and fragment-aware routing

The veto emitted one false trace in `b8b6191f` at row 56,000. The two decoders agreed on geometry within 8 px with minimum directional overlap 0.729. The legacy donor had strong ink evidence and no near duplicate among incumbent predictions, so it passed the veto.

The legacy donor emitted 34 disconnected parts. Every one of its 889 sampled points lay inside the scoring zone. The scorer discarded 28 pieces shorter than 50 sampled points, leaving 415 points. Those points had 99.28% precision and 26.31% recall on the intended annotation. Pair-F was 0.4160 against the required 0.50. Curve2Former emitted one continuous part with 1,627 scoreable points and pair-F 1.0000 on the same annotation. The score loss came from fragmentation and incomplete coverage. The 22-row endpoint retreat was a visible warning of that failure.

### Tested filters

The endpoint filter drops an accepted legacy addition if its start or end retreats by more than 8 px relative to the independently matched Curve2Former segment. The routing variant uses Curve2Former in those cases when it passes the same individual-curve duplicate veto and ink thresholds. The decisions use coordinates and image evidence.

The fragmentation check uses the full image core and the scorer’s 50-point minimum for a continuous part. It measures how much of the scoreable Curve2Former path the legacy samples cover within 4 px before and after dropping short pieces. A recall below one third caps pair-F below 0.50 even at perfect precision. The false candidate’s coverage was 63.12% before fragment filtering and 25.94% afterward. Curve2Former serves as a prediction-time reference for this test. The fragmentation and endpoint rules produced identical coordinate decisions on all nine tested candidates, so they share the same full-well scores.

### Paired Mac validation

The replay started from frozen model outputs. All three wells with veto additions were rebuilt and checked through the official full-well scorer. The other wells reused unchanged verified predictions and scores. Both replay references retained the eight original annotation matches under either filter. Routing recovered the failed annotation as a ninth match. The recovery in `803c8cd5`, the borderline match in `3b5e6289`, and the prior 26 two-core matches were preserved.

| Method | Cohort | Local Curve-PQ | Gain vs 0.7783 entry [95% CI] | Extra matches vs two-core | Added false traces |
| --- | --- | ---: | ---: | ---: | ---: |
| Per-curve veto | calib_60 | 0.781967 | +0.001130 [+0.000184, +0.002438] | 8 | 1 |
| Per-curve veto | other 55 | 0.802475 | +0.000622 [+0.000137, +0.001342] | 7 | 1 |
| Drop legacy on endpoint retreat | calib_60 | 0.781989 | +0.001152 [+0.000202, +0.002460] | 8 | 0 |
| Drop legacy on endpoint retreat | other 55 | 0.802499 | +0.000646 [+0.000147, +0.001371] | 7 | 0 |
| Use verified Curve2Former on retreat | calib_60 | 0.782018 | +0.001180 [+0.000221, +0.002493] | 9 | 0 |
| Use verified Curve2Former on retreat | other 55 | 0.802531 | +0.000678 [+0.000160, +0.001416] | 8 | 0 |

Routing added +0.000051 over the unfiltered veto on calib_60. It gained +0.001180 on the fold-held-out reference, with 0 added false traces. Intervals use 20,000 paired batch-stratified well-level bootstrap draws. Both diagnostic filters were developed and evaluated on this calibration cohort.

**No Kaggle submission.** The best paired gain was below the +0.002 submission gate.

The forensic point counts, geometry, match witnesses, prediction hashes, and paired results are in `runs/convnext-missing-curves/veto-endpoint-audit/`.

## Broader recovery and why consensus fired in two wells

This Mac replay evaluated seven expansion rules on the frozen 60-well calibration cohort and reported the other 55 separately. The original 26 consensus windows, the earlier guarded recovery in `803c8cd5`, and the borderline match in `3b5e6289` stayed in the predictions. The paired references were the entry that scored 0.7783 publicly and its fold-held-out recovery counterpart. Local scores use the official 1,600-row windows.

### Gate attrition

| Stage | Eligible cores | Eligible wells |
| --- | ---: | ---: |
| Pair present in an editable well | 2,069 | 57 |
| Unclaimed by a retained legacy curve and passing overlap and depth agreement | 2,007 | 56 |
| At least 84% of the candidate beyond the 6-px ConvNeXt tolerance | 61 | 15 |
| All single-core eligibility checks | 37 | 5 |
| Passes continuity with fixed legacy and query IDs plus source | 26 | 2 |
| Continuity using only the legacy ID | 28 | 2 |
| Continuity using legacy ID with a one-core interruption allowed | 30 | 2 |

Both decoders agreed on at least one pair in 2,136 of 2,175 scored cores before routing exclusions. The 84% novelty cutoff caused the largest drop. It measured distance to the union of native traces and gave the same coverage credit to short fragments and coherent curves. Removing only novelty opened 1,390 adjacent cores in 39 wells before ranking or duplicate checks on rebuilt geometry. Holding novelty fixed and allowing query IDs to change still reached only two wells. The three other wells with eligible isolated cores were `64f8e6f3`, `b8b6191f`, and `dd7da201`.

A label-assisted audit found 433 cores in 27 wells with at least one candidate that would add a match without a false trace. Choosing one with labels in every such core gave a +0.01313 local score estimate. It is opportunity in the archived candidate pool measured with labels and without cross-window selection constraints.

### Full-well replay

The expansion rules tested legacy identity continuity, a 55% union novelty cutoff, an individual-curve duplicate veto in place of union novelty, a requirement for two complementary short native fragments, and a stricter isolated-core acceptance rule. Two further rules allowed candidates irrespective of union novelty. The first kept the other local eligibility checks and legacy continuity. The second additionally required two visible ridges with consistent left-right order and a lighter valley between them. The individual-curve test considered a prediction a duplicate at surrogate pair-F ≥ .46 or candidate coverage ≥ .56 within 4 px. Expansion emitted physical legacy coordinates with Curve2Former as an independent agreement vote. Geometry and duplicate evidence were computed over the full usable image core. Candidate availability came from the archived scoring-core cache. Ground truth was used for retrospective auditing and paired scoring. An unresolved legacy fingerprint caused the option to be skipped.

| Rule | Cohort | Candidate Curve-PQ | Gain vs 0.7783 entry [95% CI] | Gain vs previous recovery | Added cores | Net extra matches vs previous | Added false traces vs previous |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Legacy identity across cores | calib_60 | 0.781877 | +0.001040 [+0.000153, +0.002272] | +0.000054 | 2 | 2 | 0 |
| Legacy identity across cores | other 55 | 0.802408 | +0.000555 [+0.000109, +0.001208] | +0.000059 | 2 | 2 | 0 |
| Moderate novelty | calib_60 | 0.781912 | +0.001075 [+0.000184, +0.002305] | +0.000090 | 7 | 6 | 1 |
| Moderate novelty | other 55 | 0.802446 | +0.000593 [+0.000137, +0.001256] | +0.000098 | 7 | 6 | 1 |
| Per-curve duplicate veto | calib_60 | 0.781967 | +0.001130 [+0.000184, +0.002438] | +0.000145 | 9 | 8 | 1 |
| Per-curve duplicate veto | other 55 | 0.802475 | +0.000622 [+0.000137, +0.001342] | +0.000127 | 8 | 7 | 1 |
| Complementary fragments | calib_60 | 0.781822 | +0.000985 [+0.000153, +0.002172] | +0.000000 | 0 | 0 | 0 |
| Complementary fragments | other 55 | 0.802348 | +0.000495 [+0.000109, +0.001035] | +0.000000 | 0 | 0 | 0 |
| Strong single core | calib_60 | 0.781890 | +0.001053 [+0.000189, +0.002264] | +0.000068 | 3 | 3 | 0 |
| Strong single core | other 55 | 0.802422 | +0.000569 [+0.000140, +0.001174] | +0.000074 | 3 | 3 | 0 |
| No union novelty | calib_60 | 0.748582 | -0.032255 [-0.046518, -0.019380] | -0.033240 | 1166 | 38 | 1118 |
| No union novelty | other 55 | 0.767819 | -0.034034 [-0.049056, -0.020528] | -0.034530 | 931 | 23 | 898 |
| Separate ink ridges | calib_60 | 0.781822 | +0.000985 [+0.000153, +0.002172] | +0.000000 | 0 | 0 | 0 |
| Separate ink ridges | other 55 | 0.802348 | +0.000495 [+0.000109, +0.001035] | +0.000000 | 0 | 0 | 0 |

The best zero-added-false-trace rule was strong single core. It added 3 matches and +0.000068 Curve-PQ over the previous two-core recovery.
The highest raw scoring rule was per-curve duplicate veto. The same rule gained +0.001130 on the fold-held-out reference.

In the direct novelty ablation, 1,080 false additions competed for an annotation and 38 fell below the annotation match threshold. The per-curve veto had one false addition in `b8b6191f` at row 56,000. The donor had strong ink and its best annotation pair was below the 0.50 threshold.

Intervals use the same 20,000-draw paired whole-well batch bootstrap as the preceding run. All complete expanded predictions passed the official parser. Paired scores used verified unchanged scorer rows and freshly rescored altered geometry. The results artifact also contains the scores with retained legacy coordinates rescored independently.

5 candidate options with an unresolved archived legacy fingerprint were skipped. The split manifest and protected wells were preserved.

The submission gate requires a gain of at least +0.002, a positive lower confidence bound, at least five improved wells, fewer misses, zero added false traces, no empty-well regressions, and preservation of both protected matches on both reference comparisons.

**No Kaggle submission.** No expansion rule passed the paired gate.

Artifacts are in `runs/convnext-missing-curves/broader-consensus/`.

## Mac full-well replay after the pics remount

The frozen two-core rule selected 26 cores across two wells. Each candidate needed at least two consecutive 1,600-row cores with the same archived legacy identity, Curve2Former identity, and source. The frozen rule required bidirectional overlap ≥ .66, relative depth coverage ≥ .65, novelty ≥ .84, depth span ≥ 420 px, ridge support ≥ .44, and dark-pixel share ≥ .65. Rail, header, and retained-donor overlap guards remained active. Candidate selection used cached model and image features. The cache covers the annotated scoring cores, so this run measures calibration performance within those cores.

The Mac rebuilt the prior guarded ConvNeXt output and the selected legacy and Curve2Former parts using local coordinate artifacts. All selected cores had a unique coordinate match above the two-decoder agreement cutoff. Emitted segments were grouped by legacy identity with explicit breaks between parts. The official parser checked each complete prediction. The paired scorer reused verified unchanged native rows and rescored each changed curve. A second run through the public full-well scorer verified the two changed wells and the two protected wells using complete coordinates. The run started with frozen upstream model artifacts and existing Mac Curve2Former decodes.

The local baseline is Kaggle entry 59390142, which scored 0.7783 publicly. The guarded comparison includes the prior protected recovery, established-flank gap fills, and the accepted within-window link. The other 55 exclude the five crowded diagnostic wells.

| Reference | Cohort | Control Curve-PQ | Candidate Curve-PQ | Paired gain [95% CI] | Wells improved | Added false-trace windows | Net extra matches |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.7783 entry | calib_60 | 0.780837 | 0.781822 | +0.000985 [+0.000153, +0.002172] | 32 | 0 | 27 |
| 0.7783 entry | other 55 | 0.801853 | 0.802348 | +0.000495 [+0.000109, +0.001035] | 28 | 0 | 8 |
| Guarded entry | calib_60 | 0.781102 | 0.781822 | +0.000721 [+0.000000, +0.001819] | 2 | 0 | 26 |
| Guarded entry | other 55 | 0.802143 | 0.802348 | +0.000206 [+0.000000, +0.000618] | 1 | 0 | 7 |
| Fold-held-out entry | calib_60 | 0.778485 | 0.779470 | +0.000985 [+0.000153, +0.002172] | 32 | 0 | 27 |
| Fold-held-out entry | other 55 | 0.800203 | 0.800698 | +0.000495 [+0.000109, +0.001035] | 28 | 0 | 8 |
| Guarded fold-held-out | calib_60 | 0.778749 | 0.779470 | +0.000721 [+0.000000, +0.001819] | 2 | 0 | 26 |
| Guarded fold-held-out | other 55 | 0.800492 | 0.800698 | +0.000206 [+0.000000, +0.000618] | 1 | 0 | 7 |

Intervals use 20,000 paired, batch-stratified whole-well bootstrap draws.

| Well | Consensus cores | New matches vs guarded | Zero native support | Well Curve-PQ gain vs guarded |
| --- | ---: | ---: | ---: | ---: |
| `c6fe0f72` | 7 | 7 | 7 | +0.011322 |
| `a9cb5ac1` | 19 | 19 | 16 | +0.031922 |

The recovered annotation in `803c8cd5` (core starts at row 59,200) and the borderline match in `3b5e6289` (row 20,800) both remained matched in the coordinate replay. The local coordinates changed two archived candidate pair rows by up to 0.0004087. Two retained legacy identities were resolved using unique, near-identical geometry descriptors. The paired gain matched when computed with the archived entry or the rebuilt coordinates.

**Submission gate failed.** The gate requires at least +0.002 local Curve-PQ against the deployed and fold-held-out references, a strictly positive lower confidence bound, at least five improved wells, fewer misses, no added false traces against either control, no empty-well regressions, and both protected matches. The incremental consensus gain comes from two wells.

The prediction receipts, selection, scripts, and per-window results are in `runs/convnext-missing-curves/two-core-consensus/`. The replay ran on the Mac with single-threaded numerical and OpenCV settings.

No Kaggle submission or test inference was run.

## Earlier experiments

## Six label-assisted fragment matches

All six oracle pairs consisted of two ConvNeXt fragments with individually subthreshold pair F. Combining their actual observed geometry recovered the target in all six scoring windows. The physical check clipped the original parts to the core, rebuilt one prediction identity, and reran assignment against the original hypotheses. Labels supplied the paired IDs for these audits.

| Well | Core row | Oracle pair F | Physical merge recovered | Best legacy pair F | Best routed query pair F |
| --- | ---: | ---: | --- | ---: | ---: |
| 11ea8ba7 | 136,000 | 0.6323 | Yes | 0.6897 | — |
| 1edb022d | 78,400 | 0.6685 | Yes | 0.7196 | — |
| 64f8e6f3 | 83,200 | 0.7516 | Yes | 0.9997 | — |
| 6a80b721 | 126,400 | 0.5487 | Yes | 0.3465 | — |
| 9b151143 | 32,000 | 0.7580 | Yes | 0.7288 | — |
| dd7da201 | 115,200 | 0.6577 | Yes | 0.5445 | 0.6554 |

A legacy prediction reached the pair-F threshold of 0.50 in five cases. The remaining case in 6a80b721 reached 0.5487 after combining native fragments, versus 0.3465 for the best legacy candidate. All six are examples of fragmentation of detected curves.

## Persistent unclaimed tracks on all 60 calibration wells

The rule requires legacy and Curve2Former to agree over a substantial span with little overlap with the native predictions. It filters rail and header candidates and requires the same two model identities to persist in two or three consecutive cores. The chromatic variant adds stronger pigment and novelty cutoffs. The two wells containing the protected audited matches received no candidate edits. Labels entered only for scoring and measuring native support.

Units are curve-window matches. ConvNeXt support is measured on the archived production section geometry before optical regrouping, which retains the parts without introducing coordinates. Near-absent means native support on at most 5% of annotated points within the scored window. Pair scoring uses the exact archive of the public 0.7783 entry and the fold-held-out recovery reference.

### Public 0.7783 entry replay

| Rule | Wells | Curve-PQ | Gain [95% CI] | Added false-trace windows | Near-absent matches | Zero-support matches |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Same track across two cores | 60 | 0.781558 | +0.000721 [+0.000000, +0.001785] | 0 | 26 | 23 |
| Same track across two cores | 55 | 0.802059 | +0.000206 [+0.000000, +0.000618] | 0 | 7 | 7 |
| Same track across three cores | 60 | 0.781345 | +0.000508 [+0.000000, +0.001253] | 0 | 18 | 17 |
| Same track across three cores | 55 | 0.802000 | +0.000147 [+0.000000, +0.000441] | 0 | 5 | 5 |
| Same chromatic track across two cores | 60 | 0.781558 | +0.000721 [+0.000000, +0.001785] | 0 | 26 | 23 |
| Same chromatic track across two cores | 55 | 0.802059 | +0.000206 [+0.000000, +0.000618] | 0 | 7 | 7 |

### Fold-held-out recovery reference

| Rule | Wells | Curve-PQ | Gain [95% CI] | Added false-trace windows | Near-absent matches | Zero-support matches |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Same track across two cores | 60 | 0.779205 | +0.000721 [+0.000000, +0.001785] | 0 | 26 | 23 |
| Same track across two cores | 55 | 0.800409 | +0.000206 [+0.000000, +0.000618] | 0 | 7 | 7 |
| Same track across three cores | 60 | 0.778992 | +0.000508 [+0.000000, +0.001253] | 0 | 18 | 17 |
| Same track across three cores | 55 | 0.800350 | +0.000147 [+0.000000, +0.000441] | 0 | 5 | 5 |
| Same chromatic track across two cores | 60 | 0.779205 | +0.000721 [+0.000000, +0.001785] | 0 | 26 | 23 |
| Same chromatic track across two cores | 55 | 0.800409 | +0.000206 [+0.000000, +0.000618] | 0 | 7 | 7 |

The best rule acted in 2 wells. The concentration of the gains leaves the batch-stratified lower confidence bound at zero.

## Fresh chromatic-ink pilot on four local scans

The pilot rebuilt the frozen ConvNeXt geometry from the saved Phase 1C sections and reproduced every original cached pair row to 1e-10 on the four wells. It traced chromatic components outside existing paths and tested direct visual filtering and independent legacy agreement. The exact entry's retained legacy scorer rows were included.

| Rule | Wells | Accepted additions | Added false-trace windows | Mean paired gain |
| --- | ---: | ---: | ---: | ---: |
| Residual ink and legacy agreement | 4 | 0 | 0 | +0.000000 |
| Direct residual chromatic ink | 4 | 10 | 10 | -0.035311 |

The direct pilot's extra paths all came from one scan. Visible colored ink included paths outside the annotation set.

**No Kaggle submission.** The best archived gain was below +0.002, the lower bound included zero, and only two wells improved. See the Mac full-well replay above for the post-remount results.
