"""The first ten seconds: the empty bier at Darjeeling, then the elephant at Bhawal."""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent)]
import things as T
import places as L
from things import np, pi, sin, cos, Shape, Solid, mat, lin, norm, ss, land, fbm
from dataclasses import replace
import cast
from stickman import stick
from stickman.camera import twin
from stickman.film import keep
from stickman.render import Set, NIGHT, GOLDEN, seen
from stickman.stage import Stage

P = stick.Pose
HERE = [Path(T.__file__), Path(land.__file__), Path(L.__file__)]
STORM = replace(NIGHT, sun=(-0.50, 0.52, 0.30), sun_color=(0.42, 0.56, 0.98), sky_color=(0.13, 0.18, 0.40), bounce=(0.06, 0.07, 0.13), fog=(0.075, 0.105, 0.20), fog_density=0.0058, exposure=1.30,
                sky_horizon=(0.26, 0.33, 0.52), sky_zenith=(0.04, 0.06, 0.16), cloud=0.72, cloud_lit=(0.42, 0.49, 0.68), cloud_shade=(0.09, 0.11, 0.22), card_sun=(0.70, 0.75, 0.98), card_shade=(0.50, 0.53, 0.78), bloom=0.8)
DUSK = replace(GOLDEN, sun=(-0.62, 0.24, 0.62), sun_color=(4.3, 2.05, 0.86), sky_color=(0.52, 0.46, 0.66), bounce=(0.46, 0.30, 0.26), fog=(0.92, 0.55, 0.42), fog_density=0.0052, exposure=0.98, sky_horizon=(1.0, 0.60, 0.36), sky_zenith=(0.23, 0.28, 0.58),
               sky_glow=(0.9, 0.38, 0.12), cloud=0.6, cloud_lit=(1.0, 0.68, 0.50), cloud_shade=(0.50, 0.38, 0.55), card_sun=(1.05, 0.93, 0.80), card_shade=(0.80, 0.70, 0.80), glow=0.8, bloom=0.5)


# ---- Darjeeling, May 1909, after the storm ------------------------------------------------------------------------
def hill(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float)
    d = np.hypot(x, z * 1.05)
    w = -0.45 * x - 0.89 * z  # towards the valley and the town
    up = ss(5, 34, 0.80 * x - 0.35 * z) * 15 * (1 + 0.20 * fbm(x, z, 0.12, 3))
    down = ss(7.0, 40, w - 0.35 * np.maximum(x, 0)) * -26
    return (up + down + 0.35 * fbm(x, z, 0.35, 5)) * ss(4.2, 8.5, d) + 0.035 * fbm(x, z, 1.6, 7) * ss(1.5, 3, d)


def darjeeling():
    s, g = Shape(), T.R(8)
    ax = np.r_[np.arange(-150, -24, 5.0), np.arange(-24, 24, 0.42), np.arange(24, 151, 5.0)]
    X, Z = np.meshgrid(ax, ax, indexing="ij"); Y = hill(X, Z); k = len(s.v)
    s.grid(np.dstack([X, Y, Z]), "ffffff", "grass", tile=2.0, flip=True)
    d = np.hypot(X, Z * 1.05); m = ss(6.2, 3.6, d + 0.9 * fbm(X, Z, 0.9, 4))[..., None]; v = (0.5 + 0.5 * fbm(X, Z, 0.5, 9))[..., None]
    C = (lin("33492c") * (1 - v) + lin("4c6336") * v) * (1 - m) + (lin("4b3d31") * (1 - v) + lin("6a5745") * v) * m
    s.v[k][:, 8:11] = C.reshape(-1, 3); s.v[k][:, 12] = np.where(m.ravel() > 0.5, 12.0, 15.0)
    wet = m.ravel() * (0.25 + 0.6 * ss(0.25, 0.75, fbm(X, Z, 1.3, 11)).ravel()); s.v[k][:, 13] = wet
    for a, b, r in ((1.9, 1.7, 0.55), (-2.2, 1.0, 0.62), (0.4, 2.7, 0.42), (2.8, -1.4, 0.5), (-0.9, 3.4, 0.5)):  # puddles
        w = np.linspace(0, 2 * pi, 41)[:-1]; q = r * (1 + 0.18 * np.sin(w * 3 + a) + 0.10 * np.sin(w * 5 + b))
        s.add(np.r_[[(a, 0.028, b)], np.c_[a + np.cos(w) * q * 1.4, np.full(40, 0.028), b + np.sin(w) * q]], [(0, 1, 0)] * 41, np.zeros((41, 2)), [(0, i, i % 40 + 1) for i in range(1, 41)], "1b222b", "plain", gloss=0.95)
    T.pyre(s)
    for i in range(70):  # stones and grass at the edge of the clearing
        a, r = g.uniform(0, 2 * pi), g.uniform(4.3, 9); p = (cos(a) * r, 0, sin(a) * r)
        if p[2] > 3.2 and abs(p[0]) < 6: continue
        y = float(hill(p[0], p[2]))
        if i % 3 == 0: land.tile(s, land.boulder(i % 4), np.array([(p[0], y, p[2])]), np.array([[g.uniform(0.15, 0.55)]]), np.array([a]), np.array([(0.55, 0.6, 0.62)]))
        else: land.cards(s, (p[0], y + 0.16, p[2]), (0.26, 0.20, 0.26), 14, "4f7a3a", i, 0.36)
    # tall dhupi trees round the clearing, thick up the slope
    n = 520; r_ = 8.5 + 60 * g.random(n) ** 1.2; a = g.uniform(0, 2 * pi, n); x, z = np.cos(a) * r_, np.sin(a) * r_
    w = -0.45 * x - 0.89 * z; e = np.abs(0.89 * x - 0.45 * z)  # an open view over the valley
    ok = ~((z > 1.0) & (np.abs(x) < z * 0.95 + 3)) & ~((w > 0) & (e < 2.6 + 0.24 * w)); x, z = x[ok], z[ok]; u = g.random(len(x))
    for q in range(4):
        i = np.arange(len(x)) % 4 == q; land.tile(s, land.pine(q), np.c_[x, hill(x, z) - 0.2, z][i], np.c_[0.95 + 0.6 * u, 2.0 + 1.5 * u, 0.95 + 0.6 * u][i], 6 * u[i], (np.c_[0.55 + 0.3 * u, 0.62 + 0.25 * u, 0.62 + 0.25 * u])[i])
    L.across(s, 0.45, 0.893, True)  # the town over the valley, and Kanchenjunga
    return s.done()


# ---- Bhawal, 12 April 1921, six in the evening --------------------------------------------------------------------
def bhawal():
    s, g = Shape(), T.R(4)
    ax, az = np.r_[np.arange(-110, -16, 5.0), np.arange(-16, 16.1, 0.5), np.arange(20, 111, 5.0)], np.r_[np.arange(-120, -36, 5.0), np.arange(-36, 26, 0.6), np.arange(26, 60, 4)]
    X, Z = np.meshgrid(ax, az, indexing="ij"); k = len(s.v); s.grid(np.dstack([X, 0.03 * fbm(X, Z, 0.8, 3), Z]), "ffffff", "grass", tile=2.0, flip=True)
    m = ss(3.3, 2.2, np.abs(X - 0.5 * np.sin(Z * 0.12)) + 0.5 * fbm(X, Z, 0.7, 5))[..., None]; v = (0.5 + 0.5 * fbm(X, Z, 0.3, 9))[..., None]
    s.v[k][:, 8:11] = ((lin("60843a") * (1 - v) + lin("8a9a48") * v) * (1 - m) + (lin("a27e55") * (1 - v) + lin("c09a6c") * v) * m).reshape(-1, 3); s.v[k][:, 12] = np.where(m.ravel() > 0.5, 12.0, 15.0)
    T.palace(s)
    xy = [(x, z) for x, z in np.c_[g.uniform(-60, 60, 90), g.uniform(-64, 6, 90)] if (abs(x) > 15 and z > -40) or abs(x) > 41]
    for i, (x, z) in enumerate(xy[:44]):
        if i % 3 == 0: v_ = T.coconut(i); land.tile(s, v_, np.array([(x, 0, z)]), np.ones((1, 1)), np.array([i * 1.0]), np.ones((1, 3)))
        else: land.tile(s, land.oak(1, i % 5), np.array([(x, 0, z)]), np.array([[g.uniform(2.1, 3.3)]]), np.array([i * 1.3]), np.array([(0.95, 0.95, 0.8)]))
    return s.done()


def load(place):
    if place == "darjeeling":
        w = keep("bhawal-darjeeling", darjeeling, *HERE); st = Set(w, STORM, centre=(0, 2, -2), radius=30.0, probe=(0, 2.0, 3.5))
        return dict(place=place, world=st, torch=T.torch(), bier=L.empty_bier())
    w = keep("bhawal-field", bhawal, *HERE); e = keep("bhawal-elephant", T.elephant, HERE[0])[0]
    return dict(place=place, world=Set(w, DUSK, centre=(0, 4, -16), radius=46.0, probe=(0, 3, 3)), torch=T.torch(), elephant=e)


def world(kit, t):
    return kit["world"]


def hand(cam, who, at, h):
    """Where a hand of a drawing is in the world."""
    f = np.subtract(cam[1], cam[0]).astype(float); r = norm(np.cross(f, (0, 1, 0))); z = stick.CAST[who].size
    h = np.array(h, float); l = np.hypot(*h); h *= min(1, 0.80 / l)
    return np.asarray(at, float) + r * h[0] * z + np.array((0, (stick.HIP + stick.TORSO * 0.8 + h[1]) * z, 0)) - norm(f) * 0.05


def flame(s, kit, at, t, k=0.42, seed=0, tilt=0.0, lamp=(5.2, 2.3, 0.75), reach=7.0):
    s.items.append((kit["torch"], mat(at, 0, 0, tilt)))
    p = np.asarray(at) + (-sin(tilt) * 0.44, 0.44, 0); s.puffs += T.fire(p, t, k, seed); s.lamps.append((tuple(p + (0, 0.25, 0.12)), lamp, reach)); return p


FLAME_A, FLAME_B = [None], [None]
BEARER = (-0.55, 0.0, -0.98)


def cam_a(t):
    k = float(np.clip(t / 2.6, 0, 1)); q = k * k * (3 - 2 * k); a = np.radians(32 - 14 * q)
    aim = np.array((-0.05, 1.32, -0.35)) * (1 - q) + np.array((-0.50, 1.72, -0.70)) * q; d = 4.7 - 1.75 * q
    return tuple(aim + np.array((sin(a) * d, 1.25 - 0.72 * q, cos(a) * d))), tuple(aim), 50.0


def torch_a(cam): return hand(cam, "mashalchi", BEARER, (-0.44, 0.12))


def darj(kit, t):
    cam = cam_a(t); s = Stage(cam, t); s.lamps = []
    u = float(ss(0.75, 1.35, t))
    hs = (0.42 + 0.06 * u, -0.10 + 0.46 * u)
    pose = P(turn=0.30 - 0.1 * u, hl=(-0.44, 0.12), hr=hs, eyes="wide", mouth=("m" if u < 0.4 else "o"), brow=0.6 + 0.3 * u, lift=0.4 + 0.6 * u, gaze=(0.5, -0.8 + 0.5 * u), lids=0.0, sweat=u, lean=-0.05 * u)
    s.person("mashalchi", pose, BEARER)
    h = hand(cam, "mashalchi", BEARER, hs)
    s.items += [(T.cloth(u, h, T.PYRE + 0.03), np.eye(4)), (kit["bier"], mat((0, T.PYRE + 0.03, 0)))]
    flame(s, kit, torch_a(cam), t, 0.46, 1, lamp=(3.4, 1.85, 0.80), reach=8.5)
    lk = P(turn=0.35, eyes="wide", mouth="o" if u > 0.6 else "flat", lift=0.9 * u, brow=0.8, gaze=(0.4, -0.6), lids=0.0)
    s.person("porter", replace(lk, turn=0.5, hr=(0.40, -0.34), prop="lantern"), (-1.95, 0, -1.75)); s.lamps.append(((-1.60, 0.75, -1.35), (1.6, 0.85, 0.3), 4.0))
    s.person("doctor", replace(lk, turn=-0.2, hl=(-0.12, 0.10), hr=(0.13, 0.10) if u > 0.6 else (0.28, -0.42)), (0.75, 0, -1.95))
    s.person("satyendra", replace(lk, turn=-0.45, hr=(0.30, -0.40)), (1.85, 0, -1.35))
    g = T.R(3); o = Shape()  # the last drizzle, lit by the fire
    for i in range(240):
        p = np.array((g.uniform(-4, 4), (g.uniform(0, 6) - t * 7) % 6, g.uniform(-6, 3.0))); o.tube([p, p + (0.012, 0.17, 0)], 0.0024, "a9bfe0", n=3, glow=0.35)
    s.items.append((o.done(), np.eye(4)))
    for i in range(20): s.puffs.append(((g.uniform(-26, 12), g.uniform(-1, 3.5), g.uniform(-34, -10)), g.uniform(3, 7), (0.30, 0.38, 0.56), 0.13))
    return s


ELE = (0.0, 0.0, -5.5); YAW = 0.30
SEAT = 2.92
HOLDER = (-1.0, 0.0, 1.5)


def torch_b(cam): return hand(cam, "villager2", HOLDER, (0.30, 0.42))


for n_, r_ in {"villager2": dict(like="villager", skin="a86f45", wear="genji", top="e9e0c8", style="short", scarf="b8452f"), "villager3": dict(like="proja", top="cfd8d2", low_color="7a3b4c", beard="moustache", beard_color="2b2322", hair="17110f", style="short", scarf=""), "villager4": dict(like="villager", skin="8a5a3a", scarf="3f7a5a", style="messy"),
               "villager5": dict(like="chacha", top="d9e0e6", belly=1.05, skin="c08a5c"), "bou": dict(skin="c08a5e", hair="1d1512", style="bun", wear="saree", top="1f7a6a", low_color="e8b23c", trim="1f7a6a", hat_color="e8b23c", lashes=True, lips="a83c40", size=0.92, extra=["ghomta", "tip"]), "khoka": dict(skin="b07a4e", hair="17110f", style="spiky", wear="bare", low="dhuti", low_color="e6dcc2", low_line="8e1f2f", size=0.70),
               "bou2": dict(skin="b67c50", hair="1d1512", style="bun", wear="saree", top="8e2f5a", low_color="dfe3ea", trim="8e2f5a", hat_color="dfe3ea", lashes=True, lips="a83c40", size=0.93, extra=["ghomta", "tip"])}.items():
    stick.CAST[n_] = stick.look(n_, dict(r_))
FOLK = ("villager", "bou", "villager3", "villager2", "proja", "bou2", "villager4", "khoka", "villager5")


def crowd(s, cam, t, mood, away=()):
    g = T.R(12); tgt = np.array(ELE)
    spots = []
    for side in (-1, 1):
        for row in range(5):
            for i in range(13): spots.append((side * (3.0 + 0.95 * row + g.uniform(-0.2, 0.2) + (0.5 if i > 9 else 0)), -13.0 + 1.12 * i + 0.5 * (row % 2) + g.uniform(-0.2, 0.2)))
    for i in range(70): spots.append((g.uniform(-4.0, 7.0), -9.6 - g.uniform(0, 7.5)))
    order = sorted((i for i in range(len(spots)) if i not in away), key=lambda i: -np.linalg.norm(np.subtract((spots[i][0], 0, spots[i][1]), cam[0]) * (1, 0, 1)))  # drawn from far to near, but everyone keeps his number and so his face
    r = norm(np.cross(np.subtract(cam[1], cam[0]), (0, 1, 0)))
    for j in order:
        x, z = spots[j]
        q = T.R(j * 7 + int(abs(x) * 100)); who = FOLK[int(q.integers(len(FOLK)))]; dv = np.array((ELE[0] - x, 0, ELE[2] - z)); tn = float(np.clip(norm(dv) @ r, -1, 1)) * 0.7
        if mood == "cheer": ps = P(turn=tn, nod=0.5, hl=(-0.34, 0.50) if j % 3 else (-0.28, -0.46), hr=(0.34, 0.50) if j % 2 else (0.30, -0.44), eyes="happy" if j % 4 == 0 else "dot", mouth=("grin", "shout", "o", "smile")[j % 4], lift=0.5)
        else: ps = P(turn=tn, nod=0.7, gaze=(tn, 0.6), eyes="wide" if j % 3 == 0 else "dot", mouth=("flat", "o", "m", "flat")[j % 4], lift=0.6, brow=0.4, hl=(-0.12, -0.02) if j % 5 == 0 else (-0.27, -0.48), hr=(0.13, -0.02) if j % 5 == 0 else (0.28, -0.47))
        s.person(who, ps, (x, 0, z), name=f"{who}{j}")


def cam_b(t):
    """Begins with the torch where it was at Darjeeling."""
    if FLAME_A[0] is None:
        c = cam_a(2.6); FLAME_A[0] = torch_a(c) + (0, 0.6, 0)
    a = cam_a(2.6); base = np.array(HOLDER) + (0.35, 1.103 + 0.42 + 0.6, 0.0)
    for _ in range(3):
        e0, a0, f0 = twin(a, FLAME_A[0], base, -20); base = torch_b((e0, a0, f0)) + (0, 0.6, 0)
    KEY = [(2.6, e0, a0, f0), (4.6, (0.55, 1.75, 2.5), (0.0, 2.35, -5.0), 50), (6.4, (2.5, 1.35, 1.0), (0.05, 2.75, -5.3), 50), (8.4, (4.5, 5.2, 2.6), (0.0, 1.95, -5.4), 50), (10.6, (1.75, 3.95, -2.15), (0.10, 3.86, -5.7), 40)]
    from scipy.interpolate import PchipInterpolator
    T_ = [k[0] for k in KEY]; q = PchipInterpolator(T_, [np.r_[k[1], k[2], k[3]] for k in KEY])(np.clip(t, 2.6, 10.6)); return tuple(q[:3]), tuple(q[3:6]), float(q[6])


def bhaw(kit, t):
    cam = cam_b(t); s = Stage(cam, t); s.lamps = []
    m = mat(ELE, YAW); s.items.append((kit["elephant"], m)); s.shades.append(((ELE[0], 0.02, ELE[2]), 1.0, 2.2, YAW, 0.75))
    top = (m @ (0, kit["elephant"].seat, -0.22, 1))[:3]
    quiet = t > 7.4; r = norm(np.cross(np.subtract(cam[1], cam[0]), (0, 1, 0)))
    sit = P(y=-0.52, turn=0.12 if t < 9 else 0.0, hl=(-0.20, -0.47), hr=(0.20, -0.47), fl=(-0.04, 0.10), fr=(0.04, 0.10), lids=0.10 if t < 9.6 else 0.02, gaze=(0, 0.1), mouth="flat")
    s.person("sannyasi", sit, top + (0, 0.02, 0), shadow=True, contact=0.3)
    ph = (m @ (-1.25, 0, 0.95, 1))[:3]; s.person("mahut", P(turn=0.35, hr=(0.42, -0.10), prop="lathi", mouth="smile" if not quiet else "flat"), tuple(ph * (1, 0, 1)))
    if t < 4.8:
        s.person("villager2", P(turn=0.4, hr=(0.30, 0.42), hl=(-0.28, -0.46), mouth="grin" if not quiet else "o", nod=0.5), HOLDER)
        flame(s, kit, torch_b(cam), t, 0.46, 1, lamp=(5.0, 2.2, 0.7), reach=7)
    s.person("proja", P(turn=-0.55, nod=0.9, hr=(0.42, -0.30), prop="lathi", hl=(-0.46, 0.36), mouth="a", brow=-0.4, lift=0.4) if quiet else P(turn=-0.5, nod=0.7, hr=(0.42, -0.30), prop="lathi", mouth="o", eyes="wide"), (2.25, 0, -3.75))
    for i, (x, z) in enumerate(((-2.7, -7.6), (2.9, -7.2), (3.2, -4.0))):
        s.person("villager4", P(turn=-0.4 if x > 0 else 0.4, hr=(0.32, 0.40), nod=0.5, mouth="flat"), (x, 0, z), name=f"t{i}"); flame(s, kit, hand(cam, "villager4", (x, 0, z), (0.32, 0.40)), t, 0.44, i + 3, lamp=(3.6, 1.6, 0.5), reach=6)
    crowd(s, cam, t, "quiet" if quiet else "cheer")
    s.lamps = s.lamps[:4]
    return s


WORDS = [(0.0, "চিতায় আগুন"), (0.9, "দেওয়ার আগেই"), (1.5, "লাশটা উধাও!"), (2.6, "বারো বছর পর"), (4.0, "একজন এসে"), (5.0, "দাবি করল,"), (6.0, "সে-ই সেই লাশ!"), (7.4, "প্রমাণ করতে হলে"), (8.8, "দিতে হবে"), (9.8, "একটা প্রশ্নের উত্তর।")]


def frame(kit, t):
    s = darj(kit, t) if kit["place"] == "darjeeling" else bhaw(kit, t)
    F = s.frame(WORDS, 11.0, lens=0.10, low=0.80); F.lamps = s.lamps; return F
