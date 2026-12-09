# Viz CN-agreement window gate

**LOWO eq60 Δ = −0.01232** · improved 1 · worsened 3 · max share 1.000

Gates passed: **False** (need +0.0035 / ≥3 / share≤0.5).

Window oracle (reference) eq60 = +0.01092. Prior novelty selector LOWO = −0.00279.

## Finding

CN wins when it stays close to the incumbent (novelty features anti-correlate with Δ), but a pure agreement gate never goes positive on calib_60.

Label-assisted rule `frac_cn_outside_inc ≤ 0.15 ∧ inc_pq < 0.5` scores **+0.01801** eq60 (4 wells, share 0.333, 45 switches) — clears numeric gates in-sample, but `inc_pq` is GT window score.

Pred-only stand-ins (`n_inc` min, `frac_inc_outside_cn` min, ink caps) produce **zero** cells with eq60 > 0.

## Top fixed agreement-only cells

All ≤ −0.012 (see `result.json`).

## Stop

Do not submit. Next unblocker: a prediction-only weak-incumbent cue that matches the label `inc_pq<0.5` slice under LOWO.
