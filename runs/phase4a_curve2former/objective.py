import torch
from torch.nn import functional as F
from scipy.optimize import linear_sum_assignment

def local_x(z):
    peak=z.argmax(-1)
    offsets=torch.arange(-3,4,device=z.device)
    index=peak[...,None]+offsets
    valid=(index>=0)&(index<z.shape[-1])
    safe=index.clamp(0,z.shape[-1]-1)
    weight=z.gather(-1,safe).float().masked_fill(~valid,-torch.inf).softmax(-1)
    return (weight*safe).sum(-1)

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

def total_loss(layers,aux,targets,zones):
    losses=[]
    for cls,vis,z,_ in layers:
        stride=zones.shape[1]//z.shape[2]
        losses.append(torch.stack([match_loss(cls[i],vis[i],z[i],rows[:,::stride],zones[i,::stride]) for i,rows in enumerate(targets)]).mean())
    dense=torch.zeros_like(aux,dtype=torch.float32)
    for i,rows in enumerate(targets):
        curve,y=torch.where(rows.isfinite())
        dense[i,y,(rows[curve,y]/2).round().long().clamp(0,aux.shape[-1]-1)]=1
    pred=aux.float()[zones];truth=dense[zones]
    dense_loss=aux.sum()*0 if not len(pred) else F.binary_cross_entropy_with_logits(pred,truth)+1-(2*(pred.sigmoid()*truth).sum()+1)/((pred.sigmoid()+truth).sum()+1)
    return torch.stack(losses).mean()+.25*dense_loss
