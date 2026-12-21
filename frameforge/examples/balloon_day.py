"""BALLOON DAY - Milo, Biscuit and one very slippery string."""
import numpy as np
from math import sin, cos, pi, atan2, sqrt
from functools import lru_cache
from frameforge.core.engine import V, T, I, unit, E, keys, Stage, sat, ease
from frameforge.core.cinematic import Film
from frameforge.characters import cast, dog
from frameforge.characters.profiles import CAST
from frameforge.environment import homestead as hs, aircraft, balloon
from frameforge.physics.tether import Tether

K = 0.37  # voxel units to metres: Milo stands 1.20 m
SIZE = CAST["milo"].height * K
DECK = hs.DECK


def mix(a, b, u):
    return {k: a[k] + (b[k] - a[k]) * u for k in a}


FACES = {n: cast.preset(n) for n in ("Curious", "Concerned", "Surprised", "Amused", "Delighted", "Proud", "Afraid", "Relieved")}
FACES["Beam"] = dict(FACES["Proud"], roll=0, yaw=0, gx=0, gy=0, smile=.072, gap=.09)
FACES["Gasp"] = dict(FACES["Surprised"], gap=.17, eyes=1.38, brow=.075)
FACES["Oof"] = dict(FACES["Concerned"], eyes=.95, roll=.05, gx=0, gy=0, smile=-.05, gap=.03)
FACES["Laugh"] = dict(FACES["Delighted"], roll=0, gap=.15)


def acting(t, *rows, **kw):
    """rows of (time, face); quick, eased changes with small overshoot in the brows."""
    a = FACES[rows[0][1]]
    for (t0, _), (t1, n) in zip(rows, rows[1:]):
        a = mix(a, FACES[n], E(t, t1, t1 + .20))
    a = dict(a)
    a.update(kw)
    a["blinks"] = kw.get("blinks", (.7, 2.9, 5.1))
    a["look"] = CAST["milo"]
    return a


def boy(s, p, yaw, t, face, hands=None, **kw):
    """Draw Milo in metres. hands maps side to a world grip point. Returns the root matrix."""
    M = T(*p, 0, yaw) @ np.diag([K, K, K, 1.0])
    inv = np.linalg.inv(M @ np.diag([CAST["milo"].height] * 3 + [1]))
    if hands:
        kw["reach"] = {k: (inv @ np.append(h, 1))[:3] for k, h in hands.items()}
    q = Stage()
    q.heads = []
    cast.person(q, t, (0, 0, 0), 0, mood=face, **kw)
    d = np.array(q.data)
    A = np.tile(np.eye(4), (len(d), 1, 1))
    A[:, :3] = d[:, :12].reshape(-1, 3, 4)
    d[:, :12] = (M @ A)[:, :3].reshape(-1, 12)
    s.data += list(d)
    s.head = M @ q.heads[0]
    return M


def finger(p):
    """The string runs through the curled fingers, just ahead of the palm centre."""
    return p


def film(t, eye, tgt, fov, focus=None, ap=.006, sh=None, shake=1.0, **kw):
    s = Film()
    s.t = t + kw.pop("clock", 0.0)
    e, g = np.array(eye, float), np.array(tgt, float)
    d = np.linalg.norm(g - e)
    k = .0022 * d * shake
    n = lambda a: sin(a * 1.31 + .4) * .6 + sin(a * 2.17 + 1.9) * .4
    g = g + V(n(t), n(t + 9), 0) * k
    s.cam = (e, g, fov, d if focus is None else focus)
    s.aperture = ap
    s.shadow = sh or (V(*tgt), 4.0)
    for a, b in kw.items():
        setattr(s, a, b)
    return s


breeze = lambda k=1.0: (lambda t, c: V(.55 + .3 * sin(t * 1.3) + .18 * sin(t * 2.9 + 1), .05 * sin(t * 2.1), .22 * sin(t * .9 + .5)) * k)

# ---------------------------------------------------------------- 1. the door
TH_OPEN = 1.47


def swing(t):
    return TH_OPEN * (.10 * E(t, .72, 1.02) + .90 * E(t, .92, 1.98)) + .035 * sin((t - 1.95) * 9) * np.exp(-(t - 1.95) * 4) * (t > 1.95)


def grip(th):
    m = T(*hs.HINGE, 0, th) @ T(*hs.LEVER)
    return (m @ np.array([-.055, 0, -.075, 1]))[:3]


def boy1(t):
    g = grip(min(swing(t), .80))
    a = V(g[0] + .17, DECK, g[2] - .47)
    walk = 1.05 * max(0, t - 2.72 - .25) + .5 * 1.05 * .5 * sat((t - 2.72) / .5) ** 2
    u = E(t, 2.35, 3.0)
    return V(a[0] * (1 - u) + .06 * u, DECK, a[2] + walk), walk


def hand1(t):
    p, _ = boy1(t)
    return p + V(.235, .70 + .012 * sin(t * 7), .155)


@lru_cache(None)
def sim1():
    return Tether(hand1, lambda t, c: breeze(.12)(t, c) + V(0, 0, -.2 * (t > 2.8)), lambda t: .50, 4.4, length=1.02, n=22, floor=DECK + .01)


def dog1(t):
    d = 1.55 * max(0, t - 1.62) - .5 * .35 * max(0, t - 2.9) ** 2
    return V(-.085 - .42 * E(t, 2.35, 3.2), DECK, -1.22 + d), d


def door_shot(t):
    u = E(t, 0, 4.2)
    s = film(t, V(.62 + .30 * u, 1.22 - .02 * u, 3.62 + .55 * u), V(.02 + .06 * u, 1.22 - .10 * u, 0), 37, 3.62 - .55 * E(t, 2.0, 3.6), .0045, (V(0, 1, .6), 3.6))
    hs.setting(s, far_trees=False)
    s.ambient = 1.12
    lever = E(t, .34, .56) - E(t, .95, 1.12)
    hs.draw_door(s, swing(t), lever)
    p, w = boy1(t)
    f = acting(t, (0, "Amused"), (.1, "Beam"), (2.6, "Laugh"), (3.35, "Beam"), pitch=.03, yaw=-.22 * E(t, 1.2, 1.7) + .22 * E(t, 2.5, 3), gx=-.5 * E(t, 1.2, 1.7) + .5 * E(t, 2.5, 3))
    let = E(t, 1.62, 1.95)
    rest = p + V(-.235, .43, .03)
    left = grip(swing(t)) * (1 - let) + rest * let
    boy(s, p, 0, t, f, {-1: left, 1: hand1(t)}, walk=w / (1.51 * SIZE) if w else 0)
    m, st = sim1().at(t)
    balloon.draw(s, m, st)
    dp, dd = dog1(t)
    P, ph = dog.trot(dd, E(t, 1.55, 1.85))
    P["neck"] = (.02, .25 * E(t, 2.9, 3.5))
    P["head"] = (.02 + .02 * sin(t * 9), .30 * E(t, 3.0, 3.6), .12 * E(t, 3.2, 3.6))
    B, *_ = dog.pose(**P, wag=.55 * sin(t * 17), tail=(.17, .03))
    dog.draw(s, T(*dp, 0, -.18 * E(t, 2.3, 2.9)), B, .16 + .05 * sin(t * 21))
    s.rules = dict(subjects=[("door", V(0, 1.3, 0), .02)])
    s.physical = {"clearance": [DECK, DECK + .025 + hs.DOOR_H, max(m[1, 3] + .16, s.head[1, 3] + .28)], "door": np.array([hs.DOOR_W, hs.DOOR_H, .045])}
    return s


# ---------------------------------------------------------------- 2. the garden path
SP = .92


def boy2(t):
    return V(.05, .037, 4.2 + SP * t)


def hand2(t):
    f = SP * t / (1.51 * SIZE)
    return boy2(t) + V(.245, .72 + .016 * sin(4 * pi * f), .16)


GUST = lambda t, a: E(t, a, a + .5)


@lru_cache(None)
def sim2():
    return Tether(hand2, lambda t, c: breeze(.8)(t, c) + V(2.4, 0, .4) * GUST(t, 2.7), lambda t: .58, 4.2, length=1.15, n=24, floor=.01)


def path_shot(t):
    b = boy2(t)
    u = E(t, 0, 4)
    s = film(t, b + V(-1.15 - .15 * u, .82 + .10 * u, 3.15), b + V(.36 + .04 * u, .90 + .07 * u, 0), 43, None, .006, (b + V(0, .5, 0), 3.4), clock=4.2, gust=1 + 2.2 * GUST(t, 2.7))
    hs.setting(s)
    hs.draw_door(s, TH_OPEN)
    hs.lawn(s, s.cam[0], 11)
    f = acting(t, (0, "Beam"), (1.0, "Laugh"), (1.9, "Beam"), (3.0, "Curious"), yaw=.42 * E(t, .5, .9) - .42 * E(t, 2.0, 2.4) + .15 * E(t, 3, 3.3), pitch=.10 - .30 * E(t, 3.0, 3.3), roll=0)
    f["open_hand"] = {}
    boy(s, b, 0, t, f, {1: hand2(t)}, walk=SP * t / (1.51 * SIZE) + .3)
    m, st = sim2().at(t)
    balloon.draw(s, m, st)
    d = SP * t
    P, ph = dog.trot(d + .1, .8, .60)
    P["head"] = (.10, -.42 + .1 * sin(t * 1.3), .06)
    P["neck"] = (.05, -.20)
    B, *_ = dog.pose(**P, wag=.5 * sin(t * 15), tail=(.16, .04))
    dog.draw(s, T(.70, .037, b[2] + .10), B, .20 + .05 * sin(t * 20), blow=(.012 * GUST(t, 2.7), 0, 0))
    s.rules = dict(anchor=b, subjects=[("Milo", b + V(0, .8, 0), .05), ("balloon", m[:3, 3], 0)])
    s.physical = {"paws": [.037, .037]}
    return s


# ---------------------------------------------------------------- 3. the string slips
B3 = V(.05, .037, 8.0)
HAND3 = B3 + V(.245, .74, .17)
SLIP0, SLIP1 = .72, 1.72


def slip3(t):
    return .50 + .06 * E(t, .3, .7) + .26 * E(t, SLIP0, 1.05) + .36 * E(t, 1.02, SLIP1) ** 1.6


@lru_cache(None)
def sim3():
    return Tether(lambda t: HAND3 + V(.012, .02, .0) * E(t, .1, .6) if t < SLIP1 else None, lambda t, c: V(1.15 + .5 * sin(t * 5), 0, .1) * (1 - .85 * E(t, 1.5, 2.0)), slip3, 5.2, length=1.12, n=30, floor=.02, lift=4.6)


def slip_shot(t):
    h = HAND3 + V(.012, .02, 0) * E(t, .1, .6)
    s = film(t, h + V(.30, .05, .92), h + V(-.09, .09 + .07 * E(t, 1.3, 2.1), -.02), 34, .955, .010, (B3 + V(0, .7, 0), 1.6), shake=.7, clock=8.2, gust=3.2, near=.04)
    hs.setting(s)
    hs.lawn(s, s.cam[0], 9)
    f = acting(t, (0, "Curious"), (.95, "Concerned"), (1.75, "Gasp"), yaw=.55, gx=.8, gy=-.4, pitch=.12 - .3 * E(t, 1.75, 2.05), roll=0)
    f["open_hand"] = {1: .16 * E(t, .72, 1.0) + .84 * E(t, 1.50, 1.74) - .35 * E(t, 1.9, 2.1)}
    boy(s, B3, 0, t, f, {1: h - V(0, 0, .035)})
    m, st = sim3().at(t)
    balloon.draw(s, m, st)
    s.rules = dict(contacts=[("string in fingers", sim3().point(t, slip3(t)), h, .03)] if t < SLIP1 - .02 else [])
    return s


# ---------------------------------------------------------------- 4. the grab
def hop(t, a, up, g=9.80665):
    """Ballistic hop: height from take-off speed. Returns (height, airborne fraction)."""
    d = 2 * up / g
    u = t - a
    return (up * u - .5 * g * u * u, u / d) if 0 < u < d else (0.0, 0.0 if u <= 0 else 1.0)


T4 = 2.05  # continues sim3 from this time


def grab_shot(t):
    y, _ = hop(t, .52, 1.75)
    pre = E(t, .26, .48) - E(t, .50, .60) + .8 * (E(t, .86, .93) - E(t, .95, 1.2))
    b = B3 + V(0, y, .10 * E(t, .5, .9))
    s = film(t, V(.62, .26, 11.35), V(.52, 1.28 + .42 * E(t, .75, 2.75), 8.0), 54, 3.45, .0030, (B3 + V(0, .8, 0), 2.8), clock=10.3, gust=2.0)
    hs.setting(s)
    hs.draw_door(s, TH_OPEN)
    hs.lawn(s, s.cam[0], 9)
    m, st = sim3().at(T4 + t * .74)
    tip = st[-1]
    f = acting(t, (0, "Gasp"), (1.55, "Oof"), pitch=-.42 - .16 * E(t, .8, 1.8), yaw=.28, gx=.3, gy=.9, roll=0, blinks=(1.9,))
    f["open_hand"] = {1: 1 - .8 * (E(t, .70, .80) - E(t, 1.0, 1.2)), -1: .8}
    want = b + V(.17, 1.17, .20)
    low = b + V(.30, .55, .22)
    q = E(t, .10, .52)
    r = low * (1 - q) + want * q
    r = r + (b + V(.24, .98, .24) - r) * E(t, 1.35, 1.9)
    l0 = b + V(-.30, .62 + .14 * E(t, .4, .7) - .10 * E(t, 1.2, 1.6), .10)
    boy(s, b, .10, t, f, {1: r, -1: l0}, jump=.42 * (E(t, .50, .60) - E(t, .78, .87)) , dip=0)
    balloon.draw(s, m, st)
    # Biscuit springs on his hind legs
    k = E(t, .62, .86) - E(t, 1.22, 1.52)
    k2 = E(t, 1.62, 1.84) - E(t, 2.2, 2.5)
    r_ = max(k, k2)
    P = dict(root=(0, .10 * r_, -.12 * r_), pitch=.72 * r_, neck=(.10 + .18 * r_, -.05), head=(.42 - .1 * r_, -.05, 0),
             paws={("f", -1): (0, .36 * r_, -.16 * r_, 1.1 * r_), ("f", 1): (0, .40 * r_, -.12 * r_, 1.2 * r_), ("h", 1): (0, 0, -.02 * r_, 0), ("h", -1): (0, 0, -.02 * r_, 0)})
    B, *_ = dog.pose(**P, wag=.4 * sin(t * 16), tail=(.20, .04), ears=(.12, 0))
    bark = max(0, sin((t - .72) * 11)) * (.7 < t < 1.25) + max(0, sin((t - 1.7) * 11)) * (1.7 < t < 2.2)
    dog.draw(s, T(.86, .037, 7.80, 0, -.35), B, .10 + .42 * bark, tongue=bark < .3)
    s.rules = dict(subjects=[("Milo", b + V(0, .8, 0), 0)])
    return s


# ---------------------------------------------------------------- 5. away it goes
def b5(t):
    return V(.75 + .30 * t + .08 * t * t, 4.0 + 2.2 * t + .75 * t * t, 9.3 + .35 * t)


@lru_cache(None)
def sim5():
    return Tether(lambda t: b5(t) - V(0, .30, 0), lambda t, c: V(.35, 1.4 + .3 * t, .3), lambda t: .10, 3.6, start=b5(0), length=1.12, n=26, lift=2)


def down_shot(t):
    c = b5(t)
    m, st = sim5().at(t, .3 * t)
    g = V(.42, .55, 8.1)
    w = unit(c - g)
    side = unit(np.cross(w, V(1, 0, 0)))
    s = film(t, c + w * (1.35 + .22 * t) - side * (.40 + .05 * t) + V(-.12, 0, 0), g + V(0, 0, 0), 56, None, .0012, (V(.6, .5, 7.2), 9), clock=13.1, gust=1.5, shake=.5)
    s.cam = (*s.cam[:3], 1.6 + .9 * t)
    hs.setting(s)
    hs.draw_door(s, TH_OPEN)
    hs.lawn(s, V(0, 0, 8), 9)
    balloon.draw(s, m, st)
    f = acting(t, (0, "Oof"), pitch=-.62, yaw=.1, gx=.1, gy=1, roll=0)
    f["open_hand"] = {1: 1, -1: .6}
    boy(s, B3 + V(0, 0, .1), .15, t, f, {1: B3 + V(.24, .98 + .02 * sin(t * 6), .30)})
    B, *_ = dog.pose(neck=(.25, 0), head=(.45, 0, 0), wag=.35 * sin(t * 9), tail=(.10, .02))
    dog.draw(s, T(.86, .037, 7.80, 0, -.35), B, .08, tongue=False, shells=8)
    s.rules = dict(anchor=c, subjects=[("balloon", c, 0)])
    return s


# ---------------------------------------------------------------- 6. the aeroplane
ALT = 640.0
CL = (270.0, 610.0, .515)
PASS = 2.45


def plane6(t):
    u = t - PASS
    return V(-2.7 - .6 * u, ALT + 2.7 - .5 * u, 1.0 + 52 * u)


def wake(t, c):
    u = t - PASS - .10
    if u < 0:
        return V(0, 0, 0)
    k = np.exp(-u * 1.35)
    return V(5 * sin(u * 8.5) + 1, -10 + 5 * cos(u * 9), -5 + 5 * sin(u * 6)) * k


@lru_cache(None)
def sim6():
    c0 = V(0, ALT, 0)
    return Tether(lambda t: V(.10 * sin(t), ALT - .45 + .05 * t, 0) if t < PASS + .06 else None, lambda t, c: V(.4 * sin(t * 1.1), .5, .2) if t < PASS else V(0, -2.2, 1.0), lambda t: .25, 4.2, start=c0, length=1.12, n=26, lift=4.0, push=wake)


def sky_shot(t):
    m, st = sim6().at(t)
    c = m[:3, 3]
    u = E(t, 1.2, PASS + .9)
    k = np.exp(-max(0, t - PASS) * 3.2) * (t > PASS - .25)
    s = film(t, V(-.42, ALT + .06, 2.75), V(-.10, ALT + .20, -.4) + (V(c[0] * .45, ALT + (c[1] - ALT) * .62 + .1, -.4) - V(-.10, ALT + .20, -.4)) * E(t, PASS + .02, PASS + 2.3) + .011 * k * V(sin(t * 47), cos(t * 41), 0), 50, 2.7 + 6 * (E(t, 1.7, 2.3) - E(t, PASS + .1, PASS + .5)), .0045, (c, 8), clock=16.2)
    s.clouds, s.cloud_steps, s.fog = CL, 72, .00026
    s.cloud_wind = (330 + 3 * t, 260)
    s.ambient = 1.15
    hs.setting(s, near_trees=False, cottage=False)
    s.lamps = []
    M, bank, v = aircraft.coordinated(plane6, t)
    aircraft.draw(s, M @ T(0, 0, 0, 0, 0, .10 * sin(t * 1.7)), .10 * cos(t * 1.7), .02, .02)
    balloon.draw(s, m, st)
    s.rules = {}
    s.physical = {"span": np.array([11.0, 2.72, 8.28])}
    return s


OM = 11.0 / 50.0


def plane7(t):
    """A steady 27-degree turn at 50 m/s: radius v*v/(g*tan bank)."""
    R = 50.0 ** 2 / (9.80665 * np.tan(.47))
    a = 50 * t / R
    return V(R * (1 - cos(a)), ALT - 20 + 1.2 * t, R * sin(a))


def turn_shot(t):
    M, bank, v = aircraft.coordinated(plane7, t)
    # roll in from level over the first second
    M = M @ T(0, 0, 0, 0, 0, bank * (1 - E(t, -.4, 1.1)))
    p = plane7(t)
    f = unit(plane7(t + .05) - plane7(t - .05))
    right = np.cross(V(0, 1, 0), f)
    u = E(t, 0, 3.2)
    eye = p + f * (9.5 - 7.5 * u) + right * -(16.5 - 1.0 * u) + V(0, 3.6 + .9 * u, 0)
    s = film(t, eye, p + f * (-.4 - .8 * u) + V(0, .15, 0), 50, None, .0008, (p, 9), clock=19.6, shake=1.2)
    s.clouds, s.cloud_steps, s.fog = CL, 72, .00026
    s.cloud_wind = (900, 640)
    s.ambient = 1.15
    hs.setting(s, near_trees=False, cottage=False)
    s.lamps = []
    aircraft.draw(s, M, .22 * (E(t, -.3, .3) - E(t, .7, 1.2)), .05, .06)
    s.rules = dict(anchor=p, subjects=[("aircraft", p, .1)])
    s.physical = {"span": np.array([11.0, 2.72, 8.28])}
    return s


# ---------------------------------------------------------------- 7. the chase
V7 = 6.6


def dog7(t):
    return 26 + V7 * t


def b7(t):
    return V(.35 + .25 * sin(t * 1.6), 2.75 - .26 * t + .10 * sin(t * 3.1), 27.0 + 6.52 * t)


@lru_cache(None)
def sim7():
    return Tether(lambda t: b7(t) - V(0, .30, 0), lambda t, c: V(.2 + .3 * sin(t * 4), 1.2, 6.9 + .5 * sin(t * 5)), lambda t: .10, 3.8, start=b7(0), length=1.12, n=26, lift=2)


def chase_shot(t):
    z = dog7(t)
    u = E(t, 0, 3.4)
    s = film(t, V(-3.25 + .30 * u, .62 + .06 * u, z + 1.55 - .9 * u), V(0, 1.02, z + .22), 53, 3.3, .0050, (V(0, .4, z + .3), 3.2), clock=22.8, gust=1.8, shake=2.2)
    hs.setting(s)
    hs.meadow(s, s.cam[0], radius=15)
    P, ph = dog.gallop(V7 * t + .4)
    P["neck"] = (P["neck"][0] + .10, 0)
    P["head"] = (P["head"][0] + .22, 0, 0)
    B, *_ = dog.pose(**P, wag=.12 * sin(t * 8))
    dog.draw(s, T(0, 0, z), B, .30 + .10 * sin(2 * pi * ph), blow=(0, .004, -.018))
    m, st = sim7().at(t)
    balloon.draw(s, m, st)
    # Milo gives chase in the distance
    f = acting(t, (0, "Oof"), pitch=-.1, yaw=0, roll=0)
    bz = 21.5 + 2.7 * t
    boy(s, V(.9, 0, bz), 0, t, f, run=2.7 * t / (2.66 * SIZE), run_lean=.16)
    s.rules = dict(anchor=V(0, 0, z), subjects=[("Biscuit", V(0, .45, z), .02)])
    return s


# ---------------------------------------------------------------- 8. the leap (0.42x time)
SLOW = .42
Z8, UP8, VZ8 = 50.0, 3.15, 4.3
T0 = .17  # sim seconds: take-off
CATCH = T0 + UP8 / 9.80665  # apex


def trunk8(q):
    """Centre-of-mass arc: ballistic between take-off and landing."""
    d = 2 * UP8 / 9.80665
    u = np.clip(q - T0, 0, d)
    y = UP8 * u - .5 * 9.80665 * u * u
    if q < T0:
        y = -.075 * sin(pi * sat(q / T0)) ** 2
    if q > T0 + d:
        y = -.07 * sin(pi * sat((q - T0 - d) / .22))
    e = max(0.0, q - T0 - d)
    return V(0, y, Z8 + VZ8 * (min(q, T0 + d) + .10 * (1 - np.exp(-e / .10))))


def pose8(q):
    d = 2 * UP8 / 9.80665
    a = E(q, T0 - .05, T0 + .16)
    b = E(q, T0 + d * .55, T0 + d * .98)
    P = dict(root=(0, 0, 0), pitch=.48 * a - .74 * b + .28 * E(q, T0 + d, T0 + d + .2), flex=.30 * (1 - a) - .22 * a + .35 * b,
             neck=(.20 * a, 0), head=(.34 * a - .22 * b, 0, 0), ears=(.35 + .5 * b, -.4 * a + .5 * b), tail=(.26 - .1 * a + .2 * b, .04))
    fy, fz = .36 * a - .30 * b, .10 * a + .12 * b
    P["paws"] = {("f", k): (0, max(0, fy + .03 * k * a), fz - .20 * a * (1 - b), 1.25 * a * (1 - b)) for k in (-1, 1)}
    P["paws"].update({("h", k): (0, .10 * a * (1 - .2 * b) * E(q, T0 + .05, T0 + .22), (-.20 * a + .34 * b) + .02 * k, .9 * a * (1 - b)) for k in (-1, 1)})
    return P


def mouth8(q):
    B, hd, nk, tip = dog.pose(**pose8(q))
    return (T(*trunk8(q)) @ hd @ np.append(dog.MOUTH, 1))[:3]


@lru_cache(None)
def sim8():
    g = mouth8(CATCH)
    c0 = g + V(.0, 1.02, .10)
    free = lambda q: c0 + V(.12 * (CATCH - q), .55 * (CATCH - q), -.9 * (CATCH - q)) - V(0, .30, 0)
    # Before the catch the envelope follows its drift; afterwards the jaws own the string.
    return Tether(lambda q: free(q) if q < CATCH else mouth8(q), lambda q, c: V(.3, .2, 1.2), lambda q: .10 if q < CATCH else .82, 2.2, start=free(0) + V(0, .30, 0), length=1.12, n=30, fps=240, sub=4)


def leap_shot(t):
    q = t * SLOW
    p = trunk8(q)
    m, st = sim8().at(q)
    u = E(t, 0, 2.7)
    s = film(t, V(-2.2 + .2 * u, .36 + .10 * u, Z8 + 6.3 + .3 * u), V(.05, 1.28 + .10 * sin(pi * u), p[2] + .30), 47, None, .0065, (p + V(0, .6, .2), 2.8), clock=26.2 + t * (SLOW - 1), gust=1.4, shake=.8)
    s.cam = (*s.cam[:3], np.linalg.norm(s.cam[0] - (p + V(0, .7, .45))))
    hs.setting(s)
    hs.meadow(s, s.cam[0], radius=15)
    B, *_ = dog.pose(**pose8(q), wag=.2 * sin(q * 10))
    jaw = .12 + .48 * E(q, T0 + .08, CATCH - .07) - .56 * E(q, CATCH - .045, CATCH + .01)
    dog.draw(s, T(*p), B, max(.03, jaw), tongue=q < CATCH - .03, blow=(0, -.012 * np.sign(q - CATCH) * 0, -.012))
    balloon.draw(s, m, st)
    s.rules = dict(subjects=[("Biscuit", p + V(0, .5, 0), 0)])
    if q > CATCH + .02:
        i = int(round(.82 / (1.12 / 29)))
        s.rules["contacts"] = [("string in jaws", st[i], mouth8(q), .06)]
    return s


# ---------------------------------------------------------------- 9. good dog
D9 = T(0, 0, 58.0, 0, pi / 2 - .25)  # Biscuit faces +X
B9 = V(.60, 0, 57.56)


def sit(t, up=0.0, turn=0.0, roll=0.0, tilt=0.0, breath=0.0):
    """Seated dog: croup down, hocks folded, straight forelegs."""
    return dict(root=(0, -.115 + .004 * breath, .0), pitch=.60, flex=.10, neck=(-.12 + up * .5, turn * .5), head=(-.34 + up * .5, turn * .5, roll),
                paws={("f", 1): (0, 0, -.055, 0), ("f", -1): (0, 0, -.055, 0), ("h", 1): (.03, 0, .19, -.55), ("h", -1): (-.03, 0, .19, -.55)}, tail=(-.10, -.03), ears=(tilt, 0))


def mouthw(M, P):
    B, hd, nk, tip = dog.pose(**P)
    return (M @ hd @ np.append(dog.MOUTH, 1))[:3], B, hd


def P9(t):
    return sit(t, .30 + .10 * E(t, .8, 1.3) + .03 * sin(t * 5), 0, .12 * E(t, 1.6, 2.1) - .12 * E(t, 3.0, 3.4), .05 * sin(t * 4), sin(t * 9))


@lru_cache(None)
def sim9():
    return Tether(lambda t: mouthw(D9, P9(t))[0], breeze(.9), lambda t: .82, 5.0, length=1.12, n=26, floor=.02)


def hug_shot(t):
    run = 2.35 * (min(t, .95) - .0) - .5 * 1.7 * max(0, min(t, .95) - .35) ** 2
    tot = 2.35 * .95 - .5 * 1.7 * .6 ** 2
    x = B9[0] + (tot - run)
    b = V(x, 0, B9[2])
    u = E(t, 0, 4.2)
    s = film(t, V(.72 - .10 * u, .86 + .02 * u, 61.25 - .55 * u), V(.36, .93 + .06 * u, 58), 42, None, .0060, (V(.4, .6, 58), 2.6), clock=29.0, gust=1.0)
    hs.setting(s)
    hs.meadow(s, s.cam[0], radius=15)
    P = P9(t)
    mp, B, hd = mouthw(D9, P)
    B, *_ = dog.pose(**P, wag=.65 * sin(t * 19))
    dog.draw(s, D9, B, .035, blink=.75 * (E(t, 1.7, 1.95) - E(t, 2.75, 3.0)), tongue=False)
    m, st = sim9().at(t)
    balloon.draw(s, m, st)
    f = acting(t, (0, "Gasp"), (.45, "Beam"), (1.25, "Laugh"), (2.6, "Beam"), (3.3, "Laugh"), pitch=.20 * E(t, .7, 1.1), yaw=-.30 * E(t, .8, 1.2), roll=-.10 * E(t, 1.3, 1.8), gy=-.4, gx=-.6, blinks=(.8,))
    # strokes along the crown: hand follows the actual head transform
    st_ = E(t, 1.15, 1.55) - E(t, 3.45, 3.9)
    a = sin((t - 1.5) * 5.2)
    crown = (D9 @ hd @ np.array([.030, .775, .405 - .030 * a, 1]))[:3]
    y9 = -pi / 2 + 1.12 * E(t, .62, 1.10)
    R9 = T(0, 0, 0, 0, y9)[:3, :3]
    idle = b + R9 @ V(-.26, .52, .10)
    far = b + R9 @ V(.27, .50 + .05 * sin(t * 8) * (t < 1.2), .12)
    hands = {1: far * (1 - st_) + crown * st_} if False else {-1: idle, 1: far}
    k = -1
    hands[k] = hands[k] * (1 - st_) + (crown + V(0, .030, 0)) * st_
    f["open_hand"] = {k: .5 * st_}
    go = t < .95
    lean = .16 * st_
    boy(s, b, y9, t, dict(f, bend=0), hands, **(dict(run=run / (2.66 * SIZE), run_lean=.10) if go and t < .93 else {}))
    s.rules = dict(subjects=[("Biscuit", V(0, .5, 58), 0), ("grip", mp, 0)])
    s.physical = {"grip": [st[int(round(.82 / (1.12 / 25)))][1], mp[1]]}
    return s


# ---------------------------------------------------------------- 10. one bark
BARK = 2.18


def P10(t):
    up = .30 + .30 * E(t, .55, .95) - .10 * E(t, 1.7, 1.95) + .14 * E(t, BARK - .02, BARK + .07) - .10 * E(t, BARK + .14, BARK + .3) + .22 * E(t, BARK + .42, BARK + .8)
    return sit(t, up, .0, .20 * (E(t, .95, 1.25) - E(t, 1.7, 1.95)), .16 * E(t, .5, .7) - .10 * E(t, BARK + .5, BARK + .8), sin(t * 9))


@lru_cache(None)
def sim10():
    return Tether(lambda t: mouthw(D9, P10(t))[0] if t < BARK + .035 else None, breeze(.8), lambda t: .82, 7.4, length=1.12, n=26, floor=.02, lift=4.4)


@lru_cache(None)
def head10():
    return np.mean([(D9 @ mouthw(D9, P10(t))[2] @ V4(0, .705, .47))[:3] for t in (.2, 1.4, 2.2, 3.2)], 0)


def V4(*a):
    return np.array([*a, 1.0])


def bark_shot(t):
    P = P10(t)
    mp, B, hd = mouthw(D9, P)
    B, *_ = dog.pose(**P, wag=.5 * sin(t * 17) * (1 - E(t, BARK + .3, BARK + .5)))
    u = E(t, 0, 3.6)
    h = head10() + V(.035, .045 + .04 * E(t, BARK + .3, 3.4), .01)
    s = film(t, h + V(.98 - .05 * u, -.03, .92 - .05 * u), h, 29, None, .0070, (V(.2, .6, 58), 1.8), clock=33.2, gust=1.0, near=.04)
    hs.setting(s)
    hs.meadow(s, s.cam[0], radius=12)
    jaw = .035 + .62 * (E(t, BARK - .05, BARK + .05) - E(t, BARK + .12, BARK + .24)) + .10 * E(t, BARK + .55, BARK + .8)
    bl = max(E(t, 1.30, 1.36) - E(t, 1.40, 1.47), .55 * (E(t, BARK - .04, BARK + .03) - E(t, BARK + .16, BARK + .24)), E(t, 2.98, 3.03) - E(t, 3.06, 3.13))
    dog.draw(s, D9, B, jaw, blink=bl, tongue=jaw > .08)
    m, st = sim10().at(t)
    balloon.draw(s, m, st)
    s.rules = dict(subjects=[("Biscuit", h, .1)])
    if t < BARK:
        s.rules["contacts"] = [("string in teeth", st[int(round(.82 / (1.12 / 25)))], mp, .05)]
    return s


T11 = BARK + 1.05


def fly11(t):
    return V(40 * (2.75 - t), 31 + .4 * t, 158 - 50)


def end_shot(t):
    """Behind the pair: the balloon climbs, the aeroplane waggles its wings."""
    u = E(t, 0, 5.2)
    s = film(t, V(.52 + .1 * u, .60 + .05 * u, 55.0 - .5 * u), V(.52, 1.12 + .52 * E(t, .2, 4.0), 58), 57, 3.1, .0022, (V(.5, .8, 58), 3.0), clock=36.8, gust=1.2)
    s.clouds = (420.0, 900.0, .54)
    s.cloud_steps = 64
    s.cloud_wind = (240, 0)
    hs.setting(s)
    hs.meadow(s, s.cam[0], radius=14)
    P = sit(t, .55 + .2 * E(t, 0, 1.5), -.0 + .55 * (E(t, 2.3, 2.6) - E(t, 3.5, 3.8)), .10 * (E(t, 2.4, 2.8) - E(t, 3.4, 3.8)), .08, sin(t * 9))
    D = T(.10, 0, 57.92, 0, .05)
    wg = E(t, 2.9, 3.4)
    B, *_ = dog.pose(**P, wag=(.12 + .6 * wg) * sin(t * (6 + 0) if wg <= 0 else t * 17))
    dog.draw(s, D, B, .10, tongue=False)
    b = V(.92, 0, 58.0)
    shrug = E(t, .55, .85) - E(t, 1.9, 2.3)
    pat = E(t, 2.75, 3.15)
    f = acting(t, (0, "Gasp"), (1.0, "Oof"), (2.5, "Beam"), pitch=-.45 + .42 * (E(t, 2.0, 2.4) - E(t, 3.3, 3.8)), yaw=-.75 * (E(t, 2.0, 2.4) - E(t, 3.4, 3.9)), roll=0)
    f["open_hand"] = {1: .9 * shrug, -1: .9 * shrug + .3 * pat}
    B0, hd, nk, _ = dog.pose(**P)
    crown = (D @ hd @ np.array([.02, .83, .35 + .02 * sin(t * 6), 1]))[:3]
    lo = {k: b + V(k * .25, .44, .04) for k in (-1, 1)}
    hi = {k: b + V(k * .40, .70, .14) for k in (-1, 1)}
    hands = {k: lo[k] * (1 - shrug) + hi[k] * shrug for k in (-1, 1)}
    mid = b + V(-.34, .86, .02)
    hands[-1] = hands[-1] * (1 - pat) + (mid + (crown - mid) * E(t, 2.95, 3.3)) * pat
    boy(s, b, 0, t, f, hands)
    c0 = V(.75, 1.75, 58.6)
    c = c0 + V(.13 * t + .05 * sin(t * 1.4), .92 * t, 1.05 * t)
    m = T(*c, .05 * sin(t * 1.9), 0, .07 * sin(t * 1.5 + 1))
    k = balloon.knot(m)
    st = np.array([k + V(-.03 * sin(i * .28 + t * 2.4) * (i / 14), -i * .043, -.05 * (i / 25) ** 1.3 + .02 * sin(i * .33 - t * 2.9) * i / 25) for i in range(26)])
    balloon.draw(s, m, st)
    M, bank, v = aircraft.coordinated(fly11, t)
    wgl = .42 * sin((t - 1.6) * 5.0) * (E(t, 1.6, 2.0) - E(t, 4.0, 4.6))
    aircraft.draw(s, M @ T(0, 0, 0, 0, 0, wgl), .3 * cos((t - 1.4) * 5) * (1.6 < t < 4.3), .02)
    s.rules = dict(subjects=[("Biscuit", V(.1, .5, 58), 0), ("Milo", b + V(0, .8, 0), 0)])
    return s


SHOTS = dict(door=(door_shot, 4.2), path=(path_shot, 3.7), slip=(slip_shot, 2.2), grab=(grab_shot, 2.7), down=(down_shot, 2.9), sky=(sky_shot, 3.4), turn=(turn_shot, 3.0), chase=(chase_shot, 3.4), leap=(leap_shot, 2.35), hug=(hug_shot, 4.1), bark=(bark_shot, 3.4), end=(end_shot, 5.4))


def scene(t, shot="door"):
    return SHOTS[shot][0](t)
