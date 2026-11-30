"""Select detector settings on old development wells and compare on fresh whole wells."""

import argparse
import hashlib
import json
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
import torch

from benchmark import (NOTEBOOK, WINDOW_ROWS, clip_zones, load_metric, load_reference,
                       predict_window, validation_spans)
from research.experiment import COLUMNS, paired_summary, score_window, select_wells
from research.finetune import STEPS, audit_ids
from research.submit_file import full_well_probability
from research.reference_variants import with_parameters


def score_models(row, data, models, decoder, metric, device, whole):
    with Image.open(data / 'train_images_b12' / f'{row.id}.tif') as scan:
        image = np.asarray(scan.convert('RGB'))
    zones = json.loads(row.zone)
    truth = metric._parse_curves(row.curves, ValueError, 'truth')
    # At audit time the detector and decoder see the entire scan. Annotation
    # rectangles enter only the scorer, exactly as they would on hidden labels.
    spans = [(0, len(image))] if whole else validation_spans(zones, len(image), 3)
    scores = {}
    for model, thresholds in models:
        for start, end in spans:
            prob = (full_well_probability(model, image, device) if whole else
                    predict_window(model, image, start, end, device, 512, 32, 2))
            for name, threshold in thresholds:
                curves = decoder(prob >= int(threshold * 255), image[start:end])
                if whole:
                    prediction = metric._parse_curves(curves, metric.ParticipantVisibleError, 'prediction')
                    value = metric.score_well(truth, prediction, zones, details=True, chunk=WINDOW_ROWS)
                else:
                    zone = np.asarray(clip_zones(zones, [(start, end)]))
                    value = score_window(metric, truth, curves, zone, start)
                if value is not None:
                    scores.setdefault(name, []).append(value)
    return {name: np.mean(values, axis=0).tolist() for name, values in scores.items()}


def write_json(path, obj):
    with tempfile.TemporaryDirectory(dir=path.parent) as directory:
        temp = Path(directory) / path.name
        temp.write_text(json.dumps(obj, indent=2) + '\n')
        temp.replace(path)


def run_study(args, construct, reference, weights, metric):
    labels = pd.read_csv(args.data / 'train_curves_b12.csv', dtype={'id': str})
    decoder = with_parameters(reference, MIN_TRACK=175)
    whole = args.phase == 'audit'
    configs = {'control': ('base', 0.15)}
    if whole:
        development = json.loads((args.output / 'development.json').read_text())
        chosen = development['best_adapted']
        configs[chosen] = development['configs'][chosen]
        if configs[chosen][1] != configs['control'][1]:
            configs['base_p35'] = ('base', 0.35)
        selected = labels.set_index('id', drop=False).loc[audit_ids(labels, select_wells)]
    else:
        selected = select_wells(labels, 'development')
        for step in STEPS:
            for threshold in (0.15, 0.35):
                configs[f's{step}_p{int(threshold * 100)}'] = (str(step), threshold)
        # Matched threshold control makes changes in the detector distinguishable from calibration.
        configs['base_p35'] = ('base', 0.35)
    models = []
    hashes = {}
    for snapshot in sorted(set(value[0] for value in configs.values())):
        path = weights if snapshot == 'base' else args.output / f'step-{snapshot}.pt'
        hashes[snapshot] = hashlib.sha256(path.read_bytes()).hexdigest()
        model = construct().to(args.device).eval()
        model.load_state_dict(torch.load(path, map_location='cpu', weights_only=True))
        models.append((model, [(name, t) for name, (s, t) in configs.items() if s == snapshot]))
    if whole and any(development['sha256'].get(k) != v for k, v in hashes.items()):
        raise ValueError('Checkpoint changed after selection. Rerun development before the audit.')
    design = {'protocol_version': 1, 'metric_sha256': hashlib.sha256(Path(metric.__file__).read_bytes()).hexdigest(),
              'phase': args.phase, 'configs': configs, 'sha256': hashes, 'ids': list(selected.id),
              'decoder_min_track': 175, 'tile': 512, 'overlap': 32, 'device': args.device,
              'torch': str(torch.__version__), 'whole_wells': whole}
    signature = hashlib.sha256(json.dumps(design, sort_keys=True).encode()).hexdigest()[:16]
    cache = args.output / f'{args.phase}-{signature}'
    cache.mkdir(parents=True, exist_ok=True)
    per_well = {}
    for row in selected.itertuples(index=False):
        dest = cache / f'{row.id}.json'
        if dest.exists():
            result = json.loads(dest.read_text())
        else:
            result = score_models(row, args.data, models, decoder, metric, args.device, whole)
            if set(result) != set(configs):
                raise ValueError(f'Missing scores for {row.id}')
            write_json(dest, result)
        per_well[row.id] = result
        print(f'{args.phase} {len(per_well)}/{len(selected)} completed', flush=True)
    summary = {name: dict(zip(COLUMNS, np.mean([r[name] for r in per_well.values()], axis=0).tolist()))
               for name in configs}
    report = dict(design, summary=summary, per_well=per_well,
                  paired={k: paired_summary(per_well, 'control', k) for k in configs if k != 'control'})
    if not whole:
        report['best_adapted'] = max((k for k in configs if k.startswith('s')),
                                     key=lambda k: summary[k]['curve_pq'])
    write_json(args.output / f'{args.phase}.json', report)
    print(json.dumps(summary, indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', choices=['development', 'audit'])
    parser.add_argument('--data', type=Path, default=Path('data'))
    parser.add_argument('--refs', type=Path, default=Path('references'))
    parser.add_argument('--output', type=Path, default=Path('runs/multibatch'))
    parser.add_argument('--device', choices=['cuda', 'mps', 'cpu'], default='mps')
    args = parser.parse_args()
    construct, decoder = load_reference(args.refs / NOTEBOOK)
    run_study(args, construct, decoder, args.refs / 'unet.pt', load_metric(args.data / 'metric.py'))


if __name__ == '__main__':
    main()
