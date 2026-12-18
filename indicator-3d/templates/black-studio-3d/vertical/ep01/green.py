from studio import *
from story import *


def draw(t):
    if t < 44.78:
        p, a, c, h, l, b, d, s, f, q = config(t)
        v, H, U = day(t)
        V = y(t, p)
        O = y(t, a)
        C = y(t, c)
        P = y(t, v)
        put(item("scale", scaleplate), -2.66, 0.08, -0.1, 0.94, 1, 1)
        pointer(-2.66, P, 1, 0.0)
        rail("now", -0.65, P, 4.08, amber, False, 0.032, -0.32)
        for j, (mark, start) in enumerate([(V, b), (O, d + 0.64), (C, f - 0.08)]):
            if t > start:
                u = e(t, start, start + 0.35)
                rail(
                    ("level", j),
                    -2.35 + 2.43 * u,
                    mark,
                    4.86 * u,
                    gold if not j else sil,
                    False,
                    0.042,
                    -0.55,
                )
                dot(("level", j), -2.35 + 4.86 * u, mark, 0.077, gold if not j else sil)
        if t >= s:
            wd = 2.16 * (1 - 0.18 * e(t, q - 0.33, q + 0.67))
            candle(
                0,
                -0.2,
                O,
                P,
                y(t, H),
                y(t, U),
                wd,
                0.38 - 0.27 * e(t, s, f) + 0.27 * e(t, q, q + 1.66),
                0,
                green if t >= f - 0.02 else sil,
            )
        if t < d + 0.87:
            return
        if t < s:
            bracket(0, 2.1, V, O, gold)
        elif t < q:
            if t >= f:
                bracket(0, 2.1, O, O + (C - O) * e(t, f, f + 0.6), jade)
        else:
            bracket(0, 2.1, V, V + (C - V) * e(t, q, q + 1.22), ruby)
        return
    # replay the two examples relative to each session's close; both use 10 fen per step
    for j, (x, op, close, hi, lo, prev) in enumerate(
        [(-1.92, 24.4, 24.8, 25.08, 24.29, 25.4), (1.92, 25.8, 25.2, 25.91, 25.03, 24.8)]
    ):
        Y0 = lambda p: 4.7 * (p - close) - 0.24
        sc = e(t, 44.78, 45.30)
        if sc > 0.003:
            candle(
                3 + j,
                x,
                Y0(op) * sc,
                Y0(close) * sc,
                Y0(hi) * sc,
                Y0(lo) * sc,
                1.72 * sc,
                (j * 2 - 1) * (0.35 - 0.22 * e(t, 44.78, 46) + 0.16 * e(t, 46.84, 48.76)),
            )
            rail(("c", j), x, Y0(close), 3.64 * sc, sil, False, 0.04, 0.77)
            dot(("c", j), x, Y0(close), 0.102 * sc, amber, 0.89)
        side = 2 * j - 1
        for n, (p, st) in enumerate([(op, 45.53), (prev, 47.13)]):
            q = e(t, st, st + 0.66) * (1 - e(t, 46.85, 47.13) if n == 0 else 1)
            if q < 0.005:
                continue
            col = ruby if p < close else jade
            rail((j, n), x + side * 0.71, Y0(p), 2.26 * q, gold if n else sil, False, 0.04, 0.68)
            bracket(
                ("delta", j, n), x + side * 1.49, Y0(p), Y0(p) + (Y0(close) - Y0(p)) * q, col, 1.24
            )
