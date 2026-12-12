# Public score audit · 12 December 2026

## Official results

| Candidate | Kaggle entry | Public Curve-PQ | Gain vs 59474961 | Local gain on calib_60 | Local gain on the other 55 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Control | 59474961 | 0.7978 | — | — | — |
| ROG05 | 59733235 | 0.7987 | +0.0009 | +0.000819 | +0.000844 |
| ROG06 | 59733404 | 0.7985 | +0.0007 | +0.000882 | +0.000954 |
| ROG07 | 59733245 | 0.7987 | +0.0009 | +0.000960 | +0.001018 |

Kaggle reported all three submissions complete. The two top results tie at the displayed precision. Fifth place was **0.9068** at this read, a gap of **0.1081** from the best score in this comparison. [Kaggle submissions](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/submissions) · [Public leaderboard](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/leaderboard)

## What limited the increase

The public gains were within 0.0002 of the observed paired calib_60 gains. Every archive had 1,000 rows in sample-submission order and passed the official parser. Test-entry implementation also reproduced all four scorer components for the three frozen policies on eight calibration wells. The checks support a small, real transfer of the measured gains. Public aggregate results cannot establish which test wells improved or regressed. [Submission verification](rog05-07-kaggle.md)

All three policies draw edits from the same ROG02 nomination list. The test archives changed 522 wells for ROG05, 392 for ROG06 and 406 for ROG07. ROG07 applied 1,823 edits across a pipeline with 39,259 test windows. ROG06 and ROG07 produced identical curve cells on 895 of 1,000 wells. ROG05 and ROG07 differed on 309 wells despite the same displayed score. The archives kept the submitted baseline on 53 wells whose earlier recovery records lacked exact protected window coordinates. These are prediction comparisons without test labels. [Candidate register](submission-candidates.md) · [Router test assembly](router-test-assembly.md)

On calib_60, ROG07 produced five net additional annotation matches over 2,175 scoring windows. Reinstating exactly the three recovered ROG06 matches with labels added only +0.000044 over ROG06. An earlier annotation-assisted rollback of the fixed ROG02 edit list yielded +0.001149. These diagnostics measure narrow edit families. Repeating them is unlikely to reach the +0.005 target without a broader set of predictions. [ROG07 recovery audit](rog07-match-recovery.md) · [ROG05 rollback audit](rog05-replacement-veto.md)

## Exact local error budget

I reproduced the 59474961 control on all 60 wells and all 2,175 windows at the four-component level. For each window, I used the official denominator of matches plus half the missed and spurious counts. The loss from matched geometry is matches minus the sum of matched pair F-scores, divided by that denominator. Missed and false trace contributions use half their respective counts over the same denominator. I averaged each term across windows within a well, then across wells. The terms sum to the local control deficit of 0.190887.

| Source of deficit | Local Curve-PQ deficit | Share of deficit |
| --- | ---: | ---: |
| Missed curves | 0.084239 | 44.1% |
| False traces | 0.061574 | 32.3% |
| Geometry of matched curves | 0.045073 | 23.6% |

The 15 lowest-scoring wells account for **67.4%** of the local deficit. A mean improvement of +0.020 on those 15 wells would yield +0.005 across all 60 if the other 45 held steady. This is a target for a paired experiment on the local sample. [Official metric](../data/metric.py)

## Research priorities

1. **Recover missing ink before decoding.** Re-run the foreground-versus-linking oracle on the current router’s worst 15 wells and stratify failures by scan mode. An earlier production audit raised the bottom ten from 0.350780 to 0.607646 when it supplied true foreground to the frozen decoder. That diagnostic used an earlier control and labels at inference. If the current audit still shows substantial foreground headroom, fit a residual centerline head on original training wells with missed-ink positives and hard negatives from grids and nearby parallel lines. Hold linking fixed for the first ablation. Test a skeleton recall term alongside the existing classification and offset losses. [Earlier foreground oracle](phase4-gm-fork-audit.md) · [Skeleton Recall Loss, ECCV 2024](https://www.ecva.net/papers/eccv_2024/papers_ECCV/html/9904_ECCV_2024_paper.php)

2. **Recover whole curve identities with joint matching across depth windows.** Use paired endpoints or curvelets from several independently generated paths. Train adjacent-window edges on true continuations and hard negatives at crossings. Decode disjoint paths jointly and let the incumbent compete as a complete option. Train the confidence target on four-pixel pair agreement, count changes and the actual Curve-PQ difference. The existing ConvNeXt graph window oracle gained +0.01092 on calib_60, while the simple held-out selector lost −0.00279. The later CNN/GNN window selector also lost −0.00399. The new test should learn trajectory and matched-set utility on original training wells, then confirm it on an independent replay. The +0.005 target is about 46% of the archived oracle gain on calib_60. [Existing selector results](router-test-assembly.md) · [CNN/GNN falsifier](../runs/untested-levers-2026-12/codex-consult/overnight-cnn-gnn/REPORT.md) · [GLane3D, CVPR 2025](https://glane3d.github.io/) · [CLRerNet, WACV 2024](https://arxiv.org/abs/2305.08366)

3. **Validate preprocessing and foreground by TIFF mode.** There are 184 palette and 192 bilevel test scans. The submitted router switched only one palette scan and no bilevel scans. Existing Curve2Former was worse on all seven non-RGB calibration wells in the earlier audit. Verify polarity, palette decoding, contrast and periodic grid interference in separate mode bins. Train and test mode-aware foreground augmentation while preserving native coordinates and the existing decoder. Treat palette scans separately from bilevel scans because a palette can carry color. [Scan-mode evidence](router-test-assembly.md)

For promotion, freeze the candidate and evaluate complete wells on a disjoint comparison with the physical control. Report paired Curve-PQ, missed and false counts, protected matches, results by scan mode and sensitivity to the largest gains. Require the existing +0.005 and zero-added-false-traces gate before spending another leaderboard slot under that gate.
