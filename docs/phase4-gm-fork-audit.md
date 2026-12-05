# Phase 4 bottom-10 oracle audit · 2026-12-05

**Latest result.** Production CUDA reproduced all ten archived scores exactly. Perfect foreground lifted bottom-10 Curve-PQ from 0.350780 to 0.607646. Prioritize foreground recovery with the frozen decoder. [Completed CUDA audit and Phase 4 decision](#cuda-architectural-fork--5-december-2026)

**Fork verdict: undetermined.** The original Phase 1C producer reduced the 60 held-out score vectors to means before saving them. The local export also omitted the section intermediates that would permit reconstruction. A true bottom-10 ranking is a prerequisite for this experiment.

## Competition readback

| Entry | Official status | Public Curve-PQ |
|---|---|---:|
| 59253722 original control | Complete | 0.7535 |
| 59319834 compact 0.5 px RDP | Error | Unscored |
| 59322094 frozen ConvNeXt v2 | Complete | 0.7771 |

Kaggle reported `well 7bf7faa2: curve 16 needs at least two points` for the compact entry. The team submission-limits API returned zero valid submissions today UTC, eight total and five allowed now. This audit used zero uploads and zero GPU spend.

| Public leaderboard | Rank | Score | Gap from our team |
|---|---:|---:|---:|
| Leader | 1 | 0.9071 | 0.1300 |
| Prize cutoff | 8 | 0.8957 | 0.1186 |
| Moran Zavdi (team 17485058) | 84 | 0.7771 | 0.0000 |

Read-only Kaggle CLI leaderboard export and authenticated submission history/limits, retrieved on December 5 UTC. [Public leaderboard](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/leaderboard) · [Team submissions](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/submissions)

## Calibration evidence

ConvNeXt v2 OOF **0.76509149**; HRNet-W32 OOF **0.76261889**; HRNet minus ConvNeXt **-0.00247260**. The five ConvNeXt fold lists cover the same 60 IDs as the HRNet per-well file. HRNet's mean was recomputed from the individual rows. ConvNeXt's mean was verified against the saved report for cutoff 0.4.

| Cohort and decoder | Wells | Mean PQ |
|---|---:|---:|
| All calibration wells, frozen Track B replay | 60 | 0.773942 |
| Oracle12, same replay | 12 | 0.872422 |
| Complement of oracle12, same replay | 48 | 0.749322 |
| Oracle12, true foreground added (1A) | 12 | 0.915193 |
| Oracle12, perfect foreground (1B) | 12 | 0.937057 |

Oracle12 was easier under the same decoder. Foreground replacement improved that subset by 0.06463. Its seeded batch-stratified selection establishes neither the true OOF bottom-10 membership nor their failure mechanism.

All-60 OOF mean deficit is 0.234909 (100% of total deficit). Mean matched, missed and extra per window were 2.738371, 1.735360 and 0.519645. The three-way loss decomposition requires window-level denominators before averaging.

## Phase 0 test domain

| Feature, 1,000 scans | Min | p25 | p50 | p75 | Max |
|---|---:|---:|---:|---:|---:|
| width | 385.000 | 1010.000 | 1700.000 | 1701.000 | 5100.000 |
| height | 641.000 | 26340.750 | 47854.000 | 92442.000 | 207957.000 |
| luma | 146.606 | 216.007 | 229.175 | 238.161 | 251.061 |
| chroma | 0.000 | 1.121 | 4.379 | 11.420 | 86.449 |

The test-domain match fraction, bottom-5/10/15 and top-45 tables, bottom-10 vs top-50 geometry, per-well oracle comparisons, identity retention and five overlays all depend on the unavailable ranking. No diagnostic overlays were generated.

## Integrity

All five file digests matched. Only split metadata was used for the disjointness checks.

- split `54faca5ec6ccbcd9f3f7188c21988596c764846445122dd805c4eefc696115d8`
- partition `6646003a10b31cc6058319de55d688c7bdd2174661b5e748eaa804321686dd32`
- ema `db65a37c232d554a989d3c26de66de5a503000b8f2e5da958dc8f37c9fbfac9e`
- config `5c536a91de4756307fe6ab9ae95ba5939c79ae5f35c6ffc8ce6f1bb03e5dc19b`
- hrnet `df76b2f3fe3b276729fc5f1f14a8db17f67ef109fc85cd6d98c229ca81ae7b65`

```python
assert len(calib_ids) == 60
assert set(train_ids).isdisjoint(calib_ids)
assert set(calib_ids).isdisjoint(tier1_ids | phase2_ids | reserve_ids | lockbox_ids)
```

## Missing inputs and execution boundary

```text
Traceback (most recent call last):
  File "/tmp/rogii_gm_report.py", line 50, in <module>
    if 'per_well' not in cn: raise KeyError(f"ConvNeXt OOF per_well missing in standalone-section-oof.json; available keys = {list(cn)}")
                             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
KeyError: "ConvNeXt OOF per_well missing in standalone-section-oof.json; available keys = ['cutoff', 'oof_curve_pq', 'folds', 'section_examples', 'coverage_floor', 'reports']"
```

Phase 1C's `calibrate_v2.fit_oof` saves cutoff summaries and one pooled model. The original sync included top-level calibration JSON only. Reproduction requires the original ConvNeXt standalone section records (keys, features, labels and parts for all 60 wells), or equivalent fold-specific models and held-out outputs including per-window metrics. Track B per-well scores came from the pooled section model.

Track B also requested frozen 16D vectors at every rasterized truth pixel during inference, including pixels outside the predicted foreground. The original sparse field-cache writer saved selected pixels and sampled pair probes. It did not persist complete truth-pixel probes. The local Phase 3A field backup contains HRNet fields. Exact replay needs the ConvNeXt foreground/embedding cache plus coverage of all newly introduced truth pixels on the ranked wells. Track B used a pooled section filter, so the requested fold-specific filter is a methodological change to that experiment.

## Reviewed CPU evaluation wrapper

The following wrapper was printed before the input gate. Execution, scorer parity and visual classifications remain unverified. The truth mask supplies union foreground while the embedding lookup uses pixel coordinates.

```python
def oracle_pair(well, bottom_ids, gt, zone, img, fields, probes, cfg, heldout, baseline, oof_pq):
    import numpy as np
    import frozen_control as graph
    from track_b import raster, fit_paths, trace_parts
    from oracle_metrics import summarize
    assert well in bottom_ids and len(set(bottom_ids)) == 10
    assert well not in heldout['fit_ids'] and well in heldout['test_ids']
    assert fields['well'] == probes['well'] == well
    direct = graph.metric.score_well(gt, baseline, zone, chunk=1600, details=True)
    assert direct[0] == oof_pq
    mask, truth = raster(gt, zone, img.shape[:2])
    oy, ox = np.nonzero(truth)
    fg, yy, xx, emb = (fields[k] for k in ('fg', 'y', 'x', 'v2_emb'))
    assert fg.shape == img.shape[:2] and emb.shape == (len(yy), 16)
    target = oy.astype(np.int64) * fg.shape[1] + ox
    novel = ~np.isin(target, yy.astype(np.int64) * fg.shape[1] + xx)
    assert np.array_equal(probes['positions'], target)
    assert probes['v2_emb'].shape == (len(target), 16)
    ey, ex = np.r_[yy, oy[novel]], np.r_[xx, ox[novel]]
    vectors = np.concatenate((emb, probes['v2_emb'][novel].astype(np.float16)))
    assert np.isfinite(vectors).all()
    section_cfg = dict(cfg, section=dict(cfg['section'], model=heldout['model']))
    outputs = {}
    for name in ('Oracle 1A', 'Oracle 1B'):
        prob = fg.copy()
        if name == 'Oracle 1B':
            prob[mask] = 0
        prob[oy, ox] = 255
        parts, rows = fit_paths(prob, ey, ex, vectors, cfg['graph']['THR'], cfg)
        pred = trace_parts(parts, rows, img, section_cfg)
        outputs[name] = (summarize(gt, pred, zone, len(img)), pred)
    return outputs

```

## December 5 revision · Track B ranking

Five immutable hashes passed again. All 60 calibration IDs are distinct and disjoint from training and the 455 sealed IDs. Step 1 used CPU only.

### Score concentration

Track B mean 0.773942, HRNet OOF mean 0.762619, per-well best-of-two mean 0.785978. Both below 0.60 on 14 wells. Only ConvNeXt below 0.60 on 0. The best-of-two value uses labels to choose a model.

| Cohort | Mean Curve-PQ | Share of deficit |
| --- | --- | --- |
| Bottom 5 | 0.1946156 | 29.689486% |
| Bottom 10 | 0.3507802 | 47.865349% |
| Bottom 15 | 0.4253379 | 63.552591% |
| Top 45 | 0.8901438 | 36.447409% |
| All 60 | 0.7739423 | 100.000000% |


Exact missed/extra/geometry loss for these groups is unavailable. The saved window denominators cover 12 of 60 wells.

```text
Traceback (most recent call last):
  File "/tmp/rogii-ceil/report.py", line 20, in <module>
    if missing:raise FileNotFoundError(f'Baseline window_metrics missing for {len(missing)} of 60 wells, including {missing[0]}. Track B wells contain only four per-well means.')
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: Baseline window_metrics missing for 48 of 60 wells, including 63fae5bf. Track B wells contain only four per-well means.
```

### Bottom 10

| Well | Batch | V2 | HRNet | Width | Height | MP | True/window | Chroma-ink | Matched | Missed | Extra | Oracle12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 63fae5bf | b05 | 0.000000 | 0.000000 | 1470 | 13430 | 19.742100 | 1.0000 | 0.0927 | 0.0000 | 1.0000 | 0.5000 | False |
| d0ea76a6 | b10 | 0.000000 | 0.000000 | 1650 | 18879 | 31.150350 | 13.6364 | 0.0472 | 0.0000 | 13.6364 | 8.0909 | False |
| d4712206 | b10 | 0.026377 | 0.135264 | 832 | 77514 | 64.491648 | 1.9231 | 0.6488 | 0.1923 | 1.7308 | 2.0769 | False |
| c3fd7c55 | b09 | 0.473326 | 0.551635 | 2550 | 5179 | 13.206450 | 9.0000 | 0.7543 | 4.0000 | 5.0000 | 1.0000 | False |
| a9cb5ac1 | b08 | 0.473374 | 0.516186 | 1700 | 88485 | 150.424500 | 11.1964 | 0.5153 | 4.1786 | 7.0179 | 0.0536 | False |
| 1c958db5 | b02 | 0.477003 | 0.488966 | 1700 | 80742 | 137.261400 | 11.2157 | 0.3690 | 3.7255 | 7.4902 | 0.0392 | False |
| e0ad880c | b11 | 0.478982 | 0.567570 | 2173 | 9994 | 21.716962 | 2.0000 | 0.0000 | 1.0000 | 1.0000 | 0.0000 | False |
| e3638132 | b11 | 0.519902 | 0.503614 | 1700 | 96984 | 164.872800 | 11.1803 | 0.5938 | 4.4918 | 6.6885 | 0.0328 | False |
| 3cb9e4b0 | b03 | 0.521492 | 0.521382 | 1700 | 103164 | 175.378800 | 10.0923 | 0.5343 | 4.1538 | 5.9385 | 0.0923 | True |
| 2559e1f3 | b02 | 0.537344 | 0.535417 | 1700 | 102843 | 174.833100 | 10.1538 | 0.5574 | 4.2769 | 5.8769 | 0.2308 | False |


Total 953.078110 MP. Smallest well c3fd7c55 (13.206450 MP).

### Scan domain

Same Phase 0 BOX thumbnails for all three groups. Each cell gives p25 / p50 / p75.

| Feature | Bottom 10 | Top 50 | Test 1,000 |
| --- | --- | --- | --- |
| width | 1662.500 / 1700.000 / 1700.000 | 1275.000 / 1700.000 / 1700.000 | 1010.000 / 1700.000 / 1701.000 |
| height | 14792.250 / 79128.000 / 94859.250 | 23542.000 / 41479.500 / 95196.500 | 26340.750 / 47854.000 / 92442.000 |
| luma | 208.703 / 213.269 / 216.606 | 214.330 / 229.086 / 237.876 | 216.007 / 229.175 / 238.161 |
| chroma | 5.108 / 21.496 / 22.343 | 2.499 / 4.418 / 8.823 | 1.121 / 4.379 / 11.420 |


Exploratory regime = outside a top-50 quartile with at least 20 percentage points more bottom-10 prevalence. Qualifying tails: [('luma', 'less', np.float64(214.33)), ('chroma', 'greater', np.float64(8.823))]. Their union covers 386/1,000 test scans (38.6%).

### Ground-truth geometry

Official scored 1,600-row windows, 8-row intersections inside the annotated zones. Distinct curves use the official minimum length. Active counts pool occupied sampled rows, spans pool curve-windows, and rates pool one fraction per window with sampled support. Crowding uses distinct curve, row and x intersections. Percentiles are p50 / p90 / p99 / max.

| Quantity | Bottom 10 | Top 50 |
| --- | --- | --- |
| Curves/window | 11.000 / 11.000 / 19.060 / 22.000 | 3.000 / 10.000 / 12.000 / 22.000 |
| Curves/occupied row | 10.000 / 11.000 / 15.000 / 15.000 | 3.000 / 10.000 / 12.000 / 13.000 |
| Horizontal span px | 57.000 / 147.000 / 332.638 / 626.418 | 78.030 / 243.132 / 501.110 / 992.300 |
| Span % width | 3.372 / 8.660 / 19.132 / 27.730 | 4.765 / 15.191 / 33.199 / 79.450 |
| Fold-back fraction | 0.000 / 0.000 / 0.000 / 0.000 | 0.000 / 0.000 / 0.000 / 0.005 |
| Crowded fraction | 0.657 / 0.724 / 0.769 / 0.792 | 0.000 / 0.455 / 0.648 / 0.875 |


### One-well MPS parity and throughput · stopped

The 13.20645 MP pilot `c3fd7c55` scored **0.41264991** with the frozen graph and pooled section filter on MPS. Its archived CUDA score was **0.47332611**. Signed difference **-0.06067621** exceeded the allowed ±0.025. The comparison did not isolate the cause. This local forward pass used float32 on Metal. Track B's CUDA forward used bfloat16 autocast.

| Check | Result |
|---|---:|
| Logit min / max / SD | -14.5902 / 7.5948 / 2.2234 |
| Vertex PR-AUC, equal-sized sampled in-zone background | 0.981305 |
| Mean RGB intensity, true raster / in-zone background | 94.21 / 224.24 |
| Mean RGB channel range, true raster / background | 127.36 / 11.03 |
| Oracle 1B reversed-ID-order check | Bit-identical outputs and zero PQ delta |
| Portable window-average vs official portable well score | 0.0 |
| Model load and inference | 31.876 s |
| End-to-end pilot / throughput | 40.355 s / 0.327260 MP/s |
| Linear projection for 953.078110 MP | 48.54 minutes |

The projection includes model loading and pilot-only assertions. Actual cloud throughput was unmeasured. At the previous L4 rate of $0.69/hour, a 5–9 minute burst would cost about $0.06–$0.10, conditional on that runtime. This run used $0 in cloud GPU charges and zero Kaggle uploads.

**Three-ceiling verdict: undetermined.** The pilot failed baseline parity. The ten-well foreground, linking/filter and residual ceilings and the five overlays were not produced. Even with parity, Track B assigns existing parts by majority proximity to truth. A residual after that operation measures the tested pipeline, and can include assignment, filtering and rasterization losses as well as skeleton loss.

#### Executed evaluation wrapper

```python
def run_oracles(w, gt, z, img, cfg, fields, check):
    import numpy as np
    from track_b import raster, fit_paths, trace_parts
    from oracle_metrics import assign_parts, summarize
    prob, yy, xx, emb, ty, tx, truth_emb = fields
    def identity_free(order, mode):
        zone, true = raster(order, z, img.shape[:2])
        oy, ox = np.nonzero(true)
        np.testing.assert_array_equal(oy, ty)
        np.testing.assert_array_equal(ox, tx)
        p = prob.copy()
        y, x, vectors = yy, xx, emb
        if mode != 'Baseline':
            if mode == 'Oracle 1B':
                p[zone] = 0
            p[oy, ox] = 255
            novel = ~np.isin(oy * p.shape[1] + ox, yy.astype(np.int64) * p.shape[1] + xx)
            y, x = np.r_[yy, oy[novel]], np.r_[xx, ox[novel]]
            vectors = np.concatenate((emb, truth_emb[novel]))
        parts, rows = fit_paths(p, y, x, vectors, cfg['graph']['THR'], cfg)
        return parts, trace_parts(parts, rows, img, cfg)
    pools = {mode: identity_free(gt, mode) for mode in ('Baseline','Oracle 1A','Oracle 1B')}
    if check:
        shuffled = list(reversed(gt))
        repeated = identity_free(shuffled, 'Oracle 1B')
        assert canonical(repeated) == canonical(pools['Oracle 1B'])
        assert scalar_pq(shuffled,repeated[1],z) == scalar_pq(gt,pools['Oracle 1B'][1],z)
    results = {}
    for mode,pair in pools.items():
        results[mode] = [summarize(gt,p,z,len(img)) for p in pair]
    results['Oracle 3'] = [summarize(gt,p,z,len(img),deletion=True) for p in pools['Baseline']]
    for mode, source in [('Oracle 2B','Baseline'),('Oracle 1B+2B','Oracle 1B')]:
        results[mode] = [summarize(gt,assign_parts(p,gt,z),z,len(img)) for p in pools[source]]
    return results,pools
```

#### Pilot log

```text
device mps logit min/max/std -14.590214 7.594839 2.223398 vertex AP 0.9813052022864552 positive/negative luma [np.float64(94.20528627312271), np.float64(224.2368294062659)] chroma [np.float64(127.35622339283233), np.float64(11.033020836471776)] inference seconds 31.87619937490672
signed CUDA difference -0.06067620688918002 scorer difference 0.0 end-to-end MP/s 0.3272596111747144 projected minutes 48.53833050050995
Traceback (most recent call last):
  File "/tmp/rogii-ceil/gate.py", line 58, in <module>
    try:run('c3fd7c55','mps')
        ^^^^^^^^^^^^^^^^^^^^^
  File "/tmp/rogii-ceil/gate.py", line 53, in run
    assert abs(delta)<=.025 and par==0,(delta,par)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: (np.float64(-0.06067620688918002), np.float64(0.0))
```

## CUDA architectural fork · 5 December 2026

**Phase 4 direction. Prioritize foreground recovery with the frozen ConvNeXt v2 graph as the paired control.** Substituting rasterized truth for foreground raised post-filter Curve-PQ from 0.350780 to 0.607646 and improved all ten wells. Across 348 scored windows, pooled crossing retention rose from 96/1,083 to 291/1,083 and gap retention from 561/1,904 to 911/1,904. These are calibration measurements using truth at inference. They do not estimate a leaderboard score.

**The 0.403962 residual does not establish an irreducible skeletonization ceiling.** On identical perfect ink, the guarded ground-truth branch assignment averaged 0.596038, below the ordinary production graph at 0.607646. The two operations trade crossing and gap performance: branch assignment retains 529 crossings but only 688 gaps. On native v2 ink its PQ falls to 0.289469. The preregistered contrasts telescope algebraically, but one is negative. They cannot support three mutually exclusive, nonnegative architectural loss estimates.

The five large, crowded scans are the clearest reason to avoid using the branch score as a training target. On perfect ink they score 0.602557 with the frozen decoder and 0.407020 after guarded branch assignment. On the five smaller scans the same change raises PQ from 0.612735 to 0.785057. For the next controlled experiment, change only foreground supervision, hold linking fixed, and report the same per-well PQ, crossing, gap and false-trace counts. Keep the section filter as a separate ablation: it gains 0.045563 on native ink but costs 0.026829 on perfect ink. A direct curve-instance model remains a comparison for the crowded scans; these results cannot justify abandoning the frozen decoder.

### Integrity and CUDA parity

The on-pod frozen artifact checks verified all four digests listed below. The split and partition metadata placed all ten IDs inside calib_60 and outside the 5,018 training and 455 sealed wells. The diagnostic decoded only allowlisted well records.

| Frozen artifact | SHA-256 |
|---|---|
| Split | `54faca5ec6ccbcd9f3f7188c21988596c764846445122dd805c4eefc696115d8` |
| Linker partition | `6646003a10b31cc6058319de55d688c7bdd2174661b5e748eaa804321686dd32` |
| ConvNeXt v2 EMA | `db65a37c232d554a989d3c26de66de5a503000b8f2e5da958dc8f37c9fbfac9e` |
| ConvNeXt v2 config | `5c536a91de4756307fe6ab9ae95ba5939c79ae5f35c6ffc8ce6f1bb03e5dc19b` |

| Well | Archived Track B | Production CUDA | Signed difference |
|---|---:|---:|---:|
| 63fae5bf | 0.000000000000 | 0.000000000000 | +0.000000000000 |
| d0ea76a6 | 0.000000000000 | 0.000000000000 | +0.000000000000 |
| d4712206 | 0.026377365524 | 0.026377365524 | +0.000000000000 |
| c3fd7c55 | 0.473326112761 | 0.473326112761 | +0.000000000000 |
| a9cb5ac1 | 0.473374368381 | 0.473374368381 | +0.000000000000 |
| 1c958db5 | 0.477003376263 | 0.477003376263 | +0.000000000000 |
| e0ad880c | 0.478982235546 | 0.478982235546 | +0.000000000000 |
| e3638132 | 0.519902089736 | 0.519902089736 | +0.000000000000 |
| 3cb9e4b0 | 0.521492307799 | 0.521492307799 | +0.000000000000 |
| 2559e1f3 | 0.537343732192 | 0.537343732192 | +0.000000000000 |

Pilot truth and in-zone background mean RGB intensities were 94.2053 and 224.2368. Mean chroma (max minus min channel) was 127.3562 and 11.0330. Reordering ground-truth identities preserved the perfect mask and the byte fingerprints of both pre- and post-filter predictions. The signed PQ difference was 0.0.

Maximum absolute additive-loss identity residual over all wells, windows and conditions was 1.11e-16. Each scored window used D = matched + 0.5 × (missed + extra). Miss and extra losses are their respective half-counts divided by D. Matched geometry loss is the remaining matched credit after subtracting PQ.

### Bottom-10 means

Each well has equal weight. Within a well, each scored 1,600-row window has equal weight. The final two columns pool retained and eligible events. A denominator of zero means there were no eligible events.

| Condition | Curve-PQ | Miss loss | Extra loss | Geometry loss | Matched/window | Missed/window | Extra/window | Crossings retained | Gaps retained |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline, pre-filter | 0.305217 | 0.316239 | 0.337161 | 0.041383 | 2.789237 | 5.350566 | 5.219136 | 115/1083 | 584/1904 |
| Baseline, post-filter | 0.350780 | 0.466466 | 0.134916 | 0.047837 | 2.601894 | 5.537910 | 1.211648 | 96/1083 | 561/1904 |
| 2B branches on v2 ink | 0.289469 | 0.482210 | 0.184071 | 0.044250 | 2.617983 | 5.521821 | 3.294865 | 117/1083 | 284/1904 |
| 1B, pre-filter | 0.634475 | 0.167304 | 0.141633 | 0.056588 | 4.791380 | 3.348424 | 3.099006 | 342/1083 | 922/1904 |
| 1B, post-filter | 0.607646 | 0.304864 | 0.029184 | 0.058306 | 4.262895 | 3.876909 | 0.566426 | 291/1083 | 911/1904 |
| 1B + 2B parts | 0.590457 | 0.251156 | 0.121291 | 0.037096 | 3.955816 | 4.183988 | 1.976598 | 345/1083 | 424/1904 |
| 1B + 2B branches | 0.596038 | 0.227444 | 0.138412 | 0.038105 | 4.235287 | 3.904517 | 2.345203 | 529/1083 | 688/1904 |

### Three-ceiling partition

| Diagnostic contrast | Bottom-10 Curve-PQ difference | Share of baseline deficit |
|---|---:|---:|
| Foreground replacement with frozen decoder | +0.256866 | 39.57% |
| Ground-truth identity assignment to junction-cut branches on perfect ink | -0.011608 | -1.79% |
| Residual after perfect ink and branch identity assignment | +0.403962 | 62.22% |

Branch assignment on native v2 ink changes the production baseline by -0.061311. Assigning raw branches instead of post-graph parts on perfect ink changes PQ by +0.005581. The residual includes branch geometry, clipping, majority assignment and metric sampling. The experiment cannot attribute all of it uniquely to binarization.

Perfect foreground improves 10/10 wells. On the same perfect foreground, guarded branch assignment scores below the frozen graph and filter on 5/10 wells. Raw branches score below post-graph parts on 6/10 wells. These signed differences test whether each successive operation actually dominates the preceding one.

### Score differences by scan size

This descriptive split uses the gap between 64.5 and 137.3 megapixels in these ten scans. All five large scans have more than ten annotated curves per window on average.

| Scans | Baseline | Perfect ink, frozen decoder | Perfect ink, guarded branches | Guarded branches on v2 ink |
|---|---:|---:|---:|---:|
| Five smaller scans | 0.195737 | 0.612735 | 0.785057 | 0.217074 |
| Five larger scans | 0.505823 | 0.602557 | 0.407020 | 0.361864 |

### Per-well results

#### 63fae5bf · 2 windows

| Condition | Curve-PQ | Miss loss | Extra loss | Geometry loss | Matched/window | Missed/window | Extra/window | Crossings retained | Gaps retained |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline, pre-filter | 0.000000 | 0.291667 | 0.708333 | 0.000000 | 0.000000 | 1.000000 | 2.500000 | 0/0 | 0/1 |
| Baseline, post-filter | 0.000000 | 0.750000 | 0.250000 | 0.000000 | 0.000000 | 1.000000 | 0.500000 | 0/0 | 0/1 |
| 2B branches on v2 ink | 0.000000 | 1.000000 | 0.000000 | 0.000000 | 0.000000 | 1.000000 | 0.000000 | 0/0 | 0/1 |
| 1B, pre-filter | 0.798738 | 0.000000 | 0.166667 | 0.034595 | 1.000000 | 0.000000 | 0.500000 | 0/0 | 0/1 |
| 1B, post-filter | 0.448107 | 0.500000 | 0.000000 | 0.051893 | 0.500000 | 0.500000 | 0.000000 | 0/0 | 0/1 |
| 1B + 2B parts | 0.500000 | 0.250000 | 0.250000 | 0.000000 | 0.500000 | 0.500000 | 0.500000 | 0/0 | 0/1 |
| 1B + 2B branches | 0.500000 | 0.250000 | 0.250000 | 0.000000 | 0.500000 | 0.500000 | 0.500000 | 0/0 | 0/1 |

#### d0ea76a6 · 11 windows

| Condition | Curve-PQ | Miss loss | Extra loss | Geometry loss | Matched/window | Missed/window | Extra/window | Crossings retained | Gaps retained |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline, pre-filter | 0.000000 | 0.375055 | 0.624945 | 0.000000 | 0.000000 | 13.636364 | 21.454545 | 0/304 | 0/66 |
| Baseline, post-filter | 0.000000 | 0.600938 | 0.399062 | 0.000000 | 0.000000 | 13.636364 | 8.090909 | 0/304 | 0/66 |
| 2B branches on v2 ink | 0.000000 | 0.739337 | 0.260663 | 0.000000 | 0.000000 | 13.636364 | 5.545455 | 0/304 | 0/66 |
| 1B, pre-filter | 0.417054 | 0.178364 | 0.312684 | 0.091899 | 7.454545 | 6.181818 | 11.181818 | 12/304 | 33/66 |
| 1B, post-filter | 0.411118 | 0.358477 | 0.116836 | 0.113568 | 6.727273 | 6.909091 | 3.000000 | 9/304 | 27/66 |
| 1B + 2B parts | 0.580727 | 0.214644 | 0.123894 | 0.080734 | 7.818182 | 5.818182 | 3.454545 | 21/304 | 41/66 |
| 1B + 2B branches | 0.679698 | 0.146128 | 0.112458 | 0.061716 | 9.454545 | 4.181818 | 3.272727 | 123/304 | 65/66 |

#### d4712206 · 26 windows

| Condition | Curve-PQ | Miss loss | Extra loss | Geometry loss | Matched/window | Missed/window | Extra/window | Crossings retained | Gaps retained |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline, pre-filter | 0.037285 | 0.203253 | 0.745859 | 0.013603 | 0.346154 | 1.576923 | 5.115385 | 0/0 | 0/0 |
| Baseline, post-filter | 0.026377 | 0.357809 | 0.607692 | 0.008121 | 0.192308 | 1.730769 | 2.076923 | 0/0 | 0/0 |
| 2B branches on v2 ink | 0.041655 | 0.847633 | 0.102071 | 0.008641 | 0.307692 | 1.615385 | 0.269231 | 0/0 | 0/0 |
| 1B, pre-filter | 0.956725 | 0.030861 | 0.007372 | 0.005043 | 1.461538 | 0.461538 | 0.115385 | 0/0 | 0/0 |
| 1B, post-filter | 0.956629 | 0.040575 | 0.000000 | 0.002796 | 1.384615 | 0.538462 | 0.000000 | 0/0 | 0/0 |
| 1B + 2B parts | 0.964938 | 0.032967 | 0.000000 | 0.002095 | 1.461538 | 0.461538 | 0.000000 | 0/0 | 0/0 |
| 1B + 2B branches | 0.959885 | 0.027564 | 0.007372 | 0.005179 | 1.500000 | 0.423077 | 0.115385 | 0/0 | 0/0 |

#### c3fd7c55 · 4 windows

| Condition | Curve-PQ | Miss loss | Extra loss | Geometry loss | Matched/window | Missed/window | Extra/window | Crossings retained | Gaps retained |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline, pre-filter | 0.317443 | 0.191434 | 0.428772 | 0.062351 | 4.500000 | 4.500000 | 11.000000 | 2/13 | 13/42 |
| Baseline, post-filter | 0.473326 | 0.366987 | 0.064583 | 0.095103 | 4.000000 | 5.000000 | 1.000000 | 0/13 | 12/42 |
| 2B branches on v2 ink | 0.557536 | 0.157680 | 0.128268 | 0.156516 | 6.250000 | 2.750000 | 2.250000 | 2/13 | 15/42 |
| 1B, pre-filter | 0.534058 | 0.056624 | 0.293803 | 0.115515 | 7.750000 | 1.250000 | 7.500000 | 7/13 | 11/42 |
| 1B, post-filter | 0.522309 | 0.272533 | 0.079441 | 0.125717 | 5.750000 | 3.250000 | 1.500000 | 6/13 | 9/42 |
| 1B + 2B parts | 0.812577 | 0.088235 | 0.029412 | 0.069776 | 7.500000 | 1.500000 | 0.500000 | 7/13 | 33/42 |
| 1B + 2B branches | 0.803590 | 0.073734 | 0.027778 | 0.094898 | 7.750000 | 1.250000 | 0.500000 | 11/13 | 35/42 |

#### a9cb5ac1 · 56 windows

| Condition | Curve-PQ | Miss loss | Extra loss | Geometry loss | Matched/window | Missed/window | Extra/window | Crossings retained | Gaps retained |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline, pre-filter | 0.442524 | 0.370370 | 0.126076 | 0.061030 | 4.589286 | 6.607143 | 2.410714 | 9/48 | 42/167 |
| Baseline, post-filter | 0.473374 | 0.461884 | 0.003291 | 0.061451 | 4.178571 | 7.017857 | 0.053571 | 9/48 | 43/167 |
| 2B branches on v2 ink | 0.309728 | 0.343216 | 0.322336 | 0.024719 | 3.678571 | 7.517857 | 7.089286 | 9/48 | 11/167 |
| 1B, pre-filter | 0.597396 | 0.243031 | 0.095144 | 0.064429 | 6.482143 | 4.714286 | 1.928571 | 15/48 | 60/167 |
| 1B, post-filter | 0.645565 | 0.286824 | 0.006927 | 0.060684 | 6.214286 | 4.982143 | 0.125000 | 14/48 | 64/167 |
| 1B + 2B parts | 0.408125 | 0.360291 | 0.202835 | 0.028748 | 4.285714 | 6.910714 | 4.035714 | 15/48 | 23/167 |
| 1B + 2B branches | 0.427383 | 0.290529 | 0.220054 | 0.062035 | 5.178571 | 6.017857 | 4.625000 | 23/48 | 47/167 |

#### 1c958db5 · 51 windows

| Condition | Curve-PQ | Miss loss | Extra loss | Geometry loss | Matched/window | Missed/window | Extra/window | Crossings retained | Gaps retained |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline, pre-filter | 0.462890 | 0.437540 | 0.069717 | 0.029852 | 4.019608 | 7.196078 | 1.254902 | 26/113 | 161/309 |
| Baseline, post-filter | 0.477003 | 0.500444 | 0.002451 | 0.020102 | 3.725490 | 7.490196 | 0.039216 | 21/113 | 152/309 |
| 2B branches on v2 ink | 0.437165 | 0.494806 | 0.054335 | 0.013693 | 3.509804 | 7.705882 | 1.019608 | 25/113 | 142/309 |
| 1B, pre-filter | 0.463307 | 0.392591 | 0.112346 | 0.031756 | 4.313725 | 6.901961 | 2.156863 | 89/113 | 174/309 |
| 1B, post-filter | 0.492498 | 0.486542 | 0.003532 | 0.017428 | 3.882353 | 7.333333 | 0.058824 | 79/113 | 176/309 |
| 1B + 2B parts | 0.416996 | 0.505475 | 0.063374 | 0.014155 | 3.372549 | 7.843137 | 1.058824 | 92/113 | 97/309 |
| 1B + 2B branches | 0.416676 | 0.447713 | 0.101489 | 0.034121 | 3.764706 | 7.450980 | 1.745098 | 94/113 | 147/309 |

#### e0ad880c · 7 windows

| Condition | Curve-PQ | Miss loss | Extra loss | Geometry loss | Matched/window | Missed/window | Extra/window | Crossings retained | Gaps retained |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline, pre-filter | 0.364097 | 0.230952 | 0.307143 | 0.097808 | 1.000000 | 1.000000 | 1.428571 | 0/6 | 0/0 |
| Baseline, post-filter | 0.478982 | 0.380952 | 0.000000 | 0.140065 | 1.000000 | 1.000000 | 0.000000 | 0/6 | 0/0 |
| 2B branches on v2 ink | 0.486179 | 0.178571 | 0.178571 | 0.156679 | 1.285714 | 0.714286 | 0.714286 | 0/6 | 0/0 |
| 1B, pre-filter | 0.833641 | 0.012987 | 0.103896 | 0.049476 | 1.857143 | 0.142857 | 1.142857 | 1/6 | 0/0 |
| 1B, post-filter | 0.725510 | 0.178571 | 0.035714 | 0.060205 | 1.571429 | 0.428571 | 0.142857 | 0/6 | 0/0 |
| 1B + 2B parts | 0.926191 | 0.000000 | 0.000000 | 0.073809 | 2.000000 | 0.000000 | 0.000000 | 1/6 | 0/0 |
| 1B + 2B branches | 0.982110 | 0.000000 | 0.000000 | 0.017890 | 2.000000 | 0.000000 | 0.000000 | 6/6 | 0/0 |

#### e3638132 · 61 windows

| Condition | Curve-PQ | Miss loss | Extra loss | Geometry loss | Matched/window | Missed/window | Extra/window | Crossings retained | Gaps retained |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline, pre-filter | 0.460656 | 0.367389 | 0.123391 | 0.048565 | 4.606557 | 6.573770 | 2.442623 | 17/262 | 9/41 |
| Baseline, post-filter | 0.519902 | 0.427320 | 0.001989 | 0.050789 | 4.491803 | 6.688525 | 0.032787 | 17/262 | 9/41 |
| 2B branches on v2 ink | 0.316332 | 0.351497 | 0.313761 | 0.018410 | 3.655738 | 7.524590 | 6.737705 | 18/262 | 3/41 |
| 1B, pre-filter | 0.582194 | 0.260185 | 0.100682 | 0.056939 | 6.163934 | 5.016393 | 2.049180 | 48/262 | 19/41 |
| 1B, post-filter | 0.626455 | 0.299108 | 0.020145 | 0.054292 | 5.983607 | 5.196721 | 0.360656 | 48/262 | 19/41 |
| 1B + 2B parts | 0.399007 | 0.345716 | 0.223617 | 0.031659 | 4.327869 | 6.852459 | 4.524590 | 41/262 | 6/41 |
| 1B + 2B branches | 0.383594 | 0.364670 | 0.225302 | 0.026434 | 4.081967 | 7.098361 | 4.524590 | 67/262 | 7/41 |

#### 3cb9e4b0 · 65 windows

| Condition | Curve-PQ | Miss loss | Extra loss | Geometry loss | Matched/window | Missed/window | Extra/window | Crossings retained | Gaps retained |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline, pre-filter | 0.462541 | 0.335530 | 0.146510 | 0.055419 | 4.400000 | 5.692308 | 2.753846 | 35/173 | 296/1135 |
| Baseline, post-filter | 0.521492 | 0.416130 | 0.006026 | 0.056352 | 4.153846 | 5.938462 | 0.092308 | 28/173 | 283/1135 |
| 2B branches on v2 ink | 0.353196 | 0.347330 | 0.273209 | 0.026265 | 3.584615 | 6.507692 | 5.323077 | 37/173 | 91/1135 |
| 1B, pre-filter | 0.562182 | 0.241258 | 0.132124 | 0.064436 | 5.707692 | 4.384615 | 2.630769 | 104/173 | 549/1135 |
| 1B, post-filter | 0.606845 | 0.329107 | 0.015285 | 0.048763 | 5.092308 | 5.000000 | 0.246154 | 77/173 | 532/1135 |
| 1B + 2B parts | 0.440023 | 0.348468 | 0.174816 | 0.036694 | 4.123077 | 5.969231 | 3.153846 | 107/173 | 199/1135 |
| 1B + 2B branches | 0.416009 | 0.315236 | 0.220206 | 0.048549 | 4.307692 | 5.784615 | 4.107692 | 115/173 | 344/1135 |

#### 2559e1f3 · 65 windows

| Condition | Curve-PQ | Miss loss | Extra loss | Geometry loss | Matched/window | Missed/window | Extra/window | Crossings retained | Gaps retained |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline, pre-filter | 0.504736 | 0.359201 | 0.090859 | 0.045204 | 4.430769 | 5.723077 | 1.830769 | 26/164 | 63/143 |
| Baseline, post-filter | 0.537344 | 0.402201 | 0.014069 | 0.046386 | 4.276923 | 5.876923 | 0.230769 | 21/164 | 62/143 |
| 2B branches on v2 ink | 0.392896 | 0.362029 | 0.207499 | 0.037575 | 3.907692 | 6.246154 | 4.000000 | 26/164 | 22/143 |
| 1B, pre-filter | 0.599454 | 0.257137 | 0.091614 | 0.051796 | 5.723077 | 4.430769 | 1.784615 | 66/164 | 76/143 |
| 1B, post-filter | 0.641425 | 0.296898 | 0.013960 | 0.047718 | 5.523077 | 4.630769 | 0.230769 | 58/164 | 84/143 |
| 1B + 2B parts | 0.455986 | 0.365762 | 0.144964 | 0.033288 | 4.169231 | 5.984615 | 2.538462 | 61/164 | 25/143 |
| 1B + 2B branches | 0.391438 | 0.358868 | 0.219464 | 0.030230 | 3.815385 | 6.338462 | 4.061538 | 90/164 | 43/143 |

### Five worst-window overlays

The window starts at the first row shown below and spans up to 1,600 rows. Ties select the earliest scored window. Each PNG shows the raw scan, ground truth, production output and perfect-foreground guarded branch assignment. The raw panel displays the production reference score. The ground-truth panel uses the self-match score.

| Well and overlay | First row | Production PQ | Perfect-ink branch PQ | What the window shows |
|---|---:|---:|---:|---|
| [63fae5bf](../runs/phase4-gm/cuda/63fae5bf.png) | 0 | 0.00000000 | 0.00000000 | The annotation extends into the blank region right of the printed blue trace. Production returns no scored curve. Guarded branch assignment returns one extra and misses the single target, although the ordinary graph on perfect ink scores 0.8962. |
| [d0ea76a6](../runs/phase4-gm/cuda/d0ea76a6.png) | 0 | 0.00000000 | 0.68470189 | Several labeled paths run through the multicolumn header and into the log tracks. Production matches 0 of 15 and has five extras. Perfect ink plus branch assignment matches 10 of 15. |
| [d4712206](../runs/phase4-gm/cuda/d4712206.png) | 22400 | 0.00000000 | 1.00000000 | The target follows a near-vertical track. The baseline follows other visible ink, with one miss and one extra. The perfect-ink branch trace matches the target exactly under the metric. |
| [c3fd7c55](../runs/phase4-gm/cuda/c3fd7c55.png) | 1600 | 0.40514802 | 0.79170875 | In the dense multitrack plot, production matches four of nine curves and adds two. Perfect ink plus branch assignment recovers eight and adds one. |
| [a9cb5ac1](../runs/phase4-gm/cuda/a9cb5ac1.png) | 84800 | 0.32674928 | 0.41125758 | Several traces nearly coincide in the narrow central track on both sides of the horizontal break. Production matches 6 of 22. The branch oracle matches 8, misses 14, and adds 5. |

### Verbatim executed diagnostic code

Each eligible in-zone vertex votes for its nearest ground-truth curve within four pixels. The 50% denominator includes all vertices in the branch, including those outside the zone. An exact tie goes to the lowest curve index. Branches assigned to one identity remain separate geometric parts of its predicted curve. An unmatched branch is dropped. This rule can reject or shorten a legitimate trace.

The production call imports track_a.production directly. Additional field probes supply the frozen 16D embeddings at rasterized truth pixels. The branch extractor uses production run connectivity before the greedy linker, and votes over the simplified branch vertices with an exact four-pixel Euclidean point-to-segment guard.

```python
def production(net,img,cfg):
    raw,coverage=trace(net,None,img,cfg)
    return raw,integer(raw),coverage

def trace(net,old,img,cfg):
    g=cfg['graph']
    maps,op,y,x,e,_=native_fields(net,old,img,[(g['alpha'],g['sigma'])])
    p,feat=for_graph(maps[0],op,y,x,e,g)
    params(g)
    parts,rows=raw_sections(p,feat)
    params(BASE)
    section=cfg['section']
    return trim(parts,list(rows),section_probability(section['model'],list(rows.values())),
                section['cutoff'],img)

@torch.inference_mode()
def native_fields(net, old, img, policies, pairs=None):
    h,w = img.shape[:2]
    raw_maps = np.empty((len(policies),h,w),np.uint8)
    old_map = np.empty((h,w),np.uint8) if old is not None else None
    y_parts,x_parts,e_parts = [],[],[]
    probes = pairs.reshape(-1,2) if pairs is not None else np.empty((0,2),np.int32)
    probe_vectors = np.zeros((len(probes),22),np.float32)
    for y in range(0,h,1024):
        for x in range(0,w,1024):
            y0,x0=max(0,y-64),max(0,x-64)
            y1,x1=min(h,y+1088),min(w,x+1088)
            dy,dx=y0-y+64,x0-x+64
            raster=np.full((1,1152,1152,3),255,np.uint8)
            raster[0,dy:dy+y1-y0,dx:dx+x1-x0]=img[y0:y1,x0:x1]
            src = torch.from_numpy(raster).to('cuda')
            inp = src.permute(0,3,1,2).float()/255
            with torch.autocast('cuda',torch.bfloat16):
                pred = net(inp)
```

```python
def production_fields(net,img,cfg,gt,z):
    import track_a
    from infer_v2_fields import native_fields
    raw,_,_=track_a.production(net,img,cfg)
    final=graph.metric._parse_curves(raw,ValueError,'raw production')
    zone,truth=raster(gt,z,img.shape[:2])
    oy,ox=np.nonzero(truth)
    coordinates=np.column_stack((ox,oy)).astype(np.int32)
    padded=coordinates if len(oy)%2==0 else np.vstack((coordinates,coordinates[-1:]))
    policy=(cfg['graph']['alpha'],cfg['graph']['sigma'])
    maps,_,yy,xx,em,probes=native_fields(net,None,img,[policy],padded.reshape(-1,2,2))
    assert np.isfinite(em).all() and np.isfinite(probes).all()
    fg=maps[0]
    baseline,_=fit_paths(fg,yy,xx,em[:,6:],cfg['graph']['THR'],cfg)
    key=yy.astype(np.int64)*img.shape[1]+xx
    novel=~np.isin(oy*img.shape[1]+ox,key)
    y,x=np.r_[yy,oy[novel]],np.r_[xx,ox[novel]]
    vec=np.concatenate((em[:,6:],probes.reshape(-1,22)[:len(oy),6:].astype(np.float16)[novel]))
    def perfect(labels):
        inside,stroke=raster(labels,z,img.shape[:2])
        p=fg.copy()
        p[inside]=0
        p[stroke]=255
        parts,rows=fit_paths(p,y,x,vec,cfg['graph']['THR'],cfg)
        return p,parts,trace_parts(parts,rows,img,cfg)
    return fg,truth,zone,baseline,final,perfect
```

```python
def raw_branches(mask):
    for top in range(0,len(mask),6400):
        end=min(len(mask),top+6400)
        lo=max(0,top-256)
        y,l,r=graph.runs_of(mask[lo:min(len(mask),end+256)])
        if not len(y):continue
        _,_,labels,_=graph.build(y,l,r)
        order=np.lexsort((y,labels))
        for ix in np.split(order,np.flatnonzero(np.diff(labels[order]))+1):
            a=np.asarray(graph._chain_points(y[ix]+lo,l[ix],r[ix]),dtype=float)
            if len(a)>=2:
                yield from graph.clip([a],top,end-1)

def assign(branches, nearest, zone):
    groups=defaultdict(list)
    for part in branches:
        if len(part)<2:continue
        ids=nearest(part)
        valid=(ids>=0)&in_zone(part,zone)
        if not valid.any():continue
        count=np.bincount(ids[valid])
        winner=count.argmax()
        if 2*count[winner]>=len(part):
            groups[int(winner)].append(part)
    return list(groups.values())
```

### Compute and local artifacts

Runpod verified EXITED for z25py3qpts1m8j in EU-RO-1 at 02:40:57 UTC. GPU was NVIDIA RTX PRO 4500 Blackwell at $0.72/hour. The provider audit log records creation at 02:24:03 and stop at 02:40:51 UTC, spanning 16m 48s (0.2800 h). Estimated GPU cost is $0.2016. At 03:17:21 UTC, after the billing hour closed, the pod-specific ledger still contained zero records. The final billed GPU and disk amounts are unavailable. The on-pod CLI shutdown hook failed with `API key not found`. The supervising agent stopped the pod through the Runpod API immediately after local artifact sync and verified its state with a separate API read. This audit made zero Kaggle uploads and launched no training.

The per-well JSON files contain all scored windows, crossing outcomes, gap counts and pilot checks. The run transcript includes the executed call and branch assignment source. [CUDA artifacts](../runs/phase4-gm/cuda) · [Run transcript](../runs/phase4-gm/cuda/run.log) · [Provider receipt](../runs/phase4-gm/cuda/runpod-receipt.json)
