"""Bangladeshi traffic: rickshaw, CNG, city bus and car. Forward is +Z, wheels stand on y = 0."""
from functools import lru_cache
from math import sin, cos, pi
from pathlib import Path
import numpy as np
from PIL import Image
from stickman.geom import Shape, Solid, mat, lin, ATLAS, GLASS

ASSET = Path(__file__).with_name("assets") / "rickshaw.npz"


def wheel(r=0.32, w=0.2, hub="b9bec4", spokes=5):
    s = Shape()
    a = np.linspace(0, 2 * pi, 25)[:-1]
    prof = [(r * 0.62, -w / 2), (r * 0.93, -w / 2), (r, -w * 0.32), (r, w * 0.32), (r * 0.93, w / 2), (r * 0.62, w / 2)]
    s.grid([[(x, q * sin(t), q * cos(t)) for t in a] for q, x in prof], "2b2a2c", "dirt", closed=True)
    for d in (-1, 1):
        s.grid([[(d * w * k, q * sin(t), q * cos(t)) for t in a] for q, k in ((0.001, 0.40), (r * 0.18, 0.40), (r * 0.24, 0.30), (r * 0.52, 0.26), (r * 0.64, 0.44))], hub, closed=True, gloss=0.6, flip=d < 0)
        for i in range(spokes):
            t = i * 2 * pi / spokes
            s.grid([[(d * w * 0.335, q * sin(t + e), q * cos(t + e)) for e in (-0.2, 0.2)] for q in (r * 0.28, r * 0.50)], "2a2c30", flip=d > 0)
    return s.done()


class Vehicle:
    """body, plus wheels given as (solid, position, radius, steers)."""

    def __init__(self, body, wheels, half, bars=()):
        self.body, self.wheels, self.half, self.bars = body, wheels, half, bars

    def items(self, p, yaw=0.0, travel=0.0, steer=0.0, bounce=0.0, tint=(1, 1, 1), lean=0.0):
        root = mat(p, yaw)
        B = root @ mat((0, bounce, 0), 0, lean * 0.5, lean)
        out = [(self.body, B, tint)]
        for s, q, r, turn in self.wheels:
            out.append((s, root @ mat(q, steer if turn else 0) @ mat(pitch=travel / r)))
        return out

    def shade(self, p, yaw=0.0):
        return (p, self.half[0] * 1.25, self.half[1] * 1.12, yaw, 0.78)


class Rickshaw(Vehicle):
    def __init__(self, atlas):
        z = np.load(ASSET)
        uv = [atlas.put(Image.fromarray(z[f"tex{i}"]).convert("RGBA")) for i in range(6)]

        def part(n):
            q = z[n + "_v"]
            v = np.zeros((len(q), 15), "f4")
            v[:, :6] = q[:, :6]
            v[:, 8:11] = q[:, 8:11] ** 2.2
            v[:, 11], v[:, 13] = 1, q[:, 11]
            k = q[:, 12].astype(int)
            v[:, 6:8] = q[:, 6:8]
            for i, (u0, v1, u1, v0) in enumerate(uv):
                m = k == i
                w = q[m, 6:8] % 1.0001
                v[m, 6], v[m, 7] = u0 + w[:, 0] * (u1 - u0), v0 + w[:, 1] * (v1 - v0)
                v[m, 12] = ATLAS
            return Solid(v, z[n + "_f"])
        self.parts = {n: part(n) for n in ("body", "crank", "pedalL", "pedalR", "front", "wheel")}
        self.half = 0.62, 1.35

    def items(self, p, yaw=0.0, travel=0.0, steer=0.0, bounce=0.0, tint=(1, 1, 1), lean=0.0):
        P, M = self.parts, mat(p, yaw)
        turn = mat(pitch=travel / 0.355)
        crank = -travel * 0.55 / 0.355
        body = M @ mat((0, 0.355 + bounce, 0))
        C = M @ mat((0, 0.33 + bounce, 0.96), pitch=-crank)
        S = M @ mat((0, 0.80 + bounce, 1.665), steer)
        out = [(P["body"], M @ mat((0, bounce, 0)) @ mat((0, 0.355, 0)), tint), (P["wheel"], M @ mat((-0.47, 0.355, 0)) @ turn), (P["wheel"], M @ mat((0.47, 0.355, 0)) @ turn),
               (P["front"], S @ mat((0, -0.80, -1.665))), (P["wheel"], S @ mat((0, -0.445, 0.075)) @ turn), (P["crank"], C @ mat((0.10, -0.33, -0.96)))]
        return out


def bent(rows, xs):
    """Panel strips along a side profile: rows of (y, z), xs of half widths."""
    return [[(x * h, y, z) for x in (-1, -0.94, 0, 0.94, 1)] for (y, z), h in zip(rows, xs)]


def cng(atlas, plate="ঢাকা মেট্রো-থ ১১-৭৪২৯"):
    """Three-wheel CNG auto-rickshaw with the caged sides seen in Dhaka."""
    s = Shape()
    G, D = "0f7a43", "22282b"
    s.grid(bent([(0.30, 1.28), (0.62, 1.36), (0.98, 1.26), (1.02, 1.12)], (0.30, 0.42, 0.50, 0.52)), G, "paint", gloss=0.55, flip=True)
    for x in (-1, 1):
        s.grid([[(x * w, y, z) for y, w in ((0.28, 0.50), (0.55, 0.62), (0.86, 0.62), (0.90, 0.58))] for z in (1.12, 0.62, 0.55)], G, "paint", gloss=0.5, flip=x > 0)
        s.grid([[(x * w, y, z) for y, w in ((0.28, 0.58), (0.55, 0.66), (0.96, 0.66), (1.00, 0.62))] for z in (0.02, -0.55, -1.12)], G, "paint", gloss=0.5, flip=x > 0)
        s.tube([(x * 0.56, 0.95, 1.14), (x * 0.60, 1.66, 0.78), (x * 0.62, 1.72, 0.5)], 0.022, D)
        for z in (0.56, 0.02, -0.58, -1.10):
            s.tube([(x * 0.62, 0.30, z), (x * 0.63, 1.70, z)], 0.018, D)
        for i in range(7):  # the passenger cage
            s.tube([(x * 0.635, 1.00, -0.02 - i * 0.092), (x * 0.635, 1.66, -0.02 - i * 0.092)], 0.007, "b9bdbd", n=4)
        for y in (1.20, 1.42):
            s.tube([(x * 0.637, y, 0.02), (x * 0.637, y, -0.58)], 0.008, "b9bdbd", n=4)
        s.box((x * 0.45, 0.80, 1.30), (0.14, 0.14, 0.05), "f7f1d8", gloss=0.8, glow=1.2)
        s.box((x * 0.30, 0.82, -1.26), (0.12, 0.10, 0.04), "c8201c", gloss=0.6, glow=0.8)
    roof = [[(x, 1.72 + 0.12 * cos(x / 0.66 * 1.45) + 0.015 * sin(z * 5), z) for x in np.linspace(-0.68, 0.68, 11)] for z in np.linspace(0.92, -1.26, 9)]
    s.grid(roof, "146b3e", "cloth", flip=True, tile=1.4); s.grid(np.array(roof) - (0, 0.03, 0), "2f3a33", "cloth")
    s.quad((-0.68, 1.50, -1.25), (1.36, 0, 0), (0, 0.30, 0), "146b3e", "cloth")
    s.grid(bent([(0.28, -1.18), (0.6, -1.28), (1.05, -1.25), (1.10, -1.18)], (0.58, 0.64, 0.64, 0.6)), G, "paint", gloss=0.5)
    s.quad((0.56, 1.02, 1.12), (-1.12, 0, 0), (0, 0.62, -0.33), "b9d6de", GLASS, gloss=0.95)
    s.box((0, 0.30, -0.05), (1.10, 0.05, 2.3), "3a3d3e", "paint"); s.box((0, 0.62, -0.62), (1.12, 0.14, 0.50), "7c2a26", "cloth"); s.box((0, 0.98, -0.92), (1.12, 0.62, 0.12), "7c2a26", "cloth")
    s.box((0, 0.66, 0.42), (0.62, 0.12, 0.34), "2a2a2d", "cloth"); s.tube([(-0.30, 1.00, 0.90), (0, 0.94, 0.98), (0.30, 1.00, 0.90)], 0.018, D); s.tube([(0, 0.94, 0.98), (0, 0.45, 1.16)], 0.03, D)
    u = atlas.sign(plate, bg="0f5f36", fg="ffffff", w=420, h=90, wear=0.3)
    s.quad((0.30, 0.42, 1.385), (-0.60, 0, 0), (0, 0.13, 0), "ffffff", ATLAS, uv=(u[2], u[1], u[0], u[3])); s.quad((-0.30, 0.68, -1.29), (0.60, 0, 0), (0, 0.13, 0), "ffffff", ATLAS, uv=(u[2], u[1], u[0], u[3]))
    w = wheel(0.21, 0.12, spokes=4)
    return Vehicle(s.done(), [(w, (0, 0.21, 1.10), 0.21, True), (w, (-0.52, 0.21, -0.82), 0.21, False), (w, (0.52, 0.21, -0.82), 0.21, False)], (0.62, 1.28))


def bus(atlas, color="c4342b", band="f3e2b8", name="সোনার বাংলা পরিবহন", route="মিরপুর-গুলিস্তান", seed=0):
    """A worn single-deck city bus: 9.4 m by 2.4 m, dented and repainted."""
    r = np.random.default_rng(seed)
    s = Shape()
    L, W, H = 9.4, 2.4, 3.05
    n = 40

    def side(x, y0, y1, c, layer="paint", **kw):
        ys, zs = np.linspace(y0, y1, 5), np.linspace(-L / 2, L / 2, n)
        dent = r.random((n, 5)) ** 5 * 0.055
        g = [[(x * (W / 2 - dent[i, j]), y, z) for j, y in enumerate(ys)] for i, z in enumerate(zs)]
        s.grid(g, c, layer, flip=x > 0, **kw)
    for x in (-1, 1):
        side(x, 0.42, 1.02, color, gloss=0.42); side(x, 1.02, 1.30, band, gloss=0.4); side(x, 2.32, H - 0.12, color, gloss=0.42)
        z = -L / 2
        while z < L / 2 - 0.2:  # window posts, glass, and arms of dust below
            s.box((x * (W / 2 - 0.01), 1.81, z + 0.05), (0.05, 1.04, 0.10), color, "paint", gloss=0.4)
            z += 0.98
        s.quad((x * (W / 2 - 0.05), 1.30, -L / 2 * -x), (0, 0, -x * L), (0, 1.02, 0), "7fa0aa", GLASS, gloss=0.96)
        s.box((x * (W / 2 - 0.005), 1.80, 0), (0.03, 0.03, L), "3a3a3c")
        u = atlas.sign(name, bg=color, fg="fff3cf", w=1100, h=110, wear=0.8, seed=seed)
        s.quad((x * (W / 2 + 0.012), 0.55, x * 3.0), (0, 0, -x * 6.0), (0, 0.42, 0), "ffffff", ATLAS, uv=u)
    arc = [(-W / 2, H - 0.12), (-W / 2 + 0.10, H - 0.02), (-0.5, H + 0.05), (0.5, H + 0.05), (W / 2 - 0.10, H - 0.02), (W / 2, H - 0.12)]
    s.grid([[(x, y, z) for x, y in arc] for z in np.linspace(L / 2, -L / 2, 7)], "d9cfb6", "paint", flip=True)
    for z in (L / 2, -L / 2):
        d = 1 if z > 0 else -1
        s.quad((-W / 2 * d, 0.42, z), (W * d, 0, 0), (0, 0.95, 0), color, "paint", gloss=0.42, step=0.6)
        s.quad((-W / 2 * d, 2.42, z), (W * d, 0, 0), (0, 0.55, 0), color, "paint", gloss=0.42)
        s.quad((-W / 2 * d, 1.37, z - d * 0.03), (W * d, 0, 0), (0, 1.05, 0), "87a7b1", GLASS, gloss=0.96)
        for x in (-W / 2 + 0.05, 0, W / 2 - 0.05):
            s.box((x, 1.90, z), (0.07, 1.08, 0.05), "2c2c2e")
        s.box((0, 0.42, z + d * 0.09), (W * 0.98, 0.22, 0.14), "c9c6bc", "paint", gloss=0.3)
        for x in (-0.88, 0.88):
            s.box((x, 0.80, z + d * 0.03), (0.34, 0.22, 0.05), "fbf3d6" if d > 0 else "c5201a", gloss=0.8, glow=1.5 if d > 0 else 0.8)
        u = atlas.sign(route, bg="f0c02a" if d > 0 else "20242c", fg="7a1512" if d > 0 else "ffe9a8", w=760, h=130, seed=seed + 1)
        s.quad((-0.95 * d, 2.50, z + d * 0.012), (1.90 * d, 0, 0), (0, 0.34, 0), "ffffff", ATLAS, uv=u)
    for i in range(8):
        for x in (-0.72, 0.72):
            s.box((x, 1.18, -3.9 + i * 0.95), (0.80, 0.75, 0.12), "2f4f77", "cloth")
    s.box((0, 0.62, 0), (W - 0.1, 0.06, L - 0.1), "4a4644", "wood")
    for x in (-1, 1):
        s.box((x * 1.36, 1.95, L / 2 + 0.12), (0.18, 0.36, 0.05), "1f2022")
        for z in (3.0, -2.7):
            s.box((x * (W / 2 - 0.10), 0.48, z), (0.24, 0.62, 1.16), "19191b")
    w = wheel(0.48, 0.28, hub="8a8f94", spokes=8)
    return Vehicle(s.done(), [(w, (x * 1.09, 0.48, z), 0.48, z > 0) for x in (-1, 1) for z in (3.0, -2.7)], (1.25, 4.75))


def car(atlas, color="e8e6df"):
    """A small sedan, 4.2 m."""
    s = Shape()
    st = [(-2.08, 0.52, 0.86, 0.70), (-1.96, 0.34, 0.98, 0.80), (-1.2, 0.28, 1.00, 0.85), (-0.4, 0.26, 0.98, 0.86), (0.5, 0.26, 0.96, 0.86), (1.2, 0.28, 0.92, 0.85), (1.85, 0.34, 0.80, 0.80), (2.08, 0.46, 0.66, 0.66)]
    g = [[(-w * 0.93, y0, z), (-w, y0 + 0.16, z), (-w, y1 - 0.16, z), (-w * 0.93, y1 - 0.03, z), (-w * 0.55, y1, z), (0, y1 + 0.012, z), (w * 0.55, y1, z), (w * 0.93, y1 - 0.03, z), (w, y1 - 0.16, z), (w, y0 + 0.16, z), (w * 0.93, y0, z)] for z, y0, y1, w in st]
    s.grid(g, color, "plain", gloss=0.8)
    for i, d in ((0, -1), (-1, 1)):
        q = np.array(g[i]); s.grid([q, q * (0.01, 0, 1) + (0, q[:, 1].mean(), 0)], color, "plain", gloss=0.8, flip=d < 0)
    top = [(-1.35, 0.99, 0.80), (-0.85, 1.38, 0.62), (-0.2, 1.46, 0.62), (0.35, 1.42, 0.62), (1.02, 0.96, 0.80)]
    s.grid([[(-w * 0.86, y - 0.015, z), (-w * 0.5, y, z), (0, y + 0.02, z), (w * 0.5, y, z), (w * 0.86, y - 0.015, z)] for z, y, w in top[1:4]], color, "plain", gloss=0.8)
    for a, b in ((0, 1), (3, 4)):
        (z0, y0, w0), (z1, y1, w1) = top[a], top[b]
        s.grid([[(-w0 * 0.92, y0, z0), (0, y0 + 0.02, z0), (w0 * 0.92, y0, z0)], [(-w1 * 0.92, y1, z1), (0, y1 + 0.02, z1), (w1 * 0.92, y1, z1)]], "6f8f99", GLASS, gloss=0.97)
    for x in (-1, 1):
        s.grid([[(x * w, y, z), (x * 0.835, 0.95, zz)] for (z, y, w), zz in zip(top, (-1.35, -0.85, -0.2, 0.35, 1.02))], "6f8f99", GLASS, gloss=0.97, flip=x < 0)
        for a, b in ((0, 1), (3, 4)):
            s.tube([(x * top[a][2] * 0.95, top[a][1], top[a][0]), (x * top[b][2] * 0.95, top[b][1], top[b][0])], 0.035, color, gloss=0.8)
        s.tube([(x * 0.60, 1.44, -0.25), (x * 0.83, 0.96, -0.30)], 0.030, "26282b")
        s.box((x * 0.58, 0.72, 2.0), (0.34, 0.13, 0.10), "fbf6e2", gloss=0.9, glow=1.6); s.box((x * 0.58, 0.82, -2.03), (0.30, 0.12, 0.08), "c01c18", gloss=0.8, glow=0.8)
        for z in (1.28, -1.25):
            s.box((x * 0.74, 0.42, z), (0.30, 0.44, 0.76), "131314")
    s.box((0, 0.50, 2.07), (0.9, 0.16, 0.05), "1b1c1e", gloss=0.5); s.box((0, 0.62, -0.1), (1.4, 0.12, 2.2), "3a3634", "cloth")
    for z in (-0.7, 0.25):
        s.box((0, 0.92, z - 0.25), (1.3, 0.55, 0.14), "4a4441", "cloth")
    w = wheel(0.31, 0.20)
    return Vehicle(s.done(), [(w, (x * 0.76, 0.31, z), 0.31, z > 0) for x in (-1, 1) for z in (1.28, -1.25)], (0.86, 2.1))
