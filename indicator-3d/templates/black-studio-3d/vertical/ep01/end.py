from studio import *
from story import *


def draw(t):
    if t < 260.62:
        k = e(t, 245.82, 247.66)
        sc = 1 - 0.55 * k
        z = 2.5 * k
        spread = e(t, 239.13, 240.32)
        for j in range(2):
            x = 2.16 * (j * 2 - 1) * spread
            candle(
                j,
                x,
                Y(25) * sc + z,
                Y(25.4) * sc + z,
                Y(26) * sc + z,
                Y(24.6) * sc + z,
                2.24 * sc,
                -0.34
                + 0.23 * e(t, 240.16, 241.82)
                - 0.23 * e(t, 247.16, 249.73)
                + 0.16 * e(t, 257.24, 259.74),
                -0.95 * j * (1 - spread),
            )
            rail(j, x, -3.24, 2.9 * k, dark, False, 0.073, 0)
            a = e(t, 252.81, 254.05) if j else e(t, 249.75, 250.54)
            if a > 0:
                h = (4.08 if j else 0.204) * a
                candle(
                    8 + j,
                    x,
                    -3.24,
                    -3.24 + h,
                    -3.24,
                    -3.24,
                    1.48,
                    -0.23 + 0.13 * e(t, 254.52, 256.89),
                    0,
                    red,
                )
        for j, (p, st) in enumerate([(25, 241.39), (25.4, 242.29), (26, 243.53), (24.6, 244.27)]):
            q = e(t, st, st + 0.46) * (1 - e(t, 245.45, 246))
            if t > 257.18 and j < 2:
                q = e(t, 257.18 + j * 0.28, 258.27 + j * 0.28)
            if q > 0:
                y = Y(p) * sc + z
                rail(21 + j, 0, y, 4.32 * q, gold, False, 0.038, 0.86)
                for s in (-1, 1):
                    dot((j, s), s * 2.16, y, 0.101 * q, amber, 0.89)
        if t > 254.47:
            n = 20 * e(t, 254.48, 256.19)
            for j in range(20):
                k = sat(n - j)
                if k > 0:
                    rail(
                        40 + j,
                        2.16,
                        -3.24 + 0.204 * (j + 1),
                        1.31 * k,
                        gold if (j + 1) % 5 == 0 else bronze,
                        False,
                        0.021,
                        0.63,
                    )
        return
    rail(3, 0, -3.44, 9.24, gold)
    for j, v in enumerate([0.72, 1.29, 1.65, 1.11, 2.01, 2.74, 2.19, 3.04, 3.92]):
        x = (j - 4) * 0.946
        s = [1, -1, 1, -1, -1, 1, 1, -1, 1][j]
        u = e(t, 260.61 + j * 0.238, 261.23 + j * 0.238)
        if u > 0.001:
            h = [0.6, 1.16, 0.85, 0.58, 0.44, 1, 0.78, 0.85, 1.09][j] * u
            pro = 0.43 + (0.20 * j) + 0.32 * sin(j * 2.67)
            candle(
                40 + j,
                x,
                pro,
                pro + s * h,
                max(pro, pro + s * h) + 0.4,
                min(pro, pro + s * h) - 0.28,
                0.573 * u,
                -0.24,
            )
            a = (v * 0.772) * u
            candle(
                50 + j,
                x,
                -3.44,
                -3.44 + a,
                0,
                0,
                0.621,
                -0.34 + 0.19 * e(t, 263.26, 266.4),
                0,
                red if s == 1 else green,
            )
            q = e(t, 263.35 + 0.24 * j, 263.87 + 0.24 * j)
            if q > 0:
                dot(j + 40, x, -3.44 + a, 0.065 * q, amber, 0.6)
