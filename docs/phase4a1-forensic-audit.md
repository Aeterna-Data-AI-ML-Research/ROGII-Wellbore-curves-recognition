# Phase 4A-1 forensic audit · Curve2Former on calib_60

Scope: saved calib_60 Curve2Former outputs, `runs/phase4a_curve2former/` code and manifests, and the 5,018-well split metadata only. No inference, no Runpod or Kaggle action, and no access to tier1_80, phase2_linker_fit, untouched_reserve_117 or the batch-12 lockbox.

## 1. Guardrails and premise checks

| Check | Result |
| --- | --- |
| Frozen split hash `54faca5ec6…` | Verified in `runs/phase4a_curve2former/scaleup/results/…` prepare log ("Frozen hashes verified") and as `original_split_sha256` in `runs/phase1b/calib_60_manifest.json`. The manifest file's own SHA-256 is `56383a66…`, a different quantity. |
| Cohort counts | `[5018, 60, 80, 223, 117, 35]` (source, calib, tier1, linker-fit, reserve, lockbox). |
| calib_60 outputs | The 60 files in `scaleup/results/calib/` match the calib_60 manifest exactly. No other wells are present. |
| Training scope | Source population 5,018. **2,305 annotated scans available locally.** Fixed sample 1,232 wells (600 crowded, 600 general) across all eleven training batches. Pilot well excluded. |
| Training schedule | 2,500 steps run; **step 2,000** selected on 32 development wells. The directive's "1,200 wells, 2,000 steps" is close but not exact. |
| 2,713 missing wells | 5,018 − 2,305. The local artifacts do not record where they live. The Runpod pod recorded in the launch file is not verified as their location. |
| `0.7805` notebook | **Not found** in `docs/`, `research/` or `runs/`. Part 1 (code-only check) cannot be performed from local files. Correction 6 Dec 2026: the project's own entry 59453002 (Curve2Former same-track fragment merge) scored 0.7805 public; see [missed-ink-recovery.md](missed-ink-recovery.md). A separate public 0.7805 notebook was not located. |
| Public score of this model | **Standalone Curve2Former, 1,200 wells, step 2,000: Kaggle 59383207 scored 0.6426 public** (`scaleup/results/submission-registered.json`). This is already on record and is 0.1357 below the incumbent 0.7783. |

## 2. Calib_60 results (step 2,000, from `scaleup/results/report.md`)

| Cohort | Wells | Curve2Former OOF | ConvNeXt replay | Delta | Matched/window | Missed/window | Extra/window | Miss loss | Extra loss | Geometry loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All 60 | 60 | 0.63298 | 0.77394 | −0.14097 | 3.17305 | 1.30068 | 2.54166 | 0.09790 | 0.21492 | 0.05421 |
| Bottom 10 | 10 | 0.43811 | 0.35078 | +0.08733 | 5.44870 | 2.69110 | 5.31764 | 0.16056 | 0.34644 | 0.05489 |
| Small bottom 5 | 5 | 0.04647 | 0.19574 | −0.14927 | 0.75385 | 4.75804 | 9.45929 | 0.29559 | 0.63970 | 0.01824 |
| Crowded bottom 5 | 5 | 0.82976 | 0.50582 | +0.32394 | 10.14356 | 0.62416 | 1.17600 | 0.02553 | 0.05317 | 0.09154 |
| Top 50 | 50 | 0.67195 | 0.85857 | −0.18663 | 2.71793 | 1.02259 | 1.98646 | 0.08537 | 0.18861 | 0.05407 |

- The all-60 paired difference against the ConvNeXt replay is −0.14097, with a batch-stratified 95% interval of [−0.19968, −0.08324].
- The directive's "beats ConvNeXt on All-60 matches/window (3.173 vs 2.784)" is partly right. Curve2Former has 3.17305 matches per window, but the ConvNeXt matches value 2.784 does not appear in any local artifact. Curve2Former loses on Curve-PQ overall.
- The Crowded-bottom-5 gain (+0.32394) is real in this report and is driven by five wells.

## 3. Items that cannot be completed from local artifacts

| Requested item | Status | Reason |
| --- | --- | --- |
| Width strata (`W<1500`, `1500..1699`, `W==1700`, `1701..2048`, `W>2048`) | **Blocked at the time of writing; correction 6 Dec 2026** | The scans were not at `data/train_images_bNN/<id>.tif`, but all 60 calibration TIFFs exist at `runs/phase3a-retry/calib-backup/inputs/train_images_bNN/<id>.tif`. Widths read from those headers are used in [untested-levers-phase0-1.md](untested-levers-phase0-1.md). |
| Missing-well width/batch strata | **Blocked** | Same cause. Only the 2,305-well availability count is verifiable. |
| Taxonomy buckets A–D | **Blocked** | Requires predicted polylines. Saved `calib/*.json` contain threshold-grid metrics only (cls, vis, empty, cap, stats). No polylines. Bucket B also needs TIFF pixels. |
| 14-row high-density table | **Partly blocked** | Truth counts per window exist in replay-pairs. Per-well Curve2Former PQ exists. Width and batch of several wells do not. |
| NMS readout (before vs after) | **Blocked** | Requires per-curve polylines. |
| Label-oracle deletion ceiling, exact | **Blocked** | Requires per-window matched F-sums. Only aggregates are saved. |
| Label-oracle deletion ceiling, bound | Computed (see §4) | Aggregate bound only. |

## 4. Upper bound on oracle extra-trace deletion (aggregate, not exact)

Deleting every unmatched prediction leaves the denominator as matches + 0.5 × missed. With matched F-scores at most 1, the ceiling is at most

M / (M + 0.5·Missed) = 3.17305 / (3.17305 + 0.5 × 1.30068) ≈ **0.8299** (All 60).

This uses ratios of means, not the per-window mean of ratios, so it is an approximation. The true per-window ceiling is at most this value. It is far below any figure above 0.83, and the standalone Curve2Former already lost 0.1357 on the public board.

## 5. Verbatim code regions (Phase 4A)

**(a) Wide-scan tiling, `decode.py` lines 61–67**

```python
    if width<=2048:return [(0,width)]
    starts=list(range(0,width-1792+1,1536))
    if starts[-1]+1792<width:starts.append(starts[-1]+1536)
    return [(x,min(x+1792,width)) for x in starts]
```

**(a) Tile merge and seam ownership, `decode.py` lines 83–100**

```python
def horizontal(tiles):
    tracks=[];last_right=0
    for x0,x1,raw in tiles:
        current=sorted(raw,key=key)
        if not tracks:
            tracks=current;last_right=x1;continue
        matches=pairs(tracks,current,(x0,last_right),0)
        seam=(x0+last_right)/2
        owned=[t.xy[t.xy[:,0]<seam] for t in tracks]
        for j,t in enumerate(current):
            pts=t.xy[t.xy[:,0]>=seam]
            if j in matches:
                i=matches[j];owned[i]=combine([owned[i],pts])
            else:tracks.append(t);owned.append(pts)
        tracks=[Track(pts,t.vector,t.score) for t,pts in zip(tracks,owned) if len(pts)>=2]
        last_right=x1
    return sorted(tracks,key=key)
```

Observation: `pairs` matches tracks across a tile overlap only if at least two shared rows exist in the overlap band and the mean horizontal distance is at most 6 px. A track with no shared rows in the band, or with a jump over 6 px, is appended as a new track. That is a plausible source of duplicate queries near seams. This is a hypothesis, not yet measured.

**(b) Query anchors and visibility, `model.py` lines 40–43 and 72–96**

```python
        self.queries=nn.Parameter(torch.randn(48,96)*.02)
        self.register_buffer('anchors',torch.linspace(0,1,48))
    def heads(self,q,pix,valid,zone):
        z=torch.einsum('bqc,bcyx->bqyx',self.project(q),pix)/math.sqrt(96)
        z=z.masked_fill(~valid[:,None,None,:],-torch.inf)
        # Visibility sees the full image; gradients into spatial logits respect annotation scope.
        pooled_z=torch.where(zone[:,None],z,z.detach())
        pooled=torch.einsum('bqyx,bcyx->bqcy',pooled_z.softmax(-1),pix)
        ...
    def forward(self,image,valid,zone):
        ...
        q=(self.queries+position(self.anchors,96))[None].expand(len(image),-1,-1)
```

Observation: the horizontal anchors are `linspace(0,1,48)`, which is normalized across whatever width is passed in. A width of 1700 therefore gets a different anchor-to-pixel mapping than any other width. Whether the inference pipeline pads to a fixed width is not confirmed. `scaleup/inference.py` contains no `valid` construction (grep returns no match), so the padding behavior is **unresolved**.

**(c) Match loss and unannotated-column masking, `objective.py` lines 1–35 (excerpt)**

```python
def masked_columns(z,zone):
    # Give completely unannotated rows a finite constant to keep all reductions defined.
    return torch.where(zone.any(-1)[:,None],z.masked_fill(~zone,-torch.inf),torch.zeros((),dtype=z.dtype,device=z.device))

def match_loss(cls,vis,z,rows,zone):
    h,w=zone.shape
    assert len(rows)<=len(cls)
    columns=torch.arange(w,device=z.device,dtype=torch.float32)
    with torch.no_grad():
        native=z.softmax(-1)
        support=(native*zone).sum(-1)
        vis_prob=vis.float().sigmoid()
        inside=(support*vis_prob).sum(-1)/vis_prob.sum(-1).clamp_min(1e-8)>=.5
    spatial=masked_columns(z,zone)
    active=rows.isfinite()
    truth=rows.nan_to_num()/2
    # For absent GT rows, supervise visibility only where that query is observably inside.
    observed=zone.any(-1)[None,None,:]&(active[None]|(support[:,None]>=.5))
    ...
```

Observation: the visibility loss is restricted to observed rows, and spatial logits are masked outside the annotation zone. The `cls_prob` and `vis_prob` percentiles for matched versus extra traces are **not computed** here because the per-curve outputs were not saved.

## 6. Recommendation

- Do not launch Phase 4B on the strength of this audit. The standalone Curve2Former is 0.1357 below the incumbent on the public board and 0.14097 below ConvNeXt on calib_60 overall.
- The crowded-bottom-5 gain is the only strong signal. A targeted hybrid that routes crowded wells to Curve2Former, with ConvNeXt elsewhere, would need its own gate on calib_60.
- Before any new training, the following must be resolved:
  1. Save per-curve polylines and per-window matched F-scores for calib_60 (inference on calib_60 is needed; this is a decision for the user).
  2. Locate the 2,713 missing training scans and the calib_60 TIFFs.
  3. Find the inference padding and valid-mask code to test whether W≠1700 distorts anchors.
  4. Locate the `0.7805` notebook source if it is to be compared.
