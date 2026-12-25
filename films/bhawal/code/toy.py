"""Things that were made better after the owner's notes: the hill train, soft rain, the walking elephant, the letter that crosses twelve years."""
from things import np, pi, sin, cos, Shape, Solid, mat, lin, norm, ss
from things import R
import things as T

RED, CREAM, GREEN, BRASS, DARK, OAK = "74201a", "f0e4c6", "174a35", "e0ac48", "262422", "7c4c2c"


def wheels(r):
    """A pair of spoked wheels on their axle; the origin is the middle of the axle."""
    s = Shape(); a = np.linspace(0, 2 * pi, 31)
    for z in (-0.33, 0.33):
        s.tube(np.c_[np.cos(a) * r * 0.90, np.sin(a) * r * 0.90, np.full(31, z)], r * 0.10, "a83a2c", n=8, gloss=0.3); s.tube(np.c_[np.cos(a) * r, np.sin(a) * r, np.full(31, z)], 0.016, "b9b6b0", n=6, gloss=0.7)
        for i in range(8): t = i * pi / 4; s.tube([(0, 0, z), (cos(t) * r * 0.88, sin(t) * r * 0.88, z)], r * 0.055, "a83a2c", n=6)
        s.ball((0, 0, z * 1.10), (r * 0.20, r * 0.20, 0.04), BRASS, n=10, gloss=0.7)
    s.tube([(0, 0, -0.33), (0, 0, 0.33)], 0.03, DARK, n=6); return s.done()


def carriage(open_=True):
    """An open first-class car of the hill railway: turned posts, a cream clerestory roof, brass rails, curtains tied back."""
    s = Shape()
    s.box((0, 0.56, 0), (4.5, 0.16, 1.10), DARK, "plain", step=0.8); s.box((0, 0.68, 0), (4.7, 0.09, 1.80), "4a3222", "wood", step=0.8)
    for x in (-1.6, 1.6): s.box((x, 0.44, 0), (1.05, 0.12, 0.84), "35302c", "plain")
    for z in (-0.88, 0.88):
        s.box((0, 1.02, z), (4.6, 0.60, 0.05), RED, "plain", step=0.6, gloss=0.35); s.box((0, 1.02, z * 1.035), (4.3, 0.40, 0.012), "8a2a20", "plain", step=0.6, gloss=0.3)
        for y in (0.80, 1.24): s.box((0, y, z * 1.045), (4.3, 0.022, 0.02), BRASS, gloss=0.7, step=0.8)
        for x in np.linspace(-2.15, 2.15, 9): s.box((x, 1.02, z * 1.045), (0.022, 0.44, 0.02), BRASS, gloss=0.7)
        s.box((0, 1.345, z), (4.68, 0.055, 0.12), OAK, "wood", step=0.8); s.tube([(-2.25, 1.50, z), (2.25, 1.50, z)], 0.014, BRASS, n=6, gloss=0.8)
        for x in np.linspace(-2.25, 2.25, 4): s.lathe([(0.050, 0), (0.036, 0.10), (0.050, 0.22), (0.030, 0.42), (0.030, 0.72), (0.048, 0.86), (0.055, 0.96)], OAK, "wood", n=10, p=(x, 1.36, z))
        s.box((0, 2.36, z), (4.74, 0.14, 0.07), OAK, "wood", step=0.7); t = np.linspace(0, 1, 60); s.tube(np.c_[-2.3 + 4.6 * t, 2.27 - 0.045 * np.abs(np.sin(t * pi * 14)), np.full(60, z)], 0.016, CREAM, n=5)
        for x in np.linspace(-2.25, 2.25, 4):  # curtains tied at the posts
            for q in (-1, 1):
                if abs(x + q * 0.2) > 2.3: continue
                u, v = np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 9), indexing="ij"); w = 0.30 * (1 - 0.72 * v ** 0.7) + 0.03; s.grid(np.dstack([x + q * (0.05 + u * w), 2.28 - 0.62 * v, z * 0.97 + 0.02 * np.sin(u * 16)]), "d9b45a", "cloth", tile=1e6)
    for x in (-2.32, 2.32): s.box((x, 1.02, 0), (0.05, 0.62, 1.72), RED, "plain", gloss=0.3); s.box((x * 1.03, 0.60, 0), (0.10, 0.14, 1.3), "a83a2c", "plain")
    t = np.linspace(-1, 1, 17)
    for y, w, h, c, f in ((2.43, 1.12, 0.17, CREAM, False), (2.40, 1.08, 0.17, "c9a877", True), (2.63, 0.50, 0.07, CREAM, False)): s.grid([np.c_[np.full(17, x), y + h * (1 - t * t), t * w] for x in np.linspace(-2.6, 2.6, 7)], c, "plain" if not f else "wood", flip=f, gloss=0.15)
    for z in (-0.5, 0.5): s.box((0, 2.60, z), (5.1, 0.08, 0.03), RED, "plain", step=0.8)
    for x in (-1.1, 0.95): s.box((x, 1.00, -0.45), (0.95, 0.10, 0.55), "6d2a2a", "cloth"); s.box((x, 1.34, -0.74), (0.95, 0.62, 0.06), "7d3232", "cloth"); s.box((x, 0.82, -0.45), (0.9, 0.28, 0.45), OAK, "wood")
    s.lathe([(0.02, 0), (0.09, 0.05), (0.10, 0.15), (0.02, 0.20)], "ffe2a0", n=10, p=(0.0, 2.10, 0.0), glow=0.8); s.tube([(0, 2.28, 0), (0, 2.42, 0)], 0.01, BRASS); s.box((2.55, 0.60, 0), (0.55, 0.06, 0.08), DARK); return s.done()


def engine():
    """A little saddle-tank engine of the line, nose to -x, origin at the middle of the frame on the rail."""
    s = Shape(); a = np.linspace(0, 2 * pi, 41)
    s.box((0, 0.62, 0), (3.5, 0.16, 1.44), DARK, "plain", step=0.6); s.box((0, 0.71, 0), (3.6, 0.03, 1.56), "a83a2c", "plain", step=0.6)
    ring = lambda x, r, y=1.32: np.c_[np.full(41, x), y + np.sin(a) * r, np.cos(a) * r]
    s.grid([ring(x, r) for x, r in ((-1.60, 0.42), (-1.55, 0.47), (0.55, 0.47))], GREEN, "plain", flip=False, gloss=0.55)
    s.grid([ring(x, r) for x, r in ((-1.68, 0.001), (-1.68, 0.36), (-1.62, 0.43), (-1.55, 0.475))], "343230", "plain", flip=False, gloss=0.3)
    s.tube(ring(-1.63, 0.40), 0.025, BRASS, n=7, gloss=0.8)
    for i in range(12): t = i * pi / 6; s.ball((-1.665, 1.32 + 0.31 * sin(t), 0.31 * cos(t)), 0.020, "8f8c86", n=6, gloss=0.6)
    s.box((-1.70, 1.32, 0), (0.03, 0.05, 0.34), "b9b6b0", gloss=0.6)
    for x in (-1.45, -0.98, -0.02, 0.45): s.tube(ring(x, 0.485), 0.018, BRASS, n=6, gloss=0.8)
    # saddle tank: an arch over the boiler, lined in gold
    b = np.linspace(-0.12 * pi, 1.12 * pi, 25); arc = lambda x, r: np.c_[np.full(25, x), 1.34 + np.sin(b) * r * 1.05, np.cos(b) * r]
    s.grid([arc(-0.93, 0.50), arc(-0.93, 0.66), arc(-0.90, 0.68), arc(-0.10, 0.68), arc(-0.07, 0.66), arc(-0.07, 0.50)], "1b573e", "plain", flip=False, gloss=0.6)
    for r_, k in ((0.690, 0.012),):
        for x in (-0.84, -0.16): s.tube(arc(x, r_), k, BRASS, n=5, gloss=0.8)
    for q in (-1, 1): s.box((-0.5, 1.42, q * 0.685), (0.52, 0.20, 0.014), "8f2a22", "plain", gloss=0.4); s.box((-0.5, 1.42, q * 0.690), (0.46, 0.15, 0.014), BRASS, gloss=0.8); s.tube([(-1.5, 1.72, q * 0.36), (0.5, 1.72, q * 0.52)], 0.013, "d8d4cc", n=6, gloss=0.8)
    # chimney with a copper cap, dome, whistle, lamp, bell
    s.lathe([(0.20, 0), (0.15, 0.06), (0.125, 0.16), (0.125, 0.56), (0.15, 0.60)], DARK, "plain", n=20, p=(-1.28, 1.74, 0), gloss=0.3); s.lathe([(0.15, 0), (0.205, 0.05), (0.215, 0.11), (0.17, 0.12), (0.12, 0.02)], "c9743a", "plain", n=20, p=(-1.28, 2.32, 0), gloss=0.8)
    s.lathe([(0.17, 0), (0.18, 0.05), (0.15, 0.12), (0.145, 0.25), (0.10, 0.36), (0.01, 0.40)], BRASS, "plain", n=20, p=(0.16, 1.76, 0), gloss=0.85); s.tube([(0.42, 1.80, 0.12), (0.42, 2.05, 0.12)], 0.02, BRASS, gloss=0.8); s.ball((0.42, 2.07, 0.12), 0.035, BRASS, n=8, gloss=0.8)
    s.lathe([(0.11, 0), (0.13, 0.03), (0.13, 0.20), (0.05, 0.26), (0.03, 0.32)], DARK, "plain", n=14, p=(-1.52, 1.84, 0)); s.ball((-1.66, 1.95, 0), (0.05, 0.085, 0.085), "fff0b8", n=14, glow=1.0); s.tube([(-1.655, 1.95 + 0.095 * np.sin(t), 0.095 * np.cos(t)) for t in np.linspace(0, 2 * pi, 19)], 0.014, BRASS, n=5, gloss=0.8)
    # cab with an arched opening and a curved roof; coal behind
    for q in (-1, 1):
        s.box((1.12, 1.10, q * 0.74), (1.20, 0.86, 0.05), GREEN, "plain", gloss=0.5); s.box((1.12, 1.10, q * 0.770), (0.92, 0.56, 0.012), "1f6148", "plain", gloss=0.5)
        for y in (0.81, 1.39): s.box((1.12, y, q * 0.776), (0.94, 0.02, 0.014), BRASS, gloss=0.8)
        for x in (0.65, 1.59): s.box((x, 1.10, q * 0.776), (0.02, 0.58, 0.014), BRASS, gloss=0.8)
        for x in (0.56, 1.68): s.box((x, 1.95, q * 0.74), (0.075, 0.88, 0.06), GREEN, "plain", gloss=0.5)
        s.box((1.12, 2.36, q * 0.74), (1.2, 0.09, 0.06), GREEN, "plain")
    s.box((0.55, 1.55, 0), (0.06, 1.55, 1.44), GREEN, "plain", gloss=0.4); [s.tube([(0.515, 1.98 + 0.13 * np.sin(t), q * 0.42 + 0.13 * np.cos(t)) for t in np.linspace(0, 2 * pi, 21)], 0.022, BRASS, n=6, gloss=0.8) for q in (-1, 1)]; [s.ball((0.52, 1.98, q * 0.42), (0.012, 0.12, 0.12), "bfe0ea", n=12, glow=0.4, gloss=0.9) for q in (-1, 1)]
    t = np.linspace(-1, 1, 15); s.grid([np.c_[np.full(15, x), 2.42 + 0.20 * (1 - t * t), t * 0.92] for x in np.linspace(0.36, 1.90, 5)], CREAM, "plain", flip=False, gloss=0.2); s.grid([np.c_[np.full(15, x), 2.39 + 0.20 * (1 - t * t), t * 0.90] for x in np.linspace(0.36, 1.90, 5)], "7a6a54", "wood", flip=True)
    g = R(3); [s.ball((g.uniform(1.35, 1.65), 1.50 + 0.10 * g.random(), g.uniform(-0.55, 0.55)), g.uniform(0.05, 0.09), ("1b1a1a", "2a2828")[i % 2], n=6, gloss=0.3) for i in range(40)]
    # buffer beam, cowcatcher, steps, rods' slide
    s.box((-1.80, 0.62, 0), (0.12, 0.30, 1.56), "a83a2c", "plain", gloss=0.4); [s.lathe([(0.05, 0), (0.05, 0.10), (0.10, 0.11), (0.10, 0.14), (0.001, 0.15)], "8f8c86", n=14, p=(-1.86, 0.62, q * 0.52)) for q in (-1, 1)]
    for i in range(9): z = -0.66 + 0.165 * i; s.tube([(-1.84, 0.52, z), (-2.18 + 0.32 * abs(i - 4) / 4, 0.16, z)], 0.020, "c9c2b4", n=6, gloss=0.4)
    for q in (-1, 1): s.box((-1.05, 0.52, q * 0.60), (0.55, 0.26, 0.24), DARK, "plain", gloss=0.4); s.box((1.12, 0.36, q * 0.80), (0.5, 0.04, 0.2), DARK)
    return s.done()


def rod(): s = Shape(); s.box((0, 0, 0), (1.50, 0.075, 0.035), "d3cfc6", gloss=0.8); [s.ball((x, 0, 0), (0.07, 0.07, 0.035), "d3cfc6", n=10, gloss=0.8) for x in (-0.65, 0.65)]; return s.done()


def train():
    return dict(engine=engine(), car=carriage(), w1=wheels(0.21), w2=wheels(0.34), rod=rod())


def run(s, K, x, turn, base=(0, 0.02, -1.6)):
    """Puts the train at x. turn is how far it has rolled, in metres."""
    o = np.asarray(base, float) + (x, 0, 0); s.items += [(K["car"], mat(o)), (K["car"], mat(o + (5.35, 0, 0))), (K["engine"], mat(o + (-4.75, 0, 0)))]
    for c in (0, 5.35):
        for q in (-1.92, -1.28, 1.28, 1.92): s.items.append((K["w1"], mat(o + (c + q, 0.36, 0), 0, 0, turn / 0.21)))
    for q in (-0.75, 0.55): s.items.append((K["w2"], mat(o + (-4.75 + q, 0.49, 0), 0, 0, turn / 0.34)))
    a = turn / 0.34
    for z in (-0.46, 0.46): s.items.append((K["rod"], mat(o + (-4.85 + 0.17 * cos(a), 0.49 + 0.17 * sin(a), z))))


def drops(s, t, n, box, strength=1.0, long=0.24, wide=0.0021, seed=3, near=2.0, c="93a9c8", glow=0.20, slant=0.07):
    """Fine rain that falls. Drops close to the lens are left out, because they look like cuts in the picture."""
    if strength <= 0.02: return
    g = R(seed); x0, x1, y0, y1, z0, z1 = box; n = int(n * min(1, strength)); q = np.c_[g.uniform(x0, x1, n), g.uniform(0, 1, n), g.uniform(z0, z1, n)]; v = g.uniform(7.5, 9.5, n); L = long * g.uniform(0.6, 1.2, n)
    y = y0 + np.mod(q[:, 1] * (y1 - y0) - v * t, y1 - y0); p = np.c_[q[:, 0] - slant * (y - y0), y, q[:, 2]]; e = np.asarray(s.cam[0], float); d = np.linalg.norm(p - e, axis=1); k = d > near; p, L, d = p[k], L[k], d[k]
    r = norm(np.cross(np.subtract(s.cam[1], s.cam[0]), (0, 1, 0))); w = (wide * np.clip(d / 4.5, 0.75, 2.2))[:, None] * r; up = np.c_[-slant * L, L, 0 * L]; m = len(p)
    P = np.stack([p - w, p + w, p + up + w * 0.4, p + up - w * 0.4], 1).reshape(-1, 3); i = np.arange(m)[:, None] * 4; o = Shape(); o.add(P, np.tile((0.0, 1.0, 0.0), (4 * m, 1)), np.zeros((4 * m, 2)), np.r_[i + (0, 1, 2), i + (0, 2, 3)], c, "cloth", glow=glow); z = o.done(); z.shy = True; s.items.append((z, np.eye(4)))


def splashes(s, t, n, box, strength=1.0, c=(0.72, 0.80, 0.94)):
    g = R(int(t * 12) + 5); s.puffs += [((g.uniform(box[0], box[1]), box[2] + 0.03, g.uniform(box[3], box[4])), g.uniform(0.012, 0.035), c, 0.40 * strength) for _ in range(int(n * strength))]


def gaits(body, seat, n=12):
    """The same elephant in the pictures of one step cycle (first list) and shifting its weight (second list)."""
    v0 = body.v; x, y, z = v0[:, 0], v0[:, 1], v0[:, 2]; legs = ((-0.43, 0.90, 0.0), (0.43, 0.54, pi), (-0.43, -1.40, pi * 1.5), (0.43, -1.02, pi * 0.5)); out = ([], [])
    low = (y < 1.45) & (np.abs(x) < 0.72); near = np.stack([np.where((x * a > 0), np.abs(z - b), 9) for a, b, _ in legs]); who = near.argmin(0)
    for kind in (0, 1):
        for i in range(n):
            f = i * 2 * pi / n; v = v0.copy()
            if kind == 0:
                for j, (a, b, ph) in enumerate(legs):
                    m = low & (who == j) & (near[j] < 0.46); u = np.clip(1 - y[m] / 1.45, 0, 1) ** 1.15; v[m, 2] += 0.27 * cos(f + ph) * u; v[m, 1] += 0.13 * max(0, sin(f + ph)) * u
            tr = (z > 1.72) & (y < 2.05) & (np.abs(x) < 0.33); u = np.clip((2.05 - y[tr]) / 1.6, 0, 1) ** 1.3; v[tr, 0] += (0.17 if kind == 0 else 0.12) * sin(f) * u; v[tr, 2] += 0.06 * cos(f) * u
            ear = (np.abs(x) > 0.47) & (z > 0.75) & (z < 1.6) & (y > 1.5); u = np.clip((np.abs(x[ear]) - 0.47) / 0.4, 0, 1); v[ear, 2] += 0.16 * sin(f * (1 if kind == 0 else 2)) * u
            tl = (z < -1.8) & (y < 2.0); v[tl, 0] += 0.12 * sin(f) * np.clip((2.0 - y[tl]), 0, 1)
            q = Solid(v, body.f.copy()); q.seat = seat; out[kind].append(q)
    return out
