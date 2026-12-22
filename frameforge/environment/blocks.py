"""The Voxfinch look: a one-metre block world under film light, with people, trees and props kept real.

World builds blocks, slab() cuts finer parts from the same materials, tree() grows a natural tree,
look() sets a graded light, mirror() doubles the scene below still water or wet ground.
"""
import numpy as np
from math import sin, cos, pi
from frameforge.core.engine import V, T, unit, rgb
from frameforge.core.modeling import *

PATTERN = dict(noise=0, plank=1, grass=2, turf=3, leaf=4, log=5, brick=6, shoji=7, tile=8, light=9, win=10, smallbrick=11, asphalt=12, ribbon=13, pave=14)
_FACES = [((1, 0, 0), [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]), ((-1, 0, 0), [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)]), ((0, 1, 0), [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)]), ((0, -1, 0), [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)]), ((0, 0, 1), [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]), ((0, 0, -1), [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)])]


class World:
    """Sparse blocks. Only faces that touch air become geometry."""

    def __init__(self):
        self.d = {}

    def put(self, x, y, z, color, pattern="noise", light=0.0):
        self.d[x, y, z] = color, pattern, light

    def fill(self, a, b, color, pattern="noise", light=0.0):
        """a inclusive, b exclusive."""
        for x in range(a[0], b[0]):
            for y in range(a[1], b[1]):
                for z in range(a[2], b[2]):
                    self.d[x, y, z] = color, pattern, light

    def clear(self, a, b):
        for x in range(a[0], b[0]):
            for y in range(a[1], b[1]):
                for z in range(a[2], b[2]):
                    self.d.pop((x, y, z), None)

    def build(self, b):
        groups = {}
        for p, (c, k, e) in self.d.items():
            for f, (n, _) in enumerate(_FACES):
                o = self.d.get((p[0] + n[0], p[1] + n[1], p[2] + n[2]))
                if o and (o[1] != "leaf" or k == "leaf") and not (k == "leaf" and sum(p) % 3 == 0):
                    continue
                groups.setdefault((f, c, k, e), []).append(p)
        for (f, c, k, e), P in groups.items():
            n, q = _FACES[f]
            P = np.array(P, float)
            j = np.arange(len(P))[:, None] * 4
            b.add((P[:, None] + np.array(q, float)).reshape(-1, 3), np.tile(n, (4 * len(P), 1)), np.concatenate([j + [0, 1, 2], j + [0, 2, 3]]), c, kind=VOXEL, extra=e, aux=PATTERN[k])
        return b


def slab(b, p, d, color, pattern="noise", light=0.0, m=None, bev=0.012):
    """Any-size part in a block material: beams, steps, rails, tiles."""
    b.box(V(*p), V(*d), color, m=m, bevel=bev, kind=VOXEL, extra=light, aux=PATTERN[pattern])


LEAVES = dict(
    cherry=("ee9cb4", "f6c0ce", "e48aa6", "fbdde4"),
    summer=("5d8a34", "76a23f", "49752c", "8fb552"),
    maple=("b8401e", "d8641f", "9c2c1a", "e89a35"),
    pine=("2f5638", "3d6a42", "264a30", "4a7a4a"),
)


def tree(b, leaves, base, height=5.0, kind="cherry", seed=1, density=1.0, lean=(0.12, 0.05)):
    """A natural tree. Limbs taper, fork by real branch proportions and carry single leaves or petals.

    Wood goes in b, foliage in leaves (keep it a separate mesh). Returns the branch tips.
    """
    r, tips = np.random.default_rng(seed), []
    S = height / 5.0

    def limb(p, d, L, R, n):
        pts, q, e = [p], p.copy(), d.copy()
        for _ in range(6):
            e = unit(e + r.normal(0, 0.15, 3) + V(0, 0.05, 0))
            q = q + e * L / 6
            pts.append(q.copy())
        end = R * 0.66
        rad = np.linspace(R, end, 7)
        if n == 5:  # root flare
            rad[0] *= 1.45; rad[1] *= 1.10
        b.tube(pts, rad, "4e382e", 11 if n > 3 else 7, kind=BARK)
        if n <= 2:
            tips.extend(pts[2:])
        if n == 0:
            return
        kids = 3 if n > 3 else 2 + int(r.random() < 0.55)
        turn = r.uniform(0, 2 * pi)
        for i in range(kids):
            a = turn + i * 2.4  # golden angle keeps limbs from stacking
            side = unit(np.cross(e, V(sin(a), 0.2, cos(a))))
            # Two or three children together carry about the parent's cross-section.
            limb(pts[-1 - (i == 2)], unit(e * 0.72 + side * r.uniform(0.50, 0.90) + V(0, 0.03, 0)), L * r.uniform(0.68, 0.82), end * kids**-0.42, n - 1)

    limb(V(*base), unit(V(lean[0], 1, lean[1])), 1.55 * S, 0.21 * S, 5)
    P = np.array(tips)
    N = int(52000 * density)
    c = P[r.integers(len(P), size=N)] + r.normal(0, 0.15 * S, (N, 3))
    col = np.array([rgb(x) for x in LEAVES[kind]])
    u = r.normal(size=(N, 3)); u /= np.linalg.norm(u, axis=1)[:, None]
    v = np.cross(u, r.normal(size=(N, 3))); v /= np.linalg.norm(v, axis=1)[:, None]
    z = r.uniform(0.017, 0.033, N)[:, None] * S**0.5
    ratio = 0.70 if kind == "cherry" else 0.50
    Q = np.stack([c + u * z, c + v * z * ratio, c - u * z, c - v * z * ratio], 1).reshape(-1, 3)
    ctr = P.mean(0)
    out = c - ctr
    out /= np.linalg.norm(out, axis=1)[:, None] + 1e-6
    nn = np.repeat(np.cross(u, v) * 0.45 + out * 0.6 + V(0, 0.25, 0), 4, 0)  # crown shades as one soft volume
    k = np.arange(N)[:, None] * 4
    leaves.add(Q, nn, np.concatenate([k + [0, 1, 2], k + [0, 2, 3]]), np.repeat(col[r.integers(len(col), size=N)] * r.uniform(0.82, 1.1, (N, 1)), 4, 0), kind=LEAF, rough=0.7, extra=0.035)
    return P


def fallen(b, center, spread, n=600, kind="cherry", y=0.006, seed=2):
    """Petals or leaves resting on the ground below a tree."""
    r = np.random.default_rng(seed)
    for i in range(n):
        a = r.uniform(0, 2 * pi)
        b.box(V(0, 0, 0), V(0.050, 0.004, 0.038), LEAVES[kind][i % 4], m=T(center[0] + r.normal(0, spread), y + 0.004 * r.random(), center[2] + r.normal(0, spread), r.normal(0, 0.12), a, r.normal(0, 0.12)), bevel=0)


# palette: horizon, zenith, sun glow, low haze, ambient from above, ambient from below
LOOKS = dict(
    golden=dict(sky=((0.86, 0.74, 0.68), (0.20, 0.38, 0.68), (1.2, 0.74, 0.46), (1.02, 0.80, 0.64), (0.42, 0.46, 0.58), (0.32, 0.27, 0.21)), sun=(-0.62, 0.50, 0.40), sun_color=(3.6, 2.55, 1.62), fog=0.006, exp=0.80, shafts=0.35, tone=((0.95, 0.99, 1.07), (1.03, 1.0, 0.95), 1.10, 1.05)),
    noon=dict(sky=((0.47, 0.68, 0.98), (0.045, 0.165, 0.52), (1.0, 0.72, 0.42), (0.80, 0.84, 0.88), (0.38, 0.48, 0.64), (0.26, 0.25, 0.19)), sun=(-0.40, 0.82, 0.42), sun_color=(3.2, 2.9, 2.4), fog=0.003, exp=0.84, shafts=0.0, tone=((0.98, 1.0, 1.03), (1.02, 1.0, 0.98), 1.08, 1.04)),
    rain=dict(sky=((0.25, 0.32, 0.40), (0.10, 0.15, 0.22), (0.16, 0.18, 0.20), (0.27, 0.33, 0.39), (0.24, 0.31, 0.40), (0.12, 0.14, 0.17)), sun=(-0.30, 0.80, -0.52), sun_color=(0.42, 0.52, 0.66), fog=0.022, exp=1.20, shafts=0.0, tone=((0.93, 0.99, 1.08), (1.05, 1.0, 0.93), 1.14, 1.08)),
    snow=dict(sky=((0.42, 0.50, 0.62), (0.13, 0.19, 0.31), (0.40, 0.34, 0.30), (0.50, 0.56, 0.66), (0.30, 0.36, 0.48), (0.22, 0.25, 0.31)), sun=(0.66, 0.42, -0.45), sun_color=(1.5, 1.5, 1.65), fog=0.012, exp=1.02, shafts=0.25, tone=((0.94, 0.99, 1.07), (1.02, 1.0, 0.98), 1.08, 0.98)),
    moon=dict(sky=((0.060, 0.120, 0.250), (0.010, 0.022, 0.075), (0.10, 0.20, 0.40), (0.10, 0.17, 0.32), (0.085, 0.130, 0.255), (0.040, 0.050, 0.085)), sun=(0.10, 0.55, -0.83), sun_color=(0.62, 0.86, 1.45), fog=0.010, exp=1.12, shafts=0.05, tone=((0.92, 0.98, 1.10), (1.04, 1.0, 0.94), 1.10, 1.06)),
)


def look(s, name, center=(0, 1.5, 0), radius=9.0, **change):
    """Apply a tested light. Lamps, lens and any keyword can still be changed per shot."""
    k = {**LOOKS[name], **change}
    s.sky, s.sun, s.sun_color = k["sky"], unit(V(*k["sun"])), k["sun_color"]
    s.fog, s.exp, s.shafts, s.tone = k["fog"], k["exp"], k["shafts"], k["tone"]
    s.env, s.lamp_spec, s.clouds = 1.0, 1.0, (9e4, 9.1e4, 0.0)
    s.shadow = V(*center), radius
    return s


def mirror(s, draw, surface, y=0.0):
    """draw(R, **options) paints the scene once upright and once reflected below a WATER surface mesh.

    Draw only what stands ABOVE the surface here. Ground beside it belongs in a separate s.draw() call,
    and there must be no ground under the surface itself: it would hide the reflection.
    """
    draw(np.eye(4))
    draw(T(0, 2 * y, 0) @ np.diag([1.0, -1.0, 1.0, 1.0]), shadow=False)
    s.draw(surface, glass=True, shadow=False)


def water(x0, z0, x1, z1, y=0.0, color="2f6a86", wet=False):
    """Surface for mirror(). wet=True is a rain-wet road, wet="stone" wet paving with joints."""
    return Build().quad(V(x0, y, z0), V(x0, y, z1), V(x1, y, z1), V(x1, y, z0), color, nrm=V(0, 1, 0), kind=WATER, aux=2.0 if wet == "stone" else 1.0 if wet else 0.0).mesh()
