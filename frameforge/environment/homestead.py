"""Country house, garden and meadow in metres. The facade faces +Z; the door is centred on x=0.

Door leaf 0.91 x 2.03 m (US 36 x 80 in), 0.17 m step risers, deck 0.34 m above grade.
"""
import os
import numpy as np
from math import sin, cos, pi, atan2
from functools import lru_cache
from random import Random
from frameforge.core.engine import V, T, unit, I, rgb
from frameforge.core.modeling import *
from frameforge.core.cinematic import split

DECK = 0.34
FULL = float(os.environ.get("FRAMEFORGE_QUALITY") or 1) >= 1  # denser grass and foliage
DOOR_W, DOOR_H = 0.91, 2.03
TRIM, WALL = "e9e6dc", "cfd6d3"


def height(x, z):
    d = np.hypot(x, z - 20)
    k = np.clip((d - 90) / 420, 0, 1) ** 2 * 1.0
    h = 0.5 + 0.5 * np.sin(x * 0.0061 + 1.3) * np.cos(z * 0.0053 + 0.4) + 0.35 * np.sin(x * 0.013 + z * 0.009)
    return k * (18 + 46 * h) - 0.0 * d


@lru_cache(None)
def terrain():
    g = np.sinh(np.linspace(-1, 1, 121) * 4.2) / np.sinh(4.2) * 14000
    x, z = np.meshgrid(g, g + 20, indexing="ij")
    y = height(x, z)
    e = 2.0
    n = np.stack([height(x - e, z) - height(x + e, z), np.full_like(x, 2 * e), height(x, z - e) - height(x, z + e)], -1)
    k = 121
    i, j = np.meshgrid(np.arange(k - 1), np.arange(k - 1), indexing="ij")
    i, j = i.ravel(), j.ravel()
    q = np.stack([i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1], 1)
    return Build().add(np.stack([x, y - 0.004, z], -1), n, np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), "4f6b2a", kind=LAWN, rough=.95).mesh()


def _wall(b, x0, x1, y0, y1, z, holes, c, kind):
    xs = sorted({x0, x1, *[h[0] for h in holes], *[h[1] for h in holes]})
    ys = sorted({y0, y1, *[h[2] for h in holes], *[h[3] for h in holes]})
    for a0, a1 in zip(xs, xs[1:]):
        for c0, c1 in zip(ys, ys[1:]):
            mx, my = (a0 + a1) / 2, (c0 + c1) / 2
            if any(h[0] < mx < h[1] and h[2] < my < h[3] for h in holes):
                continue
            b.quad(V(a0, c0, z), V(a1, c0, z), V(a1, c1, z), V(a0, c1, z), c, V(0, 0, 1), kind=kind, rough=.55)


def _window(b, x, y, z, w=1.0, h=1.45, m=None):
    b.box(V(x, y, z - .05), V(w, h, .02), "1a2530", kind=WINDOW, rough=.05, m=m)
    for k in (-1, 1):
        b.box(V(x + k * (w / 2 + .05), y, z + .012), V(.115, h + .22, .045), TRIM, kind=PAINT, m=m)
        b.box(V(x + k * (w / 2 - .02), y, z - .025), V(.045, h, .04), TRIM, kind=PAINT, m=m)
        b.box(V(x + k * (w / 2 + .27), y, z + .015), V(.30, h + .1, .035), "2f5358", kind=PAINT, m=m)
        for i in range(17):
            b.box(V(x + k * (w / 2 + .27), y - h / 2 + .08 + i * (h - .12) / 16.5, z + .036), V(.22, .05, .014), "2a4a4f", kind=PAINT, m=m, bevel=.003)
    b.box(V(x, y + h / 2 + .06, z + .022), V(w + .30, .135, .065), TRIM, kind=PAINT, m=m)
    b.box(V(x, y - h / 2 - .045, z + .035), V(w + .30, .06, .11), TRIM, kind=PAINT, m=m)
    for q in (-h / 2 + .02, 0, h / 2 - .02):
        b.box(V(x, y + q, z - .022), V(w, .045, .042), TRIM, kind=PAINT, m=m)
    b.box(V(x, y, z - .03), V(.022, h, .025), TRIM, kind=PAINT, m=m)


@lru_cache(None)
def house():
    b = Build()
    x0, x1, top = -5.2, 4.4, 3.05
    dh = DECK + .025
    hole = (-DOOR_W / 2 - .02, DOOR_W / 2 + .02, DECK, dh + DOOR_H + .02)
    _wall(b, x0, x1, 0.0, top, 0, [hole], WALL, SIDING)
    for x in (-3.3, 2.55):
        _window(b, x, DECK + 1.42, .012)
    D = 7.2
    for x, s in ((x0, -1), (x1, 1)):
        b.quad(V(x, 0, 0), V(x, 0, -D), V(x, top, -D), V(x, top, 0), WALL, V(s, 0, 0), kind=SIDING)
        b.add([[x, top, 0], [x, top, -D], [x, 5.6, -D / 2]], [[s, 0, 0]] * 3, [[0, 1, 2]], WALL, kind=SIDING)
        _window(b, 0, 1.75, 0, m=T(x, 0, -2.2, 0, s * pi / 2))
        _window(b, 0, 1.75, 0, m=T(x, 0, -5.0, 0, s * pi / 2))
        _window(b, 0, 4.05, 0, .8, 1.0, m=T(x, 0, -3.6, 0, s * pi / 2))
    b.quad(V(x0, 0, -D), V(x1, 0, -D), V(x1, top, -D), V(x0, top, -D), WALL, V(0, 0, -1), kind=SIDING)
    for x in (x0, x1):
        for z in (0, -D):
            b.box(V(x, top / 2, z), V(.16, top, .16), TRIM, kind=PAINT)
    # main roof: two shingled planes with thickness, local z runs down the slope
    run, rise = D / 2 + .45, 5.6 - top
    pit = atan2(rise, D / 2)
    L = run / cos(pit)
    for s in (1, -1):
        m = T((x0 + x1) / 2, 5.68, -D / 2, 0, 0 if s > 0 else pi) @ T(0, 0, 0, pit)
        _roof(b, m, x1 - x0 + .8, L)
    b.box(V((x0 + x1) / 2, 5.70, -D / 2), V(x1 - x0 + .82, .09, .26), "3c3a3d", kind=STONE)
    b.box(V((x0 + x1) / 2, top - .05, .40), V(x1 - x0 + .8, .17, .05), TRIM, kind=PAINT)
    b.box(V((x0 + x1) / 2, top - .13, .19), V(x1 - x0 + .8, .025, .40), TRIM, kind=PAINT)
    for r in range(17):  # brick chimney with staggered courses
        for q in range(3):
            for w in range(2):
                b.box(V(2.4 + (q - 1) * .235 + (r % 2) * .05 - .025, 4.75 + r * .078, -3.9 + w * .30 - .15), V(.225, .068, .28), ["8b4a3a", "7d4335", "985543"][(r * 5 + q * 3 + w) % 3], kind=STONE, bevel=.006)
    b.box(V(2.4, 6.10, -3.9), V(.86, .08, .74), "8f8a82", kind=STONE)
    # porch
    P0, P1, PZ = -3.4, 3.2, 2.35
    mid = (P0 + P1) / 2
    b.quad(V(P0, DECK, 0), V(P0, DECK, PZ), V(P1, DECK, PZ), V(P1, DECK, 0), "8d7257", V(0, 1, 0), kind=BOARD)
    b.box(V(mid, DECK / 2 - .02, PZ - .02), V(P1 - P0, DECK - .06, .04), TRIM, kind=PAINT)
    b.box(V(mid, DECK - .02, PZ + .012), V(P1 - P0 + .05, .038, .05), "7f664e", kind=PAINT)
    for i, (y, z) in enumerate(((.17, PZ + .19),)):
        b.box(V(0, y / 2, z), V(1.9, y, .34), "8f8f88", kind=STONE, bevel=.012)
    for x in (P0 + .1, -1.12, 1.12, P1 - .1):
        b.box(V(x, DECK + 1.08, PZ - .1), V(.12, 2.16, .12), TRIM, kind=PAINT, bevel=.012)
        b.box(V(x, DECK + .08, PZ - .1), V(.18, .16, .18), TRIM, kind=PAINT)
        b.box(V(x, DECK + 2.12, PZ - .1), V(.19, .08, .19), TRIM, kind=PAINT)
    for a, c in ((P0 + .16, -1.18), (1.18, P1 - .16)):
        b.box(V((a + c) / 2, DECK + .88, PZ - .1), V(c - a, .05, .075), TRIM, kind=PAINT, bevel=.012)
        b.box(V((a + c) / 2, DECK + .13, PZ - .1), V(c - a, .045, .05), TRIM, kind=PAINT)
        n = int((c - a) / .125)
        for i in range(n):
            b.box(V(a + (i + .5) * (c - a) / n, DECK + .50, PZ - .1), V(.034, .73, .034), TRIM, kind=PAINT, bevel=.004)
    b.box(V(mid, DECK + 2.25, PZ - .1), V(P1 - P0 + .1, .2, .14), TRIM, kind=PAINT)
    b.quad(V(P0, DECK + 2.30, 0), V(P1, DECK + 2.30, 0), V(P1, DECK + 2.30, PZ), V(P0, DECK + 2.30, PZ), "b9ccd0", V(0, -1, 0), kind=PAINT)
    pit = .15
    _roof(b, T(mid, 3.03, -.02, pit), P1 - P0 + .5, (PZ + .32) / cos(pit))
    # door casing, sill, transom trim, mat, lantern, number
    for k in (-1, 1):
        b.box(V(k * (DOOR_W / 2 + .085), dh + DOOR_H / 2, .015), V(.13, DOOR_H + .05, .05), TRIM, kind=PAINT)
        b.box(V(k * (DOOR_W / 2 + .012), dh + DOOR_H / 2, -.07), V(.024, DOOR_H + .03, .14), TRIM, kind=PAINT)
    b.box(V(0, dh + DOOR_H + .085, .02), V(DOOR_W + .36, .15, .065), TRIM, kind=PAINT)
    b.box(V(0, dh + DOOR_H + .015, -.07), V(DOOR_W + .02, .022, .14), TRIM, kind=PAINT)
    b.box(V(0, DECK + .010, -.05), V(DOOR_W + .06, .028, .20), "b9a074", kind=METAL, rough=.45)
    b.box(V(0, DECK + .010, .62), V(.86, .018, .50), "6e5236", rough=1, bevel=.006)
    b.box(V(0, DECK + .0115, .62), V(.76, .018, .40), "86663f", rough=1, bevel=.006)
    x = .82
    b.box(V(x, DECK + 1.78, .03), V(.11, .20, .03), "24262a", rough=.4)
    b.tube([V(x, DECK + 1.84, .04), V(x, DECK + 1.93, .10), V(x, DECK + 1.90, .15)], .008, "24262a", 8, rough=.4)
    b.box(V(x, DECK + 1.77, .15), V(.10, .17, .10), "ffd9a0", kind=GLOW, extra=.55)
    for q in (-1, 1):
        for w in (-1, 1):
            b.box(V(x + q * .054, DECK + 1.77, .15 + w * .054), V(.012, .19, .012), "24262a")
        b.box(V(x, DECK + 1.77 + q * .10, .15), V(.13, .016, .13), "24262a")
    # hallway beyond the door
    z = -4.6
    a0, a1, h = -1.15, 1.35, DECK + 2.5
    b.quad(V(a0, DECK, -.14), V(a1, DECK, -.14), V(a1, DECK, z), V(a0, DECK, z), "9a6b40", V(0, 1, 0), kind=BOARD)
    for x, s in ((a0, 1), (a1, -1)):
        b.quad(V(x, DECK, -.02), V(x, DECK, z), V(x, h, z), V(x, h, -.02), "d9c49c", V(s, 0, 0), kind=PAINT)
        b.box(V(x + s * .012, DECK + .07, z / 2), V(.024, .14, -z), TRIM, kind=PAINT)
    b.quad(V(a0, DECK, z), V(a1, DECK, z), V(a1, h, z), V(a0, h, z), "cdb487", V(0, 0, 1), kind=PAINT)
    b.quad(V(a0, h, 0), V(a1, h, 0), V(a1, h, z), V(a0, h, z), "efe6d2", V(0, -1, 0), kind=PAINT)
    _wall(b, a0, a1, DECK, h, -.139, [hole], "d9c49c", PAINT)
    b.box(V(.45, DECK + .003, -2.2), V(.95, .012, 2.6), "7b2f2c", rough=1)
    b.box(V(.45, DECK + .006, -2.2), V(.75, .012, 2.4), "a8794a", rough=1)
    b.box(V(1.12, DECK + .78, -2.7), V(.36, .04, 1.0), "5b3a24", kind=PAINT)
    for q in (-1, 1):
        b.box(V(1.12, DECK + .38, -2.7 + q * .44), V(.32, .76, .05), "5b3a24", kind=PAINT)
    b.lathe([(.05, 0), (.08, .06), (.06, .18), (.015, .22), (.015, .30)], "43677a", 20, kind=17, m=T(1.12, DECK + .80, -2.5))
    b.lathe([(.16, .28), (.10, .50)], "ffe2ae", 24, kind=GLOW, extra=.8, m=T(1.12, DECK + .80, -2.5))
    b.box(V(.1, DECK + 1.55, z + .02), V(.70, .52, .03), "4c3322", kind=PAINT)
    b.box(V(.1, DECK + 1.55, z + .036), V(.58, .40, .01), "7fa1ab")
    # planters
    r = Random(4)
    for x in (-1.75, 1.75):
        b.lathe([(0, 0), (.135, 0), (.19, .30), (.205, .30), (.205, .345), (.18, .345), (.17, .30), (0, .30)], "a9593b", 28, rough=.85, m=T(x, DECK, 1.85))
        _shrub(b, V(x, DECK + .50, 1.85), .27, 420, r, flowers="f3e3ec")
    for x in np.concatenate([np.arange(-5.0, -3.6, .62), np.arange(3.6, 4.4, .6)]):
        _shrub(b, V(x, .34, .55), .46, 700, r)
    for i in range(9):
        x = -3.1 + i * .47 if i < 5 else 1.3 + (i - 5) * .47
        _shrub(b, V(x, .20, 2.72), .27, 300, r, flowers=["e7c6d8", "f0e4b8", "c99fd0"][i % 3])
    # flagstones to the gate
    r = Random(9)
    for i in range(18):
        for k in (-1, 1):
            w = r.uniform(.50, .60)
            b.box(V(k * .31 + r.uniform(-.015, .015), .012, 3.15 + i * .56), V(w, .05, .50), r.choice(["8d8b83", "9a958a", "7f7e79", "a39c8f"]), kind=STONE, bevel=.014, m=None)
    # picket fence with open gate
    for i in range(-52, 53):
        x = i * .15
        if abs(x) < .78:
            continue
        picket(b, T(x, 0, 13.4))
    for y in (.32, .78):
        for k in (-1, 1):
            b.box(V(k * 4.3, y, 13.37), V(7.0, .075, .03), "f0eee6", kind=PAINT)
    for k in (-1, 1):
        b.box(V(k * .78, .56, 13.38), V(.11, 1.12, .11), "f0eee6", kind=PAINT, bevel=.012)
        b.ball(V(k * .78, 1.17, 13.38), .062, "f0eee6", 16, kind=PAINT)
    g = T(-.72, 0, 13.4, 0, -1.65)
    for i in range(9):
        picket(b, g @ T(.10 + i * .15, 0, 0))
    for y in (.32, .78):
        b.box(V(.70, y, -.03), V(1.36, .075, .03), "f0eee6", kind=PAINT, m=g)
    return b.mesh()


def picket(b, m):
    b.box(V(0, .50, 0), V(.082, .88, .02), "f0eee6", kind=PAINT, m=m, bevel=.004)
    p = np.array([[-.041, .93, .01], [.041, .93, .01], [0, 1.0, .01], [-.041, .93, -.01], [.041, .93, -.01], [0, 1.0, -.01]])
    b.add(p, [[0, .1, 1]] * 3 + [[0, .1, -1]] * 3, [[0, 1, 2], [3, 5, 4]], "f0eee6", kind=PAINT, m=m)


def _roof(b, m, w, L):
    n, k = 2, 2
    p = [[-w / 2, 0, 0], [w / 2, 0, 0], [w / 2, 0, L], [-w / 2, 0, L]]
    # Shingle coordinates come from the mesh position, so keep a slope-aligned copy.
    q = np.array(p)
    b.box(V(0, -.045, L / 2), V(w, .08, L), "3a3638", kind=PAINT, m=m)
    for i in range(int(L / .15) + 1):  # real overlapping courses: each butt edge casts a line
        z = i * .15
        z1 = min(z + .16, L + .02)
        if z1 <= z:
            break
        a = T(0, .004, z, .055)
        d = z1 - z
        nx = int(w / .30)
        r = Random(i * 7 + int(w * 10))
        xs = np.sort(np.concatenate([[-w / 2, w / 2], -w / 2 + (np.arange(1, nx) + (i % 2) * .5 - .25) * .30 + np.array([r.uniform(-.03, .03) for _ in range(nx - 1)])]))
        for x0, x1 in zip(xs, xs[1:]):
            g = r.uniform(.72, 1.18)
            c = np.array(rgb("5a5658")) * g * np.array([1 + r.uniform(-.05, .08), 1, 1])
            y = .010 + r.uniform(0, .004)
            mm = m @ a
            b.quad(V(x0 + .003, 0, 0), V(x1 - .003, 0, 0), V(x1 - .003, y, d), V(x0 + .003, y, d), c, V(0, 1, 0), m=mm, rough=.95)
            b.quad(V(x0 + .003, y, d), V(x1 - .003, y, d), V(x1 - .003, y - .014, d), V(x0 + .003, y - .014, d), c * .6, V(0, 0, 1), m=mm, rough=.95)


def _leaves(p, d, size, r, c, wind, b, up=0.4, single=False):
    """Vectorised folded leaves at points p with outward directions d."""
    n = len(p)
    g = np.random.default_rng(r)
    a = d + g.normal(0, .55, (n, 3)) + [0, up, 0]
    a /= np.linalg.norm(a, axis=1)[:, None]
    t = np.cross(a, g.normal(0, 1, (n, 3)))
    t /= np.linalg.norm(t, axis=1)[:, None]
    s = np.cross(a, t)
    z = (size * g.uniform(.65, 1.3, n))[:, None]
    q = np.stack([p - t * z, p + s * z * .52 + a * z * .12, p + t * z, p - s * z * .52 + a * z * .12], 1).reshape(-1, 3)
    nn = np.repeat(a * .55 + d * .6, 4, 0)
    f = np.arange(n)[:, None] * 4
    tr = f + [0, 1, 2] if single else np.concatenate([f + [0, 1, 2], f + [0, 2, 3]])
    if single:
        q[1::4] = q[1::4] * 1.8 - (q[0::4] + q[2::4]) * .4
    col = np.repeat(c * g.uniform(.68, 1.32, (n, 1)) * (1 + g.normal(0, .07, (n, 3))), 4, 0)
    rows_at = b.n
    b.add(q, nn, tr, "ffffff", kind=LEAF, rough=.5, extra=wind)
    b.v[-1][:, 6:9] = np.clip(col, 0, 1)
    b.v[-1][:, 3:6] = nn / np.linalg.norm(nn, axis=1)[:, None]


def _shrub(b, p, rad, n, r, flowers=None):
    g = np.random.default_rng(r.randrange(10**6))
    d = g.normal(0, 1, (n, 3)); d[:, 1] = abs(d[:, 1]) * .9 - .25
    d /= np.linalg.norm(d, axis=1)[:, None]
    q = p + d * rad * g.uniform(.55, 1.0, (n, 1)) * V(1, .85, 1)
    _leaves(q, d, rad * .15, r.randrange(10**6), np.array(rgb("4d6f2e")), .006, b)
    b.ball(p - V(0, rad * .1, 0), (rad * .62, rad * .55, rad * .62), "1c2a12", 12, rough=1)
    if flowers:
        k = n // 5
        _leaves(p + d[:k] * rad * 1.02 * V(1, .9, 1), d[:k], rad * .13, r.randrange(10**6), np.array(rgb(flowers)), .006, b, up=0)


@lru_cache(None)
def tree(seed=1, leaves=6000, size=.20, H=8.5):
    g = np.random.default_rng(seed)
    b = Build()
    tips = []

    def limb(p, d, L, r, k):
        pts, rad = [p], [r]
        for i in range(5):
            d = unit(d + g.normal(0, .13, 3) + V(0, .05 * k, 0))
            p = p + d * L / 5
            pts.append(p); rad.append(r * (1 - .11 * (i + 1)))
        b.tube(pts, rad, "5a4636", [12, 9, 6, 5][k], cap=False, kind=BARK, rough=.95)
        if k == 3:
            tips.extend(pts[2:]); return
        m = [6, 4, 4][k]
        for i in range(m):
            u = pts[2 + (i % 4)] if k else pts[2 + i % 4]
            a = i * 2.4 + g.uniform(0, 1)
            side = unit(np.cross(d, V(cos(a), .1, sin(a))))
            limb(u, unit(d * .55 + side * (.95 if k == 0 else .8)), L * g.uniform(.52, .72), r * .52, k + 1)
        if k:
            tips.append(p)

    limb(V(0, -.2, 0), V(.03, 1, .02), H * .52, H * .030, 0)
    tips = np.array(tips)
    c = np.array([0, H * .62, 0])
    p = tips[g.integers(0, len(tips), leaves)] + g.normal(0, H * .046, (leaves, 3))
    d = p - c
    d /= np.linalg.norm(d, axis=1)[:, None]
    depth = np.clip(np.linalg.norm((p - c) / [H * .42, H * .40, H * .42], axis=1), .35, 1.1)
    _leaves(p, d, size, seed + 5, np.array(rgb("56762f")), .05, b, single=leaves < 2000)
    b.v[-1][:, 6:9] *= np.repeat(depth, 4)[:, None] ** 1.3
    return b.mesh()


@lru_cache(None)
def grass(x0, x1, z0, z1, density, h, seed=0, meadow=False):
    """One wind-driven tile of tapered blades. Skips flagstones, porch and beds."""
    g = np.random.default_rng(seed + int(x0 * 31 + z0 * 17) % 99991)
    n = int((x1 - x0) * (z1 - z0) * density)
    x, z = g.uniform(x0, x1, n), g.uniform(z0, z1, n)
    keep = ~((abs(x) < .63) & (z < 13.25)) & ~((abs(x + .1) < 3.5) & (z < 3.0)) & ~((z < .95) & (z > -7.4) & (abs(x + .4) < 5.2))
    x, z = x[keep], z[keep]
    n = len(x)
    if not n:
        return None
    L = h * g.uniform(.55, 1.35, n) * (1 + .35 * np.sin(x * .9) * np.cos(z * .7))
    a = g.uniform(0, 2 * pi, n)
    s = np.stack([np.cos(a), 0 * a, np.sin(a)], 1)
    f = np.stack([-np.sin(a), 0 * a, np.cos(a)], 1)
    lean = (L * g.uniform(.1, .65, n))[:, None] * f
    w = (.0032 if not meadow else .0042) * g.uniform(.8, 1.5, n)[:, None] * (1 if density > 1000 or density == 620 else 1.6 if density in (600, 300) else 2.6)
    p = np.stack([x, height(x, z) - .004, z], 1)
    up = V(0, 1, 0)
    q = np.stack([p - s * w, p + s * w, p + lean * .3 + up * L[:, None] * .6 - s * w * .75, p + lean * .3 + up * L[:, None] * .6 + s * w * .75, p + lean + up * L[:, None] * .97], 1)
    nn = np.repeat(up * .8 + f * .45, 5, 0)
    i = np.arange(n)[:, None] * 5
    tr = np.concatenate([i + [0, 1, 3], i + [0, 3, 2], i + [2, 3, 4]]) if density > 1000 or density == 620 else i + [0, 1, 4]
    b = Build().add(q, nn, tr, "ffffff", kind=LEAF, rough=.55)
    base = np.array(rgb("6d8a35")) * g.uniform(.6, 1.3, (n, 1)) * (1 + .1 * g.normal(0, 1, (n, 3)))
    dry = g.random(n) < (.13 if meadow else .04)
    base[dry] = np.array(rgb("b9a75e")) * g.uniform(.7, 1.1, (dry.sum(), 1))
    col = base[:, None] * np.array([.42, .42, .85, .85, 1.2])[None, :, None]
    b.v[0][:, 6:9] = np.clip(col.reshape(-1, 3), 0, 1)
    b.v[0][:, 11] = np.tile([0, 0, .35, .35, 1.0], n) * np.repeat(L, 5) * .42
    if meadow:
        k = max(1, n // 60)
        r = g.integers(0, n, k)
        c0 = np.array([rgb(c) for c in ("f4efe2", "f0c944", "b9a4d6", "f4efe2")])[g.integers(0, 4, k)]
        top = q[r, 4] + [0, .03, 0]
        for ang in (0, 1.05, 2.1):
            v = np.stack([np.cos(ang) * np.ones(k), .25 * np.ones(k), np.sin(ang) * np.ones(k)], 1) * .017
            u = np.stack([-np.sin(ang) * np.ones(k), 0 * np.ones(k), np.cos(ang) * np.ones(k)], 1) * .0075
            qq = np.stack([top - v * [1, -1, 1], top + u, top + v, top - u], 1).reshape(-1, 3)
            j = np.arange(k)[:, None] * 4
            b.add(qq, np.tile(V(0, 1, 0), (4 * k, 1)), np.concatenate([j + [0, 1, 2], j + [0, 2, 3]]), "ffffff", kind=LEAF, rough=.7)
            b.v[-1][:, 6:9] = np.repeat(c0, 4, 0)
            b.v[-1][:, 11] = np.repeat(L[r], 4) * .42
    return b.mesh()


def lawn(s, eye, radius=13):
    """Draw only tiles near the camera; density follows distance to avoid shimmer."""
    for i in range(-5, 5):
        for j in range(0, 7):
            x, z = i * 2.0, j * 2.0
            d = np.hypot(x + 1 - eye[0], z + 1 - eye[2])
            if d > radius:
                continue
            m = grass(x, x + 2, z, min(z + 2, 13.3), 1500 if d < (7 if FULL else 5) else 600 if FULL or d < 8 else 260, .062)
            if m is not None:
                s.draw(m, shadow=False)


def meadow(s, eye, x=(-14, 12), z=(14, 100), radius=17):
    for i in range(int(x[0] // 3), int(x[1] // 3) + 1):
        for j in range(int(z[0] // 3), int(z[1] // 3) + 1):
            a, c = i * 3.0, j * 3.0
            d = np.hypot(a + 1.5 - eye[0], c + 1.5 - eye[2])
            if d < radius and c >= 13.4:
                s.draw(grass(a, a + 3, c, c + 3, 620 if d < (9 if FULL else 6) else 300 if FULL or d < 10 else 130, .115, meadow=True), shadow=False)


@lru_cache(None)
def door():
    """Origin on the hinge axis at the leaf's lower corner; leaf extends +X, outside face +Z."""
    b = Build()
    W, H, th, c = DOOR_W, DOOR_H, .045, "1f4c55"
    st = .115
    b.box(V(W / 2, H / 2, 0), V(W - .004, H - .006, th * .45), c, kind=PAINT, bevel=.002)
    xs = [st / 2, W / 2, W - st / 2]
    for x in xs:
        b.box(V(x, H / 2, 0), V(st if x != W / 2 else .095, H - .006, th), c, kind=PAINT, bevel=.004)
    rails = [(.125, .25), (.93, .17), (1.62, .11), (H - .065, .13)]
    for y, h in rails:
        b.box(V(W / 2, y, 0), V(W - .01, h, th), c, kind=PAINT, bevel=.004)
    cols = [((st + W / 2 - .0475) / 2, W / 2 - .0475 - st), ((W - st + W / 2 + .0475) / 2, W / 2 - .0475 - st)]
    for (y0, h0), (y1, h1) in zip(rails, rails[1:]):
        lo, hi = y0 + h0 / 2, y1 - h1 / 2
        for x, w in cols:
            for s in (-1, 1):
                b.box(V(x, (lo + hi) / 2, s * .0125), V(w - .07, hi - lo - .07, .012), c, kind=PAINT, bevel=.0055)
    b.box(V(W / 2, .125, .0235), V(W - .14, .17, .002), "b08d4c", kind=METAL, rough=.32, bevel=.0008)
    # rose, deadbolt, knocker
    for s in (-1, 1):
        b.lathe([(0, 0), (.027, 0), (.027, .006), (.022, .010), (.010, .012), (.010, .030), (0, .030)], "c09a50", 28, kind=METAL, rough=.22, m=T(W - .07, .95, s * th / 2, s * pi / 2))
        b.lathe([(0, 0), (.026, 0), (.026, .010), (.016, .016), (0, .016)], "c09a50", 28, kind=METAL, rough=.22, m=T(W - .07, 1.12, s * th / 2, s * pi / 2))
    b.ball(V(W / 2, 1.50, th / 2 + .008), (.028, .036, .012), "c09a50", 20, kind=METAL, rough=.25)
    a = np.linspace(-.35, pi + .35, 18)
    b.tube([V(W / 2 + .034 * cos(t), 1.455 - .05 * sin(t) + .012, th / 2 + .020) for t in a], .0052, "c09a50", 10, kind=METAL, rough=.22)
    b.box(V(W - .001, .95, 0), V(.003, .13, .026), "c09a50", kind=METAL, rough=.3, bevel=.0005)
    for y in (.22, 1.0, 1.80):
        b.tube([V(.0, y - .05, -th / 2 - .004), V(.0, y + .05, -th / 2 - .004)], .0075, "b9a074", 10, kind=METAL, rough=.35)
    lev = Build()
    for s in (-1, 1):
        lev.tube([V(0, 0, s * .040), V(0, 0, s * .062), V(-.012, 0, s * .068), V(-.06, .001, s * .069), V(-.115, -.004, s * .067)], [.0085, .0085, .0088, .0078, .0068], "c09a50", 12, kind=METAL, rough=.2)
    return b.mesh(), lev.mesh()


HINGE = V(-DOOR_W / 2, DECK + .027, -.045)
LEVER = V(DOOR_W - .07, .95, 0)


def draw_door(s, swing=0.0, lever=0.0):
    """swing in radians into the hallway; lever is its own 0..1 throw. Returns inner grip."""
    m = T(*HINGE, 0, swing)
    leaf, lv = door()
    s.draw(leaf, m)
    k = m @ T(*LEVER, 0, 0, .62 * lever)
    s.draw(lv, k)
    return (k @ np.array([-.075, 0, -.069, 1]))[:3]


TREES = [(-9.5, 5.0, 1, 1.0, .4), (8.6, 2.2, 2, .92, 2.0), (-8.0, -11, 3, 1.15, 1.0), (7.0, -12.5, 1, 1.25, 3.0), (0, -15.5, 2, 1.1, .2),
         (13.5, 15.5, 3, 1.05, 5.0), (-14.5, 18, 2, 1.2, 1.7)]


@lru_cache(None)
def groves():
    r = Random(77)
    out = []
    for i in range(230):
        a, d = r.uniform(0, 2 * pi), r.uniform(48, 620) ** 1.0
        x, z = d * cos(a), 20 + d * sin(a)
        if abs(x) < 24 and z > 0 and z < 170:
            continue
        # hedgerow bias: trees gather along field edges
        if d > 110 and r.random() < .75:
            z = round(z / 95) * 95 + r.uniform(-6, 6)
        out.append((x, z, r.randrange(1, 4), r.uniform(.8, 1.45), r.uniform(0, 6)))
    return out


@lru_cache(None)
def house_parts():
    return split(house(), 2.4)


@lru_cache(None)
def tree_parts(k):
    return split(tree(k, 9000, .17) if FULL else tree(k), 4.0)


@lru_cache(None)
def far_house():
    b = Build()
    b.box(V(-.4, 1.5, -3.6), V(9.6, 3.1, 7.2), WALL, kind=SIDING)
    for q in (-1, 1):
        b.quad(V(-5.6, 3.0, -3.6 + q * 4.0), V(4.8, 3.0, -3.6 + q * 4.0), V(4.8, 5.7, -3.6), V(-5.6, 5.7, -3.6), "5a5658", V(0, 1, q * .7), rough=.95)
    for x in (-5.2, 4.4):
        b.add([[x, 3.05, 0], [x, 3.05, -7.2], [x, 5.6, -3.6]], [[np.sign(x), 0, 0]] * 3, [[0, 1, 2]], WALL, kind=SIDING)
    for x in (-3.3, 0, 2.55):
        b.box(V(x, 1.7, .02), V(1.0, 1.5, .06), "26343d")
    b.box(V(2.4, 5.4, -3.9), V(.7, 1.4, .6), "8b4a3a")
    return b.mesh()


def setting(s, near_trees=True, far_trees=True, cottage=True):
    s.draw(terrain(), shadow=False)
    eye = s.cam[0]
    if cottage:
        s.draw_set(house_parts())
    if near_trees:
        for x, z, k, h, a in TREES:
            s.draw_set(tree_parts(k), T(x, float(height(x, z)), z, 0, a) @ np.diag([h, h, h, 1]))
    if far_trees:
        for x, z, k, h, a in groves():
            s.draw(tree(k + 10, 700, .62) if (x - eye[0]) ** 2 + (z - eye[2]) ** 2 < 110 ** 2 else tree(k + 20, 170, 1.25), T(x, float(height(x, z)), z, 0, a) @ np.diag([h, h, h, 1]), shadow=False)
        for x, z, a in ((-120, 150, 1.0), (170, 210, 2.4), (90, -190, .3), (-210, -60, 1.9)):
            s.draw(far_house(), T(x, float(height(x, z)), z, 0, a), shadow=False)
    s.lamps = [(V(.95, DECK + 1.5, -2.4), (1.0, .62, .30)), (V(.2, DECK + 2.2, -1.2), (.42, .28, .15))]
