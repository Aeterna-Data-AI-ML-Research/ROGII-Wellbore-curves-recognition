import copy,hashlib,io,json,math,os,sys,time,zipfile
from collections import deque
from pathlib import Path
import numpy as np
import torch
from PIL import Image
from runtime import CACHE,OUT,ROOT,WEIGHTS,atomic,setup,model,dev_well,metric_module,calibrated
from objective import total_loss

def augment(rgb,rng):
    import cv2
    if rng.random()<.35:
        hsv=cv2.cvtColor(rgb,cv2.COLOR_RGB2HSV)
        hsv[...,0]=(hsv[...,0].astype(np.int16)+int(rng.integers(-3,4)))%180
        hsv[...,1]=np.clip(hsv[...,1].astype(float)*rng.uniform(.85,1.15),0,255).astype(np.uint8)
        rgb=cv2.cvtColor(hsv,cv2.COLOR_HSV2RGB)
    if rng.random()<.55:
        scale=rng.uniform(.78,1.10);rgb=np.clip(255+(rgb.astype(np.float32)-255)*scale,0,255).astype(np.uint8)
    return rgb

def load_item(task):
    w,k,seed=task
    with zipfile.ZipFile(CACHE/'train'/(w+'.zip')) as pack:
        meta=json.loads(pack.read('meta.json'));assert meta['well']==w
        info=meta['items'][k];rgb=np.array(Image.open(io.BytesIO(pack.read(f'{k}.webp'))).convert('RGB'))
        rows=np.load(io.BytesIO(pack.read(f'{k}.npy')),allow_pickle=False)
    h,width=rgb.shape[:2];assert (h,width)==(1600,info['width'])
    rgb=augment(rgb,np.random.default_rng(seed));pad=(-width)%32
    if pad:rgb=np.pad(rgb,((0,0),(0,pad),(0,0)),constant_values=255)
    ys=np.arange(0,h,2);xs=np.arange(0,width+pad,2)
    zone=np.zeros((len(ys),len(xs)),bool)
    for x0,y0,x1,y1 in info['zone']:
        zone|=((ys>=y0)&(ys<=y1))[:,None]&((xs>=x0)&(xs<=x1))
    return rgb,rows,zone,width

def batches(items):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as ex:
        pending=deque();it=iter(items)
        for _ in range(4):
            try:pending.append(ex.submit(load_item,next(it)))
            except StopIteration:break
        while pending:
            out=pending.popleft().result()
            try:pending.append(ex.submit(load_item,next(it)))
            except StopIteration:pass
            yield out

def save_pt(dest,value):
    tmp=dest.with_suffix('.partial');torch.save(value,tmp);tmp.replace(dest)

def trainingset(manifest,count):
    wells=sorted(manifest['groups']['hard']+manifest['groups']['general'])
    rng=np.random.default_rng(manifest['seed']);n=12*len(wells)
    order=np.concatenate([rng.permutation(n) for _ in range(math.ceil(count/n))])[:count]
    seeds=rng.integers(0,2**32,size=count)
    return [(wells[i//12],int(i%12),int(seed)) for i,seed in zip(order,seeds)]

def main():
    OUT.mkdir(parents=True,exist_ok=True);train,_=setup()
    manifest=json.loads((CACHE/'split.json').read_text());ids=[w for v in manifest['groups'].values() for w in v]
    assert len(ids)==len(set(ids))==1232 and set(ids)<=train
    assert set(manifest['groups']['dev_crowded']).isdisjoint(manifest['groups']['hard'])
    import cv2
    cv2.setNumThreads(0)
    metric=metric_module(ROOT/'metric.py');assert metric._NATIVE is not None
    net=model();ema=copy.deepcopy(net).eval().requires_grad_(False)
    print('Initialized',net.integrity,flush=True)
    opt=torch.optim.AdamW([{'params':net.encoder.parameters()},{'params':[p for n,p in net.named_parameters() if not n.startswith('encoder.')]}],lr=3e-4,weight_decay=.01,fused=True)
    steps=manifest['steps'];acc=manifest['accumulation'];devsteps=sorted({1000,2000,3000,steps}&set(range(1,steps+1))|({steps} if steps else set()));scores=[];history=[];start_step=0
    resume=OUT/'resume.pt'
    if resume.is_file():
        state=torch.load(resume,map_location='cpu',weights_only=True)
        assert state['seed']==manifest['seed'] and state['steps']==steps
        net.load_state_dict(state['net']);ema.load_state_dict(state['ema']);opt.load_state_dict(state['opt'])
        scores=state['scores'];history=state['history'];start_step=state['step'];torch.cuda.set_rng_state(state['cuda_rng']);del state
    micro=batches(trainingset(manifest,steps*acc)[start_step*acc:])
    t=time.monotonic()
    for step in range(start_step+1,steps+1):
        rate=3e-4*min(1.,step/100)*(.10+.90*(1+math.cos(math.pi*max(0,step-100)/max(1,steps-100)))/2)
        opt.param_groups[0]['lr']=.15*rate;opt.param_groups[1]['lr']=rate
        net.train();opt.zero_grad(set_to_none=True);losses=[]
        for _ in range(acc):
            rgb,rows,region,width=next(micro)
            x=torch.from_numpy(rgb).cuda().permute(2,0,1)[None].float()/255
            valid=2*torch.arange(x.shape[-1]//2,device=x.device)[None]<width
            zone=torch.from_numpy(region).cuda()[None];target=[torch.from_numpy(rows).cuda()]
            with torch.autocast('cuda',torch.bfloat16):
                layers,aux=net(x,valid,zone);loss=total_loss(layers,aux,target,zone,step=step)
            assert torch.isfinite(loss),(step,loss)
            (loss/acc).backward();losses.append(float(loss.detach()));del layers,aux,loss
        grad=torch.nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True);opt.step()
        decay=min(.996,(1+step)/(10+step))
        with torch.no_grad():
            torch._foreach_lerp_(list(ema.parameters()),list(net.parameters()),1-decay)
        loss=float(np.mean(losses));history.append(loss)
        if step%10==0 or step==1:
            rec=dict(step=step,loss=loss,grad_norm=float(grad),encoder_lr=.15*rate,decoder_lr=rate,elapsed=time.monotonic()-t,steps_per_hour=(step-start_step)*3600/(time.monotonic()-t))
            atomic(OUT/'progress.json',rec);print('PROGRESS',json.dumps(rec),flush=True)
        if step in devsteps:
            results=[dev_well(ema,metric,w) for w in manifest['groups']['dev_crowded']+manifest['groups']['dev_general']]
            pq=float(np.mean([r['metrics'][0] for r in results]));cpq=float(np.mean([r['metrics'][0] for r in results[:16]]))
            row=dict(step=step,curve_pq=pq,crowded=cpq,empty=sum(r['empty'] for r in results),wells=results)
            atomic(OUT/f'dev-{step}.json',row);print('DEV',step,pq,cpq,flush=True)
            scores.append([pq,step]);save_pt(OUT/f'ema-{step}.pt',ema.state_dict())
            top={s for _,s in sorted(scores,reverse=True)[:2]}|{step}
            for _,s in scores:
                path=OUT/f'ema-{s}.pt'
                if s not in top and path.is_file():path.unlink()
            base_path=Path(__file__).resolve().parents[1]/'baseline_4a_internal_dev_32.json'
            base4a=json.loads(base_path.read_text()) if base_path.is_file() else None
            if step==2000:
                recent=float(np.mean(history[-100:]));initial=float(np.mean(history[:100]))
                # Crowded floor from Stage0.5 4A-on-this-split, not calib numbers.
                crowded_floor=.55
                if base4a is not None:
                    crowded_floor=max(.40, float(base4a['crowded_pq'])-0.05)
                gate=dict(passed=cpq>=crowded_floor and recent<initial and np.isfinite(loss),step=step,crowded=cpq,crowded_floor=crowded_floor,recent_loss=recent,initial_loss=initial)
                atomic(OUT/'kill-gate.json',gate)
                if not gate['passed']:
                    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
                    from ledger import record_verdict_and_shutdown
                    record_verdict_and_shutdown('DEAD_END',hypothesis='Stage3 step-2000 kill gate',root_cause=json.dumps(gate),do_not_repeat='Do not continue train after crowded kill-gate fail',revisit_when='Crowded internal_dev PQ clears frozen floor',metrics=gate,stage='stage3',pod_id=os.environ.get('PHASE4B_POD_ID'))
                assert gate['passed'],('2000-step promotion gate failed',gate)
            if step==3000 and base4a is not None:
                # Sparse extras must be ≤ 4A×0.75 by step 3k (Stage 3 kill gate).
                sextra=float(np.mean([r['metrics'][3] for r in results[16:]]))  # general half of internal_dev_32
                target=float(base4a['sparse_extra'])*0.75
                gate3=dict(passed=sextra<=target and np.isfinite(loss),step=step,sparse_extra=sextra,sparse_extra_ceiling=target)
                atomic(OUT/'kill-gate-3000.json',gate3)
                if not gate3['passed']:
                    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
                    from ledger import record_verdict_and_shutdown
                    record_verdict_and_shutdown('DEAD_END',hypothesis='Stage3 step-3000 sparse-extras kill gate',root_cause=json.dumps(gate3),do_not_repeat='Do not continue after sparse extras fail to drop ≥25% vs 4A baseline',revisit_when='Repulsion/decode cuts sparse extras on internal_dev_32',metrics=gate3,stage='stage3',pod_id=os.environ.get('PHASE4B_POD_ID'))
                assert gate3['passed'],('3000-step sparse-extras gate failed',gate3)
        if step%250==0 or step in devsteps:
            save_pt(resume,dict(seed=manifest['seed'],steps=steps,step=step,net=net.state_dict(),ema=ema.state_dict(),opt=opt.state_dict(),scores=scores,history=history,cuda_rng=torch.cuda.get_rng_state()))
    best=max(scores,key=lambda v:(v[0],-v[1]))[1]
    selected=OUT/f'ema-{best}.pt';ema.load_state_dict(torch.load(selected,weights_only=True,map_location='cpu'))
    with selected.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    atomic(OUT/'selected.json',dict(step=best,sha256=digest,dev_only=True,scores=scores));del net,opt
    calibrated(ema,metric,best,manifest)
if __name__=='__main__':main()
