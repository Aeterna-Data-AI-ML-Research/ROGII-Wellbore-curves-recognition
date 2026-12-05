import inspect
import json
import numpy as np
import torch
from model import Curve2Former
from objective import match_loss,total_loss
from decode import parts,decode,disjoint_cores,horizontal,Track,final_curves

def checks(model,metric,device):
    print(inspect.getsource(match_loss),inspect.getsource(parts),inspect.getsource(decode),inspect.getsource(disjoint_cores),flush=True)
    print('Warm start:',model.integrity,flush=True)
    torch.manual_seed(719)
    q,h,w=5,64,96
    with torch.enable_grad():
        cls=torch.tensor([4.,4.,2.,1.,-2.],device=device,requires_grad=True)
        vis=torch.randn(q,h,device=device,requires_grad=True)
        z=torch.randn(q,h,w,device=device);z[-1,:,80:]+=10;z.requires_grad_()
        zone=torch.zeros(h,w,dtype=torch.bool,device=device);zone[8:56,12:65]=True
        rows=torch.full((2,h),float('nan'),device=device);rows[0,9:50]=36;rows[1,12:48]=92
        aux=torch.zeros(1,h,w,device=device,requires_grad=True)
        layers=[(cls[None],vis[None],z[None],None)]
        loss=total_loss(layers,aux,[rows],zone[None])
        perm=total_loss(layers,aux,[rows.flip(0)],zone[None])
        delta=float((loss-perm).detach().abs());assert delta<=1e-5,delta
        loss.backward()
        counts=dict(cls=int(cls.grad[-1].count_nonzero()),vis=int(vis.grad[:,~zone.any(-1)].count_nonzero()),Z=int(z.grad[:,~zone].count_nonzero()),aux=int(aux.grad[0,~zone].count_nonzero()))
        assert all(v==0 for v in counts.values()),counts
        assert all(t.grad.abs().sum()>0 for t in [cls,vis,z,aux])
    # Unequal images and targets exercise the actual model, heads, and batch reduction.
    model.eval()
    with torch.no_grad():
        img=torch.rand(2,3,128,192,device=device);valid=torch.ones(2,96,dtype=torch.bool,device=device)
        zones=zone[None].expand(2,-1,-1); targets=[rows,rows[:1]]
        forward=lambda x:model(x,valid,zones)
        a,ax=forward(img);b,bx=forward(img.flip(0))
        batch=float((total_loss(a,ax,targets,zones)-total_loss(b,bx,targets[::-1],zones)).abs())
        assert batch<=1e-4,batch
    y=np.arange(0,160,2);xs=np.array([20.,70.,130.]);vectors=np.eye(3)
    tracks=lambda ys:[Track(np.c_[np.full(len(ys),x),ys],v,.9) for x,v in zip(xs,vectors)]
    first,second=tracks(np.arange(0,192,2)),tracks(np.arange(64,256,2))
    simulate=lambda later:disjoint_cores([(0,128,[(0,160,first)]),(128,256,[(0,160,later)])])
    joined,cap=simulate(second);shuffled,_=simulate(second[::-1])
    assert len(joined)==len(shuffled)==3 and not cap
    assert all(np.array_equal(a[0],b[0]) for a,b in zip(joined,shuffled,strict=True))
    assert all(len(p)>=2 and len(np.unique(p[:,1]))==len(p) for c in joined for p in c)
    # Both adjacent native strips see two tracks 3 px apart in their overlap.
    def tile_tracks(coords):
        return [Track(np.c_[np.full(128,x),np.arange(0,256,2)],np.eye(4)[j],.9) for j,x in coords]
    wide=horizontal([(0,1792,tile_tracks([(0,110),(1,1660),(2,1663)])),(1536,3328,tile_tracks([(1,1660),(2,1663),(3,2700)]))])
    assert len(wide)==4 and len({float(t.xy[:,0].mean()) for t in wide})==4
    # Independent row-wise identity permutations destroy geometry while preserving ink.
    rng=np.random.default_rng(791);truth=tracks(np.arange(0,256,2))
    mixed=np.stack([rng.permutation(xs) for _ in range(128)])
    shuffled_gt=[[np.c_[mixed[:,j],np.arange(0,256,2)]] for j in range(3)]
    zrect=np.array([[0,0,160,256]],float)
    good=metric.score_well([ [t.xy] for t in truth],joined,zrect,chunk=1600)
    bad=metric.score_well(shuffled_gt,joined,zrect,chunk=1600)
    assert good>.98 and bad<.2,(good,bad)
    return dict(warm_start=model.integrity,outside_zone_nonzero_gradients=counts,target_order_delta=delta,batch_order_delta=batch,stitch_order_identical=True,wide_nms_unique=4,disjoint_core_duplicates=0,negative_control_pq=bad,positive_control_pq=good)
