"""Small changes to the published decoder that can be scored independently."""

import ast
from types import FunctionType

import numpy as np
from scipy.ndimage import label

from benchmark import reference_definitions


def with_parameters(decoder, **settings):
    return FunctionType(decoder.__code__, decoder.__globals__ | settings, decoder.__name__)


def chain_neighbors(first, second, size):
    source = np.r_[first, second]
    target = np.r_[second, first]
    order = np.argsort(source)
    source = source[order]
    column = np.r_[False, source[1:] == source[:-1]].astype(int) if len(source) else np.array([], dtype=int)
    neighbors = np.full((size, 2), -1, dtype=int)
    neighbors[source, column] = target[order]
    return neighbors


def walk_chain(indices, neighbors):
    if np.any(neighbors[indices[:-1]] == indices[1:, None], axis=1).all():
        return indices
    ends = indices[neighbors[indices, 1] == -1]
    current = int(ends[0] if len(ends) else indices[0])
    previous = -1
    path = [current]
    for _ in range(len(indices) - 1):
        first, second = neighbors[current]
        following = second if first == previous else first
        if following < 0:
            raise ValueError("Chain ended before all its points were visited")
        path.append(following)
        previous, current = current, following
    return np.asarray(path)


def with_chain_order(decoder, notebook):
    """Preserve reference grouping and use graph order inside each polyline part."""
    definitions = reference_definitions(notebook)
    function = next(node for node in definitions.body
                    if isinstance(node, ast.FunctionDef) and node.name == decoder.__name__)
    at, loop = next((index, item) for index, item in enumerate(function.body)
                    if isinstance(item, ast.For) and isinstance(item.target, ast.Name) and item.target.id == "g")
    function.body[at:at] = ast.parse("neighbors = chain_neighbors(a[nj], b[nj], n)").body
    loop.body[1:1] = ast.parse("g = walk_chain(g, neighbors)").body
    namespace = decoder.__globals__ | {"chain_neighbors": chain_neighbors, "walk_chain": walk_chain}
    unit = ast.fix_missing_locations(ast.Module(body=[function], type_ignores=[]))
    exec(compile(unit, str(notebook), "exec"), namespace)
    return namespace[decoder.__name__]


def confidence_filter(decoder, probability, image):
    """Drop short traces with weak model support along their centerline."""
    curves = decoder(probability >= int(255 * 0.15), image)
    accepted = []
    for curve in curves:
        sample, length = [], 0.0
        point = None
        for endpoint in curve:
            if endpoint is None or point is None:
                point = endpoint
                continue
            segment = float(np.hypot(endpoint[0] - point[0], endpoint[1] - point[1]))
            steps = max(1, int(np.ceil(segment / 5)))
            x = np.rint(np.linspace(point[0], endpoint[0], steps, endpoint=False)).astype(int)
            y = np.rint(np.linspace(point[1], endpoint[1], steps, endpoint=False)).astype(int)
            sample.extend(probability[y, x])
            length += segment
            point = endpoint
        if length >= 500 or (sample and np.median(sample) >= int(255 * 0.45)):
            accepted.append(curve)
    return accepted


def hysteresis_mask(decoder, probability, image):
    """Keep weak pixels when their connected component has strong evidence."""
    components, count = label(probability >= int(255 * 0.15), structure=np.ones((3, 3), dtype=bool))
    supported = np.zeros(count + 1, dtype=bool)
    supported[components[probability >= int(255 * 0.50)]] = True
    supported[0] = False
    return decoder(supported[components], image)
