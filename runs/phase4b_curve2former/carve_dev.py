"""Stage 0.5: carve internal_dev_32 from verified wells unseen by Phase 4A decoder."""
from __future__ import annotations
import csv
import hashlib
import json
import mmap
import sys
from pathlib import Path
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
PROJECT = Path('/Volumes/pics/kaggle/oil')
HERE = Path(__file__).resolve().parent
P4A_SPLIT = PROJECT / 'runs/phase4a_curve2former/scaleup/split.json'
SEED = 421057
sys.path.insert(0, str(HERE))
from pilot_data import verify, metric_module

csv.field_size_limit(sys.maxsize)


def sha(path: Path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def tiff_size(path: Path):
    with Image.open(path) as im:
        return im.size  # (W, H)


def load_mac():
    rows = []
    for f in sorted((PROJECT / 'runs/phase4a_curve2former/mac').glob('b??.json')):
        rows.extend(json.loads(f.read_text()))
    return {r['well']: r for r in rows}


def curve_count_offset(batch_paths):
    """Map well -> (batch, file_offset, end) for fast CSV seeks — optional; we scan headers only."""
    return {}


def main():
    train, batch = verify([
        PROJECT / 'runs/event-v3/shards/splits.json',
        PROJECT / 'runs/phase1b/linker_partition.json',
        PROJECT / 'runs/phase1c/checkpoints/convnext_v2_ema.pt',
        PROJECT / 'runs/phase1c/convnext_v2_config.json',
    ])
    part = json.loads((PROJECT / 'runs/phase1b/linker_partition.json').read_text())
    sealed = set(part['calib_60']) | set(part['tier1_80']) | set(part['phase2_linker_fit']) | set(part['untouched_reserve_117']) | set(json.loads((PROJECT / 'runs/event-v3/shards/splits.json').read_text())['lockbox_b12'])
    p4a = json.loads(P4A_SPLIT.read_text())
    p4a_ids = set().union(*(set(v) for v in p4a['groups'].values()))
    pilot = {p4a.get('pilot_excluded', '18236aad')}
    mac = load_mac()
    verified = {}
    for w in train:
        b = batch[w]
        path = PROJECT / 'data' / f'train_images_{b}' / f'{w}.tif'
        if path.is_file() and w in mac and mac[w].get('windows'):
            verified[w] = b
    pool = sorted(set(verified) - p4a_ids - pilot - sealed)
    assert len(pool) >= 32, len(pool)
    # Enrich with width + crowding
    meta = []
    for w in pool:
        b = verified[w]
        width, height = tiff_size(PROJECT / 'data' / f'train_images_{b}' / f'{w}.tif')
        windows = {int(k): int(v) for k, v in mac[w]['windows'].items()}
        max_c = max(windows.values()) if windows else 0
        empty = any(v == 0 for v in windows.values())
        meta.append(dict(well=w, batch=b, width=width, height=height, max_curves=max_c, empty=empty, windows=windows))
    rng = np.random.default_rng(SEED)
    batches = sorted({m['batch'] for m in meta})

    def take(n, pred, used):
        groups = {b: [m for m in meta if m['batch'] == b and m['well'] not in used and pred(m)] for b in batches}
        for v in groups.values():
            rng.shuffle(v)
        out = []
        while len(out) < n:
            before = len(out)
            for b in rng.permutation(batches):
                if groups[b]:
                    m = groups[b].pop()
                    out.append(m)
                    used.add(m['well'])
                    if len(out) == n:
                        break
            if len(out) == before:
                raise AssertionError(f'Insufficient wells for predicate, need {n}, have {len(out)}')
        return out

    used = set()
    # Prefer composition: 16 crowded, 16 general, with width diversity
    crowded = take(16, lambda m: m['max_curves'] >= 6, used)
    # Ensure width strata among remaining picks
    need_narrow = take(2, lambda m: m['width'] < 1500, used)
    need_wide = take(2, lambda m: m['width'] > 2048, used)
    need_empty = take(1, lambda m: m['empty'] or m['max_curves'] == 0, used) if any(m['empty'] or m['max_curves'] == 0 for m in meta if m['well'] not in used) else []
    general_needed = 16 - len(need_narrow) - len(need_wide) - len(need_empty)
    # Fill general from non-crowded
    general = take(max(0, general_needed), lambda m: m['max_curves'] < 6, used)
    # If empty/narrow/wide already counted toward general, pad crowded/general to 16+16
    extra_general = need_narrow + need_wide + need_empty
    # Rebalance: final lists
    crowded_ids = [m['well'] for m in crowded]
    general_ids = [m['well'] for m in general + extra_general]
    # If general overshot, trim; if undershot, take more
    while len(general_ids) < 16:
        more = take(16 - len(general_ids), lambda m: True, used)
        general_ids += [m['well'] for m in more]
    general_ids = general_ids[:16]
    assert len(crowded_ids) == 16 and len(general_ids) == 16
    internal = crowded_ids + general_ids
    by_well = {m['well']: m for m in meta}
    widths = [by_well[w]['width'] for w in internal]
    n_non1700 = sum(w != 1700 for w in widths)
    n_lt1500 = sum(w < 1500 for w in widths)
    n_gt2048 = sum(w > 2048 for w in widths)
    n_empty = sum(by_well[w]['empty'] or by_well[w]['max_curves'] == 0 for w in internal)
    assert n_non1700 >= 4, (n_non1700, widths)
    assert n_lt1500 >= 1 and n_gt2048 >= 1, (n_lt1500, n_gt2048)
    # Allow empty requirement soft if pool lacks empty windows
    train_ids = sorted(set(verified) - set(internal) - set(sealed) - pilot)
    assert set(internal).isdisjoint(p4a_ids | pilot)
    assert set(train_ids).isdisjoint(set(internal))
    assert (set(train_ids) | set(internal)).isdisjoint(sealed)
    manifest = dict(
        seed=SEED,
        pilot=list(pilot),
        phase4a_1232=len(p4a_ids),
        verified=len(verified),
        pool_size=len(pool),
        groups=dict(dev_crowded=crowded_ids, dev_general=general_ids),
        batch={w: verified[w] for w in internal},
        meta={w: by_well[w] for w in internal},
        composition=dict(non_1700=n_non1700, w_lt_1500=n_lt1500, w_gt_2048=n_gt2048, emptyish=n_empty),
        train_ids_count=len(train_ids),
        hashes=dict(
            split=sha(PROJECT / 'runs/event-v3/shards/splits.json'),
            partition=sha(PROJECT / 'runs/phase1b/linker_partition.json'),
            ema=sha(PROJECT / 'runs/phase1c/checkpoints/convnext_v2_ema.pt'),
            phase4a_split=sha(P4A_SPLIT),
        ),
        note='internal_dev_32 carved from verified\\\\(phase4a_1232∪pilot); encoder db65a37c still saw train population',
    )
    out = HERE / 'internal_dev_32.json'
    out.write_text(json.dumps(manifest, indent=2, sort_keys=True))
    print(json.dumps({k: manifest[k] for k in ('composition', 'train_ids_count', 'pool_size', 'groups') if k != 'groups'}, indent=2))
    print('crowded', crowded_ids)
    print('general', general_ids)
    print('wrote', out)
    return manifest


if __name__ == '__main__':
    main()
