"""ভাওয়ালের মৃত রাজকুমার. One camera from the first second to the last; a place changes only round someone or something that stays."""
import sys, json
from pathlib import Path
H_ = Path(__file__).resolve().parent
sys.path[:0] = [str(H_)]
import os
if not (H_ / "../../../stickman").exists() and "PYTHONPATH" not in os.environ: raise SystemExit("run it from the repository")
if (H_ / "../../../stickman").exists(): sys.path[:0] = [str(H_.parents[2])]
from functools import lru_cache
from dataclasses import fields
import shots2 as Q
from shots2 import K, T, L, np, pi, sin, cos, Shape, mat, lin, norm, ss, replace, stick, keep, Set, Stage, P, hand, Card, R, lettering
import toy
from stickman.camera import Path as Fly, twin, even
from stickman.render import look as view_

SECONDS = 103.2
if stick.draw.cache_info().maxsize < 500: stick.draw = lru_cache(maxsize=700)(stick.draw.__wrapped__)
LIPS = json.loads((H_ / "lips.json").read_text())
CUT = dict(field=3.55, rail=11.22, room=16.74, shoshan=20.18, morning=34.56, river=41.32, joydebpur=51.55, dhaka=78.12, kolkata=85.42, london=86.36, temple=88.95, pyre=93.72)
LEGS = [(0.0, "night"), *((v, k, "match") for k, v in CUT.items())]
P0 = P()
E_ = lambda t, a, b: float(ss(a, b, t))


def mood(a, b, u):
    """From one light into another, in small steps so that few skies have to be painted. The sun stays where it is."""
    u = round(float(np.clip(u, 0, 1)) * 14) / 14
    if u == 0: return a
    m = lambda x, y: tuple(float(p + (q - p) * u) for p, q in zip(x, y)) if isinstance(x, tuple) else float(x + (y - x) * u)
    return replace(a, **{f.name: m(getattr(a, f.name), getattr(b, f.name)) for f in fields(a) if f.name != "sun"})


def go(t, *keys):
    """Place and speed of someone who walks through (second, place)."""
    ts = [k[0] for k in keys]; ps = np.array([k[1] for k in keys], float); f = lambda x: np.array([np.interp(x, ts, ps[:, i]) for i in range(3)]); q = lambda x: sum(f(x + d) for d in (-0.12, -0.06, 0, 0.06, 0.12)) / 5
    return q(t), (q(t + 0.04) - q(t - 0.04)) / 0.08


def actor(s, who, t, pose, *keys, name=None, lips=None, face=None, **kw):
    """Walks while the place changes, otherwise stands in the given pose."""
    p, v = go(t, *keys); sp = float(np.hypot(v[0], v[2]))
    if sp > 0.18:
        r = norm(np.cross(np.subtract(s.cam[1], s.cam[0]), (0, 1, 0))); side = float(v @ r) / sp; rate = float(np.clip(sp / 0.62, 1.3, 3.2)); w = stick.walk(s.h, pose, rate=rate, stride=0.30, turn=(0.75 if abs(side) > 0.5 else 0.30) * (1 if side >= 0 else -1))
        d = {}
        if pose.prop or kw.pop("hold", False): d.update(hl=pose.hl, hr=pose.hr)
        pose = replace(w, **d)
    else: kw.pop("hold", None)
    s.person(who, pose, tuple(p), lips=lips, name=name or who, **kw); return p


def lips(who, t):
    a = LIPS.get(who)
    if not a: return None
    i = int(round((t - a["at"]) * 30)); return tuple(a["lips"][i]) if 0 <= i < len(a["lips"]) and a["lips"][i] else None


SH = lambda who, y, at: np.asarray(at, float) + (0, (stick.HIP + stick.TORSO * 0.8 + y) * stick.CAST[who].size, 0)


def chain(prev, T_, here, there, turn=0.0, span=(-0.55, -0.28, 0.0, 0.30)):
    """The first keys of a new place: the old camera, seen from the new place."""
    return [(T_ + d, *twin(prev(T_ + d), here, there, turn)) for d in span]


def smoke(s, p, t, h=9, n=46, seed=6, c=(0.42, 0.41, 0.44), a=0.20, drift=(1.6, 0, -0.5), fast=0.10):
    g = R(seed)
    for i in range(n):
        u = (i / n + g.random() / n + t * fast) % 1; s.puffs.append((tuple(np.asarray(p) + np.asarray(drift) * u * u * 2 + (g.normal(0, 0.25 + 0.6 * u), u * h, g.normal(0, 0.2 + 0.5 * u))), 0.35 + 1.35 * u, tuple(np.asarray(c) * (0.75 + 0.45 * u)), a * (1 - u * 0.75) * min(1, u * 9)))


def wisp(s, p, t, n=16, a=0.35, c=(0.75, 0.78, 0.86), r=0.028, h=0.06):
    for i in range(n): s.puffs.append(((p[0] + 0.03 * sin(i * 0.8 - t * 3), p[1] + h * i, p[2]), r + r * 0.22 * i, c, a * (1 - i / n)))


WHITE = [("bier", 0.0), ("white", 0.10)]
def carry(s, kit, m, what): s.items += [(kit["bier"], m), (kit[what], m @ mat((0, 0.10, 0)))]


def clear(path, a, b, spots, near=1.9):
    """Numbers of the places the camera comes too near to. They stay empty for the whole scene, so that nobody appears or vanishes."""
    e = np.array([path(t)[0] for t in np.arange(a, b, 0.1)]); return frozenset(i for i, (x, z) in enumerate(spots) if np.linalg.norm(e - (x, 1.2, z), axis=1).min() < near)


def ring(s, who, spots, pose, tgt, seed=0, away=()):
    """People in a crowd. Everyone keeps his number, and with it his face, his clothes and his pose, wherever the camera goes."""
    r = norm(np.cross(np.subtract(s.cam[1], s.cam[0]), (0, 1, 0))); e = np.asarray(s.cam[0]) * (1, 0, 1)
    for j in sorted((i for i in range(len(spots)) if i not in away), key=lambda i: -np.linalg.norm((spots[i][0], 0, spots[i][1]) - e)):
        x, z = spots[j]; w = who[int(R(j * 13 + seed).integers(len(who)))]; d = np.array((tgt[0] - x, 0, tgt[1] - z)); s.person(w, pose(j, float(np.clip(norm(d) @ r, -1, 1)) * 0.75), (x, 0, z), name=f"{w}{j}{seed}")


def crowd_spots():
    """The places of hook.crowd, in the same order."""
    g = R(12); out = []
    for side in (-1, 1):
        for row in range(5):
            for i in range(13): out.append((side * (3.0 + 0.95 * row + g.uniform(-0.2, 0.2) + (0.5 if i > 9 else 0)), -13.0 + 1.12 * i + 0.5 * (row % 2) + g.uniform(-0.2, 0.2)))
    for i in range(70): out.append((g.uniform(-4.0, 7.0), -9.6 - g.uniform(0, 7.5)))
    return out


@lru_cache(8)
def away(which):
    return {"field": lambda: clear(_field(), 3.3, 11.5, crowd_spots()), "joy": lambda: clear(_joy(), 51.3, 78.4, SPOT), "jury": lambda: clear(_dhaka(), 77.9, 85.7, JR), "queue": lambda: clear(_dhaka(), 77.9, 85.7, QUEUE, 1.5)}[which]()


# ---- 1  the burning ground, 1909 ----------------------------------------------------------------------------------
def cam_night(t): return K.cam_a(max(0, t) * 2.6 / 3.55)


def night(kit, t):
    cam = cam_night(t); s = Stage(cam, t); s.lamps = []; u = E_(t, 1.25, 2.15)
    hs = (0.42 + 0.06 * u, -0.10 + 0.46 * u); shock = E_(t, 1.7, 2.3)
    s.person("mashalchi", P(turn=0.30 - 0.1 * u, hl=(-0.44, 0.12 - 0.10 * E_(t, 0.0, 0.7) * (1 - u)), hr=hs, eyes="wide", mouth="m" if shock < 0.4 else "o", brow=0.6 + 0.3 * u, lift=0.4 + 0.6 * u, gaze=(0.5, -0.8 + 0.5 * u), lids=0.0, sweat=shock, lean=-0.05 * u), K.BEARER)
    h = hand(cam, "mashalchi", K.BEARER, hs); s.items += [(T.cloth(round(u, 2), h, T.PYRE + 0.03), np.eye(4)), (kit["bier"], mat((0, T.PYRE + 0.03, 0)))]
    f = torch_night(cam) if t > 2.2 else hand(cam, "mashalchi", K.BEARER, (-0.44, 0.12 - 0.10 * E_(t, 0.0, 0.7) * (1 - u))); K.flame(s, kit, f, t, 0.46, 1, lamp=(3.4, 1.85, 0.80), reach=8.5)
    lk = P(turn=0.35, eyes="wide", mouth="o" if shock > 0.6 else "flat", lift=0.9 * shock, brow=0.8, gaze=(0.4, -0.6), lids=0.0)
    s.person("porter", replace(lk, turn=0.5, hr=(0.40, -0.34), prop="lantern"), (-1.95, 0, -1.75)); s.lamps.append(((-1.60, 0.75, -1.35), (1.6, 0.85, 0.3), 4.0))
    s.person("doctor", replace(lk, turn=-0.2, hl=(-0.12 - 0.15 * (1 - shock), 0.10 - 0.5 * (1 - shock)), hr=(0.28 - 0.15 * shock, -0.42 + 0.52 * shock)), (0.75, 0, -1.95)); s.person("satyendra", replace(lk, turn=-0.45, hr=(0.30, -0.40)), (1.85, 0, -1.35))
    for i in range(20): g = R(i + 40); s.puffs.append(((g.uniform(-26, 12) + 0.25 * t, g.uniform(-1, 3.5), g.uniform(-34, -10)), g.uniform(3, 7), (0.30, 0.38, 0.56), 0.13))
    return s


def torch_night(cam): return hand(cam, "mashalchi", K.BEARER, (-0.44, 0.12))


# ---- 2  Bhawal, twelve years later --------------------------------------------------------------------------------
@lru_cache(1)
def _field():
    a = cam_night(3.55); FA = torch_night(a) + (0, 0.6, 0); base = np.array(K.HOLDER) + (0.35, 1.103 + 0.42 + 0.6, 0.0)
    for _ in range(3): v = twin(a, FA, base, -20); base = K.torch_b(v) + (0, 0.6, 0)
    return Fly(*chain(cam_night, 3.55, FA, base, -20, (-0.4, 0, 0.12)), (5.15, (0.55, 1.75, 2.5), (0.0, 2.45, -5.0), 50), (6.9, (2.4, 1.45, 1.0), (0.05, 2.80, -5.3), 50), (8.9, (4.1, 4.5, 2.2), (0.0, 2.05, -5.4), 50), (10.6, (2.1, 4.0, -1.5), (0.10, 3.80, -5.7), 42), (11.9, (1.45, 3.92, -2.3), (0.10, 3.88, -5.7), 40))


def field(kit, t):
    cam = _field()(t); s = Stage(cam, t); s.lamps = []; E = kit["still"][int(t * 6) % 12]
    m = mat(K.ELE, K.YAW); s.items.append((E, m)); s.shades.append(((K.ELE[0], 0.02, K.ELE[2]), 1.0, 2.2, K.YAW, 0.75)); quiet = t > 7.9; ask = E_(t, 8.0, 8.4)
    s.person("sannyasi", SIT_E, yogi_field(kit), shadow=True, contact=0.3, name="hero")
    ph = (m @ (-1.25, 0, 0.95, 1))[:3]; s.person("mahut", P(turn=0.35, hr=(0.42, -0.10), prop="lathi", mouth="flat" if quiet else "smile"), tuple(ph * (1, 0, 1)))
    if t < 5.6: s.person("villager2", P(turn=0.4, hr=(0.30, 0.42), hl=(-0.28, -0.46), mouth="grin", nod=0.5), K.HOLDER); K.flame(s, kit, K.torch_b(cam), t, 0.46, 1, lamp=(5.0, 2.2, 0.7), reach=7)
    s.person("proja", stick.act(t, (0, P(turn=-0.5, nod=0.7, hr=(0.42, -0.30), prop="lathi", mouth="o", eyes="wide")), (8.0, P(turn=-0.55, nod=0.9, hr=(0.42, -0.30), prop="lathi", hl=(-0.46, 0.36), mouth="o", brow=-0.4, lift=0.4))), (2.25, 0, -3.75))
    for i, (x, z) in enumerate(((-2.7, -7.6), (2.9, -7.2), (3.2, -4.0))): s.person("villager4", P(turn=-0.4 if x > 0 else 0.4, hr=(0.32, 0.40), nod=0.5, mouth="flat"), (x, 0, z), name=f"t{i}"); K.flame(s, kit, hand(cam, "villager4", (x, 0, z), (0.32, 0.40)), t, 0.44, i + 3, lamp=(3.6, 1.6, 0.5), reach=6)
    K.crowd(s, cam, t, "quiet" if quiet else "cheer", away("field")); return s


SIT_E = P(y=-0.52, turn=0.0, hl=(-0.20, -0.47), hr=(0.20, -0.47), fl=(-0.04, 0.10), fr=(0.04, 0.10), lids=0.04, mouth="flat")
def yogi_field(kit=None): return (mat(K.ELE, K.YAW) @ (0, SEAT, -0.22, 1))[:3] + (0, 0.02, 0)
SEAT = 3.020674157303371


# ---- 3  the hill railway ------------------------------------------------------------------------------------------
def roll(t): return 4.2 - 1.55 * (t - 11.0)  # the train runs towards -x
PR_T = (-0.56, 0.70, -1.72)
SICK = P(y=-0.38, turn=-0.05, lean=-0.04, roll=-0.06, mouth="sad", brow=1.0, lids=0.42, hl=(-0.05, -0.28), hr=(0.10, -0.24), sweat=0.6)


@lru_cache(1)
def _rail():
    c = chain(_field(), CUT["rail"], SH("sannyasi", -0.52, yogi_field()), SH("prince", -0.38, PR_T), -14)
    return Fly(*c, (13.45, (-8.7, 2.75, 6.1), (-3.75, 1.95, -1.6), 58), (14.35, (-7.6, 2.60, 6.3), (-3.3, 2.0, -1.6), 58), (16.05, (0.25, 2.15, 2.0), (-0.45, 1.92, -1.7), 46), (17.4, (0.30, 2.05, 1.5), (-0.52, 1.88, -1.7), 44))


def cam_rail(t): e, a, f = _rail()(t); d = np.array((roll(t), 0, 0)); return tuple(e + d), tuple(a + d), f


def rail(kit, t):
    cam = cam_rail(t); s = Stage(cam, t); s.lamps = []; x = roll(t); d = np.array((x, 0, 0)); rock = 0.012 * sin(t * 7); toy.run(s, kit, x, 1.55 * t)
    q = lambda w, p, at, **k: s.person(w, replace(p, roll=p.roll + rock), tuple(d + at), shadow=False, **k)
    q("wife", P(y=-0.38, turn=-0.55, mouth="sad", brow=0.9, hl=(-0.30, -0.18), hr=(0.12, -0.35)), (0.60, 0.70, -1.75)); q("prince", replace(SICK, nod=-0.15 * E_(t, 13.2, 13.8)), PR_T, name="hero"); q("doctor", P(y=-0.38, turn=0.5, mouth="flat", brow=0.7), (-1.35, 0.70, -1.78)); q("satyendra", P(y=-0.38, turn=-0.3, mouth="flat"), (1.75, 0.70, -1.82))
    q("mashalchi2", P(turn=-0.5, hl=(-0.30, -0.10), mouth="flat"), (-3.62, 0.70, -1.62)); q("porter2", P(y=-0.38, turn=-0.4, mouth="flat"), (4.4, 0.70, -1.75)); q("bou", P(y=-0.38, turn=0.3, mouth="smile"), (5.6, 0.70, -1.75)); q("clerk", P(y=-0.38, turn=-0.2, mouth="flat"), (6.7, 0.70, -1.78))
    g = R(6)  # steam that stays behind while the train goes on
    for i in range(54): u = (i / 54 + t * 0.45) % 1; s.puffs.append(((x - 6.03 + 1.55 * 2.2 * u * 1.5 + g.normal(0, 0.10 + 0.35 * u), 2.55 + 2.9 * u ** 0.7 + g.normal(0, 0.1), -1.6 + g.normal(0, 0.10 + 0.25 * u)), 0.16 + 0.95 * u, (0.96, 0.96, 0.98), 0.50 * (1 - u) ** 0.8))
    for i in range(10): u = (i / 10 + t * 0.9) % 1; s.puffs.append(((x - 5.9 + 0.5 * u, 0.35 + 0.15 * u, -1.6 + (0.7 + 0.5 * u) * (1 if i % 2 else -1)), 0.08 + 0.35 * u, (0.97, 0.97, 0.98), 0.35 * (1 - u)))
    Q.mist(s, 24, (-60, 60, -14, -3, -70, -30), (6, 13), (0.92, 0.94, 0.97), 0.13)
    s.items.append((kit["board"], np.eye(4))); s.cards.append(Card(kit["name"], (BOARD, 3.25, -3.83), (2.7, 0.68), 0.0, yaw=0.0, shadow=False, contact=0, name="board")); return s


BOARD = -4.4


# ---- 4  the sick room ---------------------------------------------------------------------------------------------
HIP_BED = np.array((0.23, 0.985, -1.06)); LIE = 0.26
def in_bed(tilt): h = (stick.HIP - 0.0) * stick.CAST["prince"].size; return tuple(HIP_BED + (h * sin(tilt), -h * cos(tilt), 0))
def shoulder_bed(tilt): r = stick.TORSO * 0.8 * stick.CAST["prince"].size; return HIP_BED + (-r * sin(tilt), r * cos(tilt), 0)


@lru_cache(1)
def _room():
    here = SH("prince", -0.38, PR_T) + (roll(CUT["room"]), 0, 0)
    prev = lambda t: tuple(np.asarray(x) - (roll(t) - roll(CUT["room"]), 0, 0) if i < 2 else x for i, x in enumerate(cam_rail(t)))
    return Fly(*chain(prev, CUT["room"], here, shoulder_bed(LIE), 8), (18.3, (0.15, 1.95, 2.75), (-0.10, 1.18, -1.2), 52), (19.4, (-0.40, 1.95, 2.35), (-0.05, 1.10, -1.15), 50), (20.2, (-0.45, 1.80, 1.75), (0.0, 0.92, -1.05), 48), (21.0, (-0.40, 1.75, 1.45), (0.02, 0.90, -1.05), 48))


def room(kit, t):
    cam = _room()(t); s = Stage(cam, t); s.lamps = []; s.kit = kit; k = E_(t, 17.0, 18.1); gone = E_(t, 18.35, 18.75); veil = E_(t, 18.95, 19.75); tilt = LIE + (pi / 2 - LIE) * k
    if veil < 0.97: s.person("prince", replace(SICK, y=0.0, lean=0, turn=0.30 * k, lids=0.42 + 0.58 * gone if gone < 0.98 else 1.0, eyes="shut" if gone > 0.6 else "dot", hl=(-0.05, -0.45), hr=(0.06, -0.45), sweat=0.7 * (1 - gone), fl=(-0.085, 0), fr=(0.085, 0)), in_bed(tilt), tilt=tilt, shadow=False, contact=0, name="hero")
    if veil < 0.6: s.items.append((kit["blanket"], mat((0.02, 0.665, -1.05), s=(1, 1.85, 1.12))))
    if veil > 0.02:  # the white sheet is drawn up from the feet
        w = kit["white"]; a = max(0.02, veil); s.items.append((w, mat((0.95 * (1 - a) + 0.02 * a, 0.665, -1.05), s=(a, 1.15 + 0.75 * (1 - a), 1.12))))
    sad = E_(t, 18.6, 19.1); low = lambda a, b: a if sad < 0.5 else b
    s.person("wife", stick.act(t, (0, P(turn=0.55, nod=-0.5, mouth="sad", brow=1.0, hl=(-0.05, -0.12), hr=(0.10, -0.12), tear=0.5)), (18.7, P(turn=0.45, nod=-0.8, mouth="sad", brow=1.0, eyes="shut", hl=(-0.12, 0.14), hr=(0.13, 0.12), tear=1.0))), (-0.62, 0, -1.80))
    s.person("doctor", stick.act(t, (0, P(turn=-0.5, nod=-0.7, mouth="flat", brow=0.9, hl=(-0.20, -0.36), hr=(0.12, -0.40))), (18.45, P(turn=-0.3, nod=-0.9, mouth="sad", eyes="shut", brow=1.0, hl=(-0.10, -0.45), hr=(0.10, -0.45)))), (0.28, 0, -1.86)); s.person("satyendra", stick.act(t, (0, P(turn=-0.55, nod=-0.4, mouth="flat", brow=0.5)), (18.2, P(turn=-0.35, mouth="flat", brow=0.7, hr=(0.10, -0.12), hl=(-0.30, -0.45), prop="telegram"))), (1.05, 0, -1.80))
    on = t < 19.15; s.items.append((kit["lamp"][0 if on else 1], mat((-1.55, 0.70, -0.30)))); f = 1 + 0.05 * sin(t * 13) * sin(t * 7)
    if on: s.lamps.append(((-1.5, 1.35, -0.05), tuple(np.array((3.2, 2.0, 0.95)) * f), 5.0))
    else: wisp(s, (-1.55, 1.18, -0.30), t, 14, 0.35 * (1 - E_(t, 19.8, 21)))
    s.puffs += T.fire((2.60, 0.20, -0.60), t, 0.42 - 0.24 * sad, 3, 26); s.lamps.append(((2.2, 0.55, -0.45), (3.6 - 2.4 * sad, 1.5 - 1.0 * sad, 0.45 - 0.3 * sad), 4.0)); return s


# ---- 5  the night of the storm ------------------------------------------------------------------------------------
B0, B1 = np.array((0.30, 1.22, 4.3)), np.array((0.0, 1.22, 0.0)); TOP = T.PYRE + 0.03
def bier_at(t):
    u = even(t, 19.4, 22.75, 0.25); p = B0 + (B1 - B0) * u; p[1] = 1.22 + 0.02 * abs(sin(t * 6)) * (1 - E_(t, 22.5, 22.8)) - (1.22 - TOP) * E_(t, 22.75, 23.25); return p
HUT = (5.0, 0.0, 0.2)
BODY_BED = np.array((0.02, 0.80, -1.05))


@lru_cache(1)
def _shoshan():
    c = [(CUT["shoshan"] + d, *twin(_room()(CUT["shoshan"] + d), BODY_BED, bier_at(CUT["shoshan"]) + (0, 0.23, 0), 0)) for d in (-0.5, -0.25, 0, 0.25)]
    return Fly(*c, (21.75, (1.9, 2.25, 7.6), (0.05, 1.35, 1.9), 50), (22.9, (2.3, 2.15, 5.2), (0.0, 1.15, 0.2), 50), (24.1, (1.9, 1.75, 5.0), (0.0, 1.75, -0.5), 54), (25.25, (2.3, 1.85, 5.0), (0.95, 1.45, -0.2), 52), (26.6, (3.1, 1.75, 5.0), (4.75, 1.25, 0.3), 50), (27.3, (3.2, 1.75, 4.8), (4.60, 1.25, 0.4), 50), (28.85, (0.70, 3.75, 3.7), (0.0, 1.0, -0.25), 52), (29.7, (0.40, 3.35, 3.4), (0.0, 1.05, -0.35), 52), (30.75, (0.45, 1.95, 2.75), (0.0, 1.45, -1.1), 50), (31.4, (0.30, 1.95, 3.7), (0.15, 1.42, -0.8), 50), (32.7, (-0.55, 2.10, 8.0), (0.85, 1.35, 0.4), 50), (34.1, (1.45, 1.95, 4.0), (0.0, 1.10, 0.0), 50), (35.3, (1.55, 1.92, 3.35), (-0.05, 1.05, 0.0), 50))


FL = {"porter": ((-1.55, -1.25), (3.9, 0.55)), "satyendra": ((1.35, -1.55), (5.6, 0.15)), "doctor": ((0.62, -1.70), (4.75, -0.15)), "mashalchi": ((-0.62, -1.05), (4.35, 0.95))}
BACK = {"porter": (-1.65, -0.85), "satyendra": (1.55, -0.75), "doctor": (0.55, -1.35), "mashalchi": (-0.62, -1.22)}
RND = lambda a, b: [(a[0], 0, a[1]), (b[0], 0, b[1])]
def g_(p): return (p[0], float(K.hill(p[0], p[1])), p[1])


def shoshan(kit, t):
    cam = _shoshan()(t); s = Stage(cam, t); s.lamps = []; wet = E_(t, 23.75, 24.15) * (1 - E_(t, 26.8, 27.7)); w = s
    fl = max(float(np.exp(-((t - a) / 0.10) ** 2)) for a in (23.98, 24.28, 24.95, 26.2)); w.mood = mood(mood(K.STORM, replace(K.STORM, exposure=1.55), wet), Q.FLASH, fl); STORMY = wet > 0.3
    b = bier_at(t); m = mat(b); empty = t > 26.55
    s.items.append((kit["bier"], m))
    if not empty: s.items.append((kit["white"], m @ mat((0, 0.10, 0))))
    gone = E_(t, 31.0, 32.3)  # the porter pulls the empty sheet away
    if empty and gone < 0.98: s.items.append((kit["heap"], mat((-0.62 - 0.3 * gone, TOP + 0.10 - 1.0 * gone ** 2, 0.05 - 1.0 * gone))))
    # four men carry him in
    if t < 25.7:
        for i, (n, sx, sz) in enumerate((("porter", -1, -1), ("mashalchi2", 1, -1), ("porter2", -1, 1), ("doctor2", 1, 1))):
            p = (b[0] + sx * 1.62, 0, b[2] + sz * 0.33); walk = t < 22.7; ps = P(turn=-0.3 * sx, nod=-0.3, mouth="flat", brow=0.6, hl=(-0.13, 0.10) if t < 23.2 else (-0.26, -0.44), hr=(0.15, 0.08) if t < 23.2 else (0.27, -0.44))
            if t > 24.9: q = E_(t, 24.95, 26.3); s.person(n, run_(s, t, sx, i), tuple(np.add(p, (sx * 0.4 + sx * 3.4 * q, 0, -3.6 * q))), name=f"b{i}")
            else: s.person(n, replace(stick.walk(s.h + 0.17 * i, ps, rate=2.0, stride=0.26, turn=-0.25 * sx), hl=ps.hl, hr=ps.hr) if walk else ps, p, name=f"b{i}")
    # those who walk with him, flee, take shelter and come back
    for i, n in enumerate(("satyendra", "doctor", "mashalchi")):
        a, h = FL[n]; bk = BACK[n]; a3, h3, b3 = (a[0], 0, a[1]), (h[0], 0, h[1]), (bk[0], 0, bk[1]); lead = (a[0] * 0.9 + (0.6 if n != "mashalchi" else -0.8), 0, a[1] + 3.6)
        front = (1.9 + 0.3 * i, 0, 1.4 - 0.2 * i); keys = [(19.0, tuple(np.add(lead, (0, 0, 1.0)))), (22.6, a3), (25.15 + 0.08 * i, a3), (25.75 + 0.05 * i, (1.75 if n != "mashalchi" else -0.2, 0, a3[2] + (0.4 if n != "mashalchi" else -0.6))), (26.55 + 0.1 * i, h3), (27.45 + 0.08 * i, h3), (28.70, b3)]
        if t > 31.2 and n == "satyendra": keys = [(30, b3), (31.3, b3), (32.2, (-0.10, 0, -1.30))]
        p, v = go(t, *keys); fast = np.hypot(v[0], v[2]); tq = 0.35 if p[0] < 0 else -0.35; mh = (-0.42, 0.12) if n == "mashalchi" else None
        if t < 23.9: ps = P(turn=tq, nod=-0.6, mouth="sad", brow=0.8, lids=0.30, hl=mh or (-0.08, -0.34), hr=(0.10, -0.34))
        elif t < 25.2: ps = P(turn=tq, nod=0.8, eyes="wide", mouth="o", lift=1, brow=0.8, lids=0, hl=mh or (-0.24, 0.30), hr=(0.26, 0.28))
        elif t < 27.6: ps = P(turn=-0.3, eyes="wide", mouth="teeth", brow=1, lids=0, sweat=0.8, hl=(-0.13, 0.05), hr=(0.13, 0.05), lean=0.03 * sin(t * 20 + i))
        elif t < 28.95: ps = P(turn=tq, mouth="flat", brow=0.7, hl=mh or (-0.27, -0.46), hr=(0.27, -0.46))
        elif t < 31.3: ps = P(turn=tq, nod=-0.6 + 0.6 * E_(t, 29.9, 30.3), eyes="wide", mouth="o" if t < 29.95 else "shout", lift=1, lids=0, brow=0.7, sweat=1, gaze=(tq, -0.8 + 0.8 * E_(t, 29.9, 30.3)), hl=mh or (-0.14, 0.16), hr=(0.15, 0.16) if n != "mashalchi" else (0.40, -0.05))
        else: ps = P(turn=0.45 if n != "doctor" else -0.2, mouth="m", brow=-0.3 if n == "satyendra" else 0.9, eyes="dot" if n == "satyendra" else "wide", hl=mh or ((-0.10, 0.02) if n == "satyendra" else (-0.10, -0.10)), hr=(0.42, 0.10) if n == "satyendra" and t < 33.4 else (0.28, -0.40))
        if fast > 1.7: ps = run_(s, t, 1 if v[0] > 0 else -1, i); ps = replace(ps, hl=mh or ps.hl)
        elif fast > 0.18: r = 1 if v[0] > 0 else -1; q = stick.walk(s.h + 0.2 * i, ps, rate=1.9, stride=0.30, turn=0.6 * r); ps = replace(q, hl=mh or q.hl)
        p = (p[0], float(K.hill(p[0], p[2])), p[2]); s.person(n, ps, p)
        if n == "mashalchi":
            f = hand(cam, n, p, mh); live = 1 - E_(t, 24.0, 24.6) + E_(t, 27.5, 28.0)
            if live > 0.12: K.flame(s, kit, f, t, 0.46 * live, 1, lamp=tuple(np.array((4.4, 2.2, 0.9)) * live), reach=8)
            else: s.items.append((kit["torch"], mat(f))); wisp(s, np.add(f, (0, 0.5, 0)), t, 10, 0.3)
    if t > 27.4:  # the porter comes back too
        actor(s, "porter", t, P(turn=0.5, nod=-0.4, eyes="wide", mouth="o" if t < 29.95 else "shout" if t < 31 else "flat", lift=1, hl=(-0.14, 0.14) if t < 31 else (-0.27, -0.40), hr=(0.15, 0.14) if t < 31 else (0.40, 0.0)), (27.4, (3.9, 0, 0.55)), (27.5, (3.9, 0, 0.55)), (28.75, (-1.65, 0, -0.85)))
    elif t > 25.9: s.person("porter", P(turn=0.3, eyes="wide", mouth="teeth", brow=1, hl=(-0.13, 0.05), hr=(0.13, 0.05)), (3.9, float(K.hill(3.9, 0.55)), 0.55))
    s.items.append((kit["hut"], mat((HUT[0], float(K.hill(HUT[0], HUT[2])) - 0.05, HUT[2]))))
    if 23.95 < t < 24.12 or 24.92 < t < 25.05: Q.bolt(s, (-55, 78, -128), (-66, 14, -120)); Q.bolt(s, (-20, 80, -150), (-34, 40, -140), 5)
    if wet > 0:
        toy.drops(s, t, 1500, (cam[1][0] - 6, cam[1][0] + 6, 0, 8, cam[1][2] - 6, cam[1][2] + 4), wet, 0.26); splashes = toy.splashes(s, t, 110, (cam[1][0] - 3, cam[1][0] + 3, 0, cam[1][2] - 2.5, cam[1][2] + 2.5), wet); s.lamps.append(((cam[1][0], 4.0, cam[1][2] + 2.6), tuple(np.array((1.2, 1.5, 2.2)) * wet), 10))
    # the other body
    if t > 30.8:
        a3 = [(30.8, (5.2, 1.0, 3.9)), (32.9, (1.0, 1.0, 2.2)), (33.75, (0.0, 1.06, 0.25)), (33.95, (0.0, 1.10, 0.0)), (34.25, (0.0, TOP + 0.05, 0.0)), (36, (0.0, TOP + 0.05, 0.0))]; p, v = go(t, *a3); y = -0.42 * (1 - E_(t, 32.4, 33.6)); pm = mat(p, y)
        s.items.append((kit["ochre"], pm @ mat((0, 0.05, 0)))); set_ = E_(t, 34.0, 34.25)
        if set_ < 0.5: s.items.append((kit["plank"], pm))
        for i, (n, sx) in enumerate((("porter2", 1.62), ("doctor2", -1.62))):
            q = (pm @ (sx, 0, 0, 1))[:3]; ps = P(turn=-0.45, mouth="flat", brow=0.8, gaze=(-0.4 if sx > 0 else 0.5, 0), hl=(-0.20, -0.08), hr=(0.22, -0.08)) if t < 34.2 else P(turn=-0.4 if sx > 0 else 0.4, mouth="flat", brow=0.8, hl=(-0.2, -0.4), hr=(0.22, -0.4))
            if np.hypot(v[0], v[2]) > 0.2: ps = replace(stick.walk(s.h + 0.3 * i, ps, rate=2.0, stride=0.28, turn=-0.5), hl=ps.hl, hr=ps.hr)
            s.person(n, ps, (q[0], float(K.hill(q[0], q[2])), q[2]))
        g = R(8); s.puffs += [((g.uniform(-6, 7) + 0.3 * (t - 31), g.uniform(0, 1.5), g.uniform(-7, 0.2)), g.uniform(0.8, 2.2), (0.46, 0.53, 0.70), 0.15 * E_(t, 30.8, 31.8)) for _ in range(38)]; s.lamps.append(((1.0, 2.3, 3.2), tuple(np.array((1.0, 0.9, 1.0)) * E_(t, 30.8, 31.8)), 5))
    g = R(4); s.puffs += [((g.uniform(-24, 10) + 0.2 * t, g.uniform(-3, 2), g.uniform(-34, -10)), g.uniform(3, 7), (0.30, 0.38, 0.56), 0.13) for _ in range(14)]; s.lamps = s.lamps[:4]; return s


def run_(s, t, way, i=0):
    q = stick.walk(s.h + i * 0.21, P(mouth="shout", eyes="wide", lift=1, lids=0, sweat=0.8), rate=3.0, stride=0.40, turn=0.85 * way); return replace(q, hl=(-0.28, 0.30 + 0.06 * sin(t * 11 + i)), hr=(0.30, 0.28 - 0.06 * sin(t * 11 + i)), lean=0.15 * way)


# ---- 6  the morning after -----------------------------------------------------------------------------------------
HELD = (-1.84, 0.0, 3.0)
def paper_out(t):
    """The telegram: in his hand, then taken by the wind."""
    p = np.array((-1.10, 1.30, 3.12)); u = max(0.0, t - 40.98); return p + np.array((0.55 * u + 0.4 * u * u, 1.5 * u + 0.9 * u * u + 0.05 * sin(t * 5) * min(1, u * 3), 0.25 * u))


@lru_cache(1)
def _morning():
    c = [(CUT["morning"] + d, *_shoshan()(CUT["morning"] + d)) for d in (-0.5, -0.2, 0.1, 0.35)]; h = np.array((-1.10, 1.30, 3.12))
    return Fly(*c, (35.95, (0.35, 1.70, 3.95), (-0.55, 1.05, 0.2), 50), (37.35, (1.45, 1.80, 3.35), (0.0, 1.25, -0.1), 50), (38.35, (1.75, 2.15, 6.6), (-0.35, 1.85, 0.6), 52), (39.15, (0.35, 1.75, 6.5), (-1.05, 1.55, 2.6), 48), (40.0, (-0.98, 1.42, 4.55), tuple(h + (0, 0.02, 0)), 44), (40.9, (-1.05, 1.40, 4.40), tuple(h + (0, 0.02, 0)), 44), (41.32, (-0.55, 1.95, 4.75), tuple(paper_out(41.32)), 46), (42.0, (0.35, 3.1, 5.4), tuple(paper_out(41.85)), 48))


def pyre_folk(s, t, look_=0.0):
    for w, q, tn in (("satyendra", (1.75, 0, -1.9), -0.4), ("porter", (-1.65, 0, -1.8), 0.4), ("doctor", (0.62, 0, -2.2), -0.15), ("porter2", (2.35, 0, -0.9), -0.6), ("doctor2", (-2.5, 0, -0.9), 0.6)): s.person(w, P(turn=tn, nod=-0.5, mouth="sad", brow=0.8, lids=0.3, hl=(-0.05, -0.32), hr=(0.07, -0.32)), q)


def morning(kit, t):
    cam = _morning()(t); s = Stage(cam, t); s.lamps = []; f = E_(t, 35.75, 38.2); s.mood = mood(replace(Q.DAWN, exposure=0.88), replace(Q.DAWN, exposure=0.78), f * (1 - E_(t, 38.6, 39.4))); Q.on_pyre(s, kit); pyre_folk(s, t)
    # he bends down and lights it
    b = E_(t, 34.85, 35.45) * (1 - E_(t, 36.1, 36.6)); hr = (0.36 + 0.10 * b, 0.05 - 0.36 * b); p = (-1.32 - 0.9 * E_(t, 36.4, 37.4), 0, 1.0 + 0.1 * E_(t, 36.4, 37.4)); s.person("mashalchi", P(turn=0.6, nod=-0.2 - 0.3 * b, mouth="flat", brow=0.8, hr=hr, lean=0.12 * b, hl=(-0.28, -0.40)), p)
    if t < 38.5: K.flame(s, kit, hand(cam, "mashalchi", p, hr), t, 0.40, 1, tilt=-0.95 * b, lamp=(3.0, 1.4, 0.5), reach=4)
    if f > 0:
        s.items.append((kit["coals"], np.eye(4))) if f > 0.3 else None
        if f < 0.5:
            for i in range(4): s.puffs += T.fire((-0.95 + 0.42 * i, 0.22 + 0.08 * i, 0.58), t + i, (0.30 + 0.55 * f - 0.05 * i) * E_(t, 35.7 + 0.2 * i, 36.2 + 0.2 * i) + 0.01, i, 26)
        if f > 0.12: Q.blaze(s, t, 0.25 + 0.95 * f, cover=0.42)
        smoke(s, (0.05, 1.9, -0.3), t, 9, int(56 * f), a=0.22 * f)
    Q.mist(s, 22, (-50, 40, -12, 0, -80, -30), (6, 13), (0.98, 0.88, 0.82), 0.15)
    # the telegram
    fly = E_(t, 40.95, 41.2); s.person("clerk", P(turn=0.45, mouth="flat", brow=0.6, nod=-0.1 + 0.5 * fly, eyes="wide" if fly > 0.3 else "dot", hr=(0.70, -0.04), hl=(-0.27, -0.42)), HELD); paper(s, kit, paper_out(t), t, fly); s.lamps = s.lamps[:4]; return s


def paper(s, kit, p, t, fly, size=0.46):
    k = 1 - 0.30 * fly * (0.5 + 0.5 * sin(t * 4.2)); s.cards.append(Card(kit["letter"], tuple(np.asarray(p) - (0, size * 0.356, 0)), (size * k, size * 0.711), 0.0, shadow=False, tilt=0.05 + 0.32 * fly * sin(t * 3.1), contact=0, name="paper"))


# ---- 7  Dhaka, the Buriganga --------------------------------------------------------------------------------------
PA = np.array((5.4, 6.4, 31.0))
def paper_in(t):
    u = max(0.0, t - CUT["river"]); return PA + np.array((-1.0 * u + 0.5 * sin(u * 2.2), -0.2 * u - 0.75 * u * u * (u < 9), -3.0 * u - 0.5 * u * u)) if u < 3.1 else np.array((0, -9, 0))
def yogi_way(t): return go(t, (43.0, (-3.1, 0.02, 2.0)), (44.95, (-0.15, 0.06, 2.35)), (45.5, (0.0, 0.10, 2.35)))


@lru_cache(1)
def _river():
    c = chain(_morning(), CUT["river"], paper_out(CUT["river"]), PA, 0)
    return Fly(*c, (42.6, (5.6, 6.5, 33.0), (1.6, 1.0, 10.0), 52), (43.9, (4.3, 3.6, 20.5), (0.2, 1.1, 3.0), 50), (45.6, (1.75, 1.80, 7.3), (0.05, 1.20, 1.9), 50), (47.1, (0.70, 1.20, 5.0), (0.04, 1.00, 2.3), 48), (48.2, (0.35, 1.30, 4.85), (0.02, 1.10, 2.3), 48), (49.4, (1.30, 1.55, 6.9), (0.05, 1.25, 1.6), 50), (50.6, (-0.30, 1.50, 6.9), (0.05, 1.20, 1.8), 50), (51.55, (-0.75, 1.30, 5.5), (0.0, 1.12, 2.3), 48), (52.4, (-0.80, 1.25, 5.2), (0.0, 1.10, 2.3), 48))


def river(kit, t):
    cam = _river()(t); s = Stage(cam, t); s.lamps = []; rain = E_(t, 48.55, 48.85) * (1 - E_(t, 49.45, 49.75)); moon = E_(t, 49.7, 50.05) * (1 - E_(t, 50.55, 50.95)); s.mood = mood(mood(Q.WINTER, Q.WET, rain), Q.MOON, moon)
    for i, (p, y, v) in enumerate((((-2.0, -2.85, 14.5), 0.25, 0.10), ((6.6, -2.85, 19.0), -0.5, -0.18), ((-9, -2.85, 12), 2.9, 0.15), ((-6.5, -2.85, 24), 0.4, 0.45), ((13, -2.85, 27), 2.7, -0.4), ((1.5, -2.85, 22.5), 0.1, 0.30))): s.items.append((kit["boat"], mat((p[0] + v * (t - 43), p[1] + 0.03 * sin(t * 1.3 + i), p[2]), y, 0.015 * sin(t * 1.1 + i), 0)))
    s.person("mahut", P(turn=-0.5, hr=(0.40, 0.05)), (8.35 - 0.18 * (t - 43), -2.32, 20.0), shadow=False)
    pos, v = yogi_way(t); sit = E_(t, 45.0, 45.55); s.items.append((kit["seat"], mat((0, 0.02, 2.35))))
    SITP = P(y=-0.52, turn=0.0, hl=(-0.24, -0.47), hr=(0.24, -0.47), fl=(-0.04, 0.10), fr=(0.04, 0.10), mouth="flat", lids=0.08)
    if np.hypot(v[0], v[2]) > 0.2: ps = stick.walk(s.h, P(mouth="flat"), rate=2.2, stride=0.32, turn=0.55)
    else: ps = stick.blend(P(mouth="flat", turn=0.3), SITP, sit)
    if 47.35 < t < 48.3: ps = replace(ps, nod=-0.25)  # his matted hair
    if rain > 0.3: ps = replace(ps, eyes="shut")
    s.person("sannyasi", ps, tuple(pos), name="hero"); k = 0.42 * E_(t, 45.3, 46.2) * (1 - rain) + 0.12 * moon
    if k > 0.05: s.puffs += T.fire((0.86, 0.10, 2.75), t, k, 5, 30); s.lamps.append(((0.8, 0.65, 3.0), tuple(np.array((2.2, 1.0, 0.3)) * k / 0.42 * (1 + 1.1 * moon)), 3.5 + 2 * moon))
    if rain > 0.1: wisp(s, (0.86, 0.2, 2.75), t, 16, 0.28 * rain, r=0.06, h=0.09); toy.drops(s, t, 1300, (-5, 6, 0, 6, -5, 6.5), rain, 0.24, 0.0019, near=2.2, c="c3d0de", glow=0.12); toy.splashes(s, t, 120, (-4, 4, 0, -2, 4), rain, (0.88, 0.93, 1.0))
    if moon > 0.05: s.lamps.append(((8.2, 2.8, 3.4), tuple(np.array((2, 1.5, 0.8)) * moon), 6)); g = R(3); s.puffs += [((g.uniform(-14, 14), g.uniform(0, 1.5), g.uniform(-7, -2)), g.uniform(1.0, 2.6), (0.42, 0.50, 0.68), 0.14 * moon) for _ in range(22)]
    # the same people all the time: they walk away from the rain and come back afterwards
    for w, p, tn in Q.STROLL[:8]:
        d = 1 if p[0] > 0 else -1; far = (p[0] + 3.2 * d, p[1], p[2]); actor(s, w, t, P(turn=tn, nod=-0.3, mouth=("o", "flat")[len(w) % 2], eyes="wide" if len(w) % 2 else "dot", lift=0.5), (0, p), (48.45, p), (49.7, far), (50.05, far), (51.2, p), (99, p))
    if t < 45.4: s.person("bou", P(turn=0.5, mouth="flat", hl=(-0.36, -0.20)), (-2.9, -0.95, 6.45), name="ghat1"); s.person("villager4", P(turn=0.4, mouth="flat"), (-3.3, -1.90, 8.55), name="ghat2"); s.person("khoka", P(turn=0.6, mouth="smile"), (-2.1, -0.95, 6.45), name="ghat3")
    if t < 44.6: q = paper_in(t); paper(s, kit, q, t, 1.0) if q[1] > -2.6 else None
    s.lamps = s.lamps[:4]; return s


# ---- 8  back to Bhawal --------------------------------------------------------------------------------------------
YAW2 = 0.55; END = np.array((-3.7, 0.0, -7.6)); DIR = np.array((sin(YAW2), 0, cos(YAW2)))
def beast_way(t): return END - DIR * 0.95 * max(0.0, 54.9 - t) if t > 54.3 else END - DIR * (0.95 * (54.9 - t))
def rider(t): return (mat(beast_way(t), YAW2) @ (0, SEAT, -0.22, 1))[:3] + (0, 0.02 + 0.03 * sin(t * 9.0) * (t < 54.9), 0)
S_ = np.array((-0.02, 0.0, -2.6)); S0 = np.array((-1.55, 0.0, -3.75))


@lru_cache(1)
def _joy():
    T_ = CUT["joydebpur"]; c = [(T_ + d, *twin(_river()(T_ + d), SH("sannyasi", -0.52, (0, 0.10, 2.35)), SH("sannyasi", -0.52, rider(T_ + d)), 20)) for d in (-0.5, -0.25, 0, 0.25)]
    return Fly(*c, (53.1, (0.9, 2.05, -0.9), (-4.6, 2.45, -9.0), 54), (54.2, (0.75, 1.85, 0.2), (-3.0, 2.30, -7.6), 52), (55.85, (0.25, 1.62, 0.55), (0.82, 1.50, -2.4), 46), (56.75, (0.20, 1.62, 0.30), (0.74, 1.52, -2.4), 45), (57.9, (-1.15, 1.72, -1.05), (-1.50, 1.62, -3.75), 42), (58.9, (0.35, 1.45, 1.35), (0.10, 1.28, -2.8), 48), (60.25, (0.36, 0.56, -0.95), (0.26, 0.36, -2.6), 49), (61.15, (0.26, 0.58, -1.05), (0.24, 0.35, -2.6), 49), (62.9, (0.75, 3.05, 3.9), (0.0, 1.55, -3.4), 52), (64.1, (1.15, 2.60, 3.3), (-0.2, 1.5, -3.1), 51), (65.3, (1.35, 1.90, 1.75), (-0.62, 1.48, -2.45), 48), (66.85, (0.80, 1.80, 1.50), (-0.66, 1.48, -2.45), 46), (68.5, (1.35, 1.80, 1.05), (3.15, 1.40, -2.9), 48), (69.7, (1.60, 1.75, 0.75), (3.30, 1.42, -3.0), 46), (71.1, (0.45, 1.78, 0.65), (0.0, 1.55, -2.6), 46), (72.6, (0.18, 1.76, 0.10), (-0.02, 1.62, -2.6), 44), (73.35, (0.20, 1.78, 0.20), (-0.02, 1.62, -2.6), 44), (75.0, (1.05, 2.35, 3.1), (0.0, 1.75, -3.3), 52), (76.7, (0.2, 2.15, 3.0), (0.0, 1.70, -3.0), 50), (78.12, (-0.25, 1.80, 1.75), (0.0, 1.58, -2.6), 48), (79.0, (-0.30, 1.78, 1.6), (0.0, 1.58, -2.6), 48))


SPOT = [q for q in Q.spots(0, -2.6, 3.0, 7.5, 84, 5, (pi * 0.90, pi * 2.10)) if not (q[0] < -1.7 and -10.6 < q[1] < -4.6) and not (2.4 < q[0] < 4.4 and -4.2 < q[1] < -2.0) and not (q[1] > -7.8 and abs(q[0] - (0.75 + 0.50 * q[1])) < 1.7 and q[0] < 0.2)]


def joydebpur(kit, t):
    cam = _joy()(t); s = Stage(cam, t); s.lamps = []; b = beast_way(t); walk = t < 54.9; E = kit["walk"][int((t - 50) / 1.30 * 12) % 12] if walk else kit["still"][int(t * 6) % 12]; m = mat(b, YAW2); s.items.append((E, m)); s.shades.append(((b[0], 0.02, b[2]), 1.0, 2.2, YAW2, 0.75))
    cheer = t > 73.45; hush = t > 61.6; mo = "cheer" if cheer else "hush" if t > 55 else "look"
    mp = b + DIR * 0.4 + np.array((cos(YAW2), 0, -sin(YAW2))) * 1.35; s.person("mahut", stick.walk(s.h, P(mouth="smile", prop="lathi"), rate=1.6, stride=0.3, turn=0.5) if walk else P(turn=0.4, prop="lathi", hr=(0.42, -0.30)), tuple(mp))
    def pose(j, tn):
        p = Q.people(j, tn, mo)
        if cheer: u = 0.5 + 0.5 * sin(t * 9 + j * 1.7); p = replace(p, y=0.05 * u, hl=(p.hl[0], p.hl[1] - 0.10 * u), hr=(p.hr[0], p.hr[1] - 0.10 * (1 - u)))
        return p
    ring(s, K.FOLK, SPOT, pose, (0, -2.6), 2, away("joy")); Q.torches(s, kit, ((2.45, -5.3), (-6.2, -5.6)), t)
    # him: on the elephant, then on his feet
    if t < 56.4: s.person("sannyasi", SIT_E, tuple(rider(t)), shadow=True, contact=0.3, name="hero")
    else:
        smile = E_(t, 74.6, 75.0); ps = P(turn=0.35 if t < 58 else 0.3 if t < 59.5 else -0.35 if 61.6 < t < 68 else 0.0, gaze=(0.3 if t < 59.5 else 0, 0), hl=(-0.27, -0.50), hr=(0.27, -0.50), mouth="smile" if smile > 0.5 else "flat", lids=0.05, lift=0.2 * smile)
        actor(s, "sannyasi", t, ps, (56, tuple(S0)), (57.95, tuple(S0)), (59.25, tuple(S_)), (99, tuple(S_)), name="hero", lips=lips("hero", t))
    # his sister
    kn = E_(t, 59.25, 59.7) * (1 - E_(t, 61.75, 62.3)); X = (0.92, 0, -2.42); A = P(turn=-0.55, nod=0.5, eyes="wide", mouth="flat", brow=0.4, hl=(-0.26, -0.44), hr=(0.26, -0.44)); Bs = P(turn=-0.55, nod=0.4, eyes="wide", mouth="o", lift=1, brow=0.6, hl=(-0.12, 0.10), hr=(0.13, 0.08)); C = P(turn=-0.45, eyes="wide", mouth="o", lift=1, brow=1, tear=1, hl=(-0.10, 0.05), hr=(0.12, 0.03)); D = P(turn=-0.4, mouth="flat", brow=0.9, tear=0.6, hl=(-0.08, -0.05), hr=(0.10, -0.05)); F_ = P(turn=-0.3, eyes="happy", mouth="grin", tear=1, hl=(-0.34, 0.45), hr=(0.12, 0.05))
    ps = stick.act(t, (0, A), (55.35, Bs), (57.2, C), (61.8, D), (73.6, F_)); ps = stick.blend(ps, P(y=-0.50, turn=-0.6, nod=-0.6, eyes="wide", mouth="o", lift=1, tear=1, gaze=(-0.8, -0.7), hl=(-0.42, -0.42), hr=(0.10, -0.20), fl=(-0.10, 0.02), fr=(0.16, 0.02)), kn); s.person("sister", ps, X)
    # the old tenant who asks
    pj = stick.act(t, (0, P(turn=0.5, eyes="wide", mouth="flat")), (64.45, P(turn=0.55, mouth="flat", brow=-0.4, lift=0.4, hr=(0.46, 0.10), hl=(-0.36, -0.36))), (66.3, P(turn=0.55, mouth="flat", brow=-0.5, lift=0.5, hr=(0.44, 0.24), hl=(-0.34, -0.10))), (67.8, P(turn=0.5, mouth="flat", brow=-0.2, hr=(0.10, 0.02), hl=(-0.12, -0.10))), (73.5, P(turn=0.3, eyes="happy", mouth="grin", hl=(-0.36, 0.52), hr=(0.36, 0.52))))
    actor(s, "proja", t, pj, (50, (-2.6, 0, -2.0)), (61.8, (-2.6, 0, -2.0)), (63.3, (-1.12, 0, -2.35)), (99, (-1.12, 0, -2.35)), lips=lips("proja", t))
    # those who whisper
    s.person("bou", stick.act(t, (0, P(turn=0.2, mouth="flat", eyes="wide")), (67.95, P(turn=0.6, mouth="m", eyes="wide", hr=(0.24, 0.16), gaze=(1, 0), brow=0.6)), (73.5, Q.people(1, 0, "cheer"))), (2.72, 0, -2.75), name="whisper1"); s.person("villager3", stick.act(t, (0, P(turn=-0.4, mouth="flat")), (68.3, P(turn=-0.5, mouth="o", eyes="wide", lift=0.7, hl=(-0.12, 0.05))), (73.5, Q.people(2, 0, "cheer"))), (3.55, 0, -2.95), name="whisper2"); s.person("villager5", stick.act(t, (0, P(turn=-0.3, mouth="flat", brow=0.8)), (69.0, P(turn=-0.6, mouth="flat", brow=0.9, roll=0.10)), (73.5, Q.people(3, 0, "cheer"))), (4.25, 0, -3.5), name="whisper3")
    if cheer:
        g = R(5); u = t - 73.45; s.puffs += [((g.uniform(-3, 3) + 0.15 * sin(t * 2 + i), 5.6 + g.uniform(0, 5.5) - 1.25 * u * g.uniform(0.8, 1.3), g.uniform(-4.8, 0.5)), g.uniform(0.020, 0.036), ((0.96, 0.55, 0.08), (0.95, 0.72, 0.15), (0.86, 0.18, 0.16))[i % 3], 1.0) for i in range(420)]; s.puffs = [p for p in s.puffs if p[0][1] > 0.02 or p[1] > 0.05]
    s.lamps = s.lamps[:4]; return s


# ---- 9 to 11  three courts, one man in the dock -------------------------------------------------------------------
DOCK = (0.0, 0.14, 0.0); BRIGHT = replace(Q.COURT, exposure=1.42)


@lru_cache(1)
def _dhaka():
    c = chain(_joy(), CUT["dhaka"], SH("sannyasi", 0, S_), SH("claimant", 0, DOCK), 0)
    return Fly(*c, (79.3, (-0.25, 1.80, 4.9), (0.46, 1.62, 0.4), 48), (80.7, (0.12, 1.80, 4.8), (0.52, 1.58, 0.5), 48), (81.7, (0.10, 1.95, 4.9), (0.38, 1.58, 0.3), 48), (82.4, (0.05, 2.55, 6.0), (0.12, 1.55, 0.4), 50), (83.65, (0.0, 4.25, 11.0), (0.0, 1.20, 2.6), 54), (84.2, (0.0, 4.05, 10.4), (0.0, 1.30, 2.2), 54), (85.42, (0.55, 2.10, 4.55), (0.03, 1.92, -0.9), 50), (86.3, (0.35, 1.95, 3.9), (0.0, 1.85, -1.0), 49))


@lru_cache(1)
def _bench(): c = [(CUT["kolkata"] + d, *_dhaka()(CUT["kolkata"] + d)) for d in (-0.5, -0.2, 0.1, 0.4)]; return Fly(*c, (86.36, (0.10, 1.92, 3.95), (0.0, 1.86, -1.0), 49), (87.4, (-0.35, 1.90, 3.75), (0.0, 1.84, -0.9), 49), (88.5, (-0.35, 1.82, 3.35), (0.0, 1.70, -0.3), 47), (89.6, (-0.30, 1.80, 3.2), (0.0, 1.66, 0.0), 46))


def cam_court(b, t):
    if b == 0: return _dhaka()(t)
    return twin(_bench()(t), (0, 0, 0), (0, 0, 0), b * 120.0)


QUEUE = [(x + 0.07 * sin(i * 1.9 + x), 2.75 + 0.78 * i + (0.30 if abs(x) > 1.5 else 0)) for i in range(14) for x in (-3.55, -2.75, -1.95, -1.15, 1.15, 1.95, 2.75, 3.55) if abs(x) < 0.95 + (13.2 - 2.75 - 0.78 * i) * 1.55]
JR = [q for q in Q.spots(0, 0, 2.3, 6.4, 90, 6, gap=0.66) if q[1] > -2.6 and abs(q[0]) > 1.45 and q[1] < 2.2]


def court(kit, t, b):
    cam = cam_court(b, t); s = Stage(cam, t); s.lamps = []; s.mood = BRIGHT; th = b * 2 * pi / 3; m = mat((0, 0, 0), th)
    for i, w in enumerate(("judge_dhaka", "judge_kolkata", "judge_london")):
        mi = mat((0, 0, 0), i * 2 * pi / 3); p = (mi @ (0, 1.32, -5.0, 1))[:3]; at = (84.75, 85.45, 86.40)[i]; hit = stick.snap(t, at, 0.16); up = E_(t, at - 0.35, at - 0.1) if i else E_(t, 84.3, 84.6)
        s.person(w, P(y=-0.12, turn=0.0, mouth="flat", brow=-0.3, hr=(0.24, -0.02 + 0.30 * up * (1 - hit)) if i == b else (0.2, -0.3), hl=(-0.22, -0.28), prop="gavel" if i == b else ""), p, shadow=False)
        for q in (-1, 1): c = (mi @ (q * 3.2, 0, -3.3, 1))[:3]; s.person(("lawyer", "lawyer2")[(i + (q > 0)) % 2], P(turn=-0.4 * q, mouth="flat", brow=0.2, hl=(-0.12, -0.18), hr=(0.14, -0.18)), tuple(c), name=f"l{i}{q}")
    win = E_(t, 87.9, 88.3); s.person("claimant", stick.act(t, (0, P(turn=0.0, mouth="flat", hl=(-0.27, -0.50), hr=(0.27, -0.50), lids=0.05)), (80.7, P(turn=0.55, mouth="sad", brow=1, eyes="wide", hl=(-0.26, -0.42), hr=(0.26, -0.42))), (84.4, P(turn=0.0, mouth="flat", brow=0.4, hl=(-0.27, -0.46), hr=(0.27, -0.46))), (87.9, P(turn=0.0, mouth="smile", nod=0.2, hl=(-0.06, -0.12), hr=(0.08, -0.12)))), DOCK, name="hero")
    if b == 0:
        wd = stick.act(t, (0, P(turn=-0.45, mouth="flat", brow=-0.9, lids=0.20, hl=(-0.12, -0.12), hr=(0.12, -0.14))), (79.55, P(turn=-0.1, mouth="flat", brow=-0.9, lids=0.15, hl=(-0.12, -0.12), hr=(0.24, 0.02))), (80.62, P(turn=-0.55, mouth="flat", brow=-1, lids=0.08, hl=(-0.50, 0.12), hr=(0.26, -0.40))), (82.6, P(turn=-0.4, mouth="flat", brow=-0.8, hl=(-0.12, -0.12), hr=(0.12, -0.14)))); s.person("widow", wd, (0.86, 0, 1.15), lips=lips("widow", t))
        ring(s, Q.JURY, JR, lambda j, tn: Q.people(j, tn, "hush"), (0, 0), 4, away("jury"))
        if t > 81.5:
            for j, (x, z) in enumerate(QUEUE):
                if j in away("queue"): continue
                g = R(j); w = (Q.JURY + K.FOLK)[int(g.integers(len(Q.JURY + K.FOLK)))]; s.person(w, P(turn=(-0.35, 0.1, 0.35, 0.0)[j % 4], mouth=("flat", "o", "m", "smile")[j % 4], brow=0.2 * (j % 3), hr=(0.13, 0.0) if j % 5 == 0 else (0.28, -0.47)), (x, 0, z), name=f"q{j}")
        s.lamps.append(((0.4, 3.4, 4.2), (1.7, 1.45, 1.2), 8))
    if t > 84.1:
        s.lamps.append((tuple((m @ (0, 3.6, -2.5, 1))[:3]), (2.0, 1.7, 1.35), 6)); s.cards.append(Card(kit["plates"][b], tuple((m @ ((0.0, 3.80, -4.02, 1) if b == 0 else (0.0, 3.80, -5.6, 1)))[:3]), (2.55, 0.64), 0.0, yaw=th, shadow=False, contact=0, name=f"plate{b}"))
    s.lamps = s.lamps[:4]; return s


# ---- 12  the temple -----------------------------------------------------------------------------------------------
STANDS = (0.0, 0.0, 0.9); DISH = np.array((-1.50, 0.02, 1.60)); REST = np.array((0.35, 0.34, 0.75))


@lru_cache(1)
def _temple():
    c = chain(lambda t: cam_court(2, t), CUT["temple"], SH("claimant", 0, DOCK), SH("claimant", 0, STANDS), -240)
    return Fly(*c, (90.2, (0.70, 1.78, 4.7), (-0.05, 1.50, 0.5), 50), (91.10, (0.05, 1.56, 4.35), (-0.04, 1.06, 0.85), 49), (92.22, (-1.10, 1.05, 2.95), tuple(DISH + (0.03, 0.12, 0)), 46), (92.42, (-1.10, 1.03, 2.92), tuple(DISH + (0.05, 0.14, 0)), 46), (93.25, (0.75, 1.75, 4.2), (0.35, 0.80, 0.55), 50), (93.72, (0.60, 1.62, 3.8), (0.35, 0.72, 0.7), 48), (94.6, (0.45, 1.55, 3.6), (0.35, 0.70, 0.75), 47))


def temple(kit, t):
    cam = _temple()(t); s = Stage(cam, t); s.lamps = []; out = E_(t, 91.95, 92.17); s.mood = mood(Q.KALI, replace(Q.KALI, sun_color=(0.44, 0.54, 0.90), exposure=1.28), E_(t, 91.95, 92.7)); dead = t > 92.165
    if not dead:
        k = E_(t, 90.35, 90.8); f = E_(t, 90.85, 91.40); ps = P(turn=0.0, mouth="smile", eyes="shut", hl=(-0.03, -0.12), hr=(0.05, -0.12)); ps = stick.blend(ps, P(turn=0.1, mouth="sad", eyes="shut", brow=1, lean=0.05, nod=-0.4, hl=(-0.04, -0.10), hr=(0.02, -0.08)), k); ps = stick.blend(ps, P(y=-0.42, turn=0.2, lean=0.20, roll=0.25, nod=-0.8, mouth="sad", eyes="shut", brow=1, hl=(-0.20, -0.45), hr=(0.04, -0.10)), f); s.person("claimant", ps, STANDS, name="hero")
        s.person("bou2", P(turn=-0.4, eyes="shut" if t < 90.8 else "wide", mouth="flat" if t < 90.8 else "o", hl=(-0.03, -0.12), hr=(0.05, -0.12)), (1.65, 0, 0.1)); s.person("villager5", P(turn=0.4, eyes="shut" if t < 90.8 else "wide", mouth="flat" if t < 90.8 else "o", hl=(-0.03, -0.12), hr=(0.05, -0.12)), (-1.75, 0, -0.1))
    else:  # this time he stays: under white, with flowers, and nobody runs
        s.items += [(kit["stand"], mat(REST)), (kit["bier"], mat(REST)), (kit["white"], mat(REST + (0, 0.10, 0)))]
        for w, p, tn, ps in (("sister", (0.05, 0, -0.35), 0.2, dict(eyes="shut", mouth="sad", tear=1, brow=1, hl=(-0.12, 0.10), hr=(0.12, 0.10))), ("bou2", (1.65, 0, 0.1), -0.4, dict(eyes="shut", mouth="sad", tear=0.7, brow=1, hl=(-0.05, -0.12), hr=(0.07, -0.12))), ("proja", (0.95, 0, -0.40), -0.3, dict(mouth="sad", brow=1, lids=0.5, hl=(-0.05, -0.30), hr=(0.07, -0.30))), ("villager5", (-1.75, 0, -0.1), 0.4, dict(mouth="sad", brow=1, lids=0.5, hl=(-0.05, -0.30), hr=(0.07, -0.30)))): s.person(w, P(turn=tn, nod=-0.7, **ps), p)
        for x, z in ((1.95, 1.35), (-0.35, 1.70), (1.10, 1.70)): s.items.append((kit["dish_lit"], mat((x, 0.02, z), s=2.0))); s.puffs.append(((x + 0.07, 0.22, z + 0.04), 0.13 + 0.01 * sin(t * 11 + x), (1.0, 0.62, 0.22), 0.30))
        s.lamps.append(((0.4, 0.75, 2.1), (2.0, 1.15, 0.45), 4))
    s.items.append((kit["dish"], mat(DISH, s=2.2)))
    q = DISH + (0.08, 0.10, 0.04)
    if out < 0.9: s.puffs += T.fire(q, t, 0.17 * (1 - out), 2, 24); s.lamps.append((tuple(q + (0, 0.25, 0.2)), tuple(np.array((1.8, 1.0, 0.4)) * (1 - out)), 3))
    elif t < 92.6: wisp(s, q, t, 20, 0.5 * (1 - E_(t, 92.1, 92.6)))
    s.lamps += [((0, 2.6, -3.6), tuple(np.array((6.0, 3.2, 1.1)) * (1 - 0.55 * out)), 7), ((-4.4, 3.1, 1.8), (2.6, 1.8, 0.8), 6)]; s.lamps = s.lamps[:4]; return s


# ---- 13  whose body was it? ---------------------------------------------------------------------------------------
@lru_cache(1)
def _pyre():
    c = chain(_temple(), CUT["pyre"], REST + (0, 0.23, 0), (0, TOP + 0.23, 0), 0)
    return Fly(*c, (95.2, (1.25, 1.85, 4.1), (0.0, 1.35, -0.1), 50), (96.6, (-1.35, 1.75, 5.2), (-2.45, 1.62, 0.9), 48), (97.8, (-1.75, 1.72, 4.7), (-2.50, 1.62, 0.9), 46), (99.4, (0.45, 2.05, 4.9), (0.0, 1.45, -0.1), 50), (101.2, (-0.10, 1.75, 2.85), (-0.25, 1.22, 0.0), 47), (103.4, (-0.32, 1.68, 2.35), (-0.40, 1.18, 0.0), 44))


def pyre(kit, t):
    cam = _pyre()(t); s = Stage(cam, t); s.lamps = []; k = 0.15 + 1.05 * E_(t, 93.6, 96.2) - 0.35 * E_(t, 99.6, 101.2); Q.on_pyre(s, kit); s.items.append((kit["coals"], np.eye(4))); Q.blaze(s, t, k, cover=0.42); smoke(s, (0.1, 1.9, -0.3), t, 10, 56, c=(0.20, 0.20, 0.25), a=0.22 * min(1, k)); Q.mist(s, 14, (-24, 14, -3, 1, -44, -12), (3, 7), (0.30, 0.38, 0.56), 0.10)
    if t > 95.0 and t < 99.6: s.person("prince", P(turn=0.10, mouth="flat", lids=0.10), (-3.05, 0, 0.85)); s.person("sannyasi", P(turn=-0.10, mouth="flat", lids=0.05), (-2.02, 0, 0.85), name="hero"); s.lamps.append(((-2.3, 2.1, 3.0), (5.2, 3.2, 1.7), 5.0))
    for w, q, tn in (("satyendra", (1.75, 0, -1.9), -0.4), ("porter", (-1.65, 0, -1.8), 0.4), ("doctor", (0.62, 0, -2.2), -0.15)): s.person(w, P(turn=tn, mouth="flat", brow=0.8, eyes="wide" if t > 98.4 else "dot", nod=-0.3), q)
    s.lamps = sorted(s.lamps, key=lambda q: np.linalg.norm(np.subtract(q[0], cam[1])))[:4]; return s


# ---- the film -----------------------------------------------------------------------------------------------------
@lru_cache(1)
def gait():
    b = keep("bhawal-elephant", T.elephant, K.HERE[0])[0]; return keep("bhawal-gaits", lambda: toy.gaits(b, SEAT), H_ / "toy.py", K.HERE[0])


def hut():
    s = Shape()
    for x in (-1.45, 1.45):
        for z in (-0.95, 0.95): s.tube([(x, -0.6, z), (x, 2.05 + 0.12 * (z < 0), z)], 0.05, "7a5c36", "wood", n=8)
    s.at(mat((0, 2.20, 0), 0, 0.10)); s.box((0, 0, 0), (3.4, 0.05, 2.5), "6e6a62", "tin", step=0.5); s.at()
    for i in range(18): s.tube([(-1.6 + 0.19 * i, 2.18, 1.24), (-1.6 + 0.19 * i, 2.40, -1.24)], 0.025, "8a7a58", "cloth", n=5)
    s.box((0, 0.95, -0.98), (2.9, 1.5, 0.04), "8d7448", "wood", step=0.5); return s.done()


def board():
    s = Shape(); [s.box((BOARD + x, 1.85, -3.9), (0.10, 4.1, 0.10), "e9e2cf", "plain") for x in (-1.25, 1.25)]; s.box((BOARD, 3.59, -3.9), (2.9, 0.86, 0.08), "2a3a52", "plain"); s.box((BOARD, 4.06, -3.9), (3.1, 0.07, 0.16), "e9e2cf", "plain"); return s.done()


def sign(text, w=1000, h=252, bg="#22324a", ink="#f4ead0"):
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((3, 3, w - 4, h - 4), 14, fill=bg); d.rounded_rectangle((16, 16, w - 17, h - 17), 8, outline=ink, width=5); m = lettering.letters(text, 150); m.thumbnail((w - 110, h - 60)); im.paste(Image.new("RGBA", m.size, ink), (w // 2 - m.width // 2, h // 2 - m.height // 2), m); return np.asarray(im).copy()


def stand():
    s = Shape(); [s.box((x, -0.17, z), (0.10, 0.34, 0.10), "5d3520", "wood") for x in (-1.0, 1.0) for z in (-0.28, 0.28)]; s.box((0, -0.03, 0), (2.3, 0.05, 0.75), "6d4228", "wood", step=0.5); return s.done()


HOME = dict(night="darjeeling", field="bhawal", rail="rail", room="room", shoshan="darjeeling", morning="morning", river="bund", joydebpur="bhawal", dhaka="court", kolkata="court", london="court", temple="temple", pyre="morning")
MADE = {}


def load(name):
    home = HOME[name]
    if MADE.get("home") != (home, name if home in ("morning", "darjeeling", "bhawal") else ""):
        MADE.clear(); k = Q.load(home); MADE.update(home=(home, name if home in ("morning", "darjeeling", "bhawal") else ""), kit=k); w = k["world"]; k["world"] = Set(w.solid, {"pyre": Q.NIGHTFIRE}.get(name, w.mood), centre=w.centre, radius=w.radius, probe=w.probe)
        if home == "bhawal": k["walk"], k["still"] = gait()
        if home == "rail": k["world"].mood = replace(k["world"].mood, cloud=0.22); k.update(toy.train()); k["board"] = board(); k["name"] = sign("দার্জিলিং")
        if name == "shoshan": k["hut"] = hut()
        if home in ("morning", "bund"): k["letter"] = Q.paper([("টেলিগ্রাম", 62, 78, "#6b2a1a"), ("দার্জিলিং, মে 1909", 34, 196, "#6b2a1a"), ("কুমার আর নেই।", 66, 292, "#231a2c"), ("দাহ শেষ।", 84, 420, "#231a2c")])
        if home == "court": k["plates"] = [Q.plate(x) for x in ("ঢাকা 1936", "কলকাতা 1940", "লন্ডন 1946")]
        if home == "temple": d = Shape(); L.lampdish(d, (0, 0, 0), True); k.update(dish_lit=d.done(), stand=stand(), white=L.body())
    return {**MADE["kit"], "leg": name}


def world(kit, t): return kit["world"]


ACT = dict(night=night, field=field, rail=rail, room=room, shoshan=shoshan, morning=morning, river=river, joydebpur=joydebpur, dhaka=lambda k, t: court(k, t, 0), kolkata=lambda k, t: court(k, t, 1), london=lambda k, t: court(k, t, 2), temple=temple, pyre=pyre)
CAMS = dict(night=cam_night, field=lambda t: _field()(t), rail=cam_rail, room=lambda t: _room()(t), shoshan=lambda t: _shoshan()(t), morning=lambda t: _morning()(t), river=lambda t: _river()(t), joydebpur=lambda t: _joy()(t), dhaka=lambda t: cam_court(0, t), kolkata=lambda t: cam_court(1, t), london=lambda t: cam_court(2, t), temple=lambda t: _temple()(t), pyre=lambda t: _pyre()(t))
def camera(kit, t): return CAMS[kit["leg"]](t)


CAP = [(0.0, "চিতায় আগুন"), (1.03, "দেওয়ার আগেই"), (2.25, "লাশটা উধাও!"), (3.72, "বারো বছর পর"), (4.95, "একজন এসে"), (5.52, "দাবি করল,"), (6.55, "সে-ই সেই লাশ!"), (8.10, "প্রমাণ করতে হলে"), (9.10, "তাকে দিতে হবে"), (10.05, "একটা প্রশ্নের উত্তর।"),
       (11.24, "1909 সাল।"), (13.22, "অসুস্থ শরীরে"), (14.20, "দার্জিলিং গেলেন"), (15.05, "ভাওয়ালের"), (15.58, "মেজো রাজকুমার।"), (16.92, "তিন সপ্তাহের মাথায়"), (18.00, "খবর এল,"), (19.10, "তিনি আর নেই।"),
       (20.32, "শোনা যায়,"), (21.30, "সেই রাতেই তাঁকে"), (22.34, "শ্মশানে নেওয়া হয়।"), (23.86, "হঠাৎ ভয়ংকর ঝড়!"), (25.30, "সবাই দৌড়ে পালাল।"), (26.85, "ঝড় থামলে"), (27.45, "ফিরে এসে দেখে,"), (28.70, "খাটিয়া খালি!"), (29.95, "রাজকুমারের"), (30.55, "লাশ নেই!"),
       (31.65, "তখন নাকি তারা"), (32.62, "অন্য একটা লাশ"), (33.52, "জোগাড় করে আনে।"), (34.76, "পরদিন সকালে,"), (35.92, "রাজকুমারের নামে"), (36.88, "সেই লাশটাই"), (37.55, "পোড়ানো হয়।"), (38.50, "আর বাড়িতে"), (39.00, "জানানো হলো,"), (39.95, "দাহ শেষ।"),
       (41.42, "প্রায় বারো বছর পর।"), (43.20, "ঢাকায়,"), (43.92, "বুড়িগঙ্গার পাড়ে"), (44.82, "এসে বসলেন"), (45.46, "এক সন্ন্যাসী।"), (46.55, "গায়ে ছাই,"), (47.45, "মাথায় জটা।"), (48.60, "রোদ-বৃষ্টিতে"), (49.50, "চার মাস,"), (50.48, "একই জায়গায়।"),
       (51.65, "একদিন হাতির"), (52.38, "পিঠে চড়িয়ে"), (53.12, "তাঁকে আনা হলো"), (53.90, "ভাওয়ালে।"), (54.76, "তাঁকে দেখে"), (55.34, "চমকে উঠলেন"), (56.10, "রাজকুমারের বোন।"), (57.22, "সেই চোখ!"), (58.35, "সেই হাঁটা!"), (59.46, "পায়ে সেই পুরনো"), (60.40, "কাটা দাগ!"),
       (61.60, "এবার সেই প্রশ্ন।"), (63.00, "হাজার মানুষের সামনে।"), (64.54, "বলুন তো,"), (65.35, "ছোটবেলায়"), (66.05, "আপনার দাইমার"), (66.80, "নাম কী ছিল?"), (67.84, "এই নাম"), (68.38, "বাইরের কারও"), (69.18, "জানার কথা না।"), (70.35, "সন্ন্যাসী"), (70.92, "শান্ত গলায় বললেন,"), (72.47, "অলকা।"),
       (73.38, "একদম ঠিক!"), (74.54, "ভিড় গর্জে উঠল,"), (75.82, "জয়!"), (76.62, "মেজো কুমারের জয়!"), (78.36, "কিন্তু রাজকুমারের"), (79.18, "স্ত্রী সাফ জানালেন,"), (80.60, "এই লোক ঠগ।"), (81.98, "শুরু হলো মামলা।"), (83.14, "দেড় হাজার সাক্ষী!"), (84.74, "ঢাকা,"), (85.32, "কলকাতা,"), (86.05, "শেষে লন্ডন।"), (87.25, "তিন জায়গাতেই"), (87.90, "জিতলেন সন্ন্যাসী।"),
       (89.14, "কিন্তু জেতার"), (89.76, "কয়েক দিনের মধ্যেই"), (91.02, "তিনি মারা গেলেন।"), (92.33, "এবার আর"), (92.72, "ফিরে এলেন না।"), (93.88, "তবে একটা প্রশ্ন"), (95.05, "আজও রয়ে গেছে।"), (96.33, "রাজকুমার যদি"), (97.20, "বেঁচেই থাকেন,"), (98.45, "তাহলে তাঁর নামে"), (99.40, "পোড়ানো সেই লাশটা"), (101.10, "কার ছিল?")]


def frame(kit, t):
    s = ACT[kit["leg"]](kit, t); F = s.frame(CAP, 102.6, lens=0.08, low=0.80); F.lamps, F.mood = s.lamps[:4], getattr(s, "mood", None); return F


BODY = (0, TOP + 0.25, 0)
SHOW = [(0.0, 3.3, "mashalchi"), (4.95, 7.7, "hero"), (8.2, 11.1, "hero"), (11.3, 12.0, "hero"), (15.5, 16.6, "hero"), (17.0, 18.8, "hero"), (20.3, 23.4, lambda t: bier_at(t) + (0, 0.2, 0), 0.9), (28.7, 31.2, (0, TOP + 0.1, 0), 0.9), (32.6, 34.4, (0.4, 1.1, 1.0), 1.2), (34.8, 38.1, BODY, 0.9), (39.9, 41.2, "paper"), (45.2, 51.3, "hero"), (51.7, 54.5, "hero"), (55.3, 57.0, "sister"), (57.5, 59.3, "hero"), (59.6, 61.3, (0.3, 0.45, -2.6), 0.5), (64.8, 67.4, "proja"), (68.2, 69.9, "whisper2"), (70.9, 73.1, "hero"), (75.0, 78.0, "hero"), (79.2, 81.6, "widow"), (84.9, 85.35, "judge_dhaka"), (85.5, 86.3, "judge_kolkata"), (86.5, 87.4, "judge_london"), (87.9, 88.8, "hero"), (89.2, 90.9, "hero"), (92.6, 93.7, tuple(REST + (0, 0.25, 0)), 0.9), (94.0, 95.9, BODY, 0.9), (96.5, 98.0, "prince"), (99.4, 102.5, BODY, 0.9)]
# What stays in its spot while the place changes: (second, where it is in the old place, where in the new, its height in metres)
SAME = [(CUT["room"], tuple(SH("prince", -0.38, PR_T) + (roll(CUT["room"]), 0, 0)), tuple(shoulder_bed(LIE)), 1.0), (CUT["field"], tuple(torch_night(cam_night(3.55)) + (0, 0.6, 0)), tuple(K.torch_b(_field()(3.55)) + (0, 0.6, 0)), 0.8), (CUT["shoshan"], tuple(BODY_BED), tuple(bier_at(CUT["shoshan"]) + (0, 0.23, 0)), 0.5), (CUT["morning"], BODY, BODY, 0.5), (CUT["pyre"], tuple(REST + (0, 0.23, 0)), (0, TOP + 0.23, 0), 0.5)]
