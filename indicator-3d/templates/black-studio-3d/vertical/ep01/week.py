from studio import *
from story import *


def draw(t):
    # five sessions, then show Friday and week separately with a shared close
    if t < 15.2:
        jn = e(t, 4.87, 6.51)
        for j, (a, h, l, c) in enumerate(week):
            u = e(t, 0.10 + 0.217 * j, 0.91 + 0.217 * j)
            x = (j - 2) * 1.64
            sq = 1 - jn
            if j == 4:
                x = x * (1 - jn) - 2.03 * jn
                sq = 1 + 0.64 * jn + 0.21 * (e(t, 2.1, 2.8) - e(t, 4.3, 4.89))
                if t < 4.87:
                    q = e(t, 2.23, 2.83) * (1 - e(t, 4.31, 4.81))
                    if q:
                        dot("five", x, Y(l) - 0.36, 0.1 * q, amber)
            if sq > 0.004 and u > 0:
                candle(
                    j,
                    x,
                    Y(a),
                    Y(a) + (Y(c) - Y(a)) * u,
                    Y(a) + (Y(h) - Y(a)) * u,
                    Y(a) + (Y(l) - Y(a)) * u,
                    sq * 1.04,
                    -0.42 + 0.2 * u - 0.095 * jn,
                    -j * 0.35 * (1 - jn),
                )
        if jn > 0:
            candle(
                10,
                2.03,
                Y(25),
                Y(25.4),
                Y(26),
                Y(24.6),
                1.706 * jn,
                -0.36 + 0.18 * e(t, 6.54, 8.05),
            )
        u = e(t, 7.83, 8.87)
        if u > 0:
            rail("cl", 0, Y(25.4), 8.36 * u, amber, False, 0.042, 0.95)
            for j in [-1, 1]:
                dot(("endc", j), 2.03 * j, Y(25.4), 0.112 * u, amber, 1)
        q = e(t, 9.43, 10.43)
        if q > 0:
            rail("a1", -2.03, Y(25.74), 3.29 * q, sil, False, 0.04, 0.68)
            bracket("friday", -3.54, Y(25.74), Y(25.74) - q * (Y(25.74) - Y(25.4)), jade)
        if t > 11.98:
            q = e(t, 11.98, 13.07)
            rail("a2", 2.03, Y(25), 3.32 * q, sil, False, 0.04, 0.68)
            dot("monday", 2.03, Y(25), 0.11 * q, amber, 0.86)
        return
    r = e(t, 28.22, 30.18)
    for j, (a, h, l, c) in enumerate(week):
        x = (j - 2) * 1.64 * (1 - r)
        u = e(t, 15.2 + 0.102 * j, 15.83 + 0.102 * j)
        if u > 0 and r < 0.997:
            candle(
                j,
                x,
                Y(a),
                Y(a) + (Y(c) - Y(a)) * u,
                Y(a) + (Y(h) - Y(a)) * u,
                Y(a) + (Y(l) - Y(a)) * u,
                1.04 * (1 - r),
                -0.32 + 0.15 * e(t, 16, 19) - 0.18 * r,
                -j * 0.41,
            )
    for j, (day, p, st, edge) in enumerate(
        [(0, 25, 17.09, -1), (4, 25.4, 19.17, 1), (3, 26, 25.94, 1), (1, 24.6, 27.28, -1)]
    ):
        q = e(t, st, st + 0.51)
        if q < 0.005:
            continue
        x = (day - 2) * 1.64 * (1 - r)
        stop = edge * 4.32
        dot(("tip", j), x, Y(p), 0.118 * q, amber, 1.03)
        if j < 2 and t < 28.22:
            end = x + (-0.82 - x) * e(t, st + 0.46, st + 1.23)
            rail(("match", j), (x + end) * 0.5, Y(p), abs(end - x), gold, False, 0.035, 0.7)
        else:
            end = x
        rail(
            ("outer", j), x + (stop - x) * q / 2, Y(p), abs(stop - x) * q, gold, False, 0.041, 0.72
        )
    if t > 21.91 and t < 25.94:
        q = e(t, 21.91, 23.29) * (1 - e(t, 25.45, 25.94))
        bracket("rise", -0.82, Y(25), Y(25) + q * 2.14, amber, 0.88)
    if r > 0.001:
        candle(
            10,
            0,
            Y(25),
            Y(25.4),
            Y(26),
            Y(24.6),
            r * 2.28,
            -0.48 + 0.38 * e(t, 28.22, 31.34) - 0.18 * e(t, 31.65, 34.45),
            0.07,
        )
