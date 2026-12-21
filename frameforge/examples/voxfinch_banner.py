"""Voxfinch channel banner: a moonlit block city, 2560 x 1440.

    python -m frameforge.examples.voxfinch_banner banner.png --review crops.jpg

The name, tagline and character sit inside YouTube's all-devices area
(x 507-2053, y 508-931); the full width of that strip is the desktop view.
"""

import argparse
import time
from math import *
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter, map_coordinates
from frameforge.characters import dog, milo
from frameforge.core.cinematic import NIGHT, Film
from frameforge.core.engine import *
from frameforge.core.modeling import *
from frameforge.environment import aircraft

FONT = Path(__file__).resolve().parents[2] / "fonts/Montserrat_700Bold.ttf"
SAFE = 507, 508, 2053, 931
F = dict(
    V=["110011"] * 5 + ["011110", "001100"],
    O=["011110"] + ["110011"] * 5 + ["011110"],
    X=["110011", "110011", "011110", "001100", "011110", "110011", "110011"],
    F=["111111", "110000", "110000", "111110", "110000", "110000", "110000"],
    I=["1111", "0110", "0110", "0110", "0110", "0110", "1111"],
    N=["110011", "111011", "111011", "111111", "110111", "110111", "110011"],
    C=["011110", "110011", "110000", "110000", "110000", "110011", "011110"],
    H=["110011"] * 3 + ["111111"] + ["110011"] * 3,
)
W, H = 2560, 1440
f = 1880.0
hc = 1.10
Z0 = 52.0


def at(px, d):
    return -(px - W / 2) / f * d


def P(px, py, d):
    return V(at(px, d), hc + (HY - py) / f * d, Z0 + d)


def hexes(c):
    return np.array([rgb(x) for x in c])


class Blocks:
    def __init__(s):
        s.r = []

    def add(s, c, d, col, g=0.0, yaw=0.0):
        c = np.atleast_2d(np.asarray(c, float))
        n = len(c)
        o = np.zeros((n, 19))
        y = np.broadcast_to(yaw, n)
        o[:, 0], o[:, 2], o[:, 5], o[:, 8], o[:, 10] = (
            np.cos(y),
            np.sin(y),
            1,
            -np.sin(y),
            np.cos(y),
        )
        o[:, 3], o[:, 7], o[:, 11] = c.T
        o[:, 12:15] = d
        o[:, 15:18] = rgb(col) if isinstance(col, str) else col
        o[:, 18] = g
        s.r.append(o)


def ground(x, z):
    z_ = z
    d = np.abs(x - river(z))
    w = 7 + z * 0.030
    h = (
        -25
        + np.clip(d - w, 0, 12) * 0.22
        + np.clip((d - w - 14) / (26 + z * 0.22), 0, 1.6) ** 1.5 * (30 + z * 0.06)
        + 3.5 * noise(x, z, 17) * np.clip((d - w - 8) / 22, 0, 1)
    )
    return h, d - w


def hot(b, m, cols):
    a = np.linspace(-pi / 2, pi / 2, 22)
    R = 1.0
    for k in range(12):
        t = np.linspace(k * pi / 6, (k + 1) * pi / 6, 5)
        r = np.where(a < 0, np.cos(a) ** 0.75 * (1 - 0.0 * a), np.cos(a))
        r = np.maximum(r, 0.16 * (a < 0))
        y = np.where(a < 0, np.sin(a) * 1.28, np.sin(a))
        g = np.stack(
            [r[:, None] * np.cos(t), np.repeat(y[:, None], 5, 1), r[:, None] * np.sin(t)], 2
        )
        b.grid(
            g, cols[k % len(cols)], inside=np.zeros((22, 3)), m=m, rough=0.6, kind=VOX, extra=0.10
        )
    b.box(V(0, -1.72, 0), V(0.34, 0.26, 0.34), "5a3518", m=m, bevel=0.02)
    b.box(V(0, -1.50, 0), V(0.12, 0.05, 0.12), "ffb040", m=m, kind=GLOW, extra=5)
    for q in (-1, 1):
        for w in (-1, 1):
            b.tube(
                [
                    (m @ np.append(V(q * 0.15, -1.60, w * 0.15), 1))[:3],
                    (m @ np.append(V(q * 0.13, -1.24, w * 0.13), 1))[:3],
                ],
                0.012 * np.linalg.norm(m[:3, 0]),
                "3a2412",
                5,
            )


def island(B, p, s, seed):
    r = np.random.default_rng(seed)
    for i in range(-7, 8):
        for k in range(-6, 7):
            e = (i / 7.2) ** 2 + (k / 6.2) ** 2 + r.uniform(-0.10, 0.10)
            if e > 1:
                continue
            dep = (1 - e) ** 0.6 * r.uniform(5, 8.5)
            top = round((1 - e) * 2 * 1.0) / 2
            B.add(
                p + V(i, top - 0.3, k) * s,
                V(1, 0.7, 1) * s,
                hexes([r.choice(GREEN)])[0] * r.uniform(0.85, 1.15),
            )
            B.add(p + V(i, top - 0.65 - 0.5, k) * s, V(1, 1.0, 1) * s, "7a4e30")
            for t in range(int(dep)):
                B.add(
                    p + V(i, top - 1.6 - t, k) * s,
                    V(0.99, 0.99, 0.99) * s * (1 - 0.02 * t),
                    hexes([r.choice(["6b6470", "7d7480", "5a5462"])])[0] * r.uniform(0.85, 1.1),
                )
    for k in range(9):
        tree(
            B,
            p + V(r.uniform(-5, 5), 1.0, r.uniform(-4, 4)) * s,
            0.85 * s,
            WARM if r.random() < 0.5 else GREEN,
            seed + k,
        )
    house(B, p + V(0.5, 1.1, 0) * s, 0.5, 0.62 * s, seed)
    for t in range(26):
        B.add(
            p + V(-6.2 + 0.1 * sin(t), 0.3 - t * 0.75, -2.2) * s,
            V(0.9 - 0.012 * t, 0.8, 0.5) * s,
            hexes([("d8ecf5", "b9dcee")[t % 2]])[0],
            0.45 * (1 - t / 30),
        )


F["N"] = ["1100011", "1110011", "1111011", "1101111", "1100111", "1100011", "1100011"]
F["V"] = ["1100011", "1100011", "1100011", "0110110", "0110110", "0011100", "0001000"]
hc, HY, L = 1.20, 770, -25.1
rn = np.random.default_rng(77)
O = V(0, 0, Z0)
GREEN = ["2f6b3a", "3b7d42", "2a5c38", "4a8c48"]
PINE = ["1f4d3a", "27593f", "1a4236"]
WARM = ["3b7d42", "4a8c48", "2a6a50", "5b9a4a"]
STONE_ = ["6d7688", "7b8598", "5f687a", "858fa2"]


def cubes(B, c, d, pal, lo=0.82, hi=1.15, g=0.0, yaw=0.0):
    c = np.atleast_2d(c)
    B.add(
        c, d, hexes(pal)[rn.integers(0, len(pal), len(c))] * rn.uniform(lo, hi, (len(c), 1)), g, yaw
    )


def tree(B, p, s, pal, seed, fine=True):
    r = np.random.default_rng(seed)
    p = np.asarray(p, float)
    hh = r.uniform(1.6, 2.3) * s
    for k in range(5):
        B.add(
            p + V(0, hh * (k + 0.5) / 5, 0),
            (0.40 * s - 0.03 * k * s, hh / 5, 0.40 * s - 0.03 * k * s),
            hexes([("5a4030", "4c3427")[k % 2]])[0],
        )
    c = 0.34 * s if fine else 0.62 * s
    g = np.arange(-1.9 * s, 1.91 * s, c)
    X, Y, Z = [a.ravel() for a in np.meshgrid(g, g * 0.8, g)]
    lob = [(V(0, 0, 0), 1.25)] + [
        (r.normal(0, 1, 3) * V(0.62, 0.32, 0.62), r.uniform(0.62, 0.95)) for _ in range(5)
    ]
    P_ = np.stack([X, Y, Z], 1) / s
    d = np.min(
        [np.linalg.norm((P_ - a) * V(1, 1.15, 1), axis=1) / b for a, b in lob], 0
    ) + r.uniform(-0.13, 0.13, len(P_))
    k = (d < 1) & (d > 0.62)
    q = P_[k] * s
    n = len(q)
    top = np.clip(0.72 + 0.30 * q[:, 1:2] / s, 0.45, 1.25)
    B.add(
        p + V(0, hh + 0.85 * s, 0) + q,
        c * r.uniform(0.82, 1.12, (n, 1)).repeat(3, 1),
        hexes(pal)[r.integers(0, len(pal), n)] * r.uniform(0.78, 1.2, (n, 1)) * top,
    )


def pine(B, p, s, pal, seed, fine=True):
    r = np.random.default_rng(seed)
    p = np.asarray(p, float)
    B.add(p + V(0, 0.5 * s, 0), (0.3 * s, 1.1 * s, 0.3 * s), "4c3427")
    H_ = r.uniform(4.2, 5.4) * s
    n = 11 if fine else 6
    c = 0.34 * s if fine else 0.6 * s
    for k in range(n):
        u = k / n
        R_ = 1.55 * s * (1 - u) ** 0.9 * (1 if k % 2 else 0.74) + 0.12 * s
        g = np.arange(-R_, R_ + 0.01, c)
        X, Z = [a.ravel() for a in np.meshgrid(g, g)]
        e = np.abs(X) + np.abs(Z)
        m = (e < R_ * 1.38 + r.uniform(-0.2, 0.2, len(X)) * s) & (
            (np.hypot(X, Z) > R_ * 0.35) | (k == n - 1)
        )
        q = np.stack([X[m], -0.16 * np.hypot(X[m], Z[m]), Z[m]], 1)
        if len(q):
            B.add(
                p + V(0, 0.75 * s + H_ * u, 0) + q,
                (c * 1.02, c * 0.95, c * 1.02),
                hexes(pal)[r.integers(0, len(pal), len(q))]
                * r.uniform(0.78, 1.2, (len(q), 1))
                * (0.75 + 0.45 * np.hypot(X[m], Z[m])[:, None] / (R_ + 0.01)),
            )
    B.add(p + V(0, 0.75 * s + H_, 0), (0.22 * s, 0.6 * s, 0.22 * s), pal[0])


def house(B, p, yaw, s, seed, tall=1.0):
    r = np.random.default_rng(seed)
    c, si = cos(yaw), sin(yaw)
    p = np.asarray(p, float)

    def a(q, d, col, g=0.0):
        q = np.atleast_2d(np.asarray(q, float))
        w = np.stack([q[:, 0] * c + q[:, 2] * si, q[:, 1], -q[:, 0] * si + q[:, 2] * c], 1)
        B.add(
            p + w * s, np.asarray(d) * s, hexes([col])[0] if isinstance(col, str) else col, g, yaw
        )

    w, h, l = r.uniform(3.6, 5.0), r.uniform(2.8, 3.6) * tall, r.uniform(4.4, 6.0)
    wall = r.choice(["cdbd9f", "b9a88c", "c9b79a", "a9a6a8"])
    beam = "3b281e"
    a((0, h / 2, 0), (w, h, l), wall)
    n = 60
    f_ = r.integers(0, 4, n)
    u = r.uniform(-0.5, 0.5, n)
    y = r.uniform(0, 0.85, n)
    q = np.where(
        (f_ < 2)[:, None],
        np.stack([(f_ * 2 - 1) * w / 2, y, u * l], 1),
        np.stack([u * w, y, ((f_ - 2) * 2 - 1) * l / 2], 1),
    )
    a(q, (0.42, 0.30, 0.42), hexes(STONE_)[r.integers(0, 4, n)] * r.uniform(0.7, 1.0, (n, 1)))
    for y in ([0.95, h] if tall < 1.3 else [0.95, h / 2, h]):
        a((0, y, 0), (w + 0.16, 0.20, l + 0.16), beam)
    for x in (-1, 1):
        for z in np.linspace(-0.5, 0.5, 4):
            a((x * w / 2, h / 2, z * l), (0.22, h, 0.20), beam)
    for z in (-1, 1):
        for x in np.linspace(-0.5, 0.5, 3):
            a((x * w, h / 2, z * l / 2), (0.20, h, 0.22), beam)
    rc = r.choice(["34507e", "2b4470", "7a3530", "3e4c68", "6a2f34"])
    m = 8
    t = 0.46
    for k in range(m):
        ww = (w + 1.3) * (1 - k / m) + 0.1
        zz = np.arange(-(l + 1.1) / 2, (l + 1.1) / 2 + 0.01, 0.52)
        for x in (-1, 1):
            a(
                np.stack(
                    [np.full(len(zz), x * (ww / 2 - 0.26)), np.full(len(zz), h + 0.22 + t * k), zz],
                    1,
                ),
                (0.60, t * 1.04, 0.505),
                hexes([rc])[0] * r.uniform(0.72, 1.22, (len(zz), 1)),
            )
        a((0, h + 0.18 + t * k, 0), (max(0.1, ww - 0.5), t, l + 0.1), wall if k < m - 1 else beam)
    a((0, h + 0.22 + t * m, 0), (0.34, 0.22, l + 1.2), beam)
    cx, cz = w * 0.24, l * 0.24
    for k in range(7):
        a(
            (cx, h + 1.7 + 0.36 * k, cz),
            (0.72, 0.35, 0.72),
            hexes(["7c5148", "6a453f"])[k % 2] * r.uniform(0.85, 1.1),
        )
    a((cx, h + 4.25, cz), (0.88, 0.16, 0.88), "565d6c")
    sm = np.arange(0)
    a(
        np.stack(
            [cx + 0.28 * sm + 0.2 * np.sin(sm), h + 4.7 + 0.62 * sm, cz + 0.15 * np.cos(sm * 1.7)],
            1,
        ),
        (0.42 + 0.10 * sm)[:, None].repeat(3, 1),
        "8794ad",
        0.10,
    )
    on = lambda: r.random() < 0.82
    for lev in range(1 if tall < 1.3 else 2):
        yy = 1.85 + lev * h / 2
        for z in (-1, 1):
            for x in (-1, 1):
                g_ = 7.5 * r.uniform(0.6, 1.1) if on() else 0.02
                zz = z * (l / 2 + 0.06)
                a((x * w * 0.26, yy, zz), (0.84, 0.92, 0.08), "ffa23a" if g_ > 1 else "1a2436", g_)
                a((x * w * 0.26, yy, zz + z * 0.05), (0.09, 0.95, 0.08), beam)
                a((x * w * 0.26, yy, zz + z * 0.05), (0.86, 0.08, 0.08), beam)
                a((x * w * 0.26, yy - 0.56, zz + z * 0.12), (1.06, 0.16, 0.26), beam)
                a(
                    np.stack(
                        [
                            x * w * 0.26 + np.linspace(-0.38, 0.38, 4),
                            np.full(4, yy - 0.42),
                            np.full(4, zz + z * 0.14),
                        ],
                        1,
                    ),
                    (0.17, 0.16, 0.17),
                    hexes(["b8405a", "d9d2e4", "3b7d42", "c9a23e"])[r.permutation(4)],
                )
        for x in (-1, 1):
            for z in (-0.28, 0.28):
                g_ = 7 * r.uniform(0.6, 1.1) if on() else 0.02
                a(
                    (x * (w / 2 + 0.06), yy, z * l),
                    (0.08, 0.92, 0.84),
                    "ffa23a" if g_ > 1 else "1a2436",
                    g_,
                )
                a((x * (w / 2 + 0.11), yy, z * l), (0.08, 0.95, 0.09), beam)
                a((x * (w / 2 + 0.11), yy, z * l), (0.08, 0.08, 0.86), beam)
    for z in (-1, 1):
        a((0, 0.95, z * (l / 2 + 0.07)), (0.92, 1.75, 0.12), "4a2f20")
        a((0, 1.98, z * (l / 2 + 0.34)), (0.24, 0.28, 0.24), "ffb64a", 9.0)
        a((0, 0.10, z * (l / 2 + 0.5)), (1.3, 0.2, 0.8), "6d7688")
        a((0, 2.35, z * (l / 2 + 0.45)), (1.7, 0.12, 0.95), hexes([rc])[0] * 0.9)


def castle(B, p, s):
    def tw(x, z, w, h, roof=True, lit=5):
        ys = np.arange(0, h, 0.9)
        for y in ys:
            n = max(2, int(w / 0.9))
            g = np.linspace(-0.5, 0.5, n + 1) * w
            q = np.concatenate(
                [
                    np.stack([g, 0 * g + y, 0 * g - w / 2], 1),
                    np.stack([g, 0 * g + y, 0 * g + w / 2], 1),
                    np.stack([0 * g - w / 2, 0 * g + y, g], 1),
                    np.stack([0 * g + w / 2, 0 * g + y, g], 1),
                ]
            )
            cubes(
                B, p + (q + V(x, 0.45, z)) * s, (0.93 * s, 0.93 * s, 0.93 * s), STONE_, 0.75, 1.12
            )
        B.add(p + V(x, h / 2, z) * s, V(w - 0.3, h, w - 0.3) * s, "5f687a")
        g = np.arange(-w / 2 - 0.4, w / 2 + 0.41, 1.1)
        for sg in (-1, 1):
            B.add(
                p
                + (np.stack([g, 0 * g + h + 0.6, 0 * g + sg * (w / 2 + 0.4)], 1) + V(x, 0, z)) * s,
                (0.62 * s, 1.1 * s, 0.62 * s),
                "7b8598",
            )
            B.add(
                p
                + (np.stack([0 * g + sg * (w / 2 + 0.4), 0 * g + h + 0.6, g], 1) + V(x, 0, z)) * s,
                (0.62 * s, 1.1 * s, 0.62 * s),
                "7b8598",
            )
        B.add(p + V(x, h, z) * s, V(w + 1.4, 0.7, w + 1.4) * s, "6d7688")
        if roof:
            m = 11
            for k in range(m):
                ww = (w + 0.6) * (1 - k / m) + 0.1
                B.add(
                    p + V(x, h + 0.8 + 0.85 * k, z) * s,
                    V(ww, 0.87, ww) * s,
                    hexes([("2c4a82", "26406f")[k % 2]])[0],
                )
            B.add(p + V(x, h + 10.6, z) * s, V(0.16, 2.6, 0.16) * s, "c9a23e")
            B.add(p + V(x - 0.9, h + 11.3, z) * s, V(1.7, 0.9, 0.08) * s, "c42b3a", 0.2)
        for j in range(lit):
            y = h * (0.25 + 0.65 * j / max(1, lit - 1))
            B.add(
                p + V(x + (-0.2 + 0.4 * (j % 2)) * w, y, z - w / 2 - 0.5) * s,
                V(0.75, 1.35, 0.14) * s,
                "ffa23a",
                8.0,
            )

    tw(0, 6, 8, 25, True, 5)
    tw(-9, 2, 5, 17, True, 4)
    tw(9, 2, 5, 19, True, 4)
    tw(-16, -4, 4.4, 12, True, 3)
    tw(16, -4, 4.4, 13, True, 3)
    tw(4.5, -1, 3.6, 21, True, 3)
    tw(-4.5, 0, 3.4, 15, True, 3)
    for x0 in np.arange(-16, 16, 4):
        tw(x0 + 2, -5, 4, 7.5, False, 1)
    B.add(p + V(0, 2.4, -7.4) * s, V(3.2, 4.8, 0.5) * s, "2a1c16")
    B.add(p + V(0, 2.2, -7.7) * s, V(2.4, 4.0, 0.2) * s, "ff9a34", 3.0)


def gh(X, Z):
    h, e = ground(X, Z)
    hill = 17 * np.exp(-((((X - CX) / 26) ** 2 + ((Z - CZ) / 24) ** 2) ** 1.6))
    return (
        np.maximum(h, -25 + hill * 1.0)
        if False
        else h + np.where(e > 3, hill * np.clip((e - 3) / 10, 0, 1), 0)
    ), e


def noise(x, z, s):
    return (
        0.5 * np.sin(x / s + 1.3 * np.sin(z / s * 0.7))
        + 0.3 * np.sin(z / s * 1.3 + 2 + np.sin(x / s * 0.9))
        + 0.2 * np.sin((x + z) / s * 2.1)
    )


def river(z):
    return 4 - 22 * np.sin((z - 30) / 75) * np.exp(-(((z - 130) / 150) ** 2))


CZ = 262.0
CX = at(2135, CZ)


def world():
    B = Blocks()
    t0 = time.time()
    pl = []
    k_ = 0
    while len(pl) < 74 and k_ < 9000:
        k_ += 1
        z = 74 + 150 * rn.random() ** 1.15
        w = 7 + z * 0.03
        q = rn.choice([-1, 1])
        x = river(z) + q * (w + rn.uniform(5.5, 46))
        h, e = gh(np.array(x), np.array(z))
        if (
            abs(x) < 0.72 * z
            and h < 4
            and hypot(x - CX, z - CZ) > 30
            and all((x - a) ** 2 + (z - b) ** 2 > 80 for a, b, _ in pl)
        ):
            pl.append((x, z, float(round(float(h) * 2) / 2)))
    pa = np.array(pl)
    for z0, z1, c in ((22, 150, 1.0), (150, 300, 1.6), (300, 540, 3.5)):
        z = np.arange(z0, z1, c)[:, None]
        x = np.arange(-int(0.8 * z1 / c), int(0.8 * z1 / c))[None] * c
        X, Z = np.broadcast_arrays(x, z)
        k = np.abs(X) < 0.74 * Z + 4
        X, Z = X[k].astype(float), Z[k].astype(float)
        h, e = gh(X, Z)
        k = e > 0
        X, Z, h, e = X[k], Z[k], h[k], e[k]
        n = len(X)
        near = np.full(n, 99.0)
        warm = np.zeros(n)
        for a, b, hh in pl:
            d = np.hypot(X - a, Z - b)
            near = np.minimum(near, d)
            m = d < 5.2
            h[m] = hh
            warm += np.exp(-((d / 6.5) ** 2))
        h = np.round(h / (c * 0.5)) * c * 0.5
        col = hexes(GREEN)[rn.integers(0, 4, n)] * rn.uniform(0.75, 1.15, (n, 1))
        sand = e < 2
        col[sand] = hexes(["9a8f7a"]) * rn.uniform(0.85, 1.1, (sand.sum(), 1))
        path = ((near > 4.2) & (near < 7.4) | (np.abs(e - 4.2) < 1.3)) & (Z < 225) & (h < 5)
        col[path] = hexes(STONE_)[rn.integers(0, 4, path.sum())] * rn.uniform(
            0.6, 0.95, (path.sum(), 1)
        )
        rock = h > 8 + 3 * rn.random(n)
        col[rock] = hexes(["545d70", "495265", "606a7e"])[rn.integers(0, 3, rock.sum())]
        w_ = np.clip(warm, 0, 1.6)[:, None]
        col = col * (1 - 0.35 * np.clip(w_, 0, 1)) + col * V(2.2, 1.05, 0.40) * w_ * 0.9
        B.add(
            np.stack([X, h - 0.25 * c + (path * -0.06 * c), Z], 1) + O,
            (c * 0.985, c * 0.5, c * 0.985),
            np.clip(col, 0, 1),
            (np.clip(warm, 0, 1.6) * 0.42),
        )
        B.add(np.stack([X, h - c * 0.5 - 5, Z], 1) + O, (c, 10, c), hexes(["4b3d3a"])[0])
        if c == 1.0:
            g = (~path) & (~sand) & (rn.random(n) < 0.16)
            cubes(
                B,
                np.stack([X[g] + rn.uniform(-0.3, 0.3, g.sum()), h[g] + 0.12, Z[g]], 1) + O,
                (0.16, 0.32, 0.16),
                ["4a8c48", "5b9a4a", "8aa0d8", "d9d2e4", "c9a23e"],
                0.8,
                1.2,
            )
        for j in rn.integers(0, n, {1.0: 520, 1.6: 900, 3.5: 1100}[c]):
            if (
                e[j] < 5
                or h[j] > (20 if c > 1.5 else 14)
                or near[j] < 5.6
                or path[j]
                or abs(X[j] - CX) + abs(Z[j] - CZ) < 26
            ):
                continue
            sc = rn.uniform(0.95, 1.55) * (1.0 if c < 3 else 1.6)
            p = V(X[j], h[j], Z[j]) + O
            (pine if rn.random() < 0.6 else tree)(
                B, p, sc, PINE if rn.random() < 0.7 else GREEN, int(j), c == 1.0
            )
    print("ground", sum(map(len, B.r)), time.time() - t0, flush=True)
    for i, (x, z, h) in enumerate(pl):
        house(
            B,
            V(x, h, z) + O,
            rn.uniform(-0.25, 0.25) + pi / 2 * (i % 2),
            rn.uniform(0.98, 1.2),
            100 + i,
            1.65 if rn.random() < 0.28 else 1.0,
        )
    for zb in (112.0, 176.0):
        w = 7 + zb * 0.03 + 3
        i = np.linspace(-1, 1, 44)
        y = -23.6 + 4.2 * (1 - i * i)
        xx = river(zb) + i * w
        for dz in np.arange(-1.8, 1.81, 0.6):
            cubes(
                B,
                np.stack([xx, y, 0 * i + zb + dz], 1) + O,
                (w * 2 / 43, 0.62, 0.6),
                STONE_,
                0.7,
                1.1,
            )
        for q in (-1, 1):
            cubes(
                B,
                np.stack([xx, y + 0.75, 0 * i + zb + q * 2.1], 1) + O,
                (w * 2 / 43, 0.9, 0.35),
                STONE_,
                0.7,
                1.1,
            )
            B.add(
                np.stack([xx[::7], y[::7] + 1.9, 0 * xx[::7] + zb + q * 2.1], 1) + O,
                (0.18, 1.6, 0.18),
                "2a2430",
            )
            B.add(
                np.stack([xx[::7], y[::7] + 2.9, 0 * xx[::7] + zb + q * 2.1], 1) + O,
                (0.46, 0.55, 0.46),
                "ffb64a",
                11.0,
            )
        for u in (-0.5, 0.5):
            B.add(V(river(zb) + u * w, -25, zb) + O, (1.5, 9, 4), "5f687a")
    for i in range(230):
        z = rn.uniform(70, 235)
        q = rn.choice([-1, 1])
        x = river(z) + q * (7 + z * 0.03 + rn.choice([1.2, 6.5]))
        y = float(np.round(gh(np.array(x), np.array(z))[0] * 2) / 2)
        B.add(V(x, y + 1.1, z) + O, (0.16, 2.2, 0.16), "2a2430")
        B.add(V(x, y + 2.35, z) + O, (0.44, 0.52, 0.44), "ffb64a", 11.0)
        B.add(V(x, y + 2.68, z) + O, (0.58, 0.12, 0.58), "2a2430")
    for i in range(15):  # boats with lanterns, docks and crates
        z = rn.uniform(74, 215)
        x = river(z) + rn.uniform(-0.55, 0.55) * (7 + z * 0.03)
        th = rn.uniform(-0.5, 0.5) + pi / 2
        c, si = cos(th), sin(th)
        p = V(x, L, z) + O
        for u in np.linspace(-1, 1, 9):
            ww = 1.5 * (1 - 0.75 * abs(u) ** 2.4)
            B.add(
                p + V(u * 2.4 * c, 0.22 + 0.22 * u * u, -u * 2.4 * si),
                (0.62, 0.5, ww),
                "6a4632",
                0,
                th,
            )
        B.add(p + V(0, 1.6, 0), (0.14, 2.6, 0.14), "3b281e", 0, th)
        B.add(p + V(0, 2.2, 0.0), (1.5, 1.5, 0.08), ["8d94aa", "2b4470", "7a2c38"][i % 3], 0.03, th)
        B.add(p + V(1.9 * c, 1.1, -1.9 * si), (0.3, 0.38, 0.3), "ffb64a", 11.0)
    for i in range(26):
        z = rn.uniform(74, 190)
        q = rn.choice([-1, 1])
        w = 7 + z * 0.03
        x = river(z) + q * (w - 1.2)
        for u in range(6):
            B.add(
                V(x - q * (u * 0.62 - 1.4), L + 0.75, z) + O,
                (0.58, 0.14, 2.0),
                hexes([("7a5638", "6a4a30")[u % 2]])[0],
            )
        cubes(
            B,
            V(x + q * 1.6, L + 1.1, z) + rn.normal(0, 1, (5, 3)) * V(0.7, 0.12, 0.7) + O,
            (0.6, 0.6, 0.6),
            ["7a5638", "8c6640", "5c4430"],
        )
    cy = float(np.max(gh(CX + np.linspace(-16, 16, 9), np.full(9, CZ - 6.0))[0]))
    cy = 34.0
    for j in range(44):
        yy = cy - 1 - j * 1.3
        hw = 17.5 + 0.55 * j + 2.2 * sin(j * 0.7)
        g = np.arange(-hw, hw + 0.1, 1.3)
        X, Z = [a.ravel() for a in np.meshgrid(g, np.arange(-hw * 0.62, hw * 0.62 + 0.1, 1.3))]
        e = np.maximum(np.abs(X) / hw, np.abs(Z) / (hw * 0.62))
        jt = 1 + 0.10 * np.sin(X * 0.8 + j * 0.35) - 0.07
        k = (e < jt) & (e > 0.80)
        cubes(
            B,
            np.stack([X[k] + CX, np.full(k.sum(), yy), Z[k] + CZ], 1) + O,
            (1.32, 1.32, 1.32),
            ["4a5468", "414b60", "566178", "2f5a45"] if j > 1 else ["2f6b3a", "3b7d42"],
            0.7,
            1.1,
        )
    for j in range(26):
        a = rn.uniform(0, 6.28)
        pine(
            B,
            V(CX + 17 * cos(a), cy - 0.5, CZ + 9.5 * sin(a)) + O,
            rn.uniform(0.8, 1.2),
            PINE,
            900 + j,
            False,
        )
    castle(B, V(CX, cy, CZ) + O, 0.86)
    for z0, z1, c, A, sn in ((560, 650, 5.0, 92, 44), (760, 880, 7.0, 205, 92)):
        z = np.arange(z0, z1, c)[:, None]
        x = np.arange(-int(0.8 * z1 / c), int(0.8 * z1 / c))[None] * c
        X, Z = [a.ravel().astype(float) for a in np.broadcast_arrays(x, z)]
        r_ = 1 - np.abs((Z - (z0 + z1) / 2) / ((z1 - z0) / 2))
        side = np.clip(np.abs(X + 60) / (0.36 * z1), 0, 1)
        pk = (
            np.abs(np.sin(X / (A * 0.62) + z0)) * 0.55
            + np.abs(np.sin(X / (A * 0.27) + 2.1 * z0)) * 0.28
            + 0.17 * np.abs(np.sin(X / (A * 0.11)))
        )
        h = (
            -22
            + A * (0.10 + 0.95 * side**0.8 * pk) * (0.35 + 0.65 * r_)
            + rn.uniform(-3, 3, len(X))
        )
        h = np.round(h / c) * c
        n = len(X)
        col = hexes(["3f4a66", "4a5674", "36415c"])[rn.integers(0, 3, n)]
        sno = h > sn + rn.uniform(-14, 14, n)
        col[sno] = hexes(["c4d6f2"])
        B.add(np.stack([X, h - c * 1.5, Z], 1) + O, (c, c * 3, c), col)
        B.add(np.stack([X, h - c * 3 - 60, Z], 1) + O, (c, 120, c), hexes(["36415c"])[0])
    for px, d, y0, n in ():
        c = P(px, HY, d)
        for k in range(13):
            u = np.arange(rn.integers(0, 4), n - rn.integers(0, 6))
            B.add(
                np.stack(
                    [
                        c[0] + (k - 6) * 0.62 * (1 + 0.006 * u) + 0.16 * np.sin(u * 0.5 + k),
                        y0 - u,
                        c[2] - 6 - rn.uniform(0, 1.3, len(u)),
                    ],
                    1,
                ),
                (0.58, 1.12, 0.7),
                hexes(["a9cdf5", "7fb2ea", "8fbff0", "cfe4ff"])[rn.integers(0, 4, len(u))],
                0.30,
            )
    island(B, P(1130, 300, 120), 1.15, 3)
    island(B, P(1770, 400, 260), 1.35, 8)
    return np.concatenate(B.r)


MX, MY = 1535, 300


def base(mir=False):
    s = Film()
    s.t = 1.3
    s.sun = unit(V(-(MX - W / 2) / f, 0.30, 1))
    s.sun_color = (1.0, 1.55, 2.75)
    s.sky = NIGHT
    s.fog = 0.00105
    s.exp = 1.0
    s.gust = 0.7
    s.clouds = (420.0, 760.0, 0.445)
    s.cloud_steps = 110
    s.cloud_wind = (1500, 420)
    y = 2 * L - hc if mir else hc
    q = (HY - 720) / f * 10
    s.cam = (V(0, y, Z0), V(0, y + (-q if mir else q), Z0 + 10), 2 * degrees(atan(H / 2 / f)), 3.2)
    s.aperture = 0.0 if mir else 0.0014
    s.shadow = (V(0, 0.6, Z0 + 3.5), 3.4)
    return s


def air(s):
    b = Build()
    for px, py, d, r_, cs in (
        (770, 210, 85, 3.6, ["2f62c8", "e8c050"]),
        (1020, 120, 130, 3.6, ["b8323e", "e6e2ee"]),
        (1890, 140, 105, 3.5, ["d9862c", "2b4470"]),
        (2420, 330, 150, 3.8, ["4a8fd0", "e6e2ee"]),
        (1290, 415, 230, 4.2, ["8a4ab0", "e8c050"]),
    ):
        n0 = len(b.v)
        hot(b, T(*P(px, py, d), 0, 0.4) @ np.diag([r_] * 3 + [1]), cs)
        for a in b.v[n0 : n0 + 12]:
            a[:, 11] = 0.75
    s.draw(b.mesh(), shadow=False)


sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def front(s):
    k = 0.252
    d = 2.70
    x = at(745, d)
    M = T(x, hc + (HY - 712) / f * d, Z0 + d, 0, pi + 0.60) @ np.diag([k, k, k, 1])
    milo.draw(s, M, (0.03, -0.16, -0.02))
    B = Blocks()
    d = 4.3
    dx = at(2320, d)
    yt = hc + (HY - 902) / f * d
    c = 0.036  # natural cliff in fine crisp cubes
    X, Z = np.meshgrid(np.arange(-1.75, 1.75, c), np.arange(-1.35, 1.0, c), indexing="ij")
    nz = (
        lambda x, z, k: np.sin(x * k + 1.7 * np.sin(z * k * 0.8)) * 0.5
        + np.sin(z * k * 1.4 + 2.1 * np.sin(x * k * 0.7 + 1)) * 0.5
    )
    e = (
        (np.abs(X / 0.80) ** 2.6 + np.abs(Z / 0.54) ** 2.6) ** (1 / 2.6)
        + 0.12 * nz(X, Z, 5.0)
        + 0.06 * nz(X, Z, 13.0)
    )
    u = np.clip(e - 1, 0, 9)
    h = -2.9 * u**0.80
    st = 0.27
    h = np.where(
        u > 0, 0.45 * h + 0.55 * st * np.floor(h / st + 0.35 * nz(X, Z, 3.0)), 0
    ) + 0.02 * nz(X, Z, 5.0) * (e > 0.9)
    h = np.round(np.maximum(h, -2.2) / c) * c
    lo_ = np.minimum.reduce(
        [np.roll(h, 1, 0), np.roll(h, -1, 0), np.roll(h, 1, 1), np.roll(h, -1, 1)]
    )
    k_ = np.clip(np.round((h - lo_) / c), 1, 34).astype(int)
    GR, DT, SN = (
        hexes(q_)
        for q_ in (
            ["2c5f3a", "356f40", "3f7d47", "2a5a4a"],
            ["3a2f2c", "433530", "352b2a"],
            ["3a4458", "414c61", "465268", "364054"],
        )
    )
    for j in range(34):
        m = k_ > j
        n = m.sum()
        if not n:
            break
        y = h[m] - c * (j + 0.5)
        xx_, zz_ = X[m], Z[m]
        pc = rn.integers(0, 4, n)
        gr = (j == 0) & ((k_[m] < 4) | (h[m] > -0.05)) | (
            (j == 1) & (h[m] > -0.05) & (rn.random(n) < 0.35)
        )
        dt = ~gr & (y > h[m].max() * 0 - 0.20 - 0.06 * nz(xx_, zz_, 9.0))
        col = (
            SN[pc]
            * (
                0.92
                + 0.20 * nz(xx_ + y * 0.35, y * 2.2, 5.0)
                + 0.16 * np.sin(y * 17 + 2.5 * nz(xx_, zz_, 3.0))
            )[:, None]
        )
        col[dt] = DT[pc[dt] % 3]
        col[gr] = GR[pc[gr]]
        mo = ~gr & ~dt & (nz(xx_ * 1.3, y * 1.3, 7.0) > 0.55)
        col[mo] = 0.55 * col[mo] + 0.30 * GR[pc[mo]]
        B.add(
            V(dx, yt, Z0 + d) + np.stack([xx_, y, zz_], 1),
            np.where(gr[:, None], c * 1.18, c * rn.uniform(1.2, 1.9, (n, 3))),
            col * rn.uniform(0.90, 1.08, (n, 1)),
        )
    m = 900
    ix, iz = rn.integers(0, X.shape[0], m), rn.integers(0, X.shape[1], m)
    ok = k_[ix, iz] < 4
    ix, iz = ix[ok], iz[ok]
    m = len(ix)
    gh_ = rn.uniform(0.03, 0.075, m)
    q = np.stack([X[ix, iz], h[ix, iz] + gh_ / 2, Z[ix, iz]], 1)
    B.add(
        V(dx, yt, Z0 + d) + q,
        np.stack([np.full(m, 0.009), gh_, np.full(m, 0.009)], 1),
        GR[rn.integers(0, 4, m)] * 1.25,
        0,
        rn.uniform(0, 1.5, m),
    )
    fl = rn.random(m) < 0.07
    B.add(
        V(dx, yt, Z0 + d) + q[fl] + V(0, 0.035, 0),
        (0.022, 0.016, 0.022),
        hexes(["9fc0f0", "e8ecfa", "f0c860"])[rn.integers(0, 3, fl.sum())],
        0.05,
    )
    lx = V(dx + 0.50, yt, Z0 + d - 0.26)
    for y, w, h, col, g_ in (
        (0.02, 0.16, 0.04, "1b1a22", 0),
        (0.12, 0.11, 0.15, "ffb04a", 9.0),
        (0.205, 0.16, 0.03, "1b1a22", 0),
        (0.23, 0.09, 0.03, "1b1a22", 0),
    ):
        B.add(lx + V(0, y, 0), (w, h, w), col, g_, 0.4)
    for a in (-1, 1):
        for c in (-1, 1):
            B.add(
                lx
                + V(
                    a * 0.065 * cos(0.4) + c * 0.065 * sin(0.4),
                    0.12,
                    -a * 0.065 * sin(0.4) + c * 0.065 * cos(0.4),
                ),
                (0.014, 0.16, 0.014),
                "1b1a22",
                0,
                0.4,
            )
    Pz = dict(
        pitch=0.04,
        neck=(0.12, 0.08),
        head=(-0.06, 0.12, 0.04),
        paws={
            ("f", 1): (0, 0, 0.02, 0),
            ("f", -1): (0, 0, -0.03, 0),
            ("h", 1): (0, 0, -0.06, 0),
            ("h", -1): (0, 0, 0.05, 0),
        },
        tail=(0.20, 0.05),
        wag=0.15,
        ears=(0.10, -0.10),
    )
    Bn, *_ = dog.pose(**Pz)
    dog.draw(s, T(dx + 0.02, yt, Z0 + d, 0, pi - 0.80), Bn, 0.03, tongue=False, shells=14)
    s.data = list(s.data) + list(np.concatenate(B.r))
    aircraft.draw(
        s,
        T(*P(265, 610, 44), 0, -pi / 2 - 0.70) @ T(0, 0, 0, -0.06) @ T(0, 0, 0, 0, 0, -0.38),
        0.15,
        0.02,
    )
    s.lamps = [
        (V(x - 0.75, hc + 0.42, Z0 + 1.55), (1.75, 1.52, 1.36)),
        (V(dx + 0.75, yt + 0.75, Z0 + d - 1.1), (1.9, 1.15, 0.55)),
    ]


def title(s):
    D = 9.0
    q = 0.0838
    qh = q * 1.24
    word = "VOXFINCH"
    n = sum(len(F[c][0]) + 1 for c in word) - 1
    T0 = P(1478, 752, D)
    o = -n / 2
    lt = Build()
    a_, b_ = np.array(rgb("ffffff")), np.array(rgb("8cc8ff"))
    for ch in word:
        for r_, row in enumerate(F[ch]):
            c_ = 0
            while c_ < len(row):
                if row[c_] == "1":
                    e_ = c_
                    while e_ < len(row) and row[e_] == "1":
                        e_ += 1
                    u = (r_ / 6) ** 1.5
                    for z, dz, gr, col, em, ox in (
                        (0, 0.10, -0.0025, a_ * (1 - u) + b_ * u, 0.95, 0),
                        (0.12, 0.16, 0.002, "1f5fd0", 0.55, -0.016),
                        (0.24, 0.04, 0.060, "040a1c", 0, -0.012),
                    ):
                        lt.box(
                            V(
                                T0[0] - (o + (c_ + e_) / 2) * q + ox,
                                T0[1] + (6.5 - r_) * qh + ox * 1.3,
                                T0[2] + z,
                            ),
                            V((e_ - c_) * q + gr, qh + gr, dz),
                            col,
                            bevel=0.008,
                            kind=VOX,
                            extra=em,
                        )
                    c_ = e_
                else:
                    c_ += 1
        o += len(F[ch][0]) + 1
    s.draw(lt.mesh(), shadow=False)


def render():
    t0 = time.time()
    r = Renderer(W, H)
    shot = (
        lambda s: np.asarray(
            Image.frombytes("RGB", (W, H), r.frame(s)).transpose(Image.Transpose.FLIP_TOP_BOTTOM),
            float,
        )
        / 255
    )
    D_ = world()
    print("blocks", len(D_), time.time() - t0, flush=True)
    m = D_.copy()
    top = m[:, 7] + m[:, 13] / 2
    bot = np.maximum(m[:, 7] - m[:, 13] / 2, L)
    k = top > L + 0.02
    m = m[k]
    m[:, 7] = (top[k] + bot[k]) / 2
    m[:, 13] = top[k] - bot[k]
    s = base(True)
    s.data = m
    air(s)
    mir = shot(s)[::-1]
    print("mirror", time.time() - t0, flush=True)
    s = base()
    s.data = D_
    air(s)
    s.draw(
        Build()
        .add(
            [[-900, L, Z0], [900, L, Z0], [900, L, Z0 + 700], [-900, L, Z0 + 700]],
            [[0, 1, 0]] * 4,
            [[0, 1, 2], [0, 2, 3]],
            "081a33",
            kind=GLOSS,
            rough=0.1,
        )
        .mesh(),
        shadow=False,
    )
    s.data = list(D_)
    front(s)
    s.data = np.asarray(s.data)
    title(s)
    A = shot(s)
    dep = np.frombuffer(r.cinema.raw.read(), "f2").reshape(H, W, 4)[::-1, :, 3].astype(float)
    py = np.arange(H)[:, None] + 0.5
    zp = np.where(py > HY + 2, (hc - L) * f / np.maximum(py - HY, 1), 1e9)
    wm = np.clip(1.6 - np.abs(dep / zp - 1) / 0.012, 0, 1)
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    w1 = (
        np.sin(yy * 1.15 + 2.2 * np.sin(xx / 37 + yy / 9)) * 0.5
        + np.sin(yy * 0.53 + 1.7 * np.sin(xx / 61 - yy / 14)) * 0.5
    )
    dy = w1 * (1.5 + (yy - HY).clip(0) * 0.016)
    R_ = np.stack(
        [
            map_coordinates(
                mir[..., c], [np.clip(yy + dy, 0, H - 1), np.clip(xx + dy * 0.3, 0, W - 1)], order=1
            )
            for c in range(3)
        ],
        -1,
    )
    R_ = 0.6 * R_ + 0.4 * np.stack([gaussian_filter(R_[..., c], (7, 1)) for c in range(3)], -1)
    A = (
        A * (1 - wm[..., None])
        + (R_ * V(0.80, 0.88, 0.98) * 0.95 + V(0.004, 0.014, 0.035)) * wm[..., None]
    )
    return A, dep > 2900


def grade(a, sky):
    a = a.astype(float)
    sky = gaussian_filter(sky.astype(float), 0.8)
    H, W = sky.shape
    g = np.random.default_rng(2)
    st = np.zeros((H, W, 3))
    n = 5200
    X, Y = g.integers(0, W, n), (g.random(n) ** 1.3 * 820).astype(int)
    b = g.random(n) ** 5 * 1.3 + 0.16
    st[Y, X] = b[:, None] * np.array([[0.8, 0.9, 1.0], [1, 0.95, 0.85]])[g.integers(0, 2, n)]
    st = st + np.stack([gaussian_filter(st[..., c], 1.0) * 4.0 for c in range(3)], -1)
    l = a.mean(2, keepdims=True)
    a = a + st * sky[..., None] * np.clip(1 - l * 2.6, 0, 1)
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    mx, my, mr = 1535, 285, 122
    q = np.hypot(xx - mx, yy - my) / mr
    disc = np.clip((1 - q) * mr / 2.2, 0, 1)
    rng = np.random.default_rng(6)
    tx = sum(
        gaussian_filter(rng.normal(0, 1, (H // 2, W // 2)), k) * k * w
        for k, w in ((26, 1.0), (10, 0.6), (4, 0.35))
    )
    tx = np.kron(tx, np.ones((2, 2)))[:H, :W]
    tx = gaussian_filter(tx, 1.5)
    sh = np.clip(tx * 1.1, 0, 1)
    cr = np.zeros((H, W))
    for _ in range(46):
        u, t, k = rng.random() ** 0.5 * 0.95, rng.uniform(0, 6.28), rng.uniform(3, 15)
        e = np.hypot(xx - mx - u * mr * np.cos(t), yy - my - u * mr * np.sin(t)) / k
        cr += 0.10 * np.exp(-(((e - 1) / 0.22) ** 2)) - 0.10 * np.exp(-((e / 0.75) ** 4))
    moon = (
        np.stack(
            [0.90 * (1 - 0.34 * sh) + cr, 0.95 * (1 - 0.30 * sh) + cr, 1.0 * (1 - 0.22 * sh) + cr],
            -1,
        )
        * (1 - 0.25 * np.clip(q, 0, 1) ** 4)[..., None]
    )
    m_ = (disc * sky)[..., None]
    cl = 0.10
    a = a * (1 - m_) + (moon * (1 - cl) + a * cl) * m_
    halo = (
        0.34 * np.exp(-np.clip(q - 1, 0, 9) * 1.9) + 0.16 * np.exp(-np.clip(q - 1, 0, 20) * 0.45)
    ) * np.clip((q - 0.985) / 0.02, 0, 1)
    a = 1 - (1 - np.clip(a, 0, 1)) * (
        1 - np.clip(halo * (0.25 + 0.75 * sky), 0, 1)[..., None] * np.array([0.45, 0.68, 1.0])
    )
    hi = np.clip(a - 0.62, 0, 1)
    a = 1 - (1 - np.clip(a, 0, 1)) * (
        1
        - np.clip(
            sum(
                np.stack([gaussian_filter(hi[..., c], s) for c in range(3)], -1) * w
                for s, w in ((5, 0.45), (18, 0.40), (60, 0.35))
            ),
            0,
            1,
        )
    )
    a = a + 0.22 * (a * a * (3 - 2 * a) - a)
    l = a.mean(2, keepdims=True)
    a = l + (a - l) * 1.10
    yy, xx = np.mgrid[0:H, 0:W]
    a *= (
        1 - 0.38 * np.clip(np.hypot((xx / W - 0.5) * 1.15, (yy / H - 0.5) * 1.0) - 0.28, 0, 1) * 1.6
    )[..., None]
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype("u1")).filter(
        ImageFilter.UnsharpMask(1.2, 35, 2)
    )
    ft = ImageFont.truetype(str(FONT), 42)
    t = "SMALL BLOCKS.  BIG STORIES."
    sp = 6
    d = ImageDraw.Draw(im)
    w = sum(d.textlength(c, font=ft) + sp for c in t) - sp
    x = 1478 - w / 2

    def put(D, x, y, **k):
        for c in t:
            D.text((x, y), c, font=ft, **k)
            x += d.textlength(c, font=ft) + sp

    sh = Image.new("L", im.size, 0)
    put(ImageDraw.Draw(sh), x, 797, fill=235, stroke_width=7)
    sh = sh.filter(ImageFilter.GaussianBlur(9))
    im.paste(Image.new("RGB", im.size, (3, 8, 22)), (0, 0), sh)
    put(ImageDraw.Draw(im), x, 793, fill=(255, 214, 140))
    return im


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("output")
    a.add_argument("--review", help="also save the desktop and phone crops")
    a = a.parse_args()
    im = grade(*render())
    im.save(a.output)
    if a.review:
        o = Image.new("RGB", (1800, 1840))
        o.paste(im.resize((1800, 1012), 1), (0, 0))
        o.paste(im.crop((0, SAFE[1], W, SAFE[3])).resize((1800, 297), 1), (0, 1022))
        o.paste(im.crop(SAFE).resize((1800, 492), 1), (0, 1330))
        o.save(a.review, quality=93)


if __name__ == "__main__":
    main()
