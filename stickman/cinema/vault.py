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
        rows = (
            smooth_rows(rows, 3) if len(rows) > 3 and len(rows) < 15 else np.array(rows)
        )
        colors = hexc(color)
        if color in ("d51029", "112351") and len(rows) > 5:
            v = np.linspace(0, 1, len(rows))[:, None]
            u = ang[None, :]
            fold = np.sin(39 * v + 5 * np.sin(u) + 2 * np.sin(14 * v + u)) * np.exp(
                -(((v - 0.34) / 0.23) ** 2)
            )
            rows += (
                fold[:, :, None]
                * 0.0028
                * (np.cos(u)[:, :, None] * x + np.sin(u)[:, :, None] * z)
            )
            colors = (1 + 0.08 * fold[:, :, None]) * colors
            if color == "d51029":
                colors[:, (abs(np.cos(ang) + 0.38) < 0.093)] = hexc("ffd284")
        self.grid(rows, (0, 0), colors, PLAIN, wrap=True, tr=0.31)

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


def smooth_rows(points, steps=5):
    """Cubic subdivision of cross-sections with preserved endpoints."""
    p = np.array(points)
    q = np.concatenate(([2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]))
    a, b, c, d = q[:-3], q[1:-2], q[2:-1], q[3:]
    rows = [
        b
        + 0.5
        * t
        * ((c - a) + t * ((2 * a - 5 * b + 4 * c - d) + t * (3 * b - 3 * c + d - a)))
        for t in np.arange(steps) / steps
    ]
    return np.concatenate((np.stack(rows, 1).reshape((-1,) + p.shape[1:]), p[-1:]))


def limb(s, a, b, c, profile, skin):
    """One continuous mesh across the flexed joint. Station 1 is the hinge."""
    rows = []
    angle = np.linspace(0, 2 * np.pi, 48, endpoint=False)[:, None]
    for t, r, w, bias in profile:
        p = a + t * (b - a) if t <= 1 else b + (t - 1) * (c - b)
        # Round the centre line through the hinge without moving either endpoint.
        radius = 0.185
        if abs(t - 1) < radius:
            u = (t - 1 + radius) / (2 * radius)
            p = b + radius * ((1 - u) ** 2 * (a - b) + u * u * (c - b))
        blend = np.clip((t - 0.68) / 0.64, 0, 1)
        axis = unit(unit(b - a) * (1 - blend) + unit(c - b) * blend)
        side = unit(np.cross(axis, Z))
        out = np.cross(side, axis)
        relief = (
            1 + 0.026 * np.cos(angle * 3 + 1.4 * t) + 0.017 * np.sin(angle * 5 - 4 * t)
        )
        rows.append(
            p
            + (bias + r * relief * np.cos(angle)) * side
            + w * relief * np.sin(angle) * out
        )
    s.grid(smooth_rows(rows), (0, 0), hexc(skin), PLAIN, wrap=True, tr=0.46)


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

    s.rod(top, top + 0.19 * Y + 0.01 * X, [0.085, 0.064], skin)
    # Tilt the entire face and its features towards the bar.
    up = unit(Y - 0.31 * X)
    f = unit(X + 0.31 * Y)
    h = top + 0.215 * Y + 0.046 * X
    lateral = Z * np.cos(0.61) - f * np.sin(0.61)
    f = np.cross(up, lateral)

    def pt(x, y, z):
        return h + f * x + up * y + lateral * z

    # Profile with recesses around the eyes, cheek planes and a nasal ridge.
    contours = [
        (-126, 48, 73, 22),
        (-119, 14, 92, 42),
        (-106, -16, 99, 53),
        (-92, -41, 94, 61),
        (-80, -63, 99, 66),
        (-65, -83, 100, 72),
        (-48, -96, 96, 77),
        (-28, -106, 95, 81),
        (-8, -112, 90, 82),
        (7, -113, 88, 82),
        (20, -112, 97, 82),
        (44, -109, 94, 83),
        (67, -102, 87, 81),
        (93, -87, 69, 67),
        (116, -53, 40, 42),
        (125, -20, 5, 15),
    ]
    rows = []
    colors = []
    for y, back, front, width in smooth_rows(contours, 4):
        t = np.linspace(-np.pi, np.pi, 112, endpoint=False)
        z = width * np.sin(t)
        x = (back + front) / 2 + (front - back) / 2 * np.cos(t)

        def spot(yy, zz, dy, dz):
            return np.exp(-(((y - yy) / dy) ** 2) - ((abs(z) - zz) / dz) ** 2) * (
                np.cos(t) > 0
            )

        x += (
            20 * spot(-34, 0, 16, 13)
            + 10 * spot(-14, 0, 26, 9)
            + 8 * spot(-39, 11, 7, 7)
            + 6 * spot(-25, 45, 20, 21)
            - 4 * spot(2, 33, 10, 15)
            + 5 * spot(-68, 0, 5, 25)
            + 4 * spot(-77, 0, 5, 21)
        )
        rows.append(
            h + (0.001 * x[:, None]) * f + 0.001 * y * up + 0.001 * z[:, None] * lateral
        )
        colors.append(
            hexc(skin)
            * (
                1
                - 0.42 * spot(2, 33, 11, 20)
                - 0.26 * spot(-73, 0, 7, 26)
                - 0.26 * spot(-100, 28, 22, 46)
            )[:, None]
        )
    s.grid(rows, (0, 0), np.array(colors), PLAIN, wrap=True, tr=0.43)
    for k in [-1, 1]:
        s.oval(pt(-0.017, -0.026, k * 0.081), (0.018, 0.031, 0.011), skin, up, lateral)
        s.oval(
            pt(-0.018, -0.025, k * 0.09), (0.011, 0.02, 0.004), "a4543e", up, lateral
        )
        s.oval(
            pt(0.078, 0.001, k * 0.032), (0.009, 0.006, 0.014), "e6ded1", up, lateral
        )
        s.oval(
            pt(0.087, 0.002, k * 0.031), (0.0045, 0.0058, 0.0055), "382319", up, lateral
        )
        s.tube(
            [
                pt(0.093, 0.013, k * 0.016),
                pt(0.091, 0.018, k * 0.032),
                pt(0.078, 0.018, k * 0.05),
                pt(0.068, 0.014, k * 0.057),
            ],
            [0.002, 0.005, 0.004, 0.001],
            hexc(hair),
            PLAIN,
            10,
        )
        s.oval(
            pt(0.108, -0.043, k * 0.01), (0.003, 0.002, 0.004), "693a2c", up, lateral
        )
        s.tube(
            [
                pt(0.104, -0.072, 0),
                pt(0.1, -0.073, k * 0.014),
                pt(0.092, -0.073, k * 0.026),
            ],
            [0.0025, 0.002, 0.0005],
            hexc("542722"),
            PLAIN,
            10,
        )
    s.oval(pt(-0.024, 0.089, 0), (0.11, 0.059, 0.089), hair, up, lateral)
    s.oval(pt(-0.064, 0.033, 0), (0.062, 0.099, 0.079), hair, up, lateral)
    for i in range(260):
        t = rng.uniform(-1.1, 0.75)
        y = 0.017 + 0.052 * (t + 0.27) ** 2 + rng.uniform(-0.008, 0.008)
        p = pt(-0.01 + 0.101 * np.sin(t), y, 0.083 * np.cos(t))
        s.tube(
            [p, p + 0.023 * up + 0.004 * lateral, p + 0.056 * up - 0.008 * f],
            [0.001, 0.005, 0.009],
            hexc(hair),
            PLAIN,
            6,
        )
    for j in range(560):
        a = rng.uniform(-1.24, 1.5)
        b = rng.uniform(-1.48, 1.48)
        p = pt(
            -0.024 + 0.114 * np.sin(a) * np.cos(b),
            0.081 + 0.065 * np.cos(a) * np.cos(b),
            0.091 * np.sin(b),
        )
        s.tube(
            [
                p,
                p + 0.014 * up + 0.006 * f,
                p + 0.024 * up - 0.02 * f,
                p + 0.012 * up - 0.024 * f,
            ],
            [0.006, 0.008, 0.006, 0.0004],
            hexc(rng.choice([hair, "41261b", "211719", "533325"])),
            PLAIN,
            6,
        )

    # Bezier shaft shared by both grips.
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
        shoulder = top + 0.167 * k * Z
        wrist = g - 0.065 * Y + 0.028 * k * Z
        elbow = hinge(shoulder, wrist, -X + 0.5 * Y if k == 1 else X - Y, 0.333, 0.284)
        limb(
            s,
            shoulder,
            elbow,
            wrist,
            [
                (-0.27, 0.009, 0.009, 0),
                (-0.21, 0.057, 0.052, 0),
                (-0.08, 0.08, 0.078, 0),
                (0.1, 0.079, 0.076, 0),
                (0.28, 0.076, 0.072, -0.002),
                (0.42, 0.071, 0.068, -0.003),
                (0.59, 0.068, 0.064, -0.008),
                (0.81, 0.05, 0.049, -0.006),
                (0.97, 0.046, 0.045, 0),
                (1.04, 0.045, 0.043, 0),
                (1.22, 0.052, 0.049, -0.003),
                (1.4, 0.048, 0.043, -0.004),
                (1.74, 0.032, 0.035, 0),
                (1.98, 0.028, 0.03, 0),
                (2.08, 0.025, 0.025, 0),
            ],
            skin,
        )
        axis = unit(wrist - elbow)
        s.rod(wrist - 0.024 * axis, wrist + 0.016 * axis, [0.036, 0.034], white)
        for j in range(3):
            p = wrist + axis * (0.011 * j - 0.018)
            s.rod(p, p + 0.002 * axis, 0.036, "c4c6c3")
        s.oval(g - 0.023 * Y + 0.023 * k * Z, (0.048, 0.049, 0.032), skin)
        for j in range(4):
            p = g + (j - 1.5) * 0.021 * tangent
            s.tube(
                [
                    p + 0.03 * k * Z - 0.034 * Y,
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
        thumb = g + 0.021 * tangent - 0.019 * Y - 0.029 * k * Z
        s.tube(
            [
                g - 0.026 * tangent - 0.044 * Y + 0.012 * k * Z,
                g - 0.009 * tangent - 0.037 * Y - 0.018 * k * Z,
                thumb,
                thumb + 0.007 * Y + 0.004 * tangent,
            ],
            [0.021, 0.019, 0.013, 0.008],
            hexc(skin),
            PLAIN,
            16,
            cap=True,
        )
        s.oval(thumb + 0.007 * Y + 0.004 * tangent, (0.009, 0.009, 0.009), skin)
        a = hip + k * 0.092 * Z
        knee = V(0.276, 1.444, 0.115) if k == 1 else V(-0.429, 0.981, -0.09)
        foot = V(0.135, 1.028, 0.133) if k == 1 else V(-0.743, 0.681, -0.1)
        limb(
            s,
            a,
            knee,
            foot,
            [
                (0.35, 0.115, 0.091, 0),
                (0.56, 0.108, 0.084, 0),
                (0.72, 0.096, 0.075, -0.004),
                (0.82, 0.08, 0.069, -0.003),
                (0.94, 0.074, 0.065, -0.004),
                (1, 0.071, 0.062, -0.004),
                (1.08, 0.066, 0.057, -0.004),
                (1.19, 0.058, 0.055, 0.006),
                (1.29, 0.063, 0.059, 0.016),
                (1.43, 0.061, 0.053, 0.017),
                (1.62, 0.045, 0.042, 0.009),
                (1.86, 0.031, 0.032, 0),
                (2, 0.031, 0.033, 0),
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

        for t in (0.159, 0.186):
            s.rod(
                foot + t * (knee - foot),
                foot + (t + 0.012) * (knee - foot),
                0.0405,
                navy,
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
        for j in range(5):
            p = foot + (0.025 + j * 0.021) * d - (0.015 + j * 0.007) * q
            s.rod(p - 0.037 * Z, p + 0.037 * Z, 0.004, "c5c9ce")
        for j in range(4):
            p = foot + (0.088 + j * 0.03) * d - 0.1 * q
            s.rod(p, p - 0.017 * q, [0.006, 0.001], "333640")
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
    # Perimeter boards, infield lines and a cantilevered grandstand.
    box((0, 0.38, -7.92), (38, 0.76, 0.12), "183257")
    for x in range(-11, 12):
        for i in range(4):
            a = V(x + 0.115 * i, 0.23, -7.848)
            s.rod(a, a + 0.14 * X + 0.29 * Y, 0.031, "f5ba36" if x % 2 else "faf5e7")
    for z in (-1.55, -5.3):
        box((0, -0.007, z), (40, 0.005, 0.047), "ecead5")
    for i in range(12):
        box(
            (0, -0.011, -1 - i * 0.65),
            (45, 0.004, 0.64),
            "529235" if i % 2 else "5b9b3c",
        )
    box((0, 3.63, -13.1), (43, 0.11, 3.6), "434963")
    box((0, 3.72, -11.3), (43, 0.16, 0.14), "ebeced")
    box((0, 3.54, -11.3), (43, 0.08, 0.14), "16223d")
    for x in range(-14, 15):
        s.rod(V(x, 2.15, -14.6), V(x, 3.57, -11.34), 0.046, "b6b7bc")
        s.rod(V(x, 1.2, -14.6), V(x, 3.62, -14.6), 0.057, "787f8a")
        for i in range(4):
            s.rod(
                V(x + i * 0.25, 3.5, -11.3),
                V(x + i * 0.25, 3.54, -11.3),
                0.046,
                "f7eac7",
            )
    for i in range(7):
        z = -9 - i * 0.86
        box((0, 0.18 * i, z), (42, 0.36 * i + 0.38, 1), "344661")
    for h in [0.28, 0.94, 3.05, 3.26]:
        box((0, h, -8.8 if h < 2 else -14), (45, 0.065, 0.08), "e7edef")
    for x in range(-16, 17):
        s.rod(V(x, 0, -8.8), V(x, 1, -8.8), 0.032, "748797")
    for j in range(-6, 7):
        if j == -1:
            continue
        a = V(j * 3.25 + 1.56, 5.48, -14)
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
        if i % 4 == 0:
            s.rod(0.82 * Y, 0.898 * Y, 0.123, shirt)
            s.box(0.817 * Y + 0.11 * Z, (0.177, 0.013, 0.165), hexc(shirt), PLAIN)
        if i % 5 == 0:
            s.oval(0.711 * Y - 0.085 * Z, (0.145, 0.2, 0.096), "482b1a")
        s.oval(0.697 * Y + 0.103 * Z, (0.036, 0.018, 0.01), "5a2927")
        for k in [-1, 1]:
            s.oval(0.77 * Y + 0.101 * Z + k * 0.042 * X, (0.019, 0.01, 0.009), "312220")
            a = 0.49 * Y + 0.184 * k * X
            b = a + 0.09 * k * X + 0.14 * Z + rng.uniform(-0.29, 0.24) * Y
            s.rod(a, b, [0.079, 0.062], shirt)
            hand = b + 0.19 * Z + rng.uniform(0.04, 0.31) * Y
            s.rod(b, hand, [0.058, 0.038], skin)
            s.oval(hand, (0.043, 0.064, 0.038), skin)
        rows = []
        for j in range(i, 7 * 51, 18):
            r, x = divmod(j, 51)
            rows.append(
                [
                    0.55 * (x - 25) + 0.18 * (r % 2) + rng.uniform(-0.05, 0.05),
                    0.35 + 0.36 * r + rng.uniform(-0.086, 0.086),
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
        [Lamp("sun", (5, 5, 2), color=(4.1, 3.64, 3.17))],
        eye=(0.18, 1.08, 4.65),
        at=(-0.014, 1.36, 0),
        fov=39,
        sky=sky,
        ambient=0.74,
        blur=1.17,
        focus=4.65,
        fog=0.012,
        grade={"grain": 0.002, "edge": 0.16},
    )
    rgb = film.shot(scene)
    if not cv2.imwrite(path, rgb[:, :, ::-1]):
        raise IOError(path)


if __name__ == "__main__":
    render(sys.argv[1] if len(sys.argv) > 1 else "Vault.png")
