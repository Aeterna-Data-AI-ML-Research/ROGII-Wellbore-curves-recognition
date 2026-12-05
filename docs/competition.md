# ROGII Wellbore curves recognition

ROGII asks competitors to digitize curves on historical well-log scans. A scan can contain several tracks, overlapping traces, printed grids and gaps. The output is a separate polyline for each predicted curve in the original image coordinates. The final submission deadline listed by Kaggle is **20 December 2026 at 23:00 UTC**. The prize pool is **$10,001**, with $3,001 for first and $1,000 each for second through eighth. Dates and rules were checked on 30 November 2026. [Competition overview](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/overview) · [Timeline](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/overview/timeline) · [Prizes](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/overview/prizes)

## Data and file contract

There are 5,913 labeled wells in 12 batches and 1,000 test wells in two TIFF directories. The training tables give the well ID, polylines and rectangles where annotators worked. A test prediction uses the RGB scan alone. Preserve string IDs, including leading zeros. The repository writes a ZIP containing one `submission.csv` with headers `id,curves` and one row per official sample ID. The JSON value `[[[10,20],[12,29],null,[14,45],[16,58]]]` describes one curve with a gap. `[]` represents an empty prediction. [Official data and sample](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/data) · [Local data guide](data.md)

The scorer caps each well at 300 curves and five million input vertices. Coordinates must be finite, with absolute value at most one million. A continuous polyline part can be at most two million pixels long. The production writer uses integer coordinates and runs each prediction through the organizer’s parser. [Evaluation and file specification](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/overview/evaluation) · [Official scorer](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/data?select=metric.py)

## How Curve-PQ rewards a trace

The scorer resamples polylines every pixel, clips them to annotated rectangles and drops clipped runs shorter than 50 pixels. It measures precision and recall within a four-pixel tolerance, then makes a one-to-one assignment that maximizes the sum of pairwise F scores. Pairs with F of at least 0.5 count as matches. For each eligible 1,600-row window, the score is the sum of matched F scores divided by `matches + 0.5 × missed + 0.5 × spurious`. Windows with annotated curves are averaged within a well, then wells are averaged equally. Two merged traces can lose a match even when their pixels are well localized. [Metric definition](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/overview/evaluation)

The public leaderboard uses 30% of the test wells. The private 70% determines final placement. A change measured on local batch 12, a public leaderboard entry and a final private result each describe a different population. [Evaluation](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/overview/evaluation) · [Leaderboard](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/leaderboard)

## Rules that affect project work

| Topic | Working implication | Source |
| --- | --- | --- |
| Participation | One Kaggle account per person. A team may have up to five members, make up to five submissions per day and select up to two final entries. Check the timeline and cumulative submission cap before merging teams. | [Rules B.1–3 and C.5](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/rules) |
| Labels | Entries must use model predictions for validation and test records. Manual tracing, human correction and outsourced labels for those records are prohibited. The organizer’s agent guide permits model-generated self-training on test scans. No project entry has used self-training on test scans. The added model heads were trained on labeled training wells only. | [Rules C.4](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/rules) · [Organizer guide](https://www.kaggle.com/datasets/asimandia/rogii-wellbore-test?select=AGENTS.md) |
| Competition data | Permitted uses include the competition, Kaggle forums and non-commercial academic research or education. Restrict access to participants who accepted the rules. Keep the raw scans and annotations out of the public Git repository. | [Rules B.4](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/rules) |
| External data and tools | External data and models must be accessible on the terms in B.6. The host can assess cost and access under its reasonableness standard. Check licenses and record provenance before adopting an external dependency. | [Rules B.6](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/rules) |
| Code sharing | Private competition-code sharing is confined to the permitted team. Publicly shared code must also be made available to competitors on Kaggle under the applicable open-source terms. This project publishes benchmark code on Kaggle before syncing it to public GitHub. | [Competition and foundational rules](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/rules) |
| Winners | The sponsor receives the specified non-exclusive rights. A winning team must supply sufficient code, environment details, seeds and documentation for the sponsor to reproduce the entire entry. A private handoff to the sponsor is permitted. | [Rules B.5 and B.7](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/rules) |

## Working URLs

| Destination | Use |
| --- | --- |
| [Training mirror](https://www.kaggle.com/datasets/asimandia/rogii-wellbore-train) and [test and tools mirror](https://www.kaggle.com/datasets/asimandia/rogii-wellbore-test) | The organizer directs notebook users to attach these datasets. The test mirror supplies both TIFF directories, the sample CSV and the scorer. |
| [Organizer’s baseline notebook](https://www.kaggle.com/code/asimandia/rogii-baseline-unet-2gpu-local?scriptVersionId=371505682) | Source of the U-Net weights, skeleton decoder and original training recipe. |
| [Project benchmark](https://www.kaggle.com/code/moranzavdi/rogii-curve-pq-validation-benchmark) and [GitHub repository](https://github.com/Aeterna-Data-AI-ML-Research/ROGII-Wellbore-curves-recognition) | Public, reproducible experiments and version history. |
| [Competition discussions](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/discussion) and [official submissions](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/submissions) | Host clarifications and the signed-in team’s scored entries. |
