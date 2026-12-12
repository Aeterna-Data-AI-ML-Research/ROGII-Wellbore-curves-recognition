# Dead ends and conditions for revisiting them

**Review through ROG36 · 12 December 2026.** Start with the failure mode closest to the proposed change. The [strategy guide](strategies.md) records components that earned a place in the pipeline. The [candidate register](submission-candidates.md) contains both cohort scores for each ROG ID. The [experiment index](experiments.md#research-index-through-rog36) links to the detailed runs.

A failed implementation can still supply a useful feature. A holdout that admits no edits gives no evidence of a gain. An oracle uses annotations to select or construct predictions and cannot enter a submission ranking. Older experiments used their own thresholds. For new label-free candidates the gate is **+0.005 or more on calib_60, zero added false traces and all protected matches intact**.

## ROG experiments against the routed control

All changes in this section use 59474961, with 0.809113 on 60 full wells. False additions sum positive per-window increases unless a row explicitly counts windows. A newly unmatched ID can be hidden by an unchanged count.

### Cross-decoder repair and foreground

| Test | What stopped it | When to revisit |
| --- | --- | --- |
| [ROG01](overnight-identity-repair.md) and [ROG02](overnight-repair-veto.md) | The learned repair gained +0.000581 with 13 added false traces. Requiring bidirectional geometric agreement improved this to +0.000786 with five. | Generate genuinely different nominations. The later visibility vetoes largely exhausted this list. |
| [ROG03–04](bounded-cross-decoder.md) | A bounded splice lost 0.000008. The lateral patch gained 0.000003 and left one newly unmatched ID despite no count increase. | Require evidence that an edit fixes the same owner's position and check which IDs become unmatched. |
| [ROG05–07](rog05-07-kaggle.md) | All three improved publicly but missed +0.005 locally. ROG05 kept four false increases. ROG06 dropped three of six recoveries. ROG07 restored the three and tied ROG05 publicly at 0.7987. | Keep ROG07 as a reference. A label-assisted rollback on the ROG02 edits reached only +0.001149 on the 60. Another veto alone has too little room. [Analysis](rog05-replacement-veto.md) |
| [ROG08](rog08-10-research.md) | Adding residual foreground lost 0.005285 with 75 added false traces. On the worst 15 wells only 238 of 1,198 misses lacked half-path foreground coverage. | Separate missing ink from identity errors and require new-curve evidence before tracing residuals. |
| [ROG09–10](rog08-10-research.md) | ROG09 rejected all 1,266 options. Relaxing the cutoff lost 0.002913 with 91 added false traces. No native-mode path reached ROG10's guard. | Measure useful proposal coverage before fitting another cutoff. Report palette and bilevel results separately. |
| [ROG11](rog11-convnext-audit.md) | Transferring existing disconnected parts changed PQ by −0.000006 with no recovered annotations. | Look inside continuous parts or for missing branches. ROG31 tested the first idea. |

### Discarded paths, parallel curves and reconnection

| Test | What stopped it | When to revisit |
| --- | --- | --- |
| [ROG12–13](rog12-14-research.md) | The graph verifier gained +0.000065 with five false traces. The optical route lost 0.000891 with five. Perfect acceptance of the first graph choice offered only +0.003618. | Retain multiple candidates from each source. Two wells supplied 87.6% of the optical oracle, so exclude each in sensitivity checks. |
| [ROG14](rog12-14-research.md) | Local endpoint confidence selected 271 suffix switches. They gained 14 matches, lost 26, added 19 false traces and lost 0.000528 PQ. | Measure complete-window ownership and all affected windows. ROG30 tested a veto on this same pool. |
| [ROG15–17](rog15-20-curvelets.md) | Greedy edges and global assignment both lost 0.000145 with 45 false additions. Signed multicut lost 0.000281 with 47. Rebuilding the raw IDs fragmented long tracks. | Retain existing owners by default. Find a specific interval where keeping the incumbent is harmful. |
| [ROG18–20](rog15-20-curvelets.md) | Coverage-aware pruning, the graph neural network and pointer model lost 0.001415, 0.000107 and 0.000363 respectively. They added 45, 11 and 41 false traces. | Score the complete edited assignment. Depth coverage alone cannot protect a particular matched curve. |
| [ROG28](rog28-30-ranking.md) | Joint top-five ranking gained 43 matches and lost none but added 229 false traces. Of these, 212 competed with an already covered annotation. Even 60 of 66 visible edits scored at least 0.999 were false increases. | Train on routed full-well competitors with hard duplicates. The best safe first-choice oracle was only +0.002963. |
| [ROG29](rog28-30-ranking.md) | The combined verifier gained 19 matches but added 50 false traces. All 81 admissions came from the graph. Only two of 1,234 optical fit examples were safe. | Obtain optical positives from more wells and preserve separate rankings. The joint first-choice oracle for ROG28 and ROG29 was only +0.003962. |
| [ROG30](rog28-30-ranking.md) | Screening the 271 switches kept five. PQ changed by +0.00000172, with no net assignment change. Even the isolated safe switch oracle gave only +0.000170. | Change the proposal generator. No native training switch reached the deployed ROG14 confidence threshold. Inverse examples dominated positive supervision. |
| [ROG31, oracle only](rog31-fused-path-oracle.md) | Of 16,434 evaluated cuts and reconnections, 12,193 reduced PQ. Picking one safe option per window and rebuilding whole wells gained +0.003639. Incremental replay reached +0.004223 on 60 and +0.003899 on the other 55. | Preserve the embedding-jump detector and incremental replay. Expand the missing exit options with complementary fragments before training a selector. This was a finite search with labels. |
| [ROG32](rog32-fragment-oracle.md) | Relying on one pair ranked by opposite-flank similarity discarded the best safe action in 167 of 239 useful windows. Of 25,998 isolated paired actions, 17,218 increased the false count. | Keep several hypotheses and the unchanged option. Test assignment risk and one-sided alternatives on separate training wells. The oracle decisions stay out of training. |
| [ROG33](rog33-duplicate-assignment.md) | Separate rankings and duplicate risk lost 0.014194 on 60 wells. The detector flagged 212 of 212 old duplicates and 41 of 43 old matches at 0.5. Of 367 new false traces, 362 came from optical additions. | Validate matched positives and duplicates in both router branches. Require safe examples on the threshold shortlist before enabling optical additions. |
| [ROG34](rog34-fragment-selector.md) | The two accepted threshold edits came from one switched well. On calibration, 146 replacements gave -0.000072 PQ with 5 added false traces despite keeping the ID count fixed. | Measure whether the top few fragment alternatives preserve enough safe gains across multiple routed training wells before fitting another veto. |
| [ROG35, oracle only](rog35-joint-shortlist.md) | One option per event gained +0.004297, below the target even with labels. With five, eight newly unmatched prediction IDs appeared in whole-well replay, including five outside edited windows. | Train a joint selector with five options per event and an explicit keep choice. Recheck the full well because changes elsewhere can displace matches even in unedited windows. |
| [ROG36](rog36-joint-selector.md) | No threshold improved PQ without admitting an unsafe edit. The frozen selector made zero edits. | Measure whether a new ranking signal separates safe repairs from unsafe ones on routed training wells. |

### Visual models

All seven [ROG21–27 decoders](rog21-27-visual.md) retained the original control on 13 wells containing locks and decoded the other 47. They tested small downstream heads with frozen features. The reported score is over all 60.

| Test | What stopped it | What remains usable |
| --- | --- | --- |
| ROG21–23 | Depth-varying slots scored 0.694346. Adding RGB and chroma scored 0.679979, and channel permutation scored 0.674624. Even ROG21 lost 2,394 assignments. | At crowded rows a nearby anchor often existed, but one consistent assignment covered only 43.5% of the audited samples. Test anchor coverage before tuning appearance. |
| ROG24–25 | Crossing multiplicity improved its RGB parent by +0.009333, reaching only 0.689311. Fusing rasterized Curve2Former proposals scored 0.657348. | Reuse conflict detection. The evidence does not test fusion of raw query logits. |
| ROG26 | One adaptation pass on 253,353 isolated teacher-agreement rows scored 0.536397. Eight previously matched wells lost every match. | A new adaptation study needs difficult cases, filter-scale checks and a whole-well collapse guard. Do not deploy these weights. |
| ROG27 | Curve2Former anchors raised consistent crowded-row coverage to 82.0% but scored 0.657647 and lost all matches on one well. | Align the training and inference proposal pools. More reachable rows did not ensure better decoded identities. |

## Earlier model and selection failures

The results here have different references from ROG01–31. Compare each experiment with the control named in its source.

| Study | Finding | Condition for a new attempt |
| --- | --- | --- |
| [Phase 1 recovery and 1B](phase1b-1c-report.md) | Broad and calibrated post-hoc restoration lost 0.01929 and 0.00369. Internal ConvNeXt v1 recalibration gained +0.00101 on Tier 1 with an interval across zero. The upstream hybrid lost 0.06509 as extras rose to 1.91048 per window. | Recalibrate graph distances for the actual embeddings and check false counts. [ConvNeXt v2](phase1c-report.md) provided the stronger backbone. |
| [Phase 3A initial run](phase3-report.md) | The 10k collapse came from stale BatchNorm buffers in EMA evaluation. All 915 buffers matched initialization. This was an evaluator failure. | Refresh statistics from training inputs, compare raw and EMA on fixed crops and monitor the population surviving the threshold. [Forensic audit](phase3a-audit.md) |
| [Phase 3A retry](phase3a-retry-report.md) | The corrected standalone HRNet scored 0.76262 versus 0.76509 for standalone ConvNeXt on the registered calibration comparison. | Demonstrate complementary errors across wells before another backbone fusion. The earlier routing and fusion tests below did not confirm a gain. |
| [Phase 4A](phase4a1-submission-report.md) | Standalone Curve2Former scored 0.6426 publicly. Filling gaps in existing traces [tied ConvNeXt at 0.7771](curve2former-hybrid-report.md). Fitting four crowded windows provided no full-well guarantee. | Use it selectively in crowded windows. Check [training coverage](phase4-train-regime-audit.md), [pilot limits](phase4a0-preflight-report.md) and [generalization](phase4a1-forensic-audit.md). |
| [ROG precursor routing](decoder-routing.md) against 59390142 | Five wells accounted for 89.9% of +0.02635. The first [query verifier](curve2former-verifier.md) left 264 windows with false increases. [More parallel negatives](curve2former-verifier-v2.md) did not solve the problem. [Joint count selection](curve2former-joint-selector.md) still added false traces in 232 windows. | Report the other 55 separately. Require assignment evidence for distinct tracks and measure false increases on full wells. |
| [Individual-curve edits](curve-level-decoder.md) on 59390142 | Combining all three curve sources with labels yielded +0.08924. Strict one-curve addition and deletion policies each yielded zero. | Measure which edits a prediction-only policy can actually select. The oracle could choose different subsets in every window. |
| [Cross-decoder selection](combined-decoder.md) and [replacement routing](safe-replacement-router.md) | The +0.03004 retrospective replacement gain required labels. The joint count and safety policy gained only +0.00005 with one false increase. | Measure the benefit of each additional source over the exact deployed incumbent. |
| [Adjacent-window agreement](section-swap-agreement.md) and [section selection](section-identity-selector.md) | Adjacent-agreement options reached only +0.00027 with hindsight. The strict section policy made no changes. [Exact coordinates](exact-convnext-recovery.md) exposed a −0.011742 loss for overlap-only swaps. | Use original integer paths and compare traversal as well as overlap. The [geometry guard](section-geometry-filter.md) gained just +0.000078. |
| [Loop cleanup](convnext-retrace.md), [guarded retracing](convnext-retrace-guard.md), [ink pruning](convnext-ink-continuity.md) and [ink retracing](convnext-ink-retrace.md) | A guard kept the recovered curve, but the measured improvements were tiny. Retracing the flagged excursions lost 0.000001 relative to its parent. | Protect borderline matches and measure gain relative to the immediate parent, not only the older 0.7783 baseline. |
| [Gap extension](convnext-gap-extensions.md), [fragment links](convnext-fragment-links.md) and [window links](convnext-window-fragment-links.md) | The short-gap variant added a false trace. Reciprocal short links and continuous-guide transfer did not improve on the preceding policy. | Reopen only with new evidence of identity. [Grouping distinct parts on one query track](convnext-missing-curves.md) did improve publicly. |
| [Missed foreground](missed-ink-recovery.md) and [automatic anchors](joint-anchor-tracing.md) against 59453002 | Lower foreground thresholds produced no admitted changes. A [seeded oracle](seeded-tracing-research.md) supplied true anchors and visibility that a deployable solver lacks. | Evaluate anchor discovery and tracking separately. Retain distinct crossing branches before screening. |
| [Wide raw queries](wide-query-selection.md) and [displacement filtering](displacement-aware-selection.md) | A broad joint policy gained +0.005351 but added 167 false traces. The parent filter gained 321 net matches with 95 false additions at +0.004534. | Require both gate conditions on the same frozen run. Earlier improvements cannot be added to the router result. |
| [Assignment veto](assignment-veto.md) and [expanded oracle training](oracle-veto-expansion.md) | Preserving 321 net matches left all 95 false traces. The expanded action veto reached +0.005023 with 320 net matches and 70 added false traces. | Collect competing actions in the actual routed context. A zero-false threshold on a small training holdout did not transfer. |
| [Restricting the crowding router](router-test-assembly.md#guarded-variant-7-december-2026-entry-59476717) | The 80-well RGB guard looked better locally but scored 0.7963 publicly, 0.0015 below the ungated router. | Require a new coverage or error signal before narrowing the switch set. |

## Historical negative trials

These records preserve the controls, thresholds and retry ideas from earlier experiments. Historical +0.002 and +0.0035 targets have been superseded for new ROG submissions. The [current validation protocol](strategies.md#validation-protocol) applies.

## Recovery limits on the 0.7805 baseline

| Approach | Why it stopped | Evidence needed to revisit |
| --- | --- | --- |
| Trace new curves from automatic anchors after global overlap screening | Only 4 of 45 audited misses with an eligible raw Query retained one after screening. The precision tracer gained four net matches but added 14 false traces and lost 0.000157 Curve-PQ on calib_60. | Preserve separate raw paths when ink supports two crossing branches. Measure how many eligible candidates each filter discards. [Assignment and anchor study](joint-anchor-tracing.md) |
| Pick one crossing edit per window from the restricted guide pool | The trained selector gained +0.001510 with four added false traces. Three of the four additions competed for an already matched annotation. Label-assisted one-edit selection with zero added false traces reached +0.004803, below the +0.005 gate. | Expand the candidate pool and test joint selection against incumbent identities on training wells before freezing a new policy. [Crossing-guide validation](crossing-guide-recovery.md) |

## Recovery limits on the 0.7783 baseline

| Approach | Why it stopped | Evidence needed to revisit |
| --- | --- | --- |
| Accept donor lines on image contrast alone | At the 54% optical threshold, 66 proposals missed every annotation. Their median ridge support was 83%, yet their median distance from an annotation was 26.2 px. | Show that the proposed path follows the intended curve among neighboring visible marks. [Donor diagnosis](convnext-consensus.md) |
| Relax the layout and neighbor cutoffs | The wide-pool ranker with all context gained +0.00159 but added false traces in 44 windows. Its screened layout-only counterpart gained +0.00009 across two wells with zero added false traces. | Identify a decision rule that separates those false proposals from genuine new identities on held-out wells. [Layout study](convnext-track-layout.md) |
| Continue tuning vetoes on the same 19 crossing winners | One proposal duplicated an already matched curve, one followed an adjacent line and one made a lateral jump. After vetoing them, all 15 recoveries came from four wells. Ten came from one donor identity. Perfect zero-false selection on those winners yields only +0.000395. | Change which fragments can win or which windows contribute. The +0.002 gate is beyond the ceiling of this fixed set. [Three-window audit](convnext-crossing-veto.md) |

## False ink and curve identity

The learned optical deletion rule removed 0.0554 extra traces per window but lost 0.0681 true matches on the 16-well screen. A blanket increase in the retention threshold to 0.50 on the original graph also lowered mean Curve-PQ. Revisit these approaches only with evidence that the discarded sections are preferentially false positives. [False ink and curve identity](false-ink-and-curve-identity.md)

<!-- top-five-study -->
## December 1 confirmation failures

Standalone query masks gained 0.02212 on eight wells and lost 0.01963 on the next eight. Detector adaptation gained 0.01069 on its screen and lost 0.04126 on confirmation. The merge veto gained no matches. Reducing graph context to 1,600 rows gained only 0.000025 on confirmation. Direct row prediction on clipped strips lost 0.41421 against the slab control. Fragment membership lost 0.00349 on 20 confirmation wells. Reducing optical scale lost 0.02584 on 12 wells. The 440-well foreground model lost 0.00952 on 12 wells despite recovering some additional curves. Applying context-based background rejection to centerline voting lost 0.00267 on 20 confirmation wells. The larger joint optical-and-identity head gained 0.00007 on its 12-well screen. [Experiment results](top-five-research.md)
<!-- end top-five-study -->

The comparison in each row uses the named control and the same wells. Most original decoder experiments used 12 development wells and three depth windows per well. The detector audit below used a separate set of 24 complete wells. [Recorded scores](../research/history.json) · [Experiment protocols and commands](experiments.md)

| Experiment | Observed result | What another agent should change before retrying |
| --- | --- | --- |
| Threshold sweep alone | With the original 100-pixel minimum, thresholds 0.15, 0.25 and 0.35 scored 0.6263, 0.6270 and 0.6281 on development. | Recalibrate when the detector or its training changes. Keep the same-threshold control so a calibration change can be distinguished from a weight change. |
| Horizontal-flip averaging | At threshold 0.35, the fixed detector scored 0.6281. Adding flip averaging scored 0.6263 while requiring another inference pass. | Test a transformation only with a specific invariance hypothesis and measure its inference cost. |
| Generic junction splitting and greedy row tracking | The junction decoder scored 0.4428 against 0.6281 for the reference at 0.35. The row tracker scored 0.2584. They produced 7.75 and 10.97 spurious traces per window, respectively. Clean synthetic crossings had hidden the fragmentation on scans. | Require evidence that two real traces coexist before splitting an existing track. Include actual dashed, steep and crossing curves in development. |
| Chain ordering, shorter gap cap and shorter trace minimum | Against 0.6281 at threshold 0.35, ordering chains scored 0.6232, capping gaps at 500 rows scored 0.6144 and reducing the minimum to 65 pixels scored 0.6245. | Learn endpoint compatibility or test a new cue. Preserve steep moves and gaps supported by the training labels. |
| Weak-trace confidence filtering and mask hysteresis | At threshold 0.15, confidence filtering scored 0.6286 and hysteresis 0.6263 against 0.6263 for the original decoder. Neither established a full-well gain. | Identify a failure class that confidence separates from valid short traces, then test on a fresh cohort. |
| Partitioning the whole mask by ink color | On development **label masks**, matches increased, but spurious curves rose from 0.11 to 1.94 per window. Curve-PQ fell from 0.7796 to 0.7154. | The successful successor splits individual merged traces only when the two inks persist at different x positions across shared depths. Its label-mask diagnostic scored 0.8436. |
| Five-batch detector fine-tune | The pilot used 80 wells, zone-masked loss and two checkpoints. The selected 360-step model at 0.35 scored 0.3814 on 24 complete wells against 0.3954 for the incumbent at 0.15. The paired interval was −0.0335 to +0.0064. At 0.35 the original weights scored 0.3844. | A larger, controlled detector study is still open. Vary training coverage and loss masking separately, then test the candidate with the production decoder. |
| A fixed 75% embedding-detector / 25% project-detector probability blend | On three shared complete wells the blended maps scored 0.6867, against 0.7012 for the unmodified embedding pipeline. Two wells declined and one improved. The embedding vectors and graph settings were fixed. | Calibrate the two detectors on training data or demonstrate complementary errors before spending full-test compute on a blend. [Blend experiment](experiments.md#local-detector-blend) |
| Raising the embedding confidence floor to 0.95 everywhere | Development favored 0.95. On 24 separate wells it reduced Curve-PQ from 0.62498 to 0.60211 against the 0.80 control. Three wells lost all matches. | Preserve local curve coverage on low-confidence scans. A new rule needs a separately fixed cohort and a check for whole-well failures. [Calibration results](experiments.md#stricter-curve-confidence-calibration) |
| Prefer the color-aware decoder on highly colored scans | Across three predeclared color-richness cutoffs, all development scores (0.5391–0.6251) fell below 0.6464 for always choosing embeddings. | The reverse low-color rule also failed on a separate comparison. [Color routing study](experiments.md#choose-a-decoder-from-the-scans-ink-color) |
| Maximize the number of embedding gap links by joint endpoint assignment | On 24 complete wells Curve-PQ fell from 0.63797 to 0.63304. Spurious traces rose by 0.2502 per window. | Freeze the greedy control. A future assignment should model the cost of leaving each endpoint open and quantify false links and missed matches. [Full comparison](experiments.md#joint-assignment-of-endpoints-across-gaps) |
| Add spatially novel project curves to the embedding predictions | Eight additions across five of 24 wells recovered no matches. All five affected wells declined. | Revisit after developing a way to distinguish missing annotated curves from clutter. [Recovery study](experiments.md#recover-missing-curves-from-the-project-decoder) |
| Switch to the project decoder on very low-color scans | A development cutoff of 0.06663 switched two of 24 confirmation wells. Both declined. Mean Curve-PQ fell from 0.71606 to 0.71008. | A different selector needs observable evidence about likely model errors and a separate well-level comparison. [Color routing](experiments.md#choose-a-decoder-from-the-scans-ink-color) |
| Extend every embedding gap search from 300 to 600 rows | On the 21 outside-pool wells the paired change was +0.00147 with a 95% interval of −0.01450 to +0.01442. At the version 4 operating point the 600-row graph scored 0.66777 against 0.67034 at 300. | Keep 300 as the default. Test an evidence-based rule for individual long gaps before widening the search everywhere. [Independent replay](experiments.md#outside-pool-comparison-of-pruning-and-gap-length) |

Two interpretation errors are especially costly. The 0.9681 identity diagnostic read the training masks and cannot be reported as an RGB-model score. The 0.3954 detector control and 0.5252 decoder control came from different complete-well samples. Use within-cohort paired differences when assessing either change. [Selected production strategy](strategies.md)

Recalibrating the cutoff to 0.50 reduced matches on a separate holdout. Changing the graph foreground threshold, rescuing low-support curves and replacing Euclidean embedding distances also failed their selection or confirmation checks. The endpoint slope sign has a geometric justification, but its score change did not replicate outside the public feature pool. [Trials and decisions](experiments.md#additional-graph-and-classifier-experiments)

## Follow-up diagnosis and negative trials

The two neural refinements, learned edge ordering, thick-run centering, raw ink-color features, horizontal reflection, and maximum-depth branch selection failed to produce a repeatable whole-well gain. The latter gained 0.02524 on selection and lost 0.01598 on confirmation. Agreeing better on distant same-curve crops also brought distinct curves closer, so improvements in embedding loss alone did not select a new model. [Held-out scores and settings](experiments.md#models-and-alternatives-evaluated-on-the-mac)

Depth-local reconstruction and window pruning varied by cohort in this comparison. A later fresh 16-well audit favored them, and they scored 0.7369 as entry 59218588. Every later entry builds on that decoder. Use the frozen ranked decoder only to reproduce the second official entry. [Depth-local audit](decoder-research-report.md) [Paired 32-well comparison](experiments.md#curve-identity-and-local-filtering)

Adding a half-resolution view, restricting small-component absorption, and refining cross-depth identities with a distance-preservation loss did not earn promotion. Widening the touching-component threshold gave inconsistent effect sizes. The underlying final scorer and its per-window decomposition are the comparison criteria for future trials. [Last local comparisons](experiments.md#further-local-comparisons)

The RGB ridge test added 6 physically supported curves on 24 confirmation wells. Its mean Curve-PQ change was -0.00021, with interval -0.00061 to +0.00000. The added ridges recovered no matches on confirmation. Retain the frozen model. [Missed-curve audit](experiments.md#follow-the-missed-annotations)

## Routing section pruning by scan dimensions and compression

The ridge model enabled pruning on every evaluation well across three comparisons. It gained zero over the fixed policy. Perfect hindsight could add at most 0.00570 on the 32-well replay. [Design and measured ceiling](decoder-research-report.md)

## Well-level routing between ConvNeXt v2 and HRNet-W32

| Approach | Why it stopped | Evidence needed to revisit |
| --- | --- | --- |
| Pick ConvNeXt v2 or HRNet-W32 per well with a label-free rule | Label-chosen best-of-two over the deployed replay is +0.01007 (0.78084 to 0.79091), but HRNet wins by more than 0.02 on 9 of 60 wells and loses by more than 0.02 on 22, and five wells carry 0.00666 of the gain. A label-free router has to find the 9 while avoiding the 22. Both models are below 0.60 on the same 14 wells. | A per-well predictor with held-out AUROC well above 0.7 for "HRNet wins by more than 0.02" on at least 20 wells, or evidence of complementarity from pixel-level fusion. [Phase 0 and 1](untested-levers-phase0-1.md) |

## Pixel-level ConvNeXt v2 plus HRNet-W32 fusion

| Approach | Why it stopped | Evidence needed to revisit |
| --- | --- | --- |
| Blend ConvNeXt and HRNet foreground logits and concatenate embeddings before the frozen graph decoder | On `calib_60` the best of six pre-declared grid cells scored 0.771375 out of fold against 0.767030 for ConvNeXt alone (+0.00435, CI [-0.0086, +0.0182]). Five wells carry 59% of the gain; without them the mean is -0.0059. Test-time cost is 40 to 100 hours of local compute. | A fused variant at least +0.01 over ConvNeXt alone that holds after removing the top five wells, or a model that is stronger than both on the 14 wells where both score below 0.60. [Phase 0 and 1](untested-levers-phase0-1.md) |

## Per-trace cleanup inside router windows

| Approach | Why it stopped | Evidence needed to revisit |
| --- | --- | --- |
| Remove unmatched Curve2Former curves inside router-chosen windows | Label-assisted ceiling over `calib_60` lifts the gated router from +0.03196 to +0.03697 (+0.0050). 511 of 5,247 Curve2Former curves in those windows are unmatched. A real verifier would capture only a fraction and can delete true curves. Remaining headroom is mostly mislocated or merged curves, not false extras. Codex recovery-edit/veto overlaps the same wells (92% of its gain) and does not stack with the router. | A deployable per-curve rule that recovers most of the +0.005 ceiling with zero added misses on held-out wells, or a fix for mislocated/merged traces instead. [Router replay](router-test-assembly.md#local-curve2former-replay-and-cleanup-ceiling-dec-7) |

## Path to 0.8001 from the crowding router (7 Dec 2026)

| Approach | Why it stopped | Evidence needed to revisit |
| --- | --- | --- |
| Stack Codex veto / wide-query on router-base windows | Residual over ungated router on `calib_60` is +0.000228 (veto) / +0.000005 (one-edit); oracle among cached windows ≤ +0.000628 | A new edit family whose residual on base-selected windows clears +0.0035 with extras ≤ 0. [Consult](../runs/untested-levers-2026-12/codex-consult/track1-result.json) |
| Soften router thr into [0.02,0.03) on high-mean RGB wells | Additive policy changes only 1 test window | Evidence that a wider band changes ≥50 test wells with sealed paired Δ ≥ +0.0035. [Coverage](../runs/untested-levers-2026-12/codex-consult/track2-additive-coverage.json) |
| Non-RGB specialist among stored experts | Best-of 59453002/bare/legacy on 7 calib non-RGB wells prices to +0.00134 under the test mix (< +0.0023); fixed expert per mode is negative | A new expert that lifts mono wells without hurting palette, with leave-one-out feasibility ≥ +0.0023. [Ceiling](../runs/untested-levers-2026-12/codex-consult/track3-ceiling.json) |
| Prediction-only depth-2 legacy selector on recurring zero-match windows | Overlap check OK (53/60 wells with +legacyΔ and emit≥1 vs ungated 59474961). Calib LOWO falsifier eq60 **+0.000879** ≪ +0.0035; 3 improved wells; max share 0.80 on `dd7da201`. Cannot promote (calib-only fit). | Non-calib OOF legacy+incumbent window scores plus a selector that clears +0.0035 / ≥3 wells / ≤50% share under true held-out fit. [Falsifier](../runs/untested-levers-2026-12/codex-consult/failures-legacy-selector-falsifier.json) |
| Ensemble CN-graph window oracle → depth-2 pred-only selector | Window oracle vs ungated 59474961 **+0.01092** eq60 (47 wells, max share 0.42) clears gates, but LOWO stitched selector **−0.00279** (ink+mask features; max share 0.85 on `dd7da201`). Always-CN −0.073. | A prediction-only gate that retains most of the +0.0109 oracle without concentrating on one well; non-calib confirmation before submit. [Ceiling](../runs/untested-levers-2026-12/codex-consult/cn-graph-expert/ceiling.json) · [Falsifier](../runs/untested-levers-2026-12/codex-consult/cn-graph-expert/selector-falsifier.json) |
| Overnight witness CN + blind cue screen | Witness LOWO abstains (eq60 0); best blind cue agr_cn−agr_inc 8/12 < 10/12 advance bar | A cue that separates oracle+/− in ≥10/12 blinded pairs then clears +0.0035 LOWO stitch. [Report](../runs/untested-levers-2026-12/codex-consult/overnight/REPORT.md) |
| Mirrored Curve2Former (horizontal flip) on C2F windows | Oracle eq60 **+0.000886** (2 wells; max share 0.57); 28/590 windows prefer mirror | A mirror/TTA variant with eq60 ≥+0.0035, ≥3 wells, ≤50% share. [Report](../runs/untested-levers-2026-12/codex-consult/overnight-mirror-c2f/REPORT.md) |
| HRNet add-one unmatched (mean map2 confidence) | Label-assisted ceiling **+0.009645** (27 wells, share 0.334) but LOWO map2 cutoff **−0.000045** (abstain). Residual map2 (3px suppress incumbent) ceiling **+0.002415** < +0.0035 | A prediction-only accept rule that keeps most of the +0.0096 add-one oracle under LOWO stitch, or a residual expert ≥+0.0035. [Report](../runs/untested-levers-2026-12/codex-consult/hr-addone/REPORT.md) · [Residual](../runs/untested-levers-2026-12/codex-consult/hr-residual/REPORT.md) |
| 11-row median smooth of ungated 59474961 polylines | eq60 **−0.0663** vs incumbent; 7 improved wells; share 0.50 | A geometry edit with eq60 ≥+0.0035 that does not break depth-local matching. [Report](../runs/untested-levers-2026-12/codex-consult/median-smooth/REPORT.md) |
| Drop unmatched C2F extras by ink-under-curve occupancy | Matched/unmatched ink means 0.829 vs 0.754 with heavy overlap (matched p10 0.65 > unmatched p90 need). LOWO eq60 **+0.000040**; fixed thr≤0.50 peaks at **+0.000051**; max share 0.58–0.67. Gates fail (+0.0035 / share≤0.5). | A verifier that separates the 511 unmatched curves without deleting matches, or a mislocation/merge fix instead of extra-drop. [Report](../runs/untested-levers-2026-12/codex-consult/viz-ink-cleanup/REPORT.md) |
| Lateral darkest-pixel ridge snap (+ dual-ink split) on ungated router | Aborted after 3 wells: snap_r5_c12 Δ ≈ −0.01/well; ink_split 0/−0.02; naive row-nearest-GT oracle collapses scores. | A match-aware lateral corrector with identity-safe targets, or evidence mid-F pairs need ≤few-px x fix. [Report](../runs/untested-levers-2026-12/codex-consult/viz-ridge-snap/REPORT.md) |
| Drop near-horizontal C2F extras by mean \|Δx/Δy\| | Cohort slope sep weak (matched 0.94 vs unmatched 1.32; unmatched p50 0.87). LOWO eq60 **−0.000041**; best fixed thr=6 **+0.000028**, share 0.65. | A local horizontal-run detector (not whole-curve mean slope), or abandon extra-drop for mislocated/merged fixes. [Report](../runs/untested-levers-2026-12/codex-consult/viz-horiz-junk/REPORT.md) |
| CN-graph agreement gate (low frac_cn_outside / ink_uncovered) | All pred-only grid cells ≤ **−0.012** eq60. Label-assisted `inc_pq<0.5` ∧ `out≤0.15` is **+0.018** / share 0.33 in-sample but leaks labels. Pred-only weak-inc proxies (n_inc, frac_inc_outside) yield **0** positive cells. | A prediction-only stand-in for weak incumbent windows that recovers the +0.018 label rule under LOWO. [Report](../runs/untested-levers-2026-12/codex-consult/viz-cn-agree/REPORT.md) |
| Overnight CNN/GNN CN-window selector (vote CNN + emb MLP + GNN-lite) | Best LOWO **−0.00399** (CNN `pred_inc_pq` weak-inc; corr +0.525). Fuse CNN−0.160, emb MLP−0.092, GNN-lite−0.049. Gates fail. No submit (also no test ensemble fields). | Higher-AUC weak-inc classifier that clears +0.0035 LOWO, then test CN field decode. [Report](../runs/untested-levers-2026-12/codex-consult/overnight-cnn-gnn/REPORT.md) |
| Overnight wave2 binary weak-inc CNN + wave3 HGB | Wave2 weak AUC **0.710** but LOWO **−0.117** (0 improved). Wave3 HistGBM LOWO **−0.067** (7 improved / 13 worsened, share 0.85). No submit. | A selector whose LOWO stitch is positive with share≤0.5; test CN ensemble required before any upload. [Report](../runs/untested-levers-2026-12/codex-consult/overnight-cnn-gnn/REPORT.md) |
| Structure-tensor / Frangi / rail / morph-residual / ridge-contrast filters on C2F extras | Best fixed rail≤0.15 eq60 **+0.00002**; LOWO **−0.00037**, 0 improved. Orientation and Frangi thresholds were identity on calib_60. | A mislocation/merge image cue, not another extra-drop verifier. [Report](../runs/untested-levers-2026-12/codex-consult/imgrec-untried/REPORT.md) |
| Orientation-gated lateral ridge snap | Stopped after 15/60 wells: every radius/align setting negative on every well; best partial mean **−0.0043** (r=2). | A snap that preserves match identity; unconstrained or orientation-gated lateral moves break Curve-PQ. [Report](../runs/untested-levers-2026-12/codex-consult/imgrec-untried/ORIENT_SNAP.md) |

## Phase 4B Curve2Former v2 on 8 December

**The completed comparison failed all six gates.** On `internal_dev_32` the 60-step MPS decoder pilot scored 0.52339 against 0.59325 for Phase 4A. Crowded PQ fell from 0.55789 to 0.49482 and gap retention fell from 0.71524 to 0.61563. This is evidence about the tested pilot. The earlier funding rejection, memory error and non-finite loss did not measure model quality. Do not scale this configuration on the basis of the four-window fit check.

<details>
<summary>Original incident records, tracebacks and measured gates</summary>

These notes preserve the original operational proposals. Current work is Mac-only.

### Remote job rejected before training

- Hypothesis: Stage1 matched-budget / CUDA fit-check on Runpod EU-RO-1 + frdqygv5fj
- Root cause: Runpod prepaid balanceAmount=-0.0229; queued pod cmxeft3kj00epw56t4odzh7q3 FAILED INSUFFICIENT_BALANCE. Local Stage0/0.5/0b complete; Stage2 verified-only manifest=2272 written. Baseline 4A-on-internal_dev_32 running on MPS.
- Do NOT repeat: Do not claim Stage1 pass or public score without funded CUDA run and frozen internal_dev baselines
- Revisit when: Prepaid balance > $5 and EU-RO-1 RTX PRO 4500 (or ≤$0.80/hr) + volume frdqygv5fj available
- Metrics: `{"balanceAmount": -0.0229251427, "stage2_verified_train_wells": 2272, "nms": "OFF"}`


### MPS fit-check memory failure

- Hypothesis: Crowded 4-window fit-check
- Root cause: OutOfMemoryError('MPS command buffer execution failed: Insufficient Memory (00000008:kIOGPUCommandBufferCallbackErrorOutOfMemory). This error may have been asynchronously reported, so the stack trace below might be incorrect.')
- Do NOT repeat: See traceback; do not ignore NaN/assert during fit-check
- Revisit when: Fix crash then rerun fit-check
- Metrics: `{"traceback": "Traceback (most recent call last):\n  File \"/Volumes/pics/kaggle/oil/runs/phase4b_curve2former/gate.py\", line 176, in run\n    x, valid, mask, rows = batch(samples[i], dev)\n                           ~~~~~^^^^^^^^^^^^^^^^^\n  File \"/Volumes/pics/kaggle/oil/runs/phase4b_curve2former/gate.py\", line 57, in batch\n    x = torch.from_numpy(im).to(dev).permute(2, 0, 1)[None].float() / 255\n        ~~~~~~~~~~~~~~~~~~~~~~~^^^^^\ntorch.OutOfMemoryError: MPS command buffer execution failed: Insufficient Memory (00000008:kIOGPUCommandBufferCallbackErrorOutOfMemory). This error may have been asynchronously reported, so the stack trace below might be incorrect.\n"}`


> Clarification (same day): the Stage1 fit-check `DEAD_END` above was **MPS OOM on Mac**, not a research rejection of repulsion/v2. CUDA Stage1 remains required; balance was negative so the fit-check could not be rerun on Runpod.


### MPS non-finite loss at step 27

- Hypothesis: Matched-budget Stage1 MPS run
- Root cause: RuntimeError('non-finite loss at step=27 loss=nan')
- Do NOT repeat: Do not ignore non-finite loss / assert during Stage1 FT
- Revisit when: CUDA Stage1 with stable repulsion FT
- Metrics: `{"traceback": "Traceback (most recent call last):\n  File \"/Volumes/pics/kaggle/oil/runs/phase4b_curve2former/stage1_mps.py\", line 217, in <module>\n    main()\n    ~~~~^^\n  File \"/Volumes/pics/kaggle/oil/runs/phase4b_curve2former/stage1_mps.py\", line 140, in main\n    loss = train_batch(net, opt, samples[(step - 1) % len(samples)], dev, step)\n  File \"/Volumes/pics/kaggle/oil/runs/phase4b_curve2former/stage1_mps.py\", line 97, in train_batch\n    raise RuntimeError(f'non-finite loss at step={step} loss={loss}')\nRuntimeError: non-finite loss at step=27 loss=nan\n"}`


### Completed 60-step comparison

- Hypothesis: Matched-budget v2 vs 4A on internal_dev_32 (MPS decoder FT)
- Root cause: {"overall": false, "sparse_extra": false, "crowded": false, "non_1700": false, "gap": false, "collapses": false}
- Do NOT repeat: Do not scale shards when Stage1 matched-budget gates fail
- Revisit when: CUDA matched-budget with longer FT clears all gates on frozen internal_dev_32
- Metrics: `{"candidate": {"overall_pq": 0.5233866475400384, "crowded_pq": 0.49481749801366853, "sparse_pq": 0.5519557970664081, "non_1700_pq": 0.4749122397341307, "sparse_extra": 0.9457362934025337, "gap_retention": 0.6156275746283573}, "baseline": {"overall_pq": 0.5932483231189859, "crowded_pq": 0.5578866965786874, "sparse_pq": 0.6286099496592844, "non_1700_pq": 0.5300335234048843, "sparse_extra": 0.9082104802550017, "gap_retention": 0.7152357961108571}, "gates": {"overall": false, "sparse_extra": false, "crowded": false, "non_1700": false, "gap": false, "collapses": false}, "passed": false, "ft_steps": 60, "device": "mps", "mode": "mps_decoder_ft_repulsion"}`

</details>
