"""Fetch only the 1,000 official test images via a private archive capability."""
import csv
import io
import json
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from zipfile import ZipFile

from remote_archive_tiles import RangeReader, extract

def main():
    directory=Path(sys.argv[1]);directory.mkdir(parents=True,exist_ok=True)
    capability=json.load(sys.stdin)
    def open_archive():
        return ZipFile(RangeReader(capability['url'],capability['size']))
    with open_archive() as archive:
        sample=archive.read('sample_submission.csv')
        wells=[r['id'] for r in csv.DictReader(io.StringIO(sample.decode()))]
        members={Path(a.filename).stem:(a.filename,a.file_size) for a in archive.infolist() if a.filename.startswith(('test_images_01/','test_images_02/')) and a.filename.endswith('.tif')}
    assert len(wells)==len(set(wells))==len(members)==1000 and set(wells)==set(members)
    (directory/'sample_submission.csv').write_bytes(sample)
    local=threading.local()
    def copy(w):
        name,size=members[w]
        dest=directory/(w+'.tif')
        if not dest.exists():
            if not hasattr(local,'archive'):
                local.archive=open_archive()
            extract(local.archive,name,dest)
        assert dest.stat().st_size==size,w
    with ThreadPoolExecutor(4) as executor:
        for count,_ in enumerate(executor.map(copy,wells),1):
            if count%50==0:print('Staged official test scans',count,flush=True)
    (directory/'ready.json').write_text(json.dumps({'wells':1000,'bytes':sum(s for _,s in members.values())}))
if __name__=='__main__':main()
