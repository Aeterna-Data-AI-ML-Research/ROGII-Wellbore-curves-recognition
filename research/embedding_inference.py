"""Run the frozen embedding checkpoint and ranked decoder on a complete RGB scan."""

import hashlib
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from research.embedding_filter import filter_embedding_curves
from research.embedding_graph import limit_continuous_parts
from research.window_pruning import prune_depth_windows


class EmbeddingDecoderBlock(nn.Module):
    def __init__(self, inputs, outputs):
        super().__init__()
        def convolution(channels):
            return nn.Sequential(nn.Conv2d(channels, outputs, 3, padding=1, bias=False),
                                 nn.BatchNorm2d(outputs), nn.ReLU(inplace=True))
        self.conv1 = convolution(inputs)
        self.conv2 = convolution(outputs)

    def forward(self, value, skip):
        value = F.interpolate(value, scale_factor=2, mode="nearest")
        if skip is not None:
            value = torch.cat((value, skip), dim=1)
        return self.conv2(self.conv1(value))


class WellEmbeddingNet(nn.Module):
    """ResNet-34 U-Net with the parameter names and forward pass of the published checkpoint."""
    def __init__(self):
        super().__init__()
        from torchvision.models import resnet34

        self.register_buffer("mean", torch.tensor([.485, .456, .406]).reshape(1, 3, 1, 1))
        self.register_buffer("std", torch.tensor([.229, .224, .225]).reshape(1, 3, 1, 1))
        self.m = nn.Module()
        self.m.encoder = resnet34(weights=None)
        del self.m.encoder.fc
        self.m.decoder = nn.Module()
        widths = [(768, 256), (384, 128), (192, 64), (128, 32), (32, 16)]
        self.m.decoder.blocks = nn.ModuleList(EmbeddingDecoderBlock(a, b) for a, b in widths)
        self.m.segmentation_head = nn.Sequential(nn.Conv2d(16, 7, 3, padding=1))

    def forward(self, image):
        encoder = self.m.encoder
        normalized = (image.permute(0, 3, 1, 2).float() / 255 - self.mean) / self.std
        first = encoder.relu(encoder.bn1(encoder.conv1(normalized)))
        second = encoder.layer1(encoder.maxpool(first))
        third = encoder.layer2(second)
        fourth = encoder.layer3(third)
        value = encoder.layer4(fourth)
        for block, skip in zip(self.m.decoder.blocks, (fourth, third, second, first, None)):
            value = block(value, skip)
        return self.m.segmentation_head(value)


def load_embedding_checkpoint(path, device, ranked_model):
    """Verify the supplied offline weights before loading them on the requested device."""
    path = Path(path)
    with path.open("rb") as file:
        digest = hashlib.sha256()
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    if digest.hexdigest() != ranked_model["embedding_checkpoint_sha256"]:
        raise ValueError("Expected the public ResNet-34 embedding checkpoint")
    if torch.device(device).type == "cuda":
        torch.backends.cudnn.allow_tf32 = False
        torch.backends.cuda.matmul.allow_tf32 = False
    net = WellEmbeddingNet().eval().to(device, memory_format=torch.channels_last)
    net.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
    return net


@torch.inference_mode()
def embedding_maps(net, image, device):
    """Predict 1,024-pixel cores with a 64-pixel halo, in the original image coordinates."""
    h, w = image.shape[:2]
    if image.dtype != np.uint8 or image.ndim != 3 or image.shape[2] != 3 or min(h, w) == 0:
        raise ValueError("Expected a nonempty H by W by 3 uint8 RGB scan")
    probability = np.empty((h, w), np.uint8)
    rows, cols, vectors = [], [], []
    for y in range(0, h, 1024):
        for x in range(0, w, 1024):
            y0, x0 = max(0, y - 64), max(0, x - 64)
            y1, x1 = min(h, y + 1088), min(w, x + 1088)
            dy, dx = y0 - y + 64, x0 - x + 64
            tile = np.full((1, 1152, 1152, 3), 255, np.uint8)
            tile[0, dy:dy+y1-y0, dx:dx+x1-x0] = image[y0:y1, x0:x1]
            hh, ww = min(1024, h-y), min(1024, w-x)
            maps = net(torch.from_numpy(tile).to(device))[0, :, 64:64+hh, 64:64+ww]
            probs = maps[0].sigmoid()
            probability[y:y+hh, x:x+ww] = (probs * 255).round().byte().cpu().numpy()
            fy, fx = torch.nonzero(probs >= .3, as_tuple=True)
            vectors.append(maps[1:, fy, fx].T.half().cpu().numpy())
            rows.append((fy + y).int().cpu().numpy())
            cols.append((fx + x).int().cpu().numpy())
    return probability, (np.concatenate(rows), np.concatenate(cols), np.concatenate(vectors))


def trace_embedding_scan(net, image, device, graph, metric, ranked_model, *, window_model=None):
    """Return competition-format polylines. The official second entry uses the default filter."""
    probability, features = embedding_maps(net, image, device)
    raw = limit_continuous_parts(graph(probability, features, {"GAP_MAX": 300}), metric)
    del features
    paths = filter_embedding_curves(raw, probability, metric, ranked_model, ranked_pruning=True)
    if window_model is not None:
        paths = prune_depth_windows(paths, probability, metric, window_model)
        paths = limit_continuous_parts(paths, metric)
    metric._parse_curves(paths, metric.ParticipantVisibleError, "embedding predictions")
    return paths
