from studio import *
from story import *


def draw(t):
    p, a, c, h, l, b, d, s, f, q = config(t)
    V = y(t, p)
    O = y(t, a)
    C = y(t, c)
    v, H, U = day(t)
    P = y(t, v)
    isquiz = t > 50
    rev = t > 32.25 and not isquiz
    x = -0.2
    r = 2.19
    sc = item("scale", scaleplate)
    put(sc, -2.66, 0.08, -0.1, 0.94, 1, 1)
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
            x,
            O,
            P,
            y(t, H),
            y(t, U),
            wd,
            (-1 if not rev else 1) * (0.38 - 0.27 * e(t, s, f) + 0.27 * e(t, q, q + 1.66)),
            0,
            white if isquiz and t < 58.77 else None,
        )
    if t < d + 0.87:
        return
    if t < s:
        bracket(0, r, V, O, gold)
    elif t < q:
        if isquiz and t < 58.77:
            if t > 56.65:
                qq = e(t, 56.65, 58.74)
                pts = [(0.69 * sin(i * pi / 45), 0.69 * cos(i * pi / 45), 0) for i in range(91)]
                path("count", pts, 1 - qq, amber, 0.049, x=-0.2, y=1.54, z=0.95)
        elif t >= f:
            bracket(0, r, O, O + (C - O) * e(t, f, f + 0.6), jade if rev else ruby)
    else:
        u = e(t, q, q + 0.76)
        bracket(0, r, V, V * (1 - u) + C * u, jade)
