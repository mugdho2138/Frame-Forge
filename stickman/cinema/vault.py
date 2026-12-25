"""Procedural sports still. python -m stickman.cinema.vault [output.png]"""

import sys
import numpy as np
import cv2
from .nature import Soup, hexc
from .world import Place, Lamp, Film, PLAIN, CLAY, TIN
from .duel import X, Y, Z, unit, hinge

V = lambda *p: np.array(p, float)


class Surface(Soup):
    def loft(self, a, b, profile, color, side=Z, n=32):
        """Cross sections (fraction, radius in profile, depth[, offset])."""
        axis = unit(b - a)
        x = unit(np.cross(axis, side))
        z = np.cross(x, axis)
        ang = np.arange(n) * 2 * np.pi / n
        rows = [
            a
            + (b - a) * t
            + (np.cos(ang)[:, None] * r + sum(dx)) * x
            + np.sin(ang)[:, None] * w * z
            for t, r, w, *dx in profile
        ]
        self.grid(np.array(rows), (0, 0), hexc(color), PLAIN, wrap=True)

    def oval(self, p, r, c, up=Y, side=Z):
        a, b, d = r
        self.loft(
            p - up * b,
            p + up * b,
            [
                ((1 + np.sin(t)) / 2, a * np.cos(t), d * np.cos(t))
                for t in np.linspace(-1.57, 1.57, 17)
            ],
            c,
            side,
        )

    def rod(self, a, b, r, c):
        self.tube([a, b], r, hexc(c), PLAIN, 14, cap=True)


def athlete():
    s = Surface()
    skin = "c77e55"
    red = "d51029"
    navy = "112351"
    white = "f9f6ed"
    hair = "291818"
    rng = np.random.default_rng(42)
    hip = V(-0.175, 1.36, 0)
    top = V(-0.365, 1.865, 0)
    s.loft(
        hip - 0.085 * Y,
        top + 0.066 * Y,
        [
            (0, 0.073, 0.116),
            (0.12, 0.134, 0.174),
            (0.29, 0.119, 0.154),
            (0.45, 0.106, 0.15),
            (0.65, 0.128, 0.181),
            (0.78, 0.151, 0.192, 0.014),
            (0.88, 0.144, 0.207, 0.013),
            (0.96, 0.11, 0.202),
            (1, 0.065, 0.11),
        ],
        red,
    )
    s.loft(
        hip - 0.13 * Y,
        hip + 0.103 * Y,
        [
            (0, 0.055, 0.094),
            (0.18, 0.127, 0.17),
            (0.49, 0.158, 0.185, -0.02),
            (0.77, 0.148, 0.17, -0.026),
            (1, 0.127, 0.16, -0.04),
        ],
        navy,
    )
    for i in range(3):
        p = hip + (0.12 + i * 0.031) * Y - 0.057 * X
        s.oval(p + 0.142 * Z, (0.056, 0.004, 0.01), "c70c21", unit(Y + 0.42 * X))
    s.rod(top, top + 0.19 * Y + 0.01 * X, [0.085, 0.064], skin)
    # Tilt the entire face and its features towards the bar.
    up = unit(Y - 0.36 * X)
    f = unit(X + 0.36 * Y)
    h = top + 0.215 * Y + 0.022 * X

    def pt(x, y, z):
        return h + f * x + up * y + Z * z

    s.loft(
        pt(0, -0.125, 0),
        pt(0, 0.132, 0),
        [
            (0, 0.032, 0.035, 0.058),
            (0.08, 0.063, 0.055, 0.033),
            (0.21, 0.082, 0.072, 0.013),
            (0.35, 0.099, 0.083),
            (0.49, 0.1, 0.082, -0.006),
            (0.59, 0.106, 0.086, -0.005),
            (0.78, 0.095, 0.079, -0.009),
            (0.93, 0.071, 0.062, -0.012),
            (1, 0.022, 0.022, -0.01),
        ],
        skin,
    )
    s.loft(
        pt(0.093, -0.047, 0),
        pt(0.093, 0.021, 0),
        [
            (0, 0.006, 0.012),
            (0.17, 0.015, 0.017, 0.012),
            (0.31, 0.016, 0.014, 0.013),
            (1, 0.007, 0.009),
        ],
        skin,
    )
    for k in [-1, 1]:
        s.oval(pt(-0.017, -0.026, k * 0.081), (0.019, 0.033, 0.012), skin, up)
        s.oval(pt(-0.018, -0.025, k * 0.092), (0.01, 0.019, 0.004), "a4543e", up)
        s.oval(pt(0.081, 0.002, k * 0.04), (0.012, 0.008, 0.014), white, up)
        s.oval(pt(0.09, 0.003, k * 0.045), (0.006, 0.007, 0.007), "231a1b", up)
        s.rod(
            pt(0.09, 0.014, k * 0.023), pt(0.07, 0.02, k * 0.065), [0.004, 0.005], hair
        )
        s.rod(
            pt(0.096, -0.072, 0), pt(0.082, -0.071, k * 0.033), [0.004, 0.002], "642e2a"
        )
    s.oval(pt(-0.023, 0.065, 0), (0.119, 0.09, 0.093), hair, up)
    s.oval(pt(-0.049, 0.034, 0.022), (0.069, 0.069, 0.078), hair, up)
    s.oval(pt(-0.077, 0.015, 0), (0.05, 0.088, 0.074), hair, up)
    for j in range(150):
        a = rng.uniform(-1.55, 1.55)
        b = rng.uniform(-0.95, 0.95)
        p = pt(
            -0.02 + 0.109 * np.sin(a) * np.cos(b),
            0.068 + 0.08 * np.cos(a) * np.cos(b),
            0.089 * np.sin(b),
        )
        s.tube(
            [p, p + 0.022 * up - 0.012 * f, p + 0.025 * up - 0.054 * f],
            [0.014, 0.015, 0.001],
            hexc(rng.choice([hair, "3c231e", "211518"])),
            PLAIN,
            8,
        )

    # A cubic centreline drives both grips and the pole geometry.
    def pole(t):
        return (
            (1 - t) ** 3 * V(-0.748, 2.46, 0)
            + 3 * t * (1 - t) ** 2 * V(0.68, 2.40, 0)
            + 3 * t * t * (1 - t) * V(1.12, 1.55, 0)
            + t**3 * V(0.596, 0.003, 0)
        )

    s.tube(
        [pole(t) for t in np.linspace(0, 1, 128)],
        0.019,
        hexc("f6e1b8"),
        PLAIN,
        24,
        cap=True,
    )
    for start, end, color in [
        (0, 0.009, navy),
        (0.009, 0.24, white),
        (0.24, 0.25, navy),
    ]:
        s.tube(
            [pole(t) for t in np.linspace(start, end, 36)],
            0.021,
            hexc(color),
            PLAIN,
            24,
            cap=True,
        )
    for k, t in [(1, 0.026), (-1, 0.211)]:
        g = pole(t)
        tangent = unit(pole(t + 0.001) - pole(t))
        shoulder = top + 0.189 * k * Z
        wrist = g - 0.065 * Y + 0.028 * k * Z
        elbow = hinge(shoulder, wrist, -X + 0.5 * Y if k == 1 else X - Y, 0.333, 0.284)
        s.oval(shoulder, (0.093, 0.106, 0.09), skin, unit(elbow - shoulder))
        s.loft(
            shoulder,
            elbow,
            [
                (0, 0.081, 0.078),
                (0.25, 0.082, 0.074),
                (0.51, 0.071, 0.067),
                (0.68, 0.065, 0.059),
                (0.9, 0.045, 0.044),
                (1, 0.044, 0.042),
            ],
            skin,
        )
        s.oval(elbow, (0.047, 0.047, 0.047), skin)
        s.loft(
            elbow,
            wrist,
            [
                (0, 0.042, 0.041),
                (0.2, 0.055, 0.051),
                (0.38, 0.049, 0.047),
                (0.77, 0.031, 0.033),
                (1, 0.029, 0.032),
            ],
            skin,
        )
        s.rod(wrist - 0.018 * Y, wrist + 0.018 * Y, 0.035, white)
        s.oval(g - 0.023 * Y + 0.023 * k * Z, (0.048, 0.049, 0.025), skin)
        for j in range(4):
            p = g + (j - 1.5) * 0.021 * tangent
            s.tube(
                [
                    p + 0.034 * k * Z - 0.023 * Y,
                    p + 0.031 * k * Z + 0.017 * Y,
                    p + 0.03 * Y,
                    p - 0.024 * k * Z + 0.014 * Y,
                    p - 0.026 * k * Z - 0.009 * Y,
                ],
                [0.012, 0.012, 0.011, 0.01, 0.008],
                hexc(skin),
                PLAIN,
                12,
                cap=True,
            )
        s.rod(
            g - 0.036 * tangent - 0.033 * Y,
            g + 0.002 * tangent - 0.023 * Y - 0.019 * k * Z,
            0.014,
            skin,
        )
        a = hip + k * 0.092 * Z
        knee = V(0.276, 1.444, 0.115) if k == 1 else V(-0.429, 0.981, -0.09)
        foot = V(0.135, 1.028, 0.133) if k == 1 else V(-0.743, 0.681, -0.1)
        s.loft(
            a,
            knee,
            [
                (0, 0.129, 0.102),
                (0.34, 0.123, 0.098),
                (0.62, 0.105, 0.082),
                (0.87, 0.073, 0.067),
                (1, 0.067, 0.059),
            ],
            skin,
        )
        s.loft(
            a,
            knee,
            [
                (-0.22, 0.081, 0.075),
                (0, 0.143, 0.106),
                (0.29, 0.134, 0.106),
                (0.57, 0.117, 0.097),
                (0.61, 0.114, 0.094),
            ],
            navy,
        )
        s.loft(a, knee, [(0.57, 0.118, 0.098), (0.59, 0.117, 0.097)], "4572b9")
        s.oval(knee, (0.07, 0.07, 0.063), skin)
        s.loft(
            knee,
            foot,
            [
                (0, 0.062, 0.058),
                (0.14, 0.063, 0.057),
                (0.32, 0.072, 0.062, 0.014),
                (0.47, 0.062, 0.056, 0.012),
                (0.78, 0.035, 0.034),
                (1, 0.034, 0.032),
            ],
            skin,
        )
        s.rod(foot + 0.2 * (knee - foot), foot, [0.04, 0.036], white)
        d = unit(X - 0.41 * Y if k == 1 else X - 2.2 * Y)
        q = unit(np.cross(Z, d))
        s.loft(
            foot - 0.074 * d - 0.044 * q,
            foot + 0.214 * d - 0.044 * q,
            [
                (0, 0.03, 0.033),
                (0.12, 0.063, 0.044),
                (0.32, 0.068, 0.05),
                (0.58, 0.047, 0.054, 0.012),
                (0.87, 0.032, 0.057, 0.024),
                (1, 0.013, 0.028, 0.027),
            ],
            white,
        )
        s.rod(foot - 0.06 * d - 0.094 * q, foot + 0.19 * d - 0.094 * q, 0.013, navy)
        for j in range(3):
            p = foot + 0.049 * Z + (0.028 * j + 0.021) * d - 0.069 * q
            s.rod(p, p + 0.034 * d + 0.052 * q, 0.008, red)
    return s.done()


def stadium():
    s = Surface()
    rng = np.random.default_rng(6)

    def box(p, d, c):
        s.box(p, d, hexc(c), PLAIN)

    box((0, -0.09, 0), (90, 0.16, 70), "549338")
    box((0, -0.05, 0), (30, 0.099, 1.42), "b24432")
    for z in [-0.64, 0.64]:
        box((0, 0.001, z), (30, 0.003, 0.036), "eeeada")
    box((0.61, 0.003, 0), (0.32, 0.005, 0.26), "bbc5c9")
    box((0.61, 0.007, 0), (0.28, 0.005, 0.225), "242732")
    box((2.3, 0.266, 0), (3, 0.53, 4), "1655b2")
    box((2.3, 0.54, 0), (3.02, 0.045, 4.02), "407be3")
    for i in range(7):
        z = -9 - i * 0.86
        box((0, 0.18 * i, z), (42, 0.36 * i + 0.38, 1), "344661")
    for h in [0.28, 0.94, 3.05, 3.26]:
        box((0, h, -8.8 if h < 2 else -14), (45, 0.16, 0.2), "e7edef")
    for x in range(-16, 17):
        s.rod(V(x, 0, -8.8), V(x, 1, -8.8), 0.032, "748797")
    for j in range(-6, 7):
        a = V(j * 2.34, 4.76, -14)
        s.rod(a - 1.6 * Y, a, 0.019, "a3b0ba")
        u = np.linspace(0, 1, 27)[:, None]
        edge = a + u * 1.05 * X + 0.19 * u * np.sin(8 * u + j) * Z - 0.084 * u * Y
        for i, c in enumerate(
            [
                ["19427d", "ffffff", "cc223b"],
                ["fbcd33", "218152", "218152"],
                ["ce192c", "ffffff", "ce192c"],
            ][j % 3]
        ):
            s.grid(
                np.array([edge - 0.19 * (i + 1) * Y, edge - 0.19 * i * Y]),
                (0, 0),
                hexc(c),
                PLAIN,
            )
    yield s.done()
    for i in range(18):
        s = Surface()
        shirt = rng.choice(["b13627", "e6e1d8", "2979bf", "efad29", "232e46", "15645c"])
        skin = rng.choice(["d08d65", "81452a", "efbb97"])
        s.loft(
            0.04 * Y,
            0.638 * Y,
            [(0, 0.18, 0.13), (0.69, 0.21, 0.13), (0.86, 0.2, 0.12), (1, 0.078, 0.07)],
            shirt,
        )
        s.rod(0.54 * Y, 0.73 * Y, 0.073, skin)
        s.oval(0.749 * Y, (0.112, 0.146, 0.114), skin)
        s.oval(
            0.832 * Y, (0.12, 0.079, 0.122), rng.choice(["33201d", "1b1a1d", "a97547"])
        )
        for k in [-1, 1]:
            a = 0.49 * Y + 0.184 * k * X
            b = a + 0.09 * k * X + 0.14 * Z + rng.uniform(-0.29, 0.24) * Y
            s.rod(a, b, [0.079, 0.062], shirt)
            s.rod(b, b + 0.19 * Z + rng.uniform(0.03, 0.29) * Y, 0.05, skin)
        rows = []
        for j in range(i, 7 * 51, 18):
            r, x = divmod(j, 51)
            rows.append(
                [
                    0.55 * (x - 25) + 0.18 * (r % 2),
                    0.35 + 0.36 * r,
                    -9.4 - 0.86 * r,
                    rng.uniform(-0.35, 0.35),
                    rng.uniform(0.88, 1.17),
                    1,
                    1,
                    1,
                    0,
                    0,
                ]
            )
        yield s.done(rows)


def render(path, width=1080, ctx=None):
    film = Film(width, width * 16 // 9, 1.5, ctx=ctx, shadow=3072, steps=24)
    sky = np.broadcast_to(
        np.linspace([0.025, 0.18, 0.6], [0.33, 0.61, 1.12], 128)[:, None, :],
        (128, 256, 3),
    ).copy()
    rng = np.random.default_rng(28)
    sky = cv2.resize(sky, (2048, 1024))
    clouds = sum(
        cv2.resize(
            rng.normal(size=(j, 2 * j)), (2048, 1024), interpolation=cv2.INTER_CUBIC
        )
        * (24 / j) ** 0.64
        for j in (24, 48, 96, 192, 384)
    )
    sky += np.clip((clouds - 0.78) * 0.55, 0, 0.86)[:, :, None] * np.array(
        [1, 0.92, 0.8]
    )
    scene = Place(
        [athlete(), *stadium()],
        [Lamp("sun", (4, 6, 3), color=(3.2, 2.86, 2.58))],
        eye=(0.02, 1.14, 4.65),
        at=(-0.014, 1.36, 0),
        fov=39,
        sky=sky,
        blur=1.85,
        focus=4.65,
        fog=0.013,
        grade={"grain": 0.002, "edge": 0.16},
    )
    rgb = film.shot(scene)
    if not cv2.imwrite(path, rgb[:, :, ::-1]):
        raise IOError(path)


if __name__ == "__main__":
    render(sys.argv[1] if len(sys.argv) > 1 else "Vault.png")
