"""The camera as a director thinks of it: stand still on something, make one quick move, settle on somebody already at work, stand still again.

    plan = Plan([Stop(on=(0, 1, 1), high=2.6, leave=3.4),              # what we look at, metres of the world from top to bottom of the picture
                 Stop(on=(0, 0, -3), high=2.2, go=1.1, leave=8.0),     # go: seconds the move to it takes
                 Stop(on=lambda t: (4 + t * .1, 0, -3), high=2.4, go=1.0)], end=13)
    plan.at(t)          -> eye, look-at, lens, focus, roll      (metres, z up, lens in mm on a 36 mm long side, as View.frame wants them)
    plan.problems(...)  -> what would look wrong, in words, before anything is drawn. Empty means the moves are clean.

One number drives a whole move: aim, distance, turn, tilt and lens leave together and land together. It starts quickly, has one peak early and a long
soft landing, and both framings go on drifting under it, so speed never jumps and the camera never comes to a dead stop. Distances to a place joined on
halfway (through soil, through a wall) are ordinary metres: put both places in one world and the join needs no trick.
"""
from dataclasses import dataclass, field
from math import atan, cos, degrees, radians, sin
from typing import Any

import numpy as np

_N = 2048
_x = np.linspace(0, 1, _N + 1)


def _table(a, b):
    v = _x ** a * (1 - _x) ** b
    c = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2)])
    return c / c[-1]


EASES = {"soft": _table(2, 3.5), "even": _table(2, 2), "late": _table(3, 2.5)}      # soft: an early peak and a long landing


def ease(x, kind="soft"):
    return float(np.interp(x, _x, EASES[kind]))


@dataclass
class Stop:
    on: Any                       # the point looked at, or a function of time that gives it
    high: float                   # metres of the world, top to bottom of the picture, at that point
    leave: float = 1e9            # the second the next move starts
    go: float = 1.0               # seconds the move to this stop takes
    at: tuple = (0.0, 0.0)        # where on the picture that point lies: right and up from the middle, in picture heights
    turn: float = 0.0             # degrees; 0 looks along +y, positive looks more to the right
    tilt: float = 0.0             # degrees; positive looks down
    lens: float = 35.0
    roll: float = 0.0
    push: float = .012            # how much nearer per second while it stands: never a frozen picture
    slide: float = 0.0            # degrees round the subject per second while it stands
    ease: str = "soft"
    over: tuple = (0, 0, 0)       # the move bows out by this much (metres) halfway
    dive: float = 0.0             # the move comes nearer (+) or pulls out (-) on its way, in doublings of the distance


class Plan:
    def __init__(self, stops, end, w=1080, h=1920):
        self.stops, self.end, self.w, self.h = list(stops), float(end), w, h
        self.lands = [0.0] + [a.leave + b.go for a, b in zip(self.stops, self.stops[1:])]

    def _stand(self, s, t, t0):
        d = t - t0
        on = s.on(t) if callable(s.on) else s.on
        return np.array([*on, np.log(s.high) - s.push * d, s.turn + s.slide * d, s.tilt, np.log(s.lens), s.at[0], s.at[1], s.roll], float)

    def state(self, t):
        for i, s in enumerate(self.stops):
            if t < s.leave or i == len(self.stops) - 1:
                return self._stand(s, t, self.lands[i])
            n = self.stops[i + 1]
            if t < s.leave + n.go:
                x = (t - s.leave) / n.go
                u = ease(x, n.ease)
                a, b = self._stand(s, t, self.lands[i]), self._stand(n, t, self.lands[i + 1])
                q = a * (1 - u) + b * u
                bow = 16 * (u * (1 - u)) ** 2                     # no speed of its own at either end
                q[:3] += np.multiply(n.over, bow)
                q[3] -= n.dive * bow * np.log(2)
                return q

    def moving(self, t):
        return any(a.leave < t < a.leave + b.go for a, b in zip(self.stops, self.stops[1:]))

    def at(self, t):
        """The one place where framing in metres becomes an eye and a lens."""
        q = self.state(t)
        high, lens = np.exp(q[3]), np.exp(q[6])
        a, b = radians(q[4]), radians(q[5])
        f = np.array((sin(a) * cos(b), cos(a) * cos(b), -sin(b)))
        r = np.array((cos(a), -sin(a), 0.0))
        u = np.cross(r, f)
        A = q[:3] - r * q[7] * high - u * q[8] * high
        return A - f * high * self.ky(lens) / 2, A, float(lens), float(np.linalg.norm(f * high * self.ky(lens) / 2)), radians(q[9])

    def ky(self, lens):
        return 2 * lens / 36 * max(self.w, self.h) / self.h

    def project(self, p, t):
        """World points -> picture (x and y in picture heights from the middle, y up) and depth."""
        E, A, L, _, roll = self.at(t)
        f = (A - E) / np.linalg.norm(A - E)
        r = np.cross(f, (0, 0, 1.0))
        r /= np.linalg.norm(r)
        u = np.cross(r, f)
        r, u = r * cos(roll) + u * sin(roll), u * cos(roll) - r * sin(roll)
        d = np.asarray(p, float) - E
        z = d @ f
        k = self.ky(L) / 2 / np.where(np.abs(z) < 1e-6, 1e-6, z)
        return np.stack([d @ r * k, d @ u * k], -1), z

    def speed(self, t, dt=1 / 240):
        """How fast the picture goes past, in picture heights per second: the middle value over a sheet of points at the subject."""
        E, A, L, D, _ = self.at(t)
        f = (A - E) / np.linalg.norm(A - E)
        r = np.cross(f, (0, 0, 1.0))
        r /= np.linalg.norm(r)
        u = np.cross(r, f)
        hh = D / self.ky(L)
        ww = hh * self.w / self.h
        g = np.linspace(-.8, .8, 5)
        P = np.array([A + r * x * ww + u * y * hh for x in g for y in g])
        a, _ = self.project(P, t - dt / 2)
        b, _ = self.project(P, t + dt / 2)
        return float(np.median(np.linalg.norm(b - a, axis=1)) / dt)

    # ── what would look wrong ──
    HOLD = .16          # picture heights per second: faster than this is not standing still
    PEAK = (.7, 5.0)    # a move that never gets past the first is a slow drift; past the second nobody can follow it
    GO = (.5, 1.7)
    REST = 1.2          # shortest stand between two moves, seconds

    def problems(self, words=(), place=None, subject=.6, caption=(-.36, -.23), fps=60, bodies=None):
        """words: [(second, what is said)] that a picture must already be standing for. place: a scene.Place, to look for walls in the way.
        bodies(t): [(name, where the feet stand, how tall)] of everybody who must be seen whole, with no words over the legs."""
        out = []
        T = np.arange(0, self.end, 1 / fps)
        V = np.array([self.speed(t) for t in T])
        J = np.abs(np.diff(V)) * fps
        for i, s in enumerate(self.stops):
            a, b = self.lands[i], min(s.leave, self.end)
            who = f"stop {i + 1}"
            if i and not self.GO[0] <= s.go <= self.GO[1]:
                out.append(f"{who}: a move of {s.go:.2f} s; keep it between {self.GO[0]} and {self.GO[1]}")
            if b - a < self.REST:
                out.append(f"{who}: stands only {b - a:.2f} s; people need {self.REST} s to see it")
            on = (T >= a) & (T <= b)
            if on.any() and not callable(s.on) and np.median(V[on]) > self.HOLD:      # walking along with somebody may go faster
                out.append(f"{who}: drifts at {np.median(V[on]):.2f} picture heights a second while it should stand")
            if i:
                m = (T > a - s.go) & (T < a)
                v = V[m]
                if len(v) < 5:
                    continue
                if not self.PEAK[0] <= v.max() <= self.PEAK[1]:
                    out.append(f"{who}: the move to it peaks at {v.max():.2f} picture heights a second; keep it between {self.PEAK[0]} and {self.PEAK[1]}")
                hi = v.max()
                k = np.flatnonzero((v[1:-1] > v[:-2]) & (v[1:-1] >= v[2:])) + 1
                peaks = [p for p in k if v[p] > .25 * hi]
                for p, q in zip(peaks, peaks[1:]):
                    if v[p:q].min() < .75 * min(v[p], v[q]):
                        out.append(f"{who}: the move to it slows down and speeds up again at {a - s.go + p / fps:.2f} s")
                        break
                if self._back(a - s.go, a, fps):
                    out.append(f"{who}: the camera turns round halfway through the move")
        for t, w in words:
            if self.moving(t):
                out.append(f'"{w}" is said at {t:.2f} s while the camera is still on its way')
        for i, s in enumerate(self.stops):
            a, b = self.lands[i], min(s.leave, self.end)
            for t in (a, (a + b) / 2, b - .01):
                p = np.array(s.on(t) if callable(s.on) else s.on, float)
                (q,), z = self.project(p[None], t)
                x = self.w / self.h / 2
                if z[0] <= 0 or abs(q[0]) > x * .8 or abs(q[1]) > .42:
                    out.append(f"stop {i + 1}: what it looks at is out of the picture at {t:.2f} s")
                    break
                if caption[0] < q[1] < caption[1]:
                    out.append(f"stop {i + 1}: what it looks at lies under the words at {t:.2f} s")
                    break
        if bodies is not None:
            out += self._bodies(bodies, words, caption)
        k = np.flatnonzero(J > 90)
        if len(k):
            out.append(f"the speed jumps at {T[k[0]]:.2f} s")
        if place is not None:
            out += self._walls(place, subject)
        return out

    def _back(self, a, b, fps):
        """True if the way the aim goes over the picture doubles back on itself."""
        P = np.array([self.state(t)[:3] for t in np.linspace(a, b, 24)])
        way = P[-1] - P[0]
        n = np.linalg.norm(way)
        if n < .3:
            return False
        s = np.diff(P @ (way / n))
        return s.min() < -.02 * n

    def _bodies(self, bodies, words, caption):
        out, told = [], set()
        for i, s in enumerate(self.stops):
            a, b = self.lands[i], min(s.leave, self.end)
            for t in np.linspace(a, b - .01, 9):
                for name, foot, tall in bodies(t):
                    foot = np.array(foot, float)
                    q, _ = self.project([foot, foot + (0, 0, tall)], t)
                    x = self.w / self.h / 2
                    if abs(q[:, 0]).max() > x * 1.25 or q[0, 1] > .5 or q[1, 1] < -.5:      # not here yet, or already gone
                        continue
                    if (i, name) not in told and (q[0, 1] < -.49 or q[1, 1] > .47):
                        told.add((i, name))
                        out.append(f"stop {i + 1}: {name} is cut off at the {'feet' if q[0, 1] < -.49 else 'head'} at {t:.2f} s")
                    elif (i, name) not in told and words and q[0, 1] < caption[1]:
                        told.add((i, name))
                        out.append(f"stop {i + 1}: the words lie over the legs of {name}")
        return out

    def _walls(self, place, subject):
        out = []
        if not hasattr(place, "laid"):
            place.layout(np.array([self.at(t)[0] for t in np.linspace(0, self.end, 12)]))
        V, I, S = place.triangles()[:3]
        P = np.asarray(V)[:, :3].astype(float)
        T = P[np.asarray(I).reshape(-1, 3)[(np.asarray(S) & 1) > 0]]
        for i, s in enumerate(self.stops):
            a, b = self.lands[i], min(s.leave, self.end)
            for t in (a, b - .01):
                E = self.at(t)[0]
                p = np.array(s.on(t) if callable(s.on) else s.on, float)
                n = np.linalg.norm(p - E)
                d = hit(E, (p - E) / n, T)
                if d < n - subject:
                    out.append(f"stop {i + 1}: something {d:.2f} m from the lens hides what it looks at at {t:.2f} s")
                    break
        return out


def hit(o, d, T):
    """The nearest triangle a ray meets, in metres; T: (n, 3, 3)."""
    e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    p = np.cross(d, e2)
    det = np.einsum("ij,ij->i", e1, p)
    ok = np.abs(det) > 1e-10
    inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
    s = o - T[:, 0]
    u = np.einsum("ij,ij->i", s, p) * inv
    q = np.cross(s, e1)
    v = q @ d * inv
    t = np.einsum("ij,ij->i", e2, q) * inv
    ok &= (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-4)
    return float(t[ok].min()) if ok.any() else 1e9
