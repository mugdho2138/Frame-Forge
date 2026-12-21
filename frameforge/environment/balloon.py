"""11-inch helium latex balloon (28 cm) with neck, rolled lip, knot and a simulated string."""
import numpy as np
from math import sin, cos, pi
from functools import lru_cache
from frameforge.core.engine import V, T, unit, I
from frameforge.core.modeling import *

R = 0.14
KNOT = V(0, -0.205, 0)  # below the envelope centre
VOLUME = 4 / 3 * pi * R ** 3 * 1.13
MASS = 0.0032 + 0.179 * VOLUME + 0.0006  # latex, helium, string


@lru_cache(None)
def mesh():
    b = Build()
    a = np.linspace(0, pi, 44)
    prof = []
    for t in a:
        y = cos(t)
        r = sin(t)
        # teardrop: the lower half draws toward the neck
        k = max(0.0, -y)
        prof.append((R * r * (1 - .17 * k ** 2.6) + .0075 * (t > 3.0), R * (y * 1.06 - .24 * k ** 4.0)))
    prof = [p for p in prof if p[0] > .009 or p[1] > 0]
    y0 = prof[-1][1]
    prof += [(.0085, y0 - .008), (.0062, y0 - .014), (.0050, y0 - .018)]
    b.lathe(prof, "c0121a", 56, kind=LATEX, rough=.13)
    k = Build()
    y = y0 - .021
    k.ball(V(0, y, 0), (.0078, .0058, .0078), "7d0a10", 16, kind=17, rough=.3)
    k.lathe([(.0045, y - .004), (.0075, y - .011), (.0125, y - .019), (.0135, y - .021), (.0120, y - .0215), (.0060, y - .012)], "8e0d14", 24, kind=17, rough=.3)
    return b.mesh(), k.mesh(), y


def knot(m):
    return (m @ np.array([0, mesh()[2] - .004, 0, 1.0]))[:3]


def draw(s, m, string=None, squash=1.0):
    e, k, _ = mesh()
    s.draw(e, m @ np.diag([1 / squash ** .5, squash, 1 / squash ** .5, 1]))
    s.draw(k, m)
    if string is not None:
        string = np.array(string, float)
        for _ in range(3):  # thread has bending stiffness: no sharp corners
            string[1:-1] = string[1:-1] * .5 + (string[:-2] + string[2:]) * .25
        b = Build()
        b.tube(string, .0016, "f2ece0", 5, cap=False, rough=.7)
        s.draw(b.mesh(), I, shadow=False)
