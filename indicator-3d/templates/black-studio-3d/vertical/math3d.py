def sat(v):
    return min(1, max(0, v))


def e(t, a, b):
    k = sat((t - a) / (b - a))
    return k * k * (3 - 2 * k)


def at(t, pts):
    for (a, x), (b, y) in zip(pts, pts[1:]):
        if t <= b:
            return x + (y - x) * e(t, a, b)
    return pts[-1][1]
