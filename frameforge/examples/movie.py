from frameforge.environment.places import *
from frameforge.environment.harbor import *
from frameforge.environment.workshop import room
from frameforge.editor.soundtrack_input import dialogue, timings
import json

R, sound = dialogue()
words = timings()


def talk(t, id):
    if not any(a - 0.035 < t < b + 0.032 and c == id for a, b, w, c in words):
        return 0
    i = int((t + 0.033) * R)
    return min(1, (np.std(sound[i - 636 : i + 636]) / 4140) ** 0.74 + 0.017)


def cam(s, p, q, fov=52, focus=None):
    s.cam = (V(*p), V(*q), fov) if focus == None else (V(*p), V(*q), fov, focus)


def place(s, t, p, *args, **kwargs):
    s.spots.append((p[0], p[2], 0.58))
    return person(s, t, p, *args, **kwargs)


def close(s, t, mode, light=1):
    room(s, t)
    a = preset(mode)
    a.update(hand=V(0.073, 0.112, 0.881), yaw=0.41, pitch=0.518, gy=-0.798, gx=0.69)
    from frameforge.characters import actor

    # seated pose using full rig behind bench
    place(
        s,
        t,
        (-0.406, -1.725, 0),
        0.192,
        a,
        reach={-1: V(-0.719, 0.13, 0.765), 1: V(0.186, 0.122, 0.936)},
    )
    pip(s, t, (0.587, 0, 1.167), -0.34, "", light, -0.13)
    s.spots.extend([(0.58, 1.17, 0.41), (-0.956, 0.851, 0.17)])


def cabin(s, t, turn=0):
    s.data.extend(town())
    wheel(s, t, turn)
    for k in [-1, 1]:
        B(s, k * 1.34, 2.986, -1.153, 0.04, 2.461, 0.083, "bc733d")
        B(s, k * 1.677, 1.98, 1.662, 0.619, 0.642, 0.268, "172039")
        B(s, k * 1.677, 1.98, 1.801, 0.543, 0.524, 0.026, "0d656b", 0.477)
        for i in range(9):
            B(
                s,
                k * 1.677 - 0.24 + i * 0.056,
                1.974 + 0.135 * sin(i + 0.75 * t),
                1.826,
                0.058,
                0.019,
                0.018,
                "7bfeda",
                1.32,
            )
    B(s, 0, 4.413, -1.01, 5, 0.085, 0.21, "f7ae52", 1.48)
    targets = {}
    for k in [-1, 1]:
        g = k * pi / 2 - turn
        targets[k] = V(0.606 * sin(g), 1.725 + 0.558 * cos(g), 0.808)
    place(
        s,
        t,
        (0, 0, 0.075),
        0,
        (
            blend("Amused", "Proud", 0.21)
            if t < 30
            else blend("Afraid", "Determined", E(t, 48.81, 49.41))
        ),
        "mom",
        speech=talk(t, "M"),
        reach=targets,
        pitch=0.075 + 0.063 * turn + 0.061 * sin(3 * t),
        yaw=-0.129 + 0.114 * sin(t * 3) - 0.216 * turn,
        gx=-0.178 - 0.73 * E(t, 48.64, 48.98),
        gy=0.21,
        roll=0.024 - 0.132 * turn,
    )
    s.lamp((-0.97, 3.43, 1.65), "ffbf81", 0.282)
    s.lamp((1.6, 2.52, 1.72), "53dfff", 0.49)


def movie(t):
    s = space(t, E(t, 51.6, 51.8))
    if t < 3.85:
        close(s, t, "Concerned", 0)
        if t < 2.01:
            cam(s, (0.028, 0.659, 3.356 - 0.177 * t), (0.531, 0.436, 1.21), 48)
        else:
            cam(s, (1.095, 1.63, 3.896 - 0.246 * (t - 2)), (-0.107, 1.23, 0.24), 53)
    elif t < 7:
        u = t - 3.85
        s.data.extend(town())
        ferry(s, -1 + u * 0.63, -1.648, -3.2, -0.38, t)
        for x, z in [(5.84, -0.47), (4.577, 1.066), (-5.53, -0.44)]:
            rock(s, x, z, 2.5)
        storm(s, t)
        cam(s, (8.45 - u * 0.84, 3.04 - u * 0.678, 11.97), (0, 0.081, -3.32), 54)
    elif t < 10.83:
        u = t - 7
        f = flash(t, 8.93)
        s.data.extend(town())
        ferry(s, -0.71 + u * 0.35, -1.642, -3, -0.44, t, f)

        cam(
            s,
            (3.99 + 0.79 * u, -0.07 + 0.338 * u, 10.762 - u * 0.81),
            (0.07, 0.504, -3),
            55,
        )
    elif t < 12.89:
        cabin(s, t)
        cam(
            s,
            (-1.12 + 0.32 * (t - 11), 2.876, 5.026 - 0.195 * (t - 11)),
            (0.015, 2.84, 0.076),
            48,
        )
    elif t < 16.86:
        u = t - 12.89
        dock(s)
        f = flash(t, 13.6)
        place(
            s,
            t,
            (-0.574, 0, -0.27),
            0.33,
            blend("Proud", "Surprised", E(t, 15.41, 16.28)),
            pitch=0.64 - 0.93 * E(t, 15.3, 16.25),
            gx=0.79,
            gy=-0.7 + 1.22 * E(t, 15.35, 16.22),
        )
        pip(s, t, (0.58, 0, 0.384), -0.39, "", 1 - f * 0.878, -0.429, 0.09)
        s.spots.append((0.58, 0.384, 0.43))
        s.lamp((0.572, 0.64, 0.92), "ffa82c", 0.066 + 0.217 * f)
        if t < 15.36:
            cam(s, (-0.038, 1.054, 3.246 + 0.136 * u), (0.521, 0.455, 0.416), 49)
        else:
            cam(s, (-0.043, 2.69, 3.768), (-0.44, 2.905, -0.295), 49)
    elif t < 19.46:
        u = t - 16.86
        f = pulse(u, 0.384, 0.433, 0.521, 0.598) + pulse(u, 0.62, 0.69, 0.73, 0.83)
        tower(s, t, float(u < 0.495))
        storm(s, t)
        s.exp = 1 + f * 3
        if f > 0.08:
            for j in range(10):
                s.bar(
                    V(-0.39 * j + 0.283 * sin(j * 3), 9.23 + j * 0.7, -3.94),
                    V(
                        -0.39 * (j + 1) + 0.283 * sin((j + 1) * 3),
                        9.93 + j * 0.7,
                        -3.94,
                    ),
                    0.129,
                    "cbefff",
                    g=7,
                )
        cam(
            s,
            (-3.55 + u * 1.24, 2.58 + u * 0.612, 13.372 - u * 0.64),
            (0, 4.21 + u * 0.34, -4),
            57,
        )
    elif t < 21.21:
        dock(s)
        storm(s, t)
        place(
            s,
            t,
            (0, 0, 0),
            -0.25,
            "Afraid",
            "guard",
            speech=talk(t, "G"),
            reach={-1: V(-1.31, 2.2, 0.576)},
            gx=-0.85,
            angle=0.175,
            roll=0.102,
        )
        cam(s, (-1.869, 2.71, 5.55 - (t - 19.55) * 0.33), (-0.31, 2.79, 0.03), 51)
        s.lamp((-1.63, 3.26, 1.08), "ffaa44", 0.79)
    elif t < 22.67:
        danger(s, t, 0)
    else:
        return rest(t, s)
    return s


def danger(s, t, save):
    u = t - (49.64 if save else 21.21)
    s.data.extend(town())
    theta = 0.036 + save * 1.394 * E(u, -0.41, 1.62)
    x = -4.09 + u * 0.794 if not save else -2.799 + 1.733 * sin(0.847 * u)
    z = -2.84 if not save else -2.84 - 1.993 * (1 - cos(0.91 * u))
    ferry(s, x, -1.6, z, theta, t)
    for xx, zz, h in [
        (2.69, -2.648, 2.97),
        (4.537, -3.776, 1.49),
        (1.59, -0.44, 2.26),
        (0.38, 0.78, 1.518),
        (3.637, -1.33, 1.81),
    ]:
        rock(s, xx, zz, h)
    if save:
        s.lamp((1.28, 2, 2), "ffb730", 11)
    storm(s, t)
    cam(
        s,
        (5.043 + save * 0.571 - u * 0.581, 12.392 + save * u, 11.213 - u * 0.739),
        (-1.409 + 0.471 * u, -0.26, -2.461 - save * u * 0.45),
        56,
    )


def run(s, t, x, z=0.32, jump=0, height=0):
    return place(
        s,
        t,
        (x, height, z),
        1.568,
        "Determined",
        speech=talk(t, "B"),
        run=x / 2.66 + 0.26,
        jump=jump,
        pitch=0.034,
        roll=-0.054,
        gx=0.611,
    )


def hop(s, t, x, z, y=0):
    u = t * 3.53
    h = abs(sin(pi * u))
    pip(s, t, (x, 0.182 * h + y, z), 1.184, "", 1, 0.117, 0.112 * sin(2 * pi * u))
    s.spots.append((x, z, 0.433))


def rest(t, s):
    if t < 26.98:
        s.data.extend(market())
        s.ocean = True
        x = -9 + (t - 22.67) * 4.81
        run(s, t, x, 0.21)
        hop(s, t, x + 2.47, 0.35)
        s.lamp((x - 1.28, 2.5, 1.502), "ffb763", 1.763)
        storm(s, t, x, 134)
        if t < 25.1:
            u = t - 22.67
            cam(
                s,
                (x + 4.94 - u * 0.94, 0.916 + u * 0.287, 7.739),
                (x + 1.37, 1.596, 0.286),
                55,
            )
        else:
            cam(
                s,
                (x + 4.16, 2.57, 1.737 + (t - 25.1) * 0.857),
                (x + 0.256, 2.695, 0.206),
                53,
            )
    elif t < 31.82:
        dock(s, True)
        storm(s, t)
        if t < 29.41:
            x = (t - 28.26) * 4.48
            u = sat((x + 1.81) / 3.62)
            hop(s, t, x, 0, 1.41 * 4 * u * (1 - u))
            run(s, t, x - 8.77)
            cam(
                s,
                (1.115, 1.27 + (t - 27) * 1.174, 7.852),
                (x * 0.817, 0.578, 0.068),
                53,
            )
        else:
            x = (t - 30.22) * 4.48
            u = sat((x + 1.61) / 3.22)
            h = 4 * u * (1 - u)
            run(s, t, x, 0.216, h, 1.27 * h)
            cam(
                s,
                (x + 2.21, 2.394 + 0.714 * h, 8.46),
                (x + 0.17, 1.77 + 0.65 * h, 0),
                59,
            )
    elif t < 33.33:
        u = t - 31.82
        tower(s, t, 0)
        storm(s, t)
        cam(
            s,
            (3.92 - u * 2.044, 0.16 + u * 4.74, 9.14 - u * 3.57),
            (0, 2.25 + u * 3.446, -4),
            58,
        )
    elif t < 47.19:
        lantern(s, t)
        machinery(s, t)
        u = E(t, 33.33, 35.09)
        f = E(t, 38.7, 39.16)
        x = -2.478 + u * 1.324
        lift = E(t, 37.39, 38.55)
        a = blend("Concerned", "Afraid", E(t, 38.727, 39.93))
        hold = pulse(t, 39.25, 40.34, 42.56, 43.661)
        # extend one hand toward Pip
        hand = {1: lerp(V(0.6, 1.2, 0.13), V(0.777, 2.017, 0.859), hold)}
        place(
            s,
            t,
            (x, 0, 0.416),
            0.7,
            a,
            walk=u * 1.324 / 1.51 if u < 1 else 0,
            reach=hand,
            pitch=0.583 - 0.18 * lift,
            gy=-0.84,
            gx=0.658,
            speech=talk(t, "B"),
        )
        botx = -0.221 + 0.861 * lift
        z = 1.656 - 1.296 * lift
        jump = sin(lift * pi) * 0.705
        y = 1.305 * lift + jump + (0.13 * abs(sin(11 * t)) if t < 37.39 else 0)
        turn = E(t, 42.985, 44.05)
        glow = E(t, 45.528, 46.979)
        pip(
            s,
            t,
            (botx, y, z),
            2.594 - 3.29 * turn,
            "heart" if 44.433 < t else "",
            1,
            -0.051 - 0.343 * turn,
            0.132 * turn,
        )
        s.spots.append((botx, z, 0.42))
        s.lamp((0.64, 2.286, 0.926), "ffb624", glow * 7.15 + 0.057)
        s.exp = 1 + glow * 0.94
        if glow > 0.02:
            for i in range(47):
                m = T(0.64, 1.816, 0.36, 0, i * 2.4 + t * 0.825)
                d = 0.044 * glow
                s.box(
                    m,
                    (0, (i * 0.149 + t * 1.376) % 1.77 - 0.568, 0.569 + 0.343 * sin(i)),
                    (d, d, d),
                    "ffda57",
                    4,
                )
        if t < 35.01:
            cam(s, (1.1 - u * 1.295, 2.638, 8.251), (-0.784, 1.978, 0.442), 56)
        elif t < 36.83:
            cam(
                s,
                (1.359 - (t - 35) * 0.54, 3.278, 3.942 - (t - 35) * 0.244),
                (0.631, 1.49, 0.369),
                54,
            )
        elif t < 39.71:
            cam(
                s,
                (2.286, 2.16, 7.489 - (t - 37) * 0.357),
                (0.104, 1.609 + 0.264 * lift, 0.863),
                56,
            )
        elif t < 43.04:
            cam(
                s,
                (1.135 + 0.263 * hold, 2.536, 6.212 - 0.536 * hold),
                (-0.483, 2.494, 0.692),
                53,
            )
        elif t < 45.71:
            cam(s, (-0.648, 2.426, 2.86 - 0.296 * turn), (0.615, 1.821, 0.443), 45)
        else:
            cam(s, (-0.804, 2.256, 3.164 + glow * 2.916), (0.266, 1.997, 0.32), 57)
    else:
        return final(t, s)
    return s


def final(t, s):
    if t > 51.7:
        B(s, 0, 9, -25, 86, 49, 1, "555555", -100)
    if t < 48.8:
        u = t - 47.19
        tower(s, t, 1)
        storm(s, t)
        cam(
            s,
            (1.239 + u * 3.41, 7.896 - u * 1.92, 10.82 + u * 4.048),
            (0, 4.68, -3.45),
            57,
        )
        s.beam = -1.78 + u * 2.21
        s.lamp((3.2 * sin(s.beam), 7, -4 + 3.2 * cos(s.beam)), "ffcc62", 6.0)
    elif t < 49.64:
        cabin(s, t, E(t, 48.81, 49.559))
        cam(s, (-1.18 + 0.415 * (t - 48.8), 2.697, 4.91), (-0.085, 2.568, 0.12), 54)
    elif t < 51.71:
        danger(s, t, 1)
    else:
        dock(s)
        ferry(s, -1.38, -1.525, -5.318, 0, t, 0.005, True)
        s.lamp((-1.6, 4.91, 2), "ffaf75", 1.91)
        s.lamp((1.31, 3.43, 2.14), "ffe6ba", 0.489)
        u = E(t, 51.8, 54.362)
        lift = E(t, 56.83, 59.35)
        see = E(t, 62.38, 63.79)
        momx = 0.689
        bx = -2.783 + 1.519 * u
        place(
            s,
            t,
            (bx, 0, 0.239),
            1.477 - u * 0.777,
            (
                "Concerned"
                if t < 62.03
                else (
                    blend("Concerned", "Surprised", see)
                    if t < 63.8
                    else blend("Surprised", "Proud", E(t, 63.81, 65.39))
                )
            ),
            pitch=0.18 + 0.285 * u,
            gy=-0.84,
            gx=0.57,
            walk=u * 1.519 / 1.51 if u < 1 else 0,
            speech=talk(t, "B"),
        )
        # both hands cup the casing
        h = 1.553 + lift * 0.196
        place(
            s,
            t,
            (momx, 0, 0),
            -0.19,
            (
                blend("Concerned", "Relieved", pulse(t, 60.05, 61.18, 62.0, 62.49))
                if t < 62.49
                else blend("Concerned", "Proud", E(t, 62.49, 64.89))
            ),
            role="mom",
            pitch=0.284 - 0.062 * lift + 0.051 * sin(t * 2.34),
            gy=-1,
            gx=-0.18 - 0.741 * pulse(t, 52, 52.349, 53.09, 53.693),
            roll=-0.093 + 0.083 * sin(t * 1.87),
            yaw=-0.012 - 0.32 * pulse(t, 52.117, 52.862, 53.087, 53.881),
            speech=talk(t, "M"),
            reach={k: V(k * 0.436, h - 0.045, 0.956) for k in [-1, 1]},
        )
        base = T(momx, 0, 0, 0, -0.19) @ scale(1.09) @ T(0, h - 0.129, 0.983)
        f = flash(t, 63.913) + 0.29 * pulse(t, 62.044, 62.12, 62.21, 62.29)
        pip(
            s,
            t,
            base,
            mode="heart" if f > 0.38 or t > 65.07 else "off",
            power=0.47 * E(t, 63.9, 65.65),
            tilt=-0.112,
        )
        s.lamp((0.526, 2.493, 1.535), "ff385b", f * 0.124)
        if t < 54.7:
            cam(
                s,
                (0.44 - u * 0.93, 1.665 + 0.66 * u, 10.194 - 1.794 * u),
                (-0.991 + u * 0.672, 1.98, 0.13),
                55,
            )
        elif t < 56.71:
            cam(s, (0.146, 2.581, 3.833 - 0.14 * (t - 54.7)), (0.471, 2.017, 1.061), 47)
        elif t < 59.73:
            cam(
                s,
                (-1.812 + lift * 1.395, 2.454 + lift * 0.49, 7.869 - 0.645 * lift),
                (-0.294, 2.518 + 0.219 * lift, 0.304),
                53,
            )
        elif t < 62.43:
            cam(
                s,
                (0.913 - 0.148 * (t - 59.73), 2.747, 5.012 - 0.198 * (t - 59.73)),
                (0.604, 3.061, 0.29),
                49,
            )
        elif t < 63.81:
            cam(s, (0.247, 2.886, 3.781), (-0.946, 2.935, 0.388), 48)
        else:
            cam(
                s,
                (-0.116, 2.631, 3.66 + 4.285 * E(t, 63.98, 65.94)),
                (
                    0.466 - 0.793 * E(t, 63.98, 65.94),
                    2.218 + 0.386 * E(t, 63.82, 65.86),
                    1,
                ),
                52,
            )
    return s
