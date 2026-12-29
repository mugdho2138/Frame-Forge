"""How a body moves: with weight. Real recorded moves played smoothly, and posed moves that wind up, overshoot, settle and arrive part by part.

    Mocap("walk").at(t)                    -> pose, joints       the free recorded moves, any moment, not only their own frames
    Posed([(0, idle), (2.1, turned)]).at(t)-> pose, joints       says which pose at which second; the body does the rest
    fade(a, b, u)                          -> pose, joints       from one into the other
"""
from dataclasses import fields, replace
from math import cos, radians, sin

import numpy as np

STEP = 1 / 120
# how each part of the body follows: seconds late, swings a second, how much of the swing is swallowed (1 = no overshoot)
PARTS = dict(hips=(.00, 1.9, .80), lean=(.02, 1.9, .66), slump=(.03, 1.9, .75), twist=(.02, 1.9, .70), head=(-.07, 2.7, .72), view=(.02, 1.7, .95),
             lw=(.07, 2.1, .60), rw=(.10, 2.1, .60), le=(.06, 2.0, .7), re=(.09, 2.0, .7), scarf=(.16, 1.3, .34))
FEET = ("lf", "rf")
WIND = (.17, .11)               # seconds of winding up before a move, and how much of the move it goes the other way


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) or isinstance(v, tuple) and all(isinstance(x, (int, float)) for x in v)


def _s(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def blink(t, seed=0):
    """True for the tenth of a second in which the eyes are shut; about every three seconds, never in a beat."""
    k = int(t // 2.9)
    a = k * 2.9 + 1.1 + 1.2 * abs(sin(k * 7.3 + seed * 1.7))
    return a < t < a + .11


def alive(P, t, seed=0, much=1.0):
    """Nobody stands like a post: breath, weight going from foot to foot, a head that is never quite still."""
    b, w = sin(t * 2.3 + seed) * much, sin(t * .83 + seed * 2.1) * much
    hang = lambda q, s: (q[0] + .006 * w, q[1] + .006 * b, q[2] + .004 * s * w)
    P = replace(P, lean=(P.lean[0] + .55 * b, P.lean[1] + .7 * w), lw=hang(P.lw, 1), rw=hang(P.rw, -1),
                head=(P.head[0] + 1.2 * sin(t * .61 + seed), P.head[1] + .8 * sin(t * 1.13 + seed * 3), P.head[2] + .7 * w))
    return replace(P, face="blink") if blink(t, seed) else P


class Posed:
    def __init__(self, keys, end=None, seed=0, much=1.0):
        self.keys, self.seed, self.much = sorted(keys, key=lambda k: k[0]), seed, much
        end = (end or self.keys[-1][0] + 3) + .5
        self.T = np.arange(0, end, STEP)
        self.F = {}
        for f in fields(self.keys[0][1]):
            V = [getattr(k[1], f.name) for k in self.keys]
            if all(_num(v) for v in V) and len({np.size(v) for v in V}) == 1 and any(v != V[0] for v in V):
                self.F[f.name] = self._foot(V) if f.name in FEET else self._swing(V, *PARTS.get(f.name, (.03, 2.0, .8)))

    def _swing(self, V, late, hz, damp):
        t0 = [k[0] + late for k in self.keys]
        V = [np.atleast_1d(np.array(v, float)) for v in V]
        x, v, w = V[0].copy(), 0 * V[0], 2 * np.pi * hz
        out = np.empty((len(self.T), len(x)))
        for i, t in enumerate(self.T):
            k = max(0, sum(t >= a for a in t0) - 1)
            goal = V[k]
            if k + 1 < len(V) and t > t0[k + 1] - WIND[0]:
                goal = goal - (V[k + 1] - V[k]) * WIND[1]
            v = v + (w * w * (goal - x) - 2 * damp * w * v) * STEP
            x = x + v * STEP
            out[i] = x
        return out

    def _foot(self, V):
        """A foot stands or steps; it never slides."""
        V = [np.array(v, float) for v in V]
        out = np.empty((len(self.T), 3))
        for i, t in enumerate(self.T):
            k = max(0, sum(t >= a[0] for a in self.keys) - 1)
            p = V[k]
            if k and np.linalg.norm(V[k] - V[k - 1]) > .02:
                u = (t - self.keys[k][0]) / .34
                if u < 1:
                    p = V[k - 1] + (V[k] - V[k - 1]) * _s(u) + np.array((0, .07 * sin(np.pi * u), 0))
            out[i] = p
        return out

    def at(self, t):
        from stickman.sable.sable import solve
        P = [p for a, p in self.keys if a <= max(t, self.keys[0][0])][-1]
        d = {}
        for n, X in self.F.items():
            v = [float(np.interp(t, self.T, X[:, j])) for j in range(X.shape[1])]
            d[n] = v[0] if len(v) == 1 and not isinstance(getattr(P, n), tuple) else tuple(v)
        P = alive(replace(P, **d), t, self.seed, self.much)
        J = dict(solve(P)[0])
        J["face"] = tuple(map(float, P.head))
        return P, J


class Mocap:
    def __init__(self, name, face=None, seed=0, smooth=.8):
        from scipy.ndimage import gaussian_filter1d
        from stickman.sable.motion import FPS, Move
        self.m, self.face, self.seed, self.fps = Move(name), face, seed, FPS
        self.loop = bool(self.m.o.get("loop"))
        f = lambda a: gaussian_filter1d(np.asarray(a, float), smooth, axis=0, mode="wrap" if self.loop else "nearest")
        self.J = {n: f(v) for n, v in self.m.d["J"].items()}
        self.turn, self.nod = f(self.m.d["turn"]), f(self.m.d["nod"])
        self.speed = self.m.speed * cos(radians(90 - self.m.view)) if self.loop else 0.0

    def _in(self, a, x):
        i = int(np.floor(x))
        u = x - i
        n = len(a)
        return a[i % n] * (1 - u) + a[(i + 1) % n] * u if self.loop else a[min(max(i, 0), n - 1)] * (1 - u) + a[min(max(i + 1, 0), n - 1)] * u

    def at(self, t, clock=None):
        """t: the moment of the move; clock: the film's own time, for blinking."""
        x = max(t, 0) * self.fps
        J = {n: self._in(a, x) for n, a in self.J.items()}
        J["face"], J["moving"] = (float(self._in(self.turn, x)), float(self._in(self.nod, x)), 0.0), True
        P = self.m.pose(t, "blink" if blink(t if clock is None else clock, self.seed) else self.face)
        return P, J


def fade(a, b, u):
    """a, b: (pose, joints). The one with more weight gives the face and the hands."""
    u = _s(u)
    if u <= 0:
        return a
    if u >= 1:
        return b
    (P, J), (Q, K) = a, b
    d = {}
    for f in fields(P):
        x, y = getattr(P, f.name), getattr(Q, f.name)
        if _num(x) and _num(y) and np.size(x) == np.size(y):
            v = np.asarray(x, float) * (1 - u) + np.asarray(y, float) * u
            d[f.name] = tuple(map(float, v)) if isinstance(x, tuple) else float(v)
    M = {k: np.asarray(J[k], float) * (1 - u) + np.asarray(K[k], float) * u for k in J if k in K and k != "moving"}
    M["face"], M["moving"] = tuple(map(float, M["face"])), True
    return replace(P if u < .5 else Q, **d), M


def stroll(t, move, start, v, stop):
    """Walks to a place and halts: the steps come from the way he has gone, so a foot on the ground stays there. -> metres gone, moment of the move, how much he stands"""
    slow = .55
    a = stop - slow
    if t < a:
        s = v * t
    else:
        x = min((t - a) / slow, 1.0)
        s = v * a + v * slow * (x - x ** 3 + x ** 4 / 2)
    return s, start + s / max(move.speed, 1e-6), min(max((t - a - .12) / .5, 0), 1)
