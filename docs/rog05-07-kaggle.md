# ROG06, ROG05 and ROG07 on Kaggle

The user explicitly authorized these three public scoring probes after local validation. Each archive reuses entry 59474961 for unchanged wells. The archived test provenance records prior recovery counts for 53 wells without exact locked window coordinates. Those wells retain the submitted baseline in all three archives.

Entry `59474961` scored 0.7978 publicly. All three entries have finished scoring.

| Candidate | Kaggle entry | Status | Public Curve-PQ | Edited test wells | Applied edits | Archive SHA-256 |
| --- | ---: | --- | ---: | ---: | ---: | --- |
| ROG06 | 59733404 | complete | 0.7985 | 392 | 1660 | `99c17b69fd944b806a2f2bb0f3978c48ba542df2d35e86c0f3638dbdffcafa73` |
| ROG05 | 59733235 | complete | 0.7987 | 522 | 2371 | `e9a1b626161bfa6cf2c4c969c8c8bce95f8909bfcf9498ba5d808533a05a0bc4` |
| ROG07 | 59733245 | complete | 0.7987 | 406 | 1823 | `f13baa62625d2b2bbda33bf7d5e55a39ddd05235f85f63dff001ec24c8b01219` |

Every archive contains one `submission.csv` with all 1,000 test IDs in sample-submission order. All rows passed the official parser. The test implementation reproduced every scorer component for all three candidates on eight `calib_60` wells.

Archive verification and upload receipts are in `runs/rog-submissions/`.

[Public score audit and next experiments](rog-public-score-audit.md) · [Official Kaggle history](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/submissions)
