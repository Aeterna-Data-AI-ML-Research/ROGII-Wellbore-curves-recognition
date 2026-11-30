"""List or fetch the exact local competition inputs for the recorded experiments."""

import argparse
import shutil
import tempfile
import zipfile
from pathlib import Path

import pandas as pd

from research.decoder_audit import decoder_audit_ids
from research.experiment import select_wells
from research.finetune import audit_ids, training_ids

BASE = ('train_manifest.csv', 'train_curves_b12.csv', 'metric.py')
COMPETITION = 'rogii-2-wellbore-curve-tracing'


def study_files(data):
    manifest = pd.read_csv(data / BASE[0], dtype={'id': str})
    labels = pd.read_csv(data / BASE[1], usecols=['id'], dtype={'id': str})
    paths = list(BASE)
    for part, ids in training_ids(manifest).items():
        paths.append(f'train_curves_{part}.csv')
        for well in ids:
            paths.extend([f'train_images_{part}/{well}.tif', f'train_masks_{part}/{well}.png'])
    old = [select_wells(labels, s).id.tolist() for s in ('development', 'holdout', 'confirmation')]
    wells = old[0] + old[1] + old[2] + audit_ids(labels, select_wells) + decoder_audit_ids(labels)
    paths.extend(f'train_images_b12/{well}.tif' for well in wells)
    paths.extend(f'train_masks_b12/{well}.png' for well in old[0])
    return paths


def fetch_one(api, relative, data):
    dest = data / relative
    if dest.is_file() and dest.stat().st_size:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    # The CLI/API can return an individual CSV zipped. Install only the expected
    # member, on the same filesystem, after the download and decompression finish.
    with tempfile.TemporaryDirectory(dir=dest.parent) as directory:
        temp = Path(directory)
        api.competition_download_file(COMPETITION, relative, str(temp), quiet=True)
        source, = [f for f in temp.iterdir() if not f.name.startswith('._')]
        if zipfile.is_zipfile(source):
            with zipfile.ZipFile(source) as archive:
                member, = [n for n in archive.namelist() if Path(n).name == dest.name]
                output = temp / 'extracted'
                with archive.open(member) as src, output.open('wb') as out:
                    shutil.copyfileobj(src, out)
            source = output
        source.replace(dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=Path('data'))
    parser.add_argument('--download', action='store_true', help='Fetch missing inputs using your local Kaggle account')
    args = parser.parse_args()
    if args.download:
        from kaggle import api
        for name in BASE:
            fetch_one(api, name, args.data)
    elif not all((args.data / name).is_file() for name in BASE[:2]):
        parser.error('The manifest and batch-12 labels are needed to list IDs. Use --download to fetch them.')
    for name in study_files(args.data):
        if args.download:
            fetch_one(api, name, args.data)
        else:
            print(name)


if __name__ == '__main__':
    main()
