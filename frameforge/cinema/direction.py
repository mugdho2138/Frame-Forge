"""Shot continuity, collision and readable time reversal for FrameForge."""

from dataclasses import dataclass, field
import numpy as np
from math import acos, degrees, tan, radians


def rewind(t, start, duration, late, early, *, hold=0.32, max_rate=1.75):
    """Rewind simulation time only. Trapezoidal velocity with stationary bookends."""
    travel = duration - 2 * hold
    if hold < 0 or travel <= 0 or late <= early or max_rate <= 0:
        raise ValueError("invalid reverse cue")
    if late - early > 0.8 * travel * max_rate:
        raise ValueError("reverse too fast: lengthen cue or select a shorter action")
    x = np.clip((t - start - hold) / travel, 0.0, 1.0)
    f = 2.5 * x * x if x < 0.2 else 0.8 - 2.5 * (1 - x) ** 2 if x > 0.8 else x - 0.1
    return late - (late - early) * f / 0.8


def separate(a, b, margin=0.01):
    """Separating axes for transformed boxes (rotation and per-axis scale, no shear)."""
    axes = []
    for m, size in (a, b):
        m = np.asarray(m, float)
        dims = np.asarray(size, float)
        if (
            m.shape != (4, 4)
            or dims.shape != (3,)
            or not np.all(dims > 0)
            or not np.isfinite(m).all()
        ):
            raise ValueError("invalid box")
        edges = m[:3, :3]
        lengths = np.linalg.norm(edges, axis=0)
        if np.min(lengths) < 1e-9:
            raise ValueError("singular box")
        basis = edges / lengths
        if not np.allclose(basis.T @ basis, np.eye(3), atol=1e-6):
            raise ValueError("sheared box")
        axes.append((basis.T, edges * dims * 0.5, m[:3, 3]))
    u, e, p = axes[0]
    v, f, q = axes[1]
    tests = np.vstack((u, v, np.cross(u[:, None, :], v[None, :, :]).reshape(-1, 3)))
    lengths = np.linalg.norm(tests, axis=1)
    tests = tests[lengths > 1e-8] / lengths[lengths > 1e-8, None]
    return bool(
        np.any(
            abs(tests @ (p - q))
            > abs(tests @ e).sum(1) + abs(tests @ f).sum(1) + margin
        )
    )


@dataclass
class Direction:
    max_pan: float = 36.0
    max_zoom: float = 20.0
    max_travel: float = 1.1
    previous: dict = field(default_factory=dict)

    def check(
        self, shot, time, camera, *, clear=(), contacts=(), subjects=(), anchor=None, aspect=9 / 16
    ):
        """Call in presentation order. Speeds are degrees/s and focus distances/s.

        anchor is a moving subject position; travel is then measured relative to it (tracking shot).
        """

        def fail(reason):
            raise ValueError(f"{shot} at {time:.3f}s — {reason}")

        if not np.isfinite(time) or not 0 < aspect < float("inf"):
            fail("invalid time or aspect")
        p, q, fov = camera[:3]
        p = np.asarray(p, float)
        q = np.asarray(q, float)
        dist = np.linalg.norm(q - p)
        rail = p if anchor is None else p - np.asarray(anchor, float)
        if not np.isfinite(dist) or dist < 0.05 or not 1 < fov < 175:
            fail("invalid lens or focus")
        axis = (q - p) / dist
        for name, a, b in clear:
            if not separate(a, b):
                fail("collision " + name)
        for name, a, b, tol in contacts:
            delta = np.linalg.norm(np.subtract(a, b))
            if not delta <= tol:
                fail("lost contact " + name)
        right = np.cross(axis, [0, 1, 0])
        if np.linalg.norm(right) < 1e-6:
            fail("camera up singularity")
        right /= np.linalg.norm(right)
        up = np.cross(right, axis)
        for name, point, margin in subjects:
            v = np.subtract(point, p)
            if not 0 <= margin < 1 or not np.isfinite(v).all():
                fail("invalid subject " + name)
            h = (v @ axis) * tan(radians(fov / 2))
            if h <= 0 or max(abs(v @ right) / aspect, abs(v @ up)) > h * (1 - margin):
                fail("off screen " + name)
        if shot in self.previous:
            last, eye, vector, lens, depth = self.previous[shot]
            dt = time - last
            if dt <= 0:
                fail("non-increasing time")
            if degrees(acos(np.clip(axis @ vector, -1, 1))) > self.max_pan * dt:
                fail("pan too fast")
            if abs(fov - lens) > self.max_zoom * dt:
                fail("zoom too fast")
            if np.linalg.norm(rail - eye) > self.max_travel * min(dist, depth) * dt:
                fail("dolly too fast")
        self.previous[shot] = (time, rail.copy(), axis, fov, dist)


def hinge(pivot, angle, height, *, handle=0.92):
    """Rotate a local +Y lid about its lower X edge. Return centre and grip."""
    from frameforge.core.engine import T

    if height <= 0 or not 0 <= handle <= 1:
        raise ValueError("invalid height or handle position")
    rotation = pivot @ T(0, 0, 0, angle)
    return (
        rotation @ T(0, height * 0.5, 0),
        (rotation @ T(0, height * handle, 0))[:3, 3],
    )


@dataclass(frozen=True)
class Beat:
    """Presentation times in seconds. A visible reaction follows the event."""

    name: str
    cause: float
    action: float
    reaction: float
    end: float

    def validate(self, *, lead=0.25, hold=0.42):
        if not self.name or not (
            0
            <= self.cause
            <= self.action - lead
            < self.action
            < self.reaction
            <= self.end - hold
        ):
            raise ValueError(f"{self.name}: missing setup, action or reaction hold")
        return self


@dataclass
class Continuity:
    """Compare a return to a named event before the next choice changes it."""

    marks: dict = field(default_factory=dict)

    def match(self, event, *, positions, states, tolerance=0.015):
        if not event or not 0 <= tolerance < float("inf"):
            raise ValueError("invalid continuity mark")
        points = {key: np.asarray(v, float).copy() for key, v in positions.items()}
        if any(v.shape != (3,) or not np.isfinite(v).all() for v in points.values()):
            raise ValueError("positions must be 3D points")
        if not all(
            isinstance(v, (bool, int, float, str, type(None))) for v in states.values()
        ):
            raise ValueError("use scalar states, e.g. a hand name or signal color")
        if event not in self.marks:
            self.marks[event] = (points, dict(states))
            return
        old, flags = self.marks[event]
        if points.keys() != old.keys() or flags.keys() != states.keys():
            raise ValueError(f"{event}: missing or extra continuity markers")
        for key, v in points.items():
            if np.linalg.norm(v - old[key]) > tolerance:
                raise ValueError(f"{event}: position changed for {key}")
        for key, v in states.items():
            if flags[key] != v:
                raise ValueError(f"{event}: state changed for {key}")
