"""Stable wardrobe and hair geometry attached to the moving rig."""

from dataclasses import dataclass
from frameforge.core.engine import T, sin


@dataclass(frozen=True)
class Look:
    style: str
    height: float
    skin: str
    shadow: str
    hair: str
    highlight: str
    coat: str
    accent: str
    iris: str
    width: float = 1.0
    depth: float = 1.0
    spacing: float = 0.282
    eye_line: float = 0
    eye_size: float = 1.0
    face_model: str = "standard"

    def palette(self):
        return {
            "ffae73": self.skin,
            "e89561": self.shadow,
            "146e81": self.coat,
            "32a6aa": self.accent,
            "28aea4": self.accent,
            "366379": self.iris,
        }


CAST = {
    "milo": Look(
        "curl",
        0.87,
        "ffb575",
        "d07d4e",
        "482421",
        "854128",
        "257672",
        "df9c41",
        "397d71",
        1.04,
        0.94,
        0.30,
        -0.025,
        1.08,
    ),
    "iris": Look(
        "braid",
        1.06,
        "e6a16c",
        "c4724e",
        "2e1b21",
        "623932",
        "a83148",
        "d79946",
        "aa6130",
        0.94,
        1.05,
        0.264,
        0.024,
        0.9,
        face_model="iris",
    ),
    "emi": Look(
        "ribbon",
        0.96,
        "ffbc8a",
        "df916c",
        "24182a",
        "43283a",
        "ae2132",
        "ffc350",
        "ab5720",
    ),
    "kit": Look(
        "wool",
        0.88,
        "bc754e",
        "96523b",
        "351a1c",
        "683727",
        "d46a13",
        "ffcc65",
        "479387",
    ),
    "nova": Look(
        "headset",
        1.05,
        "ffac79",
        "d48160",
        "482355",
        "a2549e",
        "18324b",
        "16cdd5",
        "2384ac",
    ),
}


def costume(b, m, l):
    def box(p, d, c):
        b(m, p, d, c)

    box((0, -0.52, 0), (0.91, 1.17, 0.58), l.coat)
    box((0, 0.12, 0), (0.49, 0.36, 0.42), l.shadow)
    box((0, -0.93, 0), (0.94, 0.14, 0.6), l.accent)
    if l.style in ("curl", "braid"):
        box((0, -0.66, 0.308), (0.84, 0.61, 0.06), "203750")
        for k in (-1, 1):
            box((0.303 * k, -0.23, 0.328), (0.13, 0.63, 0.067), "274261")
            box((0.303 * k, -0.39, 0.371), (0.076, 0.076, 0.048), l.accent)
        box((0, -0.649, 0.356), (0.42, 0.25, 0.052), "345779")
        box((0, -0.566, 0.392), (0.39, 0.03, 0.019), "bda77a")
        box((0, 0.01, 0), (1.02, 0.202, 0.77), l.accent)
        if l.style == "braid":
            box((-0.26, -0.205, 0.396), (0.25, 0.5, 0.119), l.accent)
            for i in range(2):
                box((-0.26, -0.32 - 0.073 * i, 0.46), (0.25, 0.036, 0.02), l.coat)
        return
    if l.style == "ribbon":
        for k in (-1, 1):
            b(
                m @ T(k * 0.155, -0.23, 0.31, 0, 0, -k * 0.55),
                (0, 0, 0),
                (0.15, 0.77, 0.05),
                "fff1cb",
            )
            for j in range(3):
                box((k * 0.34, -0.56 - j * 0.1, 0.3), (0.07, 0.047, 0.03), l.accent)
        box((0, -0.69, 0), (0.96, 0.28, 0.65), "213549")
        box((0, -0.68, 0.34), (0.98, 0.044, 0.05), l.accent)
        box((0, -0.68, 0.39), (0.16, 0.135, 0.08), "f26938")
    else:
        box((0, -0.5, 0.31), (0.046, 0.95, 0.04), "382132")
        for k in (-1, 1):
            box((k * 0.26, -0.63, 0.31), (0.285, 0.26, 0.06), l.coat)
            box((k * 0.26, -0.54, 0.35), (0.29, 0.04, 0.04), l.accent)
        if l.style == "wool":
            box((0, -0.04, 0), (1.04, 0.32, 0.84), "ae1a31")
            box((0.23, -0.39, 0.39), (0.25, 0.67, 0.13), "be2133")
            for j in range(2):
                box((0.23, -0.56 - 0.1 * j, 0.46), (0.25, 0.04, 0.02), "ffbd7a")
        else:
            box((0, 0, -0.12), (1.04, 0.31, 0.76), "132038")
            box((0, 0.12, -0.12), (1.055, 0.055, 0.78), l.accent)
            b(
                m @ T(0, -0.4, 0.38, 0, 0, -0.73),
                (0, 0, 0),
                (0.127, 1.35, 0.06),
                "171425",
            )
            box((-0.1, -0.5, 0.42), (0.17, 0.16, 0.06), "f26526")


def hairdo(b, m, l, t):
    def box(p, d, c, g=0):
        b(m, p, d, c, g)

    h, u = l.hair, l.highlight
    box((0, 0.54, -0.04), (1.36, 0.34, 1.28), h)
    box((0, 0.06, -0.49), (1.32, 1.1, 0.37), h)
    for k in (-1, 1):
        box((0.628 * k, 0.2, -0.014), (0.13, 0.72, 1.034), h)
        box((0.635 * k, -0.13, 0.05), (0.16, 0.26, 0.18), l.shadow)
    if l.style == "curl":
        from random import Random

        r = Random(7)
        for j in range(5):
            for i in range(7):
                x = (i - 3) * 0.201
                y = 0.63 + 0.13 * (1 - abs(x)) + r.uniform(-0.068, 0.062)
                box(
                    (x, y, 0.52 - j * 0.257 + 0.003 * (i % 2)),
                    (0.207, 0.28, 0.285),
                    r.choice([h, u, "633128"]),
                )
                if j == 0:
                    box(
                        (x, y - 0.183, 0.602 + 0.004 * (i % 2)),
                        (0.203, r.uniform(0.22, 0.39), 0.177),
                        r.choice([h, u, "673026"]),
                    )
        for k in (-1, 1):
            box((k * 0.652, 0.177, 0.464), (0.122, 0.382, 0.228), h)
        return
    if l.style == "braid":
        plait(b, m, l, t)
        return
    heights = {
        "ribbon": [5, 4, 3, 2, 2, 3, 3, 3, 4, 5],
        "headset": [4, 3, 2, 2, 3, 4, 5, 6, 3, 2],
        "wool": [4, 3, 4, 3, 2, 3, 3, 4, 3, 4],
    }[l.style]
    for i, n in enumerate(heights):
        x = (i - 4.5) * 0.134
        box(
            (x, 0.68 - 0.038 * n, 0.58),
            (0.135, 0.076 * n, 0.17 + i % 3 * 0.035),
            u if i % 4 == 2 else h,
        )
        box(
            (x, 0.685 + i % 3 * 0.018, 0.16),
            (0.135, 0.12, 0.89),
            u if i % 3 == 1 else h,
        )
    if l.style == "ribbon":
        for k in (-1, 1):
            box((k * 0.64, -0.18, -0.36), (0.22, 1.35, 0.6), h)
            box((k * 0.61, -0.12, 0.55), (0.13, 0.86, 0.18), h)
            box((k * 0.61, -0.48, 0.55), (0.14, 0.064, 0.19), l.accent)
            box((k * 0.55, 0.64, -0.18), (0.54, 0.54, 0.58), h)
            box((k * 0.55, 0.69, -0.18), (0.55, 0.09, 0.6), "dd2335")
        for j in range(5):
            from math import cos

            box(
                (-0.63 + 0.135 * cos(j * 1.257), 0.46 + 0.135 * sin(j * 1.257), 0.69),
                (0.123, 0.125, 0.09),
                "ff4656",
            )
        box((-0.63, 0.46, 0.75), (0.13, 0.13, 0.08), l.accent)
    if l.style == "wool":
        box((0, 0.69, 0), (1.39, 0.45, 1.36), "a31224")
        box((0, 0.93, 0), (1.12, 0.16, 1.07), "be1b26")
        box((0, 1.125, 0), (0.33, 0.31, 0.33), "ffe6c6")
        for i in range(20):
            box(
                ((i - 9.5) * 0.073, 0.54, 0),
                (0.072, 0.23, 1.47),
                "e3312b" if i % 2 else "bd2027",
            )
            box(
                ((i - 9.5) * 0.073, 0.73, 0.69),
                (0.07, 0.074, 0.04),
                "ffeac5" if i % 3 == 0 else "c12528",
            )
    if l.style == "headset":
        box((0, 0.78, 0.02), (1.47, 0.11, 0.23), "19172d")
        for k in (-1, 1):
            box((k * 0.71, 0.39, 0.02), (0.11, 0.8, 0.24), "19172d")
            for j, c in enumerate(["17152a", l.accent, "241c36"]):
                box(
                    (k * (0.73 + j * 0.069), 0.018, 0.06),
                    (0.125, 0.54 - j * 0.09, 0.5 - j * 0.09),
                    c,
                    0.65 if j == 1 else 0,
                )
        for i in range(3):
            box((-0.49, 0.42 + 0.075 * i, 0.73), (0.22, 0.034, 0.04), l.accent, 0.55)
        for j in range(4):
            box(
                (0.12 * sin(t * 2 + j * 0.4), 0.46 - 0.32 * j, -0.86),
                (0.49 - 0.036 * j, 0.42, 0.42),
                u if j > 1 else h,
            )


def plait(b, m, l, t):
    """Side part with swept bangs, layered temple locks and tied braids."""
    from math import cos

    colors = [l.hair, "402225", "4e2928", "58302c", "69382a"]

    def lock(x, y, z, w, height, d, angle, c, tilt=0):
        b(m @ T(x, y, z, tilt, 0, angle), (0, 0, 0), (w, height, d), c, -13)

    for j in range(11):
        x = (j - 5) * 0.119
        top = 0.72 + 0.119 * cos(2.8 * x + 0.28)
        lock(x, top - 0.119, -0.035, 0.14, 0.245, 1.125, 0.036 * x, colors[1 + j % 3])
        # Separate the part from the brow line and sweep to the sides.
        side = 1 if j > 6 else -1
        fringe = 0.318 + 0.19 * max(0, 1 - abs(x - 0.19) * 1.63)
        lock(
            x,
            (top + fringe) * 0.5,
            0.581 + 0.006 * (j % 3),
            0.158,
            top - fringe,
            0.205,
            side * 0.39,
            colors[1 + (j * 7) % 3],
        )
    for k in (-1, 1):
        lock(0.616 * k, 0.15, 0.51, 0.143, 0.69, 0.196, k * 0.096, colors[2])
        lock(0.575 * k, 0.017, 0.582, 0.077, 0.59, 0.115, k * 0.045, colors[3])
        lock(0.67 * k, -0.035, -0.35, 0.245, 1.12, 0.61, 0.025 * k, colors[1])
        # The wave travels down the length. Alternate overlapping chevrons.
        for j in range(9):
            u = j / 8
            x = k * (0.694 + 0.063 * u + 0.045 * u * sin(t * 2.8 - u * 2))
            y = 0.17 - 0.163 * j
            z = 0.179 + 0.22 * u + 0.065 * u * sin(t * 2.8 - u * 2.2)
            for a in (-1, 1):
                lock(
                    x + a * 0.052,
                    y + a * 0.038,
                    z + 0.008 * a,
                    0.156 - 0.035 * u,
                    0.219,
                    0.287 - 0.09 * u,
                    a * 0.6,
                    colors[1 + (j + (a > 0)) % 3],
                )
        lock(x, y - 0.091, z, 0.251, 0.104, 0.244, 0.03 * k, l.accent)
        for j in (-1, 0, 1):
            lock(
                x + j * 0.063,
                y - 0.244,
                z + j * 0.014,
                0.096,
                0.224 - 0.039 * abs(j),
                0.142,
                j * 0.22,
                colors[j + 2],
            )
    # Brass leaf barrette, attached to the right temple.
    for j in (-1, 0, 1):
        b(
            m @ T(0.527 + 0.061 * j, 0.432 + 0.041 * j, 0.713, 0, 0, 0.57 - j * 0.36),
            (0, 0, 0),
            (0.067, 0.136, 0.046),
            l.accent,
        )
    b(m, (0.52, 0.414, 0.744), (0.077, 0.076, 0.033), "fff1bc", 0.25)
