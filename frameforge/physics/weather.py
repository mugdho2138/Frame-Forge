"""Rain, drips, splashes, snow and petals with real fall speeds. Deterministic in t, no simulation state."""
import numpy as np
from math import exp
from frameforge.core.engine import V, rgb

G = 9.80665


def terminal(mm):
    """Fall speed of a raindrop in m/s from its diameter in mm (Atlas et al. 1973 fit)."""
    if not 0.4 <= mm <= 6:
        raise ValueError("raindrops are 0.4 to 6 mm")
    return 9.65 - 10.3 * exp(-0.6 * mm)


def _h(*k):
    """Hash to 0..1, vectorised."""
    x = np.zeros(np.broadcast(*k).shape)
    for i, a in enumerate(k):
        x = x + np.asarray(a, float) * (12.9898 + 65.233 * i)
    return np.modf(np.abs(np.sin(x) * 43758.5453))[0]


def _rods(s, a, d, width, color, light):
    """Thin boxes from a along d, written straight into the instanced box stream."""
    if not len(a):
        return
    n = np.linalg.norm(d, axis=1)
    y = d / np.maximum(n, 1e-9)[:, None]
    x = np.cross(y, V(0, 0, 1) + 1e-3)
    x /= np.linalg.norm(x, axis=1)[:, None]
    z = np.cross(x, y)
    m = np.stack([x, y, z, a + d / 2], 2).reshape(len(a), 12)
    w = np.broadcast_to(np.asarray(width, float), len(a))
    s.data += list(np.hstack([m, np.stack([w, n, w], 1), np.tile(rgb(color) if isinstance(color, str) else color, (len(a), 1)), np.full((len(a), 1), light)]))


def sheltered(p, covers):
    """True for points under any cover (centre xyz of the crown, radius, drop from crown to rim)."""
    hit = np.zeros(len(p), bool)
    for c, r, drop in covers:
        d = np.hypot(p[:, 0] - c[0], p[:, 2] - c[2])
        hit |= (d < r) & (p[:, 1] < c[1] - drop * d / r)
    return hit


def rain(s, t, center, *, n=1500, half=(6, 5, 6), mm=2.0, wind=(0.6, 0, 0), shutter=1 / 60, covers=(), floor=0.0, color="aebccb", light=0.30, seed=1, clear=1.5):
    """Streaks around center. Length is speed x shutter, so a faster shutter shows shorter drops.

    covers: ((x, y, z), radius, rim drop) for umbrellas and roofs. Also draws ground and canopy splashes.
    """
    c, h = np.asarray(center, float), np.asarray(half, float)
    i = np.arange(n)
    size = np.clip(mm * (0.65 + 0.8 * _h(i, seed)), 0.5, 5)
    v = 9.65 - 10.3 * np.exp(-0.6 * size)
    span = 2 * h[1]
    f = _h(i, seed + 3) + v * t / span
    k = np.floor(f)
    u = f - k
    w = np.asarray(wind, float)
    x0 = np.floor(c[0]) + (2 * _h(i, k, seed + 5) - 1) * h[0]
    z0 = np.floor(c[2]) + (2 * _h(i, k, seed + 9) - 1) * h[2]
    vel = np.stack([np.full(n, w[0]), -v, np.full(n, w[2])], 1)
    top = floor + span
    p = np.stack([x0, np.full(n, top), z0], 1) + vel * (u * span / v)[:, None]
    eye = np.asarray(s.cam[0], float)
    ok = ~sheltered(p, covers) & (np.linalg.norm(p - eye, axis=1) > clear)
    _rods(s, p[ok] - vel[ok] * shutter, vel[ok] * shutter, 0.0007 + 0.00022 * size[ok], color, light)
    # Splashes: each drop throws three beads where it lands, on ground or canopy.
    q = np.stack([x0, np.full(n, top), z0], 1)
    land = q + vel * (span / v)[:, None]
    when = np.full(n, 1.0) * span / v
    for cc, r, drop in covers:
        d = np.hypot(land[:, 0] - cc[0], land[:, 2] - cc[2])
        m = d < r
        land[m, 1] = cc[1] - drop * d[m] / r + 0.004
        when[m] = (top - land[m, 1]) / v[m]
    # time since this cycle's landing, or since the previous cycle's landing on open ground
    age = u * span / v - when
    m = (age > 0) & (age < 0.16)
    _beads(s, land[m], age[m], i[m] + 31 * k[m], size[m], color, light)
    kp = k - 1
    lp = np.stack([np.floor(c[0]) + (2 * _h(i, kp, seed + 5) - 1) * h[0], np.full(n, floor + 0.0), np.floor(c[2]) + (2 * _h(i, kp, seed + 9) - 1) * h[2]], 1) + vel * (span / v)[:, None] * [1, 0, 1]
    age = u * span / v
    m = (age < 0.16) & ~sheltered(lp + [0, 0.01, 0], covers)
    _beads(s, lp[m], age[m], i[m] + 31 * kp[m], size[m], color, light)


def _beads(s, p, age, key, size, color, light):
    for j in range(3):
        a = _h(key, j + 1.0) * 6.283
        out, up = 0.35 + 0.5 * _h(key, j + 11.0), 0.7 + 0.8 * _h(key, j + 21.0)
        q = p + np.stack([np.cos(a) * out * age, up * age - 0.5 * G * age**2, np.sin(a) * out * age], 1)
        m = q[:, 1] > p[:, 1]
        r = 0.0016 + 0.0010 * size[m]
        _rods(s, q[m], np.stack([0 * r, r, 0 * r], 1), r, color, light)


def drips(s, t, tips, *, every=1.1, mm=4.2, floor=0.0, active=None, seed=2, color="c6d3df", light=0.38, shutter=1 / 60):
    """Water leaving an edge. tips(time) -> (n, 3) world points, so each drop keeps the place it left.

    A bead swells at the tip, lets go, then falls freely; it is never glued to a moving umbrella.
    """
    P = np.asarray(tips(t), float)
    i = np.arange(len(P))
    period = every * (0.65 + 0.9 * _h(i, seed))
    f = t / period + _h(i, seed + 4)
    k = np.floor(f)
    age = (f - k) * period
    keep = np.ones(len(P), bool) if active is None else np.isin(i, active)
    swell = np.clip(age / period, 0, 1) ** 1.5
    r = 0.0008 + 0.001 * mm * swell
    m = keep
    _rods(s, P[m] - np.stack([0 * r, r, 0 * r], 1)[m], np.stack([0 * r, r, 0 * r], 1)[m], r[m] * 0.85, color, light)
    past = {}
    for j in np.flatnonzero(keep):
        for back in (0, 1):
            t0 = t - age[j] - back * period[j]
            a = t - t0
            if t0 < 0 or a > 1.2:
                continue
            key = round(t0 * 240) / 240
            if key not in past:
                past[key] = np.asarray(tips(key), float)
            y = past[key][j] - V(0, 0.5 * G * a * a, 0)
            if y[1] < floor:
                hit = np.sqrt(2 * (past[key][j][1] - floor) / G)
                if a - hit < 0.16:
                    _beads(s, np.array([[y[0], floor, y[2]]]), np.array([a - hit]), np.array([j + 7.0 * back]), np.array([mm]), color, light)
                continue
            L = max(0.001 * mm, G * a * shutter)
            _rods(s, y[None], V(0, L, 0)[None], 0.0009 * mm, color, light)


def flakes(s, t, center, *, n=500, half=(6, 4, 6), speed=1.0, flutter=0.25, size=0.016, wind=(0.3, 0, 0.1), color=("f3f6fb",), light=0.25, flat=False, floor=0.0, seed=5, covers=(), clear=1.6):
    """Snow (about 1 m/s) or petals (flat=True; about 0.8 m/s, estimated from petal mass and area)."""
    c, h = np.asarray(center, float), np.asarray(half, float)
    i = np.arange(n)
    v = speed * (0.75 + 0.5 * _h(i, seed))
    span = 2 * h[1]
    f = _h(i, seed + 3) + v * t / span
    k = np.floor(f)
    y = floor + span * (1 - (f - k))
    ph = 6.283 * _h(i, seed + 7)
    w = 1.6 + 2.2 * _h(i, seed + 8)
    dt = (span - (y - floor)) / v
    x = np.floor(c[0]) + (2 * _h(i, k, seed + 5) - 1) * h[0] + wind[0] * dt + flutter * np.sin(w * t + ph)
    z = np.floor(c[2]) + (2 * _h(i, k, seed + 9) - 1) * h[2] + wind[2] * dt + flutter * np.cos(w * 0.8 * t + ph * 2)
    p = np.stack([x, y, z], 1)
    ok = ~sheltered(p, covers) & (np.linalg.norm(p - np.asarray(s.cam[0]), axis=1) > clear)
    a, e = w * t + ph, 0.9 * np.sin(w * 1.3 * t + ph)
    up = np.stack([np.sin(e) * np.cos(a), np.cos(e), np.sin(e) * np.sin(a)], 1)
    side = np.cross(up, V(0.3, 0.1, 1.0)); side /= np.linalg.norm(side, axis=1)[:, None]
    m = np.stack([side, up, np.cross(side, up), p], 2).reshape(n, 12)
    sz = size * (0.7 + 0.6 * _h(i, seed + 11))
    dim = np.stack([sz, sz * (0.08 if flat else 0.9), sz * (0.8 if flat else 1)], 1)
    col = np.array([rgb(q) for q in color])[(i * 7) % len(color)]
    s.data += list(np.hstack([m, dim, col, np.full((n, 1), light)])[ok])
