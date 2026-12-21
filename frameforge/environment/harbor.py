from frameforge.characters.cast import *
from functools import lru_cache
import random


def tri(s, a, b, c, color, g=0):
    s.data.append([*a, 0, *b, 0, *c, 0, -1, 0, 0, *rgb(color), g])


def quad(s, a, b, c, d, color, g=0):
    tri(s, a, b, c, color, g)
    tri(s, a, c, d, color, g)


def B(s, x, y, z, w, h, d, c, g=0):
    return s.box(I, (x, y, z), (w, h, d), c, g)


def ring(s, x, y, z, r, h, c, top=None, n=24, g=0):
    a = [V(sin(i * 2 * pi / n), 0, cos(i * 2 * pi / n)) for i in range(n)]
    b = V(x, y, z)
    t = b + V(0, h, 0)
    r2 = r if top == None else top
    for i, u in enumerate(a):
        v = a[i - 1]
        quad(s, b + v * r, b + u * r, t + u * r2, t + v * r2, c, g)
        tri(s, t, t + v * r2, t + u * r2, c, g)
        tri(s, b, b + u * r, b + v * r, c, g)


def crag(s, x, y, z, w, h, d, seed, cap=False):
    rng = random.Random(seed)
    n = rng.randint(5, 9)
    phase = rng.random()
    col = rng.choice(["46516a", "3b465f", "5c6579", "4c5261", "545e70", "353e58"])
    base = V(x, y, z)
    peak = base + V(rng.uniform(-0.33, 0.33) * w, h, rng.uniform(-0.25, 0.25) * d)
    rays = [
        V(w * sin(phase + i * 2 * pi / n), 0, d * cos(phase + i * 2 * pi / n))
        * rng.uniform(0.76, 1.22)
        for i in range(n)
    ]
    last = [base + v for v in rays]
    for level, r in [(0.44, 1), (0.89, 0.68), (0.99, 0.36)]:
        row = [
            lerp(base, peak, level) + v * r + V(0, rng.uniform(-0.074, 0.026) * h, 0)
            for v in rays
        ]
        for j, c in enumerate(row):
            co = (
                col
                if level < 0.94
                else ("617444" if cap else rng.choice([col, "606977", "696d74"]))
            )
            quad(s, last[j - 1], last[j], c, row[j - 1], co)
            if r == 0.36:
                tri(s, peak, row[j - 1], c, co)
        last = row


def rock(s, x, z, h):
    s.ocean = True
    s.coast = getattr(s, "coast", []) + [(x, z, h * 0.44)]
    seed = round(x * 187 + z * 37)
    crag(s, x, -2.281, z, h * 0.514, h + 0.291, h * 0.46, seed)
    for j in range(4):
        a = seed + j * 2.41
        crag(
            s,
            x + 0.381 * h * sin(a),
            -2.145,
            z + 0.372 * h * cos(a),
            h * 0.22,
            h * (0.41 + 0.16 * cos(a)),
            h * 0.236,
            seed + j,
        )


@lru_cache(None)
def island():
    s = Stage()
    r = random.Random(3884)
    ring(s, 0, -2.61, -4, 4.01, 3.42, "384154", 2.54, 17)
    for i in range(46):
        a = i * 2.4
        u = r.uniform(1.794, 3.26)
        h = 4.03 - (u - 1.75) * 1.36 + r.uniform(-0.28, 0.467)
        crag(
            s,
            u * sin(a),
            -2.28,
            -4 + u * cos(a),
            r.uniform(0.63, 1.27),
            h,
            r.uniform(0.69, 1.43),
            i + 61,
            h > 3,
        )
    for i in range(39):
        a = i * 2.4
        crag(
            s,
            3.89 * sin(a),
            -2.24,
            -4 + 3.89 * cos(a),
            0.494,
            0.64 + r.random() * 0.92,
            0.6,
            1082 + i,
        )
    ring(s, 0, 0.79, -4, 2.01, 0.445, "66714c", 1.821)
    ring(s, 0, 1.217, -4, 1.443, 0.227, "404655", 1.385)
    for j in range(5):
        radius = 1.222 - j * 0.084
        ring(
            s,
            0,
            1.405 + j,
            -4,
            radius,
            1.001,
            "b0302d" if j % 2 else "e8d5b5",
            radius - 0.084,
            32,
        )
        ring(
            s,
            0,
            1.408 + j,
            -4,
            radius + 0.016,
            0.039,
            "72292f" if j % 2 else "bdb3a4",
            n=32,
        )
        if j:
            for k in range(4):
                m = T(0, 1.903 + j, -4, 0, k * pi / 2 - 0.119)
                s.box(m, (0, 0, radius - 0.031), (0.29, 0.531, 0.102), "5c5250")
                s.box(
                    m,
                    (0, 0, radius + 0.024),
                    (0.211, 0.403, 0.033),
                    "ffc066",
                    1.12 if j < 3 else 0.19,
                )
                for dy in [-0.236, 0, 0.236]:
                    s.box(
                        m,
                        (0, dy, radius + 0.047),
                        (0.326 if dy else 0.234, 0.039, 0.083),
                        "263246",
                    )
                s.box(m, (0, 0, radius + 0.05), (0.023, 0.398, 0.016), "4a4240")
    for y, rad, h, c in [
        (1.39, 1.31, 0.14, "45394a"),
        (6.28, 0.916, 0.13, "e0c6a6"),
        (6.39, 1.12, 0.093, "c2ab89"),
        (6.47, 1.336, 0.118, "28394a"),
        (6.57, 1.527, 0.125, "1b2739"),
        (6.699, 0.988, 0.164, "485261"),
        (6.854, 0.925, 0.156, "162539"),
        (8.06, 0.992, 0.134, "23304b"),
        (8.187, 1.087, 0.112, "192d43"),
        (8.773, 0.205, 0.152, "8d4627"),
        (8.928, 0.052, 0.435, "302840"),
    ]:
        ring(s, 0, y, -4, rad, h, c)
    ring(s, 0, 8.29, -4, 1.036, 0.529, "b32722", 0.195, 16)
    for j in range(24):
        m = T(0, 0, -4, 0, 2 * pi * j / 24)
        s.box(m, (0, 6.956, 1.409), (0.049, 0.556, 0.044), "27374a")
        for y in [6.946, 7.232]:
            s.box(m, (0, y, 1.397), (0.386, 0.044, 0.053), "324254")
        if j % 2 == 0:
            s.box(m, (0, 7.528, 0.818), (0.069, 1.123, 0.095), "203149")
            s.box(
                m @ T(0, 6.218, 0.991, 0.684),
                (0, 0, 0),
                (0.084, 0.725, 0.082),
                "333742",
            )
    for y in [7.224, 7.757]:
        ring(s, 0, y, -4, 0.772, 0.028, "243148")
    B(s, 0, 1.994, -2.819, 0.631, 1.131, 0.159, "262a36")
    B(s, 0, 1.977, -2.724, 0.488, 1.053, 0.066, "29535c")
    B(s, 0, 2.234, -2.68, 0.287, 0.29, 0.041, "ffbd65", 1.91)
    B(s, 0.156, 1.89, -2.67, 0.067, 0.062, 0.065, "ffb949")
    B(s, 0, 2.63, -2.681, 0.843, 0.094, 0.438, "4b3132")
    for j in range(10):
        B(s, 0, 1.377 - j * 0.101, -2.64 + j * 0.207, 0.823, 0.144, 0.253, "a9a197")
        for k in [-1, 1]:
            if j % 3 == 0:
                B(
                    s,
                    k * 0.417,
                    1.609 - j * 0.101,
                    -2.64 + j * 0.207,
                    0.058,
                    0.534,
                    0.058,
                    "483231",
                )
    for k in [-1, 1]:
        s.bar(V(k * 0.417, 1.854, -2.64), V(k * 0.417, 0.944, -0.777), 0.046, "55404b")
    for i in range(17):
        a = 0.268 + i * 0.082
        m = T(0, 0, -4, 0, a)
        s.box(m, (0, 0.341 - i * 0.079, 3.506), (0.344, 0.148, 0.831), "7c6451")
        if i % 3 == 0:
            s.box(m, (0, 0.316 - i * 0.079, 3.892), (0.067, 1.128, 0.067), "855745")
            s.box(m, (0, 0.864 - i * 0.079, 3.892), (0.093, 0.07, 0.093), "ffc197")
        s.box(m, (0, 0.849 - i * 0.079, 3.892), (0.338, 0.036, 0.047), "9e8264")
    B(s, 0.433, 0.388, -0.526, 1.566, 0.186, 0.891, "826c5c")
    for i in range(22):
        a = r.uniform(-1.68, 1.73)
        if abs(a) < 0.285:
            continue
        m = T(0, 0, -4, 0, a)
        for k in range(4):
            s.box(
                m,
                (k * 0.079, 1.231, 1.743),
                (0.083, r.uniform(0.14, 0.393), 0.11),
                r.choice(["526337", "8f943c", "677033"]),
            )
    return s.data


def tower(s, t, light):
    s.ocean = True
    s.data.extend(island())
    s.coast = [(0, -4, 4.013)]
    for j in range(9):
        ring(
            s,
            0,
            7.02 + 0.112 * j,
            -4,
            0.587 + 0.092 * sin(j * 0.399),
            0.105,
            "ffda87" if light else "32415b",
            n=16,
            g=light * 4.2,
        )
    if light:
        s.lamp((0, 7.41, -3.17), "ffbd57", 1.89)
    for x in [-5.2, -4.71, 4.4, 5.54, 7.6]:
        rock(s, x, -3.7 + cos(x) * 1.996, 1.26 + sin(x) ** 2)
    for j in range(18):
        crag(s, j * 3 - 26, -2.45, -22, 4.56, 3.41 + 2.83 * sin(j) ** 2, 2.18, 1123 + j)


@lru_cache(None)
def town():
    s = Stage()
    r = random.Random(93)
    pick = r.choice
    # Stone quay, promenade and sloping hill
    B(s, 0, -1.28, -19, 55, 2.67, 13, "424558")
    B(s, 0, 0.02, -18.8, 56, 0.229, 13, "967967")
    for i in range(-21, 22):
        x = i * 1.26
        B(
            s,
            x,
            -0.771,
            -12.462,
            1.249,
            1.66,
            0.315,
            pick(["464969", "575774", "5e595d"]),
        )
        B(s, x, 0.041, -12.435, 1.242, 0.218, 0.66, "b3a092")
        if i % 3 == 0:
            B(s, x, -1.029, -12.118, 0.309, 2.56, 0.38, "3c2c32")
            B(s, x, 0.248, -12.118, 0.342, 0.119, 0.404, "c19969")
            B(s, x, 0.994, -12.532, 0.061, 1.84, 0.077, "231d2e")
            B(s, x, 1.943, -12.532, 0.217, 0.339, 0.217, "ffad48", 4.45)
            B(s, x, 2.151, -12.532, 0.364, 0.081, 0.364, "1b2331")
    for j in range(16):
        x = j * 3.52 - 26.4
        crag(s, x, -2.66, -23, 5.1, r.uniform(5, 10), 4.42, j + 442)
        for k in range(4):
            a = x + k * 0.82
            h = r.uniform(1.3, 3.9)
            B(s, a, h * 0.5 + 2.75, -19.38, 0.222, h, 0.263, "302b36")
            for i in range(3):
                B(
                    s,
                    a,
                    h + 1.69 + i * 0.422,
                    -19.38,
                    1.28 - i * 0.32,
                    0.731,
                    1.31 - i * 0.3,
                    "183e46",
                )

    def house(x, z, w, floors, style, level):
        h = 1.486 * floors
        y = level
        wall = pick(
            [
                "b76748",
                "f0d3a3",
                "647e89",
                "9e5849",
                "be935f",
                "637279",
                "cd7867",
                "9eaaa2",
            ]
        )
        trim = pick(["273049", "423346", "18515b"])
        roof = pick(["6d3432", "26304a", "52313a", "883130"])
        B(s, x, (y + h - 1.55) * 0.5, z - 1.79, w, y + h + 1.55, 3.58, wall)
        B(s, x, y + 0.137, z, w + 0.04, 0.234, 0.136, "726264")
        if style in [0, 3]:
            for k in [-1, 1]:
                s.box(
                    T(x + k * w * 0.257, y + h + w * 0.18, z - 1.76, 0, 0, -k * 0.62),
                    (0, 0, 0),
                    (w * 0.667, 0.221, 3.988),
                    roof,
                )
            tri(
                s,
                V(x - w * 0.5, y + h, z),
                V(x + w * 0.5, y + h, z),
                V(x, y + h + w * 0.36, z),
                wall,
            )
            B(s, x, y + h + 0.261, z + 0.022, 0.291, 0.302, 0.067, trim)
        elif style == 1:
            for j in range(4):
                B(
                    s,
                    x,
                    y + h + 0.115 + j * 0.205,
                    z - 1.76,
                    w + 0.31 - j * 0.41,
                    0.25,
                    3.93 - j * 0.409,
                    roof,
                )
        else:
            for j in range(2):
                B(
                    s,
                    x,
                    y + h + 0.125 + j * 0.252,
                    z - 1.754,
                    w + 0.205 - j * 0.221,
                    0.209,
                    3.91 - j * 0.252,
                    trim,
                )
            B(s, x + 0.21, y + h + 0.774, z - 1.081, 0.691, 0.612, 0.714, "81786a")
        B(s, x - w * 0.265, y + h + 0.448, z - 1.16, 0.364, 1.339, 0.434, "763c3b")
        for f in range(floors):
            cy = y + 0.798 + f * 1.486
            cols = 2 if style == 0 else 3 if w < 3.7 else 4
            if f:
                B(s, x, cy - 0.729, z, w, 0.094, 0.267, trim)
            for j in range(cols):
                tx = x + (j - (cols - 1) / 2) * w / cols
                ww = w / cols * 0.626
                if f == 0 and j == 0:
                    B(s, tx, cy - 0.05, z, ww, 1.377, 0.215, trim)
                    B(
                        s,
                        tx,
                        cy + 0.13,
                        z + 0.127,
                        ww * 0.63,
                        0.487,
                        0.065,
                        "f4a54c",
                        0.52,
                    )
                    continue
                B(s, tx, cy, z, ww, 0.918, 0.207, trim)
                lit = r.random() > 0.41
                B(
                    s,
                    tx,
                    cy,
                    z + 0.115,
                    ww * 0.762,
                    0.712,
                    0.045,
                    pick(["ffe9a5", "ffb560", "f58137", "90d4ee"]) if lit else "172341",
                    r.uniform(0.42, 2.15) if lit else 0,
                )
                B(s, tx, cy + 0.122, z + 0.145, ww, 0.06, 0.074, trim)
                if style != 2:
                    B(s, tx, cy, z + 0.141, 0.05, 0.815, 0.066, trim)
                B(s, tx, cy - 0.443, z + 0.168, ww + 0.098, 0.087, 0.248, "f0cea4")
            if style == 3 and f:
                B(s, x, cy - 0.551, z + 0.332, w + 0.1, 0.104, 0.744, trim)
                B(s, x, cy - 0.043, z + 0.662, w, 0.064, 0.064, trim)
                for j in range(9):
                    B(
                        s,
                        x + w * (j / 8 - 0.5),
                        cy - 0.292,
                        z + 0.662,
                        0.038,
                        0.55,
                        0.042,
                        trim,
                    )
        if style in [1, 2]:
            for j in range(9):
                s.box(
                    T(x + w * (j - 4) / 9, y + 1.411, z + 0.38, 0.35),
                    (0, 0, 0),
                    (w / 9, 0.102, 0.844),
                    trim if j % 2 else "eebf84",
                )

    x = -25
    for j in range(16):
        w = r.uniform(2.46, 4.28)
        house(
            x + w / 2,
            -r.uniform(14.5, 15.64),
            w,
            [3, 2, 3, 4, 2, 2, 3, 2, 4, 2, 2, 3, 3, 2, 3, 2][j],
            [1, 0, 2, 3, 0, 1, 2, 3, 0, 2, 1, 0, 2, 3, 0, 1][j],
            0.126,
        )
        x += w + 0.176
    for j in range(7):
        x = 6.4 * j - 19.8
        house(x, -19.487, 3.72, 2 + j % 2, 3 - j % 4, 3.98)
    # Clock tower at the upper market
    B(s, 5.88, 4.31, -18.65, 1.846, 8.991, 1.99, "ac7645")
    B(s, 5.88, 7.84, -17.631, 1.266, 1.266, 0.119, "203348")
    B(s, 5.88, 7.84, -17.528, 0.988, 0.988, 0.08, "ffcc75", 1.21)
    for a in [0.72, -1.91]:
        s.box(
            T(5.88, 7.84, -17.442, 0, 0, a),
            (0, 0.187, 0),
            (0.077, 0.384, 0.073),
            "1e2336",
        )
    ring(s, 5.88, 8.813, -18.65, 1.36, 2.098, "223147", 0.053, 8)
    return s.data


@lru_cache(None)
def wharf(gap):
    s = Stage()
    r = random.Random(32)
    for j in range(-26, 27):
        if gap and abs(j) < 3:
            continue
        x = j * 0.46
        B(
            s,
            x,
            -0.092,
            0,
            0.45,
            0.184,
            3.348,
            r.choice(["9c614d", "986148", "855241", "855544", "734538"]),
        )
        for k in [-1, 1]:
            for xx in [-0.124, 0.124]:
                B(s, x + xx, 0.003, 1.285 * k, 0.054, 0.008, 0.058, "312934")
        for i in range(3):
            B(
                s,
                x + r.uniform(-0.18, 0.18),
                0.001,
                r.uniform(-1.16, 1.16),
                0.019,
                0.002,
                r.uniform(0.11, 0.654),
                "643d35",
            )
        if j % 4 == 0:
            for k in [-1, 1]:
                z = 1.48 * k
                B(s, x, -1.129, z, 0.298, 2.887, 0.284, "493233")
                for y in [-1.54, -0.422, 0.087]:
                    B(s, x, y, z, 0.333, 0.123, 0.338, "202537")
                if not gap or j not in [-4, 0]:
                    B(s, x + 0.92, -0.329, z, 1.845, 0.364, 0.226, "553636")
                    for sign in [-1, 1]:
                        s.bar(
                            V(x, -0.554 if sign == 1 else -1.757, z),
                            V(x + 1.84, -1.757 if sign == 1 else -0.554, z),
                            0.177,
                            "664239",
                        )
            B(s, x, 0.61, -1.48, 0.217, 1.295, 0.224, "885034")
            for h in [0.901, 0.991, 1.074, 1.169]:
                B(s, x, h, -1.48, 0.241, 0.078, 0.243, "d59c62")
            if not gap or abs(j) > 4 or j == 4:
                for i in range(8):

                    def knot(i):
                        return V(
                            x + 1.84 * i / 8, 1.064 - 0.198 * sin(i * pi / 8), -1.49
                        )

                    s.bar(knot(i), knot(i + 1), 0.063, "c79768")
    if gap:
        for sign in [-1, 1]:
            for j in range(8):
                s.box(
                    T(
                        sign * 1.282,
                        -0.19,
                        -1.36 + j * 0.381,
                        0,
                        r.uniform(-0.14, 0.14),
                        sign * r.uniform(0.11, 0.46),
                    ),
                    (0, 0, 0),
                    (0.47 + r.random() * 0.497, 0.134, 0.205),
                    "9c7154",
                )
    return s.data


def dock(s, gap=False):
    from frameforge.environment.places import lamp

    s.ocean = True
    s.data.extend(town())
    s.data.extend(wharf(gap))
    for x in [-7.36, -3.68, 3.68, 7.36]:
        lamp(s, x, -1.48)


def ferry(s, x, y, z, rot, t, lit=0, moored=False):
    s.ocean = True
    s.boat = (x, z, rot, 0.04 if moored else 1)
    wave = 0.31 if moored else 1
    m = T(
        x,
        -1.83 + wave * 0.054 * sin(t * 2.67),
        z,
        0.039 * wave * sin(2 * t),
        rot,
        0.032 * wave * sin(t * 2.61 + 0.416),
    )
    b = Parent(s, m).box

    def world(pt):
        return m[:3, :3] @ pt + pos(m)

    profile = [
        (-3.07, 0.093),
        (-2.98, 0.848),
        (-2.67, 1.04),
        (-2.1, 1.1),
        (0.74, 1.1),
        (1.47, 1.054),
        (2.029, 0.93),
        (2.547, 0.714),
        (3.033, 0.404),
        (3.429, 0.047),
    ]

    def section(v, h, f):
        u, w = v
        return world(V(u * f, h + max(0, u - 1.3) ** 2 * 0.046, w * f))

    path = profile + [(u, -w) for u, w in profile[::-1]]
    last = None
    for h, f, c in [
        (-0.46, 0.798, "a52d32"),
        (0.079, 0.921, "b83221"),
        (0.162, 0.949, "d65032"),
        (0.588, 0.992, "142a42"),
        (0.65, 0.998, "e59336"),
        (0.815, 1.0, "122736"),
        (0.874, 1.013, "ded6b9"),
    ]:
        line = [section(v, h, f) for v in path]
        if last:
            for i, u in enumerate(line):
                quad(s, last[i - 1], last[i], u, line[i - 1], c)
        last = line
    for i, u in enumerate(line):
        tri(s, world(V(0, 0.876, 0)), line[i - 1], u, "ad8a69")
    for k in [-1, 1]:
        for xx in np.arange(-2.53, 1.78, 0.44):
            b(I, (xx, 0.426, k * 1.071), (0.189, 0.179, 0.073), "886a4d")
            b(I, (xx, 0.427, k * 1.088), (0.135, 0.122, 0.066), "101929")
        for xx in [-2.39, -1.23, 0.24, 1.316]:
            for j in range(10):
                b(
                    T(xx, 0.744, k * 1.123, 0, 0, j * pi / 5),
                    (0, 0.153, 0),
                    (0.129, 0.084, 0.091),
                    "0f1723",
                )
        for i, ((u, w), (a, h)) in enumerate(zip(profile, profile[1:])):

            def point(u, w, y):
                return world(V(u, y + max(0, u - 1.3) ** 2 * 0.046, k * w))

            for yy in [1.067, 1.269]:
                s.bar(point(u, w, yy), point(a, h, yy), 0.032, "e9e3c7")
            for j in range(3):
                p = point(u + (a - u) * j / 3, w + (h - w) * j / 3, 0.886)
                s.bar(p, p + V(0, 0.389, 0), 0.026, "efe0bb")
    b(I, (-0.309, 1.37, 0), (4.353, 0.98, 1.746), "e0e8df")
    b(I, (-0.307, 1.095, 0), (4.38, 0.129, 1.76), "147885")
    b(I, (-0.267, 1.854, 0), (4.733, 0.141, 2.034), "e8ebe1")
    b(I, (-0.267, 1.942, 0), (4.742, 0.058, 2.038), "166e79")
    for k in [-1, 1]:
        for j in range(10):
            xx = -2.24 + j * 0.427
            b(I, (xx, 1.472, k * 0.878), (0.379, 0.469, 0.056), "25334a")
            b(
                I,
                (xx, 1.474, k * 0.909),
                (0.315, 0.375, 0.028),
                ["ffe483", "ffd172", "9cdddf", "ffbf56"][j % 4],
                0.87,
            )
            b(I, (xx, 1.565, k * 0.932), (0.349, 0.023, 0.013), "4e4f55")
        for xx in [-1.843, 1.132]:
            for j in range(12):
                b(
                    T(xx, 1.401, k * 0.984, 0, 0, j * pi / 6),
                    (0, 0.184, 0),
                    (0.105, 0.077, 0.083),
                    "fb5527" if j % 3 else "fff2d0",
                )
        for j in range(8):
            b(
                I,
                (-2.536 + j * 0.238, 2.182, k * 0.947),
                (0.026, 0.437, 0.025),
                "cedbdf",
            )
        b(I, (-1.689, 2.396, k * 0.947), (1.745, 0.04, 0.049), "ede2b4")
        for j in range(3):
            b(
                I,
                (-1.875 + j * 0.418, 2.174, k * 0.514),
                (0.326, 0.354, 0.422),
                "ebbe79",
            )
    for j in range(4):
        b(I, (1.873, 1.453, (j - 1.5) * 0.415), (0.037, 0.479, 0.362), "232d38")
        b(I, (1.897, 1.452, (j - 1.5) * 0.415), (0.035, 0.376, 0.297), "ffd398", 0.952)
    b(I, (0.45, 2.205, 0), (2.262, 0.51, 1.56), "e8e5cd")
    b(I, (0.517, 2.596, 0), (2.294, 0.433, 1.636), "172a3e")
    b(I, (0.481, 2.841, 0), (2.562, 0.135, 1.923), "e9e9da")
    for k in [-1, 1]:
        for j in range(5):
            b(
                I,
                (-0.389 + 0.45 * j, 2.608, k * 0.826),
                (0.385, 0.315, 0.021),
                "4b97ad" if j % 3 else "ffba58",
                0.511,
            )
        b(I, (0.54, 2.119, 0.799 * k), (1.989, 0.109, 0.056), "216d7a")
        b(
            I,
            (1.562, 2.907, 0.808 * k),
            (0.163, 0.098, 0.087),
            "fb343c" if k == -1 else "55ffaf",
            3,
        )
        for j in range(3):
            b(
                I,
                (1.66, 2.614, k * (0.121 + j * 0.273)),
                (0.041, 0.329, 0.23),
                "ffbd61",
                0.713,
            )
    for hh, w, c in [
        (2.372, 0.631, "163a4c"),
        (2.736, 0.616, "cd402d"),
        (2.95, 0.66, "222432"),
    ]:
        b(I, (-1.175, hh, 0), (w, 0.237 if hh > 2.5 else 0.881, w), c)
    b(I, (0.033, 3.408, 0), (0.064, 1.183, 0.084), "ddc399")
    b(I, (0.033, 3.681, 0), (0.091, 0.048, 1.02), "d1d3c3")
    b(I, (0.037, 4.03, 0), (0.126, 0.144, 0.113), "ffe29f", 1.2)
    b(I, (0.928, 3.145, 0), (0.542, 0.377, 0.55), "212d3a")
    b(I, (0.931, 3.168, 0.288), (0.384, 0.264, 0.096), "ffd87a", 0.31 + 8 * lit)
    b(I, (1.228, 3.158, 0.003), (0.086, 0.269, 0.365), "ffbc55", 0.31 + 7 * lit)
    s.lamp(world(V(1.377, 3.229, 0.43)), "ffbd60", 0.097 + 6 * lit)


@lru_cache(None)
def distant():
    s = Stage()
    for i in range(20):
        x = 2.43 * i - 24
        crag(s, x, -3.17, -20.2, 3.98, 3.12 + 0.977 * cos(1.42 * i), 2.819, 176 + i)
        for j in range(7):
            xx = x + j * 0.358
            B(
                s,
                xx,
                0.29 + 0.31 * sin(xx * 0.994),
                -17.22,
                0.217,
                0.279,
                0.211,
                "ffaf5b" if j % 2 else "a7d8ea",
                1.173,
            )
    return s.data


def machinery(s, t):
    s.data.extend(distant())
    # concentric reflective bands behind the lamp
    for i in range(13):
        for j in range(-3, 4):
            a = j * pi / 11
            m = T(0.64, 1.489 + 0.126 * i, 0.367, 0, a)
            s.box(m, (0, 0, -0.735), (0.199, 0.09, 0.066), "507387", 0.157)
            s.box(m, (0, 0.052, -0.746), (0.208, 0.017, 0.104), "a5e4f4", 0.366)
    for j in range(22):
        m = T(0.64, 0, 0.36, 0, j * pi / 11)
        for h in [0.324, 0.991, 3.344]:
            s.box(m, (0, h, 0.651 if h < 2 else 0.821), (0.118, 0.075, 0.061), "c58849")
            s.box(m, (0, h, 0.691 if h < 2 else 0.861), (0.036, 0.036, 0.037), "3c3234")
    for i in range(14):

        def p(j):
            return V(0.52 + 0.16 * sin(0.38 * j), 0.094, -0.217 - 0.262 * j)

        s.bar(p(i), p(i + 1), 0.061, "262233")
    for k in [-1, 1]:
        s.bar(
            V(-2.28 + 0.646 * k, 1.091, -1.49),
            V(-2.28 + 0.646 * k, 2.63, -3.486),
            0.067,
            "c89456",
        )
        for i in range(5):
            B(
                s,
                -2.28 + 0.646 * k,
                0.652 + 0.375 * i,
                -1.51 - 0.49 * i,
                0.071,
                0.987,
                0.077,
                "594552",
            )
    for j in range(14):
        m = T(0, 0, 0, 0, (j - 7) * pi / 14)
        for r in [1.151, 3.681]:
            s.box(m, (0, r, -3.86), (0.918, 0.038, 0.084), "4d4f60")
        s.box(m, (0, 0.624, -3.716), (0.617, 0.058, 0.106), "d5ab76")
