# Seed-conditioned curve tracing research

**6 December 2026.** A separate Mac CPU tracer recovered **0.77007 Curve-PQ** on ten sampled windows in the five historically crowded wells when given sparse correct anchors, curve identities and visibility intervals. On the same windows, the deployed 0.7783 entry scored 0.46564 and the existing count-aware query selector scored 0.64471. Across the full 120-window sample, the seeded tracer scored 0.49834 versus 0.72348 for the deployed entry. The result supports exploring seeded tracing as a specialist for crowded scans. [Prior selector](curve2former-joint-selector.md) · [Scored incumbent](convnext-edit-study.md)

## Research basis

| Work | What transfers to ROGII | Where the experiment differs |
| --- | --- | --- |
| **ChartZero**, May 2026 preprint | Synthetic style diversity and an instance-aware objective for preserving thin curves through intersections. Its geometric ablation raises IoU from 0.75 to 0.82 when the authors add their global orthogonal instance loss. | Its geometric and legend evaluation uses line charts. ROGII supplies training polylines, rewards one-to-one identity matches within four pixels, and scores only annotated zones. The synthetic training recipe and identity objective are the relevant ideas. [Paper and Table 7](https://arxiv.org/html/2605.05820) |
| **PaCoNet**, August 2026 preprint | Use real visual statistics to build synthetic crowded plots. Aggregate evidence over a line's span instead of treating every local response independently. | The method exploits known axes and relatively straight segments between them. Its Hough-style representation suits that geometry more directly than irregular well traces. [Paper](https://arxiv.org/html/2608.06030) |
| **SEMIR**, October 2026 revision of the ECCV paper | Keep thin structures connected in the representation and perform inference on a reduced graph. This suggests keeping native-resolution ridge segments and reasoning over their connections. | Preserving binary connected components leaves identity ambiguity at a crossing. A ROGII graph needs separate transition and identity states for competing curves. [Paper](https://arxiv.org/abs/2606.24935) |
| **NETracer**, ICCV 2025 | Learn node and connection decisions together so a tracker can avoid jumping to a nearby line. A compatible well-log representation includes a directional state and an appearance descriptor for each active identity. | The paper evaluates tubular structures, including true branch junctions. A crossing between two well-log curves usually calls for two continuing identities. [Paper](https://openaccess.thecvf.com/content/ICCV2025/papers/Liu_NETracer_A_Topology-Aware_Iterative_Tracing_Approach_for_Tubular_Structure_Extraction_ICCV_2025_paper.pdf) |
| **Parsing Line Chart Images Using Linear Programming**, WACV 2022 | A direct precedent for connecting line points through a graph with foreground evidence and a distinct occlusion mechanism. It supports a multi-curve path solver with competition for observations. | This Mac probe optimizes one path at a time between given anchors. The paper's full method predicts style maps and solves multi-path association. [Paper](https://openaccess.thecvf.com/content/WACV2022/papers/Kato_Parsing_Line_Chart_Images_Using_Linear_Programming_WACV_2022_paper.pdf) |

Earlier ROGII studies found a dense stride-2 identity reconstruction ceiling of 0.99892 on the ten worst wells. The latest count-aware selector improved the local score but still increased false traces in 158 windows at its precision cutoff. The failure audit traced most unmatched queries to competition for the same annotation. These results favor learning how identity survives between observations over increasing the number of independently proposed curves. [Representation audit](phase4-train-regime-audit.md#stride-2-representation-gate) · [False-trace audit](curve2former-verifier-v2.md) · [Count-aware selection](curve2former-joint-selector.md)

## Mac feasibility experiment

The comparison used two scored 1,600-row windows per calibration well. One was the densest annotated window and one was seeded-random among the remainder. Across the 60 wells the sample contained 682 annotated curve-window instances. Wells have equal weight. The sample deliberately includes difficult windows, so the incumbent's 0.72348 here differs from its 0.78084 all-window calibration replay.

Each variant received the same known identities, scoring zones, separate visible parts, and anchor locations spaced at 128, 256, or 512 rows. Straight interpolation provides the anchor-only control. The other variants follow paths inside a corridor 64 pixels on each side of that interpolation. One uses RGB and ridge contrast. The learned variant uses local color agreement and contrast relative to the seed. It trained on 84,661 candidate points from 88 scan crops in 44 original training wells. The learner used nearby lateral points as negatives. Calibration labels supplied anchors and measured scores. The experiment fitted no parameters on calibration wells.

| Same sampled windows | All 60 | Other 55 | Crowded five | Bottom ten |
| --- | ---: | ---: | ---: | ---: |
| Deployed 0.7783 entry | 0.72348 | 0.74692 | 0.46564 | 0.32354 |
| Existing count-aware query selector | 0.73800 | 0.74648 | 0.64471 | 0.41308 |
| Straight interpolation, anchors every 256 rows | 0.16318 | 0.15446 | 0.25913 | 0.26461 |
| Fixed RGB tracing, anchors every 256 rows | 0.30034 | 0.27360 | 0.59441 | 0.33335 |
| Learned appearance tracing, anchors every 256 rows | **0.49834** | 0.47363 | **0.77007** | 0.50826 |
| Dense row geometry with given identity | 0.98345 | 0.98212 | 0.99807 | 0.99709 |

With the same 256-row anchors, learned appearance improved Curve-PQ by **+0.33515** against straight interpolation across the 60 wells. The paired 95% interval was [+0.27033, +0.40193], from 20,000 batch-stratified well resamples. The gain against interpolation was +0.31917 on the other 55 wells. Fixed RGB scored 0.36305 at 128-row spacing and 0.28169 at 512-row spacing on all 60 wells. Learned appearance was tested at 256-row spacing.

In the 18 sampled windows with cached raw Curve2Former predictions, **94.1% of 1,540 reference anchors** were within four pixels of some proposal. The best single proposal for each true curve covered **87.9%** of those anchors. One of 253 true curve-window instances received no nearby anchor. These are hindsight coverage counts within the routed windows. They give no measure of whether the system can choose the correct anchors independently.

## Research decision

Build an automatic anchor detector and a learned continuation model for crowded windows. The evidence currently supports a specialist alongside the deployed decoder. Prioritize a shallow native-resolution anchor head over expanding the query count head. Train on real scan crops and render additional crowded examples from training-well statistics. Vary the number of curves, ink hues, dashed strokes, grid strength, scan artifacts and real but unannotated-looking distractors. Preserve the identity of each stroke in the synthetic labels.

Train a continuation model to predict the next location, direction, appearance update and an explicit occluded state. Mine cases where the closest ridge or same-color parallel line belongs to another curve. Use shared image evidence at crossings and separate track states on either side. An occluded transition carries identity through a gap without emitting unsupported geometry. Learn to tolerate jittered anchors, missing anchors and duplicate starts. The current probe was given pen lifts, so automatic gap decisions remain a separate experiment.

For the first autonomous comparison, replace every supplied anchor with a model-generated anchor. Measure seed recall within four pixels, mistaken starts, identity consistency through crossings and Curve-PQ on complete wells. Report the other 55 wells separately and retain the current false-trace submission criterion. The existing anchor-assisted result does not qualify for Kaggle scoring. The public project baseline is 0.7783.

Source, scope checks, model and measurements are under `runs/seeded-tracing-research/`. The CPU path solver was built with `cc -O3 -dynamiclib`. The run used the pinned 60 calibration wells. The sealed cohorts stayed closed.
