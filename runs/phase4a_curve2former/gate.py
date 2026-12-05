"""Phase 4A standalone gate on four allowlisted training windows."""
import json
import os
import subprocess
import time
import traceback
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
import torch
from checks import checks
from model import Curve2Former
from objective import total_loss
from decode import decode,disjoint_cores,horizontal_starts
from pilot_data import BASE,verify,clip_zone,targets,metric_module

ROOT=Path('/workspace/rogii')
OUT=BASE/'receipts'
def save(name,value):
    dest=OUT/name;tmp=dest.with_suffix('.partial')
    tmp.write_text(json.dumps(value,indent=2,allow_nan=False));tmp.replace(dest)
def event(**data):
    print(json.dumps(data,allow_nan=False),flush=True)
    with (OUT/'trajectory.jsonl').open('a') as f:f.write(json.dumps(data,allow_nan=False)+'\n')
def score(metric,gt,pred,zone):
    v=metric.score_well(gt,pred,zone,details=True,chunk=1600)
    assert np.isfinite(v).all()
    return list(map(float,v))

def oracle(gt,z,image,cfg,net):
    from track_b import fit_paths,trace_parts,raster
    from infer_v2_fields import native_fields
    mask,ink=raster(gt,z,image.shape[:2]);oy,ox=np.nonzero(ink)
    coords=np.c_[ox,oy].astype(np.int32)
    if len(coords)%2:coords=np.vstack((coords,coords[-1]))
    g=cfg['graph'];maps,_,y,x,em,probes=native_fields(net,None,image,[(g['alpha'],g['sigma'])],coords.reshape(-1,2,2))
    assert np.isfinite(em).all() and np.isfinite(probes).all()
    missing=~np.isin(oy*image.shape[1]+ox,y.astype(np.int64)*image.shape[1]+x)
    vec=np.concatenate((em[:,6:],probes.reshape(-1,22)[:len(oy),6:].astype(np.float16)[missing]))
    p=maps[0];p[mask]=0;p[ink]=255
    paths,features=fit_paths(p,np.r_[y,oy[missing]],np.r_[x,ox[missing]],vec,g['THR'],cfg)
    return trace_parts(paths,features,image,cfg)

def batch(sample):
    image,rows,zone=sample['image'],sample['rows'],sample['mask']
    width=image.shape[1];pad=(-width)%32
    im=np.pad(image,((0,0),(0,pad),(0,0)),constant_values=255)
    x=torch.from_numpy(im).cuda().permute(2,0,1)[None].float()/255
    valid=2*torch.arange(im.shape[1]//2,device='cuda')[None]<width
    mask=torch.from_numpy(np.pad(zone,((0,0),(0,pad)))[:,::2].copy()).cuda()[None]
    return x,valid,mask,[torch.from_numpy(rows).cuda()]

def evaluate(model,samples,metric):
    from crossing_audit import score_crossings
    model.eval();windows=[];clsranges=[];fractions=[]
    with torch.inference_mode(),torch.autocast('cuda',torch.bfloat16):
        for s in samples:
            image=s['halo'];top=s['top'];tiles=[]
            for left,right in horizontal_starts(image.shape[1]):
                cropped=image[:,left:right];zone=np.ones((864,right-left),bool)
                x,valid,mask,_=batch(dict(image=cropped,mask=zone,rows=np.empty((0,864),np.float32)))
                layers,_=model(x,valid,mask);cls,vis,z,q=[v[0] for v in layers[-1]]
                assert all(torch.isfinite(v).all() for v in (cls,vis,q,z[...,valid[0]]))
                tiles.append((left,right,decode((cls,vis,z,q),top-64,left)))
            windows.append((top,top+1600,tiles));clsranges.append([float(cls.min()),float(cls.max())]);fractions.append(float((vis>0).float().mean()))
    curves,cap=disjoint_cores(windows);records=[];local_predictions=[]
    for i,s in enumerate(samples):
        pred=[[p-[0,s['top']] for p in c] for c in curves]
        v=score(metric,s['gt'],pred,s['z'])
        records.append(dict(top=s['top'],metrics=v,predicted_well_ids=len(curves),cap=cap,cls_range=clsranges[i],visible_fraction=fractions[i]))
        local_predictions.append(pred)
    return records,local_predictions

def overlay(sample,curves):
    panels=[];colors=['#e60000','#006ad3','#00802b','#e600c0','#a06d00']
    for label,pred in [('Scan',[]),('GT',sample['gt']),('Curve2Former',curves)]:
        canvas=Image.fromarray(sample['image']).copy();draw=ImageDraw.Draw(canvas)
        for i,curve in enumerate(pred):
            for part in curve:
                if part[:,1].min()<=1600 and part[:,1].max()>=0:
                    draw.line([tuple(x) for x in part],fill=colors[i%len(colors)],width=3)
        canvas.thumbnail((600,600));panel=Image.new('RGB',(600,625),'white');panel.paste(canvas,(0,25));ImageDraw.Draw(panel).text((5,5),label,fill='black');panels.append(panel)
    result=Image.new('RGB',(1800,625),'white')
    for i,p in enumerate(panels):result.paste(p,(i*600,0))
    result.save(OUT/'crowded-gate.png')

def run():
    OUT.mkdir(exist_ok=True)
    print(subprocess.check_output(['df','-h',str(ROOT)],text=True),flush=True)
    print(subprocess.check_output(['df','-B1',str(ROOT)],text=True),flush=True)
    weights=ROOT/'phase1c/training/convnext_v2_ema.pt'
    train,batchmap=verify([ROOT/'shards/splits.json',ROOT/'phase1c/linker_partition.json',weights,ROOT/'phase1c/convnext_v2_config.json'])
    info=json.loads((BASE/'pilot/selection.json').read_text());assert info['well'] in train
    rec=json.loads((BASE/'pilot/record.json').read_text());assert rec['id']==info['well'] and batchmap[rec['id']]==info['batch']
    metric=metric_module(ROOT/'metric.py');assert metric._NATIVE is not None,'Linux native official scorer required'
    torch.manual_seed(7321);torch.set_num_threads(2)
    torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
    model=Curve2Former(weights).cuda().to(memory_format=torch.channels_last)
    tests=checks(model,metric,'cuda')
    from alignment import pilot_alignment
    tests['alignment']=pilot_alignment(metric,BASE/'pilot')
    save('invariance.json',tests);print(tests,flush=True);assert tests['alignment']['passed'],tests['alignment']
    del model;torch.cuda.empty_cache()
    import sys
    for width in (1728,2048):
        for batch_size in (1,2):
            for ck in (1,0):
                subprocess.run([sys.executable,'-Bu',str(BASE/'telemetry.py'),str(width),str(batch_size),str(ck)],check=True)
    torch.manual_seed(7321);model=Curve2Former(weights).cuda().to(memory_format=torch.channels_last)

    gt=metric._parse_curves(rec['curves'],ValueError,rec['id']);zone=metric._parse_zone(rec['zone'])
    samples=[];cfg=json.loads((ROOT/'phase1c/convnext_v2_config.json').read_text())
    from infer_v2_fields import models
    net,_=models(False)
    with Image.open(BASE/'pilot/scan.tif') as im:
        rgb=np.asarray(im.convert('RGB'));full_oracle=oracle(gt,zone,rgb,cfg,net)
        for window in info['windows']:
            top=window['top'];width=im.width;assert width==info['width']
            image=np.array(im.crop((0,top,width,top+1600)).convert('RGB'))
            rows,mask=targets(metric,gt,zone,top,width);assert len(rows)==window['n']
            local=[[p-[0,top] for p in c] for c in gt]
            z=clip_zone(zone,0,top,width,1600)
            pred=[[p-[0,top] for p in c] for c in full_oracle]
            halo=np.full((1728,width,3),255,np.uint8);lo=max(0,top-64);hi=min(im.height,top+1664);halo[lo-top+64:hi-top+64]=rgb[lo:hi]
            ref=score(metric,local,pred,z)
            samples.append(dict(top=top,gt=local,z=z,image=image,rows=rows,mask=mask,halo=halo,oracle=pred,ref=ref))
            event(oracle_top=top,oracle_metrics=ref)
    del net,rgb
    torch.cuda.empty_cache()
    refs=[s['ref'] for s in samples];ref=float(np.mean(refs,axis=0)[0]);save('oracle.json',dict(selection=info,windows=refs,mean_pq=ref))
    decoder=[p for n,p in model.named_parameters() if not n.startswith('encoder.')]
    optimizer=torch.optim.AdamW([{'params':model.encoder.parameters(),'lr':4.5e-5},{'params':decoder,'lr':3e-4}],weight_decay=.01,fused=True)
    def gradients(i):
        x,valid,mask,rows=batch(samples[i]);optimizer.zero_grad(set_to_none=True);model.train()
        with torch.autocast('cuda',torch.bfloat16):
            layers,aux=model(x,valid,mask);loss=total_loss(layers,aux,rows,mask)
        assert torch.isfinite(loss),loss
        loss.backward();norm=torch.nn.utils.clip_grad_norm_(model.parameters(),1.,error_if_nonfinite=True)
        return float(loss.detach()),float(norm)
    torch.cuda.reset_peak_memory_stats();t=time.monotonic()
    loss,norm=gradients(0);torch.cuda.synchronize()
    profile=dict(shape=[1600,1728],time_seconds=time.monotonic()-t,allocated_gib=torch.cuda.max_memory_allocated()/2**30,reserved_gib=torch.cuda.max_memory_reserved()/2**30,loss=loss,grad_norm=norm,gpu=torch.cuda.get_device_name())
    save('profile.json',profile);event(profile=profile)
    rng=np.random.default_rng(7321);order=np.arange(4);start=time.monotonic()
    for step in range(1,351):
        if (step-1)%4==0:order=rng.permutation(4)
        for group,lr in zip(optimizer.param_groups,(4.5e-5,3e-4)):group['lr']=lr*min(1.,step/10)
        loss,norm=gradients(order[(step-1)%4]);optimizer.step()
        if step==1 or step%10==0:event(step=step,loss=loss,grad_norm=norm,elapsed_s=time.monotonic()-start)
        if step%25==0:
            rows,preds=evaluate(model,samples,metric);pq=float(np.mean([r['metrics'][0] for r in rows]))
            event(evaluation_step=step,curve_pq=pq,oracle_pq=ref,per_window=rows)
            if (pq>=.90 and pq>ref+1e-4) or step==350:
                worst=int(np.argmin([r['metrics'][0] for r in rows]));overlay(samples[worst],preds[worst])
                passed=(pq>=.90 and pq>ref+1e-4)
                from crossing_audit import score_crossings
                start_y=samples[0]['top'];stop_y=samples[-1]['top']+1600
                section=zone.copy();section[:,1]=np.maximum(section[:,1],start_y);section[:,3]=np.minimum(section[:,3],stop_y);section=section[section[:,1]<section[:,3]]
                global_pred=[[p+[0,start_y] for p in c] for c in preds[0]]
                crossings={name:score_crossings(gt,output,section,info['height']) for name,output in [('standalone',global_pred),('oracle1b',full_oracle)]}
                save('gate.json',dict(crossings=crossings,passed=passed,step=step,standalone_pq=pq,oracle_pq=ref,delta=pq-ref,per_window=rows,overlay_top=samples[worst]['top'],elapsed_s=time.monotonic()-start))
                assert passed,f'Crowded overfit gate failed at {step}: model={pq:.8f}, Oracle1B={ref:.8f}, minimum=0.90'
                return
if __name__=='__main__':run()
