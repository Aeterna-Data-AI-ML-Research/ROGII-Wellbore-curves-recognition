# ROG31 • Splitting fused paths before reconnection

**Do not train a selector on this menu yet.** Even with labels the best verified replay gained +0.004223 on 60 wells, 0.000777 below the +0.005 target. The same procedure gained +0.003899 on the other 55 wells. These are label-assisted research results. They cannot be submitted, ranked as deployable tests or used as public score estimates. No new model was trained and no submission was made.

## Full-well replay against 59474961

The reference is the routed incumbent, public 0.7978 and local 0.809113 on all 60 wells, 0.806287 on the other 55. The second group is a subset excluding the five previously studied crowded wells. The Mac run used only the established calibration wells, cached paths and ConvNeXt fields. It kept all nine protected assignments, the recovery in 803c8cd5 at row 59,200 and the lock in 3b5e6289 at row 20,800. No sealed cohorts or test images were opened.

| Cohort | Physical policy | Curve-PQ | Gain | 95% interval | Edits | Matches gained / lost | False added / removed |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All 60 | One per window | 0.812752 | +0.003639 | [+0.002215, +0.005259] | 370 | 175 / 0 | 0 / 109 |
| All 60 | Incremental | 0.813337 | +0.004223 | [+0.002605, +0.005939] | 523 | 207 / 0 | 0 / 126 |
| All 60 | Best per well with labels | 0.813337 | +0.004223 | [+0.002605, +0.005939] | 523 | 207 / 0 | 0 / 126 |
| Other 55 | One per window | 0.809785 | +0.003498 | [+0.001979, +0.005204] | 273 | 149 / 0 | 0 / 93 |
| Other 55 | Incremental | 0.810187 | +0.003899 | [+0.002201, +0.005779] | 370 | 165 / 0 | 0 / 99 |
| Other 55 | Best per well with labels | 0.810187 | +0.003899 | [+0.002201, +0.005779] | 370 | 165 / 0 | 0 / 99 |

The best-per-well oracle picked incremental replay on 11 wells. It improved 25 wells and worsened 0. Removing the two largest contributions leaves +0.003462 on the remaining 58. Its matched control cuts scored 0.809119, leaving +0.004217 over cutting at the same places without changing ownership. The intervals are descriptive, based on 5,000 paired well resamples stratified by batch. They do not include uncertainty from learning a selector or transferring it to new wells.

**One per window.** Choose the best eligible edit per 1,600-row core under the 300-ID limit, then build a physical well. Remove the nearest edit to any window with a newly lost annotation or false trace and repeat. Keep the original well when no improvement survives. Long parts can change sampling outside the edited core. In the first replay, 157 scored windows outside the selected cores changed by more than 1e-8 or changed match status.

**Incremental.** Allow simultaneous edits on disjoint incumbent IDs within a window. This supplied 211 additional choices. Evaluate marginal gains in descending order of isolated benefit. Rescore changed identities in all affected windows, re-solve assignment and reject any step with a lost incumbent annotation, increased false count, newly unmatched predicted ID or no positive overall gain. Wells with one available change per window that already passed in full reuse the same feasible replay. This version rechecked 11 wells. On 2559e1f3 the batch repair had discarded all 27 nominations. Incremental replay kept 21 of 38, recovering 10 matches and removing eight false traces.

**Best per well.** Retain the better physical policy with annotations available. The incremental result must also beat its own control cut. This is an achieved oracle score for the tested policies. It is not an exhaustive maximum over all combinations, cuts or routes. All changed wells passed the official submission parser and matched direct full-well scoring to 1e-8 for all four components. Unedited wells use the verified reference. Positive false-count differences are summed per window, so removing one false curve never pays for adding another.

## What a discontinuity predicts

The [earlier curvelet study](rog15-20-curvelets.md) only separated pieces at existing gaps. [ROG30](rog28-30-ranking.md) evaluated a narrow set of previously accepted switches. Here the detector examines **inside continuous pieces** before considering any reconnection. It uses both the routed incumbent and raw pre-filter ConvNeXt paths. The routed incumbent can contain Curve2Former sections, so the raw-supported subset is reported separately.

1. Sample one lateral position every four rows inside each individual part spanning at least 96 rows in a core. Discard ambiguous rows wider than 14 pixels. Read the nearest supported ConvNeXt embedding within four pixels using the frozen vote cutoff 112/255. Smooth five samples, require mean norm at least 0.56 and renormalize.
2. Compare unit 16-dimensional vectors across 24-, 64- and 128-row flanks on both sides of a proposed cut. Search for local maxima at or above the frozen Phase 1C Euclidean threshold 0.434513. The scan found at least one peak in 8,014 of 22,687 raw part-window observations and 9,861 of 21,360 incumbent observations.
3. Require both trajectories to separate by 8–200 pixels on each side and approach within five pixels, or reverse lateral order within twelve pixels. Rank by discontinuity, the advantage of swapped embedding distances over unchanged ownership, contact distance and separation. Limit the menu to four peaks, five incumbent encounters and three raw-guide encounters per core, suppressing nearby repeated proposals. A raw-backed event has one continuous raw piece within four pixels at both flanks and the center.
4. Generate a new ID for a disconnected suffix, transfer a flank to a nearby open endpoint, exchange opposite flanks between incumbents, exchange only the interval between repeated crossings, replace one side with a raw guide, or keep both recombined branches. Never draw a straight bridge. A fresh cut creates disconnected pieces with the observed coordinates. The unchanged incumbent is always available.

The detector used the entire unlocked scan before loading target labels. For the retrospective check, identify each focal flank from at least three of five nearby samples within four pixels of the same annotated curve, beating the next curve by over one pixel. Both flanks must be identifiable. A paired comparison requires another usable site on that same continuous part 320 rows away with the same flank separation. When both directions qualify, average them. The last two rows below subdivide the two crossing types.

| Detector | Events | Identifiable | Different IDs | Paired sites | At cut | At offset | Useful events |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Embedding peak | 5,343 | 1,630 | 714 (43.8%) | 926 | 29.5% | 6.8% | 156 |
| Two incumbent parts | 2,749 | 702 | 388 (55.3%) | 417 | 41.5% | 14.0% | 473 |
| Incumbent with raw guide | 1,744 | 479 | 181 (37.8%) | 255 | 27.1% | 11.4% | 369 |
| Either crossing type with embedding change | 3,928 | 703 | 565 (80.4%) | 323 | 74.3% | 26.8% | 817 |
| Either crossing type without embedding change | 565 | 478 | 4 (0.8%) | 349 | 0.6% | 0.3% | 25 |

The strongest signal was an approach followed by separation **and** an embedding jump. On the identifiable subset, 565 of 703 focal paths changed nearest annotation, versus 4 of 478 for geometry alone. Only 39 of 164 jump encounters with two distinguishable IDs on both sides showed a clean reciprocal swap. A change of one path's nearest annotation does not establish that two intact suffixes should be exchanged. Many flanks have ambiguous or missing support. These proportions apply to identifiable cases only, and nearby controls may themselves contain crossings. A useful event means at least one strict, positive, isolated alternative. Counts overlap between diagnostics.

### Which repairs survived full replay

The [523-edit audit ledger](../runs/rog31/oracle-edits.csv) contains evaluation labels and must stay out of model training. It records 52 pure splits, 36 transfers to open endpoints, 196 exchanges, 27 bounded exchanges between repeated crossings, 182 raw-flank replacements and 30 cases retaining both recombined branches. The isolated gains in the ledger are diagnostic. They cannot be summed to reproduce full-well PQ.

Of 523 retained edits, **418 combined a crossing with an embedding jump**. Only 112 edits had a clear focal annotation on both sides, and 94 of those were closest to different annotations above and below the cut. The other 411 edits have unresolved flank evidence. Gains there could reflect better geometry or removal of a false trace. Only 103 edits had the same continuous raw path within four pixels at the cut and on both flanks. This is a study of the routed incumbent with ConvNeXt fields and raw guides. It does not establish that every repaired path originated in ConvNeXt.

## How much each repair could recover

The generator proposed 18,474 edits. Of 17,992 in 1,425 scored cores, 994 were excluded because a piece touched a locked window and 564 because no ID was available. Each of the remaining 16,434 hypotheses was compared with the unchanged prediction under the official 4-pixel match tolerance and full Hungarian reassignment. Of these, 12,193 reduced PQ by more than 1e-6 and 1,475 passed the strict isolated rule.

| Eligibility for an isolated edit | Windows chosen | All 60 gain | Other 55 gain | Matches gained / lost on 60 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Any PQ increase | 440 | +0.004083 | +0.003747 | 205 / 8 |
| Preserve matches and false counts | 436 | +0.004047 | +0.003717 | 194 / 0 |
| Also beat the control cut and avoid new unmatched IDs | 410 | +0.003829 | +0.003544 | 187 / 0 |
| Split off a new ID only | 64 | +0.000888 | +0.000913 | 65 / 0 |
| Move a flank to a nearby open endpoint | 40 | +0.000683 | +0.000724 | 19 / 0 |
| Exchange between incumbent paths | 241 | +0.000770 | +0.000577 | 41 / 0 |
| Reconnect using a raw ConvNeXt guide | 224 | +0.002012 | +0.001771 | 110 / 0 |
| Crossing plus embedding discontinuity | 319 | +0.002304 | +0.001955 | 122 / 0 |
| Same raw part supports both flanks and center | 112 | +0.001539 | +0.001596 | 72 / 0 |
| Require at least one recovered match | 186 | +0.003198 | +0.003055 | 191 / 0 |
| Use existing IDs only | 357 | +0.002854 | +0.002560 | 117 / 0 |
| Leave false count unchanged | 372 | +0.002104 | +0.001920 | 116 / 0 |

The first three rows progressively restrict isolated actions. Each subsequent row is a separate subset of the strict menu, so the gains overlap. Each estimate uses the best gain above 1e-6 per core with a per-well ID budget. These estimates omit effects in neighboring cores. A control cut applies the same clipping and separation but returns every part to its former owner. The stricter comparison guards against artificial gains from resampling or hiding short runs.

## Research decision

Prioritize additional raw trajectory coverage at embedding changes. Existing guides supplied the largest single reconnection opportunity. In particular, examine events where only one side changes owner or where an incoming branch has no continuous exit. Search for two complementary fragments beyond the current single-part guide, then measure the new physical oracle on the same reference before training. Keep label-based selection and all evaluation diagnostics out of model inputs.

## Local reproduction and integrity

Use the project environment on the Mac. The sequential commands below run the same checks as the partitioned workers and reuse verified outputs. Existing inputs include the ROG15 control cache, the ROG08 per-window reference, Phase 1C sections and cached 16D fields. The optional late-well workers used the same scorer. An initial helper import collided with an older module named replay. The corrected helper loads the scorer by file path, and both affected wells completed.

```sh
python runs/rog31/mine.py 0 1
python runs/rog31/oracle.py 0 1
python runs/rog31/support.py
python runs/rog31/replay.py
python runs/rog31/aggregate.py
python runs/rog31/multi.py 0 1
python runs/rog31/finish.py
python runs/rog31/ledger.py
python runs/rog31/document.py
```

| Record | SHA-256 |
| --- | --- |
| Immutable split | `54faca5ec6ccbcd9f3f7188c21988596c764846445122dd805c4eefc696115d8` |
| Metric | `c60d1762e5a47b9041f31507e13c16a0c30b7d47fa5b03d495b885ba7135bd1c` |
| ConvNeXt configuration | `5c536a91de4756307fe6ab9ae95ba5939c79ae5f35c6ffc8ce6f1bb03e5dc19b` |
| Detector | `a17e9ad9a7d50d52d7048eb2ed794ac751f9caf956e9c067cc8345b347cc00f9` |
| Hypotheses | `3ec37c08247c9b07886477d9137e80985be6ed238f0e39f911b24cf08b96da68` |
| [Diagnostics](../runs/rog31/results.json) | `08073b37f842faadd68a4c4983129265f71cc1f585073f1890b868c179e22d93` |
| [Per-well comparisons](../runs/rog31/physical-comparison.json) | `433e672447db9b305fc2bf86e5fcea2abeb9779fd2ab82a9edfb83e1db831533` |
| [Oracle summary](../runs/rog31/oracle-summary.json) | `78cc739f8cf14f9ccc5a5c35a14f3cf0472da947869f7624c1fe7fae08fec90a` |

The files under `runs/rog31/` are local. The input hashes, outcome tables and scoring code are indexed by `checks.json` and `verified.json`. The experiment register explicitly excludes oracle results from standalone candidate ranking. The local ledger digest is recorded in `ledger.json`.
