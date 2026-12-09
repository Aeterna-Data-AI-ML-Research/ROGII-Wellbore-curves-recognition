# Dead ends and conditions for revisiting them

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


## Phase 4B Curve2Former v2 · 2026-12-08 · DEAD_END

- Hypothesis: Stage1 matched-budget / CUDA fit-check on Runpod EU-RO-1 + frdqygv5fj
- Root cause: Runpod prepaid balanceAmount=-0.0229; queued pod cmxeft3kj00epw56t4odzh7q3 FAILED INSUFFICIENT_BALANCE. Local Stage0/0.5/0b complete; Stage2 verified-only manifest=2272 written. Baseline 4A-on-internal_dev_32 running on MPS.
- Do NOT repeat: Do not claim Stage1 pass or public score without funded CUDA run and frozen internal_dev baselines
- Revisit when: Prepaid balance > $5 and EU-RO-1 RTX PRO 4500 (or ≤$0.80/hr) + volume frdqygv5fj available
- Metrics: `{"balanceAmount": -0.0229251427, "stage2_verified_train_wells": 2272, "nms": "OFF"}`


## Phase 4B Curve2Former v2 · 2026-12-08 · DEAD_END

- Hypothesis: Crowded 4-window fit-check
- Root cause: OutOfMemoryError('MPS command buffer execution failed: Insufficient Memory (00000008:kIOGPUCommandBufferCallbackErrorOutOfMemory). This error may have been asynchronously reported, so the stack trace below might be incorrect.')
- Do NOT repeat: See traceback; do not ignore NaN/assert during fit-check
- Revisit when: Fix crash then rerun fit-check
- Metrics: `{"traceback": "Traceback (most recent call last):\n  File \"/Volumes/pics/kaggle/oil/runs/phase4b_curve2former/gate.py\", line 176, in run\n    x, valid, mask, rows = batch(samples[i], dev)\n                           ~~~~~^^^^^^^^^^^^^^^^^\n  File \"/Volumes/pics/kaggle/oil/runs/phase4b_curve2former/gate.py\", line 57, in batch\n    x = torch.from_numpy(im).to(dev).permute(2, 0, 1)[None].float() / 255\n        ~~~~~~~~~~~~~~~~~~~~~~~^^^^^\ntorch.OutOfMemoryError: MPS command buffer execution failed: Insufficient Memory (00000008:kIOGPUCommandBufferCallbackErrorOutOfMemory). This error may have been asynchronously reported, so the stack trace below might be incorrect.\n"}`


> Clarification (same day): the Stage1 fit-check `DEAD_END` above was **MPS OOM on Mac**, not a research rejection of repulsion/v2. CUDA Stage1 remains required; balance was negative so the fit-check could not be rerun on Runpod.


## Phase 4B Curve2Former v2 · 2026-12-08 · DEAD_END

- Hypothesis: Matched-budget Stage1 MPS run
- Root cause: RuntimeError('non-finite loss at step=27 loss=nan')
- Do NOT repeat: Do not ignore non-finite loss / assert during Stage1 FT
- Revisit when: CUDA Stage1 with stable repulsion FT
- Metrics: `{"traceback": "Traceback (most recent call last):\n  File \"/Volumes/pics/kaggle/oil/runs/phase4b_curve2former/stage1_mps.py\", line 217, in <module>\n    main()\n    ~~~~^^\n  File \"/Volumes/pics/kaggle/oil/runs/phase4b_curve2former/stage1_mps.py\", line 140, in main\n    loss = train_batch(net, opt, samples[(step - 1) % len(samples)], dev, step)\n  File \"/Volumes/pics/kaggle/oil/runs/phase4b_curve2former/stage1_mps.py\", line 97, in train_batch\n    raise RuntimeError(f'non-finite loss at step={step} loss={loss}')\nRuntimeError: non-finite loss at step=27 loss=nan\n"}`


## Phase 4B Curve2Former v2 · 2026-12-08 · DEAD_END

- Hypothesis: Matched-budget v2 vs 4A on internal_dev_32 (MPS decoder FT)
- Root cause: {"overall": false, "sparse_extra": false, "crowded": false, "non_1700": false, "gap": false, "collapses": false}
- Do NOT repeat: Do not scale shards when Stage1 matched-budget gates fail
- Revisit when: CUDA matched-budget with longer FT clears all gates on frozen internal_dev_32
- Metrics: `{"candidate": {"overall_pq": 0.5233866475400384, "crowded_pq": 0.49481749801366853, "sparse_pq": 0.5519557970664081, "non_1700_pq": 0.4749122397341307, "sparse_extra": 0.9457362934025337, "gap_retention": 0.6156275746283573}, "baseline": {"overall_pq": 0.5932483231189859, "crowded_pq": 0.5578866965786874, "sparse_pq": 0.6286099496592844, "non_1700_pq": 0.5300335234048843, "sparse_extra": 0.9082104802550017, "gap_retention": 0.7152357961108571}, "gates": {"overall": false, "sparse_extra": false, "crowded": false, "non_1700": false, "gap": false, "collapses": false}, "passed": false, "ft_steps": 60, "device": "mps", "mode": "mps_decoder_ft_repulsion"}`
