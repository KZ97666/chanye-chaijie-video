from studio import *
from story import *

# The three levels are fixed.  Each division represents 0.10 yuan.
O = -3.12
C = -0.56
P = 3.28
H = 1.232
L = -3.824


def measure(k, x, p1, p2, step, q, col):
    if q <= 0.004:
        return
    d = p2 - p1
    side = 1 if x < 0 else -1
    y = p1 + q * d
    rail((k, "shaft"), x, (p1 + y) / 2, abs(y - p1), col, True, 0.078, 0.12)
    for j in range(step + 1):
        a = sat(q * step - j + 1) if j > 0 else 1
        if a <= 0.001:
            continue
        wide = (0.46 if j in [0, step] else 0.184) * a
        rail((k, j), x + side * wide * 0.5, p1 + d * j / step, wide, col, False, 0.055, 0.15)
    dot((k, "node"), x, p1, 0.087, col, 0.28)
    # sliding metal cursor with an inset glass tip
    for j, (r, z, m) in enumerate([(0.164, 0.29, gold), (0.127, 0.36, steel), (0.092, 0.405, col)]):
        a = item((k, "roller", j), lambda: cyl("量尺游标", (0, 0, 0), r, 0.083, m))
        s = sat(q * 7)
        put(a, x, y, z, s, s, 1, rx=0)


def draw(t):
    a = e(t, 4.12, 4.91)
    b = e(t, 4.45, 5.32)
    x = -0.26 * b
    if t < 4.91:
        # establish both distances around a common reference point
        candle(
            0, 0, O, C, H, L, 2.4 * (1 - a), -0.49 + 0.3 * e(t, 0.5, 2.16) - 0.16 * e(t, 2.42, 3.69)
        )
        rail("close", 0, C, 5.18 * (1 - a), sil, False, 0.037, 0.786)
        dot("joint", 0, C, 0.105 * (1 - a), amber, 0.84)
        v = e(t, 0.89, 1.91) * (1 - a)
        rail("start", -1.11, O, 2.38 * v, sil, False, 0.035, -0.56)
        measure("red", -2.27, O, C, 4, v, ruby)
        k = e(t, 2.44, 3.25) * (1 - a)
        rail("prev", 1.11, P, 2.38 * k, gold, False, 0.044, -0.56)
        measure("green", 2.27, P, C, 6, k, jade)
        if t < 4.45:
            return
    # replay the session on the fixed 24.40 / 24.80 / 25.40 scale
    put(item("rule", scaleplate), -2.75, O * (1 - b), -0.18, 1, b * 0.975, 1)
    cursor = at(
        t,
        [
            (4.52, O),
            (5.84, O),
            (6.09, L),
            (6.51, 0.35),
            (6.84, -0.09),
            (7.22, H),
            (7.76, C),
            (12.98, C),
            (14.43, P),
            (16.25, P),
            (17.92, O),
            (18.39, O),
            (19.56, C),
            (26.5, C),
        ],
    )
    pointer(-2.75, cursor, 1.08 * b)
    rail("cursor", -1.435, cursor, 1.98 * b, amber, False, 0.032, -0.147)
    for j, (p, st) in enumerate([(O, 4.59), (C, 7.49), (P, 13.43)]):
        if t > st:
            v = e(t, st, st + 0.66)
            rail(
                ("price", j),
                -2.27 + 2.42 * v,
                p,
                4.84 * v,
                gold if j == 2 else sil,
                False,
                0.038,
                -0.75,
            )
            dot(("price", j), -2.27 + 4.84 * v, p, 0.074, gold if j == 2 else sil)
    if t > 5.85:
        v = min(t, 7.8)
        close = cursor if t < 7.8 else C
        high = max(O, close, H if v >= 7.22 else 0.35 if v >= 6.51 else O)
        low = min(O, close, L if v >= 6.09 else O)
        w = 1.99 + 0.145 * e(t, 10.32, 12.41) - 0.31 * e(t, 13.17, 14.57)
        angle = (
            -0.31
            + 0.21 * e(t, 6.21, 8.52)
            - 0.28 * e(t, 10.03, 12.11)
            + 0.16 * e(t, 14.51, 16.14)
            - 0.11 * e(t, 22.17, 24.38)
        )
        candle(1, x, O, close, high, low, w, angle, 0, sil if v < 7.74 else red)
    # Four tenths up, a full yuan below yesterday's close at the open, six tenths down at the close.
    if 8.28 <= t < 13.73:
        measure("red2", 1.89, O, C, 4, e(t, 8.28, 9.78) * (1 - e(t, 13.08, 13.73)), ruby)
    if 16.25 <= t < 20.59:
        measure("gold2", 2.02, P, O, 10, e(t, 16.25, 17.92) * (1 - e(t, 19.96, 20.59)), gold)
    if t > 18.42:
        measure("red3", 1.53, O, C, 4, e(t, 18.42, 19.62), ruby)
    if t > 20.59:
        measure("green2", 2.03, P, C, 6, e(t, 20.59, 21.92), jade)
