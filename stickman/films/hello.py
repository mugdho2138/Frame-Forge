"""The smallest complete film: one street, two characters, one camera move, three languages. Copy this file to start your own.

    python -m stickman film stickman.films.hello --language en --output hello.mp4
"""
from dataclasses import replace
import os
from stickman import dhaka, stick, vehicles
from stickman.camera import Orbit
from stickman.film import keep
from stickman.render import GOLDEN
from stickman.stage import Stage, talk

SECONDS = 7.0
LANGUAGE = os.environ.get("STICKMAN_LANGUAGE", "en")
# (second the word is spoken, word). Take the times from your voice recording.
WORDS = dict(
    en=[(0.3, "THIS IS"), (0.9, "ALEX."), (1.8, "HE LOST"), (2.5, "HIS PHONE."), (3.8, "MAYA"), (4.3, "FOUND IT!"), (6.2, "")],
    hi=[(0.3, "यह है"), (0.9, "एलेक्स।"), (1.8, "इसका फ़ोन"), (2.5, "खो गया।"), (3.8, "माया को"), (4.3, "मिल गया!"), (6.2, "")],
    bn=[(0.3, "এ হলো"), (0.9, "অ্যালেক্স।"), (1.8, "ওর ফোন"), (2.5, "হারিয়ে গেছে।"), (3.8, "মায়া"), (4.3, "খুঁজে পেয়েছে!"), (6.2, "")],
)
P = stick.Pose


def build():
    q, w = dhaka.lane(GOLDEN, language=LANGUAGE)  # the street; shop boards follow the language
    car = vehicles.car(q.a, "e0523f")
    return dict(world=dhaka.close(q, w), car=car)


def load():
    return keep(f"hello-{LANGUAGE}", build)


def world(kit, t):
    return kit["world"]


# (second, point it circles, distance, heading, height angle, lens). It never cuts and never stands still.
MOVE = Orbit((0.0, (0.8, 1.2, -9.0), 9.0, 16, 14, 46), (1.8, (1.0, 1.3, -9.0), 3.6, None, 5, 42),
             (3.6, (1.5, 1.25, -9.0), 4.8, None, 5, 42), (5.2, (2.0, 1.3, -9.0), 3.8, None, 4, 41), (7.0, (2.1, 1.35, -9.0), 3.0, -20, 3, 39))
# Who must be seen while the words are spoken. python -m stickman check looks whether it is true.
SHOW = [(0.9, 3.4, "alex"), (3.8, 6.2, "maya")]


def camera(kit, t):
    return MOVE(t)


def frame(kit, t):
    s = Stage(camera(kit, t), t)
    h = s.h
    sad = P(turn=0.3, mouth="sad", brow=0.8, hl=(-0.36, -0.40), hr=(0.36, -0.40))
    glad = replace(sad, mouth="grin", eyes="happy", brow=0, hl=(-0.40, 0.25), hr=(0.40, 0.25))
    s.person("alex", stick.act(h, (0, P(mouth="smile")), (1.8, sad), (4.6, glad)), (1.0, 0, -9.0))
    x = 5.0 - 2.5 * min(1, max(0, (h - 2.9) / 1.3))  # Maya walks in, then holds the phone up
    show = P(turn=-0.6, prop="phone", hr=(0.36, 0.02), mouth=talk(h, [(4.3, 5.4)]) or "smile")
    s.person("maya", stick.walk(h, P(prop="phone"), turn=-0.8) if 2.9 < h < 4.2 else stick.act(h, (0, P(prop="phone")), (4.2, show)), (x, 0.17 if x > 4.4 else 0, -9.0))
    s.drive(kit["car"], (-2.0, 0, -40 + 4 * t), 0, 4 * t)
    return s.frame(WORDS[LANGUAGE], SECONDS)
