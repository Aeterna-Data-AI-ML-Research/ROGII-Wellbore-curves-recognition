"""Curve2Former v2 — coarse-memory first pass (Phase 4A token budget).

Full stride-2 memory (~691k tokens) is a separate timed ablation (use_full_stride2_memory=True).
Anchors are width-normalized in [0,1]; pad columns must be masked -inf via `valid`.
"""
import math
import torch
from torch import nn
from torch.nn import functional as F
from torch.utils.checkpoint import checkpoint
from backbone import ConvNeXtDropInBackbone


def resize(x, shape):
    return F.interpolate(x, size=shape, mode='bilinear', align_corners=False)


def position(axis, channels):
    freq = 2 ** torch.linspace(0, 6, channels // 2, device=axis.device)
    phase = axis[..., None] * freq * math.pi
    return torch.cat((phase.sin(), phase.cos()), -1)


class QueryLayer(nn.Module):
    def __init__(self, dim):
        super().__init__()
        self.cross = nn.MultiheadAttention(dim, 4, batch_first=True)
        self.self_attention = nn.MultiheadAttention(dim, 4, batch_first=True)
        self.ff = nn.Sequential(nn.Linear(dim, dim * 3), nn.GELU(), nn.Linear(dim * 3, dim))
        self.norm = nn.ModuleList(nn.LayerNorm(dim) for _ in range(3))

    def forward(self, q, memory, key_padding_mask=None):
        q = self.norm[0](q + self.cross(q, memory, memory, key_padding_mask=key_padding_mask, need_weights=False)[0])
        q = self.norm[1](q + self.self_attention(q, q, q, need_weights=False)[0])
        return self.norm[2](q + self.ff(q))


class Curve2Former(nn.Module):
    def __init__(self, weights, use_full_stride2_memory: bool = False):
        super().__init__()
        self.use_full_stride2_memory = use_full_stride2_memory
        base = ConvNeXtDropInBackbone(pretrained=False)
        for name in ('encoder', 'mix8', 'mix16', 'up16', 'up8', 'up4'):
            setattr(self, name, getattr(base, name))
        self.register_buffer('mean', base.mean)
        self.register_buffer('std', base.std)
        self.chroma = nn.Sequential(nn.Conv2d(4, 32, 3, 2, 1), nn.GroupNorm(8, 32), nn.SiLU())
        self.pixel = nn.Conv2d(128, 64, 1)
        self.memory = nn.Conv2d(128, 96, 1)
        self.aux = nn.Conv2d(96, 1, 1)
        self.queries = nn.Parameter(torch.randn(48, 96) * .02)
        # Width-normalized anchors in [0, 1] over the UNPADDED content extent (caller supplies valid).
        self.register_buffer('anchors', torch.linspace(0, 1, 48))
        self.layers = nn.ModuleList(QueryLayer(96) for _ in range(4))
        self.project = nn.Linear(96, 96)
        self.presence = nn.Linear(96, 1)
        self.visibility = nn.GRU(193, 24, batch_first=True, bidirectional=True)
        self.vis_out = nn.Linear(48, 1)
        self.checkpointing = True
        state = torch.load(weights, weights_only=True, map_location='cpu')
        current = self.state_dict()
        loaded = {k: v for k, v in state.items() if k.startswith('encoder.') and k in current and v.shape == current[k].shape}
        self.load_state_dict(loaded, strict=False)
        params = dict(self.named_parameters())
        enc = {k: p.numel() for k, p in params.items() if k.startswith('encoder.')}
        self.integrity = dict(
            loaded_keys=len(loaded),
            new_keys=len(current) - len(loaded),
            encoder_loaded=sum(n for k, n in enc.items() if k in loaded),
            encoder_total=sum(enc.values()),
            batchnorm2d=sum(isinstance(m, nn.BatchNorm2d) for m in self.modules()),
            use_full_stride2_memory=use_full_stride2_memory,
        )
        assert self.integrity['encoder_loaded'] >= .95 * self.integrity['encoder_total'] and self.integrity['batchnorm2d'] == 0
        self.encoder.set_grad_checkpointing(True)

    def features(self, image, valid):
        f4, f8, f16, f32 = self.encoder((image - self.mean) / self.std)
        d16 = self.up16(torch.cat((resize(f32, f16.shape[-2:]), self.mix16(f16)), 1))
        d8 = self.up8(torch.cat((resize(d16, f8.shape[-2:]), self.mix8(f8)), 1))
        d4 = self.up4(torch.cat((resize(d8, f4.shape[-2:]), f4), 1))
        if self.use_full_stride2_memory:
            # Timed ablation only — ~16× tokens vs coarse pool.
            mem = self.memory(F.avg_pool2d(d4, (2, 1))).permute(0, 2, 3, 1)
        else:
            # Default first pass: coarse memory (4,1) pool → ~43k tokens at 1600×1728.
            mem = self.memory(F.avg_pool2d(d4, (4, 1))).permute(0, 2, 3, 1)
        h, w = mem.shape[1:3]
        # Positional grid over the padded tensor; key_padding_mask zeros invalid columns.
        y, x = torch.meshgrid(
            torch.linspace(0, 1, h, device=image.device),
            torch.linspace(0, 1, w, device=image.device),
            indexing='ij',
        )
        mem = mem + torch.cat((position(y, 48), position(x, 48)), -1).to(mem.dtype)
        # valid is half-res columns; downsample further to memory width
        col_valid = valid
        while col_valid.shape[-1] > w:
            col_valid = col_valid[..., ::2][..., :w] if col_valid.shape[-1] // 2 >= w else col_valid[..., :w]
        if col_valid.shape[-1] < w:
            pad = w - col_valid.shape[-1]
            col_valid = F.pad(col_valid.float(), (0, pad)).bool()
        key_padding_mask = ~col_valid[:, None, :].expand(-1, h, -1).reshape(len(image), h * w)
        skip = self.chroma(torch.cat((image, image.amax(1, keepdim=True) - image.amin(1, keepdim=True)), 1))
        pix = torch.cat((resize(self.pixel(d4), skip.shape[-2:]), skip), 1)
        return pix, mem.flatten(1, 2), key_padding_mask

    def heads(self, q, pix, valid, zone):
        z = torch.einsum('bqc,bcyx->bqyx', self.project(q), pix) / math.sqrt(96)
        z = z.masked_fill(~valid[:, None, None, :], -torch.inf)
        pooled_z = torch.where(zone[:, None], z, z.detach())
        pooled = torch.einsum('bqyx,bcyx->bqcy', pooled_z.softmax(-1), pix)
        count = q.shape[1]
        h = pix.shape[2]
        seq = torch.cat((pooled, q[:, :, :, None].expand(-1, -1, -1, h), pooled_z.amax(-1)[:, :, None, :]), 2)
        temporal, _ = self.visibility(seq.flatten(0, 1).transpose(1, 2).contiguous())
        vis = self.vis_out(temporal).reshape(-1, count, h)
        return self.presence(q).squeeze(-1), vis, z, q

    def forward(self, image, valid, zone):
        use_ckpt = self.checkpointing and self.training and torch.is_grad_enabled()
        if use_ckpt:
            pix, mem, kpm = checkpoint(self.features, image, valid, use_reentrant=False)
        else:
            pix, mem, kpm = self.features(image, valid)
        q = (self.queries + position(self.anchors, 96))[None].expand(len(image), -1, -1)
        layers = []
        for i, layer in enumerate(self.layers):
            q = layer(q, mem, key_padding_mask=kpm)
            # First 3 heads coarse (stride-4v on pix); final head full stride-2 pix.
            stride = 1 if i == 3 else 2
            layer_pix = pix[:, :, ::stride]
            layer_zone = zone[:, ::stride]
            if use_ckpt:
                layers.append(checkpoint(self.heads, q, layer_pix, valid, layer_zone, use_reentrant=False))
            else:
                layers.append(self.heads(q, layer_pix, valid, layer_zone))
        return layers, self.aux(pix)[:, 0]
