"""Two places in one take: a man waits in a lane by day, and the same man, in the same spot of the picture, stands there at night.

Each place is a leg with its own set, and only one is in memory at a time.

    python -m stickman film stickman.films.two_places --output two.mp4
"""
from stickman import dhaka, stick
from stickman.camera import Orbit, Path, Take, twin
from stickman.film import keep
from stickman.render import GOLDEN, NIGHT
from stickman.stage import Stage

SECONDS = 9.0
# (second, name for load, how the place changes). With "match" a person stays where he is in the picture while the world round him changes.
LEGS = [(0.0, "day"), (4.6, "night", "match")]
WORDS = [(0.4, "ALL DAY"), (1.2, "HE WAITED"), (2.2, "FOR HER."), (4.9, "AT NIGHT"), (5.8, "SHE CAME."), (8.0, "")]
SHOW = [(1.2, 3.2, "alex"), (5.8, 8.0, "maya")]
P = stick.Pose
MAN = (1.0, 0, -9.0)
DAY = Orbit((0.0, (0.9, 1.25, -9.0), 7.0, -14, 9, 45), (2.2, (1.0, 1.3, -9.0), 4.0, None, 5, 42), (5.4, (1.1, 1.3, -9.0), 3.6, 28, 4, 42))
# The night begins with the view of the day and goes on from there.
NIGHT_ = Take(Path(*[(t, *twin(DAY(t), MAN, MAN, 0)) for t in (4.0, 4.6, 5.0, 5.4)]), Orbit((4.4, (1.1, 1.3, -9.0), 3.6, 24, 4, 42), (6.6, (1.6, 1.3, -9.0), 4.0, None, 4, 42), (9.0, (1.7, 1.35, -9.0), 3.1, -8, 3, 40)))


def load(place):
    def build():
        q, w = dhaka.lane(GOLDEN if place == "day" else NIGHT, language="en")
        return dict(world=dhaka.close(q, w), place=place)
    return keep(f"two-places-{place}", build)


def world(kit, t):
    return kit["world"]


def camera(kit, t):
    return (DAY if kit["place"] == "day" else NIGHT_)(t)


def frame(kit, t):
    s = Stage(camera(kit, t), t)
    if kit["place"] == "day":
        s.person("alex", P(turn=0.4, mouth="flat", brow=0.5, hl=(-0.34, -0.42), hr=(0.34, -0.42)), MAN)
    else:
        s.person("alex", P(turn=0.5, mouth="grin", eyes="happy", hr=(0.42, 0.20)), MAN)
        s.person("maya", P(turn=-0.5, mouth="smile", eyes="happy", hl=(-0.42, 0.16)), (2.3, 0, -9.0))
    return s.frame(WORDS, SECONDS)
