"""Local supervisor for this single private pod, checkpoint sync and one CLI submission."""
import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import os
import shlex
import subprocess as sp
import sys
import time
import traceback
import zipfile
from pathlib import Path

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[2]
LOCAL=HERE/'results'
RUNPOD=Path.home()/'.local/bin/runpodctl'
KAGGLE=Path.home()/'Library/Python/3.14/bin/kaggle'
CONTEST='rogii-2-wellbore-curve-tracing'
REMOTE='/tmp/curve4-results'
def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()
def save(path,obj):
    tmp=path.with_suffix('.writing')
    tmp.write_text(json.dumps(obj,indent=2,allow_nan=False));tmp.replace(path)
def run(args,**kwargs):
    return sp.run([str(a) for a in args],text=True,check=True,**kwargs)
def get_pod(pod):
    r=json.loads(run([RUNPOD,'pod','get',pod],capture_output=True).stdout)
    assert r['id']==pod and r['name']=='rogii-curve2former-4a1'
    return r
def compose_ssh(config):
    return ['ssh','-F',str(config),'-o','BatchMode=yes','rogii-phase3']
def sync(config,meta=False):
    args=['rsync','-rt','--partial','--exclude=*.partial','--exclude=exit.new','--exclude=test/','-e',shlex.join(compose_ssh(config)[:-1])]
    if meta:args+=['--exclude=*.pt','--exclude=*.zip','--exclude=calib/']
    run(args+['rogii-phase3:'+REMOTE+'/',str(LOCAL)+'/'])
def stop(pod):
    for attempt in range(6):
        try:
            before=get_pod(pod)
            if before.get('desiredStatus')!='EXITED':
                run([RUNPOD,'pod','stop',pod],stdout=sp.DEVNULL)
            after=get_pod(pod)
            if after.get('desiredStatus')=='EXITED':
                save(LOCAL/'shutdown.json',dict(id=pod,desiredStatus='EXITED',runtimeStatus=after.get('runtimeStatus'),checked_utc=now()));return
        except Exception:
            traceback.print_exc()
        time.sleep(10)
    raise RuntimeError('Runpod shutdown confirmation failed')
def stage_official_archive(config):
    # Only test copies, fetched directly from the organizer-backed private archive.
    cmd='PYTHONPATH=/workspace/rogii/scripts /opt/phase4a/bin/python -Bu /tmp/curve4-code/scaleup/stage_test.py /tmp/curve4-test'
    helper=Path('/Users/mz/Documents/Codex/2026-11-30/can/work/event-v3/scripts/send_archive_capability.py')
    import tempfile
    with tempfile.TemporaryDirectory(prefix='curve4-download-') as tmp:
        cred=Path(tmp)/'archive.json'
        run(['/opt/homebrew/opt/python@3.14/bin/python3.14',helper,'--ssh-config',config,'--capability-file',cred])
        with cred.open() as stream:
            run(compose_ssh(config)+[cmd],stdin=stream)
def stage(config):
    try:
        stage_official_archive(config)
        return
    except sp.CalledProcessError:
        traceback.print_exc()
        print('Archive transfer failed. Continuing from the two complete local official test directories.',flush=True)
    sample=PROJECT/'data/sample_submission.csv'
    with sample.open() as stream:wells=[r['id'] for r in csv.DictReader(stream)]
    folders=[PROJECT/'data/test_images_01',PROJECT/'data/test_images_02']
    groups=[[p for p in folder.glob('[!.]*.tif')] for folder in folders]
    files=[p for group in groups for p in group]
    assert len(files)==len(wells)==len(set(wells))==1000 and {p.stem for p in files}==set(wells)
    args=['rsync','-rt','--partial','--exclude=._*','-e',shlex.join(compose_ssh(config)[:-1])]
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        for i,folder in enumerate(folders):
            manifest=tmp/f'part{i}.txt';manifest.write_text('\n'.join(p.name for p in groups[i])+'\n')
            run(args+['--files-from='+str(manifest),str(folder)+'/', 'rogii-phase3:/tmp/curve4-test/'])
        run(args+[str(sample),'rogii-phase3:/tmp/curve4-test/'])
        # Verify content lengths and sample ID coverage independently before unlocking inference.
        sizes={p.name:p.stat().st_size for p in files}
        digest=hashlib.sha256(sample.read_bytes()).hexdigest()
        check="import hashlib,json,sys;from pathlib import Path; d=Path('/tmp/curve4-test'); s=json.load(sys.stdin); assert all((d/n).stat().st_size==v for n,v in s.items()); assert len(s)==1000 and hashlib.sha256((d/'sample_submission.csv').read_bytes()).hexdigest()=="+repr(digest)+"; (d/'ready.json').write_text(json.dumps(dict(wells=len(s),bytes=sum(s.values()),source='local official scans')))"
        run(compose_ssh(config)+['python -c '+shlex.quote(check)],input=json.dumps(sizes))

def official_history():
    cmd=[KAGGLE,'competitions','submissions',CONTEST,'--csv','--page-size','100']
    output=run(cmd,capture_output=True).stdout.splitlines(keepends=True)
    first=next((i for i,line in enumerate(output) if line.startswith('ref,fileName,date,description,status,')),None)
    assert first is not None,'Unexpected Kaggle history CSV header'
    return list(csv.DictReader(io.StringIO(''.join(output[first:]))))

def validated_upload():
    info=json.loads((LOCAL/'archive.json').read_text());select=json.loads((LOCAL/'selected.json').read_text());cal=json.loads((LOCAL/'calibration.json').read_text())
    assert json.loads((LOCAL/'kill-gate.json').read_text())['passed'] and select['sha256']==info['weights']
    assert len(cal['oof'])==60 and json.loads((LOCAL/'runtime-parity.json').read_text())['max_error']<=1e-8
    src=LOCAL/'submission.csv.zip'
    with src.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    assert info['archive_sha256']==digest and info['rows']==1000
    with (PROJECT/'data/sample_submission.csv').open() as f:expected=[r['id'] for r in csv.DictReader(f)]
    csv.field_size_limit(sys.maxsize)
    with zipfile.ZipFile(src) as archive:
        assert archive.namelist()==['submission.csv']
        with archive.open('submission.csv') as stream,io.TextIOWrapper(stream,encoding='utf-8',newline='') as lines:
            table=csv.DictReader(lines);assert table.fieldnames==['id','curves']
            ids=[];nonempty=0
            for row in table:
                ids.append(row['id']);nonempty+=row['curves']!='[]'
            assert ids==expected and nonempty==info['nonempty'] and nonempty>0
    desc=f"Standalone Curve2Former 1200 wells EMA step {select['step']} | {digest[:12]}"
    history=official_history()
    hits=[r for r in history if r['description']==desc];assert len(hits)<=1
    if hits:
        save(LOCAL/'submission-registered.json',dict(checked_utc=now(),entry=hits[0]));return
    receipt=LOCAL/'submission-attempt.json'
    with receipt.open('x') as f:
        json.dump(dict(utc=now(),description=desc,archive_sha256=digest,rows=1000,prior_entries=len(history)),f)
    run([KAGGLE,'competitions','submit',CONTEST,'-f',src,'-m',desc,'-q'])
    save(LOCAL/'cli-success.json',dict(utc=now(),description=desc))
    # A single registration read establishes the entry ID. Pending scores are polled hourly.
    while True:
        hits=[r for r in official_history() if r['description']==desc]
        assert len(hits)<=1
        if hits:
            save(LOCAL/'submission-registered.json',dict(checked_utc=now(),entry=hits[0]))
            print('Kaggle entry',hits[0]['ref'],hits[0]['status'],hits[0]['publicScore'],flush=True)
            if hits[0]['publicScore'] or hits[0]['status'].upper().split('.')[-1] in ('COMPLETE','ERROR','CANCELLED'):break
        time.sleep(3600)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('pod');parser.add_argument('ssh_config',type=Path)
    p=parser.parse_args();LOCAL.mkdir(exist_ok=True)
    test=None;last_sync=0;failures=0;terminal=False
    try:
        assert get_pod(p.pod)['desiredStatus']=='RUNNING'
        while not terminal:
            try:
                sync(p.ssh_config,meta=True);failures=0
            except sp.CalledProcessError:
                failures+=1
                if failures>=5:raise
                time.sleep(15);continue
            terminal=(LOCAL/'exit-code').exists()
            gate=LOCAL/'kill-gate.json'
            if not terminal and gate.exists() and json.loads(gate.read_text())['passed'] and test is None:
                log=(HERE/'test-staging.log').open('a')
                test=sp.Popen([sys.executable,str(HERE/'supervise.py'),'--stage',str(p.ssh_config)],stdout=log,stderr=sp.STDOUT)
            if test is not None and test.poll() not in (None,0):
                raise RuntimeError('Official test staging failed. Inspect test-staging.log')
            if terminal or time.time()-last_sync>=900:
                sync(p.ssh_config);last_sync=time.time()
            if not terminal:time.sleep(45)
        assert (LOCAL/'exit-code').read_text().strip()=='0', 'Remote training, validation or inference failed. See run.log'
        assert (LOCAL/'archive.json').exists()
    finally:
        if test is not None and test.poll() is None:test.terminate()
        try:sync(p.ssh_config)
        finally:stop(p.pod)
    validated_upload()
if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--stage':stage(Path(sys.argv[2]))
    else:main()
