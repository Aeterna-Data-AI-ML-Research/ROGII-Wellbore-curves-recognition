# Curve2Former

Phase 4A-0 tested whether a query-based tracer could learn separate curves in crowded well logs. The model fitted four consecutive windows from one training well to 0.953736 Curve-PQ in 50 optimizer steps. This overfit experiment measured capacity. Performance on unseen wells is still open. [Preflight report](../../docs/phase4a0-preflight-report.md)

## Model and inputs

The architecture, Hungarian loss and disjoint-core decoder live in [model.py](model.py), [objective.py](objective.py) and [decode.py](decode.py). The model uses 48 queries and expects RGB values in [0, 1]. Supply a boolean valid-column mask at half the padded image width and a boolean annotation mask at half the input height and width. Each head returns presence, row visibility, column logits and query embeddings.

The experiment used Python 3.11, PyTorch 2.8, timm 1.0.19, SciPy and Pillow. With this directory on the Python import path, instantiate `Curve2Former(path_to_convnext_v2_ema)`. The initialization checkpoint is the project ConvNeXt v2 EMA with SHA-256 `db65a37c232d554a989d3c26de66de5a503000b8f2e5da958dc8f37c9fbfac9e`. Only the encoder parameters are restored. The query decoder starts from its own initialization.

## Experiment entry points

- [pilot_data.py](pilot_data.py) constructs row targets with the competition metric. [training_window.py](training_window.py) samples training crops.
- [checks.py](checks.py) exercises masking, permutation invariance, stitching, and a negative control. [alignment.py](alignment.py) checks the targets against scan pixels.
- [gate.py](gate.py) reproduces the four-window comparison in the original Linux project layout. It requires the frozen Track B oracle modules, the initialization checkpoint, the competition metric, and the authorized pilot inputs. [telemetry.py](telemetry.py) measures forward and backward time and peak memory.

The published artifacts are source code and results. The gate did not save a trained Curve2Former checkpoint. [Public Kaggle source notebook](https://www.kaggle.com/code/moranzavdi/rogii-research-audit-code-excerpts)
