# Section swap geometry attribution and recovery filter

Replayed the frozen Phase 1C geometry on the Mac. The reference is Kaggle entry 59390142 with a public score of 0.7783. Its local Curve-PQ was 0.780837 on all 60 and 0.801853 on the other 55. The earlier five crowded wells are excluded from the other 55. All sealed cohorts stayed closed.

## Why the geometry worsened

The original fixed selector used overlap at eight pixels to choose a donor. The official metric samples each polyline every pixel and uses a four-pixel matching radius against the annotation. Agreement between model paths can be high even when one path loses official point support.

The split control reapplied the original 2,279 edits with the ConvNeXt core as the replacement. The same cut points reproduced part breaks and any resampling phase changes. Of the 1,148 losses with identical match, miss and false counts, 392 also fell in the split control and 75 lost at least half as much there. The original donor edit was worse than its split control in 1,087 windows. Median weaker-direction overlap among directly edited loss windows was 100.00% at eight pixels and 99.96% at four pixels. Prior losses by donor source were 1,134 legacy, 6 Curve2Former and 8 in windows without a direct edit.

The edited ConvNeXt identity had an original assignment and could be compared against that same annotation in 1,116 loss windows. Substituting its donor reduced pair F in 1,087 of those windows. Precision was lower in 1,007 and recall in 261. Mean changes were -0.760 and -0.630 percentage points. The lower-F donor paths had 2.40 times as many one-pixel scorer samples at a median depth ratio of 1.00. Their added path length was poorly placed for the scorer, despite high agreement with the incumbent. Among the lower-F pairs, 11.3% of the annotation points that lost support were within five pixels of the donor. This assignment-level audit fixes the original target curve and measures point support independently of any reassignment.

The earlier fixed rule recovered one annotation in well `803c8cd5` at row 59,200. Arc length through that core was 13,995 pixels for ConvNeXt and 3,004 for the donor, with similar depth coverage. The swap suppresses excess path traversal while preserving the track. A direct assignment check confirmed that Tight agreement and shorter path preserved the same annotation.

## Filters and validation

The interpretable filter accepts adjacent-agreement nominations only if both directions cover at least 90% within four pixels, the donor is at most 65% as long, and its depth span is within 5% of the incumbent. It is a retrospective diagnostic rule motivated by the known recovery. No well or depth coordinates enter the rule. The other two rules used training labels only. They calibrate geometric cutoffs or learn from precise overlap, length ratio and RGB ridge features. They reused real ConvNeXt and legacy crops from 66 original backbone training wells, split 33 for fitting and 33 for threshold selection. They saw no Curve2Former source in training. All three filters can veto a fixed-policy nomination.

Training produced 91 nominations for fitting and 32 for threshold selection. The compression cutoff was `None` (minimum four-pixel overlap, maximum arc ratio). The learned cutoff was `None` (minimum predicted gain, maximum predicted risk). Those crops contained 0 additional matches after swapping. A null cutoff means the training selection abstained.

As a label-aware diagnostic, keeping only positive windows from the original complete fixed-rule replay, with no increase in misses or false traces, yields +0.000598 on all 60 and +0.000648 on the other 55. This diagnostic reuses logged whole-plan outcomes. Physically reassembling only a subset can change those outcomes.

### Public 0.7783 entry replay

| Filter | Wells | Score | Paired change [95% CI] | Improved wells | Windows with more false traces | Prior recovery retained |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Tight agreement and shorter path | 60 | 0.780915 | +0.000078 [-0.000000003, +0.000232418] | 6 | 0 | 1 |
| Tight agreement and shorter path | 55 | 0.801937 | +0.000084 [-0.000000144, +0.000252860] | 2 | 0 | 1 |
| Training-calibrated compression | 60 | 0.780837 | +0.000000 [+0.000000000, +0.000000000] | 0 | 0 | 0 |
| Training-calibrated compression | 55 | 0.801853 | +0.000000 [+0.000000000, +0.000000000] | 0 | 0 | 0 |
| Training-fitted geometry and ink | 60 | 0.780837 | +0.000000 [+0.000000000, +0.000000000] | 0 | 0 | 0 |
| Training-fitted geometry and ink | 55 | 0.801853 | +0.000000 [+0.000000000, +0.000000000] | 0 | 0 | 0 |

### Fold-held-out reference

| Filter | Wells | Score | Paired change [95% CI] | Improved wells | Windows with more false traces | Prior recovery retained |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Tight agreement and shorter path | 60 | 0.778562 | +0.000078 [-0.000000001, +0.000232430] | 6 | 0 | 1 |
| Tight agreement and shorter path | 55 | 0.800287 | +0.000084 [-0.000000144, +0.000252860] | 2 | 0 | 1 |
| Training-calibrated compression | 60 | 0.778485 | +0.000000 [+0.000000000, +0.000000000] | 0 | 0 | 0 |
| Training-calibrated compression | 55 | 0.800203 | +0.000000 [+0.000000000, +0.000000000] | 0 | 0 | 0 |
| Training-fitted geometry and ink | 60 | 0.778485 | +0.000000 [+0.000000000, +0.000000000] | 0 | 0 | 0 |
| Training-fitted geometry and ink | 55 | 0.800203 | +0.000000 [+0.000000000, +0.000000000] | 0 | 0 | 0 |

Paired uncertainty uses a 20,000-draw bootstrap stratified by batch. The submission gate requires a gain of at least 0.002, a positive lower bound, at least five improved wells, fewer misses, zero windows with an increased false-trace count and zero wells emptied by the filter on both references.

**No filter qualified for Kaggle submission.**
