"""Approved cut. Sample legacy motions at their original frame boundaries."""

import json
from pathlib import Path
from bisect import bisect_right

home = Path(__file__).resolve().parent
cut = json.loads((home / "edit.json").read_text())
N, regions, cues, sound, edits = (cut[k] for k in ("frames", "regions", "cues", "sound", "edits"))
starts = [round(24 * r[0][1]) for r in regions.values()]


def interp(x, points):
    for (a, y), (b, z) in zip(points, points[1:]):
        if x <= b:
            return y + (z - y) * max(0, (x - a) / (b - a))
    return points[-1][-1]


def now(k, t):
    return interp(t, regions[k])


def position(i):
    if not 12 <= i < N:
        raise ValueError(i)
    k = list(regions)[bisect_right(starts, i) - 1]
    t = interp(i / 24, [(b, a) for a, b in regions[k]])
    if k == "shapes" and 163.88 <= t < 177.70:
        return "replay", t
    bounds = {
        "quiz": (1202, 1552),
        "rope": (1553, 2430),
        "paths": (2834, 3622),
        "shapes": (3623, 4459),
        "wick": (2604, 3294),
        "end": (5738, 6454),
    }
    if k in bounds:
        lo, hi = bounds[k]
        t = max(lo, min(hi, round(t * 24))) / 24
    return k, t
