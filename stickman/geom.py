"""Baked geometry for the clips path: metres, Y up. Every vertex carries its own colour, texture layer and sky light."""
import numpy as np
from math import sin, cos, pi

STRIDE = 15  # position3 normal3 uv2 colour3 sky1 layer1 gloss1 glow1
LAYER = {n: i for i, n in enumerate(
    "plain plaster brick asphalt pavers concrete tin wood paint cloth bark shutter dirt tile leaf grass foliage rock".split())}
ATLAS, GLASS = -1, -2


def lin(c):
    """'#rrggbb', 'rrggbb' or an rgb triple in display values, returned as linear light."""
    if isinstance(c, str):
        c = c.lstrip("#")
        c = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return np.asarray(c, float) ** 2.2


def norm(v):
    v = np.asarray(v, float)
    return v / max(1e-9, np.linalg.norm(v))


def mat(p=(0, 0, 0), yaw=0.0, pitch=0.0, roll=0.0, s=1.0):
    cy, sy, cx, sx, cz, sz = cos(yaw), sin(yaw), cos(pitch), sin(pitch), cos(roll), sin(roll)
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    m = np.eye(4)
    m[:3, :3] = Ry @ Rx @ Rz * np.asarray(s)
    m[:3, 3] = p
    return m


class Shape:
    """Collects triangles. at(matrix) sets a transform for everything added afterwards."""

    def __init__(self):
        self.v, self.f, self.n, self.m = [], [], 0, np.eye(4)

    def at(self, m=None):
        self.m = np.eye(4) if m is None else m
        return self

    def add(self, p, n, uv, tris, c, layer="plain", gloss=0.0, glow=0.0):
        p, n = np.asarray(p, float).reshape(-1, 3), np.asarray(n, float).reshape(-1, 3)
        R = self.m[:3, :3]
        q = p @ R.T + self.m[:3, 3]
        k = n @ np.linalg.inv(R)
        k /= np.maximum(1e-9, np.linalg.norm(k, axis=1))[:, None]
        r = np.empty((len(p), STRIDE), "f4")
        r[:, :3], r[:, 3:6], r[:, 6:8] = q, k, uv
        r[:, 8:11] = lin(c) if isinstance(c, str) else c
        r[:, 11] = 1.0
        r[:, 12:] = LAYER[layer] if isinstance(layer, str) else layer, gloss, glow
        t = np.asarray(tris, int).reshape(-1, 3)
        g = np.cross(q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]])
        t = np.where(((g * k[t[:, 0]]).sum(1) < 0)[:, None], t[:, [0, 2, 1]], t)
        self.v.append(r)
        self.f.append(t + self.n)
        self.n += len(p)
        return self

    def quad(self, a, u, v, c, layer="plain", step=1.2, uv=None, tile=1.0, **kw):
        """A panel from corner a along edges u and v, cut into cells of about step metres so light can vary over it."""
        a, u, v = (np.asarray(x, float) for x in (a, u, v))
        lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        i, j = max(1, round(lu / step)), max(1, round(lv / step))
        s, t = np.meshgrid(np.linspace(0, 1, i + 1), np.linspace(0, 1, j + 1), indexing="ij")
        p = a + s[..., None] * u + t[..., None] * v
        if uv is None:
            w = self.m[:3, :3] @ a + self.m[:3, 3]
            k = float(w[0] * 0.37 + w[2] * 0.61)
            st = np.stack([(s * lu + k) / tile, (t * lv) / tile], -1)
        else:
            (u0, v0, u1, v1) = uv
            st = np.stack([u0 + s * (u1 - u0), v0 + t * (v1 - v0)], -1)
        x, y = np.meshgrid(np.arange(i), np.arange(j), indexing="ij")
        q = (x * (j + 1) + y).ravel()
        f = np.concatenate([np.stack([q, q + j + 1, q + j + 2], 1), np.stack([q, q + j + 2, q + 1], 1)])
        return self.add(p, np.tile(np.cross(u, v), ((i + 1) * (j + 1), 1)), st.reshape(-1, 2), f, c, layer, **kw)

    def box(self, p, d, c, layer="plain", step=9.0, skip="", **kw):
        """Centre p, size d. skip lists hidden faces, e.g. '-y' for the underside."""
        (x, y, z), (w, h, l) = p, np.asarray(d, float) / 2
        F = {"+x": ((x + w, y - h, z + l), (0, 0, -2 * l), (0, 2 * h, 0)), "-x": ((x - w, y - h, z - l), (0, 0, 2 * l), (0, 2 * h, 0)),
             "+z": ((x - w, y - h, z + l), (2 * w, 0, 0), (0, 2 * h, 0)), "-z": ((x + w, y - h, z - l), (-2 * w, 0, 0), (0, 2 * h, 0)),
             "+y": ((x - w, y + h, z + l), (2 * w, 0, 0), (0, 0, -2 * l)), "-y": ((x - w, y - h, z - l), (2 * w, 0, 0), (0, 0, 2 * l))}
        for k, (a, u, v) in F.items():
            if k not in skip:
                self.quad(a, u, v, c, layer, step, **kw)
        return self

    def grid(self, p, c, layer="plain", closed=False, flip=False, tile=1.0, **kw):
        """A smooth skin through points p[i, j]."""
        p = np.asarray(p, float)
        if closed:
            p = np.concatenate([p, p[:, :1]], 1)
        a, b, _ = p.shape
        du = np.gradient(p, axis=0)
        dv = np.gradient(p, axis=1)
        if closed:
            dv[:, 0] = dv[:, -1] = (p[:, 1] - p[:, -2]) / 2
        n = np.cross(du, dv) * (-1 if flip else 1)
        bad = np.linalg.norm(n, axis=2) < 1e-10
        if bad.any():
            n[bad] = (p - p.mean((0, 1)))[bad]
        lu = np.concatenate([[0], np.linalg.norm(np.diff(p[:, 0], axis=0), axis=1).cumsum()])
        lv = np.concatenate([[0], np.linalg.norm(np.diff(p[a // 2], axis=0), axis=1).cumsum()])
        st = np.stack(np.meshgrid(lu, lv, indexing="ij"), -1) / tile
        i, j = (x.ravel() for x in np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing="ij"))
        q = i * b + j
        return self.add(p, n, st.reshape(-1, 2), np.concatenate([np.stack([q, q + b, q + b + 1], 1), np.stack([q, q + b + 1, q + 1], 1)]), c, layer, **kw)

    def tube(self, pts, r, c, layer="plain", n=6, **kw):
        pts = np.asarray(pts, float)
        r = np.broadcast_to(np.asarray(r, float), len(pts))
        d = np.gradient(pts, axis=0)
        x = np.cross(d[0], (0, 1, 0) if abs(norm(d[0])[1]) < 0.9 else (1, 0, 0))
        a = np.arange(n) * 2 * pi / n
        P = []
        for p, q, w in zip(pts, d, r):
            q = norm(q); x = norm(x - q * (x @ q)); y = np.cross(q, x)
            P.append(p + w * (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y))
        return self.grid(P, c, layer, closed=True, flip=True, **kw)

    def lathe(self, prof, c, layer="plain", n=16, p=(0, 0, 0), **kw):
        """prof is (radius, height) from bottom to top."""
        a = np.arange(n) * 2 * pi / n
        r = np.asarray(prof, float)
        q = np.stack([r[:, :1] * np.cos(a), np.repeat(r[:, 1:], n, 1), r[:, :1] * np.sin(a)], 2) + np.asarray(p, float)
        return self.grid(q, c, layer, closed=True, **kw)

    def ball(self, p, r, c, n=14, **kw):
        a = np.linspace(-pi / 2, pi / 2, n // 2 + 1)
        r = np.broadcast_to(np.asarray(r, float), 3)
        b = np.arange(n) * 2 * pi / n
        u = np.stack([np.cos(a)[:, None] * np.cos(b), np.repeat(np.sin(a)[:, None], n, 1), np.cos(a)[:, None] * np.sin(b)], 2)
        return self.grid(u * r + np.asarray(p, float), c, closed=True, **kw)

    def join(self, other, m=None):
        r = other.v.copy()
        if m is not None:
            r[:, :3] = r[:, :3] @ m[:3, :3].T + m[:3, 3]
            r[:, 3:6] = r[:, 3:6] @ np.linalg.inv(m[:3, :3])
            r[:, 3:6] /= np.linalg.norm(r[:, 3:6], axis=1)[:, None]
        self.v.append(r)
        self.f.append(other.f + self.n)
        self.n += len(r)
        return self

    def done(self):
        return Solid(np.concatenate(self.v), np.concatenate(self.f))


class Solid:
    """Finished mesh. Leaves (layer 14) and lettering (layer -1) are kept in their own index ranges."""

    def __init__(self, v, f):
        self.v, self.f = np.asarray(v, "f4"), np.asarray(f, "i4")
        lo, hi = self.v[:, :3].min(0), self.v[:, :3].max(0)
        self.c, self.r = (lo + hi) / 2, float(np.linalg.norm(hi - lo) / 2)

    def cells(self, size=5.0):
        """Rows of (kind, first triangle, count, low corner, high corner). Triangles are sorted so each cell is one run.

        Kinds: 0 solid, 1 leaves, 2 lettering, 3 glass, 4 thin sheets seen from both sides, 5 solid and shiny,
        6 grass, 7 crowns, 8 cliffs, 9 any of them and shiny, 10 any of them, also mixed.
        """
        k = self.v[self.f[:, 0], 12]
        kind = np.where(k == LAYER["leaf"], 1, np.where(k < -1.5, 3, np.where(k < 0, 2, np.where(k == LAYER["cloth"], 4, np.where(self.v[:, 13][self.f].max(1) > 0.02, 5, 0)))))
        m = self.v[:, 12][self.f]  # materials of the three corners
        for n, y in ((15, 6), (16, 7), (17, 8)):  # each has a shader of its own, a processor would run them all
            kind = np.where((kind == 0) & (np.abs(m - n) < 0.01).all(1), y, kind)
        far = (m > 14.4).any(1)  # snow that turns into rock inside one triangle needs all of them
        kind = np.where(far & (kind == 0), 10, np.where(far & (kind == 5), 9, kind))
        q = self.v[:, :3][self.f]
        c = q.mean(1)
        g = np.floor(c / (size, size, size)).astype(int) if self.r > size * 2 else np.zeros((len(c), 3), int)
        big = (np.ptp(q, axis=1).max(1) > size) & (self.r > size * 2)  # long pieces would stretch a cell
        o = np.lexsort((g[:, 1], g[:, 2], g[:, 0], big, kind))
        self.f, key = self.f[o], np.column_stack([kind, big, g])[o]
        q = q[o]
        cut = np.flatnonzero(np.r_[True, (np.diff(key, axis=0) != 0).any(1), True])
        lo, hi = q.min(1), q.max(1)
        return [(int(key[a, 0]), int(a), int(b - a), lo[a:b].min(0), hi[a:b].max(0)) for a, b in zip(cut, cut[1:])]
