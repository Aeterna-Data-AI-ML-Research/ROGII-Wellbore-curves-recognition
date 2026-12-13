# Project handoff

## Current baseline and submission decision

**13 December 2026 · through ROG39.** The best recorded public score is **0.7996**, from [ROG39](rog39-router-plus-repairs.md) (entry 59778450). It combines ROG37 routing with ROG07 repairs. ROG05, ROG07 and ROG37 each scored 0.7987. [ROG37](rog37-38-router-scaleup.md) refits the crowding router on 283 wells. ROG07 retained the six ROG02 recoveries with zero local increases in false traces. ROG05 added four. Keep entry **59474961** as the paired research control. It scored **0.7978 public**, **0.809113 on calib_60** and **0.806287 on the other 55**. The other 55 are a subset of the 60. [Public comparison](rog-public-score-audit.md) · [Archive verification](rog05-07-kaggle.md)

**ROG37 and ROG39 are the only label-free candidates that passed the submission gate.** Both were submitted with approval. ROG05–07 were explicitly authorized public probes. ROG08–30 remained local. The [ROG31 split oracle](rog31-fused-path-oracle.md) gained +0.004223 on 60 wells. [ROG32](rog32-fragment-oracle.md) added complementary fragments and reached +0.007670 on the 60 and +0.007341 on the other 55. Both used labels to choose repairs. [ROG33](rog33-duplicate-assignment.md) trained an independent detector for graph and optical additions. It lost 0.014194 on the 60 with 367 new false traces. No submission followed.

[ROG34](rog34-fragment-selector.md) trained on full routed wells and selected 146 fragment repairs. It scored 0.809041 (-0.000072) on the 60 and 0.806269 (-0.000018) on the other 55. It added five false traces locally. Only the partial probe with eight changed test wells was submitted. Entry 59755275 (complete) scored 0.7978 publicly.

[ROG35](rog35-joint-shortlist.md) retained five alternatives per event and tested compatible pairs. Its label-assisted replay reached 0.816165 on the 60 (+0.007052) and 0.812872 on the other 55 (+0.006585). These results measure headroom. ROG35 has no submission score.

| To answer | Start here |
| --- | --- |
| Which approaches transferred to Kaggle, and which signal is worth keeping? | [Strategies and next experiment](strategies.md) |
| Which approaches failed, against which baseline, and why? | [Dead ends and retry criteria](dead-ends.md) |
| Where are the paired scores and experiment IDs? | [Top scores and estimates](rog-scorecard.md), [all ROG IDs](submission-candidates.md) and [experiment index](experiments.md#research-index-through-rog36) |
| What can be evaluated next? | [Validation protocol](strategies.md#validation-protocol) and [cohort history](router-test-assembly.md#sealed-cohort-unsealing-started-7-december-2026) |

The next unused ID is ROG40. Check the register before reserving a new experiment. ROG36’s learned joint selector kept every original curve. The local scores remained 0.809113 on all 60 wells and 0.806287 on the other 55. [ROG36 report](rog36-joint-selector.md)

## Scored entries

| Entry | Submission | Public Curve-PQ | Model | Record |
| --- | ---: | ---: | --- | --- |
| 1 | 59178334 | 0.4454 | Organizer U-Net with color-aware split | [First entry](#first-leaderboard-entry) |
| 2 | 59201185 | 0.6818 | Pixel embeddings, 300-row graph, ranked pruning | [Second entry](#second-leaderboard-entry) |
| 3 | 59218588 | 0.7369 | Depth-local 6,400-row sections, merge guard, section classifier | [Decoder audit](decoder-research-report.md) |
| 4 | 59219448 | 0.7404 | Entry 3 with nonlinear section pruning | [Top-five research](top-five-research.md#final-official-scores) |
| 5 | 59235683 | 0.7521 | Entry 4 with centerline voting | [Centerline voting](top-five-research.md#centerline-voting-follow-up) |
| 6 | 59253722 | 0.7535 | Entry 5 with continuity-neighbor links and optical gap join | [False ink and curve identity](false-ink-and-curve-identity.md) |
| 7 | 59322094 | 0.7771 | Standalone ConvNeXt v2 | [Scored ConvNeXt](track-a-b-report.md#official-public-result) |
| 8 | 59383207 | 0.6426 | Standalone Curve2Former | [Training and scored pilot](phase4a1-submission-report.md) |
| 9 | 59388180 | 0.7771 | ConvNeXt v2 with Curve2Former filling gaps in existing traces | [Hybrid verification](curve2former-hybrid-report.md) |
| 10 | 59390142 | 0.7783 | ConvNeXt v2 with selected whole traces from entry 59253722 | [Recovery validation and submission](convnext-edit-study.md) |
| 11 | 59453002 | 0.7805 | ConvNeXt v2 with Curve2Former same-track fragment merges | [Fragment merge and scoring](convnext-missing-curves.md) |
| 12 | 59474961 | 0.7978 | Entry 11 with Curve2Former windows chosen by the crowding router | [Router build and result](router-test-assembly.md) |
| 13 | 59476717 | 0.7963 | Entry 12 gated to RGB/RGBA scans and wells with mean predicted gain at least 0.124 (80 wells) | [Guarded variant](router-test-assembly.md#guarded-variant-7-december-2026-entry-59476717) |
| 14 | 59733235 | 0.7987 | ROG05 learned visibility and match veto | [Local replay](rog05-replacement-veto.md) |
| 15 | 59733245 | 0.7987 | ROG07 ink and track support for rejected edits | [Local replay](rog07-match-recovery.md) |
| 16 | 59733404 | 0.7985 | ROG06 direct scoring visibility guard | [Local replay](rog06-visibility-guard.md) |
| 17 | 59755275 | 0.7978 | ROG34 partial probe with eight changed test wells | [Official result](rog34-fragment-selector.md#authorized-scoring-probe) |
| 18 | 59762119 | 0.7987 | ROG37 crowding router refit on 283 wells | [Router scale-up](rog37-38-router-scaleup.md) |
| 19 | 59778450 | **0.7996** | ROG39 ROG37 routing with ROG07 curve repairs | [Router plus repairs](rog39-router-plus-repairs.md) |

The table follows submission time for distinct model entries. Repeat uploads of 59474961 under IDs 59529036 and 59529144 reproduced 0.7978 and are recorded in the [router audit](router-test-assembly.md). The experiment IDs follow research order. [Public scores and archive hashes](rog05-07-kaggle.md) · [Kaggle submission history](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/submissions)

The compact archive verification (59319834) ended in a parser error and received no score. Run artifacts and receipts are stored under the Git-ignored `runs/` directory on the project volume. [Compact control audit](phase4-gm-fork-audit.md#competition-readback)

## False ink and curve identity

The remaining sections preserve earlier decisions, commands and dated leaderboard snapshots. Use the current comparison and gate above for new work.

The 0.7535 decoder supplies the donor curves used by entry 59390142. Its December 2 audit records how continuity links and optical gap joining changed curve identity. [Donor model](false-ink-and-curve-identity.md)

<!-- top-five-study -->
## December 1 competition update

When this update was written, the best official entry was centerline voting at 0.7521, rank 76 of 223. Fifth scored 0.8922. The frozen nonlinear pruning model changed Curve-PQ by +0.00362 versus the logistic filter on 40 previously unused wells (paired 95% interval +0.00083 to +0.00643). The separate dual-tracer audit did not qualify either method for submission. The 440-well instance tracer changed Curve-PQ by +0.01814 versus nonlinear pruning on 32 other wells. Centerline voting gained +0.01487 on 44 unused wells across all 11 earlier batches. The 11:18 UTC snapshot put fifth at 0.8920. [Detailed research report](top-five-research.md)
<!-- end top-five-study -->

Submission 59201185 earned 0.6818 public Curve-PQ, rank 89 of 206 in the saved snapshot. The second entry improved on the first by 0.2364. [Scored entries and archive](#second-leaderboard-entry) · [Where the score is lost](experiments.md#where-the-score-is-lost)

The first leaderboard entry uses the published U-Net and the color-aware decoder at model commit `2f1e0569574df0291ffda99996c1836f76c52232`. For that model, the complete-well validation showed a paired gain of **+0.0288 Curve-PQ** on 24 complete wells. Its first official public score is **0.4454 Curve-PQ**. [Model commit](https://github.com/Aeterna-Data-AI-ML-Research/ROGII-Wellbore-curves-recognition/commit/2f1e0569574df0291ffda99996c1836f76c52232)

## Reference guides

| Guide | Where to start |
| --- | --- |
| [Contest, rules and URLs](competition.md) | Objective, scoring, deadlines, permitted data use, submission limits and official sources. |
| [Strategies](strategies.md) | Production settings, evidence for adoption, validation cohorts and the next experiments. |
| [Dead ends](dead-ends.md) | Rejected variants, their controls and the evidence needed to revisit them. |
| [Data and setup](data.md) | Inputs, environment, checkpoint retrieval and the original benchmark. |
| [Experiment log](experiments.md) | Detailed tables, paired intervals and commands for reproducing each study. |
| [Untested levers, Phase 0 and 1](untested-levers-phase0-1.md) | Public score of 59453002 (0.7805), parity, Metal GPU timing, test archive format audit, image-mode weights, the first ceilings and the pixel-level fusion measurement (no-go). |
| [Crowding router, test-time assembly](router-test-assembly.md) | Reduced geometry-only router, entries 59474961 / 59476717, Metal Curve2Former replay, cleanup ceiling and sealed-cohort unsealing. |
| [Oracle veto expansion](oracle-veto-expansion.md) | Codex expanded-oracle assignment veto on the 59453002 replay; local only, gate not met. |
| [Assignment veto](assignment-veto.md) | Earlier assignment-veto study on the same control. |
| [Displacement-aware selection](displacement-aware-selection.md) | Displacement features for edit selection. |
| [Wide-query selection](wide-query-selection.md) | Wider raw Query pool selection diagnostics. |

## First leaderboard entry

**Kaggle public Curve-PQ 0.4454, submission 59178334, status complete.** Submitted at 22:50 UTC on 30 November 2026. Kaggle finished the frozen version 3 GPU inference and accepted the resulting ZIP. Its only member is `submission.csv`, with 1,000 distinct test IDs in sample order. There are 999 nonempty predictions and one empty list. The submitted ZIP is 282,764,767 bytes with SHA-256 `c33b554747d37d5a7538a93dfd8450c5857b79efe02857a0353ad6648270bd07`. The local complete-well validation score for this decoder was 0.55398. [Private inference notebook, account access required](https://www.kaggle.com/code/moranzavdi/rogii-first-score-baseline) · [Official submission history](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/submissions)

The completed cloud run used the organizer’s **test and tools dataset** and published checkpoint. A local run can resume from individually validated well predictions. The submitting process accepts a completed archive from either path, checks its single CSV, headers and all 1,000 IDs in sample order, then records an upload attempt before it calls Kaggle. A normal notebook run by itself does not create a leaderboard entry.

### Continuing on the existing checkout

The hourly monitor found one matching completed entry, recorded Kaggle’s result and exited. The duplicate local inference stopped after the hosted archive passed verification. Run artifacts and receipts are Git-ignored under `runs/first-submission/`. Use the official history to verify an earlier entry before retrying any upload.

| Artifact | What it establishes |
| --- | --- |
| `local-wells/<id>.json.gz` | The local decoder completed and validated this well. A partial cache is normal during inference. |
| `submission.csv.zip` or `local-submission.csv.zip` in the run directory | A cloud or local producer completed the full archive. |
| `upload-attempt.json` | The submitting process claimed this entry. Check the official history before any recovery upload. |
| `receipt.json` | Kaggle’s submission ID, status and reported score, plus archive hash and model commit. For a scored result, use a completed receipt and confirm it against Kaggle. |

A fresh checkout can reproduce inference with the public checkpoint and both test folders using `python -m research.submit_file --device cuda`, or `--device mps` on Apple silicon. That command writes `runs/submission.csv.zip`. It only generates the file. [Production writer](../research/submit_file.py) · [Input layout](data.md)

## Evidence behind the second entry

Entry two used the published pixel-embedding checkpoint, 300-row graph links and version 5 ranked pruning. Later entries replaced the whole-scan graph with the depth-local decoder listed in the table above. The filter removes low-scoring curves while preserving at least 80% of the estimated depth coverage. The official first entry used the earlier color-aware U-Net. [Ranked filter](../research/embedding_filter.py) · [Fitted parameters](../research/embedding_validity.json)

| Check | Paired complete-well result | Interpretation |
| --- | --- | --- |
| 21 wells outside the public embedding feature set | First-submission model 0.56856, version 4 pruning 0.67034, ranked pruning **0.70933** | Ranked pruning gained **0.14077** over the submitted model. The 95% paired interval was **+0.06731 to +0.21896**. These were historical project wells. |
| 27 public-feature wells excluded from classifier fitting and cutoff selection | Version 4 pruning 0.75556, ranked pruning **0.78305** | Six improved and 21 tied. Each of these wells had a historical project score. |
| 24-well hosted comparison | Original project decoder 0.43772, raw public embeddings **0.71069** | The learned curve identities accounted for most of this gain. |

The 600-row gap, joint endpoint assignment, adding extra project curves and switching decoders on lightly colored scans did not earn a change to that configuration. The study record includes matched, missed and spurious counts alongside paired intervals. [21-well comparison](experiments.md#outside-pool-comparison-of-pruning-and-gap-length) · [27-well confirmation](experiments.md#rank-curve-removals-within-a-depth-coverage-budget) · [Hosted comparison](experiments.md#predeclared-24-well-embedding-comparison) · [Dead ends](dead-ends.md)

**Fresh validation completed.** The 24 reserved wells scored **0.44636** with the first-submission model and **0.72400** with ranked pruning. The candidate won 21 of 24 wells. A later 32-well audit left 195 batch-12 wells unallocated. After the December audits, 35 remain. [Paired results and error counts](experiments.md#second-entry-and-previously-unused-validation-wells) · [Cohort ledger](validation-cohorts.json)

Notebook releases 1–7 preserve the experiments, fitted parameters and official entry. The default quick profile checks execution. Use complete held-out wells to choose model changes. [Notebook](../notebooks/01_curve_pq_benchmark.ipynb) · [Machine-readable history](../research/history.json) · [Public Kaggle benchmark](https://www.kaggle.com/code/moranzavdi/rogii-curve-pq-validation-benchmark)

### Continue the local research

The same two submitted models scored 0.43082 and 0.70091 across 56 paired validation wells. On 32 previously unused wells, the experimental guard and window filter scored 0.69251 against 0.68359 for entry two. The interval for that gain includes zero. Study plans, signed per-well metrics and executable local scripts are under `runs/second-submission/` on the shared volume. Use the cohort ledger before sampling. [Evidence and trial outcomes](experiments.md#paired-evidence-across-56-evaluation-wells) · [Next experiments](strategies.md#decision-after-the-independent-32-well-audit) · [Failed approaches](dead-ends.md#follow-up-diagnosis-and-negative-trials)

## Second leaderboard entry

**Public Curve-PQ 0.6818, entry 59201185.** The first entry scored 0.4454. In the pre-upload and post-score snapshots, the public positions were 152/203 and 89/206. Reproduce this model with Simon Makumi's frozen checkpoint, 300-row links and ranked pruning. The optional research variant has local evidence only. [Receipts and archive](experiments.md#second-official-kaggle-result) · [Setup](data.md#reproduce-the-second-embedding-entry) · [Official leaderboard](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/leaderboard)

## Follow-up decoder audit

A prospective 16-well comparison and a 77-well pruning-policy replay are documented in the [research report](decoder-research-report.md).
