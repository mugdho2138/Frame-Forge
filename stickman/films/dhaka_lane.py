"""One unbroken camera move through a Dhaka lane: rooftops, traffic, a rickshaw puller, a policeman, a tea stall.

It shows what the engine can do. hello.py is the smaller file to start from.
"""
from dataclasses import replace
from math import pi, sin
import numpy as np
from frameforge.cinema.flow import Move
from stickman import dhaka, vehicles, stick
from stickman.film import keep
from stickman.render import NOON
from stickman.stage import Stage, talk

SECONDS = 16.0
P = stick.Pose
WORDS = [(0.3, "ঢাকার"), (0.8, "এই গলিতে"), (1.5, "প্রতিদিন"), (2.1, "হাজার রিকশা"), (3.0, "চলে।"), (3.9, "কিন্তু"), (4.4, "এই মামা"), (5.2, "একটু"), (5.7, "আলাদা!"), (7.2, "\"থামেন!\""), (8.4, "পুলিশ"), (8.9, "তাকে"), (9.4, "থামাল।"), (11.4, "আর"), (11.8, "চা-ওয়ালা"), (12.7, "শুধু"), (13.3, "হাসল।"), (14.8, "")]


def build(mood=NOON):
    q, w = dhaka.lane(mood)
    kit = dict(rickshaw=vehicles.Rickshaw(q.a), cng=vehicles.cng(q.a), bus=vehicles.bus(q.a), car=vehicles.car(q.a, "b9c4c9"))
    kit["world"] = dhaka.close(q, w)
    return kit


def load():
    return keep("dhaka-lane", build)


def world(kit, t):
    return kit["world"]


def pull(t):
    """Rickshaw position along the lane: it rolls toward us, then brakes for the policeman."""
    v, stop = 3.1, 7.3
    d = v * min(t, stop) + (v * 1.1 * (1 - np.exp(-(t - stop) / 1.1)) if t > stop else 0)
    return -36.0 + d


MOVE = Move(
    (0.0, (1.0, 17.0, 14.0), (0, 1.0, -34), 46), (2.2, (0.6, 9.2, -1.0), (1.2, 1.2, -29), 46), (3.9, (0.7, 1.9, -17.6), (1.55, 1.35, -24.0), 42),
    (5.2, (1.05, 1.45, -15.5), (1.62, 1.42, -20.0), 38), (6.4, (0.95, 1.50, -10.9), (1.75, 1.40, -16.0), 42), (7.6, (0.85, 1.55, -4.6), (2.15, 1.30, -11.5), 42), (9.2, (0.55, 1.55, -3.3), (2.15, 1.28, -9.8), 40),
    (10.9, (-0.9, 1.58, -3.2), (-2.4, 1.40, -8.4), 41), (12.6, (-2.05, 1.52, -4.1), (-4.9, 1.36, -5.7), 40), (14.2, (-2.55, 1.48, -4.75), (-5.02, 1.36, -5.10), 38), (16.0, (-2.75, 1.47, -4.85), (-5.02, 1.38, -5.05), 36), breath=0.8)


def camera(kit, t):
    return MOVE.camera(t)[:3]


def frame(kit, t):
    h = np.floor(t * 12 + 1e-6) / 12  # drawings change twelve times a second, the camera every frame
    cam = camera(kit, t)
    z = pull(t)
    rolled = (z + 36.0)
    items, cards, shades, puffs = [], [], [], []

    s = Stage(cam, t, items, cards, shades, puffs)
    person = s.person

    # the hero
    items += kit["rickshaw"].items((1.55, 0, z), 0.0, rolled, steer=0.03 * sin(t * 2), bounce=0.008 * sin(t * 9))
    shades.append(((1.55, 0, z + 0.62), 0.75, 1.55, 0, 0.75))
    ride = stick.pedal(float(np.floor(rolled * 0.55 / 0.355 * 4) / 4), base=P(turn=0.12, mouth="flat"))
    hero = stick.act(h, (0, ride), (4.4, replace(ride, mouth="teeth", brow=0.5, sweat=1.0, lids=0.05)), (5.6, replace(ride, mouth="grin", eyes="happy", sweat=0.0)), (7.3, replace(ride, eyes="wide", mouth="o", lift=1.0, lids=0.0, turn=-0.1, hl=(-0.42, 0.18), hr=(0.42, 0.18))),
                     (9.3, replace(ride, mouth="sad", brow=0.9, turn=0.35, sweat=0.6)))
    person("mama", hero, (1.55, 0.44, z + 0.72), contact=0)

    # the policeman steps out
    x = 4.9 - 2.20 * float(np.clip((h - 6.3) / 0.9, 0, 1))
    halt = P(turn=-0.55, brow=-1.0, lids=0.25, mouth=talk(h, [(7.2, 8.1)]) or "flat", hr=(0.30, -0.42), hl=(-0.44, 0.34))
    cop = stick.walk(h, P(brow=-0.8, lids=0.25), turn=-0.8) if 6.3 < h < 7.2 else stick.act(h, (0, P(turn=-0.3, lids=0.4)), (7.2, halt), (9.2, replace(halt, hl=(-0.30, -0.44), turn=-0.7, mouth="shout" if int(h * 6) % 2 else "e")))
    person("police", cop, (x, 0.17 if x > 4.4 else 0.0, -8.9))

    # tea stall
    smile = P(prop="cup", hr=(0.20, -0.14), turn=0.25, lids=0.30, mouth="flat")
    person("cha", stick.act(h, (0, smile), (12.6, replace(smile, eyes="happy", mouth="smile", roll=0.06)), (13.3, replace(smile, eyes="happy", mouth="grin", roll=-0.05, squash=0.05))), (-5.02, 0.17, -5.05))
    person("chacha", P(turn=0.55, hl=(-0.25, -0.40), hr=(0.28, -0.36), mouth="smile"), (-4.72, 0.17, -7.55))

    # everyone else
    person("student", stick.walk(h, P(mouth="flat")), (-5.9 + 0.0, 0.17, -30 + 1.1 * h)); person("apa", stick.walk(h + 0.3, P(mouth="flat", lids=0.2), turn=-0.7), (5.9, 0.17, -13 - 0.9 * h)); person("boss", P(turn=-0.4, prop="phone", hr=(0.27, 0.30)), (6.7, 0.17, -21.0))
    b = -58 + 1.3 * t
    items += kit["bus"].items((-2.15, 0, b), 0, 1.3 * t, bounce=0.012 * sin(t * 17)); shades.append(kit["bus"].shade((-2.15, 0, b)))
    c = -44 + 2.55 * min(t, 8.5)
    items += kit["cng"].items((1.75, 0, c), 0, 2.55 * t, bounce=0.01 * sin(t * 21)); shades.append(kit["cng"].shade((1.75, 0, c)))
    k = -8 - 6.0 * t
    if k > -80:
        items += kit["car"].items((-1.9, 0, k), pi, 6.0 * t); shades.append(kit["car"].shade((-1.9, 0, k)))
    items += kit["rickshaw"].items((-3.3, 0, -20 - 1.2 * t), pi, 1.2 * t); shades.append(((-3.3, 0, -20.6 - 1.2 * t), 0.75, 1.55, 0, 0.7))
    r = np.random.default_rng(1)
    for i in range(46):  # drifting petals and dust in the sun
        a, s_, q = r.uniform(0, 6), r.uniform(0.25, 0.6), r.random(3)
        y = 7.5 - ((q[1] * 7.5 + s_ * t) % 7.5)
        puffs.append(((-7 + 14 * q[0] + 0.4 * sin(t * 1.3 + a), y, -34 + 38 * q[2] + 0.3 * sin(t + a)), 0.030 if i % 3 else 0.045, (0.90, 0.28, 0.16) if i % 3 else (1.0, 0.92, 0.75), 0.95 if i % 3 else 0.30))
    for i in range(7):  # steam over the kettle
        u = (t * 0.45 + i / 7) % 1
        puffs.append(((-5.95 + 0.10 * sin(u * 5 + i), 1.62 + 0.75 * u, -6.70 + 0.05 * i * u), 0.05 + 0.16 * u, (0.97, 0.97, 1.0), 0.26 * (1 - u) * min(1, u * 6)))
    return s.frame(WORDS, SECONDS)
