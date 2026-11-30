"""Write a competition-format prediction ZIP with the validated full-well decoder."""

import argparse
import csv
import io
import json
import os
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
import torch

from benchmark import NOTEBOOK, load_metric, load_reference, predict_window
from research.reference_variants import with_parameters
from research.ink_split import split_merged_ink


def full_well_probability(model, image, device):
    return predict_window(model, image, 0, len(image), device, tile=512, overlap=32, batch_size=2)


def write_predictions(sample, images, destination, model, decoder, threshold, device, metric, split_ink=True):
    ids = pd.read_csv(sample, usecols=['id'], dtype={'id': str}).id
    if ids.empty or ids.isna().any() or ids.duplicated().any():
        raise ValueError('The sample submission requires a unique nonempty id for every well.')
    scans = {}
    for well in ids:
        matches = [folder / f'{well}.tif' for folder in images if (folder / f'{well}.tif').is_file()]
        if len(matches) != 1:
            raise ValueError(f'Expected one image for {well}, found {len(matches)}')
        scans[well] = matches[0]
    destination.parent.mkdir(parents=True, exist_ok=True)
    # Publish the ZIP only after every well has passed the organizer's curve parser.
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        archive = Path(temp) / 'predictions.zip'
        with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED, allowZip64=True) as z:
            with z.open('submission.csv', 'w', force_zip64=True) as raw, io.TextIOWrapper(raw, encoding='utf-8', newline='') as out:
                writer = csv.writer(out)
                writer.writerow(['id', 'curves'])
                for i, (well, path) in enumerate(scans.items(), 1):
                    with Image.open(path) as scan:
                        image = np.asarray(scan.convert('RGB'))
                    probability = full_well_probability(model, image, device)
                    curves = decoder(probability >= int(threshold * 255), image)
                    if split_ink:
                        curves = split_merged_ink(curves, image)
                    metric._parse_curves(curves, metric.ParticipantVisibleError, well)
                    writer.writerow([well, json.dumps(curves, separators=(',', ':'))])
                    print(f'{i}/{len(scans)} wells written', flush=True)
        os.replace(archive, destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sample', type=Path, default=Path('data/sample_submission.csv'))
    parser.add_argument('--images', type=Path, nargs='+', default=[Path('data/test_images_01'), Path('data/test_images_02')])
    parser.add_argument('--output', type=Path, default=Path('runs/submission.csv.zip'))
    parser.add_argument('--weights', type=Path, help='Alternate detector checkpoint. Defaults to the published U-Net.')
    parser.add_argument('--threshold', type=float, default=0.15)
    parser.add_argument('--split-ink', action=argparse.BooleanOptionalAction, default=True,
                        help='Use the color-aware decoder validated on 24 complete wells')
    parser.add_argument('--device', choices=['cuda', 'mps', 'cpu'], default='mps')
    parser.add_argument('--refs', type=Path, default=Path('references'))
    parser.add_argument('--metric', type=Path, default=Path('data/metric.py'))
    args = parser.parse_args()
    if not 0 < args.threshold < 1:
        parser.error('threshold must be between 0 and 1')
    cls, reference = load_reference(args.refs / NOTEBOOK)
    detector = cls().to(args.device).eval()
    detector.load_state_dict(torch.load(args.weights or args.refs / 'unet.pt', map_location='cpu', weights_only=True))
    write_predictions(args.sample, args.images, args.output, detector, with_parameters(reference, MIN_TRACK=175),
                      args.threshold, args.device, load_metric(args.metric), args.split_ink)


if __name__ == '__main__':
    main()
