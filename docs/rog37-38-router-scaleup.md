# ROG37–38: crowding router refit on more wells

**12 December 2026. ROG37 passed its locked rule narrowly (+0.002097 against a +0.002 bar). ROG38 failed. ROG37 was submitted with explicit approval as entry 59762119 and scored 0.7987 public, +0.0009 over entry 59474961 and level with ROG05 and ROG07.**

The router in entry 59474961 chooses Curve2Former or ConvNeXt for each 1,600-row window and was fitted on 60 wells. These candidates add the 223 `phase2_linker_fit` wells. The comparison used 197 wells that no router, ConvNeXt v2, Curve2Former or density model was trained on (`tier1_80` + `untouched_reserve_117`). Rules and candidates were fixed on 11 December, and the confirmation was run once.

## Confirmation on 197 wells

| Policy | Curve-PQ | Gain over bare ConvNeXt | Change from old router (95% interval) | Wells better / worse than old router | Decision |
| --- | ---: | ---: | ---: | ---: | --- |
| Bare ConvNeXt v2 | 0.767846 | — | — | — | Reference |
| Old router (59474961 policy) | 0.825733 | +0.057886 | — | — | Control |
| **ROG37**: refit, threshold 0.03 | **0.827829** | +0.059983 | **+0.002097** (+0.000405 to +0.004265) | 10 / 2 | Pass |
| ROG38: refit, threshold 0.01, well gate 0.05 | 0.827339 | +0.059492 | +0.001606 (−0.000021 to +0.003708) | 4 / 2 | Fail |

The control here is the old router over *bare* ConvNeXt. Entry 59474961 uses ConvNeXt with fragment merges (59453002) as its base, so these scores are not directly comparable with the calib_60 scores in the register.

ROG38's settings were chosen by leave-one-batch-out on the 283 fit wells (gain 0.0401, against 0.0392 for ROG37's settings). That advantage did not hold on confirmation.

## What limits the result

- **Two wells supply 65% of ROG37's gain:** `b462db5d` (+0.141) and `d0b741d8` (+0.128). Without the best well, the mean change is +0.00139. ROG37 changes 12 of 197 wells.
- **False traces:** against the old router, ROG37 changes 122 windows, adds 81 false traces and removes 266. It gains 189 matches and loses 78. The register's gate uses calib_60 instead. Scored there later with held-out folds, ROG37 gained +0.006123 with zero added false traces, all from two wells. [ROG39 report](rog39-router-plus-repairs.md)
- **Scan mix:** confirmation has 3 palette and 7 mono wells, and no policy switched any of them. With wells reweighted to the test mix, the change is +0.00177.
- **Worst well:** `55263413` loses 0.390 against bare ConvNeXt under both routers.
- **Headroom:** a perfect window choice would gain +0.0780 over bare ConvNeXt. ROG37 captures 77% of it, the old router 74%.

## Test archive

Refitting the old router reproduced all 39,259 deployed test choices. ROG37 changes 557 windows in 69 of 1,000 wells: 339 move to Curve2Former and 218 move back. It switches 8 palette and 2 mono wells, against 1 and 0 before, and confirmation offers no evidence for those.

The archive uses the 59453002 base, as 59474961 did: 844 untouched wells are byte-identical to it, and the 9,113 checked windows have no count mismatches. It does not include the ROG05–07 edits. SHA-256 `1a8d25837bb13ffe66ea9953a5681736e1361d18da5dd340ecb53e2326f49e65`.

**Public result: 0.7987.** The estimate before upload was 0.798–0.800. The top assumed the full +0.002 transfers. The old router gained 0.058 on these wells but 0.0173 publicly, and the same shrinkage would have left about +0.0006.

## Evidence

Files are in `runs/router-scaleup/` (Git-ignored): `PROTOCOL.md`, `analyze.py`, `choice.json`, `confirm.json`, `posthoc.out`, `apply_test.out`, `rog37-choices.json` and `rog37-archive/`. Inputs for the 420 new wells were computed on Apple Metal. `tier1_80` and `untouched_reserve_117` are now used and cannot serve as untouched confirmation again for router choices. The batch-12 lockbox remains sealed.
