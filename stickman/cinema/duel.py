"""Experimental 3D stage combat for cinema. Run python -m stickman.cinema.duel.
Seconds, metres, Y up. Pass the mesh from frame(t) to Place.meshes each frame.
"""

import numpy as np
from numpy.linalg import norm
from .nature import Soup, hexc
from .world import PLAIN, TIN, WOOD, Place, Lamp

X, Y, Z = np.eye(3)


def unit(v):
    if norm(v) < 1e-8:
        raise ValueError("degenerate direction")
    return v / norm(v)


def hinge(a, b, pole, l, r):
    """Exact joint centre, rejecting unreachable targets instead of stretching."""
    d = norm(b - a)
    if not abs(l - r) < d < l + r:
        raise ValueError(f"unreachable {d:.4f} for {l}, {r}")
    u = unit(b - a)
    x = (l * l - r * r + d * d) / (2 * d)
    return a + x * u + np.sqrt(l * l - x * x) * unit(pole - u * (u @ pole))


def ease(t, start, end):
    h = np.clip((t - start) / (end - start), 0, 1)
    return h * h * (3 - 2 * h)


def pose(t, side):
    """Opposed guards. A held bind followed by staggered release and recovery."""
    f = side * X
    lag = 0.065 if side < 0 else 0
    prep = ease(t, 0.08 + lag, 0.56 + lag)
    strike = ease(t, 0.62 + lag, 0.96)
    recoil = ease(t, 0.96, 1.08)
    settle = ease(t, 1.08, 1.31)
    reset = ease(t, 1.38 + lag, 2.12 + lag)
    drive = ease(t, 0.46 + lag, 0.91) - reset
    load = prep - strike
    pulse = recoil - settle
    root = (-0.96 + 0.115 * drive - 0.045 * load - 0.026 * pulse) * f + (
        0.89 - 0.066 * drive - 0.023 * load
    ) * Y
    chest = root + 0.49 * Y + (0.045 + 0.065 * drive - 0.048 * load) * f
    grip = (
        (-0.535 - 0.105 * load + 0.114 * (strike - reset) - 0.046 * pulse) * f
        + (1.22 + 0.49 * load - 0.106 * (strike - reset) + 0.05 * pulse) * Y
        + side * 0.005 * Z
    )
    angle = np.radians(17 - 39 * load + 29 * (strike - reset) - 6 * pulse)
    axis = np.sin(angle) * f + np.cos(angle) * Y
    limbs = []
    for i in (-1, 1):
        hip = root + 0.098 * i * side * Z
        ankle = (-0.96 + 0.31 * i) * f + 0.091 * Y + 0.178 * i * side * Z
        knee = hinge(hip, ankle, f + 0.21 * i * side * Z, 0.455, 0.438)
        shoulder = chest + 0.194 * i * side * Z + i * (0.028 + 0.053 * drive) * f
        hand = grip + 0.061 * i * axis
        elbow = hinge(shoulder, hand, 0.86 * i * side * Z - Y - 0.42 * f, 0.315, 0.332)
        limbs.append((hip, knee, ankle, shoulder, elbow, hand))
    return root, chest, grip, axis, limbs


def frame(t):
    s = Soup()

    def tube(a, b, r, c, m=TIN):
        s.tube([a, b], r, hexc(c), m, 16, cap=True)

    def shape(a, b, profile, c, m=TIN):
        s.tube(
            [a + (b - a) * k for k, r in profile],
            [r for k, r in profile],
            hexc(c),
            m,
            20,
            cap=True,
        )

    dark = "302733"
    gold = "e1ad50"
    for side in [1, -1]:
        f = side * X
        steel, cloth = ("a8b6c2", "ae2436") if side == 1 else ("647793", "174c75")
        root, chest, g, u, limbs = pose(t, side)
        shape(
            root - 0.14 * Y,
            chest + 0.055 * Y,
            [
                (0, 0.18),
                (0.31, 0.143),
                (0.45, 0.139),
                (0.8, 0.192),
                (0.93, 0.184),
                (1, 0.108),
            ],
            cloth,
            PLAIN,
        )
        tube(root + 0.042 * Y, root + 0.1 * Y, 0.157, dark, PLAIN)
        s.box(root + 0.07 * Y + 0.157 * f, (0.024, 0.053, 0.079), hexc(gold), TIN)
        tube(chest, chest + 0.17 * Y, 0.092, dark)
        head = chest + 0.196 * Y + 0.048 * f
        shape(
            head - 0.14 * Y,
            head + 0.16 * Y,
            [
                (0, 0.079),
                (0.28, 0.12),
                (0.6, 0.132),
                (0.79, 0.116),
                (0.93, 0.074),
                (1, 0.008),
            ],
            steel,
        )
        for dy, r, h, col in [
            (0.012, 0.135, 0.029, "161622"),
            (0.035, 0.14, 0.012, gold),
            (-0.045, 0.112, 0.076, steel),
        ]:
            a = head + dy * Y + 0.035 * f
            tube(a - h / 2 * Y, a + h / 2 * Y, r, col)
        for i, (hip, knee, ankle, shoulder, elbow, hand) in enumerate(limbs):
            tube(hip, knee, [0.098, 0.064], dark, PLAIN)
            tube(knee, ankle, [0.084, 0.047], steel)
            tube(
                knee - 0.062 * Y + 0.025 * f, knee + 0.063 * Y + 0.025 * f, 0.084, steel
            )
            tube(
                ankle - 0.031 * Y - 0.068 * f,
                ankle - 0.031 * Y + 0.19 * f,
                [0.06, 0.047],
                dark,
                PLAIN,
            )
            s.box(ankle - 0.079 * Y + 0.06 * f, (0.269, 0.024, 0.11), hexc(dark), PLAIN)
            tube(shoulder, elbow, [0.079, 0.055], cloth, PLAIN)
            shape(
                shoulder + 0.078 * Y,
                shoulder + 0.37 * (elbow - shoulder),
                [(0, 0.04), (0.23, 0.092), (0.67, 0.115), (1, 0.101)],
                steel,
            )
            tube(elbow, hand, [0.072, 0.044], steel)
            tube(elbow, elbow + 0.15 * (hand - elbow), 0.076, gold)
            tube(hand - 0.054 * u, hand + 0.054 * u, 0.061, dark, PLAIN)
            for j in range(4):
                a = hand + (j - 1.5) * 0.023 * u
                tube(a - 0.009 * u, a + 0.009 * u, 0.063, "6e5342", PLAIN)
        v = np.cross(Z, u)
        tube(g - 0.18 * u, g + 0.15 * u, 0.021, dark, PLAIN)
        tube(g - 0.2 * u, g - 0.156 * u, 0.042, gold)
        a = g + 0.15 * u
        tube(a - 0.16 * v, a + 0.16 * v, 0.016, gold)
        # Diamond section with 10 mm ridge depth. The two ridges meet at z=0.
        ring = np.array([0.029 * v, 0.005 * Z, -0.029 * v, -0.005 * Z])
        rows = np.array([a + ring, g + 0.96 * u + ring, g + 1.055 * u + ring * 0.012])
        for j in range(4):
            s.grid(
                rows[:, [j, (j + 1) % 4]],
                (0, 0),
                hexc("e4edf9" if j % 2 else "93a6bf"),
                PLAIN,
            )
    return s.done()


def stage():
    s = Soup()
    s.box((0, -0.065, 0), (80, 0.13, 80), hexc("a58c65"), PLAIN)
    for x in range(-10, 11):
        s.box((x, 0.58, -2.7), (0.112, 1.16, 0.112), hexc("b08154"), WOOD)
        for h in (0.37, 0.91):
            s.box((x, h, -2.64), (1.01, 0.105, 0.058), hexc("bd9762"), WOOD)
    return s.done()


def check():
    for t in np.arange(145) / 60:
        for side in (1, -1):
            _, _, g, u, limbs = pose(t, side)
            for i, (a, b, c, d, e, h) in enumerate(limbs):
                np.testing.assert_allclose(
                    [norm(b - a), norm(c - b), norm(e - d), norm(h - e)],
                    [0.455, 0.438, 0.315, 0.332],
                    atol=1e-8,
                )
                np.testing.assert_allclose(c, pose(0, side)[4][i][2])
                np.testing.assert_allclose(h, g + (2 * i - 1) * 0.061 * u)
            if 0.96 <= t <= 1.38:
                k = -g[0] / u[0]
                assert 0.15 < k < 0.96
                touch = g + k * u - side * 0.005 * Z
                if side == 1:
                    first = touch
                else:
                    np.testing.assert_allclose(first, touch, atol=1e-9)
    for t in (0, 0.55, 0.96, 1.08, 2.3):
        v, i, _ = frame(t)
        assert np.isfinite(v).all() and i.max() < len(v)


def gallery(t):
    """Distant, low detail extras react after contact, each with a separate delay."""
    s = Soup()
    rng = np.random.default_rng(47)
    for row in range(2):
        for j in range(-7, 8):
            p = np.array(
                [
                    j * 0.57 + row * 0.29,
                    1.18 + 0.43 * row + rng.uniform(-0.1, 0.1),
                    -3.35 - row * 0.85,
                ]
            )
            c = hexc(rng.choice(["813748", "bd8135", "35586a", "555237", "604134"]))
            skin = hexc(rng.choice(["ce9166", "a16b4b", "edbc91"]))
            start = 1.04 + rng.uniform(0.01, 0.32)
            lift = (
                ease(t, start, start + 0.28) - ease(t, start + 0.36, start + 0.92)
            ) * rng.random()
            p += Y * 0.075 * lift
            s.tube(
                [p - 0.88 * Y, p, p + 0.09 * Y],
                [0.208, 0.189, 0.092],
                c,
                PLAIN,
                8,
                cap=True,
            )
            s.tube(
                [p + 0.066 * Y, p + 0.22 * Y, p + 0.32 * Y],
                [0.07, 0.119, 0.085],
                skin,
                PLAIN,
                8,
                cap=True,
            )
            s.tube(
                [p + 0.25 * Y, p + 0.34 * Y, p + 0.38 * Y],
                [0.123, 0.109, 0.045],
                hexc("392628"),
                PLAIN,
                8,
                cap=True,
            )
            for side in (-1, 1):
                a = p + 0.15 * side * X
                angle = lift * 2.72 + 0.23
                b = (
                    a
                    + 0.31 * (np.sin(angle) * Z - np.cos(angle) * Y)
                    + 0.092 * side * X
                )
                h = b + 0.29 * (np.sin(angle + 0.9) * Z - np.cos(angle + 0.9) * Y)
                s.tube([a, b, h], [0.083, 0.068, 0.047], c, PLAIN, 7)
                s.tube([h, h + 0.075 * unit(h - b)], 0.053, skin, PLAIN, 7, cap=True)
    for j in (-4, -2, 2, 4):
        a = j * X + 3.31 * Y - 4.6 * Z
        s.tube([a - 3 * Y, a], 0.033, hexc("704831"), WOOD)
        u = np.linspace(0, 1, 16)[:, None]
        edge = a + u * 0.97 * X + 0.108 * u * np.sin(u * 8 - 5 * t + j) * Z
        s.grid(
            np.array([edge - 0.48 * Y, edge]),
            (0, 0),
            hexc("b83037" if j < 0 else "234685"),
            PLAIN,
        )
    return s.done()


def scene(t, base, sky):
    return Place(
        [base, frame(t), gallery(t)],
        [Lamp("sun", (3, 5, 3), color=(3, 2.7, 2.4))],
        eye=(0.51 - 0.38 * t, 1.06, 5.24 - 0.63 * ease(t, 0.72, 1.14)),
        at=(0, 1.35 - 0.22 * ease(t, 0.66, 1), 0),
        sky=sky,
        blur=0,
        fov=34,
    )


def preview(path):
    import cv2
    from .world import Film

    film = Film(720, 480, 1, shadow=1024, steps=12)
    base = stage()
    sky = np.broadcast_to(
        np.linspace([0.09, 0.29, 0.84], [0.78, 0.78, 0.7], 64)[:, None, :], (64, 128, 3)
    ).copy()
    out = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"mp4v"), 60, (720, 480))
    if not out.isOpened():
        raise RuntimeError("Cannot open preview output")
    try:
        for i in range(144):
            t = i / 60
            out.write(film.shot(scene(t, base, sky), t)[:, :, ::-1].copy())
    finally:
        out.release()


if __name__ == "__main__":
    import sys

    check()
    print("145 samples passed")
    if len(sys.argv) > 1:
        preview(sys.argv[1])
