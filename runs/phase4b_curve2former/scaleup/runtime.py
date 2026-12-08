"""CUDA entry points shared by development, calibration, and test prediction."""
import io,json,os,sys,zipfile
from pathlib import Path
import numpy as np
import torch
from PIL import Image
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from model import Curve2Former
from decode import Track,parts,local_x,disjoint_cores,horizontal_starts
from pilot_data import metric_module,verify
ROOT=Path(os.environ.get('ROGII_PROJECT','/workspace/rogii'))
CACHE=Path(os.environ.get('CURVE4_CACHE',str(HERE)))
OUT=Path(os.environ.get('CURVE4_OUT',str(HERE/'outputs')))
WEIGHTS=ROOT/'phase1c/training/convnext_v2_ema.pt'
GRID=[(.5,.5)]+[(a,b) for a in (.35,.45,.55) for b in (.35,.45,.55)]
def atomic(path,v):
    path.parent.mkdir(parents=True,exist_ok=True);temp=path.with_suffix('.partial')
    temp.write_text(json.dumps(v,allow_nan=False,separators=(',',':')));temp.replace(path)
def setup():
    torch.manual_seed(421057);torch.set_num_threads(2)
    torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
    return verify([ROOT/'shards/splits.json',ROOT/'phase1c/linker_partition.json',WEIGHTS,ROOT/'phase1c/convnext_v2_config.json'])
def model():
    net=Curve2Former(WEIGHTS).cuda().to(memory_format=torch.channels_last)
    net.checkpointing=False;net.encoder.set_grad_checkpointing(False)
    return net
def canvas(image,valid_width):
    width=image.shape[1];assert width==valid_width
    if width%32:image=np.pad(image,((0,0),(0,-width%32),(0,0)),constant_values=255)
    x=torch.from_numpy(np.ascontiguousarray(image)).cuda().permute(2,0,1)[None].float().div_(255)
    valid=2*torch.arange(x.shape[-1]//2,device=x.device)[None,:]<valid_width
    return x,valid

@torch.inference_mode()
def predict(net,im,thresholds):
    """One image forward per tile; cache only decoded x, visibility, presence and queries."""
    width,height=im.size;windows=[[] for _ in thresholds]
    net.eval()
    for top in range(0,height,1600):
        batch_tiles=[[] for _ in thresholds]
        lo=max(0,top-64);hi=min(height,top+1664)
        for left,right in horizontal_starts(width):
            crop=np.full((1728,right-left,3),255,np.uint8)
            crop[lo-top+64:hi-top+64]=np.asarray(im.crop((left,lo,right,hi)).convert('RGB'))
            image,valid=canvas(crop,right-left);zones=valid[:,None,:].expand(-1,864,-1)
            with torch.autocast('cuda',torch.bfloat16):
                layers,_=net(image,valid,zones);cls,vis,z,q=[v[0] for v in layers[-1]]
                assert all(torch.isfinite(v).all() for v in (cls,vis,q,z[...,valid[0]]))
                xpos=2*local_x(z).cpu().numpy()+left
                pres=cls.float().sigmoid().cpu().numpy();prob=vis.float().sigmoid().cpu().numpy()
                vector=torch.nn.functional.normalize(q.float(),dim=1).cpu().numpy()
            for k,(ct,vt) in enumerate(thresholds):
                tracks=[]
                for i in np.flatnonzero(pres>ct):
                    y=np.flatnonzero(prob[i]>vt);xy=np.c_[xpos[i,y],top-64+2*y]
                    segmented=parts(xy)
                    if segmented:tracks.append(Track(np.concatenate(segmented),vector[i],float(pres[i])))
                batch_tiles[k].append((left,right,tracks))
            del layers,z,vis,cls,q
        for k,tiles in enumerate(batch_tiles):windows[k].append((top,min(height,top+1600),tiles))
    return [disjoint_cores(ws) for ws in windows]

def encode(curves):
    result=[]
    for curve in curves:
        values=[]
        for part in curve:
            a=np.rint(part).astype(np.int32)
            if len(a)<2:continue
            # Remove exactly collinear intermediate vertices with forward direction.
            if len(a)>2:
                v=np.diff(a.astype(np.int64),axis=0)
                same=(v[:-1,0]*v[1:,1]==v[:-1,1]*v[1:,0])&((v[:-1]*v[1:]).sum(1)>0)
                a=a[np.r_[True,~same,True]]
            if values:values.append(None)
            values.extend(a.tolist())
        if values:result.append(values)
    return result

def dev_well(net,metric,well):
    with zipfile.ZipFile(CACHE/'dev'/(well+'.zip')) as pack:
        label=json.loads(pack.read('label.json'));assert label['id']==well
        with Image.open(io.BytesIO(pack.read('scan.tif'))) as im:
            curves,cap=predict(net,im,[(.5,.5)])[0]
        gt=metric._parse_curves(label['curves'],ValueError,well);zone=metric._parse_zone(label['zone'])
        prediction=metric._parse_curves(encode(curves),ValueError,well)
        measures=metric.score_well(gt,prediction,zone,chunk=1600,details=True);assert np.isfinite(measures).all()
    return dict(well=well,metrics=list(measures),empty=not curves,cap=cap)

REPLAY={'63fae5bf':0,'d0ea76a6':0,'d4712206':22400,'c3fd7c55':1600,'a9cb5ac1':84800}

def replay_panel(im,well,thresholds,predicted,gt,zone,metric):
    import cv2
    import frozen_control as graph
    top=REPLAY[well];bottom=min(im.height,top+1600)
    sub=zone.copy();sub[:,1]=np.maximum(sub[:,1],top);sub[:,3]=np.minimum(sub[:,3],bottom)
    sub=sub[sub[:,3]>sub[:,1]]
    score=metric.score_well(gt,predicted,sub,chunk=1600,details=True)[0]
    canvas=np.array(im.crop((0,top,im.width,bottom)).convert('RGB'))
    for i,curve in enumerate(predicted):
        for part in graph.clip(curve,top,bottom-1):
            pts=np.rint(part-[0,top]).astype(np.int32)
            cv2.polylines(canvas,[pts],False,((75*i+66)%240,(131*i+215)%240,(43*i+153)%240),2)
    canvas=cv2.resize(canvas,(760,max(1,round(760*(bottom-top)/im.width))))
    canvas=cv2.copyMakeBorder(canvas,40,0,0,0,cv2.BORDER_CONSTANT,value=(255,255,255))
    cv2.putText(canvas,f'Curve2Former OOF   PQ {score:.6f}',(5,27),0,.64,(0,0,0),1,cv2.LINE_AA)
    where=OUT/'replay-panels';where.mkdir(exist_ok=True)
    Image.fromarray(canvas).save(where/f'{well}-{thresholds[0]:.2f}-{thresholds[1]:.2f}.png')

def grid_metrics(net,metric,w,b,allowed,thresholds=GRID,*,detailed=True):
    assert w in allowed and b!='b12'
    import mmap,re
    labels=ROOT/'phase1b/labels'/(b+'.json')
    with labels.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as mm:
        hit=re.search(b'"'+w.encode()+b'"\\s*:\\s*',mm);assert hit
        size=262144
        while True:
            try:label,_=json.JSONDecoder().raw_decode(mm[hit.end():hit.end()+size].decode());break
            except json.JSONDecodeError:
                if hit.end()+size>=len(mm):raise
                size*=2
    gt=metric._parse_curves(label['curves'],ValueError,w);zone=metric._parse_zone(label['zone'])
    with Image.open(ROOT/'phase1b/inputs'/f'train_images_{b}'/(w+'.tif')) as im:
        preds=predict(net,im,thresholds)
        from oracle_metrics import summarize
        import frozen_control
        frozen_control.metric=metric
        results=[]
        for (ct,vt),(curves,cap) in zip(thresholds,preds):
            parsed=metric._parse_curves(encode(curves),ValueError,w)
            stats=summarize(gt,parsed,zone,im.height) if detailed else dict(metrics=list(metric.score_well(gt,parsed,zone,chunk=1600,details=True)))
            if detailed and w in REPLAY:replay_panel(im,w,(ct,vt),parsed,gt,zone,metric)
            results.append(dict(cls=ct,vis=vt,empty=not curves,cap=cap,stats=stats))
    return dict(well=w,batch=b,results=results)

def calibrated(net,metric,beststep,manifest):
    _,batch=setup();partition=json.loads((ROOT/'phase1c/linker_partition.json').read_text())
    ids=sorted(partition['calib_60']);assert len(ids)==60 and set(ids).isdisjoint(manifest['batch'])
    full=[]
    for w in ids:
        path=OUT/'calib'/f'{w}.json'
        if not path.exists():atomic(path,dict(step=beststep,**grid_metrics(net,metric,w,batch[w],ids)))
        row=json.loads(path.read_text());assert row['well']==w and row['step']==beststep;full.append(row)
    folds={};rng=np.random.default_rng(421058);offset=0
    for b in sorted({batch[w] for w in ids}):
        group=sorted(w for w in ids if batch[w]==b);rng.shuffle(group)
        for j,w in enumerate(group):folds[w]=(j+offset)%5
        offset=(offset+len(group))%5
    def winner(group):
        return 1+int(np.argmax(np.mean([[r['results'][i]['stats']['metrics'][0] for i in range(1,10)] for r in group],axis=0)))
    oof={};configs={}
    for f in range(5):
        tuning=[r for r in full if folds[r['well']]!=f];held=[r for r in full if folds[r['well']]==f]
        assert set(r['well'] for r in tuning).isdisjoint(r['well'] for r in held)
        index=winner(tuning);configs[f]=GRID[index]
        for r in held:oof[r['well']]=r['results'][index]['stats']['metrics'][0]
    assert set(oof)==set(ids)
    best=winner(full)
    result=dict(step=beststep,default_pq=float(np.mean([r['results'][0]['stats']['metrics'][0] for r in full])),oof_pq=float(np.mean(list(oof.values()))),oof=oof,folds=folds,outer_thresholds=configs,deployment_thresholds=GRID[best])
    selection=json.loads((OUT/'selected.json').read_text())
    receipt=[]
    for i in (0,29,59):
        w=ids[i]
        repeat=grid_metrics(net,metric,w,batch[w],ids,[GRID[best]],detailed=False)
        expected=full[i]['results'][best]['stats']['metrics']
        observed=repeat['results'][0]['stats']['metrics']
        errors=np.abs(np.subtract(expected,observed))
        assert len(errors)==4 and np.isfinite(errors).all() and max(errors)<=1e-8,(w,errors)
        receipt.append(dict(well=w,expected=expected,observed=observed,max_error=float(max(errors))))
    atomic(OUT/'runtime-parity.json',dict(sha256=selection['sha256'],thresholds=GRID[best],wells=receipt,max_error=max(r['max_error'] for r in receipt)))
    atomic(OUT/'calibration.json',result)
    print('Frozen validation',result['default_pq'],result['oof_pq'],flush=True)
