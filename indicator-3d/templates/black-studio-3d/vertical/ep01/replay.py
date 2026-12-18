from studio import *
from story import *


def draw(t):
    for j in range(2):
        st = 163.88 + 7.9 * j
        if t < st:
            continue
        sign = 1 - 2 * j
        x = sign * (-2.12 if j else -2.12 * e(t, 170.8, 172.06))
        price = (
            at(
                t,
                [
                    (st, 2.22),
                    (st + 0.73, 3.13),
                    (st + 1.6, 2.44),
                    (st + 2.18, 2.75),
                    (st + 4.38, 2.75),
                    (st + 5.88, -3.22),
                    (st + 7.35, 2.75),
                ],
            )
            if not j
            else at(
                t,
                [
                    (st, 2.22),
                    (st + 0.6, 3.13),
                    (st + 1, 2.75),
                    (st + 1.92, 2.75),
                    (st + 3.68, -3.22),
                    (st + 5.1, 2.75),
                ],
            )
        )
        p = sign * price
        l = (
            -3.22 + (5.44 * (1 - e(t, st + 0.98, st + 3.46)))
            if not j
            else 2.22 - 5.44 * e(t, st + 0.56, st + 1.83)
        )
        # preserve both extremes while tracing the path on the existing wick
        candle(
            j,
            x,
            sign * 2.22,
            sign * min(3.13, max(2.22, price)),
            max(sign * 2.22, p, sign * l, sign * 3.13),
            min(sign * 2.22, p, sign * l, sign * 3.13),
            2.02,
            -0.24 * sign,
            0,
            red if not j else green,
        )
        if l < 2.22:
            rail(j, x, sign * (2.22 + l) / 2, 2.22 - l, gold, True, 0.145, 0.27)
        dot(j, x, p, 0.171, amber, 0.81)
