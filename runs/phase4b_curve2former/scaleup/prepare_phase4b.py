"""Stage 2 shard builder for Phase 4B — verified wells minus internal_dev_32 / sealed."""
from __future__ import annotations
import hashlib, json, os, sys, zipfile, io
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT4B = HERE.parent
PROJECT = Path(os.environ.get('ROGII_PROJECT', '/Volumes/pics/kaggle/oil'))
sys.path.insert(0, str(ROOT4B))
from pilot_data import verify, targets, metric_module

Image.MAX_IMAGE_PIXELS = None


def main():
    train, batch = verify([
        PROJECT / 'runs/event-v3/shards/splits.json',
        PROJECT / 'runs/phase1b/linker_partition.json',
        PROJECT / 'runs/phase1c/checkpoints/convnext_v2_ema.pt',
        PROJECT / 'runs/phase1c/convnext_v2_config.json',
    ])
    man = json.loads((ROOT4B / 'internal_dev_32.json').read_text())
    inv = json.loads((ROOT4B / 'inventory_missing_scans.json').read_text())
    part = json.loads((PROJECT / 'runs/phase1b/linker_partition.json').read_text())
    sealed = set(part['calib_60']) | set(part['tier1_80']) | set(part['phase2_linker_fit']) | set(part['untouched_reserve_117']) | set(json.loads((PROJECT / 'runs/event-v3/shards/splits.json').read_text())['lockbox_b12'])
    dev = set(man['groups']['dev_crowded'] + man['groups']['dev_general'])
    pilot = set(man['pilot'])
    # Verified-only scale unless inventory says otherwise
    verified = []
    for w in train:
        if w in sealed | dev | pilot:
            continue
        p = PROJECT / 'data' / f'train_images_{batch[w]}' / f'{w}.tif'
        if p.is_file():
            verified.append(w)
    assert set(verified).isdisjoint(dev | sealed | pilot)
    print('shard wells', len(verified), 'dev', len(dev), 'missing_note', inv.get('missing'), flush=True)
    # Storage go/no-go receipt
    receipt = dict(
        stage='stage2_plan',
        verified_train_wells=len(verified),
        internal_dev=len(dev),
        scale='verified-only',
        leave_free_gb=15,
        note='Full pack runs on Runpod after Stage1 pass; this writes manifest only if PHASE4B_BUILD_SHARDS=1',
    )
    (HERE / 'stage2_manifest.json').write_text(json.dumps(dict(wells=verified, batch={w: batch[w] for w in verified}, **receipt), indent=2))
    print(json.dumps(receipt, indent=2))
    if os.environ.get('PHASE4B_BUILD_SHARDS') != '1':
        return
    raise SystemExit('Shard binary pack not enabled in this stub; set full packer on pod after Stage1')


if __name__ == '__main__':
    main()
