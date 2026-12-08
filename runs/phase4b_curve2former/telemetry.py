"""Isolated warmed bf16 forward/backward sizing runs with explicit OOM records."""
import argparse,json,time,traceback
from pathlib import Path
import torch
from model import Curve2Former
from objective import total_loss

def run(width,batch,checkpointed):
    torch.manual_seed(719);torch.set_num_threads(2);device='cuda'
    torch.backends.cudnn.allow_tf32=False;torch.backends.cuda.matmul.allow_tf32=False
    model=Curve2Former(Path('/workspace/rogii/phase1c/training/convnext_v2_ema.pt')).to(device,memory_format=torch.channels_last).train()
    model.checkpointing=checkpointed;model.encoder.set_grad_checkpointing(checkpointed)
    image=torch.rand(batch,3,1600,width,device=device);valid=torch.ones(batch,width//2,dtype=torch.bool,device=device)
    zone=valid[:,None,:].expand(-1,800,-1)
    rows=torch.linspace(64,width-64,11,device=device)[:,None]+4*torch.sin(torch.arange(800,device=device)/12)
    optim=torch.optim.AdamW(model.parameters(),lr=1e-5,fused=True)
    times=[]
    for i in range(4):
        optim.zero_grad(set_to_none=True);torch.cuda.synchronize()
        if i==1:torch.cuda.reset_peak_memory_stats()
        start=time.perf_counter()
        with torch.autocast('cuda',torch.bfloat16):
            layers,aux=model(image,valid,zone);loss=total_loss(layers,aux,[rows]*batch,zone)
        assert torch.isfinite(loss)
        loss.backward();torch.cuda.synchronize()
        if i:times.append(time.perf_counter()-start)
        torch.nn.utils.clip_grad_norm_(model.parameters(),1,error_if_nonfinite=True)
        optim.step()
        del layers,aux,loss
    return dict(seconds=times,peak_allocated_bytes=torch.cuda.max_memory_allocated(),peak_reserved_bytes=torch.cuda.max_memory_reserved(),device_bytes=torch.cuda.get_device_properties(0).total_memory)
if __name__=='__main__':
    import sys
    width,batch,ck=map(int,sys.argv[1:]);r=dict(width=width,batch=batch,checkpointing=bool(ck))
    try:r.update(run(width,batch,bool(ck)),status='measured')
    except torch.OutOfMemoryError:
        r.update(status='OOM',traceback=traceback.format_exc());print(r['traceback'],flush=True)
    out=Path(__file__).parent/'receipts'/f'time-{width}-{batch}-{ck}.json';out.write_text(json.dumps(r,indent=2))
    print(r,flush=True)
