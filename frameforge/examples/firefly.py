"""The Lightkeeper | ten second silent acting study with an original score."""

from frameforge.core.engine import T, V, sin, cos, pi, E, keys, Renderer, Image
from frameforge.characters.cast import blend, person, lerp
from frameforge.physics.motion import Walk
from frameforge.environment.grove import grove
from frameforge.characters.profiles import CAST
from random import Random
import subprocess, sys
from pathlib import Path


def siblings(t):
    for i, (name, x, z, offset, period) in enumerate(
        [("milo", -0.49, 0, -0.26, 0.45), ("iris", 0.922, -1.89, 0.024, 0.49)]
    ):
        l = CAST[name]
        gait = Walk(t - offset, 6, period, 0.8 if i == 0 else 0.705)
        yield i, l, gait, V(x, 0, z + l.height * gait.travel)


def scene(t):
    s = grove(t)
    lift = E(t, 3.68, 4.94)
    release = E(t, 6.38, 6.89)
    lower = E(t, 6.98, 8.19)
    palm = V(
        0.703 + 0.335 * lift - 0.38 * lower,
        1.32 + 1.13 * lift + 0.214 * release - 1.27 * lower,
        0.16 + 0.74 * lift - 0.72 * lower,
    )
    tip = V(-0.49, 0, 0) + 0.87 * (palm + V(-0.042, 0.23, 0.106))
    fly = keys(
        t,
        (0, V(3, 1, -4)),
        (1.67, V(1.98, 1.42, -1.7)),
        (2.81, V(1.02, 3.13, 0.43)),
        (3.76, V(0.99, 2.43, 0.405)),
        (4.33, V(0.81, 2.74, 0.38)),
        (5.29, tip),
        (6.62, tip),
        (7.55, V(-0.088, 3.91, 0.67)),
        (8.89, V(0.92, 4.84, -0.2)),
        (10, V(-0.4, 6.7, -1)),
    )
    fly += V(0.067 * sin(6 * t), 0.122 * sin(t * 8), 0.104 * cos(t * 3)) * (
        1 - E(t, 4.4, 5.29) + E(t, 6.66, 7.6)
    )
    for i, l, g, p in siblings(t):
        w = g.weight
        phase = g.phase * pi
        late = 0.31 * i
        notice = E(t, 1.98 + late, 2.32 + late)
        up = E(t, 6.65 + late, 7.69 + late)
        easein = E(t, 2.65, 3.48)
        happy = E(t, 5.2 + late, 5.82 + late)
        a = blend("Curious", "Surprised", notice)
        for mood, u in [
            ("Concerned", 0.36 * easein),
            ("Proud", happy),
            ("Surprised", up),
            ("Proud", E(t, 8.2 + late, 9.22 + late)),
        ]:
            b = blend(mood, mood, 0)
            a = {k: lerp(a[k], b[k], u) for k in a}
        sign = -1 if i else 1
        look = E(t, 1.85 + late, 2.09 + late)
        a.update(
            gx=sign * (0.08 + 0.78 * look - 0.59 * up) + 0.21 * sin(3 * t),
            gy=-0.22 + 0.91 * look - (1.5 if i else 1.29) * easein + 1.59 * up,
            yaw=sign
            * (
                0.042 * sin(phase - 0.41) * w
                + (0.50 if i else 0.49) * notice
                - (0.47 if i else 0.46) * up
            )
            + 0.14 * up * sin(3.14 * t),
            pitch=0.06
            + 0.028 * cos(2 * phase) * w
            + (0.15 if i else -0.21) * notice
            + (0.093 if i else 0.266) * easein
            - (0.68 if i else 0.53) * up,
            roll=0.027 * sin(t * 3)
            + sign * (-0.096 * easein + 0.14 * happy - 0.14 * up),
        )
        if l.face_model == "iris":
            from frameforge.characters.iris_face import react

            react(a, t)
        person(
            s,
            t,
            p,
            look=l,
            mood=a,
            gait=g,
            blinks=(0.58 + late, 2.65 + late, 5.33 + late, 8.41 + late),
            reach=None if i else {1: palm},
            reach_mix=E(t, 3.22, 4.32),
            dip=-0.072 * easein
            + 0.043 * happy
            + 0.036 * up
            - 0.069 * E(t, 6.05, 6.32)
            + 0.069 * release,
            bend=(0.103 if i else 0.062) * (easein - up),
            turn=sign * 0.13 * (notice - up),
        )
        s.spots.append((p[0], p[2], 0.604 * l.height))
        for k in [-1, 1]:
            z, h, _ = g.leg(k)
            s.spots.append(
                (p[0] + k * 0.236 * l.height, p[2] + z * l.height, 0.195 * (1 - 3 * h))
            )
    s.lamp((-1.66, 4.63, -1.47), "ffba65", 12)
    s.lamp((2.4, 4.16, -2.57), "98d8ec", 4.7)
    s.lamp((-0.6, 3.67, 2.68), "ffdaae", 2.13)
    power = 0.64 + 0.11 * sin(t * 9) + 0.58 * (E(t, 6.04, 6.6) - E(t, 6.6, 6.91))
    s.lamp(fly, "ffbb31", power * 0.4)
    s.spark = (*fly, power)
    m = T(*fly, 0.18, -0.54 + t * 0.36, 0.31 * sin(5 * t))
    s.box(m, (0, 0, 0), (0.134, 0.145, 0.15), "ffcf39", 8)
    s.box(m, (0, 0.075, 0.05), (0.108, 0.078, 0.112), "553029")
    for k in [-1, 1]:
        s.box(
            m @ T(0, 0.04, 0, 0, 0, k * (0.61 + 0.52 * sin(61 * t))),
            (k * 0.106, 0, 0),
            (0.167, 0.046, 0.086),
            "fff8ab",
            1.86,
        )
    r = Random(31)
    spread = E(t, 6.62, 9.72)
    for n in range(202):
        x = r.uniform(-5, 5)
        z = r.uniform(-8, 2.2)
        y = r.uniform(0.01, 5.8)
        if abs(x) < 1.45 and z > -1.94:
            continue
        u = E(spread, n / 278, n / 278 + 0.26)
        size = 0.014 + u * r.uniform(0.013, 0.067)
        intensity = 0.68 + u * (3.2 + 2 * sin(t * 4 + n))
        s.box(
            T(x + 0.25 * sin(t * 1.62 + n), y + u * 1.56 + 0.25 * sin(t * 2 + n), z),
            (0, 0, 0),
            (size, size, size),
            "ffdc55",
            intensity,
        )
    if t < 2.8:
        z = next(siblings(t))[3][2]
        s.cam = (
            V(1.57 - 0.52 * t, 1.12 + 0.28 * t, 7.76 + z - 0.4 * t),
            V(0.045, 2.12 + 0.114 * t, z - 0.34),
            53,
        )
    elif t < 4.49:
        u = E(t, 2.8, 5.7)
        s.cam = (
            V(3.85 + 0.34 * u, 3.05 - 0.42 * u, 2.76 - 0.28 * u),
            V(-0.07, 2.53, 0.435),
            44,
        )
    elif t < 6.76:
        u = E(t, 4.49, 6.83)
        s.cam = (
            V(0.49 + 0.11 * u, 2.49 + 0.183 * u, 4.15 - 0.21 * u),
            V(-0.039, 2.43 + 0.11 * u, 0.59),
            44,
            3.42 - 0.125 * u,
        )
    else:
        u = E(t, 6.76, 10.57)
        s.cam = (
            V(0.06 - 1.16 * u, 2.81 - 1.86 * u, 6.04 + 4.16 * u),
            V(0.168, 2.64 + 1.39 * u, -0.21),
            47 + u * 6,
        )
    return s


def render(w=1080, fps=48):
    h = w * 16 // 9
    r = Renderer(w, h)
    Path("rev").mkdir(exist_ok=True)
    if w == 216:
        for j, t in enumerate(
            [
                0,
                0.62,
                1.65,
                2.63,
                2.81,
                3.55,
                4.65,
                5.06,
                5.9,
                6.63,
                6.78,
                7.38,
                8.51,
                9.9,
            ]
        ):
            Image.frombytes("RGB", (w, h), r.frame(scene(t))).transpose(
                Image.Transpose.FLIP_TOP_BOTTOM
            ).save(f"rev/v{j:02}.png")
        return
    p = subprocess.Popen(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-s",
            f"{w}x{h}",
            "-pix_fmt",
            "rgb24",
            "-r",
            str(fps),
            "-i",
            "-",
            "-vf",
            "vflip",
            "-c:v",
            "libx264",
            "-threads",
            "3",
            "-preset",
            "veryfast",
            "-crf",
            "15",
            "-pix_fmt",
            "yuv420p",
            "rev/firefly.mp4",
        ],
        stdin=subprocess.PIPE,
    )
    for j in range(fps * 10):
        p.stdin.write(r.frame(scene(j / fps)))
        if j % 48 == 0:
            print(j, flush=True)
    p.stdin.close()
    if p.wait():
        raise RuntimeError("Encoding failed")


if __name__ == "__main__":
    render(*map(int, sys.argv[1:]))
