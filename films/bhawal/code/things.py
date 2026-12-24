"""Real things of the Bhawal film: bier, pyre, cloth, torch, fire, elephant, the palace at Joydebpur."""
import sys
from pathlib import Path
H = Path(__file__).resolve().parent
sys.path[:0] = [str(H), str(H.parents[2]), str(H.parents[1] / "six_thousand_trees" / "code")]
from math import pi, sin, cos
import numpy as np
from stickman.geom import Shape, Solid, mat, lin, norm
import country as land

R = np.random.default_rng
ss = land.ss


def fbm(x, z, f=1.0, seed=1):
    return land._n(np.asarray(x, float), np.asarray(z, float), f, seed)


# ---- fire ---------------------------------------------------------------------------------------------------------
def fire(p, t, k=1.0, seed=0, n=46):
    """Soft tongues of flame as puffs. Returns puffs; k is the height in metres."""
    g, out = R(seed), []
    p = np.asarray(p, float)
    out.append((tuple(p + (0, 0.42 * k, 0)), 1.35 * k, (1.0, 0.45, 0.12), 0.16))
    out.append((tuple(p + (0, 0.38 * k, 0)), 0.72 * k, (1.0, 0.50, 0.14), 0.26))
    for i in range(n):
        q, s = g.random(), g.uniform(0, 2 * pi)
        u = (q + t * (0.9 + 0.5 * g.random())) % 1.0
        side = (1 - u) ** 0.8 * 0.20 * k * sin(s) + 0.05 * k * sin(t * 7 + s + u * 5) * u
        dep = (1 - u) ** 0.8 * 0.14 * k * cos(s)
        r = k * (0.20 * (1 - u) ** 0.75 + 0.030)
        c = (1.0, 0.93 - 0.42 * u, 0.55 - 0.45 * u) if i % 3 else (1.0, 0.60 - 0.22 * u, 0.14)
        out.append((tuple(p + (side, 0.02 * k + u * 0.95 * k, dep)), r, c, 0.62 * (1 - u * 0.65)))
    for i in range(7):
        s = g.uniform(0, 2 * pi)
        out.append((tuple(p + (0.05 * k * sin(s), k * (0.10 + 0.05 * i), 0.05 * k * cos(s))), k * (0.15 - 0.014 * i), (1.0, 0.98, 0.80), 0.70))
    for i in range(6):  # sparks
        u = (g.random() + t * 0.7) % 1
        out.append((tuple(p + (0.35 * k * sin(i * 2.1 + u * 3), k * (0.7 + 1.1 * u), 0.2 * k * cos(i * 1.7))), 0.012 * k + 0.004, (1.0, 0.75, 0.3), 1.0 - u))
    return out


def torch():
    """A bamboo stick with an iron cup and an oil rag; the origin is the hand, the flame starts at y 0.46."""
    s = Shape()
    s.tube([(0, -0.30, 0), (0.004, 0.05, 0), (0, 0.36, 0)], (0.019, 0.021, 0.024), "8d6237", "wood", n=9)
    for y in (-0.20, -0.02, 0.18):
        s.tube([(0, y, 0), (0, y + 0.012, 0)], 0.026, "6b4826", "wood", n=9)
    s.lathe([(0.026, 0.30), (0.050, 0.36), (0.060, 0.44), (0.054, 0.44)], "3a3330", "rock", n=14)
    for i in range(6):
        a = np.linspace(0, 2 * pi, 15)
        s.tube(np.c_[np.cos(a) * (0.048 - 0.002 * i), 0.395 + 0.016 * i + 0.006 * np.sin(a * 2 + i), np.sin(a) * (0.048 - 0.002 * i)], 0.011, ("4a3424", "2c211b")[i % 2], "cloth", n=5)
    return s.done()


# ---- the bier and the pyre ----------------------------------------------------------------------------------------
def log(s, a, b, r, seed):
    g = R(seed); a, b = np.asarray(a, float), np.asarray(b, float); d = b - a
    pts = [a + d * u + g.normal(0, 0.010, 3) for u in np.linspace(0, 1, 6)]
    s.tube(pts, [r * g.uniform(0.92, 1.08) for _ in pts], ("5d4433", "6e523c", "4d392c")[seed % 3], "bark", n=11)
    for e, q in ((a, -1), (b, 1)):  # cut faces with rings
        n = norm(d) * q; x = norm(np.cross(n, (0, 1, 0.01))); y = np.cross(n, x); w = np.linspace(0, 2 * pi, 13)
        for k, c in ((1.0, "7b5a3c"), (0.86, "c79a68"), (0.52, "b0814f"), (0.22, "8d6238")):
            P = [e + n * (0.004 + 0.002 * (1 - k))] + [e + n * (0.004 + 0.002 * (1 - k)) + r * k * (cos(i) * x + sin(i) * y) for i in w[:-1]]
            s.add(P, [n] * 13, np.zeros((13, 2)), [(0, i, i % 12 + 1) for i in range(1, 13)], c, "wood")


PYRE = 0.92  # height of the top of the stack


def pyre(s):
    """Logs stacked crosswise between four posts."""
    k = 0
    for j in range(5):
        y = 0.12 + j * 0.175
        if j % 2 == 0:
            for i in range(5):
                log(s, (-1.10 + 0.05 * sin(k), y, -0.42 + 0.21 * i), (1.10 + 0.05 * cos(k * 2), y, -0.42 + 0.21 * i + 0.02 * sin(k)), 0.088, k); k += 1
        else:
            for i in range(8):
                log(s, (-0.95 + 0.27 * i, y, -0.58), (-0.95 + 0.27 * i + 0.03 * sin(k), y, 0.58), 0.083, k); k += 1
    for x in (-1.0, 1.0):
        for z in (-0.62, 0.62):
            s.tube([(x, -0.1, z), (x * 1.01, 1.22, z * 1.02)], (0.045, 0.036), "5a4231", "bark", n=8)
    g = R(5)
    for i in range(26):  # kindling
        a = np.array((g.uniform(-1.0, 1.0), g.uniform(0.10, 0.62), 0.55)); s.tube([a, a + (g.normal(0, 0.12), g.normal(0, 0.05), g.uniform(0.10, 0.26))], 0.009, "80603f", "wood", n=5)


def bier(s, y):
    """Two bamboo poles, split-bamboo rungs, jute lashings and the marigold garland that is left behind."""
    for z in (-0.33, 0.33):
        s.tube([(x, y + 0.045 + 0.008 * sin(x * 5), z) for x in np.linspace(-1.45, 1.45, 14)], 0.036, "c7a45c", "wood", n=10)
        for x in np.linspace(-1.35, 1.35, 9):
            s.tube([(x, y + 0.045, z), (x + 0.016, y + 0.045, z)], 0.042, "8f6d35", "wood", n=10)
    for x in np.linspace(-1.02, 1.02, 13):
        s.tube([(x, y + 0.078, -0.42), (x + 0.012 * sin(x * 9), y + 0.084, 0), (x, y + 0.078, 0.42)], 0.018, "d8b870", "wood", n=7)
        for z in (-0.33, 0.33):
            s.tube([(x - 0.024, y + 0.035, z - 0.040), (x, y + 0.107, z), (x + 0.024, y + 0.035, z + 0.040)], 0.008, "7a5a36", "cloth", n=5)
    g = R(3)
    for i in range(40):  # what is left on it: a garland of marigolds
        a = i * 2 * pi / 40; s.ball((0.52 + 0.25 * cos(a) + 0.02 * sin(a * 3), y + 0.100 + 0.006 * g.random(), 0.02 + 0.20 * sin(a) + 0.03 * cos(a * 2)), 0.024 + 0.006 * g.random(), ("f08a12", "f2a51c", "d9540f")[i % 3], n=8)


def cloth(lift, hand, y, c="a9a49b", seed=0):
    """The white sheet over the bier. lift 0 lies flat, 1 hangs from the hand; nothing is under it."""
    n, m = 90, 56
    u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, m), indexing="ij")
    X, Z = u * 1.10, v * 0.62
    over = np.maximum(0, np.abs(Z) - 0.41); W = np.abs(np.sin(X * 9.0 + 2.2 * np.sin(Z * 6 + X * 2)))
    Zf = np.sign(Z) * (np.minimum(np.abs(Z), 0.41) + over * (0.25 + 0.35 * np.sin(X * 26 + np.sign(Z)) * 0.5))
    Y = y + 0.142 + 0.030 * W ** 3 + 0.020 * np.abs(np.sin(Z * 15 + 3 * np.sin(X * 3.1))) ** 2 - over * 0.98 + 0.03 * np.sin(X * 26) * over * 3
    A = np.dstack([X, Y, Zf])
    if lift > 0:  # it slides off towards the hand and hangs from it in long folds
        h = np.asarray(hand, float); q = (1 - u) / 2  # 0 at the hand, 1 at the far end
        L = 1.60 * q * (1 - 0.20 * np.abs(v) ** 1.5 - 0.10 * v + 0.05 * np.sin(v * 9)); w = 0.035 + 0.24 * q ** 0.8 + 0.05 * np.sin(q * 5)
        fold = (0.050 * np.sin(v * 7.5 + 1.8 * np.sin(q * 3.1) + 0.6) + 0.018 * np.sin(v * 17 + q * 4)) * q ** 0.6
        B = np.dstack([h[0] + v * w + 0.05 * np.sin(q * 3.4) + 0.02 * np.sin(q * 11 + v * 3), h[1] + 0.035 - L, h[2] - 0.035 + fold])
        B[..., 1] = np.maximum(B[..., 1], 0.05)
        k = lift * lift * (3 - 2 * lift); A = A * (1 - k) + B * k; A[..., 1] += 0.35 * 4 * k * (1 - k) * (1 - q)
    s = Shape(); s.grid(A, c, "cloth", tile=1e6, flip=True)
    return s.done()


# ---- the elephant -------------------------------------------------------------------------------------------------
def _sm(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def _ell(p, c, r):
    q = (p - np.asarray(c, float)) / np.asarray(r, float); l = np.linalg.norm(q, axis=-1)
    return (l - 1) * l / np.maximum(np.linalg.norm(q / np.asarray(r, float), axis=-1), 1e-6)


def _cap(p, a, b, ra, rb):
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a
    h = np.clip(((p - a) @ d) / (d @ d), 0, 1)
    return np.linalg.norm(p - a - h[..., None] * d, axis=-1) - (ra + (rb - ra) * h)


TRUNK = [((0, 2.16, 1.84), 0.29), ((0, 1.78, 2.10), 0.225), ((0, 1.32, 2.20), 0.175), ((0, 0.86, 2.18), 0.140), ((0, 0.50, 2.24), 0.115), ((0.03, 0.33, 2.44), 0.092), ((0.05, 0.42, 2.60), 0.070)]


def beast(p):
    d = _ell(p, (0, 1.78, -0.35), (0.80, 0.80, 1.42))
    for c, r, k in (((0, 2.02, -0.25), (0.58, 0.68, 1.05), 0.2), ((0, 1.70, -1.25), (0.70, 0.78, 0.66), 0.2), ((0, 1.62, 0.72), (0.66, 0.76, 0.60), 0.2)):
        d = _sm(d, _ell(p, c, r), k)
    d = _sm(d, _cap(p, (0, 1.95, 0.85), (0, 2.18, 1.35), 0.54, 0.44), 0.18)
    h = _ell(p, (0, 2.20, 1.55), (0.47, 0.52, 0.45))
    for x in (-1, 1):
        h = _sm(h, _ell(p, (x * 0.17, 2.58, 1.45), (0.24, 0.24, 0.27)), 0.10)
        h = _sm(h, _ell(p, (x * 0.25, 2.00, 1.72), (0.22, 0.27, 0.26)), 0.10)
        h = _sm(h, _ell(p, (x * 0.27, 2.30, 1.78), (0.16, 0.11, 0.13)), 0.07)
    h = _sm(h, _ell(p, (0, 1.70, 1.66), (0.17, 0.22, 0.24)), 0.09)
    d = _sm(d, h, 0.10)
    t = None
    for (a, ra), (b, rb) in zip(TRUNK, TRUNK[1:]):
        q = _cap(p, a, b, ra, rb); t = q if t is None else np.minimum(t, _sm(t, q, 0.05))
    d = _sm(d, t, 0.09)
    for x, z, s_, hip in ((-0.43, 0.70, 0.20, 1.55), (0.43, 0.70, -0.16, 1.55), (-0.43, -1.22, -0.18, 1.60), (0.43, -1.22, 0.20, 1.60)):
        r = 0.31 if z > 0 else 0.36
        l = _cap(p, (x, hip, z), (x, 0.75, z + s_ * 0.45), r, 0.225); l = _sm(l, _cap(p, (x, 0.75, z + s_ * 0.45), (x, 0.16, z + s_), 0.225, 0.215), 0.08); l = _sm(l, _cap(p, (x, 0.13, z + s_ + 0.02), (x, 0.11, z + s_ + 0.03), 0.245, 0.245), 0.05)
        d = _sm(d, l, 0.12)
    return np.maximum(d, 0.0 - p[..., 1])


def elephant():
    from skimage.measure import marching_cubes
    st = 0.036; x, y, z = (np.arange(a, b, st) for a, b in ((-1.15, 1.16), (-0.06, 3.0), (-2.15, 2.85)))
    G = np.stack(np.meshgrid(x, y, z, indexing="ij"), -1)
    v, f, _, _ = marching_cubes(beast(G), 0.0); v = v * st + (x[0], y[0], z[0])
    e = 0.02; I = np.eye(3) * e
    n = np.stack([beast(v + I[i]) - beast(v - I[i]) for i in range(3)], 1); n /= np.linalg.norm(n, axis=1)[:, None]
    # skin: grey, creased, with the pink freckles of an Asian elephant on trunk and brow
    w = 0.5 + 0.5 * fbm(v[:, 0] * 3 + v[:, 1] * 2.2, v[:, 2] * 3 - v[:, 1], 1.5, 4); fine = fbm(v[:, 1] * 30 + v[:, 0] * 9, v[:, 2] * 12 + v[:, 0] * 17, 1.0, 8)
    c = lin("615e59")[None] * (0.72 + 0.42 * w)[:, None] * (1 + 0.16 * fine)[:, None]
    tr = (v[:, 2] > 1.92) & (v[:, 1] < 2.1)
    ring = np.sin(v[:, 1] * 62 + 0.8 * np.sin(v[:, 0] * 20)); c[tr] *= (1 - 0.17 * np.clip(ring, 0, 1) ** 2)[tr][:, None]
    leg = (v[:, 1] < 1.0) & (v[:, 2] < 1.6); c[leg] *= (1 - 0.13 * np.clip(np.sin(v[:, 1] * 34 + 2 * np.sin(v[:, 2] * 9 + v[:, 0] * 7)), 0, 1))[leg][:, None]
    pk = ss(0.15, 0.55, fbm(v[:, 0] * 14, v[:, 1] * 14 + v[:, 2] * 5, 1.0, 12)) * ss(1.75, 1.95, v[:, 2]) * ss(0.4, 0.9, v[:, 1]); c = c * (1 - 0.40 * pk[:, None]) + lin("b98d80") * 0.40 * pk[:, None]
    c *= (0.70 + 0.30 * ss(0, 0.5, v[:, 1]))[:, None]
    s = Shape(); s.add(v, n, np.c_[v[:, 2] + v[:, 0], v[:, 1]] / 0.8, f, c, "plaster")
    for x_ in (-1, 1):  # ears: thin, folded over at the top, pale and freckled at the rim
        a = np.linspace(0, 1, 15); b = np.linspace(-1, 1, 19); A, B = np.meshgrid(a, b, indexing="ij")
        W = 0.62 * (1 - 0.30 * np.maximum(B, 0) ** 2 - 0.55 * np.maximum(-B, 0) ** 2.2)
        q = np.dstack([x_ * (0.40 + A * W * 0.80), 2.18 + B * (0.42 + 0.14 * A) - 0.20 * A * A - 0.10 * A * (B < 0) * (-B), 1.36 - A * W * 0.42 + 0.05 * np.sin(A * 5 + B * 4) + 0.10 * A * A * np.maximum(B, 0)])
        k = len(s.v); s.grid(q, "6d6663", "cloth", tile=1e6); g = A.ravel()[:, None]; fr = ss(0.0, 0.5, fbm(q[..., 0] * 16, q[..., 1] * 16, 1.0, 9)).ravel()[:, None]
        s.v[k][:, 8:11] = lin("665f5d") * (1 - g ** 3 * 0.65) + lin("d3a594") * g ** 3 * 0.65 * (0.55 + 0.45 * fr)
        s.ball((x_ * 0.415, 2.235, 1.855), (0.030, 0.042, 0.042), "1b120d", n=12, gloss=0.9); s.ball((x_ * 0.440, 2.250, 1.872), 0.008, "ffffff", n=6, glow=0.5)
        for dy, r in ((0.050, 0.016), (-0.048, 0.013)):
            s.tube([(x_ * 0.415, 2.235 + dy * 0.3, 1.795), (x_ * 0.440, 2.235 + dy, 1.855), (x_ * 0.395, 2.235 + dy * 0.3, 1.915)], r, "5b5452", "plaster", n=7)
        q = [(x_ * 0.19, 1.86, 1.92), (x_ * 0.225, 1.66, 2.16), (x_ * 0.25, 1.52, 2.42), (x_ * 0.235, 1.50, 2.66), (x_ * 0.215, 1.56, 2.82)]
        s.tube(q, (0.070, 0.064, 0.054, 0.040, 0.014), "f1e6cb", n=12, gloss=0.35)
        for y_, r in ((0.35, 0.062), (0.62, 0.052)):
            p = np.array(q[1]) * (1 - y_) + np.array(q[2]) * y_; d = norm(np.subtract(q[2], q[1])); s.tube([p - d * 0.02, p + d * 0.02], r + 0.012, "d9a52e", n=12, gloss=0.8)
    for x_, z_ in ((-0.43, 0.90), (0.43, 0.54), (-0.43, -1.40), (0.43, -1.02)):
        for a in np.linspace(-0.95, 0.95, 5):
            s.ball((x_ + 0.225 * sin(a), 0.065, z_ + 0.03 + 0.225 * cos(a)), (0.046, 0.050, 0.030), "cdbfa6", n=8)
    s.tube([(0, 2.0, -1.86), (0.02, 1.6, -2.02), (0.05, 1.1, -2.02), (0.03, 0.8, -1.98)], (0.07, 0.045, 0.03, 0.02), "5f5856", "plaster", n=7)
    # the cloth over the back, found on the body itself so that it fits
    def skin(z, a, lift):
        o = np.array((0, 1.55, z)); d = np.array((sin(a), cos(a), 0)); r = np.linspace(0.2, 1.7, 90); q = o + r[:, None] * d; i = np.argmax(beast(q) > 0); return o + d * (r[i] + lift)
    Z, A = np.linspace(-1.30, 0.62, 34), np.linspace(-1.92, 1.92, 57)
    P = np.array([[skin(z, a, 0.045 + 0.018 * (0.5 + 0.5 * sin(z * 17 + abs(a) * 3)) * max(0, abs(a) - 0.9)) for a in A] for z in Z])
    from scipy.ndimage import gaussian_filter
    P = np.dstack([gaussian_filter(P[..., i], 0.8, mode="nearest") for i in range(3)])
    zz, aa = np.meshgrid(np.linspace(-1, 1, 34), np.linspace(-1, 1, 57), indexing="ij"); ed = np.maximum(np.abs(zz), np.abs(aa))
    col = np.repeat(lin("86131f")[None], ed.size, 0); E_ = ed.ravel(); gold, dark = lin("cf9a28"), lin("4f0b17")
    col[(E_ > 0.80)] = dark; col[(E_ > 0.84) & (E_ < 0.90)] = gold; col[E_ > 0.955] = gold
    mo = ((np.sin(zz * 15.7) * np.sin(aa * 25)) > 0.72).ravel() & (E_ < 0.76); col[mo] = gold
    k = len(s.v); s.grid(P, "a81c2b", "cloth", tile=0.6, flip=False); s.v[k][:, 8:11] = col
    for e_ in (0, -1):
        for i in range(0, 34):  # fringe
            q = P[i, e_]; s.tube([q, q + (0, -0.10, 0)], 0.010, "e2ab2c", "cloth", n=5); s.ball(q + (0, -0.115, 0), 0.017, "e2ab2c", n=6)
    # the pad he sits on
    top = skin(-0.25, 0.0, 0.0)[1]; Y0 = top + 0.02
    for w, h, y_, c_ in ((0.62, 0.10, 0.06, "5c0d1a"), (0.54, 0.10, 0.155, "b57d22"), (0.47, 0.09, 0.245, "74121f")):
        t = np.linspace(0, 2 * pi, 33); sq = lambda a_: np.sign(a_) * np.abs(a_) ** 0.45
        ring = lambda k_, y__: np.c_[sq(np.cos(t[:-1])) * w * k_, np.full(32, Y0 + y__), sq(np.sin(t[:-1])) * w * 1.05 * k_ - 0.25]
        s.grid([ring(0.86, y_ - h / 2), ring(0.99, y_ - h * 0.3), ring(1.0, y_), ring(0.97, y_ + h * 0.3), ring(0.80, y_ + h / 2), ring(0.02, y_ + h * 0.52)], c_, "cloth", closed=True, flip=False, tile=0.5)
    # brow: a red cloth with gold and white painted flowers
    for i, x_ in enumerate(np.linspace(-0.26, 0.26, 7)):
        for j in range(4):
            if abs(x_) < 0.29 - 0.075 * j:
                o = np.array((x_, 2.66 - 0.115 * j - 0.25 * x_ * x_, 2.6)); r = np.linspace(0, 1.6, 200); q = o - r[:, None] * np.array((0, 0, 1)); h_ = np.argmax(beast(q) < 0); q = q[h_]
                s.ball(q + (0, 0, 0.004), (0.026, 0.026, 0.010), ("f3ead2", "d43a2a", "f0b52c")[(i + j) % 3], n=8)
    b = s.done(); b.seat = Y0 + 0.29
    return b, Y0 + 0.29


# ---- the palace ---------------------------------------------------------------------------------------------------
def column(s, x, z, y0, h, r=0.30, c="efe4cb"):
    s.box((x, y0 + 0.10, z), (r * 3.0, 0.20, r * 3.0), c, "plaster")
    a = np.linspace(0, 2 * pi, 33)[:-1]; fl = 1 - 0.045 * (np.cos(a * 16) > 0)
    rows = [(1.22, 0.20), (1.22, 0.30), (1.0, 0.36), (0.98, h * 0.5), (0.86, h - 0.62), (0.98, h - 0.60), (0.98, h - 0.54), (0.90, h - 0.52), (1.15, h - 0.30), (1.42, h - 0.16)]
    s.grid([np.c_[np.cos(a) * r * k * (fl if 0.35 < y < h - 0.61 else 1), np.full(32, y0 + y), np.sin(a) * r * k * (fl if 0.35 < y < h - 0.61 else 1)] + (x, 0, z) for k, y in rows], c, "plaster", closed=True)
    for q in range(8):  # leaves of the capital
        t = q * pi / 4; s.ball((x + cos(t) * r * 1.12, y0 + h - 0.34, z + sin(t) * r * 1.12), (0.08, 0.15, 0.08), c, n=8)
    s.box((x, y0 + h - 0.08, z), (r * 3.1, 0.16, r * 3.1), c, "plaster")


def arch(s, x, z, y0, w, h, top, c="efe4cb", d=0.42):
    """Wall above a round arch of width w; springs at h, wall ends at top."""
    n = 14; a = np.linspace(pi, 0, n + 1); X, Y = x + np.cos(a) * w / 2, y0 + h + np.sin(a) * w / 2
    F = np.stack([np.c_[X, Y, np.full(n + 1, z + d / 2)], np.c_[X, np.full(n + 1, y0 + top), np.full(n + 1, z + d / 2)]])
    s.grid(F, c, "plaster", flip=True); i = len(s.v) - 1; s.v[i][:, 3:6] = s.m[:3, :3] @ (0, 0, 1)
    U = np.stack([np.c_[X, Y, np.full(n + 1, z - d / 2)], np.c_[X, Y, np.full(n + 1, z + d / 2)]]); s.grid(U, c, "plaster", flip=False)
    q = np.c_[x + np.cos(a) * (w / 2 + 0.10), y0 + h + np.sin(a) * (w / 2 + 0.10), np.full(n + 1, z + d / 2 + 0.03)]; s.tube(q, 0.07, "fbf3de", "plaster", n=6)
    s.box((x, y0 + h + w / 2 + 0.16, z + d / 2 + 0.06), (0.24, 0.42, 0.14), "fbf3de", "plaster")


def palace(s, z=-46.0):
    """Joydebpur: two storeys of verandas, a pillared porch with a pediment, green shutters, lamps lit at dusk."""
    W, wall, trim, H1 = 3.7, "ece6d6", "f8f3e6", 5.2
    n = 10
    s.box((0, 0.45, z - 6), (2 * n * W + 6, 0.9, 16.5), "cbbd9c", "plaster", step=4)
    for j in range(4):
        s.box((0, 0.11 + 0.2 * j, z + 4.6 - 0.42 * j), (15 - 0.3 * j, 0.22, 0.5 + 0.02 * j), "d8cbab", "concrete", step=3)
    for fl in (0, 1):
        y = 0.9 + fl * H1
        s.quad((-n * W, y, z - 3.2), (2 * n * W, 0, 0), (0, H1, 0), "d9c79f", "plaster", step=1.8)
        for i in range(-n, n + 1):
            if fl == 1 or abs(i) > 2 or True:
                column(s, i * W, z, y, 3.5, 0.27, trim)
        for i in range(-n, n):
            x = (i + 0.5) * W
            arch(s, x, z, y, W - 0.62, 3.5 - 0.35, H1 - 0.55, wall)
            for q in (-1, 1): s.box((x + q * (W / 2 - 0.155), y + 4.05, z), (0.31, 1.2, 0.42), wall, "plaster")
            # door with louvred shutters
            lit = (i * 7 + fl * 3) % 5 < 3
            s.box((x, y + 1.55, z - 3.15), (1.75, 3.1, 0.10), trim, "plaster")
            s.quad((x - 0.62, y + 0.1, z - 3.08), (1.24, 0, 0), (0, 2.75, 0), "ffb14a" if lit else "2a2320", "plain", glow=1.6 if lit else 0)
            for q in (-1, 1):
                s.at(mat((x + q * 0.66, y + 1.48, z - 3.02), q * -0.9 if lit else q * -0.25))
                s.box((q * 0.30, 0, 0), (0.60, 2.75, 0.06), "2f6b52", "shutter"); s.at()
            if (i * 5 + fl) % 4 < 2:  # bamboo blinds between the pillars, as they still hang there
                s.box((x, y + 3.05, z - 0.16), (W - 0.75, 1.15 - 0.35 * (i % 2), 0.05), "cfa64e", "shutter")
            if fl == 1:
                s.box((x, y + 0.98, z + 0.05), (W - 0.5, 0.12, 0.26), trim, "plaster"); s.box((x, y + 0.10, z + 0.05), (W - 0.5, 0.18, 0.26), trim, "plaster")
                for b in np.linspace(-W / 2 + 0.5, W / 2 - 0.5, 8):
                    s.lathe([(0.05, 0), (0.085, 0.18), (0.045, 0.42), (0.075, 0.62), (0.05, 0.75)], trim, "plaster", n=8, p=(x + b, y + 0.18, z + 0.05))
        s.box((0, y + H1 - 0.28, z + 0.12), (2 * n * W + 0.9, 0.34, 0.9), trim, "plaster", step=4); s.box((0, y + H1 - 0.06, z + 0.22), (2 * n * W + 1.3, 0.14, 1.2), trim, "plaster", step=4)
        s.quad((-n * W, y + H1 - 0.5, z - 3.2), (2 * n * W, 0, 0), (0, 0, 3.4), "b7a681", "plaster", step=3)
        for i in range(-2 * n, 2 * n): s.box(((i + 0.5) * W / 2, y + H1 - 0.55, z + 0.42), (0.20, 0.26, 0.34), trim, "plaster")
    y = 0.9 + 2 * H1
    for i in range(-n, n):  # parapet
        x = (i + 0.5) * W
        s.box((x, y + 0.75, z + 0.1), (W - 0.6, 0.14, 0.3), trim, "plaster"); s.box((i * W, y + 0.55, z + 0.1), (0.55, 1.1, 0.5), trim, "plaster"); s.lathe([(0.10, 0), (0.24, 0.14), (0.20, 0.38), (0.30, 0.46), (0.05, 0.74), (0.01, 0.95)], trim, "plaster", n=12, p=(i * W, y + 1.1, z + 0.1))
        for b in np.linspace(-W / 2 + 0.5, W / 2 - 0.5, 7): s.box((x + b, y + 0.35, z + 0.1), (0.13, 0.7, 0.16), trim, "plaster")
    # the porch
    zp = z + 4.2
    for x in (-6.0, -4.9, -1.9, 1.9, 4.9, 6.0): column(s, x, zp, 0.9, 9.3, 0.46, trim)
    s.box((0, 0.9 + 9.85, zp - 1.9), (14.0, 1.1, 5.0), wall, "plaster", step=2); s.box((0, 0.9 + 10.50, zp - 1.8), (14.9, 0.24, 5.8), trim, "plaster", step=3); s.box((0, 0.9 + 9.4, zp - 1.8), (14.4, 0.2, 5.3), trim, "plaster", step=3)
    s.add([(-7.4, 11.52, zp + 0.55), (7.4, 11.52, zp + 0.55), (0, 14.6, zp + 0.55)], [(0, 0, 1)] * 3, [(0, 0), (6, 0), (3, 2)], [(0, 1, 2)], wall, "plaster")
    for q in (-1, 1):
        s.tube([(q * 7.6, 11.5, zp + 0.7), (0, 14.75, zp + 0.7)], 0.21, trim, "plaster", n=6)
        s.add([(q * 7.6, 11.5, zp + 0.7), (0, 14.75, zp + 0.7), (0, 14.75, zp - 4.4), (q * 7.6, 11.5, zp - 4.4)], [(q * 0.4, 0.9, 0)] * 4, np.zeros((4, 2)), [(0, 1, 2), (0, 2, 3)], "a8543a", "tile")
    s.tube([(-7.6, 11.5, zp + 0.7), (7.6, 11.5, zp + 0.7)], 0.17, trim, "plaster", n=6)
    a = np.linspace(0, 2 * pi, 25); s.tube(np.c_[np.cos(a) * 0.85, 12.75 + np.sin(a) * 0.85, np.full(25, zp + 0.62)], 0.11, trim, "plaster", n=6)
    for i in range(16): t = i * pi / 8; s.tube([(cos(t) * 0.25, 12.75 + sin(t) * 0.25, zp + 0.6), (cos(t) * 0.62, 12.75 + sin(t) * 0.62, zp + 0.6)], 0.045, "d9a944", n=5)


def coconut(seed):
    g = R(seed); s = Shape(); b = np.array((g.normal(0, 0.8), 0, g.normal(0, 0.8))); h = g.uniform(8, 11)
    q = [b * (u ** 1.8) + (0, h * u, 0) for u in np.linspace(0, 1, 9)]; s.tube(q, np.linspace(0.20, 0.12, 9), "8a7a62", "bark", n=9); top = q[-1]
    for i in range(17):
        a = i * 2.399; e = 0.75 - 1.25 * (i / 17); d = np.array((cos(a), 0, sin(a))); L = g.uniform(2.6, 3.4); w = np.array((-d[2], 0, d[0])); P = []
        for u in np.linspace(0, 1, 9): P.append(top + d * L * u * (1 - 0.18 * u) + (0, e * L * u - 1.55 * u * u * L * 0.55, 0))
        s.tube(P, np.linspace(0.035, 0.008, 9), "7d8a3e", n=4)
        for j in range(1, 9):
            for k in range(3):
                u = (j + k / 3 - 0.3) / 8.6; f = np.array([np.interp(u, np.linspace(0, 1, 9), np.array(P)[:, m]) for m in range(3)]); l = 0.85 * sin(pi * min(1, u * 0.86 + 0.14)) ** 0.6
                for t_ in (-1, 1):
                    tip = f + w * t_ * l * 0.8 + d * l * 0.42 + (0, -l * 0.42, 0); s.add([f + d * 0.045, f - d * 0.045, tip], [(0, 1, 0)] * 3, [(0, 0), (1, 0), (0.5, 1)], [(0, 1, 2)], ("4f7f34", "5f9440", "3f6b2c")[(i + j) % 3], "cloth")
    for i in range(6): a = i * 1.05; s.ball(top + (cos(a) * 0.24, -0.25, sin(a) * 0.24), 0.15, "7f9a3c", n=8)
    return s
