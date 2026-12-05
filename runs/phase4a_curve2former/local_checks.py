from pathlib import Path
import torch
from checks import checks
from model import Curve2Former
from pilot_data import metric_module,PROJECT
torch.set_num_threads(2)
weights=PROJECT/'runs/phase1c/checkpoints/convnext_v2_ema.pt'
report=checks(Curve2Former(weights),metric_module(PROJECT/'data/metric.py'),'cpu')
print(report,flush=True)
