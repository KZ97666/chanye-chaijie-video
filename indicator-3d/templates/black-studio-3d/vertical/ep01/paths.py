from studio import *
from story import *

routes = [
    [
        25,
        25.15,
        25.11,
        25.46,
        25.36,
        25.63,
        25.54,
        25.89,
        25.73,
        26,
        25.63,
        25.72,
        25.54,
        25.22,
        25.37,
        25.08,
        24.85,
        24.93,
        24.6,
        24.85,
        24.77,
        25.13,
        25.09,
        25.4,
    ],
    [
        25,
        24.94,
        24.97,
        24.75,
        24.86,
        24.6,
        24.8,
        24.72,
        25.1,
        25.03,
        25.28,
        25.22,
        25.68,
        25.56,
        25.84,
        25.65,
        26,
        25.81,
        25.89,
        25.69,
        25.45,
        25.62,
        25.31,
        25.4,
    ],
]


def draw(t):
    if t < 150.926:
        for j, vs in enumerate(routes):
            x = 2.36 * (2 * j - 1)
            start = [124.72, 130.3][j]
            end = [129.1, 135.7][j]
            q = sat((t - start) / (end - start))
            k = e(t, start - 0.66, start + 0.15) * (1 - e(t, 143.5, 145.21))
            v = 1 - k
            if k > 0:
                pts = [((i / 23 - 0.5) * 3.94, Y(p), 0) for i, p in enumerate(vs)]
                path("t" + str(j), pts, q, amber if not j else aqua, 0.084, sx=k, x=x, z=0.11)
                rail(j, x, Y(25), 3.93 * k, sil, False, 0.025, -0.11)
                if t < 135.84:
                    for h in [5, 9, 16, 18]:
                        p = vs[h]
                        if p in [24.6, 26] and q * 23 >= h:
                            dot((j, h), x + pts[h][0] * k, Y(p), 0.118, amber)
            if v > 0:
                candle(
                    j,
                    x,
                    Y(25),
                    Y(25.4),
                    Y(26),
                    Y(24.6),
                    v * 2.08,
                    -0.42 + 0.32 * e(t, 118.06, 121) - 0.23 * e(t, 145.14, 148),
                )
            if 135.84 < t <= 150.9:
                for h, (p, d) in enumerate(
                    [(25, 135.84), (25.4, 137.63), (26, 139.26), (24.6, 140.12)]
                ):
                    u = e(t, d, d + 0.53) * (1 - e(t, 146.63, 148.66))
                    if j == 0:
                        rail(
                            10 + h, 0, Y(p), u * 8.92, gold if h > 1 else white, False, 0.032, -0.59
                        )
                    if u > 0:
                        dot((j, h), x + (vs.index(p) / 23 - 0.5) * 3.94 * k, Y(p), 0.099 * u, amber)
        return
    if t < 163.88:
        for j in (0, 1):
            s = 1 - j * 2
            x = (2 * j - 1) * 2.02
            h = 1.18 + 1.6 * e(t, 152.45 + j * 0.5, 154.6 + j * 0.4)
            H = (
                1.71
                + 1.64 * e(t, 152.45 + j * 0.5, 154.6 + j * 0.4)
                + 0.74 * e(t, 155.7, 156.93)
                - 1.09 * e(t, 157.53, 158.48)
            )
            if j and t < 151.75:
                continue
            candle(j, x, -s * h, s * h, H, -H, 2.01, -s * (0.22 + 0.16 * cos(t * 1.6)))
            if t < 155.7:
                bracket(j, x - s * 1.41, -s * h, s * h, white)
            elif t < 158.19:
                for sign in (-1, 1):
                    rail((j, sign), x, sign * (h + H) * 0.5, H - h, amber, True, 0.197, 0.18)
            elif t > 159.75 + j * 2:
                u = e(t, 159.75 + j * 2, 160.51 + j * 2)
                dot(j, x, s * h, 0.147 * u, amber)
                rail(j, x, s * h, 3.47 * u, gold, False, 0.037, 0.64)
        return
    if t < 185.797:
        k = e(t, 177.7, 180.09)
        w = 0.014 + (1 - k) * 1.63
        r = e(t, 181.85, 183.65)
        candle(
            0,
            0,
            -w,
            w,
            w + 0.43 + 2.56 * r,
            -w - 0.43 - 2.95 * r,
            2.62,
            -0.35 + 0.29 * k,
            0,
            red if k < 1 else white,
        )
        for s in (-1, 1):
            rail(s, s * 2.15, w * s, 1.56, gold)
            dot(s, s * 1.42, w * s, 0.081, amber)
        if t > 180.02:
            rail("doji", 0, 0, 2.7, white, False, 0.123, 0.73)
        if t > 183.7:
            dot(9, 0, 0, 0.125, amber, 0.92)
        return
