# Phase 4A-0 training regime and target audit

The immutable training manifest supplied 5,018 distinct wells across eleven batches. The annotation CSVs contained 194,750 official scored windows. The maximum observed was 31 identities in one window. The analysis decoded no training images for prevalence.

| Condition | Wells | Scored windows |
|---|---:|---:|
| Earliest annotated zone starts before row 3,200 / window is 0 or 1 | 4,272 / 5,018 (85.13%) | 8,457 / 194,750 (4.34%) |
| At least 8 true curves | 1,538 / 5,018 (30.65%) | 50,270 / 194,750 (25.81%) |
| A scored curve has within-window horizontal standard deviation below 3 px | 2,165 / 5,018 (43.14%) | 34,697 / 194,750 (17.82%) |
| More than 22 true curves | 45 / 5,018 (0.90%) | 46 / 194,750 (0.02%) |
| More than 48 true curves | 0 / 5,018 (0.00%) | 0 / 194,750 (0.00%) |

Eligibility uses the official arc-length sampler and zone clipper, including separate parts, the minimum 50 px rule and inclusive window boundaries. A well qualifies once when any scored window meets the criterion. Horizontal standard deviation is over all retained arc-length samples of an individual curve in one window. The early-window measurement uses the printed scan coordinates. It does not identify whether the content is a header.

### Header-region comparisons

| Calibration well | Zone starts at row | Scored windows 0 or 1 |
|---|---:|---:|
| 63fae5bf | 0.1 | 2 / 2 (100.00%) |
| d0ea76a6 | 0.6 | 2 / 11 (18.18%) |
| c3fd7c55 | 1 | 2 / 4 (50.00%) |

### Straight annotation segments

The strict definition counts an entire null-delimited part containing exactly two source vertices. The edge definition also includes consecutive vertices in longer polylines. Distances are in native pixels.

| Scope | Denominator | abs(dx) > 20 | abs(dy) > 100 | Either |
|---|---:|---:|---:|---:|
| Train, two-vertex parts | 57,609 | 1,145 | 5,078 | 6,192 (10.75%) |
| Train, all adjacent edges | 264,105,743 | 17,825,178 | 283,875 | 18,108,384 (6.86%) |
| 63fae5bf window 0, two-vertex parts intersecting the zone | 0 | 0 | 0 | 0 (no eligible parts) |
| 63fae5bf window 0, all source edges intersecting the zone | 129 | 18 | 0 | 18 (13.95%) |

Two-vertex parts account for 57,609 / 486,636 (11.84%) training parts. 655 / 5,018 (13.05%) training wells have at least one two-vertex part exceeding either threshold. In 63fae5bf window 0, the long horizontal displacements occur inside longer annotated polylines. These coordinates establish drawn segments, but cannot establish the underlying printed ink or the annotator’s intent.

### Stride-2 representation gate

Native input x is encoded as the nearest 2 px bin plus a continuous residual. Each even y has a single median x per identity. Disjoint 1,600-row cores use 64-row halos, preserve ground-truth IDs across boundaries, split when more than two even rows are missing and drop parts with fewer than two vertices. The official Mac Python scorer evaluates 1,600-row windows. This calibration diagnostic uses labels only and fits no parameters.

| Well | Curve-PQ | Matched/window | Missed/window | Extra/window |
|---|---:|---:|---:|---:|
| 63fae5bf | 0.998335 | 1.000000 | 0.000000 | 0.000000 |
| d0ea76a6 | 0.999474 | 13.636364 | 0.000000 | 0.000000 |
| d4712206 | 0.999944 | 1.923077 | 0.000000 | 0.000000 |
| c3fd7c55 | 0.997583 | 9.000000 | 0.000000 | 0.000000 |
| a9cb5ac1 | 0.999980 | 11.196429 | 0.000000 | 0.000000 |
| 1c958db5 | 0.999564 | 11.215686 | 0.000000 | 0.000000 |
| e0ad880c | 0.995306 | 2.000000 | 0.000000 | 0.000000 |
| e3638132 | 0.999973 | 11.180328 | 0.000000 | 0.000000 |
| 3cb9e4b0 | 0.999132 | 10.092308 | 0.000000 | 0.000000 |
| 2559e1f3 | 0.999932 | 10.153846 | 0.000000 | 0.000000 |

Bottom ten **0.998922**. Five large crowded wells **0.999716**. Both exceed the 0.980 gate. The measured residual is small and nonzero. These scores isolate target representation by granting the decoder perfect positions, visibility, and identity.

[Per-well receipts and full denominator counts](../runs/phase4a_curve2former/mac)
