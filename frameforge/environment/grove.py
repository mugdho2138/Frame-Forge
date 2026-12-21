"""Layered woodland with reusable static geometry, boardwalk and moss banks."""

from frameforge.core.engine import StaticSet, Stage, T, V, sin, cos, pi, I
from frameforge.environment.harbor import crag
from frameforge.environment.worlds import block
from random import Random
from functools import lru_cache


@lru_cache(4)
def woodland(seed):
    s = Stage()
    r = Random(seed)
    f = r.uniform

    def b(*args):
        block(s, *args)

    b(0, -0.99, 0, 65, 0.55, 65, "253835")
    b(0, 8, -31, 81, 125, 1, "476382", -100)
    for k in (-1, 1):
        b(k * 29, 8, 0, 1, 125, 80, "476382", -100)
    leaves = Random(713 + seed)

    def spray(x, y, z, w, h, d, color):
        # Angled clusters and thin outer leaves replace solid canopy slabs.
        g = leaves.uniform
        for j in range(6):
            m = T(
                x + g(-0.51, 0.51) * w,
                y + g(-0.23, 0.23),
                z + g(-0.43, 0.43) * d,
                g(-0.49, 0.49),
                g(-1.56, 1.56),
                g(-0.54, 0.54),
            )
            s.box(
                m,
                (0, 0, 0),
                (w * g(0.23, 0.69), 0.047 + h * 0.18, d * g(0.22, 0.59)),
                color,
                -14,
            )
        if abs(x) < 5 and z > -15:
            for j in range(8):
                m = T(
                    x + g(-0.65, 0.65) * w,
                    y + g(-0.36, 0.19),
                    z + g(-0.54, 0.54) * d,
                    g(-1, 1),
                    g(-3, 3),
                    g(-1.2, 1.2),
                )
                s.box(
                    m,
                    (0, 0, 0),
                    (0.126, 0.026, 0.278),
                    leaves.choice(["4b692d", "76863e", "244230", "3e6339"]),
                    -14,
                )

    for i in range(-19, 51):
        z = -0.459 * i
        b(
            0,
            -0.105,
            z,
            3.89 + f(-0.04, 0.039),
            0.21,
            0.452,
            r.choice(["76462e", "996042", "84543d", "805335"]),
            -11,
        )
        for k in (-1, 1):
            b(k * 1.53, 0.005, z, 0.061, 0.012, 0.064, "392e30")
            for j in range(2):
                b(
                    k * f(0.39, 1.53),
                    0.002,
                    z + f(-0.2, 0.2),
                    f(0.1, 0.52),
                    0.004,
                    0.009,
                    "5c3e30",
                )
    for k in (-1, 1):
        b(k * 1.72, -0.258, -7, 0.26, 0.29, 31, "35202a")
        for j in range(-3, 10):
            z = -2.3 * j + 0.63
            x = 1.84 * k
            b(x, 0.11, z, 0.218, 1.98, 0.214, "684331", -11)
            b(x, 1.086, z, 0.253, 0.094, 0.25, "b17d46")
            for y in [0.84, 0.91, 0.98]:
                b(x, y, z, 0.233, 0.049, 0.233, "ba9265")
            for i in range(8):

                def point(n):
                    return V(x, 0.9 - 0.19 * sin(n * pi / 8), z - 2.3 * n / 8)

                s.bar(point(i), point(i + 1), 0.059, "b39467")
        for j in range(67):
            z = f(-21, 7)
            x = k * f(2.91, 9.8)
            h = f(0.63, 1.97)
            crag(s, x, -0.87, z, f(0.59, 1.01), h, 0.88, j + seed, True)
            for m in range(5):
                b(
                    x + f(-0.39, 0.39),
                    h - 0.91,
                    z + f(-0.32, 0.32),
                    0.39,
                    0.15,
                    0.41,
                    r.choice(["425a24", "577927", "718327"]),
                )
        for j in range(53):
            x = k * f(3.32, 18)
            z = f(-26, 7)
            w = f(0.38, 1.42)
            trunk = T(x, 0, z, 0, f(-0.48, 0.48), f(-0.121, 0.121))
            s.box(trunk, (0, 6, 0), (w, 22, w), "47302b", -12)
            for i in range(7):
                a = 2 * pi * i / 7
                s.box(
                    trunk,
                    (cos(a) * w * 0.47, 2, sin(a) * w * 0.47),
                    (0.25, f(5, 11), 0.22),
                    r.choice(["422b23", "34242a", "62402c"]),
                    -12,
                )
                s.bar(
                    V(x, 1.76, z),
                    V(x + cos(a) * w * 1.45, -0.5, z + sin(a) * w * 1.45),
                    w * 0.32,
                    "392634",
                )
            for j in range(4):
                tip = V(x + f(-2.9, 2.9), f(4.4, 10), z + f(-2.2, 2.2))
                s.bar(V(x, tip[1] - 1.81, z), tip, 0.25, "4a3230")
                for i in range(7):
                    spray(
                        *(tip + V(f(-1, 1), f(-0.48, 0.48), f(-1, 1))),
                        f(0.76, 2),
                        f(0.29, 0.96),
                        1.27,
                        r.choice(["18423c", "315322", "578322", "2c5b37", "a6aa29"])
                    )
        for j in range(270):
            x = k * f(2.19, 4.68)
            z = f(-13, 6)
            h = f(0.38, 1.5)
            for i in range(5):
                m = T(x, -0.58, z, 0, i * 1.257, 0.37 + f(-0.26, 0.26))
                s.box(
                    m,
                    (0, h * 0.5, 0),
                    (0.076, h, 0.16),
                    r.choice(["244d34", "457132", "699436", "275148"]),
                )
            if j % 4 == 1:
                b(x, h * 0.5 - 0.58, z, 0.029, h, 0.031, "688a23")
                for i in range(4):
                    b(
                        x + 0.065 * cos(i * 1.57),
                        h - 0.58,
                        z + 0.065 * sin(i * 1.57),
                        0.085,
                        0.08,
                        0.081,
                        "ffb732" if j % 3 else "ff6b68",
                        0.45,
                    )
        for j in range(220):
            z = f(-12, 6)
            x = k * f(1.23, 1.88)
            s.box(
                T(x, 0.016, z, 0, f(-3, 3)),
                (0, 0, 0),
                (0.056, 0.018, 0.153),
                r.choice(["c17823", "a28826", "de8325", "72812b"]),
            )
    for j in range(19):
        x = f(-5, 5)
        z = f(-19, -6)
        y = f(5.8, 11)
        s.bar(V(4.5 if x > 0 else -4.5, 3.7, z), V(x, y, z), 0.31, "422832")
        for i in range(44):
            spray(
                x + f(-1.8, 1.8),
                y + f(-0.42, 0.66),
                z + f(-1.2, 1.2),
                f(0.25, 1.22),
                f(0.18, 0.54),
                0.56,
                r.choice(["194132", "254e3f", "74a125", "347037"]),
            )
    # Fern rosettes and twig forks at the edge of the walkway.
    for k in (-1, 1):
        for j in range(46):
            x = k * f(2.22, 3.69)
            z = f(-11, 5)
            y = f(-0.41, 0.016)
            s.bar(V(x, -0.78, z), V(x, y, z), 0.054, "344c2e")
            for i in range(6):
                m = T(x, y, z, 0, 1.047 * i + j, 0.74)
                for a in range(4):
                    s.box(
                        m @ T(0, 0.14 * a, 0, 0, 0, 0.24 * a),
                        (0, 0.077, 0),
                        (0.081, 0.215, 0.21 - 0.034 * a),
                        r.choice(["425523", "688342", "244c35"]),
                        -14,
                    )
        for j in range(11):
            x = k * f(3.5, 5.3)
            z = f(-15, -2)
            y = f(4.9, 8.8)
            start = V(x, y - 1.82, z)
            s.bar(V(x, -0.75, z), start, 0.45, "382d2b", g=-12)
            for i in range(4):
                tip = V(x - k * f(0.81, 3.1), y + f(-0.4, 0.58), z + f(-1.5, 1.5))
                s.bar(start, tip, 0.109, "3c2c21", g=-12)
                for a in range(4):
                    spray(
                        *(tip + V(f(-0.38, 0.38), f(-0.38, 0.38), f(-0.38, 0.38))),
                        0.74,
                        0.34,
                        0.92,
                        r.choice(["335935", "60753b", "4d7538"])
                    )
    for i in range(85):
        x = f(-9, 9)
        z = f(-22, -6)
        y = f(10.5, 15.2)
        for j in range(6):
            spray(
                x + f(-1, 1),
                y + f(-0.58, 0.58),
                z + f(-1, 1),
                1.53,
                0.62,
                1.36,
                r.choice(["235342", "3e5a32", "2f4529"]),
            )
    return StaticSet(s.data)


def grove(t, seed=21):
    s = Stage()
    s.fixed = woodland(seed)
    s.spots = []
    s.t = t
    s.amb = 0.63
    s.tint = (0.94, 0.91, 1.15)
    s.haze = (0.057, 0.116, 0.129, 0.071)
    s.exp = 1.02
    s.film = 1.0
    return s
