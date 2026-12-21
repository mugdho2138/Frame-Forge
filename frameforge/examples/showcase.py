"""Render the same characters and sets at two narrative distances."""

from frameforge.characters.profiles import CAST
from frameforge.characters.cast import blend, E
from frameforge.environment.worlds import world
from frameforge.characters.cast import person, Renderer, T, V, scale, sin, Image
from pathlib import Path

STORIES = [
    ("emi", "shrine", "amber", "leaves"),
    ("kit", "cabin", "frost", "snow"),
    ("nova", "alley", "electric", "rain"),
]


def shot(index, close, t=1.2, story=None, progress=None):
    name, location, light, weather = story or STORIES[index]
    s = world(location, light, weather, t)
    look = CAST[name]
    x = [-0.39, 0.49, -0.37][index]
    base = T(x, 0, 0) @ scale(look.height)
    s.spots.append((x, 0, 0.66))

    def prop(m, p, d, c, g=0):
        s.box(base @ m, p, d, c, g)

    beat = {2: 0, 0: 0.5, 1: 1}[close]
    if progress is not None:
        beat = E(progress, 0, 1)
    if index == 0:
        person(
            s,
            t,
            (x, 0, 0),
            look=look,
            mood=blend("Curious", "Proud", E(beat, 0, 0.5)),
            reach={1: V(1.055, 2.42, 0.56)},
            yaw=0.37,
            pitch=0.185 * beat,
            gx=0.92,
            gy=0.58 - 1.16 * beat,
            roll=-0.053,
        )
        m = T(
            1.095 + 0.39 * (1 - beat),
            2.72 + 0.65 * (1 - beat) + 0.033 * sin(t * 3),
            0.66,
            0.18,
            -0.32,
            0.24,
        )
        prop(m, (0, 0, 0), (0.044, 0.27, 0.044), "321328")
        for k in (-1, 1):
            wing = m @ T(0, 0, 0, 0, k * (0.58 + 0.41 * sin(t * 8)))
            for j, (y, w, h) in enumerate([(0.084, 0.26, 0.22), (-0.1, 0.18, 0.16)]):
                prop(wing, (k * w * 0.5, y, 0), (w, h, 0.046), "172442")
                prop(
                    wing,
                    (k * w * 0.47, y, 0.028),
                    (w * 0.77, h * 0.74, 0.024),
                    "22edff",
                    1.42,
                )
                prop(
                    wing,
                    (k * w * 0.78, y + 0.041, 0.047),
                    (0.047, 0.048, 0.018),
                    "edffff",
                    2,
                )
        s.lamp((0.9, 4.6, 1.84), "ffcb87", 2.4)
        s.lamp((0.84, 2.88, 0.99), "43faff", 0.14)
        s.lamp((-1.54, 4.6, -0.45), "ffae47", 10)
        s.cam = (
            (V(0.78, 3.51, 5.08), V(0.014, 2.77, 0.28), 35)
            if close
            else (V(0.77, 1.86, 6.53), V(0, 2.42, 0), 49)
        )
    elif index == 1:
        person(
            s,
            t,
            (x, 0, 0),
            look=look,
            mood=blend("Surprised", "Concerned", E(beat, 0, 0.5)),
            reach={-1: V(-0.97, 2.3, 0.77)},
            yaw=-0.29,
            pitch=0.17 + 0.15 * beat,
            gx=-0.79,
            gy=-0.91,
        )
        m = T(-0.97, 2.24, 0.77)
        for k in (-1, 1):
            prop(m, (k * 0.235, -0.23, 0), (0.044, 0.48, 0.05), "4b3440")
            for j in [-1, 1]:
                prop(m, (k * 0.23, -0.84, j * 0.23), (0.043, 0.72, 0.044), "432432")
        prop(m, (0, 0, 0), (0.49, 0.06, 0.052), "3a2934")
        for y, w, h, c, g in [
            (-0.42, 0.34, 0.14, "814327", 0),
            (-0.52, 0.62, 0.12, "43242b", 0),
            (-0.87, 0.419, 0.67, "ffab38", 4),
            (-1.22, 0.61, 0.15, "632636", 0),
        ]:
            prop(m, (0, y, 0), (w, h, w), c, g)
        s.lamp((x - 0.84, 1.32, 1.12), "ff8225", 2.75)
        s.lamp((1.45, 4, -0.9), "bceaff", 3)
        s.cam = (
            (V(-1.64, 2.19, 4.46), V(0.14, 2.26, 0.29), 39)
            if close
            else (V(-0.94, 1.21, 6.41), V(0, 2.37, 0), 48)
        )
    else:
        person(
            s,
            t,
            (x, 0, 0),
            look=look,
            mood=blend("Surprised", "Proud", E(beat, 0.5, 1)),
            reach={1: V(0.743, 1.45, 0.8), -1: V(-0.097, 1.45, 0.84)},
            yaw=0.21,
            pitch=0.22,
            gx=0.54,
            gy=-0.94,
        )
        m = T(0.335, 1.61, 0.87, 0, -0.19)
        prop(m, (0, -0.12, 0), (0.58, 0.63, 0.49), "db5720")
        prop(m, (0, -0.225, 0.247), (0.29, 0.34, 0.026), "ffc080")
        for k in (-1, 1):
            prop(m, (k * 0.164, -0.444, 0.035), (0.194, 0.193, 0.22), "eb6519")
            prop(m, (k * 0.164, -0.51, 0.118), (0.2, 0.112, 0.186), "ffe1b0")
        for j in range(9):
            prop(
                m,
                (0.21 + 0.053 * j, -0.38 - 0.23 * sin(j * 0.5), -0.148),
                (0.126, 0.133, 0.14),
                "ffdc9e" if j > 6 else ("a6351a" if j % 3 == 1 else "ec6121"),
            )
        m = m @ T(0, 0.17, 0, -0.08 - 0.2 * beat, -0.38 * beat, 0.09 * sin(t * 3))
        prop(m, (0, 0, 0), (0.77, 0.59, 0.61), "ff7924")
        for k in (-1, 1):
            prop(m, (k * 0.288, 0.327, 0), (0.19, 0.22, 0.29), "ff8123")
            prop(m, (k * 0.288, 0.343, 0.15), (0.091, 0.128, 0.03), "ea4455")
            prop(m, (k * 0.19, 0, 0.32), (0.103, 0.146, 0.04), "24162c")
            prop(m, (k * 0.19 - 0.021, 0.04, 0.345), (0.035, 0.04, 0.02), "ffffff", 1)
            prop(m, (k * 0.073, -0.12, 0.319), (0.155, 0.116, 0.06), "ffdb9c")
            prop(m, (k * 0.24, -0.302, 0.29), (0.163, 0.177, 0.19), "ffe5b7")
            for j in range(2):
                prop(
                    m,
                    (k * 0.34, -0.122 + 0.05 * j, 0.349),
                    (0.22, 0.014, 0.016),
                    "ffe6a2",
                )
        prop(m, (0, -0.076, 0.358), (0.096, 0.067, 0.044), "531028")
        for j in range(3):
            prop(m, ((j - 1) * 0.119, 0.221, 0.313), (0.066, 0.146, 0.03), "ae3822")
        s.lamp((1.25, 3.35, 0.32), "ff1471", 5)
        s.lamp((-1.84, 3.7, 0.64), "33eaff", 3.1)
        s.lamp((-0.7, 2.64, 2.56), "ffd0b5", 1.7)
        s.lamp((0.66, 3.95, -1.25), "fb18be", 9)
        s.cam = (
            (V(0.87, 2.86, 5.14), V(-0.19, 2.59, 0.42), 40)
            if close
            else (V(0.28, 2.25, 6.4), V(0, 2.52, 0), 48)
        )
    if close == 2:
        s.haze = (*s.haze[:3], s.haze[3] * 0.43)
        s.cam = [
            (V(-1.4, 1.35, 8.7), V(0, 3.64, -2), 52, 8.95),
            (V(3.5, 2.35, 10.9), V(-0.8, 3.45, -2), 43, 11.5),
            (V(-1.05, 1.32, 10.7), V(0, 4.44, -4), 48, 10.85),
        ][index]
    return s


def sheet(w):
    h = w * 5 // 4
    gap = w // 64
    r = Renderer(2 * w, 2 * h)
    out = Image.new("RGB", (3 * w + 2 * gap, 3 * h + 2 * gap), "#100f17")
    Path("rev").mkdir(exist_ok=True)
    for i in range(3):
        for j in range(3):
            scene = shot(i, (2, 0, 1)[j])
            im = (
                Image.frombytes("RGB", (w * 2, h * 2), r.frame(scene))
                .transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                .resize((w, h), Image.Resampling.LANCZOS)
            )
            out.paste(im, ((w + gap) * i, (h + gap) * j))
    out.save("rev/FrameForge-04.png")


if __name__ == "__main__":
    import sys

    sheet(int(sys.argv[1]) if len(sys.argv) > 1 else 960)
