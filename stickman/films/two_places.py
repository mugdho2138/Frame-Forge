"""Two places in one take: the camera moves along a lane by day, a pillar passes close by, and it is in the same lane at night.

There is no cut and no fade. Each place is a leg with its own set, and only one is in memory at a time.

    python -m stickman film stickman.films.two_places --output two.mp4
"""
from stickman import dhaka, stick
from stickman.camera import Orbit
from stickman.film import keep
from stickman.render import GOLDEN, NIGHT
from stickman.stage import Stage

SECONDS = 9.0
# (first second, name for load, what passes the camera on the way in, 1 or -1 for its direction)
LEGS = [(0.0, "day"), (4.6, "night", "wall", 1)]
WORDS = [(0.4, "ALL DAY"), (1.2, "HE WAITED"), (2.2, "FOR HER."), (4.9, "AT NIGHT"), (5.8, "SHE CAME."), (8.0, "")]
SHOW = [(1.2, 3.2, "alex"), (5.8, 8.0, "maya")]
P = stick.Pose
# Both moves turn the same way when the pillar passes, so the hand of the camera never stops.
DAY = Orbit((0.0, (0.9, 1.25, -9.0), 7.0, -14, 9, 45), (2.2, (1.0, 1.3, -9.0), 4.0, None, 5, 42), (5.4, (1.6, 1.3, -9.0), 3.6, 28, 4, 42))
DARK = Orbit((3.8, (1.0, 1.3, -9.0), 4.2, -26, 4, 42), (6.0, (1.6, 1.3, -9.0), 3.9, None, 4, 42), (9.0, (1.7, 1.35, -9.0), 3.1, 16, 3, 40))


def load(place):
    def build():
        q, w = dhaka.lane(GOLDEN if place == "day" else NIGHT, language="en")
        return dict(world=dhaka.close(q, w), place=place)
    return keep(f"two-places-{place}", build)


def world(kit, t):
    return kit["world"]


def camera(kit, t):
    return (DAY if kit["place"] == "day" else DARK)(t)


def frame(kit, t):
    s = Stage(camera(kit, t), t)
    if kit["place"] == "day":
        s.person("alex", P(turn=0.4, mouth="flat", brow=0.5, hl=(-0.34, -0.42), hr=(0.34, -0.42)), (1.0, 0, -9.0))
    else:
        s.person("alex", P(turn=0.5, mouth="grin", eyes="happy", hr=(0.42, 0.20)), (1.0, 0, -9.0))
        s.person("maya", P(turn=-0.5, mouth="smile", eyes="happy", hl=(-0.42, 0.16)), (2.3, 0, -9.0))
    return s.frame(WORDS, SECONDS)
