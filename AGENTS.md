# ROG candidate tracking

Use [the submission candidate register](docs/submission-candidates.md) for experiments that evaluate a distinct, label-free candidate for submission.

- Before evaluating a new candidate, assign the next ROG ID by taking the highest number in the register and adding one. Pad the number to at least two digits. Reserve it in the register so parallel experiments get distinct IDs. Use that ID in the experiment description and, if authorized and submitted, in the Kaggle description.
- Keep a candidate's ID through reruns and reporting. Assign a new ID to a materially different candidate. Keep rows for failed or abandoned candidates.
- Replace pending values with the paired local score, cohorts, control, decision and evidence after evaluation. Use observed local Curve-PQ as the default score estimate. Record official Kaggle scores separately when available.
- When asked for top candidates, show ROG ID, description and score estimate. Sort comparable candidates by local Curve-PQ. Include the separately reported cohort and gate decision when relevant. Keep cohorts and control differences visible when comparing studies.
