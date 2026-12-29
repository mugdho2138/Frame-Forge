"""Build a place from simple solids, in metres, z up.

Every solid is a set of small charts (a grid of points). A chart keeps its own patch of the light map, so light is worked
out once per place and every frame only looks it up. The helper names (B, T, multi, ball, cyl, words, pic, point, spot,
area, mat, bricks, tiles, sky, dark) are the ones the video sets already use.
"""
import math
import os
import random

import numpy as np

STD, BRICK, TILE, GLASS, PICTURE, BEAM = range(6)
POINT, SPOT, AREA = range(3)
TEXEL_PAD = 1


def euler(r):
    a, b, c = r
    ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    return (np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]]) @ np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]])
            @ np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]]))


class Chart:
    """P, N: (rows, cols, 3) points and normals. flat=(origin, du, dv, room): a flat tile that may read light past its rim."""
    __slots__ = ("P", "N", "mat", "bevel", "E", "flat", "size", "tw", "th", "x", "y", "near", "solid", "cu", "cv")

    def __init__(self, P, N, mat, bevel=0.0, E=None, flat=None, solid=True):
        self.P, self.N, self.mat, self.bevel, self.flat, self.solid = P, N, mat, bevel, flat, solid
        self.E = np.full(P.shape[:2] + (4,), 9.0) if E is None else E
        a, b = np.linalg.norm(np.diff(P, axis=1), axis=2).max(0), np.linalg.norm(np.diff(P, axis=0), axis=2).max(1)
        self.size = (a.sum(), b.sum())
        self.cu, self.cv = [np.r_[0, np.cumsum(x + 1e-9)] / (x + 1e-9).sum() for x in (a, b)]      # light texels follow length, not grid lines


class Shell:
    """One side of a ready made model: light is kept as a picture of the model seen straight from that side."""
    flat = None

    def __init__(self, side, V, N, F, mats, rays, lo, hi):
        self.side, self.V, self.N, self.F, self.mats, self.rays = side, V, N, F, mats, rays
        ax = side // 2
        self.ax, self.sg = ax, 1 if side % 2 else -1
        self.uv = [a for a in range(3) if a != ax]
        self.lo, self.hi = lo[self.uv] - .01, hi[self.uv] + .01
        self.size = tuple(self.hi - self.lo)
        self.P = np.zeros((2, 2, 3))

    def at(self, X):
        return (X[:, self.uv] - self.lo) / (self.hi - self.lo)

    def texels(self, w, h):
        from scipy.ndimage import distance_transform_edt
        t = self.V[self.F]
        k = np.array([(a, b, 1 - a - b) for a in np.linspace(0, 1, 5) for b in np.linspace(0, 1 - a, 4)])
        X = np.einsum("kc,tcd->tkd", k, t).reshape(-1, 3)
        q = self.at(X) * (w - 2, h - 2) + 1
        i = np.clip(q.astype(int), 0, (w - 1, h - 1))
        o = np.argsort(X[:, self.ax] * self.sg)
        Z, ok = np.zeros((h, w)), np.zeros((h, w), bool)
        Z[i[o, 1], i[o, 0]], ok[i[o, 1], i[o, 0]] = X[o, self.ax], True
        Z = Z[tuple(distance_transform_edt(~ok, return_distances=False, return_indices=True))]
        P = np.empty((h, w, 3))
        P[..., self.uv[0]] = self.lo[0] + (np.arange(w) - .5)[None] / (w - 2) * self.size[0]
        P[..., self.uv[1]] = self.lo[1] + (np.arange(h) - .5)[:, None] / (h - 2) * self.size[1]
        P[..., self.ax] = Z + .004 * self.sg
        N = np.zeros((h, w, 3))
        N[..., self.ax] = self.sg
        return P, N


def simpler(P, F, mats, cell):
    """The same model with points closer than `cell` melted together. Returns points, triangles, materials."""
    e = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    side = np.abs(e).argmax(1) * 2 + (np.take_along_axis(e, np.abs(e).argmax(1)[:, None], 1)[:, 0] > 0)
    g = np.floor(P[F.ravel()] / cell).astype("i8") + (1 << 19)
    key = ((g[:, 0] << 40) | (g[:, 1] << 20) | g[:, 2]) * 6 + np.repeat(side, 3)
    _, inv = np.unique(key, return_inverse=True)
    n = inv.max() + 1
    c = np.bincount(inv, minlength=n)
    V = np.stack([np.bincount(inv, P[F.ravel(), a], n) / c for a in range(3)], 1)
    f = inv.reshape(-1, 3)
    ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
    f, m = f[ok], mats[ok]
    _, one = np.unique(np.sort(f, 1) @ np.array([1, n, n * n], dtype=float), return_index=True)
    return V, f[one], m[one]


def em_over_box(font):
    with open(font, "rb") as f:
        b = f.read()
    for i in range(int.from_bytes(b[4:6], "big")):
        t = b[12 + 16 * i:28 + 16 * i]
        if t[:4] == b"head":
            h = b[int.from_bytes(t[8:12], "big"):][:54]
            lo, hi = (int.from_bytes(h[a:a + 2], "big", signed=True) for a in (38, 42))
            return int.from_bytes(h[18:20], "big") / (hi - lo)
    return 1.0


class Place:
    def __init__(self, seed=3, folder=".", font=None):
        self.charts, self.mats, self.names, self.lights, self.pictures = [], [], {}, [], []
        self.world, self.sky_map, self.folder, self.font = np.zeros(3), None, folder, font
        self.meshes = []
        self.group = 0
        random.seed(seed)

    # ── materials ────────────────────────────────────────────────
    def mat(self, name, col=(.5, .5, .5), rough=.6, metal=0, bump=(), col2=None, vscale=3.0, emit=None, strength=0.0,
            spread=(.45, .6), wet=0, kind=STD, extra=(0, 0, 0, 0), third=(0, 0, 0), clear=1.0, coat=0.0, picture=-1, shift=0.0, **_):
        """extra, for plain materials: how much it has been used, 0..1 each: worn edges, grime, finger marks, brushed lines."""
        b = [tuple(x) + (0,) * (4 - len(x)) for x in bump][:3]
        b += [(1, 0, 0, 0)] * (3 - len(b))
        c2 = col if col2 is None else col2
        row = [*col, rough, *c2, metal, vscale, spread[0], spread[1], wet,
               *(np.array(emit if emit is not None else (0, 0, 0)) * (strength if emit is not None else 0)), kind,
               *b[0], *b[1], *b[2], *extra, *third, coat, clear, picture, float(col2 is not None), shift]
        if name in self.names:
            self.mats[self.names[name]] = row
        else:
            self.names[name] = len(self.mats)
            self.mats.append(row)
        return self.names[name]

    def bricks(self, name, c1, c2, mort, w=.40, h=.20, rough=.6, gap=.010):
        return self.mat(name, c1, rough, col2=c2, vscale=1.6, kind=BRICK, extra=(w, h, gap, 0), third=mort, bump=((45, .3, .004),))

    def tiles(self, name, c1, c2, s=.45, rough=.28):
        return self.mat(name, c1, rough, col2=c2, vscale=2.2, kind=TILE, extra=(s, 0, 0, 0))

    def _m(self, m):
        return self.names[m] if isinstance(m, str) else m

    # ── solids ───────────────────────────────────────────────────
    def B(self, x0, y0, z0, x1, y1, z1, m, b=.01):
        lo, hi = np.minimum((x0, y0, z0), (x1, y1, z1)).astype(float), np.maximum((x0, y0, z0), (x1, y1, z1)).astype(float)
        m = self._m(m)
        if b >= .02 and (hi - lo).min() > .02:
            return self._round(lo, hi, m, min(b, .49 * float((hi - lo).min())))
        for ax in range(3):
            u, v = [a for a in range(3) if a != ax]
            for sg in (-1, 1):
                o = lo.copy()
                o[ax] = (lo if sg < 0 else hi)[ax]
                du, dv = np.zeros(3), np.zeros(3)
                du[u], dv[v] = hi[u] - lo[u], hi[v] - lo[v]
                n = np.zeros(3)
                n[ax] = sg
                self.charts.append(("face", o, du, dv, n, m, min(b, .45 * float((hi - lo).min())), True))
        return self

    def _round(self, lo, hi, m, b, k=5):
        """A box whose edges are really round: cushions, blankets, car bodies."""
        s = b * (1 - np.tan(np.linspace(math.pi / 4, 0, k)))
        for ax in range(3):
            u, v = [a for a in range(3) if a != ax]
            pu, pv = [np.r_[lo[a] + s, hi[a] - s[::-1]] for a in (u, v)]
            for sg in (0, 1):
                P = np.empty((len(pv), len(pu), 3))
                P[..., u], P[..., v], P[..., ax] = pu[None], pv[:, None], (lo, hi)[sg][ax]
                c = np.clip(P, lo + b, hi - b)
                n = P - c
                n /= np.linalg.norm(n, axis=2, keepdims=True)
                self.charts.append(Chart(c + n * b, n, m))
        return self

    def grid(self, P, N, m, solid=True):
        self.charts.append(Chart(np.asarray(P, float), np.asarray(N, float), self._m(m), solid=solid))

    def T(self, p, r, m, closed=False, res=4):
        self.multi([p], r, m, res, closed)

    def multi(self, lines, r, m, res=2, closed=False):
        m, k = self._m(m), max(4, 4 + 2 * int(res))
        th = np.arange(k + 1) * 2 * math.pi / k
        cs = np.stack([np.cos(th), np.sin(th)], 1)
        for q in lines:
            q = np.asarray([tuple(x) for x in q], float)
            if closed:
                q = np.concatenate([q, q[:1]])
            d = np.diff(q, axis=0)
            L = np.linalg.norm(d, axis=1)
            ok = np.r_[True, L > 1e-7]
            q = q[ok]
            if len(q) < 2:
                continue
            d = np.diff(q, axis=0)
            d /= np.linalg.norm(d, axis=1)[:, None]
            t = np.concatenate([d[:1], d[:-1] + d[1:], d[-1:]])
            if closed:
                t[0] = t[-1] = d[0] + d[-1]
            ln = np.linalg.norm(t, axis=1)
            t = t / np.maximum(ln, 1e-6)[:, None]
            mit = np.ones(len(q))
            mit[1:-1] = np.clip(1 / np.maximum((t[1:-1] * d[1:]).sum(1), .5), 1, 1.6)
            a = np.zeros_like(t)           # carry one frame along the line so the tube never twists
            s = np.cross(t[0], (0, 0, 1.0) if abs(t[0, 2]) < .9 else (1.0, 0, 0))
            s /= np.linalg.norm(s)
            for i in range(len(t)):
                s = s - t[i] * (s @ t[i])
                s /= max(np.linalg.norm(s), 1e-9)
                a[i] = s
            b = np.cross(t, a)
            N = a[:, None] * cs[None, :, :1] + b[:, None] * cs[None, :, 1:]
            P = q[:, None] + N * (r * mit)[:, None, None]
            for i in range(0, len(q) - 1, 200):
                self.charts.append(Chart(P[i:i + 201], N[i:i + 201], m))

    def ball(self, p, r, m, sc_=(1, 1, 1), nu=24, nv=14):
        a, b = np.meshgrid(np.arange(nu + 1) * 2 * math.pi / nu, np.linspace(0, math.pi, nv + 1))
        n = np.stack([np.cos(a) * np.sin(b), np.sin(a) * np.sin(b), np.cos(b)], 2)
        s = np.array(sc_, float)
        N = n / s
        self.grid(np.array(p) + n * r * s, N / np.linalg.norm(N, axis=2, keepdims=True), m)

    def cyl(self, p, r, h, m, rot=(0, 0, 0), r2=None, caps=True, seg=None):
        r2, Q = r if r2 is None else r2, euler(rot)
        k = seg or int(np.clip(2 * math.pi * max(r, r2) / .045, 14, 96))              # sides about 4 cm long, so big rounds stay round
        a = np.arange(k + 1) * 2 * math.pi / k
        c = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
        P = np.stack([c * r + (0, 0, -h / 2), c * r2 + (0, 0, h / 2)])
        n = c + np.array((0, 0, (r - r2) / max(h, 1e-6)))
        n /= np.linalg.norm(n, axis=1)[:, None]
        put = lambda X: X @ Q.T
        self.grid(put(P) + p, put(np.stack([n, n])), m)
        if caps:
            for z, R, s in ((-h / 2, r, -1), (h / 2, r2, 1)):
                P = np.stack([c * R * f + (0, 0, z) for f in (0, 1)])
                self.grid(put(P) + p, put(np.broadcast_to((0, 0, float(s)), P.shape).copy()), m)

    def ingot(self, c, size, m, taper=.012, rz=0.0, b=.006):
        """A cast bar standing on c (middle of its foot): narrower at the top by `taper` on every side, turned by rz."""
        (sx, sy, sz), m, Q = size, self._m(m), euler((0, 0, rz))
        K = np.array([[[(x * (sx / 2 - taper * z), y * (sy / 2 - taper * z), sz * z) for z in (0, 1)] for y in (-1, 1)] for x in (-1, 1)], float)
        for ax in range(3):
            u, v = [a for a in range(3) if a != ax]
            for sg in (0, 1):
                P = np.take(K, sg, axis=ax).transpose(1, 0, 2)                      # rows along v, columns along u
                n = np.cross(P[0, 1] - P[0, 0], P[1, 0] - P[0, 0])
                n *= (1 if sg else -1) * np.sign(n[ax]) / np.linalg.norm(n)
                E = np.empty((2, 2, 4))
                E[..., 0], E[..., 1] = np.array((0, size[u]))[None], np.array((size[u], 0))[None]
                E[..., 2], E[..., 3] = np.array((0, size[v]))[:, None], np.array((size[v], 0))[:, None]
                self.charts.append(Chart(P @ Q.T + np.asarray(c, float), np.broadcast_to(Q @ n, P.shape).copy(), m, b, E))

    # ── flat pictures and lettering ──────────────────────────────
    def picture(self, rgba):
        self.pictures.append(np.asarray(rgba, np.uint8))
        return len(self.pictures) - 1

    def quad(self, a, b, c, d, m, uv=((0, 0), (1, 0), (1, 1), (0, 1)), solid=False):
        a, b, c, d = [np.array(tuple(x), float) for x in (a, b, c, d)]
        n = np.cross(b - a, d - a)
        n = -n / np.linalg.norm(n)
        P = np.stack([np.stack([a, b]), np.stack([d, c])])
        E = np.zeros((2, 2, 4))
        E[0, 0, :2], E[0, 1, :2], E[1, 1, :2], E[1, 0, :2] = uv
        self.charts.append(Chart(P, np.broadcast_to(n, P.shape).copy(), self._m(m), E=E, solid=solid))

    def pic(self, a, b, c, d, fn, rep=None, emit=0, rough=.7, metal=0, shadow=True):
        import cv2
        im = cv2.imread(os.path.join(self.folder, fn), cv2.IMREAD_UNCHANGED)
        if im is None:
            raise FileNotFoundError(fn)
        im = cv2.cvtColor(im, cv2.COLOR_BGR2RGBA if im.shape[2] == 3 else cv2.COLOR_BGRA2RGBA)
        i = self.picture(im)
        m = self.mat("pic%d" % i, (1, 1, 1), rough, metal, kind=PICTURE, picture=i, emit=(1, 1, 1), strength=emit)
        u, v = rep or (1, 1)
        self.quad(a, b, c, d, m, ((0, 0), (u, 0), (u, v), (0, v)))

    def words(self, s, h, loc, m, rot=(math.pi / 2, 0, 0), depth=.01, font=None, align="CENTER", sp=1.05):
        from PIL import Image, ImageDraw, ImageFont
        f = ImageFont.truetype(font or self.font, 160)
        w = [f.getlength(ch) * sp for ch in s]
        im = Image.new("L", (int(sum(w)) + 40, 230), 0)
        x, dr = 20, ImageDraw.Draw(im)
        for ch, q in zip(s, w):
            dr.text((x, 115), ch, 255, font=f, anchor="lm")
            x += q
        A = np.asarray(im)
        rgba = np.dstack([np.full(A.shape + (3,), 255, np.uint8), A])
        i, src = self.picture(rgba), self.mats[self._m(m)]
        g = self.mat("word%d" % i, src[:3], src[3], src[7], kind=PICTURE, picture=i)
        self.mats[g][12:15] = src[12:15]
        k = h * 1.31 / 160 * em_over_box(font or self.font)  # letters as tall as Blender makes them
        W, H = A.shape[1] * k, A.shape[0] * k
        x0 = {"CENTER": -W / 2, "LEFT": 0, "RIGHT": -W}[align]
        Q = euler(rot)
        c = [np.array(loc) + Q @ np.array(v) for v in ((x0, H / 2, depth), (x0 + W, H / 2, depth), (x0 + W, -H / 2, depth), (x0, -H / 2, depth))]
        self.quad(*c, g)

    def mesh(self, P, F, mats, at=(0, 0, 0), rz=0.0, cell=.015, ray=.09):
        """A ready made model: points, triangles, one material per triangle. cell: smallest detail drawn, ray: smallest detail that reflects."""
        P, F, mats = np.asarray(P, float), np.asarray(F), np.asarray([self._m(m) for m in mats] if isinstance(mats[0], str) else mats)
        P = P @ euler((0, 0, rz)).T + np.asarray(at, float)
        parts = []
        for c in (cell, ray):
            V, f, m = simpler(P, F, mats, c)
            e = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]])
            # smooth over nearby points, but not round a hard corner
            _, inv = np.unique(np.floor(V / c).astype("i8") @ np.array([1 << 40, 1 << 20, 1]), return_inverse=True)
            side = np.abs(e).argmax(1) * 2 + (np.take_along_axis(e, np.abs(e).argmax(1)[:, None], 1)[:, 0] > 0)
            G = np.stack([np.bincount(inv[f.ravel()], np.repeat(e[:, a], 3), inv.max() + 1) for a in range(3)], 1)
            own = np.stack([np.bincount(f.ravel(), np.repeat(e[:, a], 3), len(V)) for a in range(3)], 1)
            un = lambda X: X / np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-12)
            N, own = un(G[inv]), un(own)
            N = np.where((N * own).sum(1, keepdims=True) > .6, N, own)
            parts.append((V, N, f, m, side))
        lo, hi = P.min(0), P.max(0)
        for s in range(6):
            (V, N, f, m, a), (V2, N2, f2, m2, b) = parts
            if (a == s).any():
                self.charts.append(Shell(s, V, N, f[a == s], m[a == s], (V2, N2, f2[b == s], m2[b == s]), lo, hi))

    def beam(self, a, b, r0, r1, c=(.7, .84, 1), strength=.16):
        """Light seen in the air: a soft cone from a to b."""
        a, b = np.array(tuple(a), float), np.array(tuple(b), float)
        d = (b - a) / np.linalg.norm(b - a)
        s = np.cross(d, (0, 0, 1.0) if abs(d[2]) < .9 else (1.0, 0, 0))
        s /= np.linalg.norm(s)
        w, th = np.cross(d, s), np.linspace(0, 2 * math.pi, 65)
        n = np.cos(th)[:, None] * s + np.sin(th)[:, None] * w
        P = np.stack([a + n * r0, b + n * r1])
        E = np.zeros((2, 65, 4))
        E[1, :, 0] = 1
        m = self.mat("beam%d" % len(self.mats), (0, 0, 0), emit=c, strength=strength, kind=BEAM)
        self.charts.append(Chart(P, np.stack([n, n]), m, E=E, solid=False))

    # ── light ────────────────────────────────────────────────────
    def _light(self, kind, p, d, c, w, r, a=0, b=0, u=(0, 0, 0), v=(0, 0, 0)):
        d = np.array(d, float)
        n = np.linalg.norm(d)
        d = d / n if n else d
        c = np.array(c, float) * w
        self.lights.append([*map(float, p), kind, *d, r, *c, a, *u, b, *v, self.group])

    def point(self, p, w, c, r=.1):
        self._light(POINT, p, (0, 0, 0), c, w / (4 * math.pi), r)

    def spot(self, p, to, w, c, angle=60, soft=.1, blend=.3):
        h = math.cos(math.radians(angle) / 2)
        self._light(SPOT, p, np.subtract(tuple(to), tuple(p)), c, w / (4 * math.pi), soft, h, max(1e-3, (1 - h) * blend))

    def area(self, p, to, size, w, c, spread=180, sy=None):
        d = np.subtract(tuple(to), tuple(p)).astype(float)
        d /= np.linalg.norm(d)
        u = np.cross(d, (0, 0, 1.0) if abs(d[2]) < .99 else (0, 1.0, 0))
        u /= np.linalg.norm(u)
        v = np.cross(u, d)
        sy = size if sy is None else sy
        self._light(AREA, p, d, c, w / (math.pi * size * sy), 0, size * sy, 0, u * size / 2, v * sy / 2)

    def dark(self, c=(.05, .07, .12), s=.25):
        self.world, self.sky_map = np.array(c, float) * s, None

    def sky(self, image, tint=(1, 1, 1), rz=0.0):
        """image: (h, w, 3) linear light all round, top row straight up."""
        self.sky_map = (np.asarray(image, "f4"), np.array(tint, "f4"), float(rz))
        self.world = np.array(tint, float)

    # ── charts → light map layout, triangles ─────────────────────
    def _near(self, c, r, eyes):
        return float(np.maximum(np.linalg.norm(eyes - c, axis=1) - r, .15).min())

    def _tiles(self, eyes, fine):
        """Split big flat faces so that near parts get fine light and far parts coarse light."""
        out = []
        for c in self.charts:
            if isinstance(c, Shell):
                lo, hi = c.V[c.F].min((0, 1)), c.V[c.F].max((0, 1))
                c.near = self._near((lo + hi) / 2, np.linalg.norm(hi - lo) / 2, eyes)
                out.append(c)
                continue
            if isinstance(c, Chart):
                lo, hi = c.P.min((0, 1)), c.P.max((0, 1))
                c.near = self._near((lo + hi) / 2, np.linalg.norm(hi - lo) / 2, eyes)
                out.append(c)
                continue
            _, o, du, dv, n, m, bev, solid = c
            U, V = np.linalg.norm(du), np.linalg.norm(dv)
            if U < 1e-6 or V < 1e-6:
                continue
            seen = ((eyes - o) @ n > 0).any()
            todo = [(0., 0., 1., 1.)]
            while todo:
                a0, b0, a1, b1 = todo.pop()
                q = o + du * a0 + dv * b0
                lu, lv = (a1 - a0) * U, (b1 - b0) * V
                t = np.stack([(eyes - q) @ (du / U), (eyes - q) @ (dv / V), (eyes - q) @ n], 1)
                gap = np.stack([np.maximum(0, np.maximum(-t[:, 0], t[:, 0] - lu)), np.maximum(0, np.maximum(-t[:, 1], t[:, 1] - lv)), t[:, 2]], 1)
                near = max(.15, float(np.linalg.norm(gap, axis=1).min())) * (1 if seen else 5)
                lim = max(fine, .8 * near)
                if lu > lim * 1.5 and lu >= lv:
                    k = (a0 + a1) / 2
                    todo += [(a0, b0, k, b1), (k, b0, a1, b1)]
                    continue
                if lv > lim * 1.5:
                    k = (b0 + b1) / 2
                    todo += [(a0, b0, a1, k), (a0, k, a1, b1)]
                    continue
                A, Bv = np.array((a0, a1)), np.array((b0, b1))
                P = o + du * A[None, :, None] + dv * Bv[:, None, None]
                E = np.empty((2, 2, 4))
                E[..., 0], E[..., 1] = A[None] * U, (1 - A[None]) * U
                E[..., 2], E[..., 3] = Bv[:, None] * V, (1 - Bv[:, None]) * V
                k = Chart(P, np.broadcast_to(n, P.shape).copy(), m, bev, E, (o, du, dv, (a0, b0, a1, b1)), solid)
                k.near = near
                out.append(k)
        return out

    def layout(self, eyes, size=2048, detail=260.0, fine=.7):
        """Give each chart its texels (detail: texels per metre at one metre from the camera), fewer if the map is full."""
        eyes = np.asarray(eyes, float).reshape(-1, 3)
        ch = self._tiles(eyes, fine)
        k = detail
        while True:
            for c in ch:
                d = min(k / c.near, 220.)
                c.tw, c.th = [int(np.clip(round(s * d), lo, 250)) for s, lo in ((c.size[0], 2 if c.flat else min(4, c.P.shape[1])), (c.size[1], 2))]
            order = sorted(ch, key=lambda c: -c.th)
            x = y = row = 0
            ok = True
            for c in order:
                w, h = c.tw + 2 * TEXEL_PAD, c.th + 2 * TEXEL_PAD
                if x + w > size:
                    x, y, row = 0, y + row, 0
                if y + h > size:
                    ok = False
                    break
                c.x, c.y, row = x, y, max(row, h)
                x += w
            if ok:
                break
            k *= .88
        self.detail, self.size, self.laid = k, size, order
        return self

    def texels(self):
        """Where every texel of the light map sits: xy (n,2), P, N, chart rect per texel."""
        XY, PP, NN = [], [], []
        for c in self.laid:
            w, h = c.tw + 2, c.th + 2
            u, v = (np.arange(w) - .5) / c.tw, (np.arange(h) - .5) / c.th
            gx, gy = np.meshgrid(np.arange(w) + c.x, np.arange(h) + c.y)
            if isinstance(c, Shell):
                P, N = c.texels(w, h)
            elif c.flat:
                o, du, dv, (a0, b0, a1, b1) = c.flat
                A, Bv = np.clip(a0 + (a1 - a0) * u, 0, 1), np.clip(b0 + (b1 - b0) * v, 0, 1)
                P = o + du * A[None, :, None] + dv * Bv[:, None, None]
                N = np.broadcast_to(c.N[0, 0], P.shape)
            else:
                R, C = c.P.shape[0] - 1, c.P.shape[1] - 1
                fu, fv = np.interp(np.clip(u, 0, 1), c.cu, np.arange(C + 1)), np.interp(np.clip(v, 0, 1), c.cv, np.arange(R + 1))
                iu, iv = np.minimum(fu.astype(int), C - 1), np.minimum(fv.astype(int), R - 1)
                fu, fv = (fu - iu)[None, :, None], (fv - iv)[:, None, None]
                mix = lambda X: ((X[iv][:, iu] * (1 - fu) + X[iv][:, iu + 1] * fu) * (1 - fv) + (X[iv + 1][:, iu] * (1 - fu) + X[iv + 1][:, iu + 1] * fu) * fv)
                P, N = mix(c.P), mix(c.N)
                N = N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-6)
            XY.append(np.stack([gx, gy], 2).reshape(-1, 2))
            PP.append(P.reshape(-1, 3))
            NN.append(N.reshape(-1, 3))
        return np.concatenate(XY).astype("i4"), np.concatenate(PP).astype("f4"), np.concatenate(NN).astype("f4")

    def triangles(self):
        """Vertex rows (pos3 nrm3 light2 mat bevel edge4), index triangles, and what each triangle is for: 1 stops light, 2 is drawn."""
        V, I, S, n0 = [], [], [], 0
        for c in self.laid:
            if isinstance(c, Shell):
                for (P, N, F, m), use in (((c.V, c.N, c.F, c.mats), 2), (c.rays, 1)):
                    if not len(F):
                        continue
                    r = np.zeros((3 * len(F), 14), "f4")
                    r[:, :3], r[:, 3:6] = P[F.ravel()], N[F.ravel()]
                    r[:, 6:8] = (c.at(P[F.ravel()]) * (c.tw, c.th) + (c.x + 1, c.y + 1)) / self.size
                    r[:, 8], r[:, 10:] = np.repeat(m, 3), 9
                    r, inv = np.unique(r, axis=0, return_inverse=True)
                    V.append(r), I.append(inv.reshape(-1, 3) + n0), S.append(np.full(len(F), use))
                    n0 += len(r)
                continue
            R, C = c.P.shape[:2]
            u = (c.x + 1 + c.cu * c.tw) / self.size
            v = (c.y + 1 + c.cv * c.th) / self.size
            r = np.empty((R, C, 14), "f4")
            r[..., :3], r[..., 3:6], r[..., 6], r[..., 7] = c.P, c.N, u[None], v[:, None]
            r[..., 8], r[..., 9], r[..., 10:] = c.mat, c.bevel, c.E
            a = (np.arange(R - 1)[:, None] * C + np.arange(C - 1)[None]).ravel() + n0
            t = np.concatenate([np.stack([a, a + 1, a + C + 1], 1), np.stack([a, a + C + 1, a + C], 1)])
            f = c.P.reshape(-1, 3)
            e = np.cross(f[t[:, 1] - n0] - f[t[:, 0] - n0], f[t[:, 2] - n0] - f[t[:, 0] - n0])
            flip = (e * c.N.reshape(-1, 3)[t[:, 0] - n0]).sum(1) < 0
            t[flip] = t[flip][:, [0, 2, 1]]
            keep = (np.abs(e).sum(1) > 1e-12)
            V.append(r.reshape(-1, 14))
            I.append(t[keep])
            S.append(np.full(keep.sum(), 3 if c.solid else 2))
            n0 += R * C
        return np.concatenate(V), np.concatenate(I).astype("i4"), np.concatenate(S)
