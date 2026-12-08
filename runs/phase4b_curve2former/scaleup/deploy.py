"""Stage the frozen split and start one detached Curve2Former run on the named pod."""
import concurrent.futures
import json
import shlex
import subprocess as sp
import sys
import time
from pathlib import Path
from supervise import HERE, LOCAL, PROJECT, compose_ssh, get_pod, now, run, save, stop

PARENT=HERE.parent
CONFIG=HERE/'ssh_config'
CACHE='/workspace/rogii/curve4a1-shards'
def remote(command):
    return run(compose_ssh(CONFIG)+[command])
def transfer(files,dest):
    run(['rsync','-rt','--partial','--exclude=._*','--exclude=*.partial','-e',shlex.join(compose_ssh(CONFIG)[:-1]),*files,'rogii-phase3:'+dest])
def apt_python():
    remote('python -m venv --system-site-packages /opt/phase4a && /opt/phase4a/bin/pip install -q --only-binary=:all: numpy==2.2.6 scipy==1.15.3 pandas==2.2.3 opencv-python-headless==4.11.0.86 timm==1.0.19 huggingface_hub==0.34.6 scikit-learn==1.6.1')
def deploy(pod,host,port):
    LOCAL.mkdir(exist_ok=True)
    state=get_pod(pod);assert state['desiredStatus']=='RUNNING'
    assert all(c.isalnum() or c in '.-' for c in host) and 0<int(port)<65536
    original=Path('/Users/mz/Documents/Codex/2026-11-30/can/work/phase3/ssh_config_resume')
    lines=original.read_text().splitlines()
    CONFIG.write_text('\n'.join(' HostName '+host if x.strip().startswith('HostName ') else ' Port '+str(port) if x.strip().startswith('Port ') else x for x in lines)+'\n')
    for n in range(40):
        try:remote('true');break
        except sp.CalledProcessError:
            if n==39:raise
            time.sleep(5)
    remote('mkdir -p /tmp/curve4-code/scaleup /tmp/curve4-test /tmp/curve4-results')
    # Query inventory by actual file accounting. df alone describes the shared backend.
    remote('nohup du -sb /workspace > /tmp/curve4-results/volume-before.tsv 2> /tmp/curve4-volume-error < /dev/null & echo $! > /tmp/curve4-volume-meter.pid')
    with concurrent.futures.ThreadPoolExecutor(1) as workers:
        dependencies=workers.submit(apt_python)
        transfer([PARENT/n for n in ('model.py','backbone.py','objective.py','decode.py','pilot_data.py')],'/tmp/curve4-code/')
        transfer([HERE/n for n in ('runtime.py','train.py','inference.py','stage_test.py','remote_run.sh')],'/tmp/curve4-code/scaleup/')
        # Overlap the first clean shard transfer with the last local encodes.
        query='while kill -0 "$(cat /tmp/curve4-volume-meter.pid)" 2>/dev/null && test ! -s /tmp/curve4-results/volume-before.tsv; do sleep 5; done; cat /tmp/curve4-results/volume-before.tsv'
        measured=int(run(compose_ssh(CONFIG)+[query],capture_output=True).stdout.split()[0])
        if 90_000_000_000-measured>=20_000_000_000:
            remote('mkdir -p '+CACHE+'/train '+CACHE+'/dev')
            for folder in ('train','dev'):
                transfer([str(HERE/folder)+'/'],CACHE+'/'+folder+'/')
        while not (HERE/'shards-complete.json').exists():
            time.sleep(15)
        config=json.loads((HERE/'split.json').read_text())
        wells={w for group in config['groups'].values() for w in group}
        paths=[p for folder in ('train','dev') for p in (HERE/folder).glob('[!.]*.zip')]
        assert len(paths)==len(wells)==1232 and {p.stem for p in paths}==wells
        size=sum(p.stat().st_size for p in paths)
        command='while kill -0 "$(cat /tmp/curve4-volume-meter.pid)" 2>/dev/null && test ! -s /tmp/curve4-results/volume-before.tsv; do sleep 5; done; cat /tmp/curve4-results/volume-before.tsv'
        raw=run(compose_ssh(CONFIG)+[command],capture_output=True).stdout.strip()
        used=int(raw.split()[0])
        assert 90_000_000_000-used-size>=15_000_000_000,('Network volume free-space threshold',used,size)
        save(LOCAL/'volume-check.json',dict(volume='frdqygv5fj',nominal_bytes=90000000000,used_apparent=used,shard_bytes=size,free_after_estimate=90000000000-used-size,utc=now()))
        remote('mkdir -p '+CACHE+'/train '+CACHE+'/dev')
        transfer([str(HERE/'train')+'/',],CACHE+'/train/')
        transfer([str(HERE/'dev')+'/',],CACHE+'/dev/')
        transfer([HERE/'split.json',HERE/'shards-complete.json'],CACHE+'/')
        dependencies.result()
    probe="""cd /tmp/curve4-code/scaleup && PYTHONPATH=/workspace/rogii/track-ab:/workspace/rogii/phase1c:/workspace/rogii/phase1b:/workspace/rogii/scripts CURVE4_CACHE=/workspace/rogii/curve4a1-shards /opt/phase4a/bin/python -B -c 'import hashlib,json,torch; from train import load_item; from runtime import CACHE,setup,metric_module,ROOT; from oracle_metrics import summarize; train,b=setup(); s=json.loads((CACHE/"split.json").read_text()); h=json.loads((CACHE/"shards-complete.json").read_text()); assert hashlib.sha256((CACHE/"split.json").read_bytes()).hexdigest()==h["manifest_sha256"]; assert sum(len(list((CACHE/k).glob("*.zip"))) for k in ("train","dev"))==1232; p=load_item((s["groups"]["hard"][0],0,1)); assert p[2].any(); assert metric_module(ROOT/"metric.py")._NATIVE is not None and torch.cuda.is_available(); print(torch.cuda.get_device_name(),p[0].shape,p[1].shape)'"""
    remote(probe)
    remote('nohup bash /tmp/curve4-code/scaleup/remote_run.sh > /tmp/curve4-results/run.log 2>&1 < /dev/null &')
    save(HERE/'launched.json',dict(pod=pod,utc=now(),training=True))
if __name__=='__main__':
    pod,host,port=sys.argv[1:]
    try:deploy(pod,host,port)
    except BaseException:
        stop(pod)
        raise
    run([sys.executable,HERE/'supervise.py',pod,CONFIG])
