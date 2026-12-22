"""Hero props built like the real object and checked against physics/reference.py. Metres."""
from functools import lru_cache
from types import SimpleNamespace
import numpy as np
from math import sin, cos, pi, sqrt
from frameforge.core.engine import V, T
from frameforge.core.modeling import *
from frameforge.physics.reference import real

BAMBOO, INK, RED = "b08b52", "1b1613", "9c241c"

# ---------------------------------------------------------------- umbrella
RIB, HUB, JOINT, STAY, SHAFT = 0.598, 0.022, 0.30, 0.30, 0.79
SHUT_A, OPEN_A = 0.050, 1.155  # rib angle from the shaft


def umbrella_frame(opening=1.0):
    """The linkage itself: rib angle, joint, and where the sliding hub sits for an opening of 0 to 1."""
    a = SHUT_A + (OPEN_A - SHUT_A) * float(np.clip(opening, 0, 1.03))
    jr, jy = HUB + JOINT * sin(a), -JOINT * cos(a)
    slide = jy - sqrt(max(0.0, STAY**2 - (jr - HUB) ** 2))
    return SimpleNamespace(angle=a, joint=(jr, jy), slide=slide, radius=HUB + RIB * sin(a), rim=-RIB * cos(a))


def rib_tips(opening=1.0, ribs=48):
    """Local positions of the rib ends, where water leaves."""
    f = umbrella_frame(opening)
    k = np.arange(ribs) * 2 * pi / ribs
    return np.stack([f.radius * np.cos(k), np.full(ribs, f.rim), f.radius * np.sin(k)], 1)


@lru_cache(maxsize=160)
def _umbrella(step, paper, ring, worn, ribs):
    f, b = umbrella_frame(step / 120), Build()
    a, u = f.angle, np.arange(ribs) * 2 * pi / ribs
    # Paper: a fixed strip between neighbouring ribs, so closing the frame has to fold it inward.
    d = np.array([0.0, 0.06, 0.13, 0.20, 0.27, 0.2701, 0.35, 0.41, 0.4101, 0.48, 0.54, 0.586])
    if ring is None:
        d = np.linspace(0, 0.586, 10)
    rr, y = HUB + d * sin(a), -d * cos(a)
    strip = 2 * (HUB + d * sin(OPEN_A)) * sin(pi / ribs) * 1.0016
    half = rr * sin(pi / ribs)
    fold = np.sqrt(np.maximum(0, (strip / 2) ** 2 - half**2))
    valley = np.maximum(rr * cos(pi / ribs) - fold, 0.0135)
    fall = 0.0016 * (d / 0.586)  # slack paper hangs a little between ribs
    n = ribs * 2
    ang = np.arange(n) * 2 * pi / n
    R = np.where(np.arange(n) % 2 == 0, rr[:, None], valley[:, None])
    Y = y[:, None] - np.where(np.arange(n) % 2 == 0, 0, fall[:, None])
    P = np.stack([R * np.cos(ang), Y + 0.0035, R * np.sin(ang)], 2)
    aux = np.tile(np.where(np.arange(n) % 2 == 0, 1.0, 0.0), (len(d), 1)).ravel()
    slope = V(cos(a), sin(a))
    N = np.stack([np.cos(ang) * slope[0], np.full(n, slope[1]), np.sin(ang) * slope[0]], 1)
    tris = []
    for i in range(len(d) - 1):
        j = np.arange(n); k = (j + 1) % n
        q = np.stack([i * n + j, (i + 1) * n + j, (i + 1) * n + k, i * n + k], 1)
        tris.append(np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]))
    b.add(P, np.tile(N, (len(d), 1)), np.concatenate(tris), paper, kind=PAPER, rough=0.36, extra=0.95)
    rows = b.v[-1]
    rows[:, 12] = aux
    if ring:
        rows[5 * n : 8 * n, 6:9] = rgb(ring)
    if worn:  # older paper: uneven tone from hand oiling and sun
        g = np.random.default_rng(4)
        rows[:, 6:9] *= (0.86 + 0.20 * g.random((len(d), 1)).repeat(n, 0).reshape(-1, 1)) * (0.94 + 0.10 * g.random((len(rows), 1)))
    # Bamboo: long ribs above the joint, paired stretchers below it.
    for i, t in enumerate(u):
        m = T(0, 0, 0, 0, -t)
        tone = BAMBOO if i % 3 else "a47e46"
        rib = m @ T(HUB, 0, 0, 0, 0, -(pi / 2 - a))
        b.box(V((RIB - 0.004) / 2, -0.0016, 0), V(RIB + 0.004, 0.0052, 0.0040), tone, m=rib, kind=WOOD, bevel=0.001)
        b.box(V(RIB - 0.004, -0.0004, 0), V(0.016, 0.0072, 0.0058), INK, m=rib, bevel=0.001)
        p, q = V(HUB, f.slide, 0), V(f.joint[0], f.joint[1] - 0.004, 0)
        e = q - p
        L = np.linalg.norm(e)
        b.box(V(L / 2, 0, 0), V(L, 0.0046, 0.0034), "9a7440", m=m @ T(*p, 0, 0, np.arctan2(e[1], e[0])), kind=WOOD, bevel=0.0008)
        b.box(V(*q), V(0.010, 0.010, 0.0062), "6a4a26", m=m, kind=WOOD, bevel=0.002)
    # Decorative thread between the stretchers.
    if step > 60:
        for h, c in ((0.36, RED), (0.52, "d8c9a4"), (0.68, RED)):
            r_, yy = HUB + (f.joint[0] - HUB) * h, f.slide + (f.joint[1] - f.slide) * h
            z = np.where(np.arange(ribs * 2 + 1) % 2 == 0, 0.006, -0.006)
            w = np.arange(ribs * 2 + 1) * pi / ribs
            b.tube(np.stack([r_ * np.cos(w), yy + z, r_ * np.sin(w)], 1), 0.0009, c, 4, cap=False)
    # Shaft with nodes, two hubs, crown cap and cord, rattan grip.
    prof = [(0.0001, 0.050), (0.0095, 0.050)]
    for k in range(5):
        y0 = 0.03 - k * 0.17
        prof += [(0.0112, y0), (0.0128, y0 - 0.004), (0.0112, y0 - 0.010)]
    b.lathe(prof + [(0.0115, -0.74), (0.0001, -0.74)], "a8834a", 20, kind=WOOD)
    b.lathe([(0.0125, 0.012), (0.024, 0.010), (0.026, -0.006), (0.024, -0.022), (0.0125, -0.024)], "4a3420", 24, kind=WOOD)
    b.lathe([(0.0125, f.slide + 0.012), (0.0245, f.slide + 0.010), (0.026, f.slide - 0.006), (0.019, f.slide - 0.034), (0.0125, f.slide - 0.036)], "4a3420", 24, kind=WOOD)
    cap = 0.070
    c0, c1 = HUB + cap * sin(a), -cap * cos(a)
    b.lathe([(0.0112, 0.046), (0.0170, 0.040), (0.0175, 0.018), (HUB + 0.012, 0.012), (c0, c1 + 0.0075), (c0 + 0.001, c1 + 0.003)], "221a17", 30, kind=GLOSS, rough=0.42)
    for y0 in (0.030, 0.026):
        b.lathe([(0.0165, y0), (0.0192, y0 - 0.002), (0.0165, y0 - 0.004)], RED, 18)
    for k in range(17):
        y0 = -0.585 - 0.0088 * k
        b.lathe([(0.0112, y0 + 0.0042), (0.0142, y0), (0.0112, y0 - 0.0042)], "6e4a28" if k % 2 else "7d5630", 16, kind=WOOD)
    b.lathe([(0.0001, -0.735), (0.0138, -0.737), (0.0138, -0.752), (0.0001, -0.754)], INK, 18, kind=GLOSS, rough=0.3)
    real("wagasa", diameter=2 * (HUB + RIB * sin(OPEN_A)), length=SHAFT + 0.014, ribs=ribs, shaft=0.0256)
    return b.mesh()


def umbrella(opening=1.0, paper="c9b58a", ring=None, worn=False, ribs=48):
    """Paper umbrella. Origin at the crown, shaft along -Y. ring="e9e2cf" gives the snake-eye pattern.

    opening moves the actual linkage: 0 closed, 1 open. Hold it near local y = GRIP.
    """
    return _umbrella(int(round(np.clip(opening, 0, 1.03) * 120)), paper, ring, worn, ribs)


GRIP = -0.68  # local height of the hand on the shaft
FIT = 1.17  # block people stand 2.0 m with their big heads; scale personal props by this to keep real proportions


def head_room(m, opening, points):
    """Smallest gap in metres between the paper and world points such as hair corners. Negative means it cuts through."""
    f = umbrella_frame(opening)
    q = (np.linalg.inv(m) @ np.c_[np.asarray(points, float), np.ones(len(points))].T).T
    r = np.hypot(q[:, 0], q[:, 2])
    k = np.linalg.norm(m[:3, 0])
    gap = (-np.maximum(r - HUB, 0) / np.tan(f.angle) - q[:, 1]) * sin(f.angle)
    return float(np.min(np.where(r < f.radius, gap, 1.0)) * k)


# ---------------------------------------------------------------- sword
@lru_cache(maxsize=16)
def katana(wrap="20242c", under="d9d2c0", guard="2c2a28", broken=0.0):
    """Edge toward +Z, tip toward +Y, guard at the origin. broken=0.4 leaves 40% of the blade."""
    b, L, S = Build(), 0.710, 0.017
    top = L * (broken or 1.0)
    n = 34
    ys = np.linspace(0, top, n)
    curve = lambda y: -S * 4 * (y / L) * (1 - y / L) - 0.030 * (y / L) ** 2  # the tip sweeps back, away from the edge
    w = 0.0310 - 0.0095 * (ys / L)
    if not broken:
        t = np.clip((ys - (L - 0.036)) / 0.036, 0, 1)
        w = w * np.sqrt(np.maximum(1 - t**2.2, 0.0009))
    else:
        w = w * (1 + 0.04 * np.sin(ys * 90) * (ys > top * 0.96))
    th = 0.0068 - 0.0020 * (ys / L)
    for q in (1, -1):
        strip = [(0.0, 0.34), (0.32, 0.50), (0.32, 0.50), (0.72, 0.20), (0.72, 0.20), (1.0, 0.0)]
        for k, (c, ro) in enumerate((("a2a9af", 0.34), ("ccd2d6", 0.24), ("eceff0", 0.50))):
            z0, x0 = strip[k * 2]
            z1, x1 = strip[k * 2 + 1]
            wave = 0.018 * np.sin(ys * 150) + 0.014 * np.sin(ys * 61 + 1)
            e0 = z0 + (wave if k == 2 else 0)
            e1 = z1 + (wave if k == 1 else 0)
            back = np.array([curve(y) for y in ys]) - 0.0155
            A = np.stack([q * th * x0, ys, back + w * e0], 1)
            B = np.stack([q * th * x1, ys, back + w * e1], 1)
            b.grid(np.stack([A, B], 1), c, inside=np.stack([0 * ys, ys, back + w * 0.5], 1), kind=GLOSS if k == 2 else METAL, rough=ro)
    spine = np.array([curve(y) for y in ys]) - 0.0155
    b.grid(np.stack([np.stack([-th * 0.34, ys, spine], 1), np.stack([th * 0.34, ys, spine], 1)], 1), "8e979f", inside=np.stack([0 * ys, ys, spine + 0.01], 1), kind=METAL, rough=0.25)
    b.box(V(0, 0.012, 0), V(0.0092, 0.026, 0.0325), "c79a4a", kind=METAL, rough=0.28, bevel=0.002)
    b.lathe([(0.0001, -0.0030), (0.036, -0.0030), (0.0385, -0.0012), (0.0385, 0.0012), (0.036, 0.0030), (0.0001, 0.0030)], guard, 40, kind=METAL, rough=0.42)
    H = 0.262
    k = 22
    for i in range(k):  # handle: ray skin, then crossed wrap leaving diamonds
        y0 = -0.012 - (H - 0.020) * (i + 0.5) / k
        zc = -0.004 * sin(pi * i / k)
        b.box(V(0, y0, zc), V(0.0215, H / k + 0.0004, 0.0300), under, kind=CLOTH, bevel=0.004)
    for i in range(13):
        y0 = -0.018 - (H - 0.034) * i / 12.5
        for q in (1, -1):
            for f in (1, -1):
                b.box(V(f * 0.0122, y0 - 0.009, 0), V(0.0040, 0.0092, 0.0355), wrap, m=T(0, 0, 0) @ _tilt(y0 - 0.009, q * 0.62), kind=CLOTH, bevel=0.0012)
        b.box(V(0, y0 - 0.009, 0.0162), V(0.0225, 0.0105, 0.0036), wrap, kind=CLOTH, bevel=0.001)
        b.box(V(0, y0 - 0.009, -0.0182), V(0.0225, 0.0105, 0.0036), wrap, kind=CLOTH, bevel=0.001)
    b.box(V(0, -0.010, 0), V(0.0265, 0.013, 0.0370), guard, kind=METAL, rough=0.4, bevel=0.003)
    b.box(V(0, -H - 0.006, -0.002), V(0.0265, 0.020, 0.0360), guard, kind=METAL, rough=0.4, bevel=0.005)
    if not broken:
        real("katana", blade=L, total=L + H + 0.016, curve=S, width=float(w[0]), guard=0.077)
    return b.mesh()


def _flip(b):
    """Turn the last surface inside out: the inner wall of a vessel faces its axis."""
    b.v[-1][:, 3:6] *= -1
    b.f[-1] = b.f[-1][:, [0, 2, 1]]


def _tilt(y, a):
    return T(0, y, 0, a) @ T(0, -y, 0)


# ---------------------------------------------------------------- tableware and light
@lru_cache(maxsize=16)
def tea_bowl(glaze="5b6f63", clay="8a6a4c", tea="4f5f1c", gold=0, seed=3):
    """Thrown bowl with a wall, a foot and a glaze line. gold = number of mended cracks."""
    b, r = Build(), np.random.default_rng(seed)
    out = np.array([(0.026, 0.0), (0.027, 0.007), (0.034, 0.011), (0.046, 0.020), (0.0535, 0.034), (0.0575, 0.052), (0.0588, 0.068), (0.0592, 0.0755)])
    ins = np.array([(0.0592, 0.0755), (0.0576, 0.0778), (0.0558, 0.0755), (0.0545, 0.060), (0.0500, 0.036), (0.038, 0.020), (0.018, 0.0135), (0.0001, 0.0130)])
    b.lathe(out[:3], clay, 44, rough=0.8)
    b.lathe(out[2:], glaze, 44, kind=GLOSS, rough=0.24)
    b.lathe(ins, glaze, 44, kind=GLOSS, rough=0.20)
    _flip(b)
    b.lathe([(0.0001, 0.0002), (0.026, 0.0)], clay, 32, rough=0.85)
    if tea:
        b.lathe([(0.0001, 0.0560), (0.0540, 0.0560)], tea, 40, kind=GLOSS, rough=0.08)
        b.v[-1][:, 3:6] = 0, 1, 0
    at = lambda h: np.interp(h, out[:, 1], out[:, 0])
    for g in range(gold):  # mended cracks run down from the lip and fork
        a, h = g * 2.4 + 0.3, 0.0772
        pts = []
        while h > 0.016:
            pts.append(V((at(h) + 0.0004) * sin(a), h, (at(h) + 0.0004) * cos(a)))
            a += r.normal(0, 0.10)
            h -= r.uniform(0.005, 0.009)
        b.tube(pts, np.linspace(0.0011, 0.0007, len(pts)), "e2ab35", 6, kind=METAL, rough=0.24)
        k = len(pts) // 2
        p = [pts[k]]
        a2, h2 = np.arctan2(pts[k][0], pts[k][2]), pts[k][1]
        for _ in range(4):
            a2 += 0.13; h2 -= r.uniform(0.001, 0.006)
            p.append(V((at(h2) + 0.0004) * sin(a2), h2, (at(h2) + 0.0004) * cos(a2)))
        b.tube(p, 0.0009, "e2ab35", 6, kind=METAL, rough=0.24)
    real("tea_bowl", diameter=2 * out[-1, 0], height=0.0778)
    return b.mesh()


@lru_cache(maxsize=16)
def paper_lantern(paper="f0c890", light=1.6, mark=None):
    """Spiral-ribbed lantern, hanging point at the origin. Pair it with a lamp at local y = -0.27."""
    b, H, R = Build(), 0.42, 0.140
    top, n, hoops = -0.055, 40, 22
    k = np.linspace(0, 1, hoops * 4 + 1)
    prof = R * (0.60 + 0.40 * np.sin(pi * (0.06 + 0.88 * k)) ** 0.55) + 0.0032 * np.cos(k * hoops * 2 * pi)
    y = top - 0.016 - (H - 0.03) * k
    a = np.arange(n) * 2 * pi / n
    P = np.stack([prof[:, None] * np.cos(a), np.repeat(y[:, None], n, 1), prof[:, None] * np.sin(a)], 2)
    b.grid(P, paper, closed=True, kind=GLOW, extra=light)
    glow = np.exp(-(((k - 0.62) / 0.30) ** 2)) * 0.75 + 0.30  # brightest around the flame, not flat
    b.v[-1][:, 6:9] *= np.repeat(glow * (0.86 + 0.14 * np.cos(k * hoops * 2 * pi)), n)[:, None]
    for y0 in (top, top - H):
        b.lathe([(0.060, y0 + 0.012), (0.090, y0 + 0.010), (0.093, y0 - 0.010), (0.060, y0 - 0.012)], INK, 30, kind=GLOSS, rough=0.4)
    t = np.linspace(0, pi, 14)
    b.tube(np.stack([0.078 * np.cos(t), top + 0.055 * np.sin(t), 0 * t], 1), 0.0028, "2a2420", 6, kind=METAL, rough=0.5)
    if mark:
        for (x, yy, w, h) in mark:
            b.box(V(x, top - H / 2 + yy, R + 0.003), V(w, h, 0.004), INK, bevel=0.0005)
    real("paper_lantern", diameter=2 * R, height=H, hoops=hoops)
    return b.mesh()
