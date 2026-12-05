# Donor filtering against the 0.7783 ConvNeXt recovery entry

Kaggle entry **59390142** is the control. Its public Curve-PQ is **0.7783**. The exact deployed policy retained the original ConvNeXt traces and added selected legacy-decoder curves. All paired comparisons in this study preserve the original ConvNeXt traces. [Official submissions](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/submissions)

The control replays at **0.78084** on the **60 wells and 2,175 scored windows** in calib_60. Because its final thresholds were fitted on all 60 wells, the study also compares against the original fold-held-out recovery policy. Its four metrics reproduced the archived fold-held-out comparison within 0. Earlier audits had used these wells. The sealed cohorts stayed closed.

The whole-trace policies score an additional candidate and test replacing an existing donor. The regional policies restrict edits to 1,600-row cores. Candidate features include local ink and contrast against neighboring pixels, vertical span, separation from ConvNeXt, and support in adjacent cores. A regional replacement also requires a spatially competing retained donor. The two fixed probes use preset optical support thresholds.

The recorded submission gate requires +0.002 or more mean gain, a positive lower bound on the paired 95% interval, at least five improved wells, fewer missed curves, and zero scored windows with more false traces. Both baseline comparisons must pass. The original ConvNeXt predictions remain present on every well. The bootstrap uses 20,000 resamples grouped by well within batch.

## Paired validation

| Policy | Reference | Δ Curve-PQ | 95% interval | Δ missed/window | Δ false/window | Windows with more false traces | Improved / declined wells | Added / removed edits | Gate |
|---|---|---:|---|---:|---:|---:|---:|---:|---|
| Whole addition | Exact 0.7783 policy | -0.00023 | [-0.00059, +0.00000] | +0.00000 | +0.00181 | 3 | 0 / 3 | 3 / 0 | Fail |
| Whole addition | Original held-out replay | -0.00023 | [-0.00059, +0.00000] | +0.00000 | +0.00181 | 3 | 0 / 3 | 3 / 0 | Fail |
| Whole replacement | Exact 0.7783 policy | +0.00000 | [+0.00000, +0.00000] | +0.00000 | +0.00000 | 0 | 0 / 0 | 0 / 0 | Fail |
| Whole replacement | Original held-out replay | +0.00000 | [+0.00000, +0.00000] | +0.00000 | +0.00000 | 0 | 0 / 0 | 0 / 0 | Fail |
| Learned regional addition | Exact 0.7783 policy | +0.00000 | [+0.00000, +0.00000] | +0.00000 | +0.00000 | 0 | 0 / 0 | 0 / 0 | Fail |
| Learned regional addition | Original held-out replay | +0.00000 | [+0.00000, +0.00000] | +0.00000 | +0.00000 | 0 | 0 / 0 | 0 / 0 | Fail |
| Tuned optical filter | Exact 0.7783 policy | +0.00000 | [+0.00000, +0.00000] | +0.00000 | +0.00000 | 0 | 0 / 0 | 0 / 0 | Fail |
| Tuned optical filter | Original held-out replay | +0.00000 | [+0.00000, +0.00000] | +0.00000 | +0.00000 | 0 | 0 / 0 | 0 / 0 | Fail |
| Regional replacement | Exact 0.7783 policy | -0.00001 | [-0.00002, +0.00000] | +0.00000 | +0.00000 | 0 | 0 / 1 | 1 / 1 | Fail |
| Regional replacement | Original held-out replay | -0.00001 | [-0.00002, +0.00000] | +0.00000 | +0.00000 | 0 | 0 / 1 | 1 / 1 | Fail |
| Fixed optical support at 54% | Exact 0.7783 policy | +0.00162 | [-0.00241, +0.00607] | -0.01597 | +0.02974 | 67 | 7 / 8 | 143 / 0 | Fail |
| Fixed optical support at 54% | Original held-out replay | +0.00198 | [-0.00201, +0.00632] | -0.02014 | +0.02974 | 67 | 8 / 8 | 144 / 0 | Fail |
| Fixed optical support at 66% | Exact 0.7783 policy | +0.00061 | [-0.00290, +0.00459] | -0.00932 | +0.02287 | 53 | 5 / 7 | 109 / 0 | Fail |
| Fixed optical support at 66% | Original held-out replay | +0.00097 | [-0.00251, +0.00481] | -0.01349 | +0.02287 | 53 | 6 / 7 | 110 / 0 | Fail |

**No candidate passed the paired gate.** The 0.7783 entry remains the control and Kaggle received no new entry.

The 54% optical probe changed 143 windows and recovered matches in 58. Of the windows with more false traces, 66 proposed traces fell below the official match threshold for every annotation. 1 could match only a truth curve the baseline already matched. [Window-level error breakdown](../runs/convnext-donor-filter/false-trace-breakdown.json)

## Label-informed diagnostics

With labels, the best single whole-trace addition per well had +0.00535 mean headroom under the zero-false-increase rule. The best replacement per well had +0.00322. Allowing one safe addition in each window produced +0.01860 in 518 windows. These choices use annotation knowledge and measure candidate availability.

## Compute

Runpod confirmed **EXITED** for the eight-vCPU pod tfsxjjyn4ibtly. Estimated replay cost was $0.037 at $0.32/hour.

[Paired well results](../runs/convnext-donor-filter/validation.json) · [Promotion protocol](../runs/convnext-donor-filter/protocol.json)
