# Phase 3A forensic audit

## Root cause and minimal fix

The step-10,000 foreground failure was caused by stale BatchNorm state in the EMA evaluator. The shadow model inherited pretrained BatchNorm running means, variances, and counters. The EMA helper updated parameters only. All 305 means, 305 variances, and 305 counters in both EMA checkpoints match the bootstrap byte for byte. All 915 changed with the live raw model.

With EMA weights fixed, putting only BatchNorm in train mode raised voted PR-AUC from **0.5297 to 0.9907** and Recall@128 from **4.494% to 83.598%**. Swapping stale EMA buffers into the raw model with its weights and evaluation mode fixed lowered voted PR-AUC from **0.9907 to 0.4737** and recall from **83.069% to 3.780%**.

Refresh BatchNorm statistics on the EMA network from training-only inputs before saving and evaluating the EMA checkpoint. Replay the checkpoint in eval mode. A single diagnostic forward on the two training crops refreshed the buffers without changing any parameter, then produced **0.9881 voted PR-AUC and 77.928% recall** on the four calibration crops. Directly copying the raw model's buffers produced **0.9828 and 64.155%**. The larger production calibration pass and the original 36-crop gate still need validation after approval. The audit changed no training code, checkpoints, thresholds, or gates.

The graph Touch AUROC measures components surviving a voted foreground threshold of 96. The measured population fell from **14,635 to 705 touching pairs**. On all 6,731 fixed annotation-defined touching pairs, AUROC was **0.7471 → 0.7572**. The graph result reflects the change in which pairs survived the foreground threshold as well as any change in embedding quality.

## Saved-checkpoint replay

The diagnostic uses CPU float32, production preprocessing, original 8-bit foreground quantization and offset voting. It uses the depth-0.2 crop of the first calibration well in each of batches b01–b04. The historical gate used 36 crops and CUDA BF16. Logit statistics are pooled across annotated-zone pixels. The sigmoid means, PR-AUC, and Recall@128 use the fixed proxy positive and negative samples. Every replay starts from the specified weights and buffer state.

| Well | Batch | Native crop box | Positive samples | Negative samples |
| --- | --- | --- | --- | --- |
| 01889e1d | b01 | 316, 4129, 1468, 5281 | 757 | 5000 |
| 177c9c19 | b02 | 269, 23824, 1421, 24976 | 2329 | 5000 |
| 3acbf287 | b03 | 0, 22625, 909, 23777 | 2618 | 5000 |
| 4e611938 | b04 | 82, 18125, 1234, 19277 | 1862 | 5000 |

| Weights and mode | Mean sigmoid FG | Mean sigmoid BG | Raw PR-AUC | Raw recall | Voted PR-AUC | Voted recall |
| --- | --- | --- | --- | --- | --- | --- |
| ema5_eval | 0.34567091 | 0.16277967 | 0.82174966 | 18.094% | 0.82208893 | 18.464% |
| ema10_eval | 0.13114105 | 0.060335193 | 0.52985739 | 4.481% | 0.52965912 | 4.494% |
| ema10_train | 0.70869766 | 0.026091385 | 0.99104582 | 83.254% | 0.990683 | 83.598% |
| ema10_bn_train_only | 0.70869766 | 0.026091385 | 0.99104582 | 83.254% | 0.990683 | 83.598% |
| raw10_eval | 0.80899914 | 0.0033765204 | 0.99216202 | 83.069% | 0.99070258 | 83.069% |
| raw10_train | 0.83123994 | 0.003859224 | 0.99042051 | 86.439% | 0.98886948 | 86.453% |
| ema10_eval_with_raw10_bn | 0.57532455 | 0.025518856 | 0.98320076 | 63.851% | 0.98284679 | 64.155% |
| raw10_eval_with_ema10_bn | 0.059954222 | 0.0086748648 | 0.46695094 | 3.740% | 0.473748 | 3.780% |
| ema10_eval_bn_refreshed_two_train_crops | 0.66843803 | 0.028869778 | 0.98839693 | 77.597% | 0.9881071 | 77.928% |

| Weights and mode | Min | P10 | P50 | P90 | Max | Std |
| --- | --- | --- | --- | --- | --- | --- |
| ema5_eval | -3.6921692 | -2.0749205 | -1.6687018 | -1.103232 | 1.1255562 | 0.42843175 |
| ema10_eval | -5.8668838 | -3.9780648 | -2.9448614 | -2.1351549 | 1.4131745 | 0.77860055 |
| ema10_train | -6.2130146 | -4.3579068 | -3.8085234 | -2.549089 | 3.9501886 | 1.2559884 |
| ema10_bn_train_only | -6.2130146 | -4.3579068 | -3.8085234 | -2.549089 | 3.9501886 | 1.2559884 |
| raw10_eval | -10.614852 | -7.6646528 | -6.8905487 | -5.8183696 | 8.5616093 | 2.1283758 |
| raw10_train | -10.988238 | -7.6203524 | -6.8962317 | -5.8085142 | 8.5127707 | 2.2055887 |
| ema10_eval_with_raw10_bn | -5.8380766 | -4.2984922 | -3.7972304 | -2.7532824 | 3.4911046 | 1.029257 |
| raw10_eval_with_ema10_bn | -11.513432 | -7.6588176 | -6.5383773 | -3.9127674 | 2.6391687 | 1.5452025 |
| ema10_eval_bn_refreshed_two_train_crops | -6.7550445 | -4.3377059 | -3.7430853 | -2.4795364 | 4.0940309 | 1.2144474 |

## Training shard and loss checks

The complete 5,018-well shard inventory equals the immutable training allowlist and is disjoint from calib_60. The audit opened two training shards and four calibration TIFF/PNG pairs. All sealed cohorts stayed untouched. Grayscale darkness is 255 minus Rec.601 grayscale. Chroma is max(R,G,B) minus min(R,G,B). Background means use in-zone negative pixels. Padding contains no zone, foreground, instance, or offset supervision.

| Well and tile | FG fraction in zone | FG fraction in whole crop | Darkness FG / BG | Chroma FG / BG | Padded white columns |
| --- | --- | --- | --- | --- | --- |
| 0018ca82 / 0000000_00101 | 0.042% | 0.011% | 154.98292 / 19.993792 | 215.14444 / 0.11290596 | 0 |
| 002c9114 / 0019968_00000 | 1.750% | 1.396% | 162.20393 / 27.238013 | 151.23497 / 1.615075 | 174 |

The loss audit uses one raw step-10,000 CPU float32 forward and one backward on the two fixed 768 × 1,024 training crops without augmentation. Gradient norms measure the foreground BCE + Dice objective before clipping. The ratio splits the BCE sum by class. Dice uses a joint denominator. OHEM raises the background contribution on this batch, while the raw saved model with live buffers retains strong foreground separation on the four proxy crops.

| Quantity | Scalar |
| --- | --- |
| unweighted_positive_bce_sum | 7380.87158203125 |
| unweighted_negative_bce_sum | 21160.626953125 |
| hard_negative_unweighted_top5_bce_sum | 20584.837890625 |
| chromatic_or_weak_positive_unweighted_bce_sum | 7309.9296875 |
| ohem_weighted_negative_bce_sum | 31453.046875 |
| chromatic_weak_weighted_positive_bce_sum | 11035.8359375 |
| weighted_negative_positive_bce_ratio | 2.8500828742980957 |
| bce_denominator | 866016.0 |
| normalized_bce | 0.049062468111515045 |
| dice | 0.3925263285636902 |
| negative_pixels | 829122.0 |
| positive_pixels | 11070.0 |
| zone_pixels | 840192.0 |
| difficult_positive_pixels | 10192.0 |
| hard_negative_pixels | 41456.0 |
| FG gradient L2 norm into fg_head | 0.15743809013702315 |
| FG gradient L2 norm into chromatic_skip | 1.0963323055753476 |
| FG gradient L2 norm into hrnet_backbone | 2.4585498490045468 |

## Logged training trajectory

Each loss entry averages the preceding 250 micro-steps. Step 0 and historical gradient norms were unlogged. The trainer invokes gradient clipping and discards the returned norm. Foreground BCE was stable around 0.07 after 5k and Dice loss continued to fall through 9k, even as the gate’s EMA foreground metrics later collapsed.

| Micro-step | FG BCE | FG Dice | Offset | Embedding | LR | Grad norm |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | Unlogged | Unlogged | Unlogged | Unlogged | Unlogged | Unlogged |
| 1000 | 0.29186639 | 0.92517525 | 0.17679352 | 0.21557321 | 0.0001512 | Unlogged |
| 2000 | 0.15723145 | 0.83080757 | 0.10800527 | 0.15230365 | 0.0003 | Unlogged |
| 3000 | 0.10194169 | 0.65622509 | 0.091675438 | 0.14843209 | 0.00029951329 | Unlogged |
| 4000 | 0.08348012 | 0.52109706 | 0.080947563 | 0.13440584 | 0.00029805649 | Unlogged |
| 5000 | 0.070616536 | 0.43425956 | 0.075568587 | 0.12363403 | 0.00029563954 | Unlogged |
| 6000 | 0.069479465 | 0.38170409 | 0.071520545 | 0.10198534 | 0.00029227896 | Unlogged |
| 7000 | 0.073330961 | 0.35961396 | 0.069042854 | 0.093284458 | 0.0002879977 | Unlogged |
| 8000 | 0.068427041 | 0.33717194 | 0.066210486 | 0.097684778 | 0.00028282501 | Unlogged |
| 9000 | 0.068611473 | 0.32165548 | 0.063232012 | 0.084021382 | 0.00027679622 | Unlogged |
| 10000 | 0.068729259 | 0.32338807 | 0.063326754 | 0.087309659 | 0.00026995252 | Unlogged |

## Provenance

| Artifact | SHA-256 |
| --- | --- |
| stage1-ema-05000.pt | cd1a263f5558a9ff319979f99e22916762b425249c156d58995f6ffe3fef32ce |
| stage1-ema-10000.pt | f272dea5bbe3350aaa16aaab8c592f99f47d349c84999db734f983f159781433 |
| Raw step-10,000 model export | 84dac7fd60fe3edad840e68a42d1e08237ca29f8608f21511eca0cdab18fb319 |
| Step-10,000 resume checkpoint | 324f8b6326639c431b30a51349df523879cb7df2fb49b792639dd52e9e6d234b |
| Pretrained bootstrap | 51e609b46cdb9f7e0fca9cdf4e35ffe3c7608b32def14d4d60e0948718e9c22e |

Runpod a2kx5avwo3xd15 opened at 2026-12-04T08:13:37.165Z for artifact retrieval and confirmed EXITED at 2026-12-04T08:14:35.780Z. The retrieval used 58 seconds of pod runtime. The diagnostic ran on the Mac. A new training run requires DS Lead approval.

## Verbatim source

### Foreground loss

[chromatic_hrnet.py L59](</Users/mz/Documents/Codex/2026-11-30/can/work/phase3/chromatic_hrnet.py:59>)

```text
 59  def foreground_loss(logit,data):
 60      rgb = data['image']
 61      z = data['zone_mask']
 62      true = data['foreground']&z
 63      per_pixel = F.binary_cross_entropy_with_logits(logit,true.float(),reduction='none')
 64      chroma = rgb.amax(1,keepdim=True)-rgb.amin(1,keepdim=True)
 65      intensity = rgb.mean(1,keepdim=True)
 66      surround = F.max_pool2d(intensity,(1,21),stride=1,padding=(0,10))
 67      difficult = true & ((chroma>12/255) | (surround-intensity<140/255))
 68      bg = per_pixel[z&~true]
 69      hard_count = max(1,round(.05*bg.numel())) if bg.numel() else 0
 70      mining = bg.topk(hard_count,sorted=False).values.sum() if hard_count else per_pixel.new_zeros(())
 71      bce = ((per_pixel*z).sum()+.5*(per_pixel*difficult).sum()+.5*mining)/(
 72          z.sum()+.5*difficult.sum()+.5*hard_count).clamp_min(1)
 73      p = logit.sigmoid()
 74      dice = 1-(2*(p*true).sum()+1)/((p*z).sum()+true.sum()+1)
 75      return bce,dice
 76  
 77  
 78  def loss(pred,data):
 79      z = data['zone_mask']
 80      bce,dice = foreground_loss(pred['fg'].float(),data)
 81      ids = data['inst_mask'].masked_fill(~z[:,0],0)
 82      emb = discriminative(pred['emb'].float(),ids,data['instances'],data['hard_pairs'])
 83      support = data['vote_support']&z
 84      weight = support*(1+.5*data['near_second'])
 85      offset_map = F.smooth_l1_loss(pred['offset'].float(),data['offset_target'].float(),beta=1/12,reduction='none')
 86      offset = (offset_map*weight).sum()/(2*weight.sum()).clamp_min(1)
 87      return dict(total=bce+dice+emb+offset,fg=bce+dice,bce=bce,dice=dice,emb=emb,offset=offset)
```

### EMA update and checkpoint saves

[phase1_train_backbone.py L130](</Users/mz/Documents/Codex/2026-11-30/can/work/event-v3/scripts/phase1_train_backbone.py:130>)

```text
130  @torch.no_grad()
131  def update_ema(ema, model):
132      for ema_value, value in zip(ema.parameters(), model.parameters()):
133          ema_value.lerp_(value, .001)
134  
```

[train_hrnet.py L152](</Users/mz/Documents/Codex/2026-11-30/can/work/phase3/train_hrnet.py:152>)

```text
152  def train_stage(stage,height,steps,peak,train,setup,proxy,started):
153      model=restore_model().train()
154      ema=copy.deepcopy(model).eval().requires_grad_(False)
155      bootstrap=OUT/'pretrained-initial.pt'
```

[train_hrnet.py L179](</Users/mz/Documents/Codex/2026-11-30/can/work/phase3/train_hrnet.py:179>)

```text
179      t0=time.monotonic()
180      for step,cpu in enumerate(loader(ds,batch,begin,steps,96137+stage),begin+1):
181          x=data_device(cpu)
182          with torch.autocast('cuda',torch.bfloat16):
183              terms=loss(model(x['image']),x)
184          (terms['total']/accum).backward()
185          rolling.append(torch.stack([v.detach() for v in terms.values()]))
186          if step%accum==0:
187              torch.nn.utils.clip_grad_norm_(model.parameters(),1.,error_if_nonfinite=True)
188              optimizer.step()
189              schedule.step()
190              update_ema(ema,model)
191              optimizer.zero_grad(set_to_none=True)
```

[train_hrnet.py L209](</Users/mz/Documents/Codex/2026-11-30/can/work/phase3/train_hrnet.py:209>)

```text
209          if step%5000!=0:
210              continue
211          path=OUT/f'stage{stage}-ema-{step:05d}.pt'
212          tag=save(path,ema.state_dict())
213          stats=proxy.run(ema)
214          recall,touch=proxy_metrics(stats)
215          record=dict(stage=stage,step=step,file=path.name,sha256=tag,recall_at_128=recall,touch_auroc=touch,
216                      fg_pr_auc=stats['voted_foreground']['pr_auc_trapezoid'],bootstrap_sha256=sha(bootstrap),proxy=stats)
217          atomic(OUT/f'stage{stage}-proxy-{step:05d}.json',record)
218          gradients={k:v.grad for k,v in model.named_parameters() if v.grad is not None}
219          save(latest,dict(stage=stage,step=step,contract=sha(OUT/'training-contract.json'),model=model.state_dict(),
220                           gradients=gradients,
221                           ema=ema.state_dict(),optimizer=optimizer.state_dict(),scheduler=schedule.state_dict()))
```

### HRNet backbone, chromatic stem and foreground logit

[chromatic_hrnet.py L13](</Users/mz/Documents/Codex/2026-11-30/can/work/phase3/chromatic_hrnet.py:13>)

```text
 13          self.backbone = timm.create_model('hrnet_w32.ms_in1k', pretrained=pretrained,
```

[chromatic_hrnet.py L20](</Users/mz/Documents/Codex/2026-11-30/can/work/phase3/chromatic_hrnet.py:20>)

```text
 20          self.adapters = nn.ModuleList(nn.Conv2d(channels[i],16,1,bias=False) for i in self.stages)
 21          self.reduce4 = nn.Sequential(nn.Conv2d(16*len(self.stages),48,1,bias=False),
 22                                       nn.GroupNorm(8,48),nn.SiLU())
 23          self.vertical = nn.GRU(48,24,bidirectional=True,batch_first=True)
 24          self.context = nn.Conv2d(96,24,1,bias=False)
 25          self.skip1 = nn.Sequential(nn.Conv2d(4,24,3,padding=1,bias=False),nn.GroupNorm(6,24),nn.SiLU())
 26          self.skip2 = nn.Sequential(nn.Conv2d(24,32,3,stride=2,padding=1,bias=False),nn.GroupNorm(8,32),nn.SiLU())
 27          self.fuse2 = nn.Sequential(nn.Conv2d(56,24,1,bias=False),nn.GroupNorm(6,24),nn.SiLU())
 28          self.fuse1 = nn.Sequential(nn.Conv2d(48,24,1,bias=False),nn.GroupNorm(6,24),nn.SiLU())
 29          self.fg = nn.Conv2d(24,1,1)
 30          self.offset = nn.Conv2d(24,2,1)
 31          self.embed = nn.Conv2d(24,16,1)
 32          self.register_buffer('mean',torch.tensor([.485,.456,.406]).view(1,3,1,1),persistent=False)
 33          self.register_buffer('sd',torch.tensor([.229,.224,.225]).view(1,3,1,1),persistent=False)
 34  
 35      @staticmethod
 36      def resize(x,ref):
 37          return F.interpolate(x,size=ref.shape[-2:],mode='bilinear',align_corners=False)
 38  
 39      def forward(self,rgb):
 40          levels = self.backbone((rgb-self.mean)/self.sd)
 41          stages = [self.resize(a(levels[i]),levels[self.stage4]) for i,a in zip(self.stages,self.adapters)]
 42          f4 = self.reduce4(torch.cat(stages,dim=1))
 43          batch,channels,height,width = f4.shape
 44          seq = f4.permute(0,3,2,1).reshape(batch*width,height,channels)
 45          with torch.autocast(device_type=rgb.device.type,enabled=False):
 46              vertical,_ = self.vertical(seq.float())
 47          vertical=vertical.to(f4.dtype)
 48          vertical = vertical.reshape(batch,width,height,48).permute(0,3,2,1)
 49          context = self.context(torch.cat((f4,vertical),dim=1))
 50          chroma = rgb.amax(1,keepdim=True)-rgb.amin(1,keepdim=True)
 51          stem1 = self.skip1(torch.cat((rgb,chroma),dim=1))
 52          stem2 = self.skip2(stem1)
 53          up = self.fuse2(torch.cat((stem2,self.resize(context,stem2)),dim=1))
 54          full = self.fuse1(torch.cat((stem1,self.resize(up,stem1)),dim=1))
 55          return dict(fg=self.fg(full),offset=self.offset(full).tanh(),
 56                      emb=F.normalize(self.embed(full),dim=1,eps=1e-6))
```

### Proxy tiling and metrics

[proxy.py L54](</Users/mz/Documents/Codex/2026-11-30/can/work/phase1c/proxy.py:54>)

```text
 54              with Image.open(data/'inputs'/f'train_images_{b}'/(well+'.tif')) as image:
 55                  with Image.open(data/'inputs'/f'train_masks_{b}'/(well+'.png')) as mask:
 56                      for fraction in (.2,.5,.8):
 57                          x,y = vertices[depth[int((len(depth)-1)*fraction)]]
 58                          left = int(np.clip(x-SIZE/2,0,max(0,image.width-SIZE)))
 59                          top = int(np.clip(y-SIZE/2,0,max(0,image.height-SIZE)))
 60                          w,h = min(SIZE,image.width-left),min(SIZE,image.height-top)
 61                          z = crop_zones(r['zone'],left,top,w,h)
 62                          if not len(z):
 63                              continue
 64                          box = (left,top,left+w,top+h)
 65                          tile = np.full((SIZE,SIZE,3),255,np.uint8)
 66                          tile[:h,:w] = np.asarray(image.crop(box).convert('RGB'))
 67                          png = np.asarray(mask.crop(box))
 68                          local = [[a-[left,top] for a in graph.clip(c,top,top+h-1)] for c in gt]
 69                          local = [c for c in local if c]
 70                          pos = annotated_vertices(raw_parts(local),z,(h,w))
 71                          neg = sampled_background(png,local,z,graph.metric,rng,limit=5000)
 72                          pair,cat = probe_pairs(local,z,h,w,rng,maximum=150)
 73                          if len(pos) and len(neg):
 74                              self.crops.append((well,tile,h,w,local,z,pos,neg,pair,cat))
 75  
 76      @torch.inference_mode()
 77      def run(self, net):
 78          fg = {(alpha): [np.zeros(256,np.int64),np.zeros(256,np.int64)] for alpha in (0.,.5)}
 79          annotation = [[] for _ in range(4)]
 80          chains = [[] for _ in range(4)]
 81          for well,img,h,w,gt,z,pos,neg,pair,cat in self.crops:
 82              x = torch.from_numpy(img).to('cuda').permute(2,0,1).float()[None]/255
 83              with torch.autocast('cuda',torch.bfloat16):
 84                  pred = net(x)
 85              p = pred['fg'].float().sigmoid()
 86              mass = vote_mass(p,pred['offset'])
 87              voted = vote_map(mass,.75)
 88              maps = {}
 89              for alpha in fg:
 90                  m = (255*blend(p,voted,alpha)).round().byte()[0,0,:h,:w].cpu().numpy()
 91                  maps[alpha] = m
 92                  fg[alpha][0] += hist(m,pos)
 93                  fg[alpha][1] += hist(m,neg)
```

[foreground_audit.py L63](</Users/mz/Documents/Codex/2026-11-30/can/work/phase1b/foreground_audit.py:63>)

```text
 63  def summarize(positive, negative):
 64      positive=np.asarray(positive,dtype=np.int64);negative=np.asarray(negative,dtype=np.int64)
 65      if not positive.sum() or not negative.sum():
 66          raise ValueError('Both sampled classes are needed')
 67      p=np.cumsum(positive[::-1]);n=np.cumsum(negative[::-1])
 68      precision=np.divide(p,p+n,out=np.zeros_like(p,dtype=float),where=p+n>0)
 69      recall=p/positive.sum()
 70      integral=float(precision @ np.diff(np.r_[0,recall]))
 71      precision = np.where(p+n > 0, precision, 1.)
 72      auc = float(np.trapezoid(np.r_[1., precision], np.r_[0., recall]))
 73      levels = {'p10': .1, 'p25': .25, 'median': .5, 'p90': .9, 'p99': .99}
 74      def quantiles(counts):
 75          distribution = np.cumsum(counts) / counts.sum()
 76          return {name: float(np.searchsorted(distribution, q)/255) for name, q in levels.items()}
 77      return dict(positive_vertices=int(positive.sum()), sampled_background=int(negative.sum()),
 78                  average_precision=integral, pr_auc_trapezoid=auc,
 79                  vertex_probability_quantiles=quantiles(positive),
 80                  background_probability_quantiles=quantiles(negative),
 81                  thresholds={t: dict(recall=float(recall[255-t]),
 82                                      background_false_positive_rate=float(n[255-t]/negative.sum()))
 83                              for t in THRESHOLDS})
```

### Training image scaling

[train_v2.py L53](</Users/mz/Documents/Codex/2026-11-30/can/work/phase1c/train_v2.py:53>)

```text
 53  def data_device(data):
 54      return dict(image=data['image'].to('cuda',non_blocking=True).float().div_(255).contiguous(memory_format=torch.channels_last),
 55                  instances=data['instances'],hard_pairs=[t.to('cuda',non_blocking=True) for t in data['hard_pairs']],
 56                  **{k:v.to('cuda',non_blocking=True) for k,v in data.items() if k not in ('image','instances','hard_pairs')})
```
