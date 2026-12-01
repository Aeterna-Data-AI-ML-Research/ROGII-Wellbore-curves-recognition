"""Load the pinned public embedding graph with an optional parallel-trace merge rule."""

import ast
import hashlib
import json
from pathlib import Path

import numpy as np


GRAPH_CELL_SHA256 = "415457c6a7b0a25e73157ecad7f2e12f0c107d49c92e4000b9f141c572df8e64"


class ParallelTraceGuard:
    """Track horizontal extent at 16-row intervals for each graph component."""

    def __init__(self, labels, rows, left, right, components):
        self.ranges = [{} for _ in range(components)]
        for index in np.flatnonzero(rows % 16 == 0):
            self.ranges[labels[index]][int(rows[index])] = (int(left[index]), int(right[index]))

    def conflict(self, first, second):
        """Two tracks must be separate by over eight pixels at three consecutive samples."""
        a, b = self.ranges[first], self.ranges[second]
        if len(a) > len(b):
            a, b = b, a
        separate = set()
        for depth, (left, right) in a.items():
            if depth not in b:
                continue
            other_left, other_right = b[depth]
            if max(other_left - right, left - other_right) > 8:
                separate.add(depth)
        return any(depth + 16 in separate and depth + 32 in separate for depth in separate)

    def merge(self, source, target):
        """Update the sampled ranges after the graph has accepted a union."""
        a, b = self.ranges[source], self.ranges[target]
        if len(a) > len(b):
            a, b = b, a
        for depth, (left, right) in a.items():
            if depth in b:
                other_left, other_right = b[depth]
                left, right = min(left, other_left), max(right, other_right)
            b[depth] = left, right
        self.ranges[source] = {}
        self.ranges[target] = b


def load_embedding_graph(notebook_path, *, parallel_guard=False):
    """Read Simon Makumi's pinned graph cell from the downloaded public notebook.

    Import its graph functions and configuration. The notebook's training, data-loading,
    multiprocessing and submission cells never execute. The optional rule applies before
    either a normal union or the upstream graph's small-component absorption.
    """
    notebook = json.loads(Path(notebook_path).read_text())
    for cell in notebook["cells"]:
        source = "".join(cell["source"])
        if hashlib.sha256(source.encode()).hexdigest() == GRAPH_CELL_SHA256:
            break
    else:
        raise ValueError("Expected the documented public graph cell. Check the notebook revision.")

    if parallel_guard:
        # The upstream graph has no merge callback. Only these four insertion points in
        # the checksum-verified cell differ from the original graph.
        changes = [
            ("    root = np.arange(nC);", "    guard = ParallelTraceGuard(lab, y, x0, x1, nC)\n    root = np.arange(nC);"),
            ("        if kind == 1:\n            if nxt_gap", "        if guard.conflict(ri, rj):\n            continue\n        if kind == 1:\n            if nxt_gap"),
            ("        root[ri] = rj", "        guard.merge(ri, rj)\n        root[ri] = rj"),
            ("            root[small] = large;", "            if guard.conflict(small, large):\n                continue\n            guard.merge(small, large)\n            root[small] = large;"),
        ]
        for original, modified in changes:
            if source.count(original) != 1:
                raise ValueError("Expected one guard insertion point in the pinned graph")
            source = source.replace(original, modified)

    nodes = ast.parse(source)
    nodes.body = [
        node for node in nodes.body
        if isinstance(node, (ast.Import, ast.ImportFrom))
        or isinstance(node, ast.FunctionDef) and node.name != "post_job"
        or isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id == "P2"
    ]
    namespace = {"np": np, "ParallelTraceGuard": ParallelTraceGuard}
    exec(compile(nodes, str(notebook_path), "exec"), namespace)
    return namespace["curves_v2"]


def limit_continuous_parts(curves, metric):
    """Preserve every edge and identity while meeting the scorer's per-part length limit."""
    result = []
    for curve in curves:
        gaps = [i for i, point in enumerate(curve) if point is None]
        boundaries = [-1, *gaps, len(curve)]
        pieces = []
        changed = False
        for start, stop in zip(boundaries, boundaries[1:]):
            part = curve[start + 1:stop]
            if len(part) < 2:
                pieces.append(part)
                continue
            steps = np.diff(np.asarray(part, dtype=np.float64), axis=0)
            lengths = np.r_[0.0, np.cumsum(np.hypot(steps[:, 0], steps[:, 1]))]
            first = 0
            # A one-pixel margin absorbs floating-point differences in the official parser.
            limit = metric.MAX_CURVE_LENGTH - 1.0
            while lengths[-1] - lengths[first] > limit:
                last = int(np.searchsorted(lengths, lengths[first] + limit, side="right")) - 1
                if last <= first:
                    raise ValueError("A single image edge exceeds the continuous-part limit")
                pieces.append(part[first:last + 1])
                first = last
                changed = True
            pieces.append(part[first:])
        if changed:
            rebuilt = []
            for i, piece in enumerate(pieces):
                if i:
                    rebuilt.append(None)
                rebuilt.extend(piece)
            result.append(rebuilt)
        else:
            result.append(curve)
    return result
