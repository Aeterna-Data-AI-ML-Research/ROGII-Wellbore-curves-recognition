# Project handoff

The first leaderboard entry uses the published U-Net and the color-aware decoder at model commit `2f1e0569574df0291ffda99996c1836f76c52232`. The strongest independent local evidence is a paired gain of **+0.0288 Curve-PQ** on 24 complete wells. The official public result belongs in the submission record below. [Model commit](https://github.com/Aeterna-Data-AI-ML-Research/ROGII-Wellbore-curves-recognition/commit/2f1e0569574df0291ffda99996c1836f76c52232)

| Guide | Where to start |
| --- | --- |
| [Contest, rules and URLs](competition.md) | Objective, scoring, deadlines, permitted data use, submission limits and official sources. |
| [Strategies](strategies.md) | Production settings, evidence for adoption, validation cohorts and the next experiments. |
| [Dead ends](dead-ends.md) | Rejected variants, their controls and the evidence needed to revisit them. |
| [Data and setup](data.md) | Inputs, environment, checkpoint retrieval and the original benchmark. |
| [Experiment log](experiments.md) | Detailed tables, paired intervals and commands for reproducing each study. |

## First leaderboard entry

**Snapshot at 17:59 UTC on 30 November 2026.** Kaggle reported the private inference notebook running. The local Apple GPU fallback had saved 91 of 1,000 test wells. Both use the frozen production model. The Kaggle submission list was empty, and a public score was pending. The 0.5540 complete-well validation score is recorded in the experiment log. [Private inference notebook, account access required](https://www.kaggle.com/code/moranzavdi/rogii-first-score-baseline) · [Official submission history](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/submissions)

The cloud runner uses the organizer’s **test and tools dataset** and published checkpoint. A local run can resume from individually validated well predictions. The submitting process accepts a completed archive from either path, checks its single CSV, headers and all 1,000 IDs in sample order, then records an upload attempt before it calls Kaggle. A normal notebook run by itself does not create a leaderboard entry.

### Continuing on the existing checkout

Run these read-only checks from the repository root. The private job scripts, cached predictions and receipts live under Git-ignored `runs/first-submission/` on the project volume.

```sh
python -m kaggle kernels status moranzavdi/rogii-first-score-baseline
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

A public pixel-embedding method outscored the production model on all three shared complete validation wells. A follow-up comparison on 24 predeclared wells is running on Kaggle CPU. [Three-well results](experiments.md#public-pixel-embeddings-on-shared-validation-wells) · [24-well protocol and IDs](experiments.md#predeclared-24-well-embedding-comparison)

The notebook preserves releases 1–3. The quick profile is a smoke test. Candidate selection uses the development cohort, and promotion uses a separately sampled, complete-well comparison. Append future experiment settings, control, cohort, result and decision to the research record. Preserve negative trials so later agents can identify which factor a new test actually changes. [Notebook](../notebooks/01_curve_pq_benchmark.ipynb) · [Machine-readable history](../research/history.json) · [Public Kaggle benchmark](https://www.kaggle.com/code/moranzavdi/rogii-curve-pq-validation-benchmark)
