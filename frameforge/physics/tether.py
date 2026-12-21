"""Deterministic balloon-and-string dynamics (metres, seconds)."""
import numpy as np
from frameforge.core.engine import V, unit

G = 9.80665


def seat(x, u, g):
    """Move the gripped fraction of a link onto the hand, so the line slides without popping."""
    i = int(u)
    f = u - i
    e = (g - x[i] * (1 - f) - x[i + 1] * f) / ((1 - f) ** 2 + f * f)
    x[i] += e * (1 - f)
    x[i + 1] += e * f


class Tether:
    """Buoyant point with quadratic drag, linked to a chain of light string particles.

    hold(t) returns the gripped world point, or None after release. slip(t) is the string
    length between knot and hand. After release the balloon accelerates to terminal speed.
    """

    def __init__(self, hold, wind, slip, seconds, start=None, length=1.5, n=30, fps=60, sub=12, lift=4.2, drag=1.35, floor=None, push=None):
        dt = 1 / fps / sub
        ds = length / (n - 1)
        h0 = hold(0)
        c = np.array(start if start is not None else h0 + V(0, slip(0) + .20, 0), float)
        x = np.array([c - V(0, .20 + ds * i, 0) for i in range(n)])
        px = x.copy()
        v = V(0, 0, 0)
        self.c, self.s, self.up = [], [], []
        up = V(0, 1, 0)
        for f in range(int(seconds * fps) + 2):
            for j in range(sub):
                t = (f + j / sub) / fps
                w = wind(t, c)
                rel = w - v
                a = V(0, lift, 0) + drag * rel * (0.35 + np.linalg.norm(rel))
                if push is not None:
                    a = a + push(t, c)
                v = v + a * dt
                c = c + v * dt
                g = hold(t)
                if g is not None:
                    L = slip(t) + .20
                    d = c - g
                    m = np.linalg.norm(d)
                    if m > L:
                        c = g + d / m * L
                        v = v - d / m * max(0.0, v @ d / m)
                k = c - up * .20
                vel = (x - px) * .9965
                px = x.copy()
                ws = np.array(w) * .9
                x = x + vel + (V(0, -G * .55, 0) + 2.6 * (ws - vel / dt)) * dt * dt
                gi = None if g is None else min(n - 1.001, max(1.0, slip(t) / ds))
                for _ in range(14):
                    x[0] = k
                    if gi is not None:
                        seat(x, gi, g)
                    d = x[1:] - x[:-1]
                    m = np.linalg.norm(d, axis=1)[:, None]
                    e = d * (1 - ds / np.maximum(m, 1e-9)) * .5
                    x[:-1] += e
                    x[1:] -= e
                x[0] = k
                if gi is not None:
                    # Buoyancy keeps the span above the hand taut; string weight is negligible there.
                    i = int(gi)
                    x[: i + 1] = k + (g - k) * (np.arange(i + 1) / gi)[:, None]
                    px[: i + 1] = x[: i + 1]
                    seat(x, gi, g)
                if floor is not None:
                    x[:, 1] = np.maximum(x[:, 1], floor)
                aim = unit(c - g) if g is not None else unit(V(0, 1, 0) + .10 * (w - v))
                up = unit(up + (aim - up) * min(1, dt * 7))
            self.c.append(c.copy()); self.s.append(x.copy()); self.up.append(up.copy())
        self.fps, self.ds = fps, ds

    def _at(self, a, t):
        u = min(max(t * self.fps, 0), len(a) - 1.001)
        i = int(u)
        return a[i] + (a[i + 1] - a[i]) * (u - i)

    def point(self, t, along):
        """World point at a distance along the string, for contact checks."""
        u = min(along / self.ds, len(self.s[0]) - 1.001)
        i = int(u)
        s = self._at(self.s, t)
        return s[i] + (s[i + 1] - s[i]) * (u - i)

    def at(self, t, spin=0.0):
        """Balloon matrix and string polyline."""
        c, s, u = self._at(self.c, t), self._at(self.s, t), unit(self._at(self.up, t))
        x = unit(np.cross(u, V(np.sin(spin), 0, np.cos(spin))))
        m = np.eye(4)
        m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, u, np.cross(x, u), c
        return m, s
