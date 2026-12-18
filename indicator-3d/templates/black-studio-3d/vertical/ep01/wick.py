from studio import *
from story import *


def draw(t):
    op, cl, hi, lo = [Y(v) for v in (25, 25.4, 26, 24.6)]
    # replay the high, then return to the actual close
    u = e(t, 108.65, 110.1) - e(t, 110.89, 112.76)
    v = cl + (hi - cl) * u
    candle(
        1,
        0,
        op,
        v,
        hi,
        lo,
        2.28,
        -0.28
        + 0.18 * e(t, 108.65, 110.1)
        - 0.2 * e(t, 110.76, 113.1)
        + 0.14 * e(t, 116.87, 120.46)
        - 0.18 * e(t, 124.29, 126.04)
        + 0.24 * e(t, 129.62, 132.16),
    )
    for j, w in enumerate([op, lo, hi, cl]):
        if j == 3 and u > 0:
            w = v
        rail(("record", j), 0.17, w, 4.66, gold if j in (1, 2) else sil, z=-0.73)
        dot(("record", j), 2.52, w, 0.073, gold if j in (1, 2) else sil)
    if t < 113.54:
        dot("replay", 0, v, 0.135, amber, 0.94)
    if 113.54 <= t < 116.9:
        q = e(t, 113.54, 114.77)
        bracket(1, -1.84, hi, hi - (hi - cl) * q, gold)
        dot(1, -1.84, hi - (hi - cl) * q, 0.11, amber)
    if 116.9 <= t < 124.29:
        q = e(t, 116.91, 118.09)
        a = e(t, 118.71, 121.43)
        rail("edge", 0, cl + (hi - cl) * a / 2, (hi - cl) * a, amber, True, 0.173, 0.18)
        dot("u", 0, cl + (hi - cl) * a, 0.145 * q, amber, 0.94)
        k = e(t, 121.65, 122.78)
        bracket(1, -1.84, cl, cl + (hi - cl) * k, gold)
    if 124.29 <= t < 132.79:
        q = e(t, 124.29, 125.58)
        a = e(t, 126.61, 128.54)
        rail("edge", 0, op + (lo - op) * a / 2, (op - lo) * a, amber, True, 0.171, 0.18)
        dot("u", 0, op + (lo - op) * a, 0.145 * q, amber, 0.94)
        k = e(t, 129.23, 130.65)
        bracket(1, -1.84, op, op + (lo - op) * k, gold)
    if t >= 132.79:
        u = e(t, 132.79, 135.58)
        for j, w in enumerate([hi, cl, op, lo]):
            dot(("f", j), -2.16, w, 0.127 * e(u, j * 0.22, j * 0.22 + 0.18), amber)
