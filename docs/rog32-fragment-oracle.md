# ROG32 • Complementary fragments across embedding discontinuities

**Searching for separate fragments above and below a jump recovered additional matches.** Starting from [ROG31](rog31-fused-path-oracle.md), the two-sided search added **+0.003147 Curve-PQ** and **153 matches** on the 60 wells. The broadest verified oracle reached **0.816783** on the 60 and **0.813628** on the other 55. It used annotations to choose edits and to choose between two completed replays per well. These scores measure achievable repairs under this search. A production model would have to make both decisions without labels.

No selector was trained. There was no Kaggle submission, test inference, Runpod session or new public score. Entry **59474961** remains the paired reference at 0.7978 public. The nine protected matches, the recovered curve in `803c8cd5` at row 59,200 and the locked window in `3b5e6289` at row 20,800 were preserved. This Mac CPU run used only `calib_60` and previously cached predictions and fields. The other 55 are nested within the 60 and exclude the same five crowded wells as ROG31.

**Decision.** The expanded oracle merits a training-well feasibility test. The best observed gain of +0.007670 over 59474961 exceeds +0.005, but the lower endpoint of its descriptive interval is +0.004932. A label-free policy would need to capture 65.2% of that combined gain with no offsetting harm. Even the extra +0.003446 over ROG31 assumes that the earlier label-assisted repairs are already in place. Both sets of decisions must be learned from separate training wells.

## Whole-well results

All rows had **zero lost matched annotations, zero increases in window false counts and zero newly unmatched prediction IDs** under the replay checks. A count pair means matched annotations gained / false predictions removed, summed over scored windows. PQ is averaged over complete wells. “Extra” is relative to ROG31. The two cohorts have 2,175 and 1,877 scored windows.

| Group | Replay | Local PQ | Gain vs 59474961 | Extra PQ | Extra edits | Total matches / removals | Extra matches / removals |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All 60 | 59474961 | 0.809113 | — | — | — | — | — |
| All 60 | ROG31 | 0.813337 | +0.004223 | — | — | 207 / 126 | — |
| All 60 | Two ends | 0.815675 | +0.006562 | +0.002339 | 168 | 312 / 182 | 105 / 56 |
| All 60 | All pairs | 0.816483 | +0.007370 | +0.003147 | 263 | 360 / 206 | 153 / 80 |
| All 60 | One side only | 0.815166 | +0.006052 | +0.001829 | 330 | 261 / 192 | 54 / 66 |
| All 60 | Pairs first, then one side | 0.816772 | +0.007659 | +0.003435 | 405 | 364 / 210 | 157 / 84 |
| All 60 | Best per well | 0.816783 | +0.007670 | +0.003446 | 409 | 363 / 209 | 156 / 83 |
| Other 55 | 59474961 | 0.806287 | — | — | — | — | — |
| Other 55 | ROG31 | 0.810187 | +0.003899 | — | — | 165 / 99 | — |
| Other 55 | Two ends | 0.812565 | +0.006278 | +0.002378 | 147 | 259 / 151 | 94 / 52 |
| Other 55 | All pairs | 0.813331 | +0.007044 | +0.003145 | 220 | 298 / 173 | 133 / 74 |
| Other 55 | One side only | 0.812027 | +0.005740 | +0.001840 | 261 | 215 / 161 | 50 / 62 |
| Other 55 | Pairs first, then one side | 0.813617 | +0.007329 | +0.003430 | 327 | 302 / 177 | 137 / 78 |
| Other 55 | Best per well | 0.813628 | +0.007341 | +0.003442 | 331 | 301 / 176 | 136 / 77 |

The two-end replay requires both pieces to terminate near the cut. The all-pairs replay then permits a through-going piece on one side. The one-side replay starts over from ROG31 and allows a single flank from the same pool. Pairs first also permits unused one-sided changes after both paired stages. The final row takes the higher-scoring complete well from pairs first or one side only, breaking ties in favor of one side. This greedy procedure gives a realizable label-assisted result for the tested menu. It does not solve for a global maximum.

## What the second side contributed

Pairs first changed PQ by **+0.001607** relative to a single side on all 60, with a paired 95% interval of [+0.000857, +0.002428]. On the other 55 the difference was **+0.001590** with interval [+0.000827, +0.002428]. The per-well choice favored pairs first on 20 wells. That last comparison has extra selection optimism.

For each accepted pair we reconstructed the state just before the edit. In its target window we removed each donor in turn, removed both, tested each single-flank substitution and tried a plain split where the ID limit and locks allowed it. We counted a pair as superior only when its improvement exceeded every safe alternative, the unchanged prediction and the matched control cut by more than 0.000001. “Both visible” means both pieces independently met the official minimum visible length. The last column counts the whole-well gains of edits winning this local comparison. It does not estimate the causal marginal effect of the second side.

| Group | Pair type | Accepted | Both visible | Plain split tested | Beat alternatives | Wells with wins | Matches / removals on wins |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All 60 | Both ends | 168 | 156 | 122 | 87 | 18 | 70 / 21 |
| All 60 | One through | 95 | 89 | 76 | 39 | 10 | 26 / 7 |
| All 60 | All pairs | 263 | 245 | 198 | 126 | 18 | 96 / 28 |
| Other 55 | Both ends | 147 | 135 | 107 | 76 | 14 | 61 / 18 |
| Other 55 | One through | 73 | 67 | 57 | 27 | 7 | 20 / 6 |
| Other 55 | All pairs | 220 | 202 | 164 | 103 | 14 | 81 / 24 |

Across all 60, **126 of 263** pairs beat the tested simpler alternatives. All 126 of those wins had two visible donors. In 18 accepted edits neither donor was visible in the target window. Those edits can improve the score by suppressing an incumbent segment. They provide no evidence of a recovered two-sided path. Among all 263 accepted pairs, 133 used two parts from the same raw ID, 130 used different IDs and 178 used additional same-ID pieces. The local [ablation table](../runs/rog32/pair-ablation.csv) and `sides/` files record the comparisons and safety outcomes.

## Robustness

| Group | Replay | 95% gain vs control | 95% extra vs ROG31 | Matched cut PQ | Gain without top two | Better / worse vs ROG31 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| All 60 | All pairs | [+0.004763, +0.010331] | [+0.001805, +0.004746] | 0.813336 | +0.005830 | 21 / 0 |
| All 60 | One side only | [+0.003578, +0.008908] | [+0.000731, +0.003230] | 0.813336 | +0.004411 | 18 / 0 |
| All 60 | Pairs first, then one side | [+0.004919, +0.010766] | [+0.001987, +0.005163] | 0.813336 | +0.006036 | 23 / 0 |
| All 60 | Best per well | [+0.004932, +0.010776] | [+0.001988, +0.005189] | 0.813336 | +0.006036 | 23 / 0 |
| Other 55 | All pairs | [+0.004180, +0.010203] | [+0.001701, +0.004768] | 0.810186 | +0.005346 | 17 / 0 |
| Other 55 | One side only | [+0.003039, +0.008742] | [+0.000606, +0.003262] | 0.810186 | +0.003931 | 14 / 0 |
| Other 55 | Pairs first, then one side | [+0.004301, +0.010650] | [+0.001865, +0.005183] | 0.810186 | +0.005541 | 19 / 0 |
| Other 55 | Best per well | [+0.004301, +0.010664] | [+0.001866, +0.005209] | 0.810186 | +0.005541 | 19 / 0 |

The intervals use 5,000 paired well resamples stratified by batch, seed 59474961. They describe variation across these calibration wells, conditional on label-assisted decisions. They exclude model selection error and transfer to unseen wells. The sensitivity column drops the two largest **total** improvements per row. The largest **incremental** contributions to the best replay were `1eb7cc1b` (+0.031599), `dd7da201` (+0.026149). Together they supplied 27.9% of its extra PQ. Removing those same two leaves +0.002569 over ROG31 and +0.006036 over 59474961.

## From jumps to candidate repairs

1. Before opening calibration labels, reuse the ROG31 event detector on the routed prediction. Keep internal jumps at or above the frozen 16-dimensional embedding distance threshold 0.434513, measured on 24, 64 or 128-row flanks. Skip locked windows. Out of 9,409 sites, 6,100 had plausible raw pieces on both sides, 4,853 formed a compatible distinct pair and 3,157 had a pair with two ends.
2. Sample every four rows. Require at least nine samples on a side, a tip within 192 rows, lateral separation from the incumbent of at least six pixels on five samples and at least 10% of shared samples. Rank using distance to the opposite embedding, endpoint proximity, separation and support. Keep six per side. A pair must use distinct raw parts with total gap at most 288 rows, horizontal separation at most 64 + 0.8 × gap, and at least one endpoint with at most 24 rows of overshoot. A gap stays unpainted.
3. Retain up to eight pairs per window, reserving up to four slots for two ends. This left 4,702 pairs across 881 windows in 33 wells, including 2,616 pairs with two ends. After requiring 50 pixels of native arc per side, 4,354 pairs remained. Test the native pieces and optional outward extensions on the same raw ID. Keep coordinates in the native 1,600-row scoring grid. Freeze the per-well menu before using labels.
4. Rebuild ROG31's chosen physical predictions and check their four metric components to absolute tolerance 1e-8 on wells with scored proposals. Unchanged wells reuse the verified reference. Of 42,292 proposed edits, 41,655 fell in scored windows. Reject 2,038 for locks, 1,906 for the 300-ID cap and 778 for incomplete incumbent sides. Score 36,933 alternatives in 830 windows. There were eligible changes in 335 windows.

| Action | Tested | Lower PQ | Lost matches | More false traces | Eligible |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cross into a new ID | 5,978 | 5,331 | 446 | 5,347 | 167 (2.8%) |
| Cross into a second incumbent | 6,570 | 5,480 | 2,804 | 2,635 | 288 (4.4%) |
| Append a paired path | 6,514 | 5,745 | 14 | 5,828 | 335 (5.1%) |
| Replace the incumbent | 6,936 | 5,160 | 3,642 | 3,408 | 273 (3.9%) |
| Upper only | 5,427 | 3,871 | 1,538 | 1,442 | 317 (5.8%) |
| Lower only | 5,508 | 3,897 | 1,642 | 1,480 | 400 (7.3%) |
| All paired edits | 25,998 | 21,716 | 6,906 | 17,218 | 1,063 (4.1%) |
| All one-sided edits | 10,935 | 7,768 | 3,180 | 2,922 | 717 (6.6%) |

Each column counts actions. Failures overlap. For a pair, either cross both donors into the incumbent flanks, use both to replace the incumbent segment or append them together under one ID. Crossing can use an overlapping partner or allocate one new ID. An edit must beat the unchanged state and a control that makes the same cuts without rerouting. It must retain the matched annotation set, avoid increases in false count and avoid newly unmatched IDs. Score after reassignment with the official four-pixel tolerance.

During full replay, try safe edits on disjoint IDs and donor parts in descending order of isolated improvement within each stage. Rescore each changed ID in every affected window. Veto a loss of any previously matched annotation, a new unmatched ID, a false-count increase, a lock change or nonpositive overall improvement. Serialize and parse the complete edited well. Verify the assignments and all four official score components to 1e-8. The matched control cut in the robustness table starts from the same ROG31 prediction and repeats the accepted clipping operations while keeping the old identities.

## How much does ranking matter?

Of 829 windows offering a paired action, 239 had a safe pair. In 80 a safe pair existed with no safe single side. The reverse occurred in 96. The best safe pair beat the best one-sided option including keep in 151 windows. A single side won in 150. These are isolated comparisons before the full-well checks.

| Top pairs per window | Opposite-flank ranking, any safe | Best retained | Donor-to-donor ranking, any safe | Best retained |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 117 | 72 | 109 | 59 |
| 2 | 159 | 108 | 151 | 104 |
| 4 | 209 | 170 | 202 | 167 |
| 8 | 239 | 239 | 239 | 239 |

The rank diagnostic still lets labels pick the action and the keep decision. It shows how many of the 239 useful windows could be reached at each shortlist size. Taking the top pair by opposite-flank similarity retained the best choice in 72 windows. Four pairs retained a safe alternative in 209 windows and the best alternative in 170.

**Priority for a future selector.** Start with the decision to add a new ID. Appending the donor pair accounted for 61 of the 126 local wins over simpler actions, yet 89.5% of isolated append proposals raised the false count. On fresh training wells, compare several candidate pairs against leaving the prediction untouched and repairing just one flank. Use actual assignment outcomes to identify duplicate and parallel-line errors. Evaluate the whole well before accepting a change. Never use this calibration ledger for fitting.

## Reproduction and local records

Run from the repository root with the project Python environment and the cached ROG31 artifacts. The following serial recipe reproduces the Mac worker stages. `runs/` is local and excluded from Git. All outputs containing chosen actions or assignment results are evaluation-only.

```bash
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
python runs/rog32/frags32.py 0 1
python runs/rog32/score32.py 0 1
python runs/rog32/replay32.py 0 1
python runs/rog32/arms32.py 0 1
python runs/rog32/rank32.py
python runs/rog32/summary32.py
```

[Per-well results](../runs/rog32/perwell.csv) · [Full summary](../runs/rog32/oracle-only.json) · [Verification index](../runs/rog32/verified.json)

| Input or output | SHA-256 |
| --- | --- |
| ../rog31/physical-comparison.json | `433e672447db9b305fc2bf86e5fcea2abeb9779fd2ab82a9edfb83e1db831533` |
| ../../data/metric.py | `c60d1762e5a47b9041f31507e13c16a0c30b7d47fa5b03d495b885ba7135bd1c` |
| frags32.py | `d4f5bb3a366c7a56179ebf274873232f1cd4e719633741c00c2bb5da646751ad` |
| options32.py | `62d0069434d9eeed1d4698824fcc1920309c6798b13797b884e330c1207ee43f` |
| score32.py | `001872f7ded2f117962f7c05899ff53a9d27b0166751a36daf39f8ba4316d4a7` |
| replay32.py | `d2e572017b15a4ba2d19727ea7a5d43a877c04cab88f3aa433874b3e5838f8fd` |
| arms32.py | `1161280bade8f9a104224dfcec05291e58ff20f7ffbfe129954d697fc0e18b13` |
| verified-inputs.json | `6e413afe11746aeec7ff73958d2225a7376a2a5d3de559a974cceb5c9f2e04a6` |
| perwell.csv | `edc2bd0195e8ce0300736a203059f231df5e65503288476f35f1623b7cd70a2f` |
| pair-ablation.csv | `f5a40bce8bedfb5e58239c744a7cb7e84ec9ef6b408a70a81011e8b24ae67b88` |
| oracle-only.json | `c90317d84c741d29c8387f978f9da759c9e44190c555de81cb5b5f662aa69b60` |
