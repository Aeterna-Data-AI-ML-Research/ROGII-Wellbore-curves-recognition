"""Confirm color-aware splitting on a fresh set of complete, independently sampled wells."""

import argparse
import hashlib
import json
import random
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
import torch

from benchmark import NOTEBOOK, WINDOW_ROWS, load_metric, load_reference
from research.experiment import COLUMNS, paired_summary, select_wells
from research.finetune import audit_ids
from research.ink_split import split_merged_ink
from research.model_study import write_json
from research.reference_variants import with_parameters
from research.submit_file import full_well_probability


def decoder_audit_ids(labels):
    previous = set(audit_ids(labels, select_wells))
    for phase in ('development', 'holdout', 'confirmation'):
        previous.update(select_wells(labels, phase).id)
    return random.Random(2403).sample(sorted(set(labels.id) - previous), 24)


def run_decoder_audit(data, output, model_class, reference, weights, metric, device, threshold=0.15):
    labels = pd.read_csv(data / 'train_curves_b12.csv', dtype={'id': str})
    ids = decoder_audit_ids(labels)
    selected = labels.set_index('id', drop=False).loc[ids]
    model = model_class().to(device).eval()
    model.load_state_dict(torch.load(weights, map_location='cpu', weights_only=True))
    base = with_parameters(reference, MIN_TRACK=175)
    design = {'protocol_version': 1, 'ids': ids, 'device': device, 'threshold': threshold,
              'sha256': hashlib.sha256(weights.read_bytes()).hexdigest(), 'min_track': 175,
              'metric_sha256': hashlib.sha256(Path(metric.__file__).read_bytes()).hexdigest()}
    signature = hashlib.sha256(json.dumps(design, sort_keys=True).encode()).hexdigest()[:16]
    cache = output / f'ink-audit-{signature}'
    cache.mkdir(parents=True, exist_ok=True)
    per_well = {}
    for row in selected.itertuples(index=False):
        dest = cache / f'{row.id}.json'
        if dest.exists():
            per_well[row.id] = json.loads(dest.read_text())
        else:
            with Image.open(data / 'train_images_b12' / f'{row.id}.tif') as scan:
                image = np.asarray(scan.convert('RGB'))
            prob = full_well_probability(model, image, device)
            curves = base(prob >= int(threshold * 255), image)
            truth = metric._parse_curves(row.curves, ValueError, 'truth')
            zone = json.loads(row.zone)
            scores = {}
            for name, paths in [('control', curves), ('ink_split', split_merged_ink(curves, image))]:
                prediction = metric._parse_curves(paths, metric.ParticipantVisibleError, 'prediction')
                value = metric.score_well(truth, prediction, zone, details=True, chunk=WINDOW_ROWS)
                if value is None:
                    raise ValueError(f'No scoreable labels for {row.id}')
                scores[name] = list(value)
            per_well[row.id] = scores
            write_json(dest, scores)
        print(f'Decoder audit {len(per_well)}/{len(selected)} completed', flush=True)
    summary = {k: dict(zip(COLUMNS, np.mean([s[k] for s in per_well.values()], axis=0).tolist()))
               for k in ('control', 'ink_split')}
    report = dict(design, summary=summary, per_well=per_well,
                  paired=paired_summary(per_well, 'control', 'ink_split'))
    write_json(output / 'decoder-audit.json', report)
    print(json.dumps({'summary': summary, 'paired': report['paired']}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=Path('data'))
    parser.add_argument('--refs', type=Path, default=Path('references'))
    parser.add_argument('--output', type=Path, default=Path('runs/multibatch'))
    parser.add_argument('--device', choices=['mps', 'cuda', 'cpu'], default='mps')
    parser.add_argument('--weights', type=Path, default=Path('references/unet.pt'))
    parser.add_argument('--threshold', type=float, default=0.15)
    args = parser.parse_args()
    cls, decoder = load_reference(args.refs / NOTEBOOK)
    run_decoder_audit(args.data, args.output, cls, decoder, args.weights, load_metric(args.data / 'metric.py'),
                      args.device, args.threshold)
