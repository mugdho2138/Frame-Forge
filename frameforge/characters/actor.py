from frameforge.characters.captain import uniform, hair
from frameforge.core.engine import *
import random

skin = "e89561"
skin2 = "ffae73"
ink = "29162a"
coat = "146e81"
trim = "32a6aa"
gold = "ffac30"


def boy(s, t, a):
    b = s.box
    root = T(
        -0.33 + a.get("shift", 0),
        0.48 + a.get("rise", 0) + 0.014 * sin(t * 2.9),
        a.get("lean", 0),
    )
    if a.get("look"):
        from frameforge.characters.profiles import costume

        costume(b, root, a["look"])
    elif a.get("captain"):
        uniform(b, root)
    else:
        b(root, (0, -0.53, 0), (0.89, 1.12, 0.56), coat)
        # hood, seams and drawstrings
        b(root, (0, 0.015, -0.18), (1, 0.36, 0.63), "10506b")
        b(root, (0, 0.07, 0.04), (0.88, 0.21, 0.63), trim)
        b(root, (0, 0.12, 0), (0.52, 0.39, 0.42), skin)
        for k in [-1, 1]:
            b(root, (k * 0.19, -0.16, 0.315), (0.036, 0.4, 0.035), "efdeae")
            b(root, (k * 0.19, -0.354, 0.315), (0.054, 0.105, 0.05), gold)
            b(
                root @ T(k * 0.232, 0.031, 0.34, 0, 0, k * 0.32),
                (0, 0, 0),
                (0.52, 0.158, 0.14),
                "157888",
            )
        b(root, (0, -0.28, 0.284), (0.035, 0.44, 0.015), "13374c")
    m = root @ T(0, 0.215, 0.025, a["pitch"], a["yaw"], a["roll"]) @ T(0, 0.576, 0)
    look = a.get("look")
    if look:
        m = m @ np.diag([look.width, look.depth, 1, 1])
    s.head = m
    if look and look.face_model == "iris":
        from frameforge.characters.profiles import hairdo
        from frameforge.characters.iris_face import sculpt, face

        sculpt(s, m, look)
        hairdo(b, m, look, t)
        face(b, m, a, look)
        return
    b(m, (0, 0, 0), (1.21, 1.14, 1.1), skin2)
    if a.get("look"):
        from frameforge.characters.profiles import hairdo

        hairdo(b, m, a["look"], t)
    elif a.get("captain"):
        hair(b, m, t)
    else:
        # sculpted crop with dark roots and warmer tips
        R = random.Random(45)
        b(m, (0, 0.55, -0.05), (1.34, 0.33, 1.28), "3b2030")
        b(m, (0, 0.06, -0.49), (1.29, 1.05, 0.37), "301c2e")
        for k in [-1, 1]:
            b(m, (k * 0.617, 0.27, 0.045), (0.13, 0.63, 0.99), "402130")
            b(m, (k * 0.61, -0.117, 0.008), (0.186, 0.25, 0.194), skin)
            b(m, (k * 0.685, -0.117, 0.008), (0.051, 0.136, 0.105), "b36148")
            b(m, (k * 0.595, 0.114, 0.47), (0.122, 0.35, 0.18), "462335")
        for i, h in enumerate(
            [0.30, 0.39, 0.43, 0.33, 0.25, 0.2, 0.15, 0.17, 0.23, 0.29]
        ):
            x = (i - 4.5) * 0.135
            b(
                m,
                (x, 0.67 - h / 2, 0.59),
                (0.137, h, 0.15 + R.random() * 0.09),
                R.choice(["552733", "472234", "612d32"]),
            )
            b(
                m,
                (x, 0.62 + R.random() * 0.055, 0.48),
                (0.14, 0.21, 0.35),
                R.choice(["713535", "5d2932", "4e2532"]),
            )
        for i in range(8):
            for j in range(4):
                x = (i - 3.5) * 0.164
                z = (j - 1.5) * 0.29
                b(
                    m,
                    (x, 0.697 + 0.07 * R.random(), z),
                    (0.165, 0.103, 0.30),
                    R.choice(["482536", "612936", "55293a"]),
                )
        for i in range(3):
            b(
                m @ T(-0.38 + i * 0.12, 0.78, 0.27, 0, 0, 0.39),
                (0, 0, 0),
                (0.145, 0.26 - 0.04 * i, 0.29),
                "5b2934",
            )
    # face
    for k in [-1, 1]:
        ex = k * (look.spacing if look else 0.282)
        op = a["eyes"] * (a.get("wink", 1) if k < 0 else 1)
        y = -0.087 + (look.eye_line if look else 0)
        H = max(0.012, 0.227 * op * (look.eye_size if look else 1))
        if op > 0.11:
            b(m, (ex, y, 0.561), (0.256, H, 0.035), "fff2d8")
            px = ex + np.clip(0.068 * a["gx"] - k * 0.022, -0.068, 0.068)
            py = y + H * 0.139 * a["gy"]
            b(m, (px, py, 0.584), (0.113, H * 0.718, 0.021), "21142a")
            b(m, (px, py - H * 0.239, 0.598), (0.092, H * 0.25, 0.012), "366379")
            b(
                m,
                (px - 0.023, py + H * 0.17, 0.607),
                (0.041, 0.19 * H, 0.013),
                "fff7d8",
                0.35,
            )
            b(m, (ex, y + H / 2, 0.586), (0.267, 0.024, 0.027), ink)
        else:
            b(m @ T(ex, y, 0.578, 0, 0, k * 0.08), (0, 0, 0), (0.237, 0.032, 0.03), ink)
        b(
            m
            @ T(
                ex,
                y + 0.087 + max(0.058, H / 2) + a["brow"] + k * a.get("asym", 0),
                0.589,
                0,
                0,
                k * a["angle"],
            ),
            (0, 0, 0),
            (0.276, 0.039, 0.046) if a.get("captain") else (0.293, 0.053, 0.064),
            "391c27",
        )
        if a.get("captain") or (look and look.style == "braid"):
            b(
                m @ T(ex + k * 0.138, y + H * 0.5 + 0.014, 0.588, 0, 0, k * 0.48),
                (0, 0, 0),
                (0.064, 0.021, 0.027),
                "2c162b",
            )
    # mouth curvature
    width = a["width"]
    gap = a["gap"]
    sm = a["smile"]
    for i in range(-4, 5):
        u = i / 4
        dy = sm * u * u
        h = 0.026 + gap * (1 - 0.63 * u * u)
        b(
            m,
            (u * width * 0.45, -0.369 + dy, 0.558),
            (width * 0.115, h, 0.022),
            "451827",
        )
        if gap > 0.047 and abs(i) < 3:
            b(
                m,
                (u * width * 0.45, -0.369 + dy - h * 0.26, 0.571),
                (width * 0.115, h * 0.28, 0.008),
                "bd554e",
            )
        if sm > 0.035 and gap > 0.055 and abs(i) < 4:
            b(
                m,
                (u * width * 0.45, -0.369 + dy + h * 0.25, 0.573),
                (width * 0.116, h * 0.35, 0.007),
                "fff1d6",
            )
