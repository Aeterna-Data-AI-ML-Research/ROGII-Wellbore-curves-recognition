# Section swaps with adjacent-window identity agreement

The reference is the 0.7783 public entry 59390142, with an exact local replay of 0.780837 on calib_60. This Mac-only experiment checks whether two predictions represent the same identity in adjacent windows before one can replace the incumbent section. [Prior section-selector audit](section-identity-selector.md)

## Mining original training wells

The Mac generated full-resolution frozen ConvNeXt and legacy proposals for 22 additional training wells. Each batch contributed two wells with sustained annotated crowding. The same mining pass reused the 44 earlier training-well proposal sets. All 66 well IDs belong to the original immutable backbone training split. Fit and cutoff sets contain 33 distinct wells each. Labels provide the paired training outcomes and hard duplicate and parallel examples.

| Training cohort | Wells | Wells with swaps | Overlap candidates | Adjacent agreement | Safe choices with agreement | Hard duplicates | Hard parallels |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All fit | 33 | 33 | 490 | 342 | 210 | 1 | 2 |
| All threshold | 33 | 33 | 182 | 132 | 68 | 0 | 0 |
| Earlier fit | 22 | 22 | 245 | 188 | 106 | 0 | 0 |
| Earlier threshold | 22 | 22 | 105 | 77 | 38 | 0 | 0 |
| New fit | 11 | 11 | 245 | 154 | 104 | 1 | 2 |
| New threshold | 11 | 11 | 77 | 55 | 30 | 0 | 0 |

Training includes a counterfactual in which a real legacy trace occupies the incumbent slot. An independent ConvNeXt proposal is withheld from the other incumbent curves when it serves as the donor. The frozen recovery filter retained no candidate incumbent on these cropped training predictions. The resulting training examples are counterfactual swaps of genuine model geometry. The independent-source features transfer from ConvNeXt donors at fit time to Curve2Former donors at calibration time. Model selection and all thresholds use only original training wells.

## Overlap and identity checks

Bidirectional overlap uses the actual forecast polylines at an eight-pixel radius. A neighboring 1,600-row window has to link the same two well-level identities reciprocally with a match margin of at least 0.035. A different reciprocal assignment in either neighboring window vetoes the swap. The 0.7783 incumbent identity must also reproduce a unique archived depth and optical fingerprint at the center and at the agreeing neighbor. The selection uses predictions and scan appearance. The earlier fingerprint archive covers only scorer windows where its proposal process ran. Missing archive fingerprints cause abstention and limit this replay's reach.

The stored exact ConvNeXt pair scores lack the original vertices. Swaps therefore target only the retained legacy portion of the 0.7783 entry. The original ConvNeXt curves remain in the exact scorer reference. The geometry cache yielded candidates in 11 of 60 wells and authenticated incumbent IDs in 442 windows. Across the union of the two incumbent references, 8 legacy options and 45 raw Curve2Former options met the adjacency requirement. 17 had support on both sides. Of the rejected options, 340 had a conflicting adjacent match and 2,379 had substantial adjacent overlap without a unique, authenticated match. The remaining 77 lacked enough adjacent overlap.

Among candidate cases with scored windows, 2,841 of 2,849 regenerated old pair rows reproduced the stored old rows within 1e-8. This is a post-selection check. The comparison uses the stored incumbent rows and directly scores the integer donor sections. Full-well boundary and parser parity remain required for deployment.

## Paired complete-well results

| Policy | All 60 gain [95% CI] | Windows with added false traces | Other 55 gain [95% CI] | Other 55 false increases | Fold-held-out gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Overlap alone, frozen cutoff | +0.00127 [+0.00032, +0.00239] | 31 | +0.00028 [-0.00003, +0.00084] | 15 | +0.00115 |
| Overlap alone, relaxed cutoff | +0.00127 [+0.00032, +0.00239] | 31 | +0.00028 [-0.00003, +0.00084] | 15 | +0.00115 |
| Overlap and adjacent agreement, frozen cutoff | +0.00025 [+0.00002, +0.00056] | 1 | +0.00004 [+0.00000, +0.00010] | 0 | +0.00025 |
| Overlap and adjacent agreement, relaxed cutoff | +0.00025 [+0.00002, +0.00056] | 1 | +0.00004 [+0.00000, +0.00010] | 0 | +0.00025 |
| Geometry-only adjacent agreement | +0.00020 [-0.00004, +0.00051] | 3 | +0.00004 [+0.00000, +0.00010] | 0 | +0.00025 |
| Best overlap candidate with hindsight | +0.00302 [+0.00112, +0.00516] | 0 | +0.00118 [+0.00009, +0.00248] | 0 | +0.00257 |
| Best adjacent-agreement candidate with hindsight | +0.00027 [+0.00002, +0.00062] | 0 | +0.00005 [+0.00000, +0.00010] | 0 | +0.00027 |

The other 55 exclude the five previously identified crowded wells. Confidence intervals are from 20,000 batch-stratified well bootstrap draws. Unedited windows contribute the original four-component metric values. The hindsight rows use label-informed selection to measure the opportunity in the authenticated candidate pool.

The strict learned policy selected 44 windows. Its relaxed version selected 44, adding misses in 1. Hindsight selected 40 adjacent-agreement windows.

The learned policy's extra false trace occurred in well 2559e1f3 at row 96,000. The incumbent's best scored pair F was 0.686. The donor had no eligible scorer match, even though bidirectional overlap in the central window was 65.1% and the adjacent reciprocal association passed. The swap lost one match and added one false trace.

**No policy with adjacent agreement passed the promotion gate. No Kaggle submission was made.** The tested cohorts, checkpoints, and Kaggle test archive stayed outside tuning.

Per-window decisions, immutable split checks, the model digest, and paired metrics remain in the local experiment directory.
