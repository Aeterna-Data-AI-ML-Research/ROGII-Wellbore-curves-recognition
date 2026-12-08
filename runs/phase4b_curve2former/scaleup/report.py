"""Summarize the frozen run, including early stops and held-out evaluation."""
import hashlib
import json
from pathlib import Path
from statistics import mean
from PIL import Image
from supervise import HERE,LOCAL,PROJECT

def read(path):
    return json.loads(path.read_text())
def rows_for(thresholds,record):
    return next(x for x in record['results'] if [x['cls'],x['vis']]==list(thresholds))
def main():
    manifest=read(HERE/'split.json');lines=['# Standalone Curve2Former on 1,200 wells','']
    progress=LOCAL/'progress.json'
    if progress.exists():
        r=read(progress)
        if (LOCAL/'selected.json').exists():
            selection=read(LOCAL/'selected.json')
            lines += [f'Training completed all {manifest["steps"]:,} optimizer steps. The development-selected checkpoint was **step {selection["step"]:,}**, SHA-256 `{selection["sha256"]}`.','']
        elif not (LOCAL/'exit-code').exists():
            lines += [f'**Training in progress.** Latest optimizer step {r["step"]:,} of {manifest["steps"]:,}. Training loss {r["loss"]:.5f}. The scoring slot is reserved for the validated checkpoint.','']
    seed=manifest['seed']
    lines += [f'The fixed sample contains 600 wells from the crowded pool and 600 from the general pool, drawn across all eleven training batches. Twelve native-resolution windows per well give 14,400 lossless training windows. The sampling seed was {seed}. The pilot well was excluded. The sampling frame contained {manifest["available"]:,} locally available annotated scans from the original 5,018 training wells.','',
        'The 32 development wells comprise 16 crowded and 16 general wells. These wells were held out from Curve2Former updates. They belonged to the historical training split for the warm-started ConvNeXt encoder. The 60 calibration wells were outside that historical training split.','',
        '## Development checkpoints','',
        '| Optimizer step | All 32 Curve-PQ | Crowded 16 Curve-PQ | General 16 Curve-PQ | Empty predictions |',
        '|---:|---:|---:|---:|---:|']
    dev=sorted(LOCAL.glob('dev-[0-9]*.json'))
    for p in dev:
        r=read(p);general=mean(w['metrics'][0] for w in r['wells'][16:])
        lines.append(f'| {r["step"]:,} | {r["curve_pq"]:.5f} | {r["crowded"]:.5f} | {general:.5f} | {r["empty"]} |')
    gate=LOCAL/'kill-gate.json'
    if gate.exists():
        g=read(gate)
        lines+=['',f'The 2,000-step gate **{"passed" if g["passed"] else "failed"}**. Crowded development Curve-PQ was {g["crowded"]:.5f} against a minimum of 0.35000. Mean loss over the first 100 steps was {g["initial_loss"]:.5f} and over the latest 100 was {g["recent_loss"]:.5f}.']
    paired=LOCAL/'paired-dev-1000-2000.json'
    if paired.exists():
        v=read(paired)
        lines+=['',f'Step 2,000 improved {v["better"]} of the 32 wells over step 1,000 and declined on {v["worse"]}. The paired mean gain was {v["mean"]:+.5f}. Its 95% batch-stratified well-bootstrap interval was [{v["ci95"][0]:+.5f}, {v["ci95"][1]:+.5f}].']
    calfile=LOCAL/'calibration.json'
    if calfile.exists():
        cal=read(calfile);selected=read(LOCAL/'selected.json')
        records={p.stem:read(p) for p in (LOCAL/'calib').glob('[!.]*.json')}
        assert set(records)==set(cal['folds'])==set(cal['oof']) and len(records)==60
        held={w:rows_for(cal['outer_thresholds'][str(cal['folds'][w])],r) for w,r in records.items()}
        controls={w:read(PROJECT/'runs/track-b/wells'/(w+'.json'))['v2'][0] for w in held}
        ranking=sorted(controls,key=controls.get);bottom=ranking[:10];top=ranking[10:]
        big=set('a9cb5ac1 1c958db5 e3638132 3cb9e4b0 2559e1f3'.split())
        assert big<=set(bottom)
        lines+=['','## Calibration and held-out thresholds','',f'The development-selected EMA checkpoint was step {selected["step"]:,}, SHA-256 `{selected["sha256"]}`. On the 60 calibration wells it scored **{cal["default_pq"]:.5f}** at 0.50/0.50 and **{cal["oof_pq"]:.5f}** with five-fold out-of-fold threshold selection. The comparison models scored 0.76509 for ConvNeXt v2 and 0.76262 for HRNet-W32 with their historical OOF procedures. The ConvNeXt per-well replay below uses its pooled section-validity model.','',
        '| Cohort | Wells | Candidate OOF | ConvNeXt replay | Delta | Matched/window | Missed/window | Extra/window | Miss loss | Extra loss | Geometry loss | Crossings retained | Gaps retained | Empty | Cap hits |',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
        for name,ids in [('All 60',ranking),('Bottom 10',bottom),('Small bottom 5',[w for w in bottom if w not in big]),('Crowded bottom 5',list(sorted(big))),('Top 50',top)]:
            rs=[held[w] for w in ids];stats=[r['stats'] for r in rs]
            metrics=list(map(mean,zip(*(s['metrics'] for s in stats))))
            losses=list(map(mean,zip(*(s['decomposition'] for s in stats))))
            assert abs(metrics[0]+sum(losses)-1)<1e-7
            c=sum(s['crossing']['retained'] for s in stats);ct=sum(sum(s['crossing'][k] for k in ('retained','inconsistent','unresolved')) for s in stats)
            g=sum(s['gap'][0] for s in stats);gt=sum(sum(s['gap']) for s in stats)
            ctrl=mean(controls[w] for w in ids)
            nums=[metrics[0],ctrl,metrics[0]-ctrl,*metrics[1:],*losses]
            lines.append('| '+' | '.join([name,str(len(ids)),*(f'{n:.5f}' for n in nums),f'{c}/{ct}',f'{g}/{gt}',str(sum(r['empty'] for r in rs)),str(sum(r['cap'] for r in rs))])+' |')
        import numpy as np
        rng=np.random.default_rng(421059)
        strata={}
        for w in ranking:strata.setdefault(records[w]['batch'],[]).append(cal['oof'][w]-controls[w])
        draws=sum(rng.choice(v,size=(10000,len(v)),replace=True).sum(axis=1) for v in strata.values())/len(ranking)
        lo,hi=np.quantile(draws,[.025,.975])
        lines+=['',f'The paired all-60 difference against the pooled ConvNeXt replay was {mean(cal["oof"][w]-controls[w] for w in ranking):+.5f}, with a batch-stratified 95% well-bootstrap interval of [{lo:+.5f}, {hi:+.5f}] across 10,000 resamples. The two pipelines used different historical section-filter and threshold fitting procedures.']
        lines+=['','| Bottom-10 well | Candidate OOF | ConvNeXt replay | Perfect-ink frozen decoder |','|---|---:|---:|---:|']
        for w in bottom:
            ceiling=read(PROJECT/'runs/phase4-gm/cuda'/(w+'.json'))['results']['perfect_post']['metrics'][0]
            lines.append(f'| `{w}` | {cal["oof"][w]:.5f} | {controls[w]:.5f} | {ceiling:.5f} |')
        large_oracles={w:read(PROJECT/'runs/phase4-gm/cuda'/(w+'.json'))['results']['perfect_post']['metrics'][0] for w in big}
        n_win=sum(cal['oof'][w]>max(controls[w],large_oracles[w]) for w in big)
        lines+=['',f'Curve2Former exceeded both the ConvNeXt replay and the frozen decoder supplied with perfect binary foreground on {n_win} of the five large crowded wells. Its mean was {mean(cal["oof"][w] for w in big):.5f} on these wells, against {mean(controls[w] for w in big):.5f} and {mean(large_oracles.values()):.5f} respectively. These five wells were identified by an earlier control failure analysis. On the 50 higher-ranked control wells the standalone candidate lost ground.']
        density=LOCAL/'density-diagnostic.json'
        if density.exists():
            by_density=read(density)
            lines+=['','### Does the result extend to other crowded wells?','','This retrospective grouping uses the labeled mean number of true curves per scored window, calculated as matched plus missed and checked against both scorers. It cannot select a model for an unlabeled test well.','', '| Group | Wells | Wins | Curve2Former OOF | ConvNeXt replay | Curve2Former extras/window | ConvNeXt extras/window |','|---|---:|---:|---:|---:|---:|---:|']
            for key,label in [('below_6','Below six truths/window'),('at_least_6','At least six truths/window'),('at_least_6_excluding_five','At least six, excluding the five preselected crowded wells')]:
                v=by_density[key]
                lines.append(f'| {label} | {v["wells"]} | {v["wins"]} | {v["candidate"]:.5f} | {v["control_replay"]:.5f} | {v["extra_per_window"]:.3f} | {v["control_extra"]:.3f} |')
        overlaydir=LOCAL/'overlays';overlaydir.mkdir(exist_ok=True)
        lines+=['','## Five fixed replay windows','']
        for w in '63fae5bf d0ea76a6 d4712206 c3fd7c55 a9cb5ac1'.split():
            ct,vt=cal['outer_thresholds'][str(cal['folds'][w])]
            base=PROJECT/'runs/phase4-gm/cuda'/(w+'.png');panel=LOCAL/'replay-panels'/f'{w}-{ct:.2f}-{vt:.2f}.png'
            with Image.open(base) as old,Image.open(panel) as new:
                assert old.width==3040 and new.width==760 and old.height==new.height
                out=old.convert('RGB');out.paste(new,(2280,0));out.save(overlaydir/(w+'.png'))
            lines.append(f'- [{w} raw, ground truth, ConvNeXt v2 and held-out Curve2Former](../runs/phase4a_curve2former/scaleup/results/overlays/{w}.png)')
        parity=read(LOCAL/'runtime-parity.json')
        lines+=['',f'The deployed classification and visibility thresholds were {cal["deployment_thresholds"]}. The largest discrepancy across the four official metric components on three repeat CUDA replays was {parity["max_error"]:.2g}.']
    archive=LOCAL/'archive.json'
    if archive.exists():
        r=read(archive);lines+=['','## Kaggle submission','',f'The single-file archive contains {r["rows"]:,} rows in sample-submission order, including {r["nonempty"]:,} nonempty wells. Archive SHA-256 was `{r["archive_sha256"]}`.']
        registered=LOCAL/'submission-registered.json'
        if registered.exists():
            entry=read(registered)['entry']
            lines+=['',f'Kaggle entry {entry.get("ref",entry.get("id",""))} returned {entry.get("status","")}. Public score {entry.get("publicScore") or "pending"}. Previous project best was 0.7771.']
    if (LOCAL/'shutdown.json').exists():
        shutdown=read(LOCAL/'shutdown.json');lines+=['','## Compute','',f'Runpod API read-back confirmed pod `{shutdown["id"]}` reached **{shutdown["desiredStatus"]}** at {shutdown.get("checked_utc",shutdown.get("utc"))}.']
        provider=LOCAL/'provider-receipt.json'
        if provider.exists():
            v=read(provider)
            lines+=['',f'The RTX PRO 4500 Blackwell ran for {v["elapsed_hours"]:.3f} hours at ${v["rate"]:.2f}/hour. Estimated GPU cost was ${v["estimated_gpu_usd"]:.3f}. Posted GPU and disk charges at the billing read totaled ${v["posted_usd"]:.3f}.']
        lines+=['','The external project drive disconnected during test inference. The Mac internal SSD took over supervision and the official CLI upload. The Runpod process completed the original set of 1,000 wells. After the drive remounted, the archive and scoring receipts were restored to this project.']
    lb=LOCAL/'leaderboard-snapshot.json'
    if lb.exists():
        x=read(lb);best=x['previous_project_best'];score=x['entry_score'];fifth=x['top_five_scores'][-1]
        lines+=['','## Public leaderboard','',f'The single Curve2Former entry scored **{score:.4f}**, {best-score:.4f} below the previous project best of {best:.4f}. The public fifth-place score was {fifth:.4f} on 5 December 2026. The project best remains {fifth-best:.4f} behind fifth. [Official submissions](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/submissions) · [Leaderboard](https://www.kaggle.com/competitions/rogii-2-wellbore-curve-tracing/leaderboard)']
    (LOCAL/'report.md').write_text('\n'.join(lines)+'\n')
if __name__=='__main__':main()
