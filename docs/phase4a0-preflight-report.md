# Phase 4A-0 standalone Curve2Former preflight

**Crowded overfit gate passed.** Across the same four consecutive scored windows of training well 18236aad, the stitched standalone model scored **0.953736**, against **0.573139** for frozen Oracle 1B. Signed difference **+0.380597** at optimizer step 50. The minimum standalone PQ was 0.900. The numerical tie tolerance against Oracle 1B was 0.0001. The target for this diagnostic was 0.950.

### Representation and governance

Mac ground-truth round-trip Curve-PQ was 0.998922 on the bottom ten and 0.999716 on the five large crowded wells. Both cleared 0.980. The CUDA pilot, optimizer, and sizing inputs used no calibration examples. The four evaluation cohorts remained sealed. The startup script checked split sizes and disjointness, and verified the following digests. [Train-regime and representation report](phase4-train-regime-audit.md)

- Split `54faca5ec6ccbcd9f3f7188c21988596c764846445122dd805c4eefc696115d8`
- Partition `6646003a10b31cc6058319de55d688c7bdd2174661b5e748eaa804321686dd32`
- Frozen EMA `db65a37c232d554a989d3c26de66de5a503000b8f2e5da958dc8f37c9fbfac9e`
- Frozen config `5c536a91de4756307fe6ab9ae95ba5939c79ae5f35c6ffc8ce6f1bb03e5dc19b`

### Model and assertions

The 48 queries attend to a stride-16v × stride-4h memory grid through four unmasked attention layers. Three auxiliary layers emit stride-4v × stride-2h spatial logits. The final layer emits stride-2v × stride-2h logits. The visibility BiGRU pools native scan features from those logits. Training uses in-zone global expected-x regression and Gaussian column CE. Inference uses a three-bin local radius. The 1,728-row inference window emits only its disjoint 1,600-row core. The 64 preceding halo rows supply identity evidence to the one-to-one boundary matcher. Horizontal tiles have midpoint column ownership.

| CUDA assertion | Readout |
|---|---|
| Normalization and encoder match | 0 BatchNorm2d modules; 87,564,416 / 87,564,416 encoder parameters; 340 tensors restored, 138 model-state keys initialized locally |
| Outside-zone gradients | Nonzero gradient elements by output: {'cls': 0, 'vis': 0, 'Z': 0, 'aux': 0} |
| Alignment on matched GT and same-row background | GT luma/chroma 40.503 / 66.224; background 242.170 / 4.167 |
| Target order, batch order | Absolute loss changes 0, 0 |
| Stitch order and negative control | Identical after permutation: True; positive control 1.000000, row-shuffled targets 0.000000 |
| Disjoint cores, wide tiles and validity | 0 duplicate core rows; 4 unique wide-scan tracks, including two 3 px apart. Every emitted part in the fixture has ≥2 vertices and the count is within the 300-curve cap. |

### Hardware timing

Single RTX PRO 4500, bf16, with resident model and AdamW state. Each cell uses one untimed optimizer update, then three synchronized forward/backward timings on native-width synthetic images with eleven tracks. Peak memory includes the resident optimizer. Projections use the mean time × (16 / physical batch) × optimizer steps. They exclude data loading, optimizer update latency, evaluation, checkpoint I/O and provisioning. They are training-compute estimates rather than end-to-end promises. GB is decimal.

| Width | Batch | Checkpointing | Mean seconds/micro-step | Allocated GB | Reserved GB | 2,500 steps, h | 4,000 steps, h |
|---:|---:|---|---:|---:|---:|---:|---:|
| 1728 | 1 | False | 0.2344 | 12.610 | 13.430 | 2.60 | 4.17 |
| 1728 | 1 | True | 0.3360 | 6.163 | 6.734 | 3.73 | 5.97 |
| 1728 | 2 | False | 0.5005 | 23.821 | 25.275 | 2.78 | 4.45 |
| 1728 | 2 | True | 0.7153 | 10.887 | 11.213 | 3.97 | 6.36 |
| 2048 | 1 | False | 0.2791 | 14.678 | 15.376 | 3.10 | 4.96 |
| 2048 | 1 | True | 0.4004 | 7.032 | 7.577 | 4.45 | 7.12 |
| 2048 | 2 | False | 0.5941 | 27.948 | 29.532 | 3.30 | 5.28 |
| 2048 | 2 | True | 0.8565 | 12.640 | 12.874 | 4.76 | 7.61 |

### Shard sizing and quota

Twenty native-width training windows from twenty wells were encoded on Mac CPU. Ten had at least eight scored curves, ten had fewer, and each group covered ten batches. Sizes exclude targets and container overhead. The 12,000-window projection assumes this 50/50 mixture.

| Image codec | Crowded kB/window | General kB/window | Overall kB/window | 12,000 windows, GB | Maximum absolute RGB error |
|---|---:|---:|---:|---:|---:|
| PNG | 332.45 | 164.99 | 248.72 | 2.9847 | 0 |
| WEBP | 169.47 | 59.60 | 114.54 | 1.3745 | 0 |
| JPEG-95 4:4:4 | 1146.82 | 894.16 | 1020.49 | 12.2459 | 33 |

Disk readout from the pod:

```text
Filesystem                Size  Used Avail Use% Mounted on
mfs#euro.runpod.net:9421  2.3P  1.8P  481T  80% /workspace

Filesystem                      1B-blocks             Used       Available Use% Mounted on
mfs#euro.runpod.net:9421 2536021842853888 2008199773814784 527822069039104  80% /workspace
```
The provider API confirms a 90 GB network volume. The filesystem-level df value is shared backend availability. It cannot certify remaining space under the individual volume quota. No 1,200-well shard build was started.

A read-only per-volume quota query with the packaged MooseFS client returned `/workspace: not MFS object`. The Runpod volume API supplied capacity but no used-bytes field. The per-volume free-byte count therefore remains unverified.

### Four-window gate

Frozen Oracle 1B used true foreground within annotated zones, frozen ConvNeXt embeddings and the pooled Track B graph and section filter on the complete training scan. Curve2Former only optimized on the four specified 1,600-row windows, then decoded 1,728-row inputs and stitched core outputs. Both were scored with the official native Linux metric on identical window zones.

| Start y | True curves | Crowded fraction | Oracle PQ | Oracle matched/missed/extra | Standalone PQ | Standalone matched/missed/extra |
|---:|---:|---:|---:|---|---:|---|
| 0 | 11 | 74.96% | 0.493204 | 5/6/2 | 0.863719 | 10/1/1 |
| 1600 | 11 | 63.24% | 0.623234 | 5/6/0 | 0.984585 | 11/0/0 |
| 3200 | 11 | 67.47% | 0.610933 | 5/6/0 | 0.997179 | 11/0/0 |
| 4800 | 11 | 69.04% | 0.565186 | 5/6/1 | 0.969463 | 11/0/0 |

| Crossing retention | Retained / eligible | Inconsistent | Unresolved |
|---|---:|---:|---:|
| standalone | 0/0 | 0 | 0 |
| oracle1b | 0/0 | 0 | 0 |

| Optimizer step | Stitched Curve-PQ |
|---:|---:|
| 25 | 0.360184 |
| 50 | 0.953736 |

Overfit loop wall time was 21.8 seconds, including evaluation. Worst-window overlay starts at row 0. [Raw scan, GT and standalone prediction](../runs/phase4a_curve2former/receipts/crowded-gate.png)

### Phase 4A-1 decision evidence

The model matched 43 of 44 curve-window instances with one extra, compared with 20 of 44 and three extras for frozen Oracle 1B. The first core contained the sole miss and extra. The overlay shows the prediction jumping laterally between tracks. Median crowding was high, but no crossing met the frozen flank-based crossing definition in these four windows. Crossing retention is undefined for this pilot. Visibility was active on nearly every query-row at step 50, which also limits what the experiment establishes about blank regions and gaps.

The four windows were intentionally used both for optimization and for the overfit gate. Passing establishes the ability to represent and fit this well. Generalization, the effect of crowding oversampling, and unseen-well PQ remain open. The measured train prevalence is 25.81% crowded windows and 4.34% first-two windows. Those denominators provide a reference for any deliberate oversampling. Lossless WebP had the smallest footprint of the three tested formats. Among the timed configurations, physical batch 1 without checkpointing had the lowest forward/backward time per example at both widths. The scale-up decision remains with the DS lead.

### Verbatim core loops

Hungarian assignment and globally differentiable in-zone loss from objective.py.

```python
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
    logits=vis.float()[:,None,:].expand(-1,len(rows),-1)
    binary=active.float()[None].expand_as(logits)
    bce=(F.binary_cross_entropy_with_logits(logits,binary,reduction='none')*observed).sum(-1)/observed.sum(-1).clamp_min(1)
    prob=logits.sigmoid()*observed
    dice=1-(2*(prob*binary).sum(-1)+1)/((prob+binary*observed).sum(-1)+1)
    with torch.no_grad():
        expected=spatial.softmax(-1).float()@columns
        dist=((expected[:,None]-truth).abs()*active).sum(-1)/active.sum(-1).clamp_min(1)/w
        cost=-cls.float().sigmoid()[:,None]+bce+dice+4*dist
        qi,ti=linear_sum_assignment(cost.cpu().numpy())
    qi=torch.as_tensor(qi,device=z.device);ti=torch.as_tensor(ti,device=z.device)
    labels=torch.zeros_like(cls);labels[qi]=1
    weight=torch.where(labels>0,1.,inside.float()*.15)
    loss=(F.binary_cross_entropy_with_logits(cls.float(),labels.float(),reduction='none')*weight).sum()/weight.sum().clamp_min(1)
    if not len(qi):return loss
    loss=loss+(bce[qi,ti]+dice[qi,ti]).mean()
    owner,y=torch.where(active[ti])
    if not len(y):return loss
    line=spatial[qi[owner],y].float();target=truth[ti[owner],y]
    gaussian=torch.exp(-.5*((columns-target[:,None])/.75).square())*zone[y]
    gaussian=gaussian/gaussian.sum(-1,keepdim=True).clamp_min(1e-12)
    logp=line.log_softmax(-1).masked_fill(~zone[y],0)
    ce=-(gaussian*logp).sum(-1).mean()
    return loss+ce+F.smooth_l1_loss(line.softmax(-1)@columns,target)/w
```

Subpixel decoding, boundary assignment and disjoint-core stitching from decode.py.

```python
def decode(output,top,left,thr_cls=.5,thr_vis=.5):
    cls,vis,z,q=(x.detach() for x in output)
    tracks=[]
    for i in torch.where(cls.sigmoid()>thr_cls)[0].tolist():
        rows=torch.where(vis[i].sigmoid()>thr_vis)[0]
        x=2*local_x(z[i,rows]).cpu().numpy()+left
        xy=np.c_[x,2*rows.cpu().numpy()+top]
        pieces=parts(xy)
        if pieces:
            vector=q[i].float().cpu().numpy()
            tracks.append(Track(np.concatenate(pieces),vector/max(np.linalg.norm(vector),1e-8),float(cls[i].sigmoid())))
    return sorted(tracks,key=key)

def pairs(left,right,band,axis):
    cost=np.full((len(left),len(right)),1e6)
    for i,a in enumerate(left):
        pa=a.xy[(a.xy[:,axis]>=band[0])&(a.xy[:,axis]<band[1])]
        for j,b in enumerate(right):
            pb=b.xy[(b.xy[:,axis]>=band[0])&(b.xy[:,axis]<band[1])]
            y,ia,ib=np.intersect1d(pa[:,1],pb[:,1],return_indices=True)
            if len(y)<2:continue
            distance=np.abs(pa[ia,0]-pb[ib,0]).mean()
            if distance<=6:cost[i,j]=distance+1-np.clip(a.vector@b.vector,-1,1)
    return {j:i for i,j in zip(*linear_sum_assignment(cost)) if cost[i,j]<1e6}

def disjoint_cores(windows):
    history={};previous=[];identity={};scores={};next_id=0
    for top,bottom,tiles in windows:
        current=horizontal(tiles)
        matches=pairs(previous,current,(top-64,top),1)
        next_identity={}
        for j,t in enumerate(current):
            if j in matches:owner=identity[matches[j]]
            else:owner=next_id;next_id+=1
            core=t.xy[(t.xy[:,1]>=top)&(t.xy[:,1]<bottom)]
            if len(core):
                history.setdefault(owner,[]).append(core)
                scores[owner]=max(scores.get(owner,0),t.score)
            next_identity[j]=owner
        previous,identity=current,next_identity
    ranked=sorted(history,key=lambda i:(-scores[i],i))
    curves=[parts(np.concatenate(history[i])) for i in ranked]
    curves=[c for c in curves if c]
    return curves[:300],len(curves)>300
```

### Compute receipt

Runpod returned EXITED for both pods. The first provisioned RTX PRO 4500, g4ezgbwo1717xi, ran for 117 seconds before the revised Mac-first instruction took effect (estimated $0.0234). The revised CUDA gate used one 32 GB RTX PRO 4500 Blackwell on pod 5nap6eic6bgydp in EU-RO-1 at $0.72/hour, from 03:51:18 UTC until 03:56:37 UTC (5.32 min, estimated $0.0638). Local receipt and overlay sync finished before the supervising API stop. A separate get-pod read confirmed EXITED at 03:56:38 UTC. Combined estimated GPU spend was $0.0872. At the billing read both pod-specific ledgers had zero posted records. Estimates exclude separately billed persistent storage. No Kaggle upload, 1,200-well shard build, or full training run was performed.

[Run transcript and exact printed core loops](../runs/phase4a_curve2former/receipts/run.log) · [Gate receipts](../runs/phase4a_curve2former/receipts) · [Per-window compression measurements](../runs/phase4a_curve2former/mac/formats.json)
