"""Trace individual paths through skeleton junctions, then link compatible gaps."""

from collections import defaultdict
from itertools import combinations

import numpy as np
from scipy.ndimage import label
from skimage.measure import approximate_polygon
from skimage.morphology import skeletonize


def skeleton_chains(mask):
    skeleton = skeletonize(np.require(mask, dtype=bool, requirements=("C", "W")))
    height, width = skeleton.shape
    ys, xs = np.nonzero(skeleton)
    if not len(ys):
        return [], np.empty((0, 2), dtype=int)

    keys = ys * width + xs
    starts, ends = [], []
    for dy, dx in ((0, 1), (1, 0), (1, -1), (1, 1)):
        source = np.flatnonzero((xs + dx >= 0) & (xs + dx < width) & (ys + dy < height))
        y, x = ys[source], xs[source]
        # Suppress diagonal shortcuts across two orthogonal skeleton edges.
        if dy and dx:
            keep = ~(skeleton[y, x + dx] | skeleton[y + dy, x])
            source, y, x = source[keep], y[keep], x[keep]
        destination_keys = (y + dy) * width + x + dx
        target = np.minimum(np.searchsorted(keys, destination_keys), len(keys) - 1)
        accepted = keys[target] == destination_keys
        starts.append(source[accepted])
        ends.append(target[accepted])

    sources = np.concatenate(starts + ends)
    targets = np.concatenate(ends + starts)
    order = sources.argsort(kind="stable")
    targets = targets[order]
    degree = np.bincount(sources, minlength=len(keys))
    pointer = np.r_[0, degree.cumsum()]
    junction = np.zeros(skeleton.shape, dtype=bool)
    junction[ys[degree > 2], xs[degree > 2]] = True
    junction = label(junction, structure=np.ones((3, 3), dtype=bool))[0][ys, xs]

    seen = np.zeros(len(keys), dtype=bool)
    chains = []
    for start in np.flatnonzero((degree > 0) & (degree != 2)):
        start_junction = junction[start]
        for neighbor in targets[pointer[start]:pointer[start + 1]]:
            if degree[neighbor] != 2 and (
                start > neighbor or (start_junction and start_junction == junction[neighbor])
            ):
                continue
            if seen[neighbor]:
                continue
            trail = [start, neighbor]
            previous, current = start, neighbor
            while degree[current] == 2:
                seen[current] = True
                left, right = targets[pointer[current]:pointer[current + 1]]
                following = right if left == previous else left
                trail.append(following)
                previous, current = current, following
            if len(trail) >= 3:
                chains.append((np.asarray(trail), (int(start_junction), int(junction[current]))))
    return chains, np.column_stack((xs, ys))


def endpoint_signature(points, image):
    limit = min(14, len(points) - 1)
    tangent = points[limit] - points[0]
    tangent = tangent / max(1.0, float(np.linalg.norm(tangent)))
    sample = points[1:limit + 1]
    color = np.median(image[sample[:, 1], sample[:, 0]], axis=0)
    return tangent, color


def join_at_crossings(chains, coordinates, image):
    paths = [coordinates[chain] for chain, _ in chains]
    junction_ends = defaultdict(list)
    for index, (_, junctions) in enumerate(chains):
        for end, junction in enumerate(junctions):
            if junction:
                oriented = paths[index][::-1] if end else paths[index]
                junction_ends[junction].append(((index, end), *endpoint_signature(oriented, image)))

    connections = {}
    for endpoints in junction_ends.values():
        candidates = []
        for (first, t1, c1), (second, t2, c2) in combinations(endpoints, 2):
            if first[0] == second[0]:
                continue
            alignment = -float(t1 @ t2)
            color_distance = float(np.linalg.norm(c1 - c2))
            score = alignment - 0.004 * color_distance
            if alignment >= 0.55 and score >= 0.45:
                candidates.append((score, first, second))
        for _, first, second in sorted(candidates, reverse=True):
            if first not in connections and second not in connections:
                connections[first], connections[second] = second, first

    seen = set()
    traces = []
    endpoints = [(index, end) for index in range(len(paths)) for end in (0, 1)]
    endpoints.sort(key=connections.__contains__)
    for index, end in endpoints:
        if index in seen:
            continue
        trace = []
        while index not in seen:
            seen.add(index)
            points = paths[index][::-1] if end else paths[index]
            if trace and np.linalg.norm(trace[-1][-1] - points[0]) <= 12:
                trace[-1] = np.concatenate((trace[-1], points))
            else:
                trace.append(points)
            following = connections.get((index, 1 - end))
            if following is None:
                break
            index, end = following
        if trace[0][0, 1] > trace[-1][-1, 1]:
            trace = [part[::-1] for part in reversed(trace)]
        traces.append(trace)
    return traces


def link_gaps(traces, image, max_gap):
    lengths = np.array([sum(map(len, trace)) for trace in traces])
    traces = [trace for trace, size in zip(traces, lengths) if size >= 12]
    if not traces:
        return []

    top = np.array([trace[0][0] for trace in traces], dtype=float)
    bottom = np.array([trace[-1][-1] for trace in traces], dtype=float)
    signatures = [endpoint_signature(trace[-1][::-1], image) for trace in traces]
    end_directions = np.array([direction for direction, _ in signatures])
    end_colors = np.array([color for _, color in signatures])
    start_colors = np.array([endpoint_signature(trace[0], image)[1] for trace in traces])
    order = top[:, 1].argsort()
    top_rows = top[order, 1]

    candidates = []
    for first, (x, y) in enumerate(bottom):
        possible = order[np.searchsorted(top_rows, y - 10):np.searchsorted(top_rows, y + max_gap, side="right")]
        possible = possible[(possible != first) & (bottom[possible, 1] > y + 8)]
        gap = np.maximum(0, top[possible, 1] - y)
        dx = np.abs(top[possible, 0] - x)
        color = np.linalg.norm(start_colors[possible] - end_colors[first], axis=1)
        keep = (dx <= 10 + 0.075 * gap) & (color <= 105)
        if not keep.any():
            continue
        dx_end, dy_end = end_directions[first]
        slope = float(np.clip(dx_end / dy_end, -0.6, 0.6)) if dy_end < -0.38 else 0
        expected_dx = slope * np.minimum(gap, 24)
        difference = np.abs(top[possible, 0] - (x + expected_dx))
        cost = 0.75 * dx + 0.25 * difference + 0.055 * gap + 0.2 * color
        candidates.extend(zip(cost[keep], np.full(keep.sum(), first), possible[keep]))

    following, has_previous = {}, set()
    for _, first, second in sorted(candidates):
        if first not in following and second not in has_previous:
            following[first] = second
            has_previous.add(second)

    result = []
    for index, trace in enumerate(traces):
        if index in has_previous:
            continue
        parts = list(trace)
        while index in following:
            index = following[index]
            parts.extend(traces[index])
        result.append(parts)
    return result


def decode_paths(mask, image, *, max_gap=350, min_size=100):
    """Pair outgoing branches by tangent and ink color before linking depth gaps."""
    chains, pixels = skeleton_chains(mask)
    traces = join_at_crossings(chains, pixels, image)
    paths = link_gaps(traces, image, max_gap)
    ranked = sorted(((sum(map(len, path)), path) for path in paths), key=lambda item: -item[0])
    curves = []
    for size, path in ranked[:300]:
        if size < min_size:
            break
        curve = []
        for points in path:
            part = approximate_polygon(points.astype(float), tolerance=1).astype(int).tolist()
            if curve:
                curve.append(None)
            curve.extend(part)
        curves.append(curve)
    return curves
