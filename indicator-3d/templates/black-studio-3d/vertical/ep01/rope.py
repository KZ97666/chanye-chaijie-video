from studio import *
from story import *


def winchline():
    a = []
    for j in range(3):
        pts = [
            (
                0.046 * cos(k * 0.42 + 2 * pi * j / 3),
                k * 0.018 - 4.698,
                0.046 * sin(k * 0.42 + 2 * pi * j / 3),
            )
            for k in range(523)
        ]
        a.append(curve(pts, 0.041, gold if j != 1 else sil))
    return pack(a)


def collar():
    a = [orb((0, 0, 0), 0.267, gold), cyl("芯", (0, 0, 0), 0.161, 0.77, gold)]
    for j in (-1, 1):
        a.append(cyl("铜环", (0, 0.301 * j, 0), 0.18, 0.06, bronze))
        a.append(cyl("金丝", (0, 0.367 * j, 0), 0.175, 0.032, amber))
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.269,
            minor_radius=0.036,
            major_segments=48,
            minor_segments=10,
            rotation=(pi / 2 + 0.47 * j, 0, 0),
        )
        a.append(finish(bpy.context.object, amber if j == 1 else gold))
    return pack(a)


def draw(t):
    op, cl, hi, lo = [Y(v) for v in (25, 25.4, 26, 24.6)]
    if t < 68.61:
        u = e(t, 66.88, 68.61)
        candle(0, 0, op, cl, hi, lo, 2.52 * (1 - u), -0.52 + 0.35 * e(t, 64.68, 66.1))
        for j, (a, b) in enumerate([(op, lo), (cl, hi)]):
            q = e(t, 65.1 + j * 0.41, 65.93 + j * 0.41)
            rail(j, 0, (a + b) * 0.5, abs(a - b) * q, gold, True, 0.18, 0.44)
            dot(j, 0, a + (b - a) * q, 0.115, amber)
        return
    k = e(t, 74.55, 76.68)
    off = e(t, 91.95, 93.65)
    x = 0.48 - 2.19 * k - 5.8 * off
    V = Y(tug(t))
    sc = 1.28 - 0.56 * k
    for j, side in enumerate([1, -1]):
        wx = x - sc
        wy = side * (4.17 + k * 0.34)
        wheel(j, wx, wy, sc, -V / sc)
        if j == 0:
            rail(j, wx - 1.11 * sc, 0, 8.35 + 0.68 * k, dark, True, 0.36, -1.23)
        rail(("w", j), wx - 1.11 * sc, wy, 2.48 * sc, bronze, False, 0.155, -0.91)
        dot(("screw", j), wx, wy, 0.132, sil, 0.13)
        rail(
            ("flag", j), wx + 1.52 * sc, wy, 0.94 * sc, ruby if not j else jade, False, 0.135, 0.04
        )
    put(item("wire", winchline), x, 0, 0.01, 1.1, 0.889 + k * 0.076, 1.1, V * 4.4)
    put(
        item("knot", collar),
        x,
        V,
        0.26,
        1.66 - 0.7 * k,
        1.66 - 0.7 * k,
        1.66 - 0.7 * k,
        V * 1.6 + t * 0.28,
    )
    if t < 76.54:
        return
    # projected from live prices
    z = 1.34 * (1 - off)
    O = op
    v0 = min(V, op, lo if t > 82.66 else op)
    v1 = max(V, op, hi if t > 87.93 else op)
    for j, (v, start) in enumerate([(op, 78.79), (lo, 83.66), (hi, 87.93), (cl, 90.88)]):
        if t > start:
            if j == 3 and 97.98 <= t < 101.18:
                v = at(t, [(97.98, cl), (98.85, 0.02), (100.01, 2.76), (101.18, cl)])
            w = 4.66 * e(t, start, start + 0.56)
            rail(("record", j), 0.17, v, w, gold if j in (1, 2) else sil, z=-0.73)
            dot(("record", j), 2.52, v, 0.073, gold if j in (1, 2) else sil)
    if t < 93.4:
        q = e(t, 76.6, 77.64) * (1 - e(t, 91.95, 93.4))
        rail(8, -0.165, V, 3.05 * q, amber, z=-0.18)
        dot(8, z, V, 0.115, amber)
    if t < 93.48:
        candle(0, z, O, V, v1, v0, 1.42 + 0.86 * off, 0, 0, sil, True)
        if t >= 81:
            for j, side in enumerate((-1, 1)):
                rail(("body", j), z + side * 0.595, (O + V) / 2, abs(V - O), sil, True, 0.031)
            rail("base", z, O, 1.19, sil)
            rail("end", z, V, 1.19, sil)
    else:
        width = e(t, 93.48, 95.65)
        ce = at(t, [(97.98, cl), (98.85, 0.02), (100.01, 2.76), (101.18, cl)])
        candle(
            1,
            0,
            op,
            ce,
            hi,
            lo,
            2.28 * max(0.075, width),
            -0.32 + 0.2 * e(t, 94, 97) - 0.16 * e(t, 98, 101),
        )
        if 96.39 < t < 101.18:
            bracket(1, -1.76, op, ce, ruby)
