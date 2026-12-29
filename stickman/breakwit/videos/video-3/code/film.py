"""Why This Man Paid His Own Killer.
    film.py check
    film.py frames OUT.png t...   (FULL=1: every picture in full size too; DRAFT=1: quick, rough light)
    film.py film OUT.mp4 [from] [to]"""
import os
import sys
import time
from dataclasses import replace
from math import cos, pi, radians, sin

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, *[".."] * 5)
sys.path[:0] = [ROOT, HERE]
import place as PL                                                                                 # noqa: E402
from stickman.live import people                                                                   # noqa: E402
from stickman.live.act import Mocap, Posed, fade                                                   # noqa: E402
from stickman.live.fly import Plan, Stop                                                           # noqa: E402

C = people.library(HERE)
from stickman.sable.sable import _yaw                                                              # noqa: E402
TYPE = os.path.join(HERE, "..", "..", "video-2", "code", "fonts", "ArchivoBlack-Regular.ttf")
END, FPS = 59.5, 30
HX, SX, SY, V = -.56, .58, 1.38, 62                  # where the two sit, and how far they are turned
CX, TB, T_ = PL.CX, PL.TABLE, PL.TABLE + .035
H = 1.03
people.HIGH.update(rain=3.0, pane=1.0)
NONE = C.solve(C.Pose())[0]


def smooth(u):
    u = np.clip(u, 0, 1)
    return float(u * u * (3 - 2 * u))


def ramp(t, a, b):
    return smooth((t - a) / (b - a))


# ── what is said: (first word begins, last word ends, words, who speaks on screen) ──
WORDS = [(0, .86, "This man paid", ""), (.88, 2.08, "a million dollars", ""), (2.1, 3.7, "to have himself killed.", ""), (4.5, 5.54, "He hired the best", ""), (5.56, 6.6, "hitman in the world.", ""),
         (7.1, 7.8, "No name.", ""), (8.12, 8.9, "No photo.", ""), (9.3, 10.6, "And only one rule:", ""), (11.26, 12.3, "trust nobody.", ""), (13.34, 14.1, "At midnight,", ""),
         (14.46, 15.22, "the hitman walked", ""), (15.24, 16.42, "into an empty diner.", ""), (16.98, 18.7, "His target was already waiting,", ""), (19.04, 20.4, "with two cups of coffee.", ""),
         (21.12, 22.1, "The hitman sat down,", ""), (22.48, 23.42, "and laid his gun", ""), (23.46, 24.1, "on the table.", ""), (24.7, 25.62, "He looked at the coffee,", ""), (25.68, 26.75, "and smiled.", ""),
         (27.5, 29.08, "Then he switched the cups.", ""), (29.12, 30.2, "And drank.", ""), (31.18, 32.15, "“Any last words?”", "h"), (33.0, 34.9, "The man touched his red scarf.", ""),
         (35.66, 36.75, "“Six years ago,", "s"), (37.1, 37.95, "you killed the woman", ""), (38.12, 39.05, "who wore this.”", ""), (39.7, 40.85, "The hitman laughed.", ""),
         (41.42, 42.36, "“And you paid me", "h"), (42.38, 43.2, "to come here?”", "h"), (43.66, 44.56, "“It was the only way", "s"), (44.58, 45.6, "to find you.”", "s"),
         (46.28, 47.85, "The hitman reached for his gun.", ""), (48.08, 49.9, "But his hand wouldn’t move.", ""), (50.52, 52.3, "“I knew you’d switch the cups,”", "s"), (52.58, 53.25, "the man said.", ""),
         (53.7, 55.1, "“So I poisoned mine.”", "")]


def mouth(t, who, still):
    for a, b, s, w in WORDS:
        if w == who and a <= t < b - .06:
            return ("a", "e", "o", "a", "m", "e", "o", "a", "e")[int((t - a) / .105 + len(s)) % 9]
    return still


# ── the camera: seven pieces, each a plan of its own, joined by cuts ──
def walk_x(t):
    return -2.38 + 1.30 * (15.62 - t)                                             # along the pavement to the door


def scarf_fall(t):
    """Where her scarf is while it comes down."""
    u = min(max((t - 38.3) / 1.02, 0), 1)
    return (.10 + .34 * u + .10 * sin(u * 7), 9.0, .03 + 1.0 * (1 - u ** 1.35))


S = Stop
CUT = [(0, [S((CX + .375, 1.38, 1.07), 1.32, leave=4.05, turn=-6, tilt=6, push=.02),
            S((CX, 1.38, 1.14), 2.75, leave=6.35, go=1.0, turn=2, tilt=4),
            S((CX - .37, 1.38, 1.13), .98, leave=10.3, go=.85, turn=6, tilt=3, push=.02),
            S((CX - .29, 1.38, 1.105), .50, go=.62, turn=4, tilt=2, push=.02)]),
       (12.95, [S(lambda t: (walk_x(12.95 + t) * (.55 + .45 * smooth(t / 2.4)) - .55 + .40 * smooth(t / 2.4), 3.75, 2.05 - .87 * smooth(t / 2.4)), 4.9, turn=178, tilt=-1, push=.24)]),
       (15.62, [S((.297, 1.13, 1.12), 2.3, leave=1.2, turn=-45, tilt=7),
                S((.50, 1.38, 1.05), 1.1, leave=3.1, go=.68, turn=-14, tilt=8),
                S((0, 1.38, .92), .98, leave=5.04, go=.7, turn=-4, tilt=14, push=.03),
                S((-.06, 1.38, 1.05), 2.95, leave=7.04, go=.78, turn=0, tilt=8),
                S((.0, 1.2, .93), 1.02, go=.56, turn=5, tilt=16)]),
       (24.45, [S((HX + .08, 1.38, 1.16), .92, turn=9, tilt=2, push=.035)]),
       (27.25, [S((0, 1.40, .93), 1.42, leave=1.75, turn=0, tilt=16, push=.02),
                S((HX + .09, 1.38, 1.10), 1.0, go=.75, turn=7, tilt=3, push=.02)]),
       (32.55, [S((SX - .10, 1.38, 1.07), .98, leave=2.55, turn=-8, tilt=3, push=.02),
                S((SX - .15, 1.38, .955), .60, go=.52, turn=-4, tilt=3)]),
       (37.03, [S(lambda t: (.46 - .30 * smooth(t / .9), 9.6, 1.21 - .13 * smooth(t / .9)), .62, turn=0, tilt=2, push=-1.35)]),
       (38.3, [S(lambda t: tuple(np.add(scarf_fall(38.3 + t), (0, 0, .22))), 1.25, turn=0, tilt=9)]),
       (39.58, [S((HX - .01, 1.38, 1.15), 1.04, turn=8, tilt=2, push=.03)]),
       (43.38, [S((SX - .10, 1.38, 1.12), .86, turn=-9, tilt=2, push=.03)]),
       (45.8, [S((.02, 1.30, 1.02), 2.75, leave=1.85, turn=-4, tilt=7, push=.03),
               S((-.09, 1.12, .87), .82, go=.8, turn=2, tilt=13, push=.03)]),
       (50.36, [S((SX - .08, 1.38, 1.14), .80, leave=2.95, turn=-7, tilt=2, push=.03),
                S((HX + .15, 1.38, 1.10), 1.02, leave=5.85, go=1.0, turn=7, tilt=3, push=.02),
                S((.04, 1.38, 1.08), 2.6, go=1.15, turn=0, tilt=7, push=-.02)])]


class Film:
    """The pieces one after the other. A cut lies between two frames, never inside one."""

    def __init__(self, w, h):
        self.w, self.h, self.end = w, h, END
        t = [0] + [(round(a * FPS) - .5) / FPS for a, _ in CUT[1:]] + [END]
        self.cuts = t
        self.parts = [(a, Plan([replace(s) for s in stops], b - a, w, h)) for a, b, (_, stops) in zip(t, t[1:], CUT)]

    def of(self, t):
        return [p for p in self.parts if p[0] <= t or p[0] == 0][-1]

    def at(self, t):
        a, p = self.of(t)
        return p.at(min(max(t - a, 0), p.end))

    def speed(self, t):
        a, p = self.of(t)
        return p.speed(min(max(t - a, .01), p.end - .01))

    def project(self, p, t):
        a, q = self.of(t)
        return q.project(p, min(max(t - a, 0), q.end))

    def ky(self, lens):
        return self.parts[0][1].ky(lens)


CAM = Film(1080, 1920)


def onto(t, p, at):
    """A world point as it lies on the card of somebody who stands at `at`: right, up (metres), and how much bigger a near thing looks."""
    E = np.array(CAM.at(t)[0])
    d = (E - at)[:2]
    d /= np.linalg.norm(d)
    n, r, q = np.array((d[0], d[1], 0)), np.array((-d[1], d[0], 0)), np.asarray(p, float) - E
    s = np.dot(np.subtract(at, E), n) / np.dot(q, n)
    X = E + q * s - at
    return float(X @ r), float(X[2]), float(s)


# ── hands go from thing to thing; every key: (sets off, arrives, where on the card) ──
def follow(keys, t, lift=.03):
    q = None
    for a, b, w in keys:
        w = np.asarray(w(t) if callable(w) else w, float)[:2]
        if q is None:
            q = w
        elif t > a:
            u = ramp(t, a, b)
            q = q + (w - q) * u + (0, lift * sin(pi * u) * min(1, np.linalg.norm(w - q) / .15))
    return q


def last(keys, t):
    return [k for a, k in keys if a <= t or a == keys[0][0]][-1]


def wrist(x, z, side, way, high):
    s = side * .13
    return (s, z / high, (x * way / high - way * s * cos(radians(V))) / sin(radians(V)))


def place_hands(P, L_, R_, way, high):
    P = replace(P, lw=wrist(*L_, -1, way, high), rw=wrist(*R_, 1, way, high))
    J = dict(C.solve(P)[0])
    J["face"] = tuple(map(float, P.head))
    return P, J


def sit(face="calm", lean=4.0, head=(0, 6, 0), way=1, **k):
    d = dict(C.CHAIR, view=V * way, lean=(lean, 0), head=head, face=face, lh="flat", rh="flat", lw=wrist(.30 * way, T_, -1, way, 1), rw=wrist(.27 * way, T_, 1, way, 1), ld=(0, -.1, 1), rd=(0, -.1, 1))
    d.update(k)
    return replace(C.Pose(), **d)


# the hitman's body and face; his hands come from HL (the near one) and HR
h_ = lambda t, face, lean=4.0, head=(0, 6, 0): (t, sit(face, lean, head))
HK = [h_(0, "cold"), h_(5.7, "suspicious", 6, (0, 14, 0)), h_(6.8, "cold", 5, (0, 10, 0)), h_(8.9, "suspicious", 5, (0, 13, 2)), h_(10.4, "cold", 5, (0, 10, 0)),
              h_(15, "cold"), h_(22.6, "cold", 8, (0, 6, 0)), h_(23.9, "cold", 4), h_(24.95, "suspicious", 7, (0, 19, 0)), h_(26.2, "smug", 6, (0, 8, -4)), h_(27.6, "suspicious", 17, (0, 8, 0)),
              h_(29.05, "smug", 5, (0, 4, 0)), h_(29.85, "blink", -1, (0, -10, 0)), h_(30.6, "smug", 3, (0, 4, 0)), h_(31.15, "cold", 7, (0, 2, 5)), h_(39.0, "cold", 5), h_(40.15, "laughing", -5, (0, -13, 5)),
              h_(41.2, "smug", 5, (0, 2, -5)), h_(43.5, "cold", 5), h_(46.35, "cold", 11, (0, 9, 0)), h_(48.1, "shocked", 12, (0, 15, 0)), h_(49.6, "scared", 13, (0, 12, 5)),
              h_(53.3, "scared", 9, (0, 8, 0)), h_(54.55, "terrified", 7, (0, 2, 0)), h_(55.35, "terrified", 13, (0, 12, 6)), h_(56.15, "tired", 30, (0, 16, 6)), h_(56.55, "asleep", 57, (0, 24, 10)), h_(END + 9, "asleep", 57, (0, 24, 10))]
BODY = Posed(HK, END, 5, .6)
CHX, CSX = (CX + HX, SY, 0), (CX + SX, SY, 0)
HAT, SAT = (HX, SY, 0), (SX, SY, 0)


def case_at(t):
    u = ramp(t, 5.15, 6.15)
    return (CX + .168 - .335 * u, 1.28, TB + .004)


GUN = (.10, 1.10, TB + .012)
CS = .92 / 303


def cups(t):
    """Where the two cups stand: his (red) goes round the front, the other round the back."""
    a = ramp(t, 27.95, 29.0) * pi
    return {s: (s * .155 * cos(a), 1.42 + s * .17 * sin(a), TB + (.06 if s < 0 else .05) * sin(a)) for s in (-1, 1)}


GREEN = (.0, 1.84, TB)                                                          # where he puts the empty cup


def drink(t):
    """The green cup on his card while he has it in his hand: right, up, turn, size."""
    x0, z0, s0 = onto(t, cups(29.0)[1], HAT)
    x1, z1, s1 = onto(t, GREEN, HAT)
    P, J = BODY.at(t)
    R = _yaw(J, P.view)
    mx, mz = R["head"][0] * H + .028, R["head"][1] * H - .122                 # his lips
    u, back, tip = ramp(t, 29.12, 29.75), ramp(t, 30.55, 31.1), ramp(t, 29.7, 30.2) * (1 - ramp(t, 30.4, 30.75))
    rot = -14 * u * (1 - back) - 46 * tip
    a = radians(rot)
    c = np.array((-17, -36)) * CS
    q = np.array((c[0] * cos(a) - c[1] * sin(a), c[0] * sin(a) + c[1] * cos(a)))
    m = np.array((mx - q[0], mz + q[1]))
    p = np.array((x0, z0)) * (1 - u) + m * u + (0, .02 * sin(pi * u))
    p = p * (1 - back) + np.array((x1, z1)) * back
    return float(p[0]), float(p[1]), rot, (s0 * (1 - u) + u) * (1 - back) + s1 * back


def cup_wrist(p, rot=0.0):
    a = radians(rot)
    x, y = -.088, .052
    return p[0] + x * cos(a) + y * sin(a), p[1] - x * sin(a) + y * cos(a)


def gun_at(t):
    """The gun on his card while he lays it down: right, up, how flat, size."""
    u, w = ramp(t, 22.6, 23.05), ramp(t, 23.05, 23.68)
    p = np.array((.10, .86)) * (1 - u) + np.array((.27, 1.0)) * u
    s = 1.0
    if w > 0:
        x, z, s = onto(t, gun_way(t), HAT)
        p = np.array((x, z))
    return float(p[0]), float(p[1]), 1 - .38 * w, float(s), 34 * (1 - u) - 6 * u * (1 - w)


def gun_way(t):
    """Where the gun is in the room while it goes from his hand down to the table: over the cup, never through the table top."""
    w = ramp(t, 23.05, 23.68)
    d = (np.array(CAM.at(t)[0]) - HAT)[:2]
    d /= np.linalg.norm(d)
    a = np.array(HAT, float) + (-d[1] * .27, d[0] * .27, 1.0)
    e = ramp(t, 23.05, 23.45)                                                     # first out over the table, then down
    q = a * (1 - e) + np.array(GUN) * e
    q[2] = a[2] * (1 - w) + GUN[2] * w
    return q


def gun_wrist(p):
    return p[0] - .155, p[1] + .036


def card_at(t):
    """His order: brought up from below, laid on the case, taken off it, held up. -> card of whom, right, up, flat, flip, size"""
    if t < 6.5:
        x, z, s = onto(t, np.add(case_at(t), (0, 0, .104)), CSX)
        u = ramp(t, 4.62, 5.02)
        return "s", -.24 * (1 - u) + x * u, .70 * (1 - u) + z * u + .10 * sin(pi * u), 1 - .84 * u, 1, .60
    x, z, s = onto(t, np.add(case_at(t), (0, 0, .104)), CHX)
    u = ramp(t, 6.55, 7.05)
    return "h", x * (1 - u) + .335 * u, z * (1 - u) + 1.105 * u, .16 + .84 * u, cos(pi * ramp(t, 10.62, 11.05)), .60 + .22 * u


def lid(t):
    return ramp(t, .12, .60) * (1 - ramp(t, 4.0, 4.5))


on = lambda f, at, dx=0, dz=0: (lambda t: np.add(onto(t, f(t) if callable(f) else f, at)[:2], (dx, dz)))
trem = lambda t: (.0035 * sin(t * 47) * ramp(t, 47.6, 48.2), .003 * abs(sin(t * 39)) * ramp(t, 47.6, 48.2))
CK = .52
HL = [(0, 0, (.30, T_)), (6.2, 6.55, lambda t: np.add(card_at(max(t, 6.5))[1:3], (-.07, -.03))), (6.6, 6.9, lambda t: np.add(card_at(max(t, 6.5))[1:3], (-.055, -.085))), (12.9, 12.95, (.30, T_)),
      (22.1, 22.5, lambda t: gun_wrist(gun_at(t))), (23.05, 23.12, (.10, 1.0)), (24.12, 24.44, (.30, T_)), (27.45, 27.9, lambda t: cup_wrist(onto(t, cups(t)[-1], HAT))), (29.05, 29.5, (.31, T_)),
      (46.3, 47.55, lambda t: np.add(onto(t, GUN, HAT)[:2], (-.205, .055)) + trem(t)), (56.2, 56.75, (.47, T_ - .005))]
HR = [(0, 0, (.27, T_)), (27.45, 27.9, lambda t: cup_wrist(onto(t, cups(t)[1], HAT))), (29.05, 29.1, lambda t: cup_wrist(drink(t), drink(t)[2])), (31.12, 31.5, (.28, T_)),
      (54.3, 54.85, (.07, .93)), (56.2, 56.8, (.30, T_))]
HLS = [(0, "flat"), (6.35, "grip"), (12.95, "flat"), (22.2, "grip"), (23.85, "flat"), (27.75, "grip"), (29.1, "flat"), (46.5, "open"), (47.9, "claw"), (56.5, "relax")]
HRS = [(0, "flat"), (27.75, "grip"), (31.15, "flat"), (54.5, "claw"), (56.5, "relax")]


def awake(P, keys, t, spans):
    return replace(P, face=last([(a, q.face) for a, q in keys], t)) if P.face == "blink" and any(a < t < b for a, b in spans) else P


def HIT(t):
    P, J = BODY.at(t)
    P = awake(P, HK, t, ((6.6, 9), (24.7, 27.2), (31.1, 32.5), (41, 43.3), (46.2, 57)))
    if 40.2 < t < 41.15:                                                          # his shoulders shake
        k = ramp(t, 40.2, 40.35) * (1 - ramp(t, 40.95, 41.15))
        P = replace(P, lean=(P.lean[0] + 1.6 * k * sin(t * 33), 0), slump=P.slump + .8 * k * sin(t * 33 + 1), head=(P.head[0], P.head[1] + 3 * k * sin(t * 33 + .6), P.head[2]))
    if 54.4 < t < 56.3:
        P = replace(P, lean=(P.lean[0] + .8 * sin(t * 41), 0))
    m = "smirk" if 26.15 < t < 28.9 or 30.75 < t < 31.18 or 41.1 < t < 41.42 or 43.1 < t < 43.4 else "o" if 48.0 < t < 50.4 or 53.2 < t < 55.3 else "e" if 55.3 <= t < 56.4 else ""
    m = ("a", "e")[int((t - 40.2) * 5.3) % 2] if 40.2 < t < 41.1 else mouth(t, "h", m)
    P = replace(P, mouth=m, lh=last(HLS, t), rh=last(HRS, t))
    return place_hands(P, follow(HL, t), follow(HR, t), 1, H)


s_ = lambda t, face, lean=4.0, head=(0, 6, 0), **k: (t, sit(face, lean, head, -1, scarf=161, **k))
SK = [s_(0, "serious", 7, (0, 12, 0)), s_(3.9, "serious", 8, (0, 14, 0)), s_(6.3, "calm", 4), s_(33.0, "calm"), s_(33.5, "sad", 5, (0, 17, 0)), s_(35.4, "sad", 4, (0, 9, 0)), s_(37.02, "serious", 4, (0, 4, 0)),
              s_(43.4, "serious", 5, (0, 4, 0)), s_(45.5, "serious", 5, (0, 4, 0)), s_(50.3, "serious", 6, (0, 3, 0)), s_(53, "serious", 5, (0, 4, 0)), s_(57.6, "sad", 5, (0, 15, 0)), s_(END + 9, "sad", 5, (0, 15, 0))]
CALM = Posed(SK, END, 3, .5)
RL = [(0, 0, (-.31, T_))]
RR = [(0, 0, on(lambda t: np.add(case_at(0), (.085, 0, .075)), CSX)), (.05, .15, lambda t: np.add(onto(t, case_at(t), CSX)[:2], (.085, (56 + 80 * lid(t)) * CK / 303 + .012))),
      (4.5, 4.66, lambda t: np.add(card_at(min(t, 6.4))[1:3], (.07, .012))), (5.05, 5.15, lambda t: np.add(onto(t, case_at(min(t, 5.75)), CSX)[:2], (.175, .055))), (5.8, 6.3, (-.27, T_)),
      (33.3, 34.0, (-.085, .855)), (34.5, 35.4, (-.185, .925)), (45.8, 46.4, (-.13, .90))]
RRS = [(0, "flat"), (.1, "grip"), (4.45, "grip"), (5.08, "flat"), (33.72, "fist")]


def SABLE(t):
    P, J = CALM.at(t)
    P = awake(P, SK, t, ((0, 1.6), (33.4, 35.6), (43.4, 45.7), (50.3, 53), (57.5, 60)))
    f = t > 33.72
    P = replace(P, mouth=mouth(t, "s", ""), rh=last(RRS, t), rd=(.55, .75, -.1) if f else (0, -.1, 1), re=(1, -.9, 0) if t > 33.3 else P.re)
    P, J = place_hands(P, follow(RL, t), follow(RR, t), -1, 1)
    J["tail"] = (TAIL.at(t), (.62, ramp(t, 33.7, 33.95)))
    J["hold"] = "r" if f else ""
    return P, J


def _neck(t):
    P, J = CALM.at(t)
    R = _yaw(J, P.view)["neck"]
    return R[0] * 303 - 13, -R[1] * 303 + 12


def _hold(t):
    q = follow(RR, t)
    return (q[0] * 303 - 3, -q[1] * 303 + 2), ramp(t, 33.72, 33.98), 6


TAIL = C.Cloth(_neck, END, _hold, lambda t: (22 * sin(t * 1.3) + 14 * sin(t * 2.9), 0))
HERS = C.Cloth(lambda t: (14, -388), 3.0, None, lambda t: (4300 + 1500 * sin(t * 6.1) + 700 * sin(t * 13), -1500 + 900 * sin(t * 8.3)), n=13, seg=12.5)
WIFE = Posed([(0, replace(C.Pose(), view=52, face="normal", head=(4, 2, 0), lw=(-.20, .80, .06), rw=(.20, .80, .02), lh="relax", rh="relax")), (3, replace(C.Pose(), view=52, face="normal", head=(8, -2, 0), lw=(-.20, .80, .06), rw=(.20, .80, .02), lh="relax", rh="relax"))], 3, 7, 1)
AIM = Posed([(0, replace(C.Pose(), view=66, face="cold", lw=(-.13, .92, .22), rw=(.16, .86, .02), lh="grip", rh="relax")), (.42, replace(C.Pose(), view=66, face="cold", lw=(-.12, 1.30, .50), rw=(.16, .86, .02), lh="grip", rh="relax", ld=(0, 0, 1)))], 3, 9, .6)
WALK = Mocap("walk", "cold", 4)


def thing(svg, at, near=.30, who="prop", sharp=1.0, tint=(1, 1, 1)):
    return people.Shown(who, C.Pose(), NONE, tuple(map(float, at)), over=svg, feet=[], nearer=near, sharp=sharp, tint=tint)


def g(svg, x, y, k=1.0, rot=0.0):
    return f'<g transform="translate({x * 303:.1f} {-y * 303:.1f}) rotate({rot:.1f}) scale({k:.3f})">{svg}</g>'


FING = ((-27, 0), (-19, 1), (-11, 0))
GRIP = dict(side=-1, col=C.GLOVE, spots=((-26, 0), (-17, 0), (-8, 0)), reachx=(68, 42))


def person(who, PJ, at, over="", under="", tint=(1, 1, 1), near=.30, left=False, feet=()):
    return people.Shown(who, PJ[0], PJ[1], tuple(map(float, at)), left=left, over=over, under=under, feet=list(feet), nearer=near, tint=tint)


def chapel(t):
    k = 1.0
    warm, cold = (.98 * k, .92 * k, .86 * k), (.76 * k, .84 * k, 1.0 * k)
    P, J = SABLE(t)
    Q, K = HIT(t)
    who, x, z, flat, flip, size = card_at(t)
    out = [thing(f'<g transform="scale({CK})">{C.case(lid(t) if lid(t) > .01 else 0)}</g>', case_at(t), .24, tint=(.95, .95, .95))]
    so = ho = ""
    if 4.6 < t < 6.5:
        c = g(C.card(1, flat), x, z, size)
        so = c
    elif t >= 6.5:
        c = C.card(flip, flat)
        f = "".join(C.part(C.limb([(-62, 42 + i * 13), (-42, 40 + i * 13)], [(0, 7), (1, 6.4)], True, 1.2), C.GLOVE, 5) for i in range(2)) if t > 6.9 else ""
        ho = g(c + f, x, z, size)
    if 5.1 < t < 6.5:                                                             # it rides along on the lid
        px, pz, s = onto(t, np.add(case_at(t), (0, 0, .104)), CSX)
        so = ""
        out.append(thing(g(C.card(1, .16), 0, 0, .60), np.add(case_at(t), (0, 0, .104)), .26))
    return out + [person("sable", (P, J), CSX, so, tint=warm), person("hitman", (Q, K), CHX, ho, tint=cold)]


def rain(t, x, y, tint=(1, 1, 1)):
    return thing(C.drops(t, 1), (x, y, -.1), 0, "rain", .5, tint)


def street(t):
    x = walk_x(t)
    P, J = WALK.at((t - 12) * 1.27, t)
    n = (.60, .68, .92)
    E = CAM.at(t)[0]
    out = [person("sable", SABLE(t), SAT, left=True, tint=(1, .92, .82), near=.1),
           person("hitman", (P, J), (x, 3.75, 0), tint=n, near=.05, feet=[(x - .15, 3.75), (x + .15, 3.75)]), rain(t, E[0], 4.7), rain(t + 3.3, E[0], 3.2)]
    return out


def flash(t):
    u = t - 37.03
    tint = (.62, .72, 1.0)
    if t < 38.3:
        P, J = AIM.at(u)
        R = _yaw(J, P.view)["lwr"]
        gn = C.held(C.gun(1), (R[0] * H * 303 + 44, -R[1] * H * 303 + 13), -2, k=.72, **GRIP)
        if t > 38.20:
            gn += g("".join(f'<ellipse cx="0" cy="0" rx="{a}" ry="{b}" fill="{c}" opacity="{o}"/>' for a, b, c, o in ((52, 30, "#ffd9a0", .35), (30, 16, "#ffe9c4", .8), (15, 8, "#ffffff", 1))), R[0] * H + .36, R[1] * H + .035)
        W, K = WIFE.at(u)
        Z = _yaw(K, W.view)["neck"]
        nk = (Z[0] * 318, -Z[1] * 318 + 17)
        T = HERS.at(u + .6) + np.subtract(nk, (14, -388)) + (10, 6)
        return [person("wife", (W, K), (.42, 9.6, 0), C.ribbon(T, 10, 17) + C.wrap(nk), tint=(.86, .92, 1.08), feet=[(.34, 9.6), (.5, 9.6)]),
                person("hitman", (P, J), (-.46, 9.6, 0), gn, tint=tint, feet=[(-.56, 9.6), (-.36, 9.6)]), rain(t, 0, 8.9), rain(t + 2, 0, 10.4)]
    x, y, z = scarf_fall(t)
    v = min(max((t - 38.3) / 1.02, 0), 1)
    s, w = np.linspace(0, 1, 12), 1 - v ** 3
    X = (s - .5) * 118 * (.75 + .25 * v)
    Y = -18 * w * np.sin(s * 5.2 + t * 7) - 14 * w * np.sin(s * 9 - t * 9) + (s - .5) * 46 * w * sin(t * 4) - 6 + 3 * np.sin(s * 8) * v
    return [thing(C.ribbon(np.stack([X, Y], 1), 9, 16), (x, y, z), .05, tint=(.92, .96, 1.05)), rain(t, 0, 8.4), rain(t + 2, 0, 9.8)]


def door_walk(t):
    u = max(t - 15.5, 0)
    s = 1.15 * u
    return (-2.44 + .30 * s, 3.0 - .92 * s, 0)


def diner(t):
    out = [thing(C.drops(t, 1), (-.2, 4.6, -.1), 0, "rain", .5), thing(C.drops(t, 2), (-3.4, 4.2, -.1), 0, "rain", .5), thing(C.pane(t), (.1, PL.WALL + .04, PL.WIN[2]), .02, "pane")]
    out.append(person("sable", SABLE(t), SAT, near=.30 + .34 * (1 - ramp(t, 16.8, 18))))
    over = ""
    if t < 18.6:
        P, J = WALK.at((t - 12) * 1.15, t)
        out.append(person("hitman", (replace(P, view=34), J), door_walk(t), near=.05))
    elif t > 20.2:
        a, b = np.array((-.72, .80, 0)), np.array(HAT)
        if t < 22.05:
            P, J = WALK.at((min(t, 21.05) - 12) * 1.15, t)
            x = -.72 - 1.15 * max(21.05 - t, 0)
            u = ramp(t, 21.05, 21.98)
            PJ = fade((P, J), HIT(t), u)
            at = np.array((x, .80, 0)) * (1 - u) + b * u
            out.append(person("hitman", PJ, at, near=.30 * u))
        else:
            if 22.5 < t < 23.74:
                p = gun_at(t)
                if t < 23.05:
                    over += C.held(C.gun(p[2]), (p[0] * 303, -p[1] * 303), p[4], k=.72, **GRIP)
                else:
                    out.append(thing(C.held(C.gun(p[2]), (0, 0), p[4], k=.72, **GRIP), gun_way(t), .34))
            if 29.1 < t < 31.12:
                p = drink(t)
                over += C.held(C.cup("#2f8f8a", 1, 1 - .85 * ramp(t, 30.0, 30.5)), (p[0] * 303, -p[1] * 303), p[2], k=.92 * p[3], side=-1, col=C.GLOVE, spots=FING, reachx=(24, 4))
            out.append(person("hitman", HIT(t), HAT, over))
            if 23.05 <= t < 24.16:                                                # the arm that lays the gun down goes over the table, not into it; then it draws back
                q, b = gun_way(t), ramp(t, 23.74, 24.16)
                sh = onto(t, gun_way(0) + (-.10, 0, .12), q)[:2]
                sh, w = np.array((sh[0], -sh[1])) * 303, np.array((-47.0, -11.0))
                w = w * (1 - b) + (sh + (w - sh) * .25) * b
                out.append(thing(C.reach(sh, w, "grip" if t < 23.74 else "relax"), q, .32))
    where = cups(t)
    for k, s, side in (("#c8323c", -1, -1), ("#2f8f8a", 1, 1)):
        if s > 0 and 29.1 < t < 31.12:
            continue
        done = s > 0 and t > 31
        at, rot, near = (GREEN, 0, .10) if done else (where[s], 0, .34 if 27.88 < t < 29.06 else .10)
        c = C.cup(k, side, .15 if done else 1)
        if done and t > 56.62:                                                    # his arm knocks it over; it rolls and lies still
            u = min((t - 56.62) / .34, 1)
            rot = 84 * u * u + (5 * np.exp(-(t - 56.96) * 7) * sin((t - 56.96) * 26) if t > 56.96 else 0)
            at = np.add(at, (.03 * ramp(t, 56.9, 57.5), 0, 0))
            q = ramp(t, 56.85, 57.6)
            c = f'<ellipse cx="{30 + 26 * q:.1f}" cy="-1" rx="{34 * q:.1f}" ry="{6 * q:.1f}" fill="#2c1810" opacity=".9"/><g transform="translate(14 -2) rotate({rot:.1f}) translate(-14 2)">{c}</g>'
        if 27.88 < t < 29.06:
            c = C.held(c, (0, 0), 0, side=-1, col=C.GLOVE, k=1, spots=FING, reachx=(24, 4))
        out.append(thing((C.steam(t, side + 2, .9 * (1 - ramp(t, 30, 44) * .6)) if not done else "") + f'<g transform="scale(.92)">{c}</g>', at, near))
    if t >= 23.74:
        out.append(thing(f'<g transform="scale(.72)">{C.gun()}</g>', GUN, .10))
    return out


def ACT(t):
    return chapel(t) if t < CAM.cuts[1] else street(t) if t < CAM.cuts[2] else flash(t) if CAM.cuts[6] < t < CAM.cuts[8] else diner(t)


def look(t):
    d = dict(expo=.62, vig=.25, grain=.012, bloom=.07, contrast=.22, sat=1.08, shade=(.93, .99, 1.07), sun=(1.04, 1.0, .95))
    if t < CAM.cuts[1]:
        d.update(expo=.75, vig=.42, contrast=.26)
    elif t < CAM.cuts[2]:
        n = 1.0 if t > 13.5 else (0, 1, .15, 1, .35, 1, 1, .6, 1)[min(int((t - 12.95) / .062), 8)]
        d.update(expo=1.0, vig=.36, bloom=.12, weights=(1, 1, n, 1))
    elif CAM.cuts[6] < t < CAM.cuts[8]:
        d.update(expo=1.0, vig=.42, sat=.7, shade=(.86, .98, 1.18), sun=(.96, 1.0, 1.04), bloom=.10)
    elif t > 53:
        d.update(vig=.25 + .15 * ramp(t, 53, 57))
    return d


def gain(t):
    """The lamp goes out; the shot; the last fade."""
    if 12.3 < t < 12.95:
        return (.35, 1, .2, .7, .1, 0)[min(int((t - 12.3) / .06), 5)]
    if 38.21 < t < 38.3:
        return 1.9
    return 1 - ramp(t, 59.0, 59.45) if t > 59 else 1.0


def recorder(w=1080, h=1920, act=ACT):
    import moderngl
    from stickman.live.bake import Lit
    from stickman.live.record import Recorder
    from stickman.live.view import View

    class Rec(Recorder):
        def frame(self, t, asked=None):
            if any(abs(t - c) < .51 / FPS for c in self.plan.cuts[1:-1]) and self.plan.of(t)[0] != self.plan.of(t - 1 / FPS)[0]:
                self.last = None
            im, k = super().frame(t, asked), gain(t)
            return im if k == 1 else np.clip(im * np.float32(k), 0, 255).astype(np.uint8)

    folk, p = people.People(HERE), PL.make()
    c = moderngl.create_standalone_context(require=430)
    q = dict(detail=130.0, spp=(24, 16, 48)) if "DRAFT" in os.environ else {}
    lit = Lit(c, p, np.array([CAM.at(x)[0] for x in np.linspace(0, END, 60)]), **q)
    v = View(c, w, h)
    v.load(lit)
    say = [(a, min(b + .12, n), s) for (a, b, s, _), n in zip(WORDS, [w_[0] for w_ in WORDS[1:]] + [99])]
    return Rec(v, lit, CAM, folk, act, look, say, TYPE)


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "check":
        room = PL.make()
        for a, p in CAM.parts:
            for x in p.problems(place=room):
                print(f"piece at {a:.2f}: {x}")
        print("camera looked at")
    if what == "frames":
        import cv2
        r, ims = recorder(), []
        for x in sys.argv[3:]:
            im = r.frame(float(x))
            if "FULL" in os.environ:
                cv2.imwrite(f"{sys.argv[2][:-4]}_{x}.png", im[..., ::-1])
            im = cv2.resize(im, (405, 720), interpolation=cv2.INTER_AREA)
            ims.append(cv2.putText(im.copy(), x, (8, 24), 0, .7, (255, 255, 0), 2))
        n = min(len(ims), 6)
        ims += [ims[0] * 0] * (-len(ims) % n)
        cv2.imwrite(sys.argv[2], np.vstack([np.hstack(ims[i:i + n]) for i in range(0, len(ims), n)])[..., ::-1])
        r.folk.close()
    if what == "film":
        r = recorder()
        print(r.film(sys.argv[2], *[float(x) for x in sys.argv[3:]]))
        r.folk.close()
