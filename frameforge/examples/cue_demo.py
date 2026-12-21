"""Short example of a hinged prop in a continuous move."""

from frameforge.core.engine import T, V, Stage
from frameforge.cinema.direction import hinge
from math import pi


def scene(t, color="883e22"):
    s = Stage()
    s.t = t
    s.cam = (V(-0.48, 1.89, 3.98), V(0, 0.52, 0), 43)
    s.box(T(), (0, -0.18, 0), (15, 0.36, 12), "88543b", -11)
    s.box(T(), (0, 0.128, 0), (1.08, 0.24, 1.07), color)
    s.box(T(), (0, 0.246, 0), (0.93, 0.047, 0.94), "311c23")
    x = min(1, max(0, (t - 0.08) / 0.75))
    lid, handle = hinge(T(0, 0.32, -0.49), pi / 2 - 1.63 * x * x * (3 - 2 * x), 1)
    s.box(lid, (0, 0, 0), (1.08, 1, 0.082), color)
    s.box(T(*handle), (0, 0, 0), (0.28, 0.071, 0.141), "d89d53")
    s.lamp((-0.39, 2, 1), "ffe5bd", 1.8)
    s.rules = dict(subjects=[("handle", handle, 0.08)])
    return s
