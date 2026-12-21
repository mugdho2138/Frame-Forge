"""Cessna 172-class trainer: 11.0 m span, 8.28 m length, 1.905 m propeller, NACA 2412 wing.

Nose along +Z, Y-up, origin at the cabin floor near the centre of gravity.
Coordinated flight comes from coordinated(): bank follows path curvature and speed.
"""
import numpy as np
from math import sin, cos, pi, atan2, atan
from functools import lru_cache
from frameforge.core.engine import V, T, unit, I
from frameforge.core.modeling import *

WHITE, RED, NAVY = "f1efe8", "b3221f", "1d2f55"
#  z     width half, bottom, top, squareness
SEC = [(2.62, .20, .02, .46, 2.0), (2.52, .36, -.14, .60, 2.3), (2.2, .47, -.26, .70, 2.7), (1.7, .52, -.33, .76, 3.0), (1.28, .545, -.36, .80, 3.2),
       (0.72, .56, -.38, 1.30, 3.6), (0.45, .56, -.38, 1.42, 3.8), (-.5, .56, -.38, 1.42, 3.8), (-1.0, .53, -.34, 1.36, 3.4), (-1.6, .44, -.22, 1.12, 2.8),
       (-2.3, .33, -.08, .86, 2.5), (-3.4, .22, .10, .72, 2.3), (-4.6, .11, .28, .64, 2.1), (-5.2, .05, .36, .60, 2.0)]


def _section(z):
    a = np.array(SEC)[::-1]
    from scipy.interpolate import PchipInterpolator

    return PchipInterpolator(a[:, 0], a[:, 1:])(z)


def _ring(z, n=64, grow=0.0):
    w, lo, hi, e = _section(z)
    a = np.arange(n) * 2 * pi / n - pi / 2
    x = np.sign(np.cos(a)) * abs(np.cos(a)) ** (2 / e) * (w + grow)
    y = np.sign(np.sin(a)) * abs(np.sin(a)) ** (2 / e) * ((hi - lo) / 2 + grow) + (hi + lo) / 2
    # Cabin sides lean inward above the sill, like the real greenhouse.
    x = x * (1 - 0.20 * np.clip((y - 0.68) / 0.74, 0, 1))
    return np.stack([x, y, np.full(n, z)], 1)


def _foil(n=22, m=.02, p=.4, t=.12):
    x = (1 - np.cos(np.linspace(0, pi, n))) / 2
    yt = 5 * t * (.2969 * np.sqrt(x) - .126 * x - .3516 * x**2 + .2843 * x**3 - .1036 * x**4)
    yc = np.where(x < p, m / p**2 * (2 * p * x - x * x), m / (1 - p) ** 2 * (1 - 2 * p + 2 * p * x - x * x))
    return np.concatenate([np.stack([x[::-1], (yc + yt)[::-1]], 1), np.stack([x, yc - yt], 1)[1:-1]])


FOIL = _foil()


def _wing(b, stations, foil, c, vertical=False, cut=None, lo=0.0, hi=1.0):
    """stations: (span, leading-edge z, y, chord, twist). cut limits the chord fraction."""
    rows = []
    for sp, le, y, ch, tw in stations:
        f = foil.copy()
        f[:, 0] = np.clip(f[:, 0], lo, hi)
        if hi < 1 or lo > 0:
            base = foil[:, 0]
            up = np.arange(len(f)) < len(f) // 2 + 1
            o = np.argsort(base[up])
            f[up, 1] = np.interp(f[up, 0], base[up][o], foil[up, 1][o])
            o = np.argsort(base[~up])
            f[~up, 1] = np.interp(f[~up, 0], base[~up][o], foil[~up, 1][o])
        z = -(f[:, 0] - .25) * ch
        h = f[:, 1] * ch
        zz = z * cos(tw) + h * sin(tw)
        yy = h * cos(tw) - z * sin(tw) * -1
        rows.append(np.stack([yy + y, np.full(len(f), sp), zz + le], 1) if vertical else np.stack([np.full(len(f), sp), yy + y, zz + le], 1))
    r = np.array(rows)
    b.grid(r, c, closed=True, kind=ENAMEL, rough=.22)
    for i, s in ((0, -1), (-1, 1)):
        d = r[-1].mean(0) - r[0].mean(0)
        k = len(foil)
        b.add(r[i], np.tile(d * s, (k, 1)), [[j, (j + 1) % k, k - 1 - j] for j in range(k // 2)] + [[(j + 1), k - 1 - j, k - 2 - j] for j in range(k // 2 - 1)], c, kind=ENAMEL, rough=.25)


WY = 1.36


def _st(x):
    """Constant chord to 2.5 m, then taper to the tip, 1.7 degrees of dihedral."""
    a = abs(x)
    u = max(0, (a - 2.6) / 2.9)
    ch = 1.63 - .50 * u
    return (x, .28 - .02 * u, WY + a * .030, ch, .026 - .052 * u)


ZS = np.concatenate([np.linspace(2.62, 1.3, 14), np.linspace(1.25, -1.0, 40), np.linspace(-1.1, -5.2, 26)])


@lru_cache(None)
def airframe():
    b = Build()
    zs = ZS
    r = np.array([_ring(z) for z in zs])
    g = Build().grid(r, WHITE, closed=True, kind=ENAMEL, rough=.2)
    rows = g.v[0]
    rows[:, 12] = 1.0
    b.v.append(rows); b.f.append(g.f[0]); b.n += len(rows)
    b.fan(r[0], V(0, 0, 1), WHITE, kind=ENAMEL, rough=.25)
    # cowl inlets, landing light, exhaust
    for k in (-1, 1):
        b.ball(V(k * .235, .31, 2.545), (.105, .068, .03), "0b0b0d", 16)
    b.ball(V(0, -.02, 2.50), (.12, .055, .03), "0b0b0d", 16)
    b.tube([V(.16, -.24, 1.75), V(.16, -.40, 1.70), V(.16, -.46, 1.60)], .032, "5a5552", 12, kind=METAL, rough=.5)
    # wings with a gap line at ailerons and flaps
    xs = np.concatenate([np.linspace(.0, 2.6, 6), np.linspace(2.75, 5.38, 7)])
    for k in (-1, 1):
        _wing(b, [_st(k * x) for x in xs], FOIL, WHITE, hi=.76)
        _wing(b, [_st(k * x) for x in np.linspace(.62, 2.72, 5)], FOIL, WHITE, lo=.768)
        tip = _st(k * 5.38)
        st = [(k * (5.38 + .12 * sin(a)), tip[1] - .02 * a, tip[2] + .012 * a, tip[3] * (.35 + .65 * cos(a)) , tip[4]) for a in np.linspace(0, 1.35, 6)]
        _wing(b, st, FOIL, RED)
        b.ball(V(k * 5.50, tip[2] + .03, tip[1] + .18), (.03, .028, .06), "ff2a1c" if k > 0 else "25d06a", 12, kind=GLOW, extra=2.2)
        # strut: streamlined section, fuselage sill to 47% semispan
        p0, p1 = V(k * .53, -.26, .55), V(k * 2.55, WY + .02, .42)
        d = unit(p1 - p0); ax = unit(np.cross(d, V(0, 0, 1)))
        a = np.arange(16) * pi / 8
        ring = lambda p: p + np.stack([.021 * np.cos(a)] * 3, 1) * ax + np.stack([.075 * np.sin(a)] * 3, 1) * V(0, 0, 1)
        b.grid(np.array([ring(p0), ring((p0 + p1) / 2), ring(p1)]), WHITE, closed=True, kind=ENAMEL, rough=.25)
        # main gear: spring leg, tyre, wheel fairing
        b.tube([V(k * .42, -.33, -.18), V(k * .80, -.58, -.22), V(k * 1.22, -.90, -.24)], [.052, .042, .034], WHITE, 12, kind=ENAMEL, rough=.3)
        _wheel(b, V(k * 1.27, -.985, -.24), .215, .075)
        b.ball(V(k * 1.27, -.90, -.28), (.105, .165, .42), WHITE, 28, kind=ENAMEL, rough=.22)
        b.ball(V(k * 1.27, -.90, -.28), (.1065, .05, .425), RED, 28, kind=ENAMEL, rough=.22)
        # stabiliser
        _wing(b, [(k * x, -4.72 - .08 * x, .52, 1.12 - .30 * x, 0) for x in np.linspace(.02, 1.68, 6)], _foil(16, 0, .4, .09), WHITE, hi=.60)
    b.tube([V(0, -.24, 1.98), V(0, -.62, 2.03), V(0, -.86, 2.06)], [.045, .038, .032], "b9bec2", 12, kind=METAL, rough=.3)
    _wheel(b, V(0, -.985, 2.08), .19, .06)
    b.ball(V(0, -.90, 2.03), (.09, .15, .36), WHITE, 24, kind=ENAMEL, rough=.22)
    # swept fin with dorsal fillet
    fin = [(.55, -4.25, 0, 1.75, 0), (.75, -4.45, 0, 1.42, 0), (1.05, -4.62, 0, 1.22, 0), (1.70, -5.02, 0, .92, 0), (1.74, -5.05, 0, .84, 0)]
    _wing(b, fin, _foil(16, 0, .4, .085), RED, vertical=True, hi=.62)
    b.ball(V(0, 1.78, -5.18), (.03, .035, .05), "ff3b24", 12, kind=GLOW, extra=1.2)
    # registration on both sides of the boom
    return b.mesh()


def _wheel(b, p, r, w):
    a = np.linspace(-pi / 2, pi / 2, 9)
    prof = [(r - .05, -w)] + [(r - .05 + .05 * cos(t), w * sin(t)) for t in a] + [(r - .05, w)]
    m = T(*p, 0, 0, pi / 2)
    b.lathe(prof, "17181a", 32, rough=.85, m=m)
    b.lathe([(0, -w * .7), (r - .05, -w * .8), (r - .05, w * .8), (0, w * .7)], "c9cdd0", 24, kind=METAL, rough=.35, m=m)


@lru_cache(None)
def glass():
    """Windscreen, side and rear windows, drawn just proud of the opaque cabin aperture."""
    b, f = Build(), Build()
    n = 192

    def patch(z0, z1, a0, a1, c, dst, grow, k=9, **kw):
        a = np.linspace(a0, a1, 33)
        rows = []
        zz = [z0] + [z for z in ZS if z1 + 1e-4 < z < z0 - 1e-4] + [z1]
        for z in zz:
            q = _ring(z, n, grow)
            ang = np.arange(n + 1) * 2 * pi / n - pi / 2
            q = np.vstack([q, q[:1]])
            rows.append(np.stack([np.interp(a, ang, q[:, i]) for i in range(3)], 1))
        r = np.array(rows)
        ins = np.array([[0, .6, z] for z in zz])
        dst.grid(r, c, inside=ins, **kw)

    return b, f, patch


@lru_cache(None)
def windows():
    _, _, patch = glass()
    out = Build()
    kw = dict(kind=ENAMEL, rough=.05)
    # dark reflective glazing with cabin depth handled by glazing() and occupants()
    return out


@lru_cache(None)
def surfaces():
    """Hinged ailerons, elevators and rudder; each is built about its own hinge."""
    out = {}
    for k in (-1, 1):
        b = Build()
        _wing(b, [_st(k * x) for x in np.linspace(2.78, 5.30, 6)], FOIL, WHITE, lo=.768)
        out["ail", k] = b.mesh(), V(0, WY + 4 * .03 + .02, .28 - .52 * 1.35)
        b = Build()
        _wing(b, [(k * x, -4.72 - .08 * x, .52, 1.12 - .30 * x, 0) for x in np.linspace(.08, 1.68, 6)], _foil(16, 0, .4, .09), WHITE, lo=.61)
        out["ele", k] = b.mesh(), V(0, .52, -4.72 - .36 * .95)
    b = Build()
    _wing(b, [(.42, -4.62, 0, 1.10, 0), (1.05, -4.62, 0, 1.22, 0), (1.70, -5.02, 0, .92, 0)], _foil(16, 0, .4, .085), RED, vertical=True, lo=.63)
    out["rud"] = b.mesh(), V(0, 0, -5.1)
    return out


@lru_cache(None)
def cabin():
    """Window apertures: dark gasket frame, smoky interior and clear panes."""
    _, _, patch = glass()
    dark, pane = Build(), Build()
    P = [(1.22, .50, .30 * pi, .70 * pi)]  # windscreen: angle about the section, 0 = right side
    # section angle: 0 right sill mid-height, pi/2 roof
    for g, dst, c, kw in ((.011, dark, "11151b", dict(kind=GLOSS, rough=.06)), (.017, pane, "9fb4c0", dict(kind=GLASS, rough=.04))):
        patch(1.24, .60, .10 * pi, .90 * pi, c, dst, g, 12, **kw)
        for side in (0, 1):
            m = (lambda a0, a1: (a0, a1)) if side == 0 else (lambda a0, a1: (pi - a1, pi - a0))
            patch(.46, -.32, *m(.055 * pi, .235 * pi), c, dst, g, 8, **kw)
            patch(-.42, -1.05, *m(.06 * pi, .225 * pi), c, dst, g, 7, **kw)
        patch(-1.20, -1.95, .20 * pi, .80 * pi, c, dst, g, 8, **kw)
    return dark.mesh(), pane.mesh()


@lru_cache(None)
def propeller():
    s = Build()
    s.lathe([(0, .30), (.05, .285), (.10, .22), (.145, .10), (.155, 0), (.155, -.05), (0, -.05)], WHITE, 32, kind=ENAMEL, rough=.18, m=T(0, .24, 2.66, pi / 2))
    d = Build()
    n = 64
    a = np.arange(n) * 2 * pi / n
    ring = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
    for sgn in (1,):
        d.add(np.vstack([[0, 0, 0], ring]), np.tile(V(0, 0, sgn), (n + 1, 1)), [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)], "202020", kind=PROP)
    return s.mesh(), d.mesh()


def draw(s, m, aileron=0.0, elevator=0.0, rudder=0.0, look=0.0, pilot=True):
    s.draw(airframe(), m)
    dark, pane = cabin()
    s.draw(dark, m)
    for k, (mesh, h) in surfaces().items():
        a = {"ail": lambda: -k[1] * aileron, "ele": lambda: elevator, "rud": lambda: 0}[k[0] if isinstance(k, tuple) else "rud"]()
        r = T(*h) @ (T(0, 0, 0, 0, rudder) if k == "rud" else T(0, 0, 0, a)) @ T(*-h)
        s.draw(mesh, m @ r)
    sp, disc = propeller()
    s.draw(sp, m)
    s.draw(disc, m @ T(0, .24, 2.70) @ np.diag([.9525, .9525, 1, 1]), glass=True, shadow=False)


def coordinated(path, t, dt=1 / 60, extra_bank=0.0):
    """Attitude from an analytic path: tan(bank) = lateral acceleration / g."""
    h = .05
    p0, p, p1 = path(t - h), path(t), path(t + h)
    v = (p1 - p0) / (2 * h)
    a = (p1 - 2 * p + p0) / (h * h)
    f = unit(v)
    right = unit(np.cross(V(0, 1, 0), f))  # +X when flying +Z
    lat = a @ right
    bank = atan(lat / (9.80665 + a[1])) + extra_bank
    yaw, pitch = atan2(f[0], f[2]), np.arcsin(np.clip(f[1], -1, 1))
    aoa = .035
    return T(*p, 0, yaw) @ T(0, 0, 0, -(pitch + aoa)) @ T(0, 0, 0, 0, 0, -bank), bank, np.linalg.norm(v)
