from frameforge.core.engine import *
from frameforge.characters.expressions import preset
from frameforge.characters.actor import boy
from frameforge.characters.films import bot, symbol, heart, starshape


class Parent:
    def __init__(self, s, m, colors={}):
        self.s = s
        self.M = m
        self.colors = colors

    def box(self, m, p, d, c, g=0):
        self.s.box(self.M @ m, p, d, self.colors.get(c, c), g)
        return m @ T(*p)

    def bar(self, a, b, w, c, h=None, g=0):
        def tr(p):
            return pos(self.M @ T(*p))

        scale = np.linalg.norm(self.M[:3, 0])
        self.s.bar(
            tr(a), tr(b), w * scale, self.colors.get(c, c), h * scale if h else None, g
        )


def scale(k):
    return np.diag([k, k, k, 1])


def lerp(x, y, a):
    return x + (y - x) * a


def pulse(t, a, b, c, d):
    return E(t, a, b) - E(t, c, d)


def blend(x, y, m):
    a = preset(x)
    b = preset(y)
    return {k: lerp(a[k], b[k], m) for k in a}


def person(
    s,
    t,
    p,
    rot=0,
    mood="Concerned",
    role="kid",
    walk=0,
    run=0,
    jump=0,
    reach=None,
    carry=False,
    speech=0,
    **extra
):
    a = preset(mood) if type(mood) == str else mood.copy()
    a.update(extra)
    if speech:
        a["gap"] = 0.007 + 0.137 * speech
        a["width"] = 0.16 + 0.15 * speech
        a["smile"] *= 0.54
    for u in a.get(
        "blinks",
        (
            2.41,
            5.87,
            10.22,
            13.62,
            18.6,
            21.33,
            26.07,
            30.23,
            34.32,
            40.67,
            47.62,
            51.37,
            55.95,
            60.83,
            63.3,
        ),
    ):
        a["eyes"] *= 1 - pulse(t, u, u + 0.065, u + 0.09, u + 0.165)
    adult = role != "kid"
    size = 1.09 if adult else 1
    colors = {}
    if adult:
        colors = {
            "146e81": "b43743" if role == "mom" else "334773",
            "32a6aa": "ffb03c",
            "157888": "e35541",
            "10506b": "892138",
            "ffae73": "ffbe91",
            "e89561": "d18263",
        }
        for c in [
            "3b2030",
            "301c2e",
            "402130",
            "462335",
            "552733",
            "472234",
            "612d32",
            "713535",
            "5d2932",
            "4e2532",
            "482536",
            "612936",
            "55293a",
            "5b2934",
        ]:
            colors[c] = {"mom": "301e2c", "guard": "878291"}.get(role, "382d39")
    if a.get("look"):
        size = a["look"].height
        colors.update(a["look"].palette())
    root = T(*p, 0, rot) @ scale(size)
    rig = Parent(s, root, colors)
    b = rig.box
    f = run or walk
    stride = 2.66 if run else 1.51
    swing = sin(2 * pi * f) if f else 0
    bob = (0.112 if run else 0.062) * sin(2 * pi * f) ** 2 if f else 0
    gait = a.get("gait")
    if gait:
        bob, lean, sway, twist = gait.torso()
        bob += a.get("dip", 0)
    y = 2.19 + bob - 0.19 * jump
    hip = y - 1.005
    for k in [-1, 1]:
        # solve the two-link leg from a planted contact interval and a swing arc
        u = (f + (k > 0) * 0.5) % 1
        d = 0.37 if run else 0.56
        v = sat((u - d) / (1 - d))
        height = sin(pi * v) * (0.405 if run else 0.215)
        z = stride * (d / 2 - u + ease(v)) if f else k * 0.057
        z = lerp(z, k * 0.57, jump)
        height = lerp(height, 0.32 - 0.17 * k, jump)
        if gait:
            z, height, angle = gait.leg(k)
        ankle = V(0.236 * k, 0.162 + height, z)
        foot = T(*ankle, angle if gait else (0.36 * sin(pi * v) if f else 0))
        b(foot, (0, -0.083, 0.055), (0.38, 0.158, 0.57), "d4e3eb")
        b(foot, (0, 0.018, 0.032), (0.367, 0.17, 0.513), "243350")
        b(
            foot,
            (0, 0.006, 0.242),
            (0.363, 0.14, 0.118),
            "e3733d" if adult else "28aea4",
        )
        for zz in [0.075, 0.161]:
            b(foot, (0, 0.109, zz), (0.26, 0.027, 0.032), "eadcbb")
        if a.get("look"):
            detail = a["look"].accent
            b(foot, (0, 0.172, -0.018), (0.389, 0.119, 0.38), "172338")
            b(foot, (0, 0.217, -0.018), (0.397, 0.031, 0.39), detail)
        start = V(k * 0.223, hip, 0)
        D = ankle - start
        knee = (start + ankle) * 0.5 + unit(V(0, D[2], -D[1])) * max(
            0.055, (max(0, 0.55**2 - D @ D * 0.25)) ** 0.5
        )
        rig.bar(start, knee, 0.365, "253052")
        rig.bar(knee, ankle, 0.349, "273656")
        b(T(*knee), (0, 0, 0), (0.364, 0.263, 0.315), "263554")
        rig.bar(ankle, lerp(ankle, knee, 0.21), 0.36, "405074")
    lean = a.get("run_lean", 0.20) if run else 0.055 if walk else 0
    body = T(0, y, lean, lean, 0.108 * swing) @ T(0.33, -0.48, 0)
    if gait:
        _, lean, sway, twist = gait.torso()
        lean += a.get("bend", 0)
        body = T(sway, y, lean, lean, twist + a.get("turn", 0), sway * 0.41) @ T(
            0.33, -0.48, 0
        )
    torso = Parent(s, root @ body, colors)
    if role == "mom":
        a["captain"] = True
        colors.update(
            {
                "146e81": "243958",
                "32a6aa": "1c263c",
                "366379": "1a7773",
                "391c27": "492134",
                "451827": "4d172a",
            }
        )
    boy(torso, t, a)
    head = body @ torso.head
    if hasattr(s, "heads"):
        s.heads.append(root @ head)
    if role == "guard":
        b(head, (0, 0.693, 0), (1.44, 0.35, 1.32), "253052")
        b(head, (0, 0.527, 0.55), (1.465, 0.103, 0.581), "202039")
        b(head, (0, 0.694, 0.682), (0.27, 0.17, 0.04), "ffc14a")
        b(head, (0, -0.256, 0.593), (0.48, 0.083, 0.079), "644c46")
        for k in [-1, 1]:
            b(head, (k * 0.233, -0.316, 0.588), (0.071, 0.126, 0.078), "644c46")
    for k in [-1, 1]:
        A = pos(body @ T(-0.33 + k * 0.504, 0.423, 0))
        arm = V(k * 0.626, y - 0.992, 0.109)
        if f:
            arm += V(
                0,
                (0.24 if run else 0.067) + 0.106 * abs(swing),
                k * swing * (0.72 if run else 0.45),
            )
        arm = lerp(arm, V(k * 0.846, y - 0.18, -k * 0.64), jump)
        if gait:
            arm += V(
                sway,
                0.11 + 0.072 * gait.weight,
                lean + k * 0.41 * cos(gait.phase * pi - 0.16) * gait.weight,
            )
        if carry:
            arm = V(k * 0.433, y - 0.625, 0.799)
        if reach is not None and k in reach:
            arm = lerp(arm, reach[k], a.get("reach_mix", 1))
        wrist = arm + V(0, 0.045, -0.065)
        D = wrist - A
        elbow = (A + wrist) * 0.5 + unit(V(k * 0.29, -0.78, -0.59)) * max(
            0.1, (max(0, 0.575**2 - D @ D * 0.25)) ** 0.5
        )
        rig.bar(A, elbow, 0.32, "146e81")
        rig.bar(elbow, wrist, 0.298, "146e81")
        rig.bar(lerp(elbow, wrist, 0.725), wrist, 0.31, "32a6aa")
        b(T(*elbow), (0, 0, 0), (0.297, 0.255, 0.25), "146e81")
        if a.get("look"):
            rig.bar(
                lerp(elbow, wrist, 0.81),
                lerp(elbow, wrist, 0.89),
                0.317,
                a["look"].coat,
            )
        if role == "mom":
            for u in [0.68, 0.77, 0.86]:
                rig.bar(
                    lerp(elbow, wrist, u),
                    lerp(elbow, wrist, u + 0.045),
                    0.319,
                    "ffc35e",
                )
        palm = T(*arm, 0, -k * 0.23 if carry else 0)
        b(palm, (0, 0, 0), (0.202, 0.24, 0.263), "e89561")
        opening = sat(a.get("open_hand", {}).get(k, 0))
        for j in range(3):
            joint = palm @ T(
                0.001,
                0.078 * (j - 1),
                0.127,
                -0.24 * (j - 1) * opening,
                k * 0.63 * opening,
            )
            b(joint, (0, 0, 0), (0.191, 0.074, 0.112), "ffae73")
            tip = joint @ T(
                -k * 0.08 * (1 - opening),
                0,
                0.043 + 0.053 * opening,
                0,
                k * 0.46 * opening,
            )
            b(tip, (0, 0, 0), (0.083, 0.07, 0.073 + 0.055 * opening), "ffae73")
        b(
            palm,
            (-k * (0.081 + 0.063 * opening), 0.117 + 0.039 * opening, 0.05),
            (0.116, 0.089, 0.166),
            "e89561",
        )
    return root @ T(0, y - 0.715, 0.808)


def pip(s, t, p, angle=0, mode="", power=1, tilt=-0.06, roll=0):
    mat = p if isinstance(p, np.ndarray) and p.ndim == 2 else T(*p, 0, angle)
    bot(
        s,
        t,
        power,
        tilt,
        angle,
        roll,
        mode,
        1 - 0.92 * pulse(t % 3, 1.29, 1.35, 1.4, 1.48),
        power,
        mat,
    )
    return s.socket
