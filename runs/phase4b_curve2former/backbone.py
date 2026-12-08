"""Backbone classes used by the Phase 4A-0 model, copied from the frozen project source."""
import timm
import torch
from torch import nn
from torch.nn import functional as F


class VerticalBiGRUMixer(nn.Module):
    def __init__(self, channels: int):
        super().__init__()
        self.gru = nn.GRU(channels, channels // 2, num_layers=1, batch_first=True, bidirectional=True)
        self.norm = nn.GroupNorm(16, channels)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        b, c, h, w = x.shape
        seq = x.permute(0, 3, 2, 1).reshape(b * w, h, c)
        out, _ = self.gru(seq)
        out = out.reshape(b, w, h, c).permute(0, 3, 2, 1).contiguous()
        return self.norm(x + out)


class ConvBlock(nn.Module):
    def __init__(self, in_ch: int, out_ch: int):
        super().__init__()
        self.block = nn.Sequential(
            nn.Conv2d(in_ch, out_ch, 3, padding=1, bias=False),
            nn.GroupNorm(16, out_ch),
            nn.SiLU(inplace=True),
            nn.Conv2d(out_ch, out_ch, 3, padding=1, bias=False),
            nn.GroupNorm(16, out_ch),
            nn.SiLU(inplace=True),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.block(x)


class ConvNeXtDropInBackbone(nn.Module):
    """Drop-in replacement for frozen ResNet-34: outputs foreground logit + 16D L2 embeddings."""
    def __init__(self, backbone_name: str = "convnext_base.fb_in22k_ft_in1k_384", emb_dim: int = 16, pretrained: bool = True):
        super().__init__()
        self.encoder = timm.create_model(backbone_name, pretrained=pretrained, features_only=True)
        chs = self.encoder.feature_info.channels()
        self.mix16 = VerticalBiGRUMixer(chs[2])
        self.mix8 = VerticalBiGRUMixer(chs[1])

        self.up16 = ConvBlock(chs[3] + chs[2], 256)
        self.up8 = ConvBlock(256 + chs[1], 192)
        self.up4 = ConvBlock(192 + chs[0], 128)
        self.up2 = ConvBlock(128, 96)
        self.up1 = ConvBlock(96 + 3, 64)

        self.register_buffer("mean", torch.tensor([.485,.456,.406]).view(1,3,1,1))
        self.register_buffer("std", torch.tensor([.229,.224,.225]).view(1,3,1,1))
        self.head_fg = nn.Conv2d(64, 1, 1)
        self.head_emb = nn.Conv2d(64, emb_dim, 1)

    def decode_features(self, x: torch.Tensor) -> torch.Tensor:
        f4, f8, f16, f32 = self.encoder((x-self.mean)/self.std)
        f16 = self.mix16(f16)
        f8 = self.mix8(f8)

        d16 = self.up16(torch.cat([F.interpolate(f32, size=f16.shape[-2:], mode="bilinear", align_corners=False), f16], dim=1))
        d8 = self.up8(torch.cat([F.interpolate(d16, size=f8.shape[-2:], mode="bilinear", align_corners=False), f8], dim=1))
        d4 = self.up4(torch.cat([F.interpolate(d8, size=f4.shape[-2:], mode="bilinear", align_corners=False), f4], dim=1))
        d2 = self.up2(F.interpolate(d4, scale_factor=2.0, mode="bilinear", align_corners=False))
        return self.up1(torch.cat([F.interpolate(d2, size=x.shape[-2:], mode="bilinear", align_corners=False), x], dim=1))

    def forward(self, x: torch.Tensor) -> dict[str, torch.Tensor]:
        d1 = self.decode_features(x)
        return {
            "fg": self.head_fg(d1),
            "emb": F.normalize(self.head_emb(d1), dim=1, eps=1e-6),
        }
