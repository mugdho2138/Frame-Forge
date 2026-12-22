"""Weight for things people carry. A held object follows the hand late, swings, then settles."""
import numpy as np
from math import pi
from frameforge.core.engine import V, T


class Carried:
    """Tilt of a hand-held or hanging object as a damped oscillator driven by hand acceleration and wind.

    hand(t) is the world grip point. swing > 0 hangs below the grip (lantern), swing < 0 stands
    above it (umbrella, banner) and is kept up by the wrist. area and mass let wind push it.
    """

    def __init__(self, hand, seconds, *, wind=lambda t: V(0, 0, 0), hz=1.5, damping=0.32, swing=-0.22, mass=0.8, area=0.55, limit=0.30, fps=240):
        n = int(seconds * fps) + 3
        dt = 1 / fps
        t = np.arange(-60, n + 60) * dt
        p = np.array([hand(max(0.0, x)) for x in t], float)
        k = np.hanning(31); k /= k.sum()  # a wrist filters foot-strike jitter
        p = np.stack([np.convolve(np.pad(p[:, i], 15, "edge"), k, "valid") for i in range(3)], 1)
        v = np.gradient(p, dt, axis=0)
        acc = np.gradient(v, dt, axis=0)
        a, w = np.zeros(2), np.zeros(2)
        om = 2 * pi * hz
        self.fps, self.a, self.dip = fps, [], []
        d = dv = 0.0
        for j in range(60, 60 + n):
            air = np.asarray(wind(t[j]), float) - v[j]
            push = 0.5 * 1.2 * 1.1 * area * 0.22 * air * np.linalg.norm(air) / mass  # edge-on canopy: a fraction of full drag
            f = np.sign(swing) * -acc[j] * abs(swing) + push * (1 if swing < 0 else 0.6)
            drive = np.array([f[2], -f[0]]) / 9.80665
            w += (om * om * (drive - a) - 2 * damping * om * w) * dt
            a += w * dt
            a = np.clip(a, -limit, limit)
            dv += (-(acc[j][1]) * 0.05 - (2 * pi * 3.2) ** 2 * d - 2 * 0.22 * 2 * pi * 3.2 * dv) * dt
            d += dv * dt
            self.a.append(a.copy()); self.dip.append(d)
        self.a, self.dip = np.array(self.a), np.array(self.dip)

    def tilt(self, t):
        """(pitch about X, roll about Z) in radians."""
        x = np.clip(t * self.fps, 0, len(self.a) - 1.001)
        i = int(x)
        return self.a[i] * (1 - x + i) + self.a[i + 1] * (x - i)

    def spring(self, t):
        """Small flex of a sprung frame; add to an umbrella's opening."""
        return float(np.clip(np.interp(t * self.fps, np.arange(len(self.dip)), self.dip) * 3, -0.02, 0.02))

    def matrix(self, t, grip, lean=(0.0, 0.0), yaw=0.0, local=(0, 0, 0)):
        """World matrix whose local grip point stays exactly in the hand."""
        p, r = self.tilt(t)
        return T(*grip, 0, 0, 0) @ T(0, 0, 0, p + lean[0], 0, r + lean[1]) @ T(0, 0, 0, 0, yaw) @ T(*(-np.asarray(local, float)))
