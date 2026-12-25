"""The other places of the film: the hill railway, the sick room, the second burning ground, the river front at Dhaka, the courts, the temple."""
import things as T
from things import np, pi, sin, cos, Shape, Solid, mat, lin, norm, ss, land, fbm

R = np.random.default_rng


def put(s, shape, p, yaw=0.0, k=1.0, tint=(1, 1, 1)):
    land.tile(s, shape, np.array([p], float), np.array([[k]], float), np.array([float(yaw)]), np.array([tint], float))


# ---- a covered body on its bier -----------------------------------------------------------------------------------
def body(c="d9d4c8", rope="8a6a3c", flowers=True, seed=0, neck=False):
    """Someone lying under a cloth: head to -x. neck=True is a blanket that leaves the head free."""
    n, m = 96, 45
    X = np.array([-0.98, -0.90, -0.78, -0.66, -0.58, -0.42, -0.20, 0.05, 0.35, 0.62, 0.78, 0.88, 0.95])
    Wd = np.array([0.03, 0.12, 0.155, 0.14, 0.17, 0.285, 0.265, 0.235, 0.19, 0.15, 0.14, 0.12, 0.03]); Ht = np.array([0.02, 0.17, 0.235, 0.19, 0.165, 0.235, 0.225, 0.19, 0.155, 0.135, 0.20, 0.27, 0.03])
    from scipy.interpolate import PchipInterpolator as I
    u = np.linspace(-0.60 if neck else -0.98, 0.95, n); v = np.linspace(-1, 1, m); U, V = np.meshgrid(u, v, indexing="ij"); W, H_ = I(X, Wd)(U), I(X, Ht)(U)
    Z = V * (W + 0.055) * 1.12; Y = H_ * np.maximum(0, 1 - np.abs(V) ** 2.6) ** 0.8
    Y = Y + 0.010 * np.sin(U * 34 + 5 * np.sin(V * 3)) * (0.3 + np.abs(V)) + 0.008 * np.sin(U * 13 - V * 9) + 0.006
    s = Shape(); s.grid(np.dstack([U, np.maximum(Y, 0.004), Z]), c, "cloth", tile=1e6, flip=True)
    if rope:
        for x in (-0.60, -0.12, 0.36, 0.74):
            i = int(np.argmin(np.abs(u - x))); s.tube(np.c_[np.full(m, u[i]), np.maximum(Y[i], 0.004) + 0.010, Z[i]], 0.013, rope, "cloth", n=6)
    if flowers:
        g = R(seed)
        for k_, off in ((0, -0.30), (1, 0.12)):
            for i in range(34):
                a = i * 2 * pi / 34; x, z = off + 0.20 * cos(a), 0.155 * sin(a); q = int(np.argmin(np.abs(u - x))); w = float(I(X, Wd)(x)) + 0.055; h = float(I(X, Ht)(x)) * max(0, 1 - abs(z / w / 1.12) ** 2.6) ** 0.8
                s.ball((x, h + 0.022, z), 0.026 + 0.004 * g.random(), ("f08a12", "f2a51c", "d9540f")[(i + k_) % 3], n=8)
    return s.done()


def empty_bier():
    s = Shape(); T.bier(s, 0.0); return s.done()


# ---- Darjeeling: low bungalows scattered over the slope, as in the photographs of Bourne --------------------------
def bungalow(seed, lit=False):
    g = R(seed); s = Shape(); w, l, h = g.uniform(6.5, 9.5), g.uniform(4.6, 5.8), 2.7
    wall = ("e4dcc9", "d8ccb4", "cfc3ae")[seed % 3]; roof = ("9c4a3a", "8d8a84", "7f5a48", "a9a69e")[seed % 4]
    s.box((0, h / 2 - 1.2, 0), (w, h + 2.4, l), wall, "plaster"); s.box((0, -0.9, 0), (w + 0.3, 2.0, l + 0.3), "7d766c", "rock")
    e, r, i = 0.65, 1.9, l * 0.42  # hipped roof
    A = [(-w / 2 - e, h - 0.1, l / 2 + e), (w / 2 + e, h - 0.1, l / 2 + e), (w / 2 + e, h - 0.1, -l / 2 - e), (-w / 2 - e, h - 0.1, -l / 2 - e)]; T1, T2 = (-w / 2 + i, h + r, 0), (w / 2 - i, h + r, 0)
    for f in ((A[0], A[1], T2, T1), (A[2], A[3], T1, T2), (A[1], A[2], T2), (A[3], A[0], T1)):
        q = np.array(f, float); nn = norm(np.cross(q[1] - q[0], q[2] - q[0])); nn = nn if nn[1] > 0 else -nn; uv = [(0, 0), (4, 0), (3, 2), (1, 2)][:len(q)]
        s.add(q, [nn] * len(q), uv, [(0, 1, 2), (0, 2, 3)][:len(q) - 2], roof, "tin")
    s.box((w * 0.22, h + 1.5, -0.4), (0.7, 2.0, 0.6), "9a6a55", "brick")
    s.box((0, h - 0.35, l / 2 + 1.1), (w * 0.8, 0.10, 2.2), roof, "tin")  # veranda
    for x in np.linspace(-w * 0.38, w * 0.38, 6): s.box((x, h / 2 - 0.2, l / 2 + 2.05), (0.12, h, 0.12), "efe8d8", "wood")
    s.box((0, 0.02, l / 2 + 1.1), (w * 0.82, 0.16, 2.2), "9a8468", "wood"); s.box((0, 0.75, l / 2 + 2.05), (w * 0.8, 0.08, 0.08), "efe8d8", "wood")
    for x in np.linspace(-w * 0.34, w * 0.34, 4):
        on = lit and g.random() < 0.7
        for z, d in ((l / 2 + 0.03, 1), (-l / 2 - 0.03, -1)): s.box((x, 1.45, z), (0.95, 1.35, 0.06), "efe8d8", "wood"); s.box((x, 1.45, z + 0.02 * d), (0.78, 1.18, 0.07), "ffc268" if on else "38424c", glow=1.8 if on else 0, gloss=0 if on else 0.5)
    for q in (-1, 1): on = lit and g.random() < 0.6; s.box((q * (w / 2 + 0.03), 1.45, 0), (0.07, 1.2, 1.0), "ffc268" if on else "38424c", glow=1.8 if on else 0)
    return s


def across(s, c, q, lit, seed=1, day=False, houses=46):
    """The town on the far slope, its zigzag paths and forest, and Kanchenjunga over it."""
    g = R(seed); f = lambda D, l: -40 + 42 * np.exp(-((D - 138) / 38) ** 2) * (1 + 0.20 * fbm(l, D, 0.035, 2))
    D, L = np.meshgrid(np.linspace(58, 230, 90), np.linspace(-190, 190, 110), indexing="ij"); y = np.where(D < 64, -70, f(D, L)); k = len(s.v)
    s.grid(np.dstack([-D * c + L * q, y, -D * q - L * c]), "ffffff", "grass", tile=5, flip=False); v = (0.5 + 0.5 * fbm(L, D, 0.10, 7))[..., None]
    s.v[k][:, 8:11] = ((lin("4d6b3a") * (1 - v) + lin("7f8f4c") * v) if day else (lin("2c4331") * (1 - v) + lin("3d5239") * v)).reshape(-1, 3); s.v[k][:, 4] = np.abs(s.v[k][:, 4])
    P = lambda D_, l_: (-D_ * c + l_ * q, float(f(D_, l_)), -D_ * q - l_ * c)
    for i in range(9):  # paths
        a, b = g.uniform(98, 128), g.uniform(-80, 80); d = g.choice((-1, 1)); pts = [np.add(P(a + 5 * sin(t * 2.2) + 9 * t, b + d * 34 * t), (0, 0.35, 0)) for t in np.linspace(0, 1, 18)]; s.tube(pts, 0.75, "b9a27c", "dirt", n=4)
    spots = []
    while len(spots) < houses:
        a, b = g.uniform(94, 134), g.uniform(-88, 88)
        if all((a - x) ** 2 * 1.4 + (b - y_) ** 2 > 78 for x, y_ in spots): spots.append((a, b))
    face = float(np.arctan2(c, q))
    for i, (a, b) in enumerate(spots): put(s, bungalow(i % 7, lit), P(a, b), face + g.normal(0, 0.25), g.uniform(0.95, 1.3))
    n = 1100; a, b = g.uniform(80, 150, n), g.uniform(-130, 130, n); ok = np.array([min((x - p) ** 2 * 1.4 + (z - r_) ** 2 for p, r_ in spots) > 46 for x, z in zip(a, b)]) & (fbm(a, b, 0.05, 3) > -0.35); a, b = a[ok], b[ok]; u = g.random(len(a))
    tint = np.c_[0.75 + 0.4 * u, 0.85 + 0.3 * u, 0.8 + 0.3 * u] * (1.0 if day else 0.62); pos = np.c_[-a * c + b * q, f(a, b) - 0.3, -a * q - b * c]
    land.tile(s, land.pine(1), pos, np.c_[1.1 + 0.6 * u, 1.2 + 0.9 * u, 1.1 + 0.6 * u], 6 * u, tint)
    u_, w_ = np.meshgrid(np.linspace(-1, 1, 260), np.linspace(0, 1, 70), indexing="ij"); pk = 30 + 46 * np.exp(-((u_ - 0.05) / 0.13) ** 2) + 30 * np.exp(-((u_ + 0.21) / 0.10) ** 2) + 27 * np.exp(-((u_ - 0.33) / 0.13) ** 2) + 16 * np.exp(-((u_ + 0.52) / 0.15) ** 2) + 14 * np.exp(-((u_ - 0.7) / 0.14) ** 2)
    from scipy.ndimage import gaussian_filter; rid = gaussian_filter(land.ridged(u_ * 120, w_ * 46, 0.16, 3), 1.3); pk = 2.15 * pk * (1 + 0.07 * fbm(u_ * 90, u_ * 9, 1.0, 5)); yy = pk * w_ + 10 * rid * np.sin(w_ * pi) ** 0.7 + 2; dd = 520 - 70 * (1 - w_) - 14 * rid * np.sin(w_ * pi); l_ = u_ * 380
    k = len(s.v); s.grid(np.dstack([-dd * c + l_ * q, yy, -dd * q - l_ * c]), "ffffff", "plain", flip=False); sn = ss(0.20, 0.50, w_ + 0.14 * fbm(u_ * 60, w_ * 24, 0.8, 6)); shade = (0.70 + 0.42 * np.clip(rid, 0, 1))[..., None]
    s.v[k][:, 8:11] = ((lin("4a5670") * (1 - sn[..., None]) + lin("f1f4fc") * 1.35 * sn[..., None]) * shade).reshape(-1, 3); s.v[k][:, 14] = (0.10 if day else 0.17) * sn.ravel()


def bushes(s, g, pts, c="3f6e2e", size=0.5):
    for i, (x, y, z) in enumerate(pts): land.blob(s, (x, y + size * 0.42, z), (size * 0.72, size * 0.55, size * 0.62), "2f5323", i, 1, 0.2, lo=0.35); land.leafy(s, (x, y + size * 0.45, z), np.array((0.75, 0.58, 0.66)) * size, 26, c, i, 0.20 * size / 0.5, (x, y, z))


def new_ground():
    """The second burning ground on the morning after: a paved terrace, a little shrine, and the whole valley open."""
    s, g = Shape(), R(21); c, q = 0.30, 0.954
    ax = np.r_[np.arange(-60, -16, 3.0), np.arange(-16, 16, 0.42), np.arange(16, 61, 3.0)]; X, Z = np.meshgrid(ax, ax, indexing="ij")
    h = lambda x, z: ((ss(5, 30, 0.85 * x + 0.2 * z) * 11 + ss(6, 26, -x * c - z * q) * -24 - ss(7, 24, -0.9 * x + 0.3 * z) * 6 + 0.4 * fbm(x, z, 0.35, 5)) * ss(4.8, 8.5, np.maximum(np.abs(x), np.abs(z)))) - 0.02
    k = len(s.v); s.grid(np.dstack([X, h(X, Z), Z]), "ffffff", "grass", tile=2.0, flip=True); v = (0.5 + 0.5 * fbm(X, Z, 0.4, 9))[..., None]; s.v[k][:, 8:11] = (lin("55773a") * (1 - v) + lin("86964b") * v).reshape(-1, 3)
    s.box((0, -0.35, 0), (8.4, 0.75, 7.0), "9a9288", "pavers", step=1.0)
    for x, z, w, d in ((-4.25, 0, 0.35, 7.3), (4.25, 0, 0.35, 7.3), (0, -3.55, 8.8, 0.35)): s.box((x, 0.22, z), (w, 0.46, d), "8a8278", "rock", step=0.8); s.box((x, 0.48, z), (w + 0.1, 0.08, d + 0.1), "aaa298", "concrete", step=0.8)
    T.pyre(s)
    p = (3.2, 0.02, -2.6)  # a small white shrine
    s.box((p[0], 0.25, p[2]), (1.3, 0.5, 1.3), "d9d2c2", "plaster"); s.box((p[0], 0.95, p[2]), (1.0, 0.95, 1.0), "ece6d8", "plaster"); s.box((p[0], 0.88, p[2] + 0.5), (0.42, 0.62, 0.06), "6b2a22"); s.lathe([(0.62, 0), (0.66, 0.08), (0.58, 0.16), (0.52, 0.42), (0.34, 0.74), (0.12, 0.98), (0.10, 1.12), (0.02, 1.3)], "ece6d8", "plaster", n=20, p=(p[0], 1.42, p[2])); s.tube([(p[0], 2.6, p[2]), (p[0], 3.05, p[2])], 0.02, "c9962c", gloss=0.6)
    for i in range(3): T.log(s, (-3.6, 0.10 + 0.17 * i, -2.7 + 0.1 * i), (-1.9, 0.10 + 0.17 * i, -2.75 + 0.08 * i), 0.09, i)
    for i in range(4): T.log(s, (-3.55, 0.10, -2.35 + 0.2 * i), (-2.0, 0.10, -2.4 + 0.2 * i), 0.09, i + 5)
    s.lathe([(0.10, 0), (0.17, 0.08), (0.18, 0.17), (0.10, 0.27), (0.08, 0.30), (0.12, 0.34)], "b0603c", "plaster", n=16, p=(1.75, 0.02, 0.85))
    a = g.uniform(0, 2 * pi, 60); r_ = g.uniform(6.2, 13, 60); bushes(s, g, [(cos(b) * r, float(h(cos(b) * r, sin(b) * r)), sin(b) * r) for b, r in zip(a, r_) if not (sin(b) > 0.35)], size=0.7)
    n = 190; r_ = 10 + 40 * g.random(n); a = g.uniform(0, 2 * pi, n); x, z = np.cos(a) * r_, np.sin(a) * r_; w = -c * x - q * z; e = np.abs(q * x - c * z); ok = ~((z > 1) & (np.abs(x) < z + 3)) & ~((w > 0) & (e < 5.0 + 0.36 * w)); x, z = x[ok], z[ok]; u = g.random(len(x))
    for j in range(4): i = np.arange(len(x)) % 4 == j; land.tile(s, land.pine(j), np.c_[x, h(x, z) - 0.2, z][i], np.c_[0.95 + 0.5 * u, 1.7 + 1.2 * u, 0.95 + 0.5 * u][i], 6 * u[i], np.c_[0.8 + 0.3 * u, 0.9 + 0.2 * u, 0.85 + 0.2 * u][i])
    across(s, c, q, False, 3, True); return s.done()


# ---- the hill railway ---------------------------------------------------------------------------------------------
def rail():
    s, g = Shape(), R(31); c, q = 0.0, 1.0
    ax, az = np.r_[np.arange(-70, -14, 3.0), np.arange(-14, 14, 0.45), np.arange(14, 71, 3.0)], np.r_[np.arange(-60, -14, 3.0), np.arange(-14, 12, 0.4), np.arange(12, 30, 2)]; X, Z = np.meshgrid(ax, az, indexing="ij")
    h = lambda x, z: ss(1.6, 9, z) * 2.6 - ss(-3.6, -26, z) * 26 + 0.25 * fbm(x, z, 0.4, 5) * ss(1.4, 3, np.abs(np.asarray(z) + 1.6)) - 0.02
    k = len(s.v); s.grid(np.dstack([X, h(X, Z), Z]), "ffffff", "grass", tile=2.0, flip=True); v = (0.5 + 0.5 * fbm(X, Z, 0.5, 9))[..., None]; b = ss(1.7, 1.2, np.abs(Z + 1.6))[..., None]
    s.v[k][:, 8:11] = ((lin("557a38") * (1 - v) + lin("8a9c4c") * v) * (1 - b) + lin("8f8478") * (0.8 + 0.4 * v) * b).reshape(-1, 3); s.v[k][:, 12] = np.where(b.ravel() > 0.5, 12.0, 15.0)
    for x in np.arange(-26, 26, 0.62): s.box((x, 0.045, -1.6), (0.20, 0.10, 1.15), ("5b4636", "6b5442")[int(x * 10) % 2], "wood")
    for z in (-1.91, -1.29): s.box((0, 0.14, z), (54, 0.10, 0.055), "8f8c88", "tin", step=2, gloss=0.6); s.box((0, 0.10, z), (54, 0.03, 0.12), "6d625a", "tin", step=2)
    for i in range(240): p = (g.uniform(-12, 12), 0.03, -1.6 + g.choice((-1, 1)) * g.uniform(0.5, 1.4)); s.ball(p, g.uniform(0.03, 0.07), ("9a9086", "837a70", "b0a69a")[i % 3], n=5)
    pts = [(x + g.normal(0, 0.12), float(h(x, z)), z + g.normal(0, 0.1)) for z in np.arange(1.1, 4.4, 0.72) for x in np.arange(-9, 9.1, 0.68) if not (z > 1.6 and -2.4 < x < 2.4) and not (z < 1.6 and -0.9 < x < 1.2)]; bushes(s, g, pts, "4d7f30", 0.44)  # tea
    for x in np.arange(-24, 25, 2.4): s.box((x, 0.45, -3.3), (0.09, 0.95, 0.09), "cfc7b6", "wood")
    for y in (0.45, 0.80): s.box((0, y, -3.3), (50, 0.07, 0.05), "cfc7b6", "wood", step=2)
    n = 60; x, z = g.uniform(-40, 40, n), g.uniform(-24, -8, n); u = g.random(n); ok = np.abs(x) > 7; land.tile(s, land.pine(2), np.c_[x, h(x, z) - 0.3, z][ok], np.c_[1 + 0.4 * u, 1.3 + 0.7 * u, 1 + 0.4 * u][ok], 6 * u[ok], np.ones((ok.sum(), 3)) * 0.95)
    across(s, -0.42, 0.907, False, 5, True, 64); return s.done()


def train():
    """A small tank engine in green with brass, and an open wooden carriage. Origin on the rail, the carriage at x 0, the engine ahead at -x."""
    s = Shape(); G, B, K, W_ = "1f5138", "d9a43a", "23211f", "7a4a2a"
    def wheel(x, z, r):
        a = np.linspace(0, 2 * pi, 25)
        for d in (-0.03, 0.03): s.tube(np.c_[x + np.cos(a) * r, 0.17 + r + np.sin(a) * r, np.full(25, z + d)], 0.030, "7c2420", n=6)
        for i in range(8): t = i * pi / 4; s.tube([(x, 0.17 + r, z), (x + cos(t) * r, 0.17 + r + sin(t) * r, z)], 0.018, "7c2420", n=5)
        s.ball((x, 0.17 + r, z), (0.06, 0.06, 0.05), B, n=8, gloss=0.6)
    # carriage
    s.box((0, 0.62, 0), (4.6, 0.12, 1.75), "3a2a20", "wood", step=0.8); s.box((0, 0.50, 0), (4.4, 0.14, 0.5), K, "tin")
    for x in (-1.6, 1.6):
        for z in (-0.33, 0.33): wheel(x - 0.32, z, 0.20); wheel(x + 0.32, z, 0.20)
    for z in (-0.86, 0.86):
        s.box((0, 0.98, z), (4.6, 0.62, 0.05), "6e211c", "wood", step=0.6); s.box((0, 1.31, z), (4.66, 0.06, 0.10), W_, "wood"); s.box((0, 0.80, z * 1.02), (4.62, 0.05, 0.05), B, gloss=0.5); s.box((0, 1.17, z * 1.02), (4.62, 0.035, 0.05), B, gloss=0.5)
        for x in np.linspace(-2.25, 2.25, 5): s.box((x, 1.78, z), (0.09, 1.0, 0.07), W_, "wood")
        s.box((0, 2.26, z), (4.7, 0.16, 0.08), W_, "wood", step=0.6)
    for x in (-2.28, 2.28): s.box((x, 1.02, 0), (0.05, 0.75, 1.72), "6e211c", "wood")
    t = np.linspace(-1, 1, 13); s.grid([np.c_[np.full(13, x), 2.36 + 0.20 * (1 - t * t), t * 1.02] for x in np.linspace(-2.5, 2.5, 6)], "e7e0cf", "tin", flip=False); s.grid([np.c_[np.full(13, x), 2.32 + 0.20 * (1 - t * t), t * 1.02] for x in np.linspace(-2.5, 2.5, 6)], "b79a74", "wood", flip=True)
    for x in (-1.1, 0.95): s.box((x, 0.98, -0.45), (0.9, 0.10, 0.55), W_, "wood"); s.box((x, 1.3, -0.72), (0.9, 0.6, 0.06), W_, "wood")
    # engine
    E = -4.6
    s.box((E, 0.60, 0), (3.4, 0.14, 1.5), K, "tin"); a = np.linspace(0, 2 * pi, 29)
    s.grid([np.c_[np.full(29, x), 1.30 + np.sin(a) * r, np.cos(a) * r] for x, r in ((E - 1.62, 0.02), (E - 1.62, 0.40), (E - 1.56, 0.45), (E + 0.45, 0.45))], G, "paint", flip=False)
    for x in (E - 1.35, E - 0.75, E - 0.15): s.tube(np.c_[np.full(29, x), 1.30 + np.sin(a) * 0.46, np.cos(a) * 0.46], 0.022, B, n=5, gloss=0.6)
    s.box((E - 0.45, 1.46, 0), (1.15, 0.70, 1.20), G, "paint", step=0.5); s.box((E - 0.45, 1.46, 0.61), (0.95, 0.5, 0.02), "2a6a4a", "paint"); s.box((E - 0.45, 1.46, 0.62), (0.75, 0.05, 0.03), B, gloss=0.6)
    s.lathe([(0.14, 0), (0.12, 0.35), (0.12, 0.62), (0.19, 0.74), (0.20, 0.80), (0.15, 0.80)], K, n=16, p=(E - 1.32, 1.70, 0)); s.lathe([(0.15, 0), (0.17, 0.12), (0.13, 0.27), (0.02, 0.34)], B, n=16, p=(E - 0.2, 1.80, 0), gloss=0.8)
    s.ball((E - 1.75, 1.62, 0), (0.13, 0.15, 0.15), "f7e7b0", n=12, glow=0.6)
    for z in (-0.72, 0.72): s.box((E + 1.05, 1.10, z), (1.15, 1.0, 0.05), G, "paint"); [s.box((x, 1.95, z), (0.07, 0.75, 0.06), G, "paint") for x in (E + 0.52, E + 1.58)]; [wheel(x, z * 0.60, 0.33) for x in (E - 1.0, E + 0.3)]; s.box((E - 0.35, 0.50, z * 0.72), (1.35, 0.07, 0.04), "b9b4ac", gloss=0.7)
    s.box((E + 0.50, 1.5, 0), (0.06, 1.3, 1.40), G, "paint"); s.grid([np.c_[np.full(13, x), 2.32 + 0.14 * (1 - t * t), t * 0.85] for x in (E + 0.35, E + 1.75)], K, "tin", flip=False); s.box((E - 1.78, 0.60, 0), (0.12, 0.26, 1.5), "a02a24", "paint")
    s.box((-2.55, 0.62, 0), (0.6, 0.06, 0.08), K); return s.done()


# ---- the sick room in Darjeeling ----------------------------------------------------------------------------------
def room():
    s, g = Shape(), R(7); W, D, H = 6.4, 5.4, 3.3  # back wall at z -2.2
    for i in range(24): x = -W / 2 + (i + 0.5) * W / 24; s.box((x, -0.05, 0.6), (W / 24 - 0.012, 0.10, D + 1), ("7a5236", "85593a", "6e4830")[i % 3], "wood", step=1.2)
    zb = -2.2; wall, pan = "bfae8a", "6b4329"
    def panel(a, u, n_):  # wainscot along a wall
        a, u, n_ = (np.asarray(x_, float) for x_ in (a, u, n_)); L = np.linalg.norm(u); k = int(L / 0.62); d = u / L
        s.quad(a, u, (0, 1.05, 0), pan, "wood"); yaw = float(np.arctan2(n_[0], n_[2]))
        for i in range(k): c_ = a + d * (i + 0.5) * L / k + n_ * 0.02; s.at(mat(c_ + (0, 0.52, 0), yaw)); s.box((0, 0, 0.01), (L / k - 0.14, 0.72, 0.03), "7d5233", "wood"); s.at()
        s.at(mat(a + u / 2 + (0, 1.07, 0) + n_ * 0.03, yaw)); s.box((0, 0, 0), (L, 0.07, 0.10), "59361f", "wood"); s.at()
    # back wall with a window
    wx, ww, wy, wh = -0.95, 1.5, 1.15, 1.45
    for x0, x1, y0, y1 in ((-W / 2, wx - ww / 2, 1.05, H), (wx + ww / 2, W / 2, 1.05, H), (wx - ww / 2, wx + ww / 2, 1.05, wy), (wx - ww / 2, wx + ww / 2, wy + wh, H)): s.quad((x0, y0, zb), (x1 - x0, 0, 0), (0, y1 - y0, 0), wall, "plain", step=0.5)
    panel((-W / 2, 0, zb), (W, 0, 0), (0, 0, 1)); s.quad((-W / 2, 0, 3.4), (0, 0, -5.6), (0, H, 0), wall, "plain", step=0.6); panel((-W / 2 + 0.01, 0, 3.4), (0, 0, -5.6), (1, 0, 0)); s.quad((W / 2, 0, zb), (0, 0, 5.6), (0, H, 0), wall, "plain", step=0.6); panel((W / 2 - 0.01, 0, zb), (0, 0, 5.6), (-1, 0, 0))
    s.quad((-W / 2, H, zb), (W, 0, 0), (0, 0, 5.6), "a58a62", "wood", step=0.8)
    for z in np.arange(zb + 0.4, 3.2, 0.9): s.box((0, H - 0.09, z), (W, 0.18, 0.16), "59361f", "wood")
    for q in (-1, 0, 1): s.box((wx + q * ww / 2, wy + wh / 2, zb + 0.02), (0.08, wh + 0.1, 0.12), "efe6d2", "wood")
    for y in (wy, wy + wh * 0.55, wy + wh): s.box((wx, y, zb + 0.02), (ww + 0.1, 0.07, 0.12), "efe6d2", "wood")
    for q in (-1, 1):  # curtains
        u, v = np.meshgrid(np.linspace(0, 1, 26), np.linspace(0, 1, 12), indexing="ij"); s.grid(np.dstack([wx + q * (ww / 2 + 0.28 - 0.48 * u * (0.65 + 0.35 * np.abs(2 * v - 0.9))), 2.85 - 2.0 * v, zb + 0.14 + 0.045 * np.sin(u * 28)]), "7e2f33", "cloth", tile=1e6)
    s.tube([(wx - 1.2, 2.88, zb + 0.14), (wx + 1.2, 2.88, zb + 0.14)], 0.022, "c9962c", gloss=0.7)
    # outside: dusk hills
    k = len(s.v); X, Y = np.meshgrid(np.linspace(-9, 7, 60), np.linspace(-1, 1, 3), indexing="ij"); top = 3.0 + 1.5 * np.exp(-((X + 1.6) / 1.1) ** 2) + 0.5 * np.exp(-((X - 0.6) / 0.9) ** 2) + 0.08 * np.sin(X * 6)
    s.grid(np.dstack([X, np.where(Y < 0, -1, np.where(Y == 0, top * 0.55, top)), np.full(X.shape, -10.0)]), "8fa3cc", "cloth", glow=0.45, tile=1e6); s.grid(np.dstack([X, np.where(Y < 0, -1, np.where(Y == 0, 0.9, 2.0 + 0.16 * np.sin(X * 3))), np.full(X.shape, -9.0)]), "2f4a55", "cloth", glow=0.22, tile=1e6)
    # rug
    s.box((0.1, 0.008, 0.55), (3.3, 0.016, 2.2), "4a1820", "cloth"); s.box((0.1, 0.013, 0.55), (3.0, 0.016, 1.9), "c9a04a", "cloth"); s.box((0.1, 0.018, 0.55), (2.85, 0.016, 1.75), "5a1c26", "cloth")
    for i in range(5): s.lathe([(0.16, 0), (0.001, 0.004)], "c9a04a", "plain", n=8, p=(-1.0 + 0.55 * i, 0.028, 0.55)); s.lathe([(0.09, 0), (0.001, 0.004)], "2f4a66", "plain", n=8, p=(-1.0 + 0.55 * i, 0.032, 0.55))
    # brass and mahogany bed, along x, head at -x
    bx, bz = 0.05, -1.05
    for x, hh in ((-1.13, 1.45), (1.13, 1.0)):
        for z in (-0.55, 0.55): s.lathe([(0.05, 0), (0.035, 0.2), (0.045, 0.5), (0.035, hh - 0.1), (0.055, hh), (0.03, hh + 0.05), (0.06, hh + 0.12), (0.01, hh + 0.19)], "4d2a18", "wood", n=14, p=(bx + x, 0, bz + z))
        s.box((bx + x, hh - 0.45, bz), (0.05, 0.60, 1.08), "5d3520", "wood"); s.tube([(bx + x, hh, bz - 0.55), (bx + x, hh + 0.10, bz), (bx + x, hh, bz + 0.55)], 0.035, "4d2a18", "wood", n=8)
    for z in (-0.55, 0.55): s.box((bx, 0.40, bz + z), (2.2, 0.16, 0.06), "4d2a18", "wood")
    s.box((bx, 0.54, bz), (2.16, 0.22, 1.04), "e9e3d4", "cloth"); s.box((bx, 0.655, bz), (2.18, 0.03, 1.08), "f1ecdf", "cloth")
    s.ball((bx - 0.80, 0.715, bz - 0.08), (0.27, 0.075, 0.36), "7f98a8", n=18); s.box((bx, 0.30, bz + 0.56), (2.14, 0.42, 0.02), "d9d0bb", "cloth")
    # bedside table: bottles, a glass, a brass bowl
    s.at(mat((-1.65, 0, -0.35))); s.lathe([(0.28, 0), (0.05, 0.05), (0.04, 0.35), (0.06, 0.62), (0.30, 0.66), (0.30, 0.70), (0.001, 0.70)], "5d3520", "wood", n=20)
    for x, z, h_, c_ in ((-0.12, 0.05, 0.20, "6a3a1a"), (-0.02, -0.10, 0.24, "2f5a4a"), (0.10, -0.12, 0.17, "7a4a1a"), (-0.16, -0.08, 0.15, "35506a")): s.lathe([(0.001, 0), (0.036, 0), (0.038, h_ * 0.62), (0.016, h_ * 0.76), (0.016, h_), (0.02, h_), (0.001, h_ + 0.02)], c_, n=12, p=(x, 0.70, z), gloss=0.8); s.box((x, 0.70 + h_ * 0.35, z + 0.036), (0.045, h_ * 0.28, 0.006), "efe6cc")
    s.at()
    # fireplace on the right
    s.box((2.95, 0.62, -0.6), (0.5, 1.25, 1.7), "8a5544", "brick"); s.box((2.68, 0.45, -0.6), (0.06, 0.85, 1.0), "17110e"); s.box((2.86, 1.30, -0.6), (0.75, 0.10, 1.95), "4d2a18", "wood"); s.box((2.6, 0.03, -0.6), (0.6, 0.06, 1.5), "7d766c", "concrete")
    for i in range(3): T.log(s, (2.62, 0.14 + 0.1 * (i == 2), -0.92 + 0.02 * i), (2.62 + 0.05 * i, 0.14 + 0.1 * (i == 2), -0.30), 0.055, i)
    s.box((2.95, 1.95, -0.6), (0.05, 0.85, 0.65), "c9962c", gloss=0.5); s.box((2.92, 1.95, -0.6), (0.05, 0.72, 0.52), "4a5a48"); s.lathe([(0.10, 0), (0.09, 0.03), (0.04, 0.08), (0.11, 0.2), (0.12, 0.33), (0.02, 0.36)], "c9962c", n=16, p=(2.8, 1.35, -1.2), gloss=0.7)
    s.box((1.35, 2.05, zb + 0.03), (0.85, 0.62, 0.05), "4d2a18", "wood"); s.box((1.35, 2.05, zb + 0.06), (0.72, 0.49, 0.03), "9fb3bb"); s.add([(1.02, 1.82, zb + 0.08), (1.68, 1.82, zb + 0.08), (1.30, 2.20, zb + 0.08)], [(0, 0, 1)] * 3, np.zeros((3, 2)), [(0, 1, 2)], "eef2f8"); s.box((1.35, 1.835, zb + 0.082), (0.71, 0.06, 0.01), "5a7a4a")
    # wall clock stopped
    s.lathe([(0.20, 0), (0.20, 0.05), (0.17, 0.07), (0.001, 0.07)], "5d3520", "wood", n=26, p=(0, 0, 0)) if False else None
    s.box((1.55, 0.45, 0.55), (0.55, 0.06, 0.55), "5d3520", "wood"); s.box((1.80, 0.85, 0.55), (0.05, 0.85, 0.52), "5d3520", "wood"); [s.box((1.55 + a, 0.22, 0.55 + b), (0.05, 0.44, 0.05), "4d2a18", "wood") for a in (-0.24, 0.24) for b in (-0.24, 0.24)]
    return s.done()


# ---- Dhaka: Buckland Bund and Ruplal House, after the photograph of 1875 ------------------------------------------
def bund():
    s, g = Shape(), R(17); trim, wall = "e6d8b8", "cdb88f"; Z0 = -9.0
    s.quad((-60, 0, 4.2), (120, 0, 0), (0, 0, -14), "a89478", "dirt", step=2.0); s.quad((-60, 0.02, 2.6), (120, 0, 0), (0, 0, -5.2), "c0ad8e", "pavers", step=1.2, tile=1.4); s.quad((-60, 0, -9.8), (120, 0, 0), (0, 0, -40), "7f8a55", "grass", step=5)
    for x0, x1 in ((-60, -4.2), (4.2, 60)): s.quad((x0, -3.2, 4.2), (x1 - x0, 0, 0), (0, 3.2, 0), "b09a7c", "brick", step=1.6); s.box(((x0 + x1) / 2, 0.10, 4.1), (x1 - x0, 0.26, 0.5), "cbbd9f", "concrete", step=2)
    for i in range(17): s.box((0, -0.10 - 0.19 * i, 4.35 + 0.42 * i), (8.4 + 0.05 * i, 0.20, 0.46), ("c9b999", "bfae8d")[i % 2], "concrete", step=1.4)
    for q in (-1, 1): s.box((q * 4.5, -1.0, 7.6), (0.55, 2.6, 7.2), "bca986", "plaster", step=1.2); s.box((q * 4.5, 0.55, 4.4), (0.75, 1.3, 0.75), trim, "plaster"); s.lathe([(0.12, 0), (0.30, 0.12), (0.30, 0.36), (0.10, 0.62), (0.02, 0.8)], trim, "plaster", n=14, p=(q * 4.5, 1.2, 4.4))
    for x in np.r_[np.arange(-40, -5, 1.1), np.arange(5.4, 41, 1.1)]: s.box((x, 0.62, 3.9), (0.07, 0.95, 0.07), "4a4038", "tin")
    for x0, x1 in ((-40, -5), (5, 40)):
        for y in (0.55, 1.02): s.box(((x0 + x1) / 2, y, 3.9), (x1 - x0, 0.05, 0.05), "4a4038", "tin", step=2)
    X, Z = np.meshgrid(np.r_[np.arange(-70, -14, 3.0), np.arange(-14, 14, 0.45), np.arange(14, 71, 3.0)], np.r_[np.arange(4.4, 24, 0.40), np.arange(24, 120, 4)], indexing="ij"); Y = -2.75 + 0.030 * np.sin(X * 1.9 + 2 * np.sin(Z * 0.8)) + 0.028 * np.sin(Z * 3.1 + X * 0.7) + 0.018 * np.sin(Z * 6.3 - X * 1.7); k = len(s.v); s.grid(np.dstack([X, Y, Z]), "2f6272", "plain", flip=True, gloss=0.92)
    # the house: 13 bays, three broad ones with gables
    H1, H2, B0 = 4.6, 4.5, 0.5; W = 2.15; n = 13; X0 = -n * W / 2
    s.box((0, B0 / 2, Z0 - 5), (n * W + 0.8, B0, 11), "c5b592", "concrete", step=3); s.box((0, 5, Z0 - 8.2), (n * W, 9.6, 5), wall, "plaster", step=2.5)
    for i in range(n):
        x = X0 + (i + 0.5) * W; big = i in (1, 6, 11)
        for fl in (0, 1):
            y = B0 + fl * H1; w = (1.55 if big else 1.02); hh = 2.35 if fl == 0 else 2.25
            s.box((x, y + 0.42, Z0), (W, 0.84, 0.5), wall, "plaster") if not (big and fl == 0) else None
            lo = 0 if (big and fl == 0) else 0.84
            for q in (-1, 1): s.box((x + q * (W / 2 + w / 2) / 2, y + (lo + hh) / 2, Z0), (W / 2 - w / 2, hh - lo, 0.5), wall, "plaster")
            for q in (-1, 1): s.box((x + q * (W / 2 + w / 2) / 2, y + hh + (H1 - hh - 0.45) / 2, Z0), (W / 2 - w / 2, H1 - hh - 0.45, 0.5), wall, "plaster")
            T.arch(s, x, Z0, y, w, hh, H1 - 0.45, wall, 0.5)
            s.quad((x - w / 2 - 0.1, y + lo, Z0 - 0.34), (w + 0.2, 0, 0), (0, hh - lo + w / 2 + 0.1, 0), "3a322b" if big and fl == 0 else "2f5f4d", "plain" if big and fl == 0 else "shutter")
            if fl == 1:  # two small arches with a round eye above, as in the photograph
                s.tube([(x, y + lo, Z0 - 0.05), (x, y + hh, Z0 - 0.05)], 0.05, trim, "plaster", n=8); a = np.linspace(0, 2 * pi, 17); s.tube(np.c_[x + np.cos(a) * 0.19, y + hh + 0.24 + np.sin(a) * 0.19, np.full(17, Z0 - 0.05)], 0.035, trim, "plaster", n=5)
                for q in (-1, 1): a = np.linspace(0, pi, 9); s.tube(np.c_[x + q * w / 4 + np.cos(a) * w / 4, y + hh - 0.12 + np.sin(a) * w / 4, np.full(9, Z0 - 0.05)], 0.035, trim, "plaster", n=5)
            for b in np.linspace(-w / 2 + 0.12, w / 2 - 0.12, 5): (s.lathe([(0.045, 0), (0.07, 0.15), (0.035, 0.4), (0.06, 0.62)], trim, "plaster", n=7, p=(x + b, y + 0.12, Z0 + 0.30)) if lo else None)
            if lo: s.box((x, y + 0.80, Z0 + 0.30), (w + 0.2, 0.09, 0.2), trim, "plaster"); s.box((x, y + 0.09, Z0 + 0.30), (w + 0.2, 0.09, 0.2), trim, "plaster")
    for i in range(n + 1):
        x = X0 + i * W
        for fl in (0, 1): s.box((x, B0 + fl * H1 + 1.95, Z0 + 0.30), (0.30, 3.9, 0.16), trim, "plaster"); s.box((x, B0 + fl * H1 + 3.85, Z0 + 0.32), (0.46, 0.22, 0.24), trim, "plaster"); s.box((x, B0 + fl * H1 + 0.15, Z0 + 0.32), (0.44, 0.3, 0.22), trim, "plaster")
    for y in (B0 + H1 - 0.28, B0 + H1 + H2 - 0.30): s.box((0, y, Z0 + 0.22), (n * W + 0.6, 0.34, 0.8), trim, "plaster", step=2); s.box((0, y + 0.24, Z0 + 0.32), (n * W + 0.9, 0.12, 1.05), trim, "plaster", step=2)
    yt = B0 + H1 + H2 + 0.02; s.box((0, yt + 0.32, Z0 + 0.15), (n * W + 0.5, 0.55, 0.35), wall, "plaster", step=2)
    for i in range(n + 1): s.lathe([(0.08, 0), (0.17, 0.10), (0.16, 0.30), (0.06, 0.48), (0.10, 0.56), (0.01, 0.72)], trim, "plaster", n=10, p=(X0 + i * W, yt + 0.6, Z0 + 0.15))
    for i in (1, 6, 11):  # curved gables
        x = X0 + (i + 0.5) * W; t = np.linspace(-1, 1, 25); w = 1.9 if i != 6 else 2.4; top = yt + 0.5 + 1.55 * (1 - np.abs(t)) ** 0.62 * (0.80 + 0.20 * np.cos(t * 9))
        s.grid([np.c_[x + t * w, np.full(25, yt), np.full(25, Z0 + 0.36)], np.c_[x + t * w, top, np.full(25, Z0 + 0.36)]], wall, "plaster", flip=True); s.tube(np.c_[x + t * w, top, np.full(25, Z0 + 0.34)], 0.10, trim, "plaster", n=6); a = np.linspace(0, 2 * pi, 21); s.tube(np.c_[x + np.cos(a) * 0.36, yt + 0.85 + np.sin(a) * 0.36, np.full(21, Z0 + 0.42)], 0.07, trim, "plaster", n=6); s.lathe([(0.08, 0), (0.2, 0.12), (0.08, 0.4), (0.01, 0.65)], trim, "plaster", n=10, p=(x, float(top.max()), Z0 + 0.3))
    for q in (-1, 1): s.box((q * 26, 3.4, Z0 - 6), (18, 6.8, 9), ("d8c59c", "cdb48c")[q > 0], "plaster", step=2.5); [s.box((q * 26 + dx, y, Z0 - 1.45), (1.0, 1.7, 0.08), "2f5f4d", "shutter") for dx in np.arange(-7, 7.1, 2) for y in (1.7, 4.9)]; s.box((q * 26, 6.95, Z0 - 6), (18.6, 0.3, 9.6), trim, "plaster", step=3)
    # trees, lamps, boats
    for x, z, k_ in ((-17, -5, 2.4), (17.5, -5.5, 2.7), (-28, -4, 2.9), (30, -3.8, 2.6)): put(s, land.oak(2 if abs(x) < 20 else 1, int(abs(x)) % 5), (x, 0, z), x, k_, (0.95, 0.95, 0.8))
    for x in (-15.5, 19.5): put(s, T.coconut(int(abs(x))), (x, 0, -8), 0, 0.9)
    for x in (-8.2, 8.2): s.lathe([(0.16, 0), (0.12, 0.2), (0.055, 0.35), (0.045, 2.6), (0.07, 2.7)], "2f3a34", "tin", n=12, p=(x, 0, 2.9)); s.lathe([(0.10, 0), (0.17, 0.30), (0.19, 0.32), (0.03, 0.50)], "ffe2a0", n=6, p=(x, 2.7, 2.9), glow=0.5)
    return s.done()


def boat(roof=True):
    s = Shape(); u = np.linspace(-1, 1, 27); L = 3.4; w = 0.72 * (1 - np.abs(u) ** 2.4) + 0.03; y = 0.30 + 0.85 * np.abs(u) ** 3; v = np.linspace(-1, 1, 11)
    P = np.array([[(a * L, h - (0.62 * (1 - abs(a) ** 3)) * (1 - b * b), b * k) for b in v] for a, k, h in zip(u, w, y)]); s.grid(P, "3f2a1c", "wood", flip=True); s.grid(P * (1, 1, 0.94) + (0, 0.05, 0), "6a4a30", "wood", flip=False)
    for q in (-1, 1): s.tube(np.c_[u * L, y + 0.02, q * w], 0.045, "2b1c12", "wood", n=6)
    for a in np.linspace(-0.62, 0.62, 13): s.box((a * L, 0.20, 0), (0.42, 0.04, 1.05), ("8a6440", "7a5636")[int(a * 50) % 2], "wood")
    if roof:
        t = np.linspace(0, pi, 15); s.grid([np.c_[np.full(15, x), 0.28 + np.sin(t) * 1.0, np.cos(t) * 0.68] for x in np.linspace(-1.25, 1.05, 9)], "a98a55", "cloth", tile=0.5)
        for x in np.linspace(-1.25, 1.05, 6): s.tube(np.c_[np.full(15, x), 0.30 + np.sin(t) * 1.0, np.cos(t) * 0.70], 0.022, "6e5530", "wood", n=5)
    s.tube([(2.4, 0.8, 0.4), (3.5, 2.6, 0.7)], 0.025, "8a6a3c", "wood"); return s.done()


# ---- the three courts round one dock ------------------------------------------------------------------------------
def courts():
    s, g = Shape(), R(41); wood, dark = "8a5634", "64402a"; Rm = 6.6
    s.lathe([(14.5, 0), (0.001, 0.001)], "8d6644", "wood", n=48); a = np.linspace(0, 2 * pi, 49)
    for r in (2.0, 2.2): s.tube(np.c_[np.cos(a) * r, np.full(49, 0.012), np.sin(a) * r], 0.02, "c9a04a", n=4)
    for i in range(16):  # the dock
        t = i * 2 * pi / 16; s.lathe([(0.035, 0), (0.05, 0.12), (0.028, 0.4), (0.045, 0.72)], dark, "wood", n=9, p=(cos(t) * 0.98, 0.16, sin(t) * 0.98))
    for y, r in ((0.90, 0.055), (0.18, 0.04)): s.tube(np.c_[np.cos(a) * 0.98, np.full(49, y), np.sin(a) * 0.98], r, wood, "wood", n=8)
    s.lathe([(1.15, 0), (1.15, 0.14), (0.001, 0.14)], wood, "wood", n=32)
    for b, th in enumerate((0.0, 2 * pi / 3, 4 * pi / 3)):
        s.at(mat((0, 0, 0), th)); z = -Rm; W = 23.0
        if b == 0:  # Dhaka: lime wash, green louvres, a cloth punkah
            s.quad((-W / 2, 0, z), (W, 0, 0), (0, 7, 0), "ddcfae", "plain", step=0.9); s.quad((-W / 2, 0, z + 0.03), (W, 0, 0), (0, 1.3, 0), "8b5a38", "wood", step=0.9, tile=3.5)
            for x in (-3.2, 3.2):
                s.box((x, 2.9, z + 0.06), (1.7, 3.0, 0.12), "f4ecda", "plaster"); s.quad((x - 0.7, 1.55, z + 0.10), (1.4, 0, 0), (0, 2.7, 0), "fff0c4", glow=0.9)
                for q in (-1, 1): s.at(mat((0, 0, 0), th) @ mat((x + q * 0.95, 2.9, z + 0.35), q * 0.8)); s.box((q * 0.2, 0, 0), (0.75, 2.7, 0.06), "2f6b52", "shutter"); s.at(mat((0, 0, 0), th))
            s.box((0, 4.5, z + 2.4), (4.6, 0.10, 0.10), dark, "wood"); u, v = np.meshgrid(np.linspace(-2.2, 2.2, 40), np.linspace(0, 1, 6), indexing="ij"); s.grid(np.dstack([u, 4.45 - 0.75 * v, z + 2.4 + 0.10 * v + 0.03 * np.sin(u * 14) * v]), "efe6cf", "cloth", tile=1e6); [s.tube([(x, 4.5, z + 2.4), (x, 7, z + 2.4)], 0.015, dark) for x in (-2, 2)]
        elif b == 1:  # Calcutta: red brick Gothic
            s.quad((-W / 2, 0, z), (W, 0, 0), (0, 7, 0), "9a4a38", "brick", step=0.9)
            for x in (-3.3, 0, 3.3):
                w, hh = (1.9, 3.1); t = np.linspace(-1, 1, 21); top = 1.7 + hh * 0.6 + 1.55 * (1 - np.abs(t) ** 1.6) ** 0.8
                s.grid([np.c_[x + t * w / 2, np.full(21, 1.7), np.full(21, z + 0.10)], np.c_[x + t * w / 2, top, np.full(21, z + 0.10)]], "dfe9ee", flip=True, glow=0.8)
                for r, c_ in ((0.16, "e3d3b0"), (0.07, "8a6a4a")): s.tube(np.r_[[(x - w / 2, 1.7, z + 0.14)], np.c_[x + t * w / 2, top, np.full(21, z + 0.14)], [(x + w / 2, 1.7, z + 0.14)]], r, c_, "plaster", n=7)
                for q in (-0.32, 0, 0.32): s.tube([(x + q * w, 1.7, z + 0.15), (x + q * w, 1.7 + hh * 0.6 + 0.9, z + 0.15)], 0.045, "e3d3b0", "plaster", n=6)
                s.box((x, 1.62, z + 0.2), (w + 0.5, 0.18, 0.4), "e3d3b0", "plaster")
            for x in (-1.65, 1.65, -5, 5): T.column(s, x, z + 0.35, 0, 6.2, 0.20, "e3d3b0")
        else:  # London: oak, books, a fogged window
            s.quad((-W / 2, 0, z), (W, 0, 0), (0, 7, 0), "744a2c", "wood", step=0.9, tile=3.5)
            for x in np.arange(-5.4, 5.5, 1.2):
                for y, h_ in ((0.8, 1.2), (2.3, 1.4), (4.0, 1.5)): s.box((x, y, z + 0.05), (0.95, h_, 0.08), "82552f", "wood", tile=3.5); s.box((x, y, z + 0.09), (0.75, h_ - 0.2, 0.05), "7d5231", "wood", tile=3.5)
            for x in (-3.4, 3.4):
                s.box((x, 2.4, z + 0.3), (2.0, 3.6, 0.5), dark, "wood")
                for j in range(6):
                    y = 0.85 + 0.56 * j; s.box((x, y - 0.03, z + 0.52), (1.8, 0.05, 0.12), wood, "wood"); xx = x - 0.86
                    while xx < x + 0.80: w = g.uniform(0.05, 0.10); h_ = g.uniform(0.34, 0.47); s.box((xx + w / 2, y + h_ / 2, z + 0.52), (w * 0.92, h_, 0.10), ("7a2a22", "2f4a3a", "8a6a3a", "33405a", "5a2f3a")[int(g.integers(5))]); s.box((xx + w / 2, y + h_ * 0.75, z + 0.575), (w * 0.92, 0.02, 0.005), "d9b45a"); xx += w
            s.box((0, 3.9, z + 0.08), (2.7, 2.7, 0.16), dark, "wood"); s.quad((-1.2, 2.7, z + 0.17), (2.4, 0, 0), (0, 2.4, 0), "c3ccd2", glow=0.65); [s.box((x, 3.9, z + 0.2), (0.05, 2.4, 0.05), dark) for x in np.linspace(-0.8, 0.8, 4)]; [s.box((0, y, z + 0.2), (2.4, 0.05, 0.05), dark) for y in (3.3, 3.9, 4.5)]
            s.box((0.42, 3.55, z + 0.18), (0.30, 1.7, 0.01), "93a0a8", glow=0.45); s.add([(0.24, 4.4, z + 0.185), (0.60, 4.4, z + 0.185), (0.42, 5.0, z + 0.185)], [(0, 0, 1)] * 3, np.zeros((3, 2)), [(0, 1, 2)], "93a0a8", glow=0.45); s.lathe([(0.10, 0)] * 2, "93a0a8") if False else None
            s.at(mat((0, 0, 0), th) @ mat((0.42, 4.15, z + 0.19), 0, pi / 2)); s.lathe([(0.11, 0), (0.001, 0.001)], "e6ecef", n=18, glow=0.7); s.at(mat((0, 0, 0), th))
        # the bench
        s.box((0, 0.35, z + 1.6), (6.0, 0.7, 2.6), dark, "wood", step=0.8, tile=3.5); s.box((0, 1.15, z + 2.55), (4.6, 1.5, 0.16), wood, "wood", step=0.8, tile=3.5); s.box((0, 1.93, z + 2.45), (4.9, 0.10, 0.60), dark, "wood")
        for x in np.linspace(-1.8, 1.8, 5): s.box((x, 1.10, z + 2.66), (0.66, 1.1, 0.06), "7d5231", "wood", tile=3.5); s.box((x, 1.10, z + 2.70), (0.46, 0.85, 0.04), "8a5c38", "wood", tile=3.5)
        s.box((0, 2.25, z + 1.05), (1.15, 2.5, 0.14), dark, "wood"); s.box((0, 2.4, z + 1.14), (0.85, 1.7, 0.06), "7a1f28", "cloth"); s.lathe([(0.10, 0), (0.22, 0.10), (0.06, 0.42)], "c9962c", n=12, p=(0, 3.5, z + 1.05), gloss=0.6)
        for q in (-1, 1):
            for j in range(9): s.box((q * (1.35 + 0.02 * sin(j * 3)), 2.02 + 0.055 * j, z + 2.42), (0.42, 0.05, 0.32), ("d9cda8", "c9b98e", "e6dcc0")[j % 3])
            s.lathe([(0.07, 0), (0.02, 0.05), (0.02, 0.28), (0.10, 0.34), (0.13, 0.44), (0.02, 0.50)], "2f6b52", n=14, p=(q * 0.85, 1.98, z + 2.5), glow=0.25)
            s.box((q * 4.2, 0.95, z + 3.0), (1.5, 0.08, 0.8), wood, "wood"); [s.box((q * 4.2 + x, 0.48, z + 3.0), (0.07, 0.95, 0.7), dark, "wood") for x in (-0.65, 0.65)]; [s.box((q * 4.2 + x, 1.03 + 0.05 * j, z + 3.0), (0.32, 0.045, 0.26), ("d9cda8", "c9b98e")[j % 2]) for x in (-0.4, 0.35) for j in range(5 + int(2 * x))]
        s.at()
    s.box((0, 7.2, 0), (30, 0.3, 30), "b7a27a", "wood", step=1.5)
    # the long veranda where the witnesses wait
    ox = 60.0
    s.quad((ox - 3, 0, 8), (6, 0, 0), (0, 0, -78), "b9a88a", "pavers", step=1.4); s.quad((ox - 40, -0.3, 8), (37, 0, 0), (0, 0, -90), "7f9a4c", "grass", step=4); s.quad((ox + 3, 0, -70), (0, 0, 78), (0, 5.4, 0), "e4d6b6", "plaster", step=1.8); s.box((ox, 5.55, -31), (6.6, 0.2, 78), "c9b896", "plaster", step=2)
    for i in range(24):
        zz = 5.5 - 3.1 * i; s.at(mat((ox - 2.9, 0, zz), pi / 2)); T.arch(s, 0, 0, 0, 2.5, 3.3, 5.4, "e9dcc0", 0.45); s.at(); T.column(s, ox - 2.9, zz - 1.55, 0, 3.4, 0.24, "f3ead6"); s.box((ox - 2.9, 4.4, zz - 1.55), (0.38, 2.0, 0.68), "e9dcc0", "plaster")
        if i % 2 == 0: s.box((ox + 2.96, 1.5, zz), (0.08, 3.0, 1.5), "f3ead6", "plaster"); s.box((ox + 2.90, 1.45, zz), (0.08, 2.8, 1.25), "2f6b52", "shutter")
        s.box((ox, 5.25, zz - 1.55), (6, 0.28, 0.3), "8a6a4a", "wood")
    for i in range(16): put(s, land.oak(1, i % 5), (ox - 11 - 5 * (i % 3), -0.3, 2 - 5 * i), i, 2.6, (0.95, 0.95, 0.8))
    return s.done()


# ---- the temple in Calcutta ---------------------------------------------------------------------------------------
def temple():
    s, g = Shape(), R(51); red, cream = "a8432f", "ecdcb8"
    s.quad((-30, 0, 14), (60, 0, 0), (0, 0, -40), "7a7068", "pavers", step=1.4)
    for i in range(6): s.box((0, 0.10 + 0.17 * i, -1.2 - 0.42 * i), (6.4 - 0.25 * i, 0.19, 0.55 + (6 if i == 5 else 0) * 0), ("cbbfa8", "bdb098")[i % 2], "concrete", step=1)
    s.box((0, 0.5, -6.6), (8.2, 1.05, 6.4), "c2b59c", "concrete", step=1.4); y0, z = 1.03, -5.0
    for i in range(3): x = (i - 1) * 1.75; T.arch(s, x, z, y0, 1.25, 1.85, 3.5, red, 0.5); s.quad((x - 0.75, y0, z - 1.4), (1.5, 0, 0), (0, 3, 0), "ffb45a" if i == 1 else "7a3420", glow=1.3 if i == 1 else 0.2)
    for i in range(4): x = (i - 1.5) * 1.75; s.box((x, y0 + 1.5, z), (0.52, 3.0, 0.55), red, "brick"); s.lathe([(0.34, 0), (0.30, 0.18), (0.25, 0.3), (0.24, 1.5), (0.32, 1.7), (0.34, 1.85)], cream, "plaster", n=14, p=(x, y0, z + 0.32))
    for q in (-1, 1): s.box((q * 2.95, y0 + 1.75, z - 1.4), (0.5, 3.5, 3.4), red, "brick", step=1)
    for j in range(3):  # terracotta bands
        for i in range(21): s.box((-2.95 + 0.295 * i, y0 + 3.0 + 0.17 * j, z + 0.27), (0.20, 0.11, 0.07), ("c7603f", "d6b27a")[(i + j) % 2], "plaster")
    def curved(w, d, y, h, zc):  # the bent Bengal roof
        t = np.linspace(-1, 1, 25); lo = y + 0.45 * (1 - t * t); hi = lo + h; K = 0.30
        for sg in (1, -1): s.grid([np.c_[t * w, lo, np.full(25, zc + sg * d)], np.c_[t * w * 0.82, lo + h * 0.55, np.full(25, zc + sg * d * 0.72)], np.c_[t * w * K, hi, np.full(25, zc + sg * d * K)]], red, "tile", flip=sg > 0)
        for sg in (1, -1): r = np.linspace(-1, 1, 9); s.grid([np.c_[np.full(9, sg * w), np.full(9, y), zc + r * d], np.c_[np.full(9, sg * w * 0.82), np.full(9, y + h * 0.55), zc + r * d * 0.72], np.c_[np.full(9, sg * w * K), np.full(9, y + h), zc + r * d * K]], red, "tile", flip=sg < 0)
        s.tube(np.c_[t * w, lo, np.full(25, zc + d + 0.03)], 0.10, cream, "plaster", n=7); s.grid([np.c_[t * w * K, hi, np.full(25, zc + d * K)], np.c_[t * w * K, hi, np.full(25, zc - d * K)]], red, "tile")
    curved(3.7, 2.4, y0 + 3.45, 1.5, z - 1.6); s.box((0, y0 + 5.0, z - 1.6), (2.7, 2.6, 1.9), red, "brick"); [s.box((x, y0 + 5.55, z - 0.62), (0.22, 1.3, 0.12), cream, "plaster") for x in (-1.2, -0.4, 0.4, 1.2)]; curved(1.75, 1.25, y0 + 5.9, 1.3, z - 1.6)
    s.lathe([(0.16, 0), (0.28, 0.12), (0.10, 0.3), (0.20, 0.45), (0.05, 0.75), (0.02, 1.2)], "e2ab2c", n=14, p=(0, y0 + 7.5, z - 1.6), gloss=0.7, glow=0.15)
    s.lathe([(0.16, 0), (0.15, 0.05), (0.11, 0.2), (0.06, 0.28), (0.01, 0.31)], "c9962c", n=16, p=(0, y0 + 2.05, z + 0.55), gloss=0.7); s.tube([(0, y0 + 2.35, z + 0.55), (0, y0 + 3.3, z + 0.55)], 0.012, "8a6a3c")
    for k in range(2):  # marigolds over the arches
        for i in range(60): u = i / 59; s.ball((-2.7 + 5.4 * u, y0 + 2.92 - 0.30 * abs(sin(u * pi * 3)) - 0.05 * k, z + 0.66), 0.048, ("f08a12", "f2b01c")[(i + k) % 2], n=6)
    for i in range(6):
        for q in (-1, 1):
            for m in range(2): lampdish(s, (q * (2.0 + 0.55 * m - 0.10 * i), 0.20 + 0.17 * i, -1.15 - 0.42 * i))
    # the street behind and beside
    for q in (-1, 1):
        for j in range(3):
            x, zz, h = q * (8.6 + 0.4 * j), 3 - 7.2 * j, (8.5, 10, 7.5)[(j + (q > 0)) % 3]; s.box((x + q * 2, h / 2, zz), (5, h, 7), ("c8a878", "b9947a", "a9b09a")[(j + (q > 0)) % 3], "plaster", step=1.6)
            for y in np.arange(1.9, h - 1, 2.9):
                for d in (-2, 0, 2): on = g.random() < 0.45; s.box((x - q * 0.52, y, zz + d), (0.08, 1.7, 0.95), "f2e6cc", "plaster"); s.box((x - q * 0.57, y, zz + d), (0.08, 1.45, 0.72), "ffc268" if on else "2c4a40", "plain" if on else "shutter", glow=1.5 if on else 0)
                s.box((x - q * 0.95, y - 1.05, zz), (0.95, 0.10, 6.2), "d8c8a4", "concrete"); [s.box((x - q * 1.38, y - 0.62, zz + d), (0.05, 0.8, 0.05), "2a2a28") for d in np.arange(-3, 3.1, 0.35)]; s.box((x - q * 1.38, y - 0.22, zz), (0.06, 0.06, 6.2), "2a2a28")
            s.box((x + q * 1.9, h + 0.1, zz), (5.5, 0.3, 7.2), "e2d2ac", "plaster")
    for q in (-1, 1): s.lathe([(0.18, 0), (0.13, 0.25), (0.06, 0.4), (0.05, 2.9), (0.09, 3.0)], "24302a", "tin", n=12, p=(q * 4.7, 0, 1.4)); s.lathe([(0.11, 0), (0.19, 0.34), (0.21, 0.36), (0.03, 0.58)], "ffd98a", n=6, p=(q * 4.7, 3.0, 1.4), glow=1.6)
    return s.done()


def lampdish(s, p, lit=True):
    s.lathe([(0.001, 0), (0.05, 0.004), (0.075, 0.035), (0.07, 0.038), (0.045, 0.018), (0.001, 0.016)], "a8552f", "plaster", n=12, p=p)
    if lit: s.lathe([(0.004, 0), (0.017, 0.022), (0.013, 0.05), (0.002, 0.085)], "ffd070", n=8, p=(p[0] + 0.035, p[1] + 0.03, p[2] + 0.02), glow=2.6)
