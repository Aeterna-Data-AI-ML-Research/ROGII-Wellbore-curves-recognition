# Highest ROG scores and submission estimates

**13 December 2026 · ROG01–39.** [ROG39](rog39-router-plus-repairs.md) has the highest local score and the highest public score, **0.7996**. It combines [ROG37](rog37-38-router-scaleup.md) and ROG07. Those two and ROG05 each scored 0.7987. ROG07 retained the six ROG02 recoveries and added no false traces on the 60 wells. ROG02 is the highest-scoring unsubmitted policy locally, but its five extra false traces and +0.000786 gain fail both submission requirements.

These are all label-free candidates with a positive paired local change, ordered by Curve-PQ on calib_60. The reference is entry 59474961 with 0.809113 local, 0.806287 on the other 55 and 0.7978 public. The 55 are a subset. False counts sum increases within individual windows on the 60.

| ID | Method | Local 60 | Other 55 | Added false | Kaggle actual | Kaggle estimate |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| [ROG39](rog39-router-plus-repairs.md) | Combine ROG37 routing with ROG07 repairs. | 0.815826 | 0.813581 | 0 | 0.7996 | — |
| [ROG37](rog37-38-router-scaleup.md) | Refit the crowding router on 283 wells. Held-out folds. | 0.815236 | 0.812967 | 0 | 0.7987 | — |
| [ROG07](rog07-match-recovery.md) | Restore rejected edits when ink and track continuity agree. | 0.810073 | 0.807305 | 0 | 0.7987 | — |
| [ROG06](rog06-visibility-guard.md) | Reject edits that create extra visible traces in scoring probes. | 0.809995 | 0.807241 | 0 | 0.7985 | — |
| [ROG05](rog05-replacement-veto.md) | Learn which whole-path swaps preserve visibility and matches. | 0.809932 | 0.807131 | 4 | 0.7987 | — |
| [ROG02](overnight-repair-veto.md) | Require four-pixel agreement in both directions for whole-path swaps. | 0.809899 | 0.807137 | 5 | — | ≈0.7986 |
| [ROG01](overnight-identity-repair.md) | Rank cross-decoder swaps, patches, merges and splits. | 0.809694 | 0.806884 | 13 | — | ≈0.7984 |
| [ROG12](rog12-14-research.md) | Verify discarded ConvNeXt graph paths for insertion. | 0.809179 | 0.806359 | 5 | — | ≈0.7979 |
| [ROG04](bounded-cross-decoder.md) | Nudge a short segment toward a donor between shared anchors. | 0.809116 | 0.806290 | 0 | — | ≈0.7978 |
| [ROG30](rog28-30-ranking.md) | Score complete suffix switches against the unchanged window. | 0.809115 | 0.806287 | 0 | — | ≈0.7978 |

**Estimation method.** For unsubmitted rows, add the recorded paired gain on calib_60 to the control's 0.7978 public score and round to four decimals. This assumes the entire local improvement transfers. Larger gains have transferred only in part: ROG37 gained 0.0061 on calib_60 and 0.0009 public, and ROG39 gained 0.0067 and 0.0018. The reused calibration wells, small changes and differing scan mix make the ordering uncertain. A difference of 0.0001 is too small to use for selection. For scored entries, the [completed submission records](README.md#scored-entries) replace any estimate.

ROG04 had one newly unmatched curve ID even though its false count stayed flat. ROG30's interval included zero. ROG37 and ROG39 are the only rows that reached the required +0.005 with zero added false traces. Every scored entry was submitted with explicit approval.

[ROG31](rog31-fused-path-oracle.md) reached 0.813337 locally and [ROG32](rog32-fragment-oracle.md) reached 0.816783 by expanding the search to complementary pieces. Both used labels to pick edits. Neither supports a submission score estimate.

[ROG33](rog33-duplicate-assignment.md) scored 0.794919 locally, below the control. It added 367 false traces and is excluded from this positive-gain table.

[ROG34](rog34-fragment-selector.md) trained on full routed wells and selected 146 fragment repairs. It scored 0.809041 (-0.000072) on the 60 and 0.806269 (-0.000018) on the other 55. It added five false traces locally. Only the partial probe with eight changed test wells was submitted. Entry 59755275 (complete) scored 0.7978 publicly.

[ROG35](rog35-joint-shortlist.md) retained five alternatives per event and tested compatible pairs. Its label-assisted replay reached 0.816165 on the 60 (+0.007052) and 0.812872 on the other 55 (+0.006585). These results measure headroom. ROG35 has no submission score.

[All candidates](submission-candidates.md) · [Working strategies](strategies.md) · [Dead ends](dead-ends.md) · [Public score audit](rog-public-score-audit.md)
