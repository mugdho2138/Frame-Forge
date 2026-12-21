"""Iris's facial model, with local-space lid, brow and smile controls."""

from frameforge.core.engine import T, E, rgb
from math import atan2, hypot


def sculpt(stage, m, look):
    # Bevel the cheeks below the temples while keeping the forehead under the fringe.
    if hasattr(stage, "M"):
        m = stage.M @ m
        stage = stage.s
    levels = []
    for y, w, d, c in [
        (-0.522, 0.391, 0.461, 0.078),
        (-0.455, 0.495, 0.545, 0.078),
        (-0.257, 0.569, 0.55, 0.066),
        (0.098, 0.6, 0.55, 0.053),
        (0.554, 0.6, 0.55, 0.053),
    ]:
        profile = [
            (-w + c, d),
            (w - c, d),
            (w, d - c),
            (w, -0.46),
            (w - c, -0.55),
            (-w + c, -0.55),
            (-w, -0.46),
            (-w, d - c),
        ]
        levels.append([(m @ T(x, y, z))[:3, 3] for x, z in profile])

    def tri(a, b, c):
        stage.data.append([*a, 0, *b, 0, *c, 0, -1, 0, 0, *rgb(look.skin), 0.001])

    for lo, hi in zip(levels, levels[1:]):
        for j in range(8):
            tri(lo[j - 1], lo[j], hi[j])
            tri(lo[j - 1], hi[j], hi[j - 1])
    for j in range(1, 7):
        tri(levels[0][0], levels[0][j + 1], levels[0][j])
        tri(levels[-1][0], levels[-1][j], levels[-1][j + 1])


def face(b, m, a, look):
    def line(x, y, u, v, w, z, c):
        b(
            m @ T((x + u) / 2, (y + v) / 2, z, 0, 0, atan2(v - y, u - x)),
            (0, 0, 0),
            (hypot(u - x, v - y) + 0.006, w, 0.018),
            c,
        )

    ink = "2a1421"
    for k in [-1, 1]:
        x = k * 0.264
        y = -0.083
        opening = a["eyes"] * (a.get("wink", 1) if k < 0 else 1)
        h = min(0.248, 0.222 * opening)
        top = y + h * 0.5
        if opening > 0.12:
            b(m, (x, y, 0.558), (0.265, h, 0.024), "fff2dc")
            px = x + max(-0.052, min(0.052, 0.052 * a["gx"] - k * 0.012))
            py = y + h * 0.065 * a["gy"]
            b(m, (px, py, 0.572), (0.148, h * 0.835, 0.012), "41202a")
            b(m, (px, py - 0.197 * h, 0.582), (0.119, h * 0.393, 0.013), look.iris)
            b(m, (px, py + 0.084 * h, 0.591), (0.086, h * 0.486, 0.012), "1d1421")
            b(
                m,
                (px - 0.034, py + 0.168 * h, 0.601),
                (0.04, 0.175 * h, 0.016),
                "fffbe6",
                0.35,
            )
            b(
                m,
                (px + 0.029, py - 0.25 * h, 0.6),
                (0.022, 0.092 * h, 0.013),
                "ffd69d",
                0.18,
            )
        line(x - k * 0.135, top - 0.003, x + k * 0.087, top + 0.008, 0.03, 0.586, ink)
        line(x + k * 0.084, top + 0.008, x + k * 0.17, top + 0.037, 0.029, 0.588, ink)
        line(x + k * 0.11, top + 0.015, x + k * 0.14, top + 0.06, 0.017, 0.59, ink)
        # Soft arch, tapered at the outside.
        brow = (
            y
            + 0.208
            + 0.033 * (opening - 0.85)
            + a.get("brow", 0.022)
            + k * a.get("asym", 0) * 0.51
        )
        slope = 0.105 * a["angle"]
        line(
            x - k * 0.124,
            brow - slope,
            x + k * 0.044,
            brow + 0.025,
            0.027,
            0.566,
            "572d2b",
        )
        line(
            x + k * 0.044,
            brow + 0.025,
            x + k * 0.138,
            brow + 0.003 + slope,
            0.021,
            0.567,
            "65322b",
        )
    smile = a["smile"]
    width = 0.83 * a["width"]
    gap = 0.69 * a["gap"]
    for j in range(-6, 7):
        u = j / 6
        height = 0.018 + gap * (1 - u * u * 0.84)
        x = u * width * 0.5
        y = -0.325 + 0.84 * smile * u * u + 0.005 * u
        b(m, (x, y, 0.554), (width / 11.9, height, 0.041), "732d36")
        if gap > 0.027 and abs(j) < 5:
            b(
                m,
                (x, y - height * 0.17, 0.578),
                (width / 11.9, height * 0.32, 0.01),
                "c26161",
            )
        if smile > 0.031 and gap > 0.033 and abs(j) < 5:
            b(
                m,
                (x, y + height * 0.225, 0.58),
                (width / 11.9, height * 0.32, 0.014),
                "ffe2c7",
            )


def react(a, t):
    """Watch Milo first, then follow the light with a delayed smile."""
    wonder = E(t, 2.22, 2.69) - E(t, 3.17, 4.03)
    warmth = E(t, 3.76, 5.98) - E(t, 6.94, 7.59)
    rise = E(t, 6.91, 7.48)
    joy = E(t, 7.77, 9.33)
    a.update(
        eyes=0.947 + 0.124 * wonder - 0.094 * warmth + 0.147 * rise - 0.226 * joy,
        angle=-0.072 - 0.055 * wonder + 0.093 * warmth,
        smile=0.024 - 0.02 * wonder + 0.036 * warmth - 0.009 * rise + 0.052 * joy,
        width=0.195 - 0.059 * wonder + 0.079 * warmth - 0.04 * rise + 0.134 * joy,
        gap=0.004 + 0.046 * wonder + 0.042 * warmth + 0.04 * rise + 0.019 * joy,
        brow=0.011 + 0.038 * wonder + 0.025 * rise - 0.027 * joy,
        asym=0.03 * (1 - rise) - 0.012 * warmth,
    )
    a["gx"] += 0.29 * (E(t, 3.15, 4.22) - E(t, 5.06, 5.65))
    a["gy"] -= 0.51 * (E(t, 2.24, 2.52) - E(t, 3.18, 3.58))
    a["roll"] += 0.064 * warmth - 0.058 * joy
