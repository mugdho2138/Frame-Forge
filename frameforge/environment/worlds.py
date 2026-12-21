"""Deterministic sets with separately selectable atmosphere and weather."""

from frameforge.core.engine import Stage, T, I, V, sin, cos, pi
from random import Random

LIGHT = {
    "amber": (0.89, (1.24, 0.91, 0.65), (0.94, 0.45, 0.17, 0.072)),
    "frost": (0.71, (0.62, 0.85, 1.44), (0.17, 0.38, 0.69, 0.059)),
    "electric": (0.44, (0.57, 0.69, 1.33), (0.18, 0.042, 0.29, 0.061)),
}


def block(s, x, y, z, w, h, d, c, g=0):
    return s.box(I, (x, y, z), (w, h, d), c, g)


def lantern(s, x, y, z, k):
    for dy, w, h, c, g in [
        (0, 0.42, 0.62, "ff9c3b", 3),
        (0.36, 0.55, 0.11, "382132", 0),
        (-0.36, 0.51, 0.11, "311e27", 0),
        (0.46, 0.33, 0.11, "563436", 0),
    ]:
        block(s, x, y + dy * k, z, w * k, h * k, w * k, c, g)
    for j in range(4):
        block(
            s,
            x,
            y + (j - 1.5) * 0.146 * k,
            z,
            0.431 * k,
            0.017 * k,
            0.431 * k,
            "b6542c",
        )
        block(
            s,
            x + (0.2 if j % 2 else -0.2) * k,
            y,
            z + (0.2 if j > 1 else -0.2) * k,
            0.035 * k,
            0.64 * k,
            0.035 * k,
            "54202a",
        )


def maple(s, R):
    block(s, 0, -0.25, 0, 60, 0.44, 60, "754531")
    for j in range(-7, 30):
        for k in range(-2, 3):
            block(
                s,
                k * 1.22 + 0.27 * (j % 2),
                -0.1,
                -j * 0.73,
                1.2,
                0.2,
                0.715,
                R.choice(["937269", "a58978", "856867"]),
            )
    for z in [-3, -8, -13]:
        for k in [-1, 1]:
            x = k * 2.39
            block(s, x, 2.84, z, 0.47, 5.68, 0.49, "b02313")
            block(s, x, 0.47, z, 0.55, 0.94, 0.57, "27192a")
            block(s, x, 5.6, z, 1, 0.31, 0.9, "d63c0d")
            block(s, x, 4.13, z, 0.045, 0.44, 0.045, "381b18")
            lantern(s, x, 3.5, z + 0.43, 1.18)
            block(s, x, 4.42, z, 0.16, 0.13, 1.17, "371714")
            block(s, x, 4.1, z + 0.43, 0.045, 0.65, 0.045, "361b22")
        for y, w, h, c in [
            (4.6, 6.4, 0.26, "bd3117"),
            (5.59, 7.8, 0.42, "bd2411"),
            (5.96, 8.3, 0.33, "21182b"),
        ]:
            block(s, 0, y, z, w, h, 0.68, c)
        block(s, 0, 5.01, z, 0.75, 1.06, 0.81, "ff9a21")
        block(s, 0, 5.01, z, 0.64, 0.95, 0.84, "301629")
    for k in (-1, 1):
        for j in range(13):
            z = 2 - j * 1.6
            block(s, 2.12 * k, 0.61, z, 0.16, 1.32, 0.19, "99251b")
            block(s, 2.12 * k, 1.31, z, 0.23, 0.17, 0.26, "382038")
            for y in [0.38, 1.08]:
                block(s, 2.12 * k, y, z - 0.8, 0.16, 0.15, 1.61, "c23e1a")
            if j % 3 == 1:
                lantern(s, 2.12 * k, 1.81, z, 0.88)
            x = k * R.uniform(3.1, 6)
            block(s, x, 3, z, 0.63, 7, 0.63, "462128")
            for a in range(6):
                end = V(
                    x + R.uniform(-2.8, 2.8), R.uniform(3.8, 8.8), z + R.uniform(-2, 2)
                )
                s.bar(V(x, 2.5, z), end, 0.24, "43202b")
                for i in range(23):
                    block(
                        s,
                        *(
                            end
                            + V(
                                R.uniform(-1.3, 1.3),
                                R.uniform(-0.6, 0.6),
                                R.uniform(-1, 1),
                            )
                        ),
                        R.uniform(0.32, 0.97),
                        R.uniform(0.12, 0.47),
                        0.55,
                        R.choice(["c6220c", "fa5a0d", "ae1814", "ff990d", "ffbe1f"])
                    )
    for j in range(900):
        x = R.uniform(-3, 3)
        s.box(
            T(x, 0.016, R.uniform(-9, 4), 0, R.random() * 6),
            (0, 0, 0),
            (0.15, 0.023, 0.092),
            R.choice(["ff9325", "c5330d", "e6b127"]),
        )


def alpine(s, R):
    block(s, 0, -0.24, 0, 70, 0.48, 70, "cbdef6")
    for i in range(83):
        x = R.uniform(-14, 14)
        z = R.uniform(-24, -10) if abs(x) < 4 else R.uniform(-23, 1)
        h = R.uniform(4, 10)
        block(s, x, h * 0.4, z, 0.48, h * 0.81, 0.48, "372130")
        for j in range(7):
            w = h * (0.27 - 0.034 * j)
            for k in range(2):
                m = T(x, h * (0.24 + j * 0.119), z, 0, k * 0.76)
                s.box(m, (0, 0, 0), (w, h * 0.11, w), "12384a")
                s.box(m, (0, h * 0.054, 0), (w * 0.95, h * 0.063, w * 0.95), "ceeafa")
    for j in range(160):
        x = R.choice([-1, 1]) * R.uniform(1.65, 6)
        s.box(
            T(x, 0, R.uniform(-9, 4), 0.1, R.random(), 0.14),
            (0, 0, 0),
            (1.22, R.uniform(0.21, 1.12), 0.96),
            "dcefff",
        )
    x = -1.45
    for j in range(15):
        block(
            s,
            x,
            0.16 + j * 0.31,
            -6,
            6,
            0.302,
            4.4,
            R.choice(["632a1d", "77402e", "8a4832"]),
        )
    for k in (-1, 1):
        for j in range(13):
            block(
                s,
                x + k * (3 - j * 0.23),
                4.55 + j * 0.21,
                -6,
                0.48,
                0.48,
                4.4,
                "723824",
            )
        roof = T(x + k * 1.77, 5.76, -6, 0, 0, -k * 0.71)
        s.box(roof, (0, 0, 0), (5, 0.32, 5.6), "392536")
        s.box(roof, (0, 0.29, 0), (5.13, 0.29, 5.66), "f0ffff")
        for j in range(13):
            s.box(
                roof,
                (-2.4 + j * 0.395, -0.17, 2.82),
                (0.065, 0.095, 0.078),
                "ffb850",
                6,
            )
        for j in range(3):
            for a in range(3):
                block(
                    s,
                    x + k * 1.83 + (j - 1) * 0.51,
                    2.49 + (a - 1) * 0.68,
                    -3.71,
                    0.47,
                    0.64,
                    0.16,
                    "ff993c",
                    3.6,
                )
        block(s, x + k * 1.83, 1.36, -3.64, 1.94, 0.18, 0.44, "eefaff")
    block(s, x, 1.6, -3.73, 1.5, 3.2, 0.25, "392531")
    block(s, x, 2.37, -3.56, 0.91, 0.78, 0.14, "ffd46b", 2)
    block(s, x, 5.44, -3.65, 0.78, 0.8, 0.16, "ffb736", 3)
    block(s, x - 2.05, 6.3, -6.57, 0.81, 2.95, 0.84, "743734")
    block(s, x - 2.05, 7.8, -6.57, 1.06, 0.22, 1.12, "f1ffff")
    s.lamp((-1, 2, -3.21), "ff8929", 6)


def city(s, R):
    s.ocean = True
    s.plane = 0.0
    block(s, 0, -0.17, -6, 60, 0.32, 50, "101626")
    for j in range(-6, 25):
        for k in range(-4, 5):
            block(s, k * 1.15, -0.055, -j * 0.92, 1.13, 0.11, 0.901, "263146")
    neon = ["ff1477", "05ebff", "ff5351", "8c48ff", "ffd365"]
    for k in (-1, 1):
        for i in range(9):
            z = 1 - i * 3.56
            x = k * (4.5 + R.random() * 0.51)
            h = R.uniform(10, 28)
            block(
                s, x, h / 2, z, 3.7, h, 3.52, R.choice(["244268", "381d42", "372949"])
            )
            c = R.choice(neon)
            for j in range(5):
                y = 1.86 + j * 3.7
                block(s, x - k * 1.87, y, z, 0.1, 2.5, 3.21, "0b1530")
                for n in range(5):
                    block(
                        s,
                        x - k * 1.95,
                        y,
                        z - 1.2 + 0.6 * n,
                        0.12,
                        2.28,
                        0.51,
                        R.choice([c, "121835", "25437a"]),
                        R.choice([0.21, 0.69]),
                    )
                block(s, x - k * 2.03, y + 1.36, z, 0.61, 0.18, 3.54, "11253f")
                block(s, x - k * 2.32, y + 1.38, z, 0.065, 0.069, 3.51, c, 3)
            block(s, x - k * 2, 2.1, z + 1.62, 0.25, 4.2, 0.26, "172436")
            y = R.uniform(4.5, 7)
            block(s, x - k * 2.36, y, z, 1.15, 3.47, 0.27, c, 2)
            block(s, x - k * 2.36, y, z + 0.15, 1, 3.31, 0.06, "241336")
            for a in range(3):
                for n, row in enumerate(
                    R.choice(
                        [
                            ["111", "001", "111", "100", "111"],
                            ["010", "111", "010", "111", "010"],
                            ["111", "101", "101", "101", "111"],
                        ]
                    )
                ):
                    for j, bit in enumerate(row):
                        if bit == "1":
                            block(
                                s,
                                x - k * 2.36 + (j - 1) * 0.19,
                                y + (a - 1) * 1.03 + 0.17 * (2 - n),
                                z + 0.21,
                                0.16,
                                0.145,
                                0.08,
                                c,
                                4,
                            )
            for j in range(3):
                block(s, k * 2.79, 0.34, z + j * 0.53, 0.16, 0.68, 0.16, "172133")
                block(s, k * 2.79, 0.61, z + j * 0.53, 0.18, 0.084, 0.18, c, 3)
            if i % 2:
                for j in range(16):
                    a = (j - 8) * 0.4
                    s.bar(
                        V(a, y + 0.086 * a * a, z),
                        V(a + 0.4, y + 0.086 * (a + 0.4) ** 2, z),
                        0.04,
                        "1b1728",
                    )
    for i in range(12):
        x = R.uniform(-9, 9)
        block(s, x, 8, -28, 2.5, R.uniform(18, 34), 3, "13192f")
        for j in range(16):
            block(s, x, 1 + j * 1.44, -26.4, 1.4, 0.26, 0.14, R.choice(neon), 2)


SETS = {"shrine": maple, "cabin": alpine, "alley": city}


def world(location, light, weather, t=0, seed=31):
    s = Stage()
    s.amb, s.tint, s.haze = LIGHT[light]
    s.t = t
    s.spots = []
    block(s, 0, 9, -34, 99, 80, 1, "4567aa", -100)
    for k in (-1, 1):
        block(s, k * 36, 9, 0, 1, 84, 76, "4567aa", -100)
    block(s, 0, 40, 0, 76, 1, 76, "4567aa", -100)
    SETS[location](s, Random(seed))
    R = Random(seed + 101)
    count, speed, size, color = {
        "leaves": (95, 1.2, 0.11, "ff8b13"),
        "snow": (1300, 1.5, 0.038, "e4faff"),
        "rain": (1350, 9, 0.011, "80caff"),
        "clear": (0, 0, 0, "ffffff"),
    }[weather]
    for j in range(count):
        y = (R.random() * 12 - speed * t) % 12
        x = R.uniform(-6, 6) + sin(t + j) * 0.32
        z = R.uniform(-12, 3.5)
        if abs(x) < 1.25 and z > -0.9:
            continue
        rain = weather == "rain"
        s.box(
            T(x, y, z, 0, j, 0.12 if rain else t + j),
            (0, 0, 0),
            (size, 0.22 if rain else size * 0.7, size * 0.67),
            color,
            0.4 if rain else 1.33,
        )
    return s
