"""Viz-driven CN-graph window gate: switch only when CN agrees with incumbent.

Cached selector failed (−0.0028) using novelty-ish features. Feature–delta
correlations show CN wins when n_cn, frac_cn_outside_inc, and ink_uncovered are
*lower* (more conservative), not when CN is more novel.

Hypothesis: LOWO thresholds on agreement features recover most of the +0.0109
window oracle without concentrating on one well.

Gates: eq60 ≥ +0.0035, ≥3 improved wells, max share ≤ 0.50.
Inputs: selector-features.json.gz (no new decode).
"""
from __future__ import annotations

import gzip
import json
import itertools
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FEAT = HERE.parent / "cn-graph-expert" / "selector-features.json.gz"
CEIL = HERE.parent / "cn-graph-expert" / "ceiling.json"
OUT = HERE
GATES = dict(eq60=0.0035, n_improved=3, max_share=0.50)

# grid of conservative gates (AND)
OUT_CN = [0.05, 0.08, 0.10, 0.12, 0.15, 0.20, 0.25, 0.30]
INK_U = [0.05, 0.08, 0.10, 0.12, 0.15, 0.20, 0.25, 0.35, 1.0]
N_RATIO = [0.6, 0.8, 1.0, 1.2, 1.5, 2.0, 99.0]  # n_cn <= n_ratio * n_inc (n_inc>=1)


def stitch(rows, pred_switch):
    """Whole-well Δ from window switches using cached window deltas."""
    by_well = {}
    for r, sw in zip(rows, pred_switch):
        by_well.setdefault(r["well"], 0.0)
        if sw:
            by_well[r["well"]] += r["delta"]
    wells = sorted(by_well)
    d = np.array([by_well[w] for w in wells])
    pos = d[d > 1e-12]
    return dict(
        eq60=float(d.mean()),
        n_improved=int((d > 1e-12).sum()),
        n_worsened=int((d < -1e-12).sum()),
        max_share=float(pos.max() / pos.sum()) if len(pos) and pos.sum() > 0 else 0.0,
        n_switched=int(sum(pred_switch)),
        per_well={w: float(by_well[w]) for w in wells},
    )


def eligible_mask(r):
    return bool(r.get("eligible")) and r["n_cn"] >= 1


def gate(r, out_cn, ink_u, n_ratio):
    if not eligible_mask(r):
        return False
    if r["frac_cn_outside_inc"] > out_cn:
        return False
    if r["ink_uncovered_frac"] > ink_u:
        return False
    n_inc = max(r["n_inc"], 1)
    if r["n_cn"] > n_ratio * n_inc:
        return False
    return True


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = json.load(gzip.open(FEAT))
    wells = sorted({r["well"] for r in rows})
    ceiling = json.load(open(CEIL))

    # fixed-grid diagnostics (fit on all 60 — exploratory)
    fixed = []
    for out_cn, ink_u, n_ratio in itertools.product(OUT_CN, INK_U, N_RATIO):
        sw = [gate(r, out_cn, ink_u, n_ratio) for r in rows]
        s = stitch(rows, sw)
        s.update(dict(out_cn=out_cn, ink_u=ink_u, n_ratio=n_ratio))
        fixed.append(s)
    fixed.sort(key=lambda x: (-x["eq60"], x["max_share"]))

    # LOWO: pick grid cell by train mean eq60, apply to hold well
    hold = []
    for hw in wells:
        train_rows = [r for r in rows if r["well"] != hw]
        best_cell, best_score = None, -1e9
        for out_cn, ink_u, n_ratio in itertools.product(OUT_CN, INK_U, N_RATIO):
            sw = [gate(r, out_cn, ink_u, n_ratio) for r in train_rows]
            sc = stitch(train_rows, sw)["eq60"]
            if sc > best_score:
                best_score = sc
                best_cell = (out_cn, ink_u, n_ratio)
        out_cn, ink_u, n_ratio = best_cell
        sw_all = [gate(r, out_cn, ink_u, n_ratio) and r["well"] == hw for r in rows]
        # only this well's contribution
        d = sum(r["delta"] for r, s in zip(rows, sw_all) if s)
        hold.append(dict(well=hw, out_cn=out_cn, ink_u=ink_u, n_ratio=n_ratio, delta=d))

    hd = np.array([h["delta"] for h in hold])
    pos = hd[hd > 1e-12]
    lowo = dict(
        policy="LOWO_argmax_train_eq60_agree_grid",
        eq60=float(hd.mean()),
        n_improved=int((hd > 1e-12).sum()),
        n_worsened=int((hd < -1e-12).sum()),
        max_share=float(pos.max() / pos.sum()) if len(pos) and pos.sum() > 0 else 0.0,
        hold=hold,
    )
    passed = (
        lowo["eq60"] >= GATES["eq60"]
        and lowo["n_improved"] >= GATES["n_improved"]
        and lowo["max_share"] <= GATES["max_share"]
    )

    # oracle among eligible for reference
    ora = stitch(rows, [eligible_mask(r) and r["delta"] > 0 for r in rows])

    report = dict(
        experiment="viz_cn_agree_gate",
        gates_passed=passed,
        gate_bar=GATES,
        lowo=lowo,
        top_fixed=fixed[:15],
        oracle_positive_eligible=ora,
        window_oracle_eq60=ceiling.get("window_oracle_eq60"),
        prior_selector_eq60=json.load(open(HERE.parent / "cn-graph-expert" / "selector-falsifier.json"))[
            "lowo_stitched"
        ]["eq60_net"],
    )
    (OUT / "result.json").write_text(json.dumps(report, indent=2))
    (OUT / "REPORT.md").write_text(
        f"# Viz CN-agreement window gate\n\n"
        f"**LOWO eq60 Δ = {lowo['eq60']:+.5f}** · improved {lowo['n_improved']} · "
        f"worsened {lowo['n_worsened']} · max share {lowo['max_share']:.3f}\n\n"
        f"Gates passed: **{passed}** (need +0.0035 / ≥3 / share≤0.5).\n\n"
        f"Window oracle (reference) eq60 = {ceiling.get('window_oracle_eq60'):+.5f}. "
        f"Prior novelty selector LOWO = {report['prior_selector_eq60']:+.5f}.\n\n"
        f"## Top fixed grid cells\n\n"
        + "\n".join(
            f"- out≤{t['out_cn']} inkU≤{t['ink_u']} n_cn≤{t['n_ratio']}·n_inc: "
            f"eq60 {t['eq60']:+.5f}, improved {t['n_improved']}, share {t['max_share']:.3f}, "
            f"switched {t['n_switched']}"
            for t in fixed[:10]
        )
        + "\n"
    )
    print(json.dumps({k: report[k] for k in ("gates_passed", "lowo", "top_fixed", "oracle_positive_eligible")}, indent=2)[:4000])


if __name__ == "__main__":
    main()
