"""Local glass fractures and ballistic slivers. Coordinates are in object space."""

from frameforge.core.engine import T, V
from math import pi, sin, cos, sqrt
from random import Random
from functools import lru_cache
from frameforge.environment.harbor import tri


@lru_cache(None)
def network(seed=8):
    rng = Random(seed)
    pieces = []
    # Every edge is immutable. Reveal its tip instead of rescaling a live crack.
    for k, angle in enumerate([2.34, 0.37, 4.52, 3.64, 1.24, 5.46]):
        p = V(0.993 * cos(angle), 0.993 * sin(angle), 0)
        base = angle + pi + rng.uniform(-0.55, 0.55)
        for i in range(8):
            a = base + rng.uniform(-0.38, 0.38)
            q = p + 0.105 * V(cos(a), sin(a), 0)
            pieces.append((k + i / 8, k + (i + 1) / 8, p, q, 0.011 - i * 0.00068))
            if i in (1, 3, 6):
                b = q.copy()
                a += rng.choice([-1, 1]) * rng.uniform(0.71, 1.22)
                for j in range(3):
                    a += rng.uniform(-0.43, 0.43)
                    c = b + 0.076 * V(cos(a), sin(a), 0)
                    if c @ c > 1:
                        break
                    pieces.append(
                        (
                            k + (i + 1) / 8 + j * 0.04,
                            k + (i + 1) / 8 + (j + 1) * 0.04,
                            b,
                            c,
                            0.0054,
                        )
                    )
                    b = c
            p = q
    return tuple(pieces)


def fracture(s, frame, radius, level, seed=8):
    for start, end, p, q, width in network(seed):
        if level <= start:
            continue
        f = min(1, (level - start) / (end - start))
        if f < 0.018:
            continue
        pt = frame[:3, 3]
        a = pt + frame[:3, :3] @ (p * radius)
        b = pt + frame[:3, :3] @ ((p + (q - p) * f) * radius)
        # triangle strips avoid the fixed cap extension of Stage.bar
        d = frame[:3, :3] @ V(q[1] - p[1], p[0] - q[0], 0)
        d *= width * radius * 1.54 / sqrt(d @ d)
        for i, j, c, g in [(-0.72, 0.14, "102239", 0), (0.14, 0.94, "e3f4ff", 0.48)]:
            tri(s, a + i * d, a + j * d, b + j * d, c, g)
            tri(s, a + i * d, b + j * d, b + i * d, c, g)


def slivers(s, origin, floor, t, seed=17, count=28):
    rng = Random(seed)
    for i in range(count):
        phase = i * 2.39996
        r = rng.uniform(0.05, 0.24)
        speed = rng.uniform(0.33, 1.4)
        v = rng.uniform(0.53, 2.47)
        length = rng.uniform(0.04, 0.14)
        w = rng.uniform(0.018, 0.055)
        spin = rng.uniform(-11, 11)
        if t < 0:
            continue
        land = (v + sqrt(v * v + 19.62 * max(0, origin[1] - floor))) / 9.81
        u = min(land, t)
        d = r + u * speed + 0.08 * min(1, max(0, t - land) * 6)
        y = max(floor + 0.008, origin[1] + v * u - 4.905 * u * u)
        m = T(
            origin[0] + d * cos(phase),
            y,
            origin[2] + d * sin(phase),
            -pi / 2 + spin * u * max(0, 1 - u / land),
            phase + spin * u,
        )
        a, b, c = [
            (m @ T(*p))[:3, 3] for p in [(0, 0, 0), (length, 0, 0), (0.015, w, 0)]
        ]
        for x, z in ((b, c), (c, b)):
            tri(s, a, x, z, ["83abbc", "accadc", "335566", "d5e9f7"][i % 4], 0.09)
            tri(s, a, x, x * 0.89 + z * 0.11, "edfaff", 0.54)
