"""Track probability peaks with one observed x coordinate per depth row."""

from dataclasses import dataclass, field

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.optimize import linear_sum_assignment
from skimage.measure import approximate_polygon


@dataclass
class Trace:
    points: list = field(default_factory=list)
    velocity: float = 0.0
    color: np.ndarray | None = None

    def add(self, x, y, color):
        if self.points:
            previous_x, previous_y = self.points[-1]
            slope = float(np.clip((x - previous_x) / (y - previous_y), -4, 4))
            self.velocity = 0.55 * self.velocity + 0.45 * slope
        self.color = color if self.color is None else 0.8 * self.color + 0.2 * color
        self.points.append((int(x), int(y)))


def find_peaks(probability, minimum):
    peak = (probability >= minimum) & (probability == maximum_filter1d(probability, 7, axis=1))
    edges = np.diff(peak.astype(np.int8), prepend=0, append=0, axis=1)
    rows, starts = np.nonzero(edges == 1)
    _, stops = np.nonzero(edges == -1)
    centers = (starts + stops - 1) // 2
    row_ends = np.searchsorted(rows, np.arange(probability.shape[0] + 1))
    return centers, row_ends


def assign(active, centers, colors, confidence, y):
    previous = np.array([trace.points[-1] for trace in active])
    gap = y - previous[:, 1]
    speeds = np.array([trace.velocity for trace in active])
    extrapolated = previous[:, 0] + speeds * np.minimum(gap, 10)
    distance = np.abs(centers[None] - extrapolated[:, None])
    displacement = np.abs(centers[None] - previous[:, :1])
    appearance = np.linalg.norm(colors[None] - np.asarray([trace.color for trace in active])[:, None], axis=2)
    cost = 0.65 * distance + 0.35 * displacement + 0.023 * appearance + 0.08 * gap[:, None]
    cost -= 1.6 * confidence[None]
    invalid = (displacement > 9 + 1.4 * gap[:, None]) | (appearance > 155)
    cost[invalid] = 1e5
    miss = 12.5 + 0.035 * gap
    padded = np.column_stack((cost, np.broadcast_to(miss[:, None], (len(active), len(active)))))
    row, column = linear_sum_assignment(padded)
    chosen = column < len(centers)
    return zip(row[chosen], column[chosen])


def path_to_curve(trace, max_solid_gap):
    points = np.asarray(trace.points, dtype=float)
    ends = np.flatnonzero(np.diff(points[:, 1]) > max_solid_gap) + 1
    curve = []
    for part in np.split(points, ends):
        if len(part) < 2:
            continue
        if curve:
            curve.append(None)
        curve.extend(approximate_polygon(part, 1.0).astype(int).tolist())
    return curve


def track_rows(probability, image, *, minimum=0.20, birth=0.35, stride=2, max_gap=90):
    """Run one-to-one association of row peaks using position, speed and color."""
    centers, row_ends = find_peaks(probability, int(minimum * 255))
    active, completed = [], []
    for y in range(0, probability.shape[0], stride):
        retained = []
        for trace in active:
            lifetime = max_gap if len(trace.points) >= 8 else stride * 4
            if y - trace.points[-1][1] <= lifetime:
                retained.append(trace)
            else:
                completed.append(trace)
        active = retained
        x = centers[row_ends[y]:row_ends[y + 1]]
        if not len(x):
            continue
        colors = image[y, x].astype(float)
        confidence = probability[y, x] / 255
        consumed = np.zeros(len(x), dtype=bool)
        if active:
            for i, j in assign(active, x, colors, confidence, y):
                active[i].add(x[j], y, colors[j])
                consumed[j] = True
        for i in np.flatnonzero(~consumed & (confidence >= birth)):
            trace = Trace()
            trace.add(x[i], y, colors[i])
            active.append(trace)

    completed.extend(active)
    ranked = sorted(completed, key=lambda item: -len(item.points))
    curves = []
    for trace in ranked:
        count = len(trace.points)
        if count < 30:
            break
        span = trace.points[-1][1] - trace.points[0][1] + stride
        if count * stride / span < 0.37:
            continue
        curve = path_to_curve(trace, max_solid_gap=8)
        if curve:
            curves.append(curve)
            if len(curves) == 300:
                break
    return curves
