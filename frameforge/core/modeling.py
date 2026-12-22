"""Mesh construction in metres: lofts, lathes, tubes and bevelled solids with true normals."""
import numpy as np
from math import sin, cos, pi
from frameforge.core.engine import V, T, I, unit, rgb
from frameforge.core.cinematic import Mesh

GEN, LEAF, LATEX, WINDOW, LAWN, PAINT, GLASS, METAL, STONE, SHINGLE, GLOSS, VOX, BOARD, GLOW, BARK, SIDING, PROP, ENAMEL, ATLAS, FACADE, WOOD, PUFF, CLOTH, STREET, BRUSHED, CARPET, SKIN, CEILING, CONCRETE, STEEL, PLY, HALO, VOXEL, WATER, PAPER, PIXEL = range(36)


class Build:
    fine = False  # set True for close-up work: bevels every part above 9 mm and closes thin ones

    def __init__(self):
        self.v, self.f, self.n = [], [], 0

    def add(self, p, nrm, tris, c, kind=GEN, rough=0.6, extra=0.0, aux=0.0, m=None):
        p, nrm = np.asarray(p, float).reshape(-1, 3), np.asarray(nrm, float).reshape(-1, 3)
        if m is not None:
            p = p @ m[:3, :3].T + m[:3, 3]
            nrm = nrm @ m[:3, :3].T
        nrm = nrm / np.maximum(1e-9, np.linalg.norm(nrm, axis=1))[:, None]
        k = len(p)
        col = np.asarray(rgb(c) if isinstance(c, str) else c, float)
        rows = np.zeros((k, 13))
        rows[:, :3], rows[:, 3:6], rows[:, 6:9] = p, nrm, col
        rows[:, 9], rows[:, 10], rows[:, 11], rows[:, 12] = rough, kind, extra, aux
        t = np.asarray(tris, int).reshape(-1, 3)
        # Orient by the supplied normals.
        g = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
        flip = (g * (nrm[t[:, 0]] + nrm[t[:, 1]] + nrm[t[:, 2]])).sum(1) < 0
        t[flip] = t[flip][:, [0, 2, 1]]
        self.v.append(rows)
        self.f.append(t + self.n)
        self.n += k
        return self

    def grid(self, p, c, closed=False, inside=None, **kw):
        """p[u, v, 3]; closed joins v ends. inside: axis points used to face normals outward."""
        p = np.asarray(p, float)
        a, b, _ = p.shape
        du = np.gradient(p, axis=0)
        dv = (np.roll(p, -1, 1) - np.roll(p, 1, 1)) if closed else np.gradient(p, axis=1)
        nrm = np.cross(dv, du)
        bad = np.linalg.norm(nrm, axis=2) < 1e-12
        ctr = p.mean(1, keepdims=True) if inside is None else np.asarray(inside, float).reshape(-1, 1, 3)
        if closed or inside is not None:
            s = np.sign((nrm * (p - ctr)).sum(2)).sum()
            if s < 0:
                nrm = -nrm
        if bad.any():
            for i in (0, a - 1):
                if bad[i].any():
                    j = 1 if i == 0 else a - 2
                    nrm[i] = p[i].mean(0) - p[j].mean(0)
        i, j = np.meshgrid(np.arange(a - 1), np.arange(b if closed else b - 1), indexing="ij")
        i, j = i.ravel(), j.ravel()
        k = (j + 1) % b
        q = np.stack([i * b + j, (i + 1) * b + j, (i + 1) * b + k, i * b + k], 1)
        return self.add(p, nrm, np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), c, **kw)

    def lathe(self, prof, c, n=32, **kw):
        """prof: (radius, y) pairs, revolved about Y."""
        a = np.arange(n) * 2 * pi / n
        r = np.asarray(prof, float)
        p = np.stack([r[:, :1] * np.cos(a), np.repeat(r[:, 1:2], n, 1), r[:, :1] * np.sin(a)], 2)
        return self.grid(p, c, closed=True, **kw)

    def ball(self, p, r, c, n=20, **kw):
        a = np.linspace(-pi / 2, pi / 2, n // 2 + 1)
        r = np.broadcast_to(np.asarray(r, float), 3)
        b = np.arange(n) * 2 * pi / n
        u = np.stack([np.cos(a)[:, None] * np.cos(b), np.repeat(np.sin(a)[:, None], n, 1), np.cos(a)[:, None] * np.sin(b)], 2)
        i, j = np.meshgrid(np.arange(n // 2), np.arange(n), indexing="ij")
        i, j = i.ravel(), j.ravel(); k = (j + 1) % n
        q = np.stack([i * n + j, (i + 1) * n + j, (i + 1) * n + k, i * n + k], 1)
        return self.add(u * r + np.asarray(p, float), u / r, np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), c, **kw)

    def tube(self, pts, r, c, n=10, cap=True, **kw):
        pts = np.asarray(pts, float)
        r = np.broadcast_to(np.asarray(r, float), len(pts))
        d = np.gradient(pts, axis=0)
        x = np.cross(d[0], V(0, 1, 0) if abs(unit(d[0])[1]) < 0.9 else V(1, 0, 0))
        rings = []
        for p, q, w in zip(pts, d, r):
            q = unit(q); x = unit(x - q * (x @ q)); y = np.cross(q, x)
            a = np.arange(n) * 2 * pi / n
            rings.append(p + w * (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y))
        self.grid(rings, c, closed=True, inside=pts, **kw)
        if cap:
            for i, s in ((0, -1), (-1, 1)):
                self.fan(rings[i], d[i] * s, c, **kw)
        return self

    def fan(self, ring, nrm, c, **kw):
        ring = np.asarray(ring, float)
        k = len(ring)
        return self.add(ring, np.tile(nrm, (k, 1)), [[0, i, i + 1] for i in range(1, k - 1)], c, **kw)

    def quad(self, a, b, c_, d, c, nrm=None, **kw):
        p = np.array([a, b, c_, d], float)
        nn = np.cross(p[1] - p[0], p[3] - p[0]) if nrm is None else nrm
        return self.add(p, np.tile(nn, (4, 1)), [[0, 1, 2], [0, 2, 3]], c, **kw)

    def box(self, p, d, c, bevel=0.004, m=None, **kw):
        """Chamfered solid; the bevel catches a highlight like a real machined edge."""
        h = np.asarray(d, float) / 2
        r = min(bevel, *(h * 0.45))
        from frameforge.core.cinematic import rounded_cube

        global _cube
        if _cube is None:
            _cube = rounded_cube()
        if Build.fine:  # closed corners on small parts too
            v, f = _cube if min(d) > 0.009 and bevel else _plain()
            r = r if v is _cube[0] else 0.0
        else:
            v, f = _cube if min(d) > 0.03 else _plain()
        q = np.sign(v[:, :3]) * (h - r) + v[:, 3:] * r + np.asarray(p, float)
        return self.add(q, v[:, 3:], f, c, m=m, **kw)

    def join(self, mesh, m=None):
        rows = mesh.rows.astype(float).copy()
        if m is not None:
            rows[:, :3] = rows[:, :3] @ m[:3, :3].T + m[:3, 3]
            rows[:, 3:6] = rows[:, 3:6] @ m[:3, :3].T
            rows[:, 3:6] /= np.linalg.norm(rows[:, 3:6], axis=1)[:, None]
        self.v.append(rows); self.f.append(mesh.tris + self.n); self.n += len(rows)
        return self

    def mesh(self):
        return Mesh(np.concatenate(self.v), np.concatenate(self.f))


_cube = None
_flat = []


def _plain():
    if not _flat:
        v, f = [], []
        for ax in range(3):
            for s in (-1, 1):
                k = len(v)
                for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    c = [0, 0, 0]; c[ax] = s; c[(ax + 1) % 3] = a; c[(ax + 2) % 3] = b
                    n = [0, 0, 0]; n[ax] = s
                    v.append(c + n)
                f += [[k, k + 1, k + 2], [k, k + 2, k + 3]]
        _flat.append((np.array(v, "f4"), np.array(f)))
    return _flat[0]
