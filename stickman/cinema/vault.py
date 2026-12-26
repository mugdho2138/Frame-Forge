"""Procedural sports still. python -m stickman.cinema.vault [output.png]"""

import sys
import numpy as np
import cv2
from .nature import Soup, hexc
from .world import Place, Lamp, Film, PLAIN, SKIN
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
                * 0.0046
                * (np.cos(u)[:, :, None] * x + np.sin(u)[:, :, None] * z)
            )
            colors = (1 + 0.145 * fold[:, :, None]) * colors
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

        # Local muscle bellies on the two bone segments with tapered insertions.
        def belly(station, length, direction, spread):
            return np.exp(
                -(((t - station) / length) ** 2)
                + (np.cos(angle - direction) - 1) / spread
            )

        if profile[0][0] < 0:
            relief = (
                0.94
                + 0.17 * belly(0.12, 0.24, 1.6, 0.42)
                + 0.20 * belly(0.55, 0.22, 2.68, 0.32)
                + 0.13 * belly(0.48, 0.29, 0.53, 0.29)
                - 0.072 * belly(0.35, 0.13, 1.9, 0.22)
                + 0.14 * belly(1.26, 0.22, 2.1 - 0.6 * (t - 1), 0.27)
                + 0.096 * belly(1.34, 0.29, 0.47, 0.21)
                + 0.063 * belly(0.99, 0.09, 0, 0.18)
            )
        else:
            relief = (
                0.96
                + 0.135 * belly(0.69, 0.2, 1.43, 0.32)
                + 0.11 * belly(0.78, 0.13, 0.46, 0.23)
                + 0.105 * belly(1, 0.095, 1.68, 0.31)
                + 0.17 * belly(1.35, 0.22, 1.1, 0.27)
                + 0.09 * belly(1.27, 0.24, -0.5, 0.33)
                + 0.062 * belly(1.5, 0.36, 2.36, 0.1)
            )
        rows.append(
            p
            + (bias + r * relief * np.cos(angle)) * side
            + w * relief * np.sin(angle) * out
        )
        # Slightly warmer skin over the hinge.
    mesh = smooth_rows(rows)
    stations = smooth_rows(np.array([x[0] for x in profile])[:, None])
    tint = 1 - np.exp(-(((stations - 1) / 0.145) ** 2)) * np.array([0.03, 0.14, 0.16])
    s.grid(
        mesh,
        (0, 0),
        np.broadcast_to((tint * hexc(skin))[:, None, :], mesh.shape),
        SKIN,
        wrap=True,
    )


def athlete():
    s = Surface()
    skin = "bd704b"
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

    s.rod(top, top + 0.21 * Y + 0.038 * X, [0.086, 0.068], skin)
    # Tilt the entire face and its features towards the bar.
    up = unit(Y - 0.265 * X)
    f = unit(X + 0.265 * Y)
    h = top + 0.215 * Y + 0.047 * X
    lateral = Z * np.cos(0.73) - f * np.sin(0.73)
    f = np.cross(up, lateral)

    def pt(x, y, z):
        return h + f * x + up * y + lateral * z

    # Profile with recesses around the eyes, cheek planes and a nasal ridge.
    contours = [
        (-120, 48, 49, 1),
        (-117, 41, 69, 26),
        (-112, 12, 88, 41),
        (-103, -18, 94, 53),
        (-89, -41, 91, 62),
        (-78, -63, 94, 67),
        (-63, -83, 96, 73),
        (-46, -96, 97, 77),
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
    # Sample the same head surface for skin, eyebrows, lips and scalp.
    rings = smooth_rows(contours, 12)

    def surface(y, t, offset=0):
        back, front, width = [np.interp(y, rings[:, 0], r) for r in rings.T[1:]]
        z = width * np.sin(t)
        x = (back + front) / 2 + (front - back) / 2 * np.cos(t)

        def spot(c, l, a, b):
            return np.exp(-(((y - c) / a) ** 2) - ((abs(z) - l) / b) ** 2) * (
                np.cos(t) > 0
            )

        x += (
            21 * spot(-32, 0, 13, 11)
            + 12 * spot(-13, 0, 24, 9)
            + 9 * spot(-38, 11, 7, 7)
            + 7 * spot(-22, 44, 22, 22)
            - 4 * spot(2, 32, 10, 17)
            + 5 * spot(15, 33, 8, 24)
            + 5 * spot(-62, 7, 4, 16)
            + 6 * spot(-71, 0, 5, 21)
            - 3 * spot(-83, 0, 6, 21)
            + 3 * spot(-92, 0, 14, 26)
            - 3 * spot(-50, 39, 19, 14)
            - 2 * spot(-49, 23, 11, 5)
            + 2.5 * spot(-7, 31, 4, 16)
        )
        return pt(
            (x + offset * np.cos(t)) * 0.001,
            y * 0.001,
            (z + offset * np.sin(t)) * 0.001,
        )

    y, t = np.meshgrid(
        np.linspace(-120, 125, 170),
        np.linspace(-np.pi, np.pi, 224, endpoint=False),
        indexing="ij",
    )
    z = 82 * np.sin(t)

    def tint(c, l, a, b):
        return (
            np.exp(-(((y - c) / a) ** 2) - ((abs(z) - l) / b) ** 2)[..., None]
            * (np.cos(t) > 0)[..., None]
        )

    color = hexc(skin) * (
        1
        - tint(2, 33, 11, 21) * 0.43
        - tint(-72, 20, 35, 57) * [0.21, 0.16, 0.11]
        - tint(-25, 45, 16, 28) * [0.01, 0.15, 0.16]
        - tint(-43, 9, 4, 9) * 0.45
        - tint(-66, 0, 8, 23) * [0.08, 0.47, 0.42]
    )
    # Pigment around the mouth, beard shadow and temple fade.
    jaw = np.clip((-y - 60 + 24 * np.sin(t) ** 2) / 25, 0, 1) * (
        1 - tint(-66, 0, 12, 27)[..., 0]
    )
    color *= 1 - jaw[..., None] * rng.uniform(0.15, 0.38, y.shape)[..., None] * [
        1,
        0.74,
        0.45,
    ]
    color *= 1 - tint(-66, 0, 7, 22) * [0.19, 0.38, 0.36]
    fade = np.interp(
        abs(t),
        [0, 0.56, 0.92, 1.14, 1.34, 1.45, 1.76, 2.32, 3.15],
        [64, 62, 49, 43, -7, 8, 6, -44, -61],
    )
    color *= 1 - 0.8 * np.exp(-np.maximum(fade - y, 0)[..., None] / 10)
    s.grid(surface(y[..., None], t[..., None]), (0, 0), color, SKIN, wrap=True)
    for k in [-1, 1]:
        s.oval(pt(-0.008, -0.024, k * 0.086), (0.018, 0.032, 0.012), skin, up, lateral)
        s.oval(
            pt(-0.01, -0.023, k * 0.096), (0.011, 0.022, 0.004), "8b4436", up, lateral
        )
        s.oval(pt(-0.005, -0.026, k * 0.10), (0.006, 0.013, 0.003), skin, up, lateral)
        # Almond-shaped eye patch with iris and lid margins.
        u, v = np.meshgrid(np.linspace(-1, 1, 48), np.linspace(-1, 1, 18))
        ey = 1 + u + v * 5.3 * (1 - u * u)
        et = k * (0.405 + 0.184 * u)
        eye = surface(
            ey[..., None],
            et[..., None],
            (1.5 + 3 * (1 - u * u) * (1 - v * v))[..., None],
        )
        dist = np.hypot((u + 0.065) * 15, ey - 1.6)
        c = np.where((dist < 5.6)[..., None], hexc("372417"), hexc("b8a699"))
        c[dist < 3.7] = hexc("191311")
        c[(u + 0.19) ** 2 * 225 + (ey - 3) ** 2 < 1.6] = 1
        s.grid(eye, (0, 0), c, PLAIN, tr=0.32)
        for line, r, col in [(eye[-1], 0.00155, "492b22"), (eye[0], 0.001, "9e503a")]:
            s.tube(line, r, hexc(col), PLAIN, 7)
        q = np.linspace(0, 1, 22)
        for sign in (-1, 1):
            fold = surface(
                (1 + sign * (3 + 6 * np.sin(q * np.pi)) + 0.8 * q)[:, None],
                k * (0.22 + 0.37 * q[:, None]),
                0.5,
            )
            s.tube(
                fold,
                0.0003 + 0.0005 * np.sin(q * np.pi),
                hexc("89513e" if sign == 1 else "ab634b"),
                PLAIN,
                6,
            )
        brow = surface(
            (10 + 6 * np.sin(q * 2.8))[:, None], k * (0.17 + 0.62 * q[:, None]), 2
        )
        s.tube(
            brow, 0.0007 + 0.0036 * np.sin(np.pi * q) ** 0.6, hexc("201614"), PLAIN, 9
        )
        s.oval(
            surface(-40, k * 0.119, 1), (0.002, 0.0019, 0.0038), "52291f", up, lateral
        )
    q = np.linspace(-1, 1, 46)[:, None]
    s.tube(
        surface(-66 - 1.6 * q * q + 0.8 * np.cos(6 * q), q * 0.337, 1.2),
        0.0004 + 0.0016 * (1 - q[:, 0] ** 2),
        hexc("4e211b"),
        PLAIN,
        8,
    )

    # Scalp follows the forehead, temples and nape; comb paths run along the skull.
    def edge(t):
        return np.interp(
            abs(t),
            [0, 0.56, 0.92, 1.14, 1.34, 1.45, 1.76, 2.32, 3.15],
            [64, 62, 49, 43, -7, 8, 6, -44, -61],
        )

    t = np.linspace(-np.pi, np.pi, 160, endpoint=False)[None, :, None]
    r = np.linspace(0, 1, 48)[:, None, None]
    y = edge(t) + (125 - edge(t)) * r
    lift = np.clip((y - 35) / 80, 0, 1)
    scalp = surface(y, t, 1 + 6 * r + 5 * lift) + up * 0.013 * lift**2
    scalp += up * 0.003 * np.cos(6 * t) * lift
    s.grid(scalp, (0, 0), hexc("271a16"), PLAIN, wrap=True)
    for j in range(1500):
        az = rng.uniform(-3.14, 3.14)
        start = rng.uniform(0, 0.79) ** 1.7
        u = np.linspace(0, 1, 10)[:, None]
        a = az + np.sign(az) * u * (0.14 + 0.34 * np.cos(az * 0.5))
        r = start + (0.99 - start) * u * rng.uniform(0.54, 0.97)
        y = edge(az) + (125 - edge(az)) * r
        lift = np.clip((y - 35) / 80, 0, 1)
        puff = np.sin(u * np.pi) * rng.uniform(1, 6)
        path = surface(y, a, 1 + 6 * r + 5 * lift + puff) + up * (
            0.013 * lift**2 + 0.002 * puff * lift
        )
        s.tube(
            path,
            rng.uniform(0.00045, 0.00155) * (0.15 + np.sin(np.pi * u[:, 0]) ** 0.6),
            hexc(rng.choice(["241816", "38241b", "1b1212", "342219"])),
            PLAIN,
            5,
        )
    s.oval(pt(-0.016, 0.124, 0), (0.051, 0.016, 0.046), hair, up, lateral)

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
        shoulder = top + 0.18 * k * Z
        wrist = g - 0.065 * Y + 0.028 * k * Z
        elbow = hinge(shoulder, wrist, -X + 0.5 * Y if k == 1 else X - Y, 0.333, 0.284)
        limb(
            s,
            shoulder,
            elbow,
            wrist,
            [
                (-0.29, 0.001, 0.001, 0),
                (-0.264, 0.033, 0.031, 0),
                (-0.21, 0.057, 0.052, 0),
                (-0.08, 0.08, 0.078, 0),
                (0.1, 0.075, 0.072, 0),
                (0.28, 0.068, 0.065, -0.002),
                (0.42, 0.071, 0.068, -0.003),
                (0.59, 0.069, 0.066, -0.008),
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
        s.oval(g - 0.021 * Y + 0.023 * k * Z, (0.048, 0.049, 0.032), skin)
        for j in range(4):
            p = g + (j - 1.5) * 0.021 * tangent
            s.tube(
                [
                    p + 0.03 * k * Z - 0.034 * Y,
                    p + 0.031 * k * Z + 0.017 * Y,
                    p + 0.03 * Y,
                    p - 0.024 * k * Z + 0.014 * Y,
                    p - 0.024 * k * Z - 0.017 * Y,
                    p - 0.013 * k * Z - 0.027 * Y,
                ],
                [0.012, 0.012, 0.011, 0.01, 0.009, 0.007],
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
        s.rod(foot - 0.06 * d - 0.094 * q, foot + 0.189 * d - 0.094 * q, 0.013, navy)
        for j in range(5):
            p = foot + (0.025 + j * 0.021) * d - (0.015 + j * 0.007) * q
            s.rod(p - 0.037 * Z, p + 0.037 * Z, 0.004, "c5c9ce")
        for j in range(4):
            p = foot + (0.088 + j * 0.03) * d - 0.1 * q
            s.rod(p, p - 0.017 * q, [0.006, 0.001], "333640")
        for j in range(3):
            p = foot + 0.049 * Z + (0.028 * j + 0.021) * d - 0.069 * q
            s.rod(p, p + 0.034 * d + 0.052 * q, 0.008, red)
    vertices, indices, instances = s.done()
    # Hands, neck and ears share the same shader as the larger skin surfaces.
    skin_vertices = np.all(np.isclose(vertices[:, 8:11], hexc(skin)), axis=1)
    vertices[skin_vertices, 11] = SKIN
    return vertices, indices, instances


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
        a = V(j * 3.25 + 0.38, 5.48, -14)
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
        [Lamp("sun", (4, 5, 3), color=(3.7, 3.38, 3.05))],
        eye=(0.52, 1.15, 4.62),
        at=(-0.014, 1.36, 0),
        fov=39,
        sky=sky,
        ambient=0.71,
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
