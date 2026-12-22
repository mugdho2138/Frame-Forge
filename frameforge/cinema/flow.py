"""Camera movement that flows inside a shot, and cuts that flow between shots."""
from dataclasses import dataclass
import numpy as np
from math import sin, tan, radians, degrees, acos
from scipy.interpolate import CubicSpline, PchipInterpolator
from frameforge.core.engine import V, unit


def glide(u):
    """Minimum-jerk ease: zero speed and zero acceleration at both ends."""
    u = float(np.clip(u, 0, 1))
    return u * u * u * (10 + u * (6 * u - 15))


class Move:
    """One continuous camera move. keys: (time, eye, target, lens). Speed never jumps at a key.

    subject(t) may replace a target of None; the operator then follows it slightly late, like a person.
    """

    def __init__(self, *keys, subject=None, lag=0.18, breath=1.0, seed=0.0, fps=120):
        k = sorted(keys, key=lambda x: x[0])
        if len(k) < 2:
            raise ValueError("a move needs two keys")
        self.t0, self.t1 = float(k[0][0]), float(k[-1][0])
        t = [x[0] for x in k]
        self.eye = CubicSpline(t, [np.asarray(x[1], float) for x in k], bc_type="clamped")
        self.lens = PchipInterpolator(t, [float(x[3]) for x in k])
        self.breath, self.seed = breath, seed
        if subject is None:
            self.aim = CubicSpline(t, [np.asarray(x[2], float) for x in k], bc_type="clamped")
        else:
            off = CubicSpline(t, [np.zeros(3) if x[2] is None else np.asarray(x[2], float) for x in k], bc_type="clamped")
            if not np.isfinite(fps) or fps <= 0 or not np.isfinite(lag) or lag < 0:
                raise ValueError("tracking needs positive fps and nonnegative lag")
            steps = int(np.ceil((self.t1 - self.t0) * fps))
            g = np.linspace(self.t0, self.t1, steps + 1)
            targets = np.array([np.array(subject(x), float) for x in g])
            out = targets.copy()
            if lag > 0:
                # Exact critically damped response over each linear segment.
                # Unlike explicit integration this stays stable even for lag < dt.
                tau = lag / 2
                v = np.zeros(3)
                for i, dt in enumerate(np.diff(g)):
                    speed = (targets[i + 1] - targets[i]) / dt
                    error = out[i] - targets[i] + 2 * tau * speed
                    q = dt / tau if tau > dt / 750 else 750.0
                    decay = np.exp(-q)
                    out[i + 1] = targets[i + 1] - 2 * tau * speed + decay * (
                        (1 + q) * error + dt * (v - speed))
                    v = speed + decay * ((1 - q) * (v - speed) - q * q * error / dt)
            follow = CubicSpline(g, out)
            self.aim = lambda x: follow(x) + off(x)

    def camera(self, t, focus=None):
        """(eye, target, lens, focus distance) for Film.cam. focus is a world point to keep sharp."""
        t = float(np.clip(t, self.t0, self.t1))
        e, a = np.array(self.eye(t)), np.array(self.aim(t))
        d = np.linalg.norm(a - e)
        n = lambda q: 0.55 * sin(0.83 * t + q + self.seed) + 0.30 * sin(1.71 * t + 2.3 * q) + 0.15 * sin(3.1 * t + 4.1 * q)
        side = unit(np.cross(a - e, V(0, 1, 0)))
        k = 0.0016 * d * self.breath
        a = a + side * n(1.0) * k + V(0, n(2.7), 0) * k
        return e, a, float(self.lens(t)), float(d if focus is None else np.linalg.norm(np.asarray(focus, float) - e))


def pull(t, *keys):
    """Focus pull through (time, distance) keys with soft starts and stops."""
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t < t1:
            return a + (b - a) * glide((t - t0) / (t1 - t0))
    return keys[-1][1]


def shutter(scene, t, fps=60, angle=180, samples=8):
    """Film a fast action with an open shutter: people, blades and cloth blur, not only the camera.

    Costs `samples` renders per frame; keep it for the few shots that need it.
    """
    first = scene(t)
    open_ = angle / 360 / fps
    first.exposures = [scene(t + open_ * ((i + 0.5) / samples - 0.5)) for i in range(samples)]
    return first


def project(cam, p, aspect=16 / 9):
    """Screen position, -1 to 1 on both axes, and depth."""
    e, a = np.asarray(cam[0], float), np.asarray(cam[1], float)
    f = unit(a - e)
    r = unit(np.cross(f, V(0, 1, 0)))
    u = np.cross(r, f)
    d = np.asarray(p, float) - e
    z = d @ f
    h = z * tan(radians(cam[2] / 2))
    return np.array([d @ r / (h * aspect), d @ u / h]), z


@dataclass(frozen=True)
class Side:
    """One side of a cut: the camera, what the eye is on, where it is going, how tall it is."""

    cam: tuple
    point: tuple
    velocity: tuple = (0, 0, 0)
    height: float = 1.8


def cut(name, out, into, *, aspect=16 / 9, reach=0.75, new_scene=False):
    """Review one cut and return plain-language problems. An empty list flows.

    Checks eye trace, screen direction, the 30 degree rule and matched screen speed.
    """
    notes = []
    a, za = project(out.cam, out.point, aspect)
    b, zb = project(into.cam, into.point, aspect)
    if za <= 0 or zb <= 0:
        return [f"{name}: the subject is behind a camera"]
    if max(abs(b)) > 1:
        notes.append(f"{name}: the next subject is outside the frame")
    if np.linalg.norm(a - b) > reach:
        notes.append(f"{name}: the eye must jump across the frame; place the next subject near ({a[0]:+.2f}, {a[1]:+.2f})")
    if new_scene:
        return notes
    dt = 1 / 24
    step = lambda s, p0: (project(s.cam, np.asarray(s.point, float) + np.asarray(s.velocity, float) * dt, aspect)[0] - p0) / dt
    va, vb = step(out, a), step(into, b)
    if abs(va[0]) > 0.12 and abs(vb[0]) > 0.12:
        if va[0] * vb[0] < 0:
            notes.append(f"{name}: movement flips direction on screen; stay on one side of the action")
        elif not 0.4 < abs(vb[0] / va[0]) < 2.5:
            notes.append(f"{name}: screen speed jumps by {abs(vb[0] / va[0]):.1f} times")
    da, db = unit(np.subtract(out.point, out.cam[0])), unit(np.subtract(into.point, into.cam[0]))
    turn = degrees(acos(np.clip(da @ db, -1, 1)))
    size = lambda s, z: s.height / (2 * z * tan(radians(s.cam[2] / 2)))
    ratio = size(into, zb) / size(out, za)
    if turn < 30 and 0.70 < ratio < 1.42:
        notes.append(f"{name}: too similar to the last view ({turn:.0f} degrees, {ratio:.2f} times the size); it will look like a skip")
    return notes


def bumps(camera, start, end, *, fps=60, limit=6.0):
    """Times where a camera path jerks. camera(t) -> (eye, target, lens, ...). limit is in focus distances / s^2."""
    t = np.arange(start, end, 1 / fps)
    c = [camera(x) for x in t]
    e = np.array([x[0] for x in c], float)
    d = np.array([np.linalg.norm(np.subtract(x[1], x[0])) for x in c])
    aim = np.array([unit(np.subtract(x[1], x[0])) for x in c])
    acc = np.linalg.norm(np.diff(e, 2, axis=0), axis=1) * fps * fps / d[1:-1]
    turn = np.linalg.norm(np.diff(aim, 2, axis=0), axis=1) * fps * fps
    return [round(float(x), 3) for x in t[1:-1][(acc > limit) | (turn > limit)]]
