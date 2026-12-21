"""Milo, the Voxfinch lead: chunky swept hair, navy coat, red scarf and gold pin.

A static hero model for stills, logos and key art. Local units: the head is
1.2 wide and centred on the origin, +Z is forward and the boots end near -4.4.
"""

import numpy as np
from math import pi
from frameforge.core.engine import *
from frameforge.core.modeling import *


def shade(c, k):
    return "%02x%02x%02x" % tuple(np.clip(np.array(list(bytes.fromhex(c))) * k, 0, 255).astype(int))


def bx(b, p, d, c, m=I, r=(0, 0, 0), bev=0.03, **k):
    """Bevelled box at p with size d, rotated by r inside frame m."""
    b.box(V(0, 0, 0), V(*d), c, bevel=bev, m=m @ T(*p, *r), **k)


def head():
    b = Build()
    r = np.random.default_rng(12)
    s, sd = "d2905f", "a9663f"
    H = ["14101a", "1c1722", "262030", "332a40"]
    bx(b, (0, 0, 0), (1.2, 1.12, 1.08), s, bev=0.028, rough=0.6)
    n = 10  # quiet pixel variation in the skin
    for i in range(n):
        for j in range(n):
            k = r.uniform(0.955, 1.045)
            x, y = (i - 4.5) * 0.115, (j - 4.5) * 0.106
            bx(b, (x, y, 0.5385), (0.1155, 0.1065, 0.006), shade(s, k), bev=0.0005, rough=0.6)
            for q in (-1, 1):
                bx(
                    b,
                    (q * 0.5985, y, x * 0.89),
                    (0.006, 0.1065, 0.103),
                    shade(s, r.uniform(0.955, 1.045)),
                    bev=0.0005,
                    rough=0.6,
                )
    for q in (-1, 1):
        bx(b, (q * 0.645, -0.10, -0.02), (0.11, 0.27, 0.20), s, bev=0.022)
        bx(b, (q * 0.705, -0.09, 0.0), (0.022, 0.15, 0.10), sd, bev=0.008)
        e = T(q * 0.295, -0.085, 0.545)
        bx(b, (0, 0, 0.012), (0.285, 0.262, 0.036), "f3ebdf", m=e, bev=0.008, rough=0.35)
        i = e @ T(-q * 0.018 + 0.004, 0.002, 0.036)
        bx(b, (0, 0, 0), (0.128, 0.190, 0.020), "120b14", m=i, bev=0.004, rough=0.2)
        bx(b, (0, -0.062, 0.010), (0.104, 0.064, 0.014), "19b6c9", m=i, bev=0.003, rough=0.2)
        bx(b, (0, -0.080, 0.013), (0.104, 0.024, 0.012), "6fe3ea", m=i, bev=0.002, rough=0.2)
        b.box(
            V(-0.022, 0.050, 0.012),
            V(0.050, 0.052, 0.012),
            "ffffff",
            m=i,
            kind=GLOW,
            extra=0.55,
            bevel=0.003,
        )
        bx(b, (0, 0.138, 0.024), (0.298, 0.028, 0.050), "1d1118", m=e, bev=0.005)
        bx(
            b,
            (q * 0.300, 0.128, 0.560),
            (0.325, 0.056, 0.056),
            "2b161a",
            r=(0, 0, q * 0.15),
            bev=0.007,
        )
    for k in range(-4, 5):  # small stepped smile
        u = k / 4
        bx(
            b,
            (0.0 + k * 0.033, -0.372 + 0.070 * abs(u) ** 1.7 + 0.010 * u, 0.546),
            (0.0365, 0.050, 0.020),
            "3a1218",
            bev=0.0005,
        )
    bx(b, (0, -0.425, 0.541), (0.12, 0.014, 0.008), sd, bev=0.002)

    # hair: solid cap, then big swept slabs
    def slab(x, y0, y1, w, z, c, lean=-0.22, d=0.15, tip=0.0):
        y0 += 0.085
        y1 += 0.045
        bx(
            b,
            (x, (y0 + y1) / 2, z),
            (w, y1 - y0, d),
            c,
            r=(-0.05 + tip, 0, lean),
            bev=0.012,
            rough=0.42,
        )

    bx(b, (0, 0.55, -0.05), (1.27, 0.34, 1.14), H[0], bev=0.02)
    bx(b, (0.05, 0.74, -0.05), (1.02, 0.16, 0.98), H[2], r=(0, 0, 0.02), bev=0.02, rough=0.45)
    bx(b, (0, 0.06, -0.52), (1.26, 1.12, 0.16), H[0], bev=0.02)
    for i, (x, y0, y1, w, z, c) in enumerate(
        (
            (-0.545, 0.20, 0.70, 0.27, 0.585, H[1]),
            (-0.335, 0.275, 0.74, 0.19, 0.605, H[3]),
            (-0.165, 0.215, 0.76, 0.235, 0.620, H[2]),
            (0.075, 0.095, 0.84, 0.245, 0.650, H[2]),
            (0.315, 0.315, 0.83, 0.235, 0.625, H[3]),
            (0.475, 0.255, 0.69, 0.205, 0.600, H[2]),
            (0.605, 0.130, 0.62, 0.215, 0.575, H[1]),
        )
    ):
        slab(x, y0, y1, w, z, c)
        for g in (-0.27, 0.24):
            slab(
                x + g * w, y0 + 0.012, y1 - 0.015, 0.007, z + 0.0735, shade(c, 0.70), d=0.006
            )  # fine strand lines
    slab(-0.235, 0.30, 0.775, 0.100, 0.700, "dda112", d=0.05)
    slab(-0.335, 0.42, 0.775, 0.050, 0.690, "dd4f16", d=0.05)
    for q in (-1, 1):
        for i, (z, y0, y1, w, c) in enumerate(
            (
                (0.40, 0.18, 0.72, 0.27, H[2]),
                (0.14, 0.12, 0.78, 0.28, H[1]),
                (-0.13, 0.16, 0.74, 0.28, H[2]),
                (-0.39, 0.06, 0.70, 0.28, H[1]),
            )
        ):
            bx(
                b,
                (q * (0.645 + 0.012 * (i % 2)), (y0 + y1) / 2, z),
                (0.10, y1 - y0, w),
                c,
                r=(q * 0.02 - 0.10, 0, q * 0.04),
                bev=0.012,
                rough=0.42,
            )
        bx(b, (q * 0.612, 0.10, 0.415), (0.05, 0.44, 0.155), H[0], bev=0.010, rough=0.6)
        bx(b, (q * 0.606, 0.02, -0.31), (0.05, 0.52, 0.34), H[0], bev=0.010, rough=0.6)
    for i in range(5):  # crown slabs swept to the side
        for j in range(3):
            bx(
                b,
                (
                    -0.46 + i * 0.235,
                    0.775 + 0.035 * r.uniform(-1, 1) + 0.02 * (2 - abs(i - 2)),
                    0.30 - j * 0.34,
                ),
                (0.235, 0.12, 0.35),
                H[1 + (i + j) % 3],
                r=(-0.05, 0, -0.10 + r.uniform(-0.05, 0.05)),
                bev=0.012,
                rough=0.42,
            )
    for i in range(5):
        for v in range(2):
            bx(
                b,
                ((i - 2) * 0.25, 0.40 - v * 0.52, -0.625),
                (0.25, 0.56, 0.08),
                H[(i + v) % 3],
                r=(0.03, 0, -0.06),
                bev=0.012,
                rough=0.45,
            )
    return b.mesh()


def body():
    b = Build()
    N, ND, NL, G, RD = "17233f", "0f182c", "22335a", "d9a42c", "c4121a"
    gold = lambda p, d, rot=(0, 0, 0), m=I: b.box(
        V(0, 0, 0), V(*d), G, m=m @ T(*p, *rot), kind=METAL, rough=0.36, bevel=0.006
    )

    def seam(p0, p1, m=I, c="41588c"):  # stitched line
        p0, p1 = np.array(p0, float), np.array(p1, float)
        L = np.hypot(*(p1 - p0)[:2])
        a = np.arctan2(*(p1 - p0)[:2][::-1])
        n = max(2, int(L / 0.052))
        for k in range(n):
            bx(
                b,
                p0 + (p1 - p0) * (k + 0.5) / n,
                (0.030, 0.008, 0.006),
                c,
                m=m,
                r=(0, 0, a),
                bev=0.001,
                rough=0.9,
            )

    bx(b, (0, -0.68, 0), (0.50, 0.38, 0.46), "a9663f", bev=0.03)
    bx(b, (0, -1.62, 0), (1.10, 1.74, 0.60), "0a0d17", bev=0.03, rough=0.9)
    for k in range(9):
        bx(b, (0, -1.10 - k * 0.13, 0.302), (0.42, 0.012, 0.010), "1a2134", bev=0.002)
    for q in (-1, 1):
        bx(b, (q * 0.385, -1.62, 0.06), (0.40, 1.72, 0.66), N, bev=0.028, rough=0.8)
        bx(
            b,
            (q * 0.30, -2.62, 0.06),
            (0.52, 0.80, 0.70),
            ND,
            r=(0, 0, q * 0.03),
            bev=0.03,
            rough=0.8,
        )
        h = 1.02 if q < 0 else 0.74
        L = T(q * 0.245, -1.46, 0.420, 0, 0, q * 0.30) @ T(0, (1.02 - h) / 2, 0)
        bx(b, (0, 0, 0), (0.20, h, 0.06), NL, m=L, bev=0.012, rough=0.75)
        gold((-q * 0.062, 0, 0.034), (0.030, h - 0.02, 0.014), m=L)
        seam((q * 0.070, 0.03 - h / 2, 0.032), (q * 0.070, h / 2 - 0.03, 0.032), L)
        seam((q * 0.555, -2.40, 0.393), (q * 0.555, -0.92, 0.393))
        a = T(q * 0.765, -1.02, 0, 0, 0, q * 0.085)  # sleeve hangs from the shoulder
        bx(b, (0, -0.60, 0), (0.40, 1.36, 0.56), N, m=a, bev=0.030, rough=0.8)
        bx(
            b,
            (0, 0.005, 0),
            (0.47, 0.20, 0.64),
            NL,
            m=a,
            r=(0, 0, -q * 0.18),
            bev=0.022,
            rough=0.75,
        )
        gold((0, 0.020, 0.322), (0.47, 0.050, 0.012), (0, 0, -q * 0.18), a)
        gold((q * 0.236, 0.020 - 0.042, 0), (0.012, 0.050, 0.64), (0, 0, -q * 0.18), a)
        bx(
            b,
            (-q * 0.03, 0.150, -0.01),
            (0.34, 0.14, 0.50),
            N,
            m=a,
            r=(0, 0, -q * 0.24),
            bev=0.022,
            rough=0.8,
        )
        for k in range(3):
            bx(
                b,
                (0, -0.52 - k * 0.20, 0.283),
                (0.30, 0.012, 0.006),
                ND,
                m=a,
                r=(0, 0, q * 0.10),
                bev=0.001,
            )
        bx(b, (0, -1.27, 0), (0.45, 0.26, 0.62), NL, m=a, bev=0.022, rough=0.75)
        [gold((0, y, 0.312), (0.45, 0.034, 0.012), m=a) for y in (-1.185, -1.355)]
        [gold((q * 0.227, y, 0), (0.012, 0.034, 0.62), m=a) for y in (-1.185, -1.355)]
        bx(b, (0, -1.52, 0.02), (0.33, 0.32, 0.38), "3b2418", m=a, bev=0.04, rough=0.55)
        bx(
            b,
            (q * 0.44, -0.745, 0.10),
            (0.28, 0.30, 0.62),
            N,
            r=(0.05, -q * 0.10, -q * 0.42),
            bev=0.022,
            rough=0.8,
        )  # stand-up collar
        gold((q * 0.525, -0.625, 0.12), (0.030, 0.030, 0.62), (0.05, -q * 0.10, -q * 0.42))
    bx(b, (0, -0.72, -0.30), (0.96, 0.34, 0.14), N, bev=0.022, rough=0.8)
    bx(b, (0, -2.26, 0.02), (1.20, 0.15, 0.74), "4a2b1a", bev=0.02, rough=0.5)
    gold((0, -2.26, 0.400), (0.22, 0.19, 0.04))
    bx(b, (0, -2.26, 0.420), (0.12, 0.10, 0.03), "2a1810", bev=0.006)

    # red scarf: broad folded bands with woven rows
    def band(p, d, rot, c):
        m = T(*p, *rot)
        bx(b, (0, 0, 0), d, c, m=m, bev=0.022, rough=0.85)
        n = max(2, int(d[1] / 0.034))
        for k in range(1, n):
            bx(
                b,
                (0, -d[1] / 2 + d[1] * k / n, d[2] / 2),
                (d[0] * 0.965, 0.006, 0.005),
                shade(c, 0.80),
                m=m,
                bev=0.001,
                rough=0.95,
            )

    band((0, -0.700, -0.02), (0.98, 0.22, 0.84), (0, 0, -0.05), "a50e16")
    band((0.02, -0.745, 0.10), (0.99, 0.24, 0.80), (0.03, 0, -0.09), RD)
    band((0.10, -1.000, 0.20), (0.76, 0.17, 0.64), (0.02, 0, -0.14), "9c0c14")
    band((-0.03, -0.905, 0.24), (0.95, 0.18, 0.68), (0.02, 0, 0.10), "d81a1a")
    t = T(0.235, -1.38, 0.555, -0.03, 0, 0.13)
    band_c = "c4121a"
    bx(b, (0, 0, 0), (0.27, 0.78, 0.07), band_c, m=t, bev=0.018, rough=0.85)
    for k in range(-3, 4):
        bx(
            b,
            (k * 0.034, 0, 0.035),
            (0.006, 0.76, 0.005),
            shade(band_c, 0.80),
            m=t,
            bev=0.001,
            rough=0.95,
        )
    gold((0, -0.26, 0.040), (0.275, 0.050, 0.016), m=t)
    [
        bx(
            b,
            (-0.115 + k * 0.0385, -0.43, 0),
            (0.026, 0.11, 0.050),
            shade(band_c, (0.85, 1.05)[k % 2]),
            m=t,
            bev=0.006,
            rough=0.9,
        )
        for k in range(7)
    ]
    p = T(0.175, -0.985, 0.615, 0, 0, pi / 4)  # diamond pin
    bx(b, (0, 0, 0), (0.200, 0.200, 0.04), "1b0d18", m=p, bev=0.010, rough=0.4)
    b.box(V(0, 0, 0.018), V(0.158, 0.158, 0.03), "f0bd2a", m=p, kind=METAL, rough=0.28, bevel=0.010)
    bx(b, (0, 0, 0.034), (0.098, 0.098, 0.016), "7a1410", m=p, bev=0.005, rough=0.3)
    b.box(V(0, 0, 0.046), V(0.062, 0.062, 0.020), "fff0c0", m=p, kind=GLOW, extra=0.5, bevel=0.010)
    return b.mesh()


def legs():
    lg = Build()
    for q in (-1, 1):
        bx(lg, (q * 0.27, -3.45, 0.02), (0.46, 1.30, 0.54), "141c30", bev=0.03, rough=0.85)
        bx(lg, (q * 0.27, -3.98, 0.03), (0.52, 0.90, 0.62), "3b2418", bev=0.04, rough=0.5)
        bx(lg, (q * 0.27, -3.56, 0.03), (0.56, 0.13, 0.66), "54331f", bev=0.02, rough=0.5)
        lg.box(
            V(0, 0, 0),
            V(0.14, 0.10, 0.03),
            "d9a42c",
            m=T(q * 0.27, -3.56, 0.375),
            kind=METAL,
            rough=0.36,
            bevel=0.008,
        )
        for y in (-3.12, -3.26):
            bx(lg, (q * 0.27, y, 0.292), (0.36, 0.012, 0.006), "0c1220", bev=0.001)
    return lg.mesh()


_mesh = {}


def draw(stage, m, turn=(0, 0, 0), full=True):
    """Draw Milo with frame m. turn is head pitch, yaw and roll about the neck."""
    for name, make in (("body", body), ("legs", legs), ("head", head)):
        if name == "legs" and not full:
            continue
        if name not in _mesh:
            _mesh[name] = make()
        k = m @ T(0, -0.52, 0) @ T(0, 0, 0, *turn) @ T(0, 0.52, 0) if name == "head" else m
        stage.draw(_mesh[name], k)
