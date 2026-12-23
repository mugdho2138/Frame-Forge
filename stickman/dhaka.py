"""A Dhaka lane: shops with painted boards, balconies, grilles, water tanks, tangled wires, a tea stall and flame trees.

The street runs along Z. Road edge at |x| = 4.4, shop fronts at |x| = 7.4, eye level views look best along -Z.
"""
from math import sin, cos, pi
import numpy as np
from stickman.geom import Shape, mat, ATLAS, GLASS
from stickman.lettering import Atlas
from stickman.render import Set, NOON
from stickman import words

ROAD, FRONT, KERB = 4.4, 7.4, 0.17
PAINTS = ("2f9f95", "e3a53a", "d98072", "8fc1a9", "e9dcc0", "b9cfe0", "c9583f", "efc873", "7fb3c9", "d7b7a0", "a4c46f", "e6e2d8")
GOODS = ("d8352a", "f0b62a", "2f7fc4", "35a05a", "f4f0e4", "e76f2c", "8a3f98", "23b1b5", "f2d15c", "b8262f")


class Lane:
    def __init__(self, seed=5, language="bn"):
        self.w = words.get(language)
        self.s, self.a, self.r = Shape(), Atlas(), np.random.default_rng(seed)
        self.boards = [self.a.sign(t, u, bg, fg, frame=f, seed=i) for i, (t, u, bg, fg, f) in enumerate(self.w["signs"])]
        self.n = 0
        self.packs = self.a.packets(self.w["packets"])

    def pack(self, p, d, face, glow=0.0):
        """A boxed product: a plain box with a printed front on side face ('+z', '+x' or '-x')."""
        s, r = self.s, self.r
        s.box(p, d, r.choice(GOODS), "paint", skip="-y" + face)
        (x, y, z), (w, h, l) = p, np.asarray(d) / 2
        a, u = {"+z": ((x - w, y - h, z + l), (2 * w, 0, 0)), "+x": ((x + w, y - h, z + l), (0, 0, -2 * l)), "-x": ((x - w, y - h, z - l), (0, 0, 2 * l))}[face]
        s.quad(a, u, (0, 2 * h, 0), "ffffff", ATLAS, uv=self.packs[r.integers(len(self.packs))], step=9, glow=glow)

    # ---- building kit, drawn with the front on local +Z ---------------------------------------------------------
    def window(self, x, y, w, h, wall, detail):
        s, r = self.s, self.r
        s.quad((x - w / 2, y, 0.015), (w, 0, 0), (0, h, 0), r.choice(["2a3a40", "1f2f38", "33454a"]), gloss=0.93, glow=float(r.random() < 0.35) * 2.2, step=3)
        if r.random() < 0.6:
            c = r.choice(["c9a24a", "b9485a", "6f97b0", "d9d2bd"])
            k = r.uniform(0.2, 0.45)
            s.quad((x - w / 2, y, 0.022), (w * k, 0, 0), (0, h, 0), c, "cloth", step=3)
        f = "e8e2d2" if r.random() < 0.5 else "6b4a30"
        for dx in (-w / 2, 0, w / 2):
            s.box((x + dx, y + h / 2, 0.04), (0.07 if dx else 0.05, h, 0.08), f, skip="-z")
        for dy in (0, h):
            s.box((x, y + dy, 0.04), (w + 0.07, 0.07, 0.08), f, skip="-z")
        s.box((x, y + h + 0.20, 0.26), (w + 0.45, 0.08, 0.52), "cfc8ba", "concrete", skip="-z", step=0.8)
        s.box((x, y - 0.06, 0.08), (w + 0.25, 0.07, 0.16), "cfc8ba", "concrete", skip="-z")
        if detail:
            for i in range(int(w / 0.15)):
                s.box((x - w / 2 + 0.08 + i * 0.15, y + h / 2, 0.10), (0.018, h, 0.018), "2f3436", skip="-z-y+y")
            for dy in (0.3, 0.7):
                s.box((x, y + h * dy, 0.10), (w, 0.02, 0.02), "2f3436", skip="-z")

    def balcony(self, x, y, w, wall, detail):
        s, r = self.s, self.r
        d = 1.05
        s.box((x, y - 0.07, d / 2), (w, 0.15, d), "d6cfc0", "concrete", skip="-z", step=0.8)
        s.quad((x - w * 0.36, y, 0.012), (0.85, 0, 0), (0, 2.1, 0), "6b4326", "wood", step=3); s.quad((x + 0.05, y + 0.8, 0.012), (w * 0.34, 0, 0), (0, 1.2, 0), "22313a", gloss=0.9, step=3)
        g = r.choice(["8a2f2a", "2f5f7a", "e6e2d6", "3d3f42"])
        s.box((x, y + 0.98, d - 0.04), (w, 0.06, 0.06), g, "paint")
        for sx in (-1, 1):
            s.box((x + sx * (w / 2 - 0.03), y + 0.98, d / 2), (0.06, 0.06, d), g, "paint")
        for i in range(int(w / (0.14 if detail else 0.28)) + 1):
            s.box((x - w / 2 + 0.03 + i * (0.14 if detail else 0.28), y + 0.48, d - 0.04), (0.022, 0.96, 0.022), g, skip="-y+y")
        for i in range(5):
            for sx in (-1, 1):
                s.box((x + sx * (w / 2 - 0.03), y + 0.48, 0.15 + i * 0.18), (0.022, 0.96, 0.022), g, skip="-y+y")
        if r.random() < 0.75:  # washing
            z, q = d - 0.02, x - w / 2 + 0.15
            while q < x + w / 2 - 0.5:
                k, h = r.uniform(0.32, 0.6), r.uniform(0.55, 0.95)
                c = r.choice(["d23c3c", "f2eee2", "3a78b5", "f0b93a", "3f9a63", "b04f8e", "e8875a"])
                g_ = [[(q + k * i / 6, y + 1.02 - h * j / 4, z + 0.05 + 0.045 * sin(i * 1.7 + q * 9) * (0.3 + j / 4)) for i in range(7)] for j in range(5)]
                s.grid(g_, c, "cloth", tile=0.8)
                q += k + r.uniform(0.05, 0.3)
        if r.random() < 0.5:
            for i in range(3):
                q = x - w / 2 + 0.3 + i * 0.45
                s.lathe([(0.10, 0), (0.14, 0.22), (0.12, 0.22), (0.001, 0.20)], "a8512f", "plain", n=8, p=(q, y, d - 0.25)); self.bush((q, y + 0.42, d - 0.25), 0.26, 5)

    def bush(self, p, size, n, green="4f8a35"):
        r = self.r
        for i in range(n):
            a, t = r.uniform(0, pi), r.uniform(-0.6, 0.6)
            u = np.array([cos(a), 0, sin(a)]) * size * 2
            v = np.array([-sin(a) * sin(t), cos(t), cos(a) * sin(t)]) * size * 2
            c = np.asarray(p) + r.normal(0, size * 0.35, 3)
            self.s.quad(c - u / 2 - v / 2, u, v, green, "leaf", uv=(0, 0, 1, 1), step=9)

    def shop(self, x, w, kind, board):
        """One bay: a real room behind the street line, or a rolled shutter."""
        s, r = self.s, self.r
        h, d = 2.75, 2.8
        s.box((x, h + 0.42, 0.06), (w, 0.84, 0.14), "ded6c4", "concrete", skip="-z", step=0.9)
        s.quad((x - w / 2 + 0.06, h + 0.05, 0.20), (w - 0.12, 0, 0), (0, min(0.86, (w - 0.12) * 190 / 768), 0.05), "ffffff", ATLAS, uv=board, glow=0.55, step=1.0)
        s.box((x, h + 0.02, 0.17), (w - 0.06, 0.05, 0.12), "3a3533")
        if kind == "shut":
            c = r.choice(["7f8c8d", "2f7a68", "35618a", "9a8f7c"])
            s.quad((x - w / 2 + 0.1, 0, -0.12), (w - 0.2, 0, 0), (0, h, 0), c, "shutter", tile=2.2, step=0.8, gloss=0.18)
            s.box((x, 0.06, -0.10), (w - 0.2, 0.12, 0.05), "4a4d4f"); s.box((x, 0.25, -0.08), (0.14, 0.10, 0.05), "caa63d", gloss=0.6)
            return
        wall = r.choice(["e8dcc2", "b9d3c8", "e4c9a8", "c9d6e2"])
        X0, X1 = x - w / 2 + 0.08, x + w / 2 - 0.08
        s.quad((X0, 0.02, 0), (X1 - X0, 0, 0), (0, 0, -d), "b8ab98", "tile", tile=2.0, step=0.8)
        s.quad((X0, 0, -d), (X1 - X0, 0, 0), (0, h, 0), wall, "plaster", tile=2.5, step=0.7)
        s.quad((X0, 0, 0), (0, 0, -d), (0, h, 0), wall, "plaster", tile=2.5, step=0.7); s.quad((X1, 0, -d), (0, 0, d), (0, h, 0), wall, "plaster", tile=2.5, step=0.7)
        s.quad((X0, h, -d), (X1 - X0, 0, 0), (0, 0, d), "cfc8bb", "concrete", step=0.9)
        s.box((x, h - 0.16, -d * 0.45), (1.2, 0.05, 0.10), "fffbe8", glow=4.5)
        for lv in range(4):
            y = 0.75 + lv * 0.52
            s.box((x, y - 0.03, -d + 0.20), (X1 - X0, 0.04, 0.38), "8a5f3a", "wood")
            q = X0 + 0.06
            while q < X1 - 0.12:
                k, hh = r.uniform(0.09, 0.21), r.uniform(0.18, 0.38)
                if r.random() < 0.9:
                    self.pack((q + k / 2, y + hh / 2, -d + 0.22), (k * 0.92, hh, 0.22), "+z")
                q += k
        for sx, X in ((1, X0), (-1, X1)):  # side shelves, the ones a passing camera sees
            for lv in range(4):
                y = 0.55 + lv * 0.55
                s.box((X + sx * 0.15, y - 0.03, -d * 0.52), (0.30, 0.04, d * 0.80), "8a5f3a", "wood", step=1.2)
                q = -d * 0.12
                while q > -d * 0.90:
                    k, hh = r.uniform(0.10, 0.24), r.uniform(0.20, 0.42)
                    if r.random() < 0.88:
                        self.pack((X + sx * 0.15, y + hh / 2, q - k / 2), (0.24, hh, k * 0.92), "+x" if sx > 0 else "-x")
                    q -= k
        cw = (X1 - X0) * 0.66
        s.box((X0 + cw / 2 + 0.05, 0.47, -0.55), (cw, 0.94, 0.55), r.choice(["7a4a28", "2f6d7a", "a63c2e", "d8c8a4"]), "wood", step=0.6)
        for i in range(int(cw / 0.24)):  # jars and trays on the counter
            q = X0 + 0.18 + i * 0.24
            if r.random() < 0.55:
                s.lathe([(0.075, 0), (0.085, 0.04), (0.085, 0.17), (0.055, 0.21)], r.choice(GOODS), n=8, p=(q, 0.94, -0.42), gloss=0.7); s.lathe([(0.06, 0.21), (0.06, 0.25), (0.001, 0.25)], "c22a22", n=8, p=(q, 0.94, -0.42))
            else:
                s.box((q, 1.00, -0.45), (0.20, 0.12, 0.26), r.choice(GOODS), "paint")
        for i in range(int(w / 0.34)):  # packets on strings
            q = X0 + 0.15 + i * 0.34
            if r.random() < 0.72:
                c, m = r.choice(GOODS), r.integers(3, 6)
                for j in range(m):
                    self.pack((q, h - 0.22 - j * 0.21, -0.06), (0.15, 0.19, 0.035), "+z")
        if r.random() < 0.8:
            a, b = r.choice(["c8322f", "1f7a4d", "245a9c", "d98a1f"]), "f2ead6"
            n = max(4, int(w / 0.42))
            for i in range(n):
                q = x - w / 2 + w * i / n
                s.quad((q, h - 0.42, 1.35), (w / n, 0, 0), (0, 0.42, -1.18), a if i % 2 else b, "cloth", step=0.7); s.quad((q, h - 0.62, 1.36), (w / n, 0, 0), (0, 0.21, -0.01), a if i % 2 else b, "cloth", step=3)
            for sx in (-1, 1):
                s.tube([(x + sx * (w / 2 - 0.08), h - 0.42, 1.33), (x + sx * (w / 2 - 0.08), h - 0.10, 0.15)], 0.014, "55585a", n=5)

    def building(self, side, z, w, floors, paint, detail=True, depth=10.5):
        s, r = self.s, self.r
        s.at(mat((side * FRONT, KERB, z), -side * pi / 2))
        G, F = 3.62, 3.05
        H = G + floors * F
        layer = "brick" if paint in ("c9583f",) else "plaster"
        c = {"brick": "c4674c"}.get(layer, paint)
        tl = 1.7 if layer == "brick" else 5.0
        s.quad((-w / 2, G, 0), (w, 0, 0), (0, H - G, 0), c, layer, tile=tl, step=1.0)
        for sx in (-1, 1):
            s.quad((sx * w / 2, 0, -depth if sx < 0 else 0), (0, 0, depth if sx < 0 else -depth), (0, H, 0), "c9bfae" if r.random() < 0.6 else c, "plaster" if r.random() < 0.5 else "brick", tile=3, step=1.8)
        s.quad((-w / 2, H, 0), (w, 0, 0), (0, 0, -depth), "bdb5a6", "concrete", tile=3, step=1.6)
        n = max(1, round(w / 3.5)); b = w / n
        for i in range(n):
            x = -w / 2 + b * (i + 0.5)
            self.shop(x, b, "shut" if r.random() < 0.26 else "open", self.boards[self.n % len(self.boards)])
            self.n += 5
        for i in range(n + 1):
            s.box((-w / 2 + b * i, G / 2, -0.04), (0.26, G, 0.34), "d8d0bf", "concrete", step=0.9)
        s.box((0, 0.04, 0.55), (w, 0.10, 1.1), "a9a294", "concrete", step=0.8, skip="-y")
        m = max(2, round(w / 3.0)); e = w / m
        bal = r.integers(0, m)
        for f in range(floors):
            y = G + f * F
            s.box((0, y + 0.02, 0.05), (w, 0.16, 0.12), "ded7c8", "concrete", skip="-z", step=1.0)
            for i in range(m):
                x = -w / 2 + e * (i + 0.5)
                if i == bal or (r.random() < 0.18):
                    self.balcony(x, y + 0.16, min(e - 0.3, 2.7), c, detail)
                else:
                    self.window(x, y + 1.0, min(1.5, e - 0.8), 1.35, c, detail)
                    if r.random() < 0.38:
                        s.box((x + 0.1, y + 0.42, 0.24), (0.82, 0.56, 0.34), "e9e8e2", "paint", gloss=0.2); self.fan(x - 0.05, y + 0.42)
        for x in (-w / 2 + 0.22, w / 2 - 0.22):
            if r.random() < 0.8:
                s.tube([(x, 0.2, 0.10), (x, H - 0.3, 0.10)], 0.055, r.choice(["7a4a32", "c9c4b8", "4d5a5e"]), n=7)
                for f in range(floors):
                    s.box((x, G + f * F + 1.2, 0.09), (0.16, 0.05, 0.15), "4a4a4a")
        # roof
        for a_, d_ in (((0, H + 0.45, -0.08), (w, 0.9, 0.16)), ((-w / 2 + 0.08, H + 0.45, -depth / 2), (0.16, 0.9, depth)), ((w / 2 - 0.08, H + 0.45, -depth / 2), (0.16, 0.9, depth)), ((0, H + 0.45, -depth), (w, 0.9, 0.16))):
            s.box(a_, d_, c, "plaster", tile=4, step=1.3)
        tx = r.uniform(-w / 4, w / 4)
        s.box((tx, H + 1.2, -depth * 0.7), (2.8, 2.4, 2.8), "d3cabb", "plaster", tile=3, step=1.2)
        self.tank(tx + 0.2, H + 2.4, -depth * 0.7)
        if r.random() < 0.7:
            self.tank(-tx, H + 0.1, -2.2)
        for x in np.linspace(-w / 2 + 0.2, w / 2 - 0.2, m + 1):  # columns left for the next floor
            if r.random() < 0.7:
                s.box((x, H + 1.15, -0.2), (0.26, 0.7, 0.26), "aca596", "concrete")
                for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    k = r.uniform(-0.12, 0.12, 2)
                    s.tube([(x + i * 0.08, H + 1.5, -0.2 + j * 0.08), (x + i * 0.08 + k[0], H + 2.5, -0.2 + j * 0.08 + k[1])], 0.011, "7d4a33", n=4)
        s.at()

    def fan(self, x, y):
        s = self.s
        a = np.linspace(0, 2 * pi, 15)[:-1]
        s.grid([[(x + q * cos(t), y + q * sin(t), 0.415) for t in a] for q in (0.001, 0.20)], "2e3336", closed=True, flip=False)
        s.grid([[(x + q * cos(t), y + q * sin(t), 0.425) for t in a] for q in (0.19, 0.22)], "c9c8c2", closed=True)

    def tank(self, x, y, z):
        c = "1f2226" if self.r.random() < 0.7 else "2c5f9a"
        s = self.s
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            s.box((x + i * 0.4, y + 0.25, z + j * 0.4), (0.12, 0.5, 0.12), "a59d8e", "concrete")
        p = [(0.001, 0.5), (0.58, 0.5)]
        for i in range(5):
            p += [(0.62, 0.56 + i * 0.22), (0.58, 0.70 + i * 0.22)]
        s.lathe(p + [(0.52, 1.72), (0.22, 1.88), (0.22, 1.96), (0.001, 1.97)], c, n=16, p=(x, y, z), gloss=0.35)

    # ---- street -------------------------------------------------------------------------------------------------
    def ground(self, z0, z1):
        s, r = self.s, self.r
        L = z1 - z0
        s.quad((-ROAD, 0, z1), (2 * ROAD, 0, 0), (0, 0, -L), "77736f", "asphalt", tile=5.0, step=0.75)
        for d in (-1, 1):
            x0 = d * ROAD
            s.quad((min(x0, d * (FRONT + 0.1)), KERB, z1), (FRONT + 0.1 - ROAD, 0, 0), (0, 0, -L), "b5a898", "pavers", tile=2.4, step=0.6)
            z = z1
            while z > z0:  # painted kerb stones
                s.box((x0 + d * 0.09, KERB / 2, z - 0.42), (0.22, KERB + 0.03, 0.82), "e8e2d2" if int(z / 0.86) % 2 else "2d2c2c", "concrete", skip="-y"); z -= 0.86
            s.quad((min(x0, x0 - d * 0.55), 0.006, z1), (0.55, 0, 0), (0, 0, -L), "57504a", "dirt", tile=2.0, step=0.9)
        for z in np.arange(z1 - 2, z0, -4.2):
            s.quad((-0.07, 0.010, z), (0.14, 0, 0), (0, 0, -2.2), "d9cfae", "paint", tile=1.5, step=3)
        for i in range(int(L / 7)):  # shallow puddles and patches
            x, z, a = r.choice([-1, 1]) * r.uniform(ROAD - 1.3, ROAD - 0.5), r.uniform(z0, z1), r.uniform(0.18, 0.42)
            k = np.linspace(0, 2 * pi, 19)[:-1]
            e = a * (1 + 0.22 * np.sin(k * 2 + z) + 0.14 * np.sin(k * 3 + x * 3))
            wet = False
            s.grid([[(x + q * u * cos(t) * 1.0, 0.008, z + q * u * sin(t) * 2.6) for t, u in zip(k, e)] for q in (0.001, 1)], "4a4540" if wet else "5f5a56", "plain" if wet else "asphalt", closed=True, flip=True, gloss=0.86 if wet else 0, tile=3)
        for i in range(int(L * 2.2)):  # litter, leaves, pebbles
            d = r.choice([-1, 1]); x, z = d * (ROAD - r.exponential(0.35)), r.uniform(z0, z1)
            s.at(mat((x, 0.012, z), r.uniform(0, 6)))
            k = r.uniform(0.04, 0.13)
            s.quad((0, 0, 0), (k, r.uniform(0, 0.02), 0), (0, 0.01, -k * 0.7), r.choice(["d8cfb4", "7a8f3f", "b5722f", "c9d3d8", "a63a30"]), step=9)
        s.at()

    def crossing(self, z):
        for x in np.arange(-ROAD + 0.5, ROAD - 0.3, 0.95):
            self.s.quad((x, 0.012, z), (0.5, 0, 0), (0, 0, -2.6), "e6e0cf", "paint", tile=1.1, step=1)

    def pole(self, x, z, transformer=False):
        s, r = self.s, self.r
        d = -1 if x > 0 else 1
        s.at(mat((x, KERB, z)))
        s.tube([(0, 0, 0), (0, 8.6, 0)], (0.17, 0.11), "b4aa9b", "concrete", n=8)
        for y in (7.6, 8.2):
            s.box((0, y, 0), (1.9, 0.10, 0.10), "5a4632", "wood")
            for i in (-0.8, -0.4, 0.4, 0.8):
                s.lathe([(0.03, 0), (0.05, 0.05), (0.03, 0.1), (0.045, 0.15), (0.001, 0.18)], "7a3f28", n=6, p=(i, y + 0.05, 0), gloss=0.5)
        if transformer:
            s.lathe([(0.001, 0), (0.33, 0), (0.33, 0.95), (0.001, 1.0)], "7f8a8c", "paint", n=12, p=(d * 0.52, 5.9, 0)); s.box((d * 0.25, 5.85, 0), (0.9, 0.08, 0.7), "4a4d4f")
            for i in range(8):
                a = i * pi / 4; s.box((d * 0.52 + 0.36 * cos(a), 6.35, 0.36 * sin(a)), (0.05, 0.7, 0.05), "6d7779")
        for i in range(5):  # coils of spare cable
            y, q = 5.2 + r.uniform(-0.6, 0.9), r.uniform(0.20, 0.38)
            t = np.linspace(0, 2 * pi, 15)
            s.tube(np.stack([d * 0.2 + q * np.cos(t), y + q * 1.2 * np.sin(t), 0.12 + 0.05 * np.sin(3 * t + i)], 1), 0.016, "1b1b1d", n=4)
        s.box((d * 0.14, 1.75, 0), (0.05, 0.55, 0.42), r.choice(["d9b23a", "e4e0d2", "a83a32"]), "paint")
        s.box((d * 0.8, 6.9, 0), (1.5, 0.06, 0.06), "6b6f71"); s.box((d * 1.55, 6.86, 0), (0.5, 0.08, 0.18), "f6efd2", glow=5.0)
        s.at()

    def wires(self, a, b, n=9, spread=0.45, sag=0.9):
        r = self.r
        a, b = np.asarray(a, float), np.asarray(b, float)
        for i in range(n):
            o, q = r.normal(0, spread, 3) * (1, 0.8, 0.2), r.normal(0, spread, 3) * (1, 0.8, 0.2)
            t = np.linspace(0, 1, 9)[:, None]
            p = (a + o) * (1 - t) + (b + q) * t
            p[:, 1] -= (sag * r.uniform(0.3, 1.4)) * 4 * (t * (1 - t))[:, 0]
            self.s.tube(p, r.uniform(0.010, 0.020), "18181b", n=3)

    def flags(self, a, b, n=26, sag=0.8):
        a, b = np.asarray(a, float), np.asarray(b, float)
        f = lambda t: a + (b - a) * t - np.array([0, sag * 4 * t * (1 - t), 0])
        self.s.tube([f(t) for t in np.linspace(0, 1, 12)], 0.008, "e8e2d2", n=3)
        for i in range(n):
            p, q = f((i + 0.1) / n), f((i + 0.9) / n)
            m = (p + q) / 2 - (0, 0.36, 0.05 * sin(i * 2.1))
            self.s.add([p, q, m], np.tile(np.cross(q - p, m - p), (3, 1)), [(0, 0), (0.3, 0), (0.15, 0.3)], [[0, 1, 2]], ("d23c3c", "f2c230", "2f9f63", "2f7fc4", "f4f0e4")[i % 5], "cloth")

    def tree(self, x, z, h=6.5, flower="e2401f", n=150, spread=2.9):
        s, r = self.s, self.r
        y0 = KERB if abs(x) > ROAD else 0
        s.box((x, y0 + 0.12, z), (1.5, 0.30, 1.5), "b0503a", "brick", step=0.7, tile=1.5); s.quad((x - 0.62, y0 + 0.275, z + 0.62), (1.24, 0, 0), (0, 0, -1.24), "5a4230", "dirt")
        q = np.array([x, y0, z], float); pts = [q.copy()]
        for i in range(6):
            q = q + (r.normal(0, 0.10), h * 0.5 / 6, r.normal(0, 0.10)); pts.append(q.copy())
        s.tube(pts, np.linspace(0.23, 0.15, 7), "7a604a", "bark", n=9)
        for i in range(8):
            a, k = i * 2.4 + r.uniform(-0.3, 0.3), r.uniform(0.5, 1.0)
            e = q + (cos(a) * spread * 0.75 * k, h * 0.30 + r.uniform(-0.3, 0.6), sin(a) * spread * 0.75 * k)
            m = (q + e) / 2 + (0, 0.35, 0)
            s.tube([q - (0, r.uniform(0, 0.7), 0), m, e], (0.10, 0.06, 0.025), "7a604a", "bark", n=6)
        c = q + (0, h * 0.30, 0)
        for i in range(n):
            u = r.normal(size=3); u /= np.linalg.norm(u); u *= r.uniform(0.55, 1.0) ** 0.5
            p = c + u * (spread, h * 0.22, spread)
            a, t, k = r.uniform(0, pi), r.uniform(-1.0, 1.0), r.uniform(0.55, 0.95)
            U = np.array([cos(a), 0, sin(a)]) * k * 2; W = np.array([-sin(a) * sin(t), cos(t), cos(a) * sin(t)]) * k * 2
            red = flower and u[1] > -0.25 and r.random() < 0.62
            n0 = u * (1, 1.2, 1) + (0, 0.35, 0)
            s.add([p - U / 2 - W / 2, p + U / 2 - W / 2, p + U / 2 + W / 2, p - U / 2 + W / 2], np.tile(n0, (4, 1)), [(0, 0), (1, 0), (1, 1), (0, 1)], [[0, 1, 2], [0, 2, 3]], (flower if r.random() < 0.7 else "f06a2a") if red else ("4f8f36" if r.random() < 0.6 else "6fa53f"), "leaf")

    def tea_stall(self, x, z, yaw):
        """A tong: plank counter, kettle on the stove, biscuit jars, bananas, tin roof and benches. Front on +Z."""
        s, r = self.s, self.r
        s.at(mat((x, KERB, z), yaw))
        for i, j in ((-1.05, 0.42), (1.05, 0.42), (-1.05, -0.75), (1.05, -0.75)):
            s.tube([(i, 0, j), (i + 0.02, 2.35 + (0.18 if j > 0 else 0), j)], 0.038, "c39a56", "wood", n=7)
        roof = [[(-1.45 + 2.9 * i / 24, 2.52 - 0.22 * j / 5 + 0.022 * sin(i * 2.1), 0.95 - 2.0 * j / 5) for i in range(25)] for j in range(6)]
        s.grid(roof, "a9b0b0", "tin", tile=1.0, flip=True, gloss=0.25); s.grid(np.array(roof) - (0, 0.012, 0), "7d7f7c", "tin")
        s.box((0, 0.44, 0.10), (2.1, 0.80, 0.62), "3f8f86", "wood", step=0.4, tile=1.2); s.box((0, 0.87, 0.12), (2.3, 0.05, 0.82), "a5713f", "wood", step=0.5, tile=1.2)
        u = self.a.sign(*self.w["stall"], "f2b51d", "8c1616", w=640, h=190, frame="8c1616", seed=3, wear=0.7)
        s.quad((-0.85, 0.14, 0.418), (1.7, 0, 0), (0, 0.50, 0), "ffffff", ATLAS, uv=u)
        s.box((0, 1.55, -0.62), (2.1, 0.04, 0.26), "8a5f3a", "wood"); s.box((0, 1.98, -0.62), (2.1, 0.04, 0.26), "8a5f3a", "wood")
        for y in (1.57, 2.0):
            for i in range(13):
                self.pack((-0.95 + i * 0.158, y + 0.12 + 0.025 * (i % 3), -0.60), (0.138, 0.24 + 0.05 * (i % 3), 0.14), "+z")
        s.lathe([(0.17, 0), (0.19, 0.10), (0.16, 0.22), (0.18, 0.24)], "8a4a30", "dirt", n=12, p=(0.72, 0.895, 0.10)); s.lathe([(0.13, 0.215), (0.001, 0.215)], "ff7a22", n=10, p=(0.72, 0.895, 0.10), glow=5)
        s.lathe([(0.001, 0), (0.15, 0.0), (0.175, 0.06), (0.16, 0.16), (0.09, 0.23), (0.085, 0.25), (0.02, 0.27), (0.02, 0.30), (0.001, 0.305)], "c9ced2", n=18, p=(0.72, 1.14, 0.10), gloss=0.93)
        s.tube([(0.57, 1.20, 0.10), (0.47, 1.27, 0.10), (0.42, 1.38, 0.10)], (0.034, 0.024, 0.018), "c9ced2", n=8, gloss=0.93)
        t = np.linspace(0, pi, 9); s.tube(np.stack([0.72 + 0.12 * np.cos(t), 1.36 + 0.13 * np.sin(t), 0.10 + 0 * t], 1), 0.013, "2a2a2c", n=6)
        for i, c in enumerate(("d9a55a", "b56a2e", "e8d9a8", "c33b2c")):
            q = -0.88 + i * 0.27
            s.lathe([(0.001, 0), (0.095, 0), (0.095, 0.22), (0.07, 0.25)], c, n=12, p=(q, 0.895, 0.06), gloss=0.88); s.lathe([(0.075, 0.25), (0.075, 0.30), (0.001, 0.30)], "b3202a", n=12, p=(q, 0.895, 0.06), gloss=0.5)
        for i in range(6):
            s.lathe([(0.001, 0), (0.030, 0.0), (0.038, 0.095)], "b8662a" if i < 3 else "dfe9ea", n=9, p=(0.22 + (i % 3) * 0.10, 0.895, 0.22 + 0.12 * (i // 3)), gloss=0.9)
        for b in range(2):  # bananas
            for i in range(11):
                a = i * 2.4; y = 2.10 - i * 0.045
                c = np.array([-0.55 + b * 0.42, y, 0.58])
                s.tube([c, c + (0.055 * cos(a), -0.035, 0.055 * sin(a)), c + (0.085 * cos(a), -0.09, 0.085 * sin(a)), c + (0.082 * cos(a), -0.15, 0.082 * sin(a)), c + (0.06 * cos(a), -0.19, 0.06 * sin(a))], (0.009, 0.019, 0.022, 0.018, 0.006), "f1c62e" if i % 4 else "d9c93a", n=8)
            s.tube([(-0.55 + b * 0.42, 2.45, 0.58), (-0.55 + b * 0.42, 1.60, 0.58)], 0.012, "8a8f3a", n=5)
        for i in range(4):
            c = GOODS[i * 2]
            for j in range(6):
                self.pack((0.30 + i * 0.20, 2.28 - j * 0.155, 0.62), (0.13, 0.145, 0.03), "+z")
        for (bx, bz, by) in ((-0.1, 1.55, 0.0), (-1.95, 0.55, pi / 2)):
            m = s.m; s.at(m @ mat((bx, 0, bz), by)); s.box((0, 0.44, 0), (1.7, 0.05, 0.27), "9a6a3c", "wood", tile=1.3, step=0.5)
            for i in (-0.72, 0.72):
                s.box((i, 0.21, 0), (0.06, 0.42, 0.24), "7d5430", "wood")
            s.at(m)
        s.lathe([(0.001, 0), (0.17, 0), (0.21, 0.32), (0.19, 0.32), (0.15, 0.24), (0.001, 0.24)], "2f6fb0", n=14, p=(1.45, 0, 0.35), gloss=0.3)
        s.at()

    def mosque(self, z):
        s = self.s
        s.at(mat((0, 0, z)))
        W = "f1efe4"
        s.box((0, 4.2, -5), (17, 8.4, 10), W, "plaster", tile=6, step=1.4); s.box((0, 8.6, 0.1), (17.4, 0.4, 0.5), "2f8f6d", "paint"); s.box((0, 5.1, 0.08), (17.2, 0.25, 0.3), "2f8f6d", "paint")
        for i in range(-2, 3):
            x = i * 3.2
            t = np.linspace(0, pi, 13)
            k = 1.35 if i == 0 else 1.05
            arch = [(x + k * cos(a), 2.7 + k * 1.25 * sin(a) ** 0.85, 0.03) for a in t]
            p = np.array([(x + k, 0.2, 0.03), *arch, (x - k, 0.2, 0.03)])
            s.add(p, np.tile((0, 0, 1), (len(p), 1)), p[:, :2] / 3, [[0, j, j + 1] for j in range(1, len(p) - 1)], "1f4438", gloss=0.6)
            s.tube(p + (0, 0, 0.05), 0.10, "2f8f6d", "paint", n=6)
            s.quad((x - 0.55, 5.8, 0.02), (1.1, 0, 0), (0, 1.7, 0), "2b5a4c", gloss=0.8)
        dome = lambda r_: [(r_ * 0.92, 0), (r_ * 1.05, r_ * 0.30), (r_ * 0.98, r_ * 0.62), (r_ * 0.72, r_ * 0.95), (r_ * 0.36, r_ * 1.20), (r_ * 0.08, r_ * 1.38), (r_ * 0.05, r_ * 1.62), (0.001, r_ * 1.75)]
        s.lathe([(2.9, 0), (2.9, 1.0)], W, "plaster", n=24, p=(0, 8.6, -5)); s.lathe(dome(3.0), "2f9f78", "paint", n=28, p=(0, 9.6, -5), gloss=0.55)
        for x in (-5.6, 5.6):
            s.lathe(dome(1.5), "2f9f78", "paint", n=20, p=(x, 8.6, -5), gloss=0.55)
        for x in (-9.3, 9.3):
            s.lathe([(1.0, 0), (0.95, 9), (1.35, 9.2), (1.35, 9.6), (0.8, 9.7), (0.75, 13.5), (1.1, 13.7), (1.1, 14.1), (0.7, 14.2)], W, "plaster", n=14, p=(x, 0, -1)); s.lathe(dome(0.85), "2f9f78", "paint", n=14, p=(x, 14.2, -1), gloss=0.55)
        s.at()

    def skyline(self):
        """Plain blocks far away, painted windows only."""
        s, r = self.s, self.r
        for i in range(110):
            a = r.uniform(0, 2 * pi); d = r.uniform(62, 150)
            x, z = d * cos(a), -35 + d * sin(a)
            if abs(x) < 24 and -130 < z < 60:
                continue
            w, h, l = r.uniform(9, 20), r.uniform(12, 34) * (1.6 if r.random() < 0.15 else 1), r.uniform(9, 20)
            c = r.choice(PAINTS)
            s.box((x, h / 2, z), (w, h, l), c, "plaster", tile=9, step=5, skip="-y")
            for f in range(int(h / 3.1)):
                y = 1.4 + f * 3.1
                for d_ in (-1, 1):
                    s.box((x, y + 0.7, z), (w + 0.12, 1.25, l * 0.86), "3b4a52", skip="-x+x-y+y", gloss=0.6); s.box((x, y + 0.7, z), (w * 0.86, 1.25, l + 0.12), "3b4a52", skip="-z+z-y+y", gloss=0.6)
                    break
            for k in range(3):
                s.box((x + r.uniform(-w / 3, w / 3), h + 0.8, z + r.uniform(-l / 3, l / 3)), (1.2, 1.6, 1.2), "2a2d31" if k else "cfc7b8")
        s.quad((-170, -0.05, 130), (340, 0, 0), (0, 0, -330), "8a8272", "dirt", tile=9, step=12)


def lane(mood=NOON, seed=5, length=(-104, 34), tree_at=((-6.0, -19.5), (6.0, -33), (-6.1, -52), (6.0, 7.5), (6.1, -70)), stall=(-6.05, -6.0, pi / 2 - 0.12), language="bn"):
    """Build the whole street. The returned Set can be reused by every shot. language picks the shop boards, see words.py."""
    q = Lane(seed, language)
    q.ground(*length); q.crossing(-26)
    for side in (-1, 1):
        z = length[1] - 2
        i = 0
        while z > length[0] + 6:
            w = q.r.uniform(8.5, 13.5)
            q.building(side, z - w / 2, w, int(q.r.integers(2, 5)), PAINTS[(i * 5 + (0 if side < 0 else 7)) % len(PAINTS)], detail=z > -48)
            z -= w + 0.12; i += 1
    zs = np.arange(length[1] - 8, length[0], -17.0)
    for i, z in enumerate(zs):
        for side in (-1, 1):
            q.pole(side * (ROAD + 0.55), z + side * 3.0, transformer=(i + side) % 3 == 0)
        if i:
            for side in (-1, 1):
                q.wires((side * 4.95, 8.0, zs[i - 1] + side * 3), (side * 4.95, 8.0, z + side * 3), 12); q.wires((side * 4.95, 6.2, zs[i - 1] + side * 3), (side * 4.95, 6.0, z + side * 3), 7, 0.25, 1.2)
            q.wires((-4.95, 7.6, z - 3), (4.95, 7.9, z + 3), 7, 0.3, 0.8)
            for side in (-1, 1):
                for k in range(3):
                    q.wires((side * 4.95, 7.4, z + side * 3), (side * FRONT, q.r.uniform(4.5, 9), z + q.r.uniform(-7, 7)), 2, 0.12, 0.4)
    for z in (-13, -22.5, -31, -41):
        q.flags((-FRONT, 7.9, z), (FRONT, 7.4, z - 1.5))
    for i, (x, z) in enumerate(tree_at):
        q.tree(x, z, 7.2, flower="e2401f" if i % 2 == 0 else "")
    if stall:
        q.tea_stall(*stall)
    q.mosque(length[0] - 5)
    q.skyline()
    return q, Set(None, mood, None, centre=(0, 0, -34), radius=86, probe=(0, 2.4, -8))


def close(q, st):
    """Finish geometry after the caller has added props and vehicles have put their pictures in the atlas."""
    st.solid, st.atlas = q.s.done(), q.a.array()
    return st
