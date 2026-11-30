"""Fine-tune the published U-Net with supervision confined to annotated tracks."""

import argparse
import hashlib
import json
import random
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
import torch
from torch.nn import functional as F

from benchmark import NOTEBOOK, load_reference

SEED = 2401
CROP = 224
CROPS_PER_WELL = 32
STEPS = (120, 360)
BATCH_SIZE = 12
LR = 0.0002


def training_ids(manifest):
    """Sample an equal number of distinct wells per training batch."""
    rng = random.Random(SEED)
    batches = ('b02', 'b04', 'b06', 'b08', 'b10')
    return {part: rng.sample(sorted(manifest.loc[manifest.part == part, 'id']), 16)
            for part in batches}


def audit_ids(labels, select_wells):
    """Exclude all 60 wells used in earlier studies before drawing the audit cohort."""
    previous = set().union(*(select_wells(labels, split).id for split in
                             ('development', 'holdout', 'confirmation')))
    return random.Random(2402).sample(sorted(set(labels.id) - previous), 24)


def well_crops(image_file, mask_file, zones, rng):
    """Draw half the centers from labeled ink and half uniformly from labeled area."""
    with Image.open(image_file) as scan, Image.open(mask_file) as target:
        if scan.size != target.size:
            raise ValueError(f'Dimensions differ for {image_file}')
        width, height = scan.size
        mask = np.asarray(target.convert('L')) > 0
        rgb = scan.convert('RGB')
    valid = np.zeros((height, width), dtype=bool)
    for x0, y0, x1, y1 in zones:
        left, top = max(0, int(np.ceil(x0))), max(0, int(np.ceil(y0)))
        right, bottom = min(width, int(np.floor(x1)) + 1), min(height, int(np.floor(y1)) + 1)
        if left < right and top < bottom:
            valid[top:bottom, left:right] = True
    # Sample rows by their eligible pixel count. This avoids a coordinate array
    # for every pixel of a potentially 100,000-row scan.
    ink = mask & valid
    if not valid.any():
        raise ValueError(f'Empty annotation zone for {image_file}')
    pools = [valid, ink if ink.any() else valid]
    row_cdf = [np.cumsum(p.sum(axis=1), dtype=np.int64) for p in pools]
    for index in range(CROPS_PER_WELL):
        pool = index % 2
        cdf = row_cdf[pool]
        cy = int(cdf.searchsorted(rng.integers(cdf[-1]), side='right'))
        cx = int(rng.choice(np.flatnonzero(pools[pool][cy])))
        left = int(np.clip(cx - rng.integers(24, CROP - 24), 0, max(width - CROP, 0)))
        top = int(np.clip(cy - rng.integers(24, CROP - 24), 0, max(height - CROP, 0)))
        right, bottom = min(width, left + CROP), min(height, top + CROP)
        h, w = bottom - top, right - left
        image = np.full((CROP, CROP, 3), 255, dtype=np.uint8)
        image[:h, :w] = np.asarray(rgb.crop((left, top, right, bottom)))
        # 0 = unannotated, 1 = annotated background, 2 = annotated curve.
        target = np.zeros((CROP, CROP), dtype=np.uint8)
        target[:h, :w] = valid[top:bottom, left:right].astype(np.uint8) + ink[top:bottom, left:right]
        yield image, target


def build_crops(data, selected):
    rng = np.random.default_rng(SEED)
    count = sum(map(len, selected.values())) * CROPS_PER_WELL
    images = np.empty((count, CROP, CROP, 3), dtype=np.uint8)
    targets = np.empty((count, CROP, CROP), dtype=np.uint8)
    index = 0
    for part, ids in selected.items():
        zones = pd.read_csv(data / f'train_curves_{part}.csv', usecols=['id', 'zone'],
                            dtype={'id': str}).set_index('id').zone
        for well in ids:
            crops = well_crops(data / f'train_images_{part}' / f'{well}.tif',
                               data / f'train_masks_{part}' / f'{well}.png',
                               json.loads(zones[well]), rng)
            for image, target in crops:
                images[index], targets[index] = image, target
                index += 1
        print(f'{part} ready, {index} crops', flush=True)
    return images, targets


def zone_loss(logits, target):
    """Compute weighted BCE and soft Dice only where the annotator worked."""
    valid, y = (target > 0).float(), (target == 2).float()
    logits = logits.float()
    bce = F.binary_cross_entropy_with_logits(logits, y, reduction='none',
                                             pos_weight=logits.new_tensor(4.0))
    p = logits.sigmoid() * valid
    axes = (1, 2, 3)
    dice = (2 * (p * y).sum(axes) + 1) / (p.sum(axes) + y.sum(axes) + 1)
    return (bce * valid).sum() / valid.sum().clamp_min(1) + (1 - dice).mean()


def fit_detector(data, weights, model_class, output, device, manifest_file=None):
    manifest = data / 'train_manifest.csv' if manifest_file is None else manifest_file
    selected = training_ids(pd.read_csv(manifest, dtype={'id': str}))
    images, targets = build_crops(data, selected)
    torch.manual_seed(SEED)
    rng = np.random.default_rng(SEED)
    model = model_class().to(device)
    model.load_state_dict(torch.load(weights, map_location='cpu', weights_only=True))
    # Keep pretrained BatchNorm running statistics on small, deliberately balanced patches.
    # Gradients still update convolution weights and BatchNorm affine parameters.
    model.eval()
    optimizer = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=1e-4)
    output.mkdir(exist_ok=True, parents=True)
    report = {'seed': SEED, 'crop': CROP, 'crops_per_well': CROPS_PER_WELL, 'batch_size': BATCH_SIZE,
              'lr': LR, 'steps': STEPS, 'training_wells': selected, 'device': device,
              'base_sha256': hashlib.sha256(weights.read_bytes()).hexdigest(),
              'torch_version': str(torch.__version__), 'snapshots': {}}
    for step in range(1, max(STEPS) + 1):
        idx = rng.choice(len(images), size=BATCH_SIZE, replace=False)
        x = torch.from_numpy(images[idx]).to(device).permute(0, 3, 1, 2).float().div_(255)
        y = torch.from_numpy(targets[idx]).to(device).unsqueeze(1)
        for dim in (2, 3):
            if rng.random() < 0.5:
                x, y = x.flip(dim), y.flip(dim)
        brightness = rng.uniform(0.90, 1.10, (len(x), 1, 1, 1)).astype(np.float32)
        x = (x * torch.from_numpy(brightness).to(device)).clamp_(0, 1)
        optimizer.zero_grad(set_to_none=True)
        loss = zone_loss(model(x), y)
        loss.backward()
        optimizer.step()
        if step % 40 == 0:
            print(f'Step {step} / {max(STEPS)}, batch loss {loss.item():.4f}', flush=True)
        if step in STEPS:
            dest = output / f'step-{step}.pt'
            with tempfile.TemporaryDirectory(dir=output) as directory:
                checkpoint = Path(directory) / dest.name
                torch.save({key: value.detach().cpu() for key, value in model.state_dict().items()}, checkpoint)
                report['snapshots'][str(step)] = hashlib.sha256(checkpoint.read_bytes()).hexdigest()
                checkpoint.replace(dest)
                metadata = Path(directory) / 'training.json'
                metadata.write_text(json.dumps(report, indent=2) + '\n')
                metadata.replace(output / metadata.name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=Path('data'))
    parser.add_argument('--refs', type=Path, default=Path('references'))
    parser.add_argument('--output', type=Path, default=Path('runs/multibatch'))
    parser.add_argument('--device', choices=['cuda', 'mps', 'cpu'], default='mps')
    args = parser.parse_args()
    model_class, _ = load_reference(args.refs / NOTEBOOK)
    fit_detector(args.data, args.refs / 'unet.pt', model_class, args.output, args.device)


if __name__ == '__main__':
    main()
