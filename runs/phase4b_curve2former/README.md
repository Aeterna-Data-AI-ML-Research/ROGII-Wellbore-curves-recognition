# Curve2Former v2 · Phase 4B

Standalone query model fork of Phase 4A with GT-masked repulsion, coarse memory first pass, and matched-budget gates.

## Final status (2026-12-08)

| Stage | Status |
|---|---|
| 0 inventory / units / coordinate contract | **PASS** |
| 0.5 `internal_dev_32` + 4A baselines | **PASS** (`baseline_4a_internal_dev_32.json`) |
| 0b decode-only NMS | **NMS_OFF** (calib ΔPQ −0.149) |
| 1 fit-check (pilot, frozen-encoder warm) | **PASS** PQ 0.989, extra/window 0.0 |
| 1 matched-budget vs 4A on `internal_dev_32` | **DEAD_END** — all gates false after 60-step MPS decoder FT |
| 2–4 | **HALTED** (plan: no shards after Stage1 fail) |

Runpod prepaid balance was **−$0.023** (`INSUFFICIENT_BALANCE`); CUDA Stage1 could not run. MPS short FT regressed vs frozen 4A baselines.

### 4A baselines on carved `internal_dev_32` (gate anchors)

- overall PQ **0.59325** · crowded **0.55789** · sparse **0.62861** · non_1700 **0.53003**
- sparse extra **0.90821** · gap_retention (ink) **0.71524**

### Stage1 candidate (failed)

- overall **0.52339** · crowded **0.49482** · sparse extra **0.94574** · non_1700 **0.47491**

## Resume (CUDA)

1. Fund Runpod; EU-RO-1 + volume `frdqygv5fj`
2. Full `gate.py` fit-check (unfrozen) then `scaleup/stage1_remote.py` matched-budget
3. Only if Stage1 passes: `prepare_phase4b.py` with `PHASE4B_BUILD_SHARDS=1`, then Stage3/4

## Locks

- Coarse memory default; NMS off; global `L_x_l1` train; local soft-argmax decode-only
- All aborts → `ledger.record_verdict_and_shutdown`
