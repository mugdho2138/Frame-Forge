"""Hands that are really on the thing. The drawn hand is what counts, seen by the camera, not the point it was meant for.

    S = touch(S, "n", at, handle, cam, size=1.0)          # the near hand of the figure standing at `at` covers the handle on the picture
    S = both(S, at, left, right, cam)                     # two hands: a tray, a box, a jug
    p = Grip(reach=1.0, take=1.6, let=4.0)                # when: p.follow(T, rest, handle) is where the hand is, p.thing(T, lies, hand) where the thing is

handle: a point in space (metres). cam: (eye, at, fov). A person is a picture that stands at `at` and faces the camera, so a thing before
or behind him is seen shifted; that shift is taken into account here.
"""
from dataclasses import dataclass, replace
from math import hypot
import numpy as np
from stickman.cinema.director import palm, view
from stickman.cinema.motion import reach
from stickman.cinema.rig import UP, FORE

A = lambda v: np.array(v, float)
ss = lambda u: (lambda u: u * u * u * (u * (6 * u - 15) + 10))(min(1.0, max(0.0, u)))


def onfigure(point, at, cam, size=1.0):
    """The point of the figure's picture (from its middle, above its ground, in its own metres) that covers a point in space."""
    eye = A(cam[0]); r, _, _ = view(*cam[:2]); n = np.cross(r, (0, 1, 0)); at = A(at); d = A(point) - eye; k = float((at - eye) @ n) / float(d @ n); q = eye + d * k - at; return A((q @ r, q[1])) / size


def touch(S, side, at, handle, cam, size=1.0, angle=None):
    """Moves one arm so that the drawn palm covers the handle. Bones keep their length; out of reach the arm stretches as far as it can (see miss)."""
    return put(S, side, onfigure(handle, at, cam, size), angle)


def put(S, side, P, angle=None):
    """The same for a point of the figure's own picture."""
    P = A(P); best = None
    for a in (angle,) if angle is not None else (None, 0, 180, 45, 135, -45, -135, 90, -90):   # straight below the shoulder the elbow may flip: then the hand is given a direction
        q = P.copy(); step = 1.0
        for _ in range(14):
            N = reach(S, **{"near" if side == "n" else "far": (*q,) if a is None else (*q, a)}); d = P - palm(N, side); e = hypot(*d)
            if best is None or e < best[0]: best = e, N
            if e < 5e-4: return N
            q = q + d * step; step = max(.5, step * .9)
        if best[0] < .003: break
    return best[1]


def miss(S, side, at, handle, cam, size=1.0):
    """Metres between the drawn palm and the thing, as the camera sees it. Over .02 is a fault."""
    return float(hypot(*(palm(S, side) - onfigure(handle, at, cam, size)))) * size


def both(S, at, near, far, cam, size=1.0): return touch(touch(S, "n", at, near, cam, size), "f", at, far, cam, size)


@dataclass(frozen=True)
class Grip:
    """Reach, take, carry, put down, let go. The thing moves only between take and let; before and after it lies still."""
    reach: float; take: float; let: float; back: float = .70; arc: float = .05
    def follow(s, T, rest, handle):
        """Where the palm is. rest(T): the hanging hand; handle(T): the place on the thing."""
        if T <= s.reach: return A(rest(T))
        if T < s.take: u = ss((T - s.reach) / (s.take - s.reach)); return A(rest(s.reach)) * (1 - u) + A(handle(s.take)) * u + A((0, s.arc * np.sin(np.pi * u), 0))
        if T <= s.let: return A(handle(T))
        u = ss((T - s.let) / s.back); return A(handle(s.let)) * (1 - u) + A(rest(T)) * u
    def closed(s, T): return s.take - .06 <= T <= s.let
    def thing(s, T, lies, carried):
        """lies: where it stood; carried(T): its place while held, which must begin at `lies`. It starts slowly: weight."""
        if T <= s.take: return A(lies)
        a = A(carried(min(T, s.let))); k = ss((T - s.take) / .22); return A(lies) * (1 - k) + a * k


def reachable(shoulder, point, size=1.0): return float(np.linalg.norm(A(point) - A(shoulder))) <= (UP + FORE) * .985 * size + .049 * size
