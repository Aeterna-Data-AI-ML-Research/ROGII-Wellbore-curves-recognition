# Project handoff

The first leaderboard entry uses the published U-Net and the color-aware decoder at model commit `2f1e0569574df0291ffda99996c1836f76c52232`. For that model, the complete-well validation showed a paired gain of **+0.0288 Curve-PQ** on 24 complete wells. The official public result belongs in the submission record below. [Model commit](https://github.com/Aeterna-Data-AI-ML-Research/ROGII-Wellbore-curves-recognition/commit/2f1e0569574df0291ffda99996c1836f76c52232)

| Guide | Where to start |
| --- | --- |
| [Contest, rules and URLs](competition.md) | Objective, scoring, deadlines, permitted data use, submission limits and official sources. |
| [Strategies](strategies.md) | Production settings, evidence for adoption, validation cohorts and the next experiments. |
| [Dead ends](dead-ends.md) | Rejected variants, their controls and the evidence needed to revisit them. |
| [Data and setup](data.md) | Inputs, environment, checkpoint retrieval and the original benchmark. |
| [Experiment log](experiments.md) | Detailed tables, paired intervals and commands for reproducing each study. |

## First leaderboard entry

**First upload accepted, 22:50 UTC on 30 November 2026.** Kaggle finished the frozen version 3 GPU inference and accepted the resulting ZIP. Its only member is `submission.csv`, with 1,000 distinct test IDs in sample order. There are 999 nonempty predictions and one empty list. The submitted ZIP is 282,764,767 bytes with SHA-256 `c33b554747d37d5a7538a93dfd8450c5857b79efe02857a0353ad6648270bd07`. The public score is pending. The local complete-well validation score for this decoder was 0.55398. [Private inference notebook, account access required](https://www.kaggle.com/code/moranzavdi/rogii-first-score-baseline) · [Official submission history](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/submissions)

The completed cloud run used the organizer’s **test and tools dataset** and published checkpoint. A local run can resume from individually validated well predictions. The submitting process accepts a completed archive from either path, checks its single CSV, headers and all 1,000 IDs in sample order, then records an upload attempt before it calls Kaggle. A normal notebook run by itself does not create a leaderboard entry.

### Continuing on the existing checkout

The project checked the hosted jobs together once per hour. The submission monitor also checks the score once per hour. The checker stores the next UTC checkpoint as Unix seconds in `runs/first-submission/next-kaggle-check.txt`. Use the local cache and receipts between checkpoints. At a scheduled checkpoint, the read-only commands below can recover status if the checker has stopped. The private job scripts, cached predictions and receipts live under Git-ignored `runs/first-submission/` on the project volume.

```sh
python -m kaggle kernels status moranzavdi/rogii-first-score-baseline
python -m kaggle kernels status moranzavdi/rogii-paired-embedding-validation
python -m kaggle competitions submissions -c rogii-2-wellbore-curve-tracing --csv
python -c "from pathlib import Path; p=Path('runs/first-submission/local-wells'); print(sum(not f.name.startswith('._') for f in p.glob('*.json.gz')), 'cached wells')"
```

| Artifact | What it establishes |
| --- | --- |
| `local-wells/<id>.json.gz` | The local decoder completed and validated this well. A partial cache is normal during inference. |
| `submission.csv.zip` or `local-submission.csv.zip` in the run directory | A cloud or local producer completed the full archive. |
| `upload-attempt.json` | The submitting process claimed this entry. Check the official history before any recovery upload. |
| `receipt.json` | Kaggle’s submission ID, status and reported score, plus archive hash and model commit. For a scored result, use a completed receipt and confirm it against Kaggle. |

A fresh checkout can reproduce inference with the public checkpoint and both test folders using `python -m research.submit_file --device cuda`, or `--device mps` on Apple silicon. That command writes `runs/submission.csv.zip`. It only generates the file. [Production writer](../research/submit_file.py) · [Input layout](data.md)

## Evidence for the next agent

A public pixel-embedding method outscored the production model on all three shared complete validation wells. The Kaggle CPU comparison finished. On 24 predeclared wells the raw embedding pipeline scored 0.71069 against 0.43772 for the project control. [Three-well results](experiments.md#public-pixel-embeddings-on-shared-validation-wells) · [24-well protocol and IDs](experiments.md#predeclared-24-well-embedding-comparison)

On a separate 24-well cohort, a local confidence filter improved the embedding model’s Curve-PQ from 0.69585 to 0.69954. [Confidence-filter experiment](experiments.md#local-confidence-filtering-on-the-embedding-model)

The strongest local follow-up uses the stricter confidence cut only when it preserves most curve coverage. It gained 0.01011 over fixed 0.80 on 25 separate wells. [Candidate and tradeoff](experiments.md#preserve-curve-coverage-when-filtering-confidence)

On 21 complete scans outside the public author’s validation set, the candidate scored **0.64640** against **0.56856** for the first-submission model. It improved 13 wells and declined on eight. This established the embedding model as a candidate for a subsequent entry. [Independent audit and paired intervals](experiments.md#independent-checkpoint-replay-and-21-well-audit) · [Curve-recovery experiment](experiments.md#recover-missing-curves-from-the-project-decoder)

A separately trained curve-validity filter raised 25-well holdout Curve-PQ from **0.64825 to 0.68440**. Its outside-pool check uses 21 complete wells and the frozen weights. [Learned filter and recall tradeoff](experiments.md#learn-which-predicted-curves-to-retain)

The notebook preserves releases 1–5. Version 4 includes the optional learned filter and its fitted parameters. Version 5 adds ranked pruning and records the cohort overlaps. On its separate 27-well confirmation, the two learned filters scored **0.75556** and **0.78305**. Six wells improved and 21 tied. The 24 reserved audit wells fall outside all previous studies. [Ranked-pruning results](experiments.md#rank-curve-removals-within-a-depth-coverage-budget) · [Cohort ledger](validation-cohorts.json)

The quick profile is a smoke test. Candidate selection uses the development cohort, and promotion uses a separately sampled, complete-well comparison. Append future experiment settings, control, cohort, result and decision to the research record. Preserve negative trials so later agents can identify which factor a new test actually changes. [Notebook](../notebooks/01_curve_pq_benchmark.ipynb) · [Machine-readable history](../research/history.json) · [Public Kaggle benchmark](https://www.kaggle.com/code/moranzavdi/rogii-curve-pq-validation-benchmark)
