"""Drawn people in the live place: each one a fresh drawing for every frame, on a card that faces the lens, lit and shadowed by the place.

    folk = People(folder with cast.py)                         # starts the drawing workers
    cards = folk.draw([Shown("sable", pose, joints, at=(0, 1, 0))], scale)      # svg metres -> Card, ready for View.frame(people=...)
"""
import functools
import importlib
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from typing import Any

import numpy as np

UNITS = 303.0
BOX = (-420, -660, 840, 800)                      # what a drawing may cover, in its own units
HIGH = dict(sable=1.0, wife=.955, wife0=.955, guard=1.03)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def library(cast):
    """Join the character library (SABLE, or _sable-ref beside the engine) to this one and load a film's cast.py."""
    sable = os.environ.get("SABLE") or os.path.join(ROOT, "_sable-ref")
    os.environ["SABLE"] = sable
    for p in (os.path.abspath(cast), ROOT):
        if p not in sys.path:
            sys.path.insert(0, p)
    import stickman
    import stickman.cinema
    for m in (stickman, stickman.cinema):
        p = os.path.join(sable, *m.__name__.split("."))
        if os.path.isdir(p) and p not in m.__path__:
            m.__path__.append(p)
    return importlib.import_module("cast")


@dataclass
class Shown:
    who: str
    pose: Any
    joints: dict
    at: tuple                      # where he stands, metres
    left: bool = False             # looks to the left of the picture
    tint: tuple = (1, 1, 1)        # the light on him
    under: str = ""                # svg behind and in front of the body, in the drawing's own units
    over: str = ""
    feet: tuple = ()               # world points of the feet, for the dark under them
    lamp: Any = None               # the light that throws his shadow: a world point
    dark: float = .55
    nearer: float = .30
    sharp: float = 1.0             # below 1 for what is soft or far, such as rain: fewer dots to draw


def seen(plan, t, s, dt=1 / 60, edge=1.2, n=33):
    """The part of a drawing that is in the picture at t, in drawing units, with a margin for a fast camera."""
    x, y = np.linspace(BOX[0], BOX[0] + BOX[2], n), np.linspace(BOX[1], BOX[1] + BOX[3], n)
    q = HIGH.get(s.who, 1.0) / UNITS
    X, Y = np.meshgrid(x, y)
    hit = np.zeros(X.shape, bool)
    for a in (t - dt, t, t + dt):
        a = min(max(a, 0), plan.end)
        d = np.subtract(plan.at(a)[0], s.at)[:2]
        d = d / max(np.linalg.norm(d), 1e-6)
        g = np.array((-d[1], d[0], 0)) * (-1 if s.left else 1)
        (px, py), deep = (lambda o: (o[0].T, o[1]))(plan.project((np.asarray(s.at, float) + g * (X.ravel() * q)[:, None] + np.array((0, 0, -q)) * Y.ravel()[:, None]), a))
        hit |= ((np.abs(px) < edge * plan.w / plan.h / 2) & (np.abs(py) < edge / 2) & (deep > .05)).reshape(X.shape)
    if not hit.any():
        return BOX[0], BOX[0], BOX[1], BOX[1]
    i, j = np.nonzero(hit.any(0))[0], np.nonzero(hit.any(1))[0]
    return tuple(int(v) for v in (x[max(i[0] - 1, 0)], x[min(i[-1] + 1, n - 1)] + 1, y[max(j[0] - 1, 0)], y[min(j[-1] + 1, n - 1)] + 1))


@dataclass
class Card:
    tex: Any
    box: tuple
    at: tuple
    left: bool
    tint: tuple
    nearer: float
    shadows: list = field(default_factory=list)

    def axes(self, eye):
        d = np.subtract(eye, self.at)[:2]
        d = d / max(np.linalg.norm(d), 1e-6)
        s = -1.0 if self.left else 1.0
        return (-d[1] * s, d[0] * s, 0.0), (0.0, 0.0, 1.0)


def _start(cast):
    global C, sable, art, cv2
    C = library(cast)
    import cv2
    cv2.setNumThreads(1)
    from stickman.sable import art, sable


def _svg(inner, box, k):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{box[2] * k:.0f}" height="{box[3] * k:.0f}" viewBox="{box[0]} {box[1]} {box[2]} {box[3]}">{inner}</svg>'


def _form(im):
    """Soft roundness from the outline alone: light from the upper left, shade on the other side."""
    m = ((im[..., 3] > .6) & (im[..., :3].max(-1) > .125)).astype("u1")
    hole = ((im[..., 3] > .5) & (m == 0)).astype("u1")
    n, lab, st, _ = cv2.connectedComponentsWithStats(hole, connectivity=8)
    m[np.isin(lab, [c for c in range(1, n) if st[c, 4] < 420])] = 1
    z = art.inflate(m, 230).astype("f4")
    N = np.dstack((-cv2.Sobel(z, 5, 1, 0, ksize=5) / 128, -cv2.Sobel(z, 5, 0, 1, ksize=5) / 128, np.full_like(z, .85)))
    N /= np.linalg.norm(N, axis=2, keepdims=True)
    L = np.array((-.45, -.62, .64))
    d = np.clip(N @ (L / np.linalg.norm(L)) * .62 + .40, 0, 1)[..., None]
    d = d * d * (3 - 2 * d)
    w = cv2.dilate(m, np.ones((3, 3), "u1"))[..., None]
    return ((np.array((.50, .53, .62)) * (1 - d) + np.array((1.05, 1.04, 1.02)) * d) * w + (1 - w)).astype("f4")


@functools.lru_cache(24)
def _whole(inner, left):
    """The shading of a whole drawing and where it lies. Things that lie still are asked for again and again."""
    small = sable.raster(_svg(inner, BOX, 1.0))
    form = _form(small[:, ::-1] if left else small)              # the light stays on its side when the drawing is turned round
    form = form[:, ::-1] if left else form
    ys, xs = np.nonzero(small[..., 3] > .004)
    return form, max(xs.min() - 6, 0), min(xs.max() + 7, BOX[2]), max(ys.min() - 6, 0), min(ys.max() + 7, BOX[3])


def _draw(job):
    who, P, J, left, under, over, k, seen = job
    inner = C.sable_svg(P, J)[0] if who == "sable" else C.figure(who, P, J=J)[0]
    inner = under + inner + over
    form, x0, x1, y0, y1 = _whole(inner, left)
    if seen:                                                     # only what the picture shows of him: a close-up of a face needs no boots
        X0, X1, Y0, Y1 = max(x0, seen[0] - BOX[0]), min(x1, seen[1] - BOX[0]), max(y0, seen[2] - BOX[1]), min(y1, seen[3] - BOX[1])
        x0, x1, y0, y1 = (X0, X1, Y0, Y1) if X1 - X0 > 8 and Y1 - Y0 > 8 else (x0, x0 + 8, y0, y0 + 8)
    box = (BOX[0] + int(x0), BOX[1] + int(y0), int(x1 - x0), int(y1 - y0))
    im = sable.raster(_svg(inner, box, k))
    f = cv2.resize(np.ascontiguousarray(form[box[1] - BOX[1]:box[1] - BOX[1] + box[3], box[0] - BOX[0]:box[0] - BOX[0] + box[2]]), (im.shape[1], im.shape[0]), interpolation=cv2.INTER_LINEAR)
    a = im[..., 3:]
    out = np.concatenate([np.clip(im[..., :3] * f, 0, 1) * a, a], -1)
    return (out[::-1] * 255 + .5).astype(np.uint8), box


class People:
    def __init__(self, cast, workers=8):
        self.pool = ProcessPoolExecutor(workers, initializer=_start, initargs=(cast,))
        self.tex = {}

    def ask(self, shown, k, seen=None):
        """Start drawing; k: picture dots per drawing unit, one for all or one for each; seen: for each, the part of the drawing in the picture (x0, x1, y0, y1)."""
        k = k if isinstance(k, list) else [k] * len(shown)
        return [(s, self.pool.submit(_draw, (s.who, s.pose, s.joints, s.left, s.under, s.over, float(np.clip(z * s.sharp, .5, 6)), w)))
                for s, z, w in zip(shown, k, seen or [None] * len(shown))]

    def cards(self, ctx, asked):
        import moderngl
        out = []
        for i, (s, f) in enumerate(asked):
            im, box = f.result()
            h, w = im.shape[:2]
            t = self.tex.pop(i, None)
            if t is None or t.size != (w, h):
                if t is not None:
                    t.release()
                t = ctx.texture((w, h), 4)
                t.filter, t.repeat_x, t.repeat_y = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR), False, False
            t.write(im.tobytes())
            t.build_mipmaps()
            self.tex[i] = t
            q = HIGH.get(s.who, 1.0) / UNITS
            m = (box[0] * q, -(box[1] + box[3]) * q, (box[0] + box[2]) * q, -box[1] * q)
            c = Card(t, m, tuple(map(float, s.at)), s.left, s.tint, s.nearer)
            for p in s.feet:
                c.shadows.append((2, (p[0], p[1], s.at[2] + .012), (.27, 0, 0), (0, .15, 0), s.dark))
            if s.lamp is not None:                                # lies on the floor, away from the lamp
                d = np.subtract(s.at, s.lamp).astype(float)
                g = d[:2] / max(-d[2], .3)
                n = np.linalg.norm(g)
                g = g * min(1.0, 1.1 / max(n, 1e-6))
                sx = -1.0 if s.left else 1.0
                c.shadows.append((1, (s.at[0], s.at[1], s.at[2] + .010), (sx, 0, 0), (float(g[0]), float(g[1]), 0), s.dark * .8))
            out.append(c)
        return out

    def close(self):
        self.pool.shutdown()
