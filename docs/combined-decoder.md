# Combined decoder replay against 0.7783

The incumbent is entry 59390142 at 0.7783 public Curve-PQ. Its exact local deployment replay scored 0.780837 across 60 wells and 2,175 windows. Each policy chooses a single set of curve identities in each window. When it chooses the incumbent, it can apply the earlier leave-one-well-out crossing veto. It can also apply a compatible gap bridge. The same curve recoveries can appear in multiple policies, so individual gains cannot be added. [Scored control](convnext-edit-study.md) · [Crossing veto](convnext-crossing-veto.md)

## Compatible combinations

The whole-window options are the archived legacy decoder on its previously routed windows, alongside unfiltered, verified, precision-filtered, count-capped and joint-selected Curve2Former outputs; and an automatic path refinement of the joint precision output. The new path variant takes anchors and pen lifts from the predicted geometry. It applies the training-only learned appearance cost with 256-row anchors and bounds lateral movement to 12 pixels. It receives no annotation geometry in selection or refinement. [Prior query selector](curve2former-joint-selector.md) · [Seeded tracing study](seeded-tracing-research.md)

The prior gap bridge used the standalone 0.7771 entry. This replay carries forward only bridge edits with no predicted donor intersecting the window and no overlapping crossing edit. Those conditions preserve the bridge comparison, which is checked against the archived four-component score. The annotated-anchor scores are diagnostic. The combined evaluation uses only the automatic variant. [Gap bridge experiment](curve2former-hybrid-report.md)

## Paired results

| Policy | Local Curve-PQ | Gain [95% CI] | Windows with more false traces | Other 55 gain [95% CI] | Other 55 false-trace increases |
| --- | ---: | ---: | ---: | ---: | ---: |
| Incumbent with crossing and gap edits | 0.78122 | +0.00038 [+0.00003, +0.00098] | 0 | +0.00011 [+0.00002, +0.00022] | 0 |
| Legacy routing, verified Curve2Former and incumbent edits | 0.81022 | +0.02938 [+0.00768, +0.05349] | 268 | +0.00634 [-0.00560, +0.01865] | 133 |
| Legacy routing, joint precision queries and incumbent edits | 0.80723 | +0.02639 [+0.00626, +0.04887] | 162 | +0.00456 [-0.00584, +0.01507] | 55 |
| Legacy routing, joint count queries and incumbent edits | 0.81033 | +0.02949 [+0.00771, +0.05359] | 236 | +0.00637 [-0.00553, +0.01864] | 110 |
| Legacy routing, learned path refinement and incumbent edits | 0.78800 | +0.00716 [-0.00914, +0.02455] | 293 | -0.00519 [-0.01556, +0.00380] | 129 |
| Hindsight selection with zero additional false traces | 0.81088 | +0.03004 [+0.01296, +0.05038] | 0 | +0.01267 [+0.00443, +0.02233] | 0 |
| Hindsight selection without a false-trace limit | 0.81949 | +0.03865 [+0.01870, +0.06140] | 149 | +0.01533 [+0.00518, +0.02697] | 48 |
| Learned selection with a zero-false inner cutoff | 0.78122 | +0.00038 [+0.00003, +0.00098] | 0 | +0.00011 [+0.00002, +0.00022] | 0 |
| Learned precision selection | 0.78167 | +0.00083 [+0.00006, +0.00188] | 1 | +0.00060 [+0.00004, +0.00161] | 1 |
| Learned gain selection | 0.80751 | +0.02668 [+0.00325, +0.05152] | 354 | +0.00328 [-0.01049, +0.01624] | 206 |

The archived incumbent is evaluated exactly in retained windows. All six cached query policies were rescored from their assembled coordinates and reconciled to their prior official metrics. Candidate query geometry passed the official parser and was scored as a full query well. The joint geometry that splices the incumbent and alternate windows still needs direct verification. The paired intervals resample 20,000 wells within their original batches.

The learned policies selected cutoffs inside four training folds and were scored on the outer fifth fold. Their features use scan appearance and raw geometry. The historical router and other earlier studies used this calibration cohort, so this is conditional held-out performance on a reused development set. The hindsight rows use labels for each choice. Their values quantify the pool available to a better router.

## Submission decision

Thirteen of the 19 archived gap edits passed the donor-depth and crossing-compatibility checks. In combination with the held-out crossing veto, the remaining incumbent edits gained +0.000382 across the 60 wells with zero false-trace increases. The learned router optimized for zero inner-fold false traces made the same decisions. The highest-scoring fixed combination used 244 legacy windows, 559 joint-query windows and 13 incumbent edits. Learned tracing from predicted anchors fell to +0.00716 across the 60 wells and increased false traces in 293 windows.

The highest-scoring automatic policy gained +0.02949 against the deployed reference and +0.03047 against the fold-held-out reference. It increased false traces in 236 and 232 windows respectively. Hindsight zero-false selection gained +0.03004 against the deployed reference.

**No new Kaggle entry.** Every real policy missed at least one promotion condition. The public baseline remains 0.7783.

This Mac CPU run kept the sealed validation cohorts closed. The protocol, complete window decisions and paired per-well outputs are in the local `runs/combined-decoder/` directory.
