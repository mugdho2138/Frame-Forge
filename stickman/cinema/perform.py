"""What people do on the spot and with things: turn, step, climb, sit down, get up, reach, hold, open, let go.

    P = Performer(at=(0, 0, 0), face=20)
    P.turn(.5, 70)                       # he turns with steps; the head starts, the feet follow one by one
    P.walk_to(1.8, [(x, y, z), ...])     # footprints on any ground: stairs, slopes
    P.sit(4.0, .40); P.stand(6.0)
    P.reach("R", 7.0, handle, 7.6); P.hold("R", 7.6, 9.0); P.free("R", 9.0)
    S, at, info = P.pose(t, eye)         # Skel for rig.draw_skel, its place, and all joints in space for the critic

The person is solved in space (metres, y up): fixed bones, feet that stand on footprints, hips that both legs can reach, hands that
are where the thing is. Angles are degrees seen from above, as in body.py: 0 looks along +x, 90 along +z (to a camera at +z).
A handle is a function of time, so the hand goes with the thing; hinge() and carried() make such functions.
"""
from math import sin, cos, pi, radians, degrees, hypot
import numpy as np
from stickman.cinema.rig import Skel, UP, FORE, TORSO
from stickman.cinema.body import flat, left, ik
from stickman.cinema.qa import THIGH, SHIN
from stickman.cinema.gait import HEEL, TOE, SOLE, ss

Y = np.array([0, 1., 0]); A = lambda *v: np.array(v, float); LEG = THIGH + SHIN; STAND = .7035 - .05; RATE = 120; PALM = .048   # from the wrist to the middle of a closed hand
unit = lambda v: v / max(np.linalg.norm(v), 1e-9)
near = lambda a, b: a + (b - a + 180) % 360 - 180           # the angle b, written close to a


class Curve:
    """Values that change at set times, each change with its own length; speed is zero at both ends and never jumps, also when a
    change begins before the last has ended."""
    def __init__(s, v): s.first, s.K = np.asarray(v, float), []
    def to(s, t, v, d, lead=.42):
        """lead under .5: quick start, long settling, as muscles do; over .5: slow start, as something heavy."""
        s.K.append((t, np.asarray(v, float), max(d, 1e-3), lead)); s.K.sort(key=lambda q: q[0]); return s
    def __call__(s, t):
        v = p = s.first
        for a, b, d, lead in s.K:
            u = min(1.0, max(0.0, (t - a) / d)); u = u ** (np.log(.5) / np.log(lead)) if 0 < u < 1 else u; v = v + (b - p) * ss(u); p = b
        return v
    def last(s): return s.K[-1][1] if s.K else s.first


def hinge(axis, reach, height, angle, start=0.0):
    """A door: axis (x, y, z) at its foot, reach from the axis to the handle, height of the handle, angle(t) in degrees it is open.
    start: the direction of the closed door seen from above."""
    axis = A(*axis); return lambda t: axis + flat(start + float(angle(t))) * reach + Y * height


def turned(m, yaw, at):
    """Where the point m of a thing is drawn when the thing stands at `at`, turned by yaw degrees: the same sums as the renderer's.
    A handle taken from here cannot be anywhere else than on the picture."""
    a = radians(yaw); return A(m[0] * cos(a) + m[2] * sin(a), m[1], -m[0] * sin(a) + m[2] * cos(a)) + A(*at)


def nearer(sheet, eye, d):
    """The same picture on the screen, d metres nearer: somebody on a chair or a stair is not cut by the half of it before him."""
    from dataclasses import replace
    e = A(*eye); a = A(*sheet.at); k = d / np.linalg.norm((e - a)[[0, 2]]); return replace(sheet, at=tuple(a + (e - a) * k), high=sheet.high * (1 - k), foot=sheet.foot * (1 - k))


class Performer:
    def __init__(s, at=(0, 0, 0), face=0.0, seed=1, life=1.0, weight=1.0):
        """weight: 1 an ordinary adult; heavier and older people take longer (1.3), children less (.8)."""
        s.face0, s.seed, s.life, s.w = face, seed, life, weight; at = A(*at); s.yaw, s.neck, s.sit_, s.lean, s.nod = Curve(face), Curve(0.0), Curve(0.0), Curve(0.0), Curve(0.0); l = left(flat(face)); f = flat(face)
        s.prints = {q: [(-9.0, -8.0, at + l * k * .080 + f * .012 * k, float(face + k * 10))] for q, k in (("R", -1), ("L", 1))}; s.seat = Curve(0.0); s.back = Curve(0.0); s.H = {"R": [], "L": []}; s.table = None; s.wait = 0.0; s.front = None   # front: the hand that is always drawn before the body

    # ---- feet
    def foot(s, side, t): return [p for p in s.prints[side] if p[1] <= t + 1e-9][-1]
    def step(s, side, t, d, place, heading): s.prints[side].append((t, t + d, A(*place), float(heading))); s.table = None
    def middle(s): return (s.prints["R"][-1][2] + s.prints["L"][-1][2]) / 2

    def turn(s, t, face, step=None, head=True):
        """Turns to face with steps of at most 50 degrees. The foot on the inside opens first; eyes and head lead, the chest comes after."""
        a = float(s.yaw.last()); b = near(a, face); n = max(1, int(np.ceil(abs(b - a) / 50))); d = (step or .34) * s.w; c = s.middle(); k = "L" if b < a else "R"; t0 = t + .12; e = t0
        # left() of the engine lies on the side of smaller angles, so a turn to smaller angles opens with the left foot
        for i in range(1, n + 1):
            g = a + (b - a) * i / n; l, f = left(flat(g)), flat(g)
            for q in (k, "L" if k == "R" else "R"): z = 1 if q == "L" else -1; s.step(q, e, d, c + l * z * .080 + f * .012 * z, g + z * 10); e += d * .92
        s.yaw.to(t0 - .02, b, e - t0 + .10, .46)
        if head: s.neck.to(t, np.clip(b - a, -48, 48), .30, .40).to(t + .34, 0.0, max(.3, e - t0 - .10), .5)
        s.wait = e + .1; return e + .1

    def walk_to(s, t, places, step=.52, face=None):
        """places: the ground point of every step in turn, first the left foot. Ends with the feet side by side."""
        d = step * s.w; e = t; q = "L"; N = []
        for i, p in enumerate(places):
            p = A(*p); o = places[i - 1] if i else s.middle(); v = A(p[0] - o[0], 0, p[2] - o[2]); g = near(float(s.yaw.last()), degrees(np.arctan2(v[2], v[0]))) if np.linalg.norm(v) > .03 else float(s.yaw.last()); z = 1 if q == "L" else -1
            s.step(q, e, d * .74, p + left(flat(g)) * z * .055, g + z * 7); s.yaw.to(e, g, d, .5); e += d; q = "R" if q == "L" else "L"
        z = 1 if q == "L" else -1; g = float(s.yaw.last()); s.step(q, e, d * .74, A(*places[-1]) + left(flat(g)) * z * .055, g + z * 7); s.wait = e + d; return e + d

    # ---- the whole body
    def sit(s, t, height=.40, depth=.33, d=1.15):
        """Bends forward first, so the weight stays over the feet, goes down slowly, and only then sits up. height: of the seat."""
        d *= s.w; s.lean.to(t, .62, d * .48, .5).to(t + d * .55, .04, d * .75, .42); s.sit_.to(t + d * .16, 1.0, d * .84, .54); s.seat.to(t, height, .001); s.back.to(t + d * .06, depth, d * .72, .5); s.table = None; return t + d * 1.3
    def stand(s, t, d=1.05):
        """Leans until the head is over the knees, then rises; the back straightens last."""
        d *= s.w; s.lean.to(t, .66, d * .42, .5).to(t + d * .46, 0.0, d * .70, .45); s.sit_.to(t + d * .28, 0.0, d * .72, .46); s.back.to(t + d * .20, 0.0, d * .66, .5); s.table = None; return t + d * 1.2
    def bow(s, t, a, d=.6): s.lean.to(t, a, d, .45); return s
    def glance(s, t, a, d=.35): s.neck.to(t, a, d, .38); return s

    def weightpath(s):
        """Where the hips are over the ground, for the whole performance: over the foot that stands, between both when both stand."""
        e = max([p[1] for q in s.prints.values() for p in q] + [k[0] + k[2] for c in (s.sit_, s.lean, s.yaw, s.back) for k in c.K] + [1.0]) + 1.5; T = np.arange(0, e, 1 / RATE); W = []; Q = []
        for q in "RL":
            on = np.ones(len(T)); x = np.zeros((len(T), 3)); P = s.prints[q]
            for i, p in enumerate(P): x[T >= p[1]] = p[2]
            for p0, p in zip(P, P[1:]):
                m = (T >= p[0]) & (T < p[1]); on[m] = 0; u = ((T[m] - p[0]) / (p[1] - p[0]))[:, None]; x[m] = p0[2] + (p[2] - p0[2]) * ss(u)
            W.append(on); Q.append(x)
        W = np.array(W); from scipy.ndimage import gaussian_filter1d as G; W = G(W, .075 * RATE, axis=1, mode="nearest") + .32; W /= W.sum(0); c = W[0][:, None] * Q[0] + W[1][:, None] * Q[1]; c = G(c, .085 * RATE, axis=0, mode="nearest")
        low = np.min([q[:, 1] for q in Q], 0); low = G(np.minimum(c[:, 1], low + .20), .06 * RATE, mode="nearest"); s.table = T, c, low, None
        # how high the hips may be so that both legs reach, known before it is needed: they sink and rise in one flow, never at the last moment
        from scipy.ndimage import minimum_filter1d as least; h = np.empty(len(T)); busy = np.zeros(len(T))
        for P in s.prints.values():
            for p in P[1:]: busy[(T > p[0] - .12) & (T < p[1] + .12)] = 1
        busy = G(busy, .09 * RATE, mode="nearest")   # who stands stands straight; only in a step the knees give a little
        for i, t in enumerate(T):
            f = flat(float(s.yaw(t))); l = left(f); b = f * float(s.back(t)); h[i] = min(a[1] + np.sqrt(max((LEG * (.998 - .016 * busy[i])) ** 2 - np.sum((c[i] - b + l * z * .05 - a)[[0, 2]] ** 2), .01)) - .05 for a, z in ((s.ankle("R", t)[0], -1), (s.ankle("L", t)[0], 1)))
        n = int(.11 * RATE); s.table = T, c, low, G(np.minimum(least(h, 2 * n + 1, mode="nearest"), low + STAND), n * .55, mode="nearest")

    def hips(s, t):
        if s.table is None: s.weightpath()
        T, c, y, h = s.table; g = np.array([np.interp(t, T, c[:, k]) for k in range(3)]); return g, float(np.interp(t, T, y)), float(np.interp(t, T, h))

    def ankle(s, side, t):
        """(place of the ankle, heading, tilt). A step leaves by the toes and arrives on the heel; a small one keeps the foot level."""
        P = s.prints[side]; i = max(j for j, p in enumerate(P) if p[0] <= t or j == 0); p = P[i]; q = P[i + 1] if i + 1 < len(P) else None
        def at(place, h, tilt, s_=1.0):
            up = tilt > 0; c_, z = cos(tilt), abs(sin(tilt)); f = flat(h); return place + f * ((TOE - TOE * c_ + SOLE * z) if up else (-HEEL + HEEL * c_ - SOLE * z)) + Y * ((SOLE * c_ + TOE * z) if up else (SOLE * c_ + HEEL * z)) + Y * .001
        size = lambda a, b: float(np.clip((np.linalg.norm((b[2] - a[2])[[0, 2]]) - .10) / .30, 0, 1))
        if t >= p[1]:  # stands
            tilt = 0.0
            if i: k = size(P[i - 1], p); tilt = -.24 * k * float(1 - ss((t - p[1]) / .11))
            if q is not None: tilt += (.16 + .42 * size(p, q)) * float(ss((t - q[0] + .20) / .20))
            return at(p[2], p[3], tilt), p[3], tilt, True
        o = P[i - 1]; u = (t - p[0]) / (p[1] - p[0]); k = size(o, p); w = float(ss(u)); t0 = .16 + .42 * k; tilt = t0 * float(1 - ss(u / .62)) - .24 * k * float(ss((u - .45) / .55)); h = o[3] + (near(o[3], p[3]) - o[3]) * w
        a, b = at(o[2], o[3], t0), at(p[2], p[3], -.24 * k); g = a + (b - a) * w; rise = max(0.0, p[2][1] - o[2][1]); fall = max(0.0, o[2][1] - p[2][1])
        if rise > .03: v = float(ss(u / .62)); g[1] = a[1] + (b[1] - a[1]) * v   # up a stair: first up, then forward
        if fall > .03: v = float(ss((u - .38) / .62)); g[1] = a[1] + (b[1] - a[1]) * v
        g[1] += (.028 + .030 * k + .10 * rise) * sin(pi * u) ** 1.3; return g, h, tilt, False

    # ---- hands
    def reach(s, side, t, handle, until, arc=.05): s.H[side].append(("reach", t, until, handle, arc)); return s
    def hold(s, side, t, until, handle=None): s.H[side].append(("hold", t, until, handle or [h for h in s.H[side] if h[3]][-1][3], 0)); return s
    def free(s, side, t, d=.55): s.H[side].append(("free", t, t + d, None, 0)); return s
    def held(s, side, t): return any(k == "hold" and a <= t <= b for k, a, b, _, _ in s.H[side])

    def pose(s, t, eye=None, right=None, toward=None, front=None):
        g, low, top = s.hips(t); yaw = float(s.yaw(t)); f = flat(yaw); l = left(f); w = t + s.seed * 1.7; sit = float(s.sit_(t)); lean = float(s.lean(t)); br = s.life * .5 * (1 + sin(w * 1.75 + .4 * sin(w * .31)))
        ank = {q: s.ankle(q, t) for q in "RL"}; pel = A(g[0], 0, g[2]) - f * float(s.back(t)) + l * s.life * (.006 * sin(w * .83) + .003 * sin(w * 1.9)) * (1 - sit)
        reach_ = lambda y: min(ank[q][0][1] + np.sqrt(max((LEG * .9995) ** 2 - np.sum((pel + l * z * .05 - ank[q][0])[[0, 2]] ** 2), .01)) - .05 for q, z in (("R", -1), ("L", 1)))
        seat = low + float(s.seat(t)) - .028; pel[1] = min(top * (1 - sit) + seat * sit, reach_(0)); pel[1] = max(pel[1], .10)
        # a far handle: the body helps, by leaning and turning the shoulder, before the arm is asked for more than it has
        want = {}
        for q, z in (("R", -1), ("L", 1)):
            for kind, a, b, fn, arc in s.H[q]:
                if t >= a: want[q] = kind, a, b, fn, arc
        def trunk(le, tw): up = unit(Y * cos(le) + f * sin(le)); fc = flat(yaw + tw); return up, left(fc), pel + up * (TORSO * .80 + .005 * br)
        extra, twist = 0.0, 0.0
        for q, z in (("R", -1), ("L", 1)):
            if q not in want or want[q][0] == "free" and t > want[q][2]: continue
            k, a, b, fn, arc = want[q]; u = float(ss((t - a) / (b - a))) if k == "reach" else 1.0 if k == "hold" else float(1 - ss((t - a) / (b - a))); fn = fn or [h for h in s.H[q] if h[3] and h[1] <= t][-1][3]; goal = fn(min(t, a) if k == "free" else max(t, b) if k == "reach" else t); far = lambda e: (lambda up, lc, ch: np.linalg.norm(goal - (ch + lc * z * .150)))(*trunk(lean + .62 * e, z * 28 * e)); most = (UP + FORE + PALM) * .950; e0, e1 = 0.0, 1.0
            if far(0.0) > most:
                for _ in range(16): e_ = (e0 + e1) / 2; e0, e1 = (e_, e1) if far(e_) > most else (e0, e_)
            e0 *= e0 / (e0 + .05); le, tw = .62 * e0, z * 28 * e0   # it begins to help softly
            extra, twist = max(extra, le * u), twist + tw * u
        up, lc, chest = trunk(lean + extra, twist); fc = flat(yaw + twist); neck = pel + up * (TORSO + .004 * br); mid = (pel + neck) / 2 + f * (.012 * br + .035 * (lean + extra)); J = {}
        for q, z in (("R", -1), ("L", 1)):
            a, h, tilt, on = ank[q]; hp = pel + Y * .05 + l * z * .050; fh = flat(h); kn, a2 = ik(hp, a, THIGH, SHIN, fh + l * z * (.10 + .10 * sit)); sh = chest + lc * z * .150
            swing = .020 * sin(w * 1.1 + z) * s.life; rest = sh + -Y * (UP + FORE + PALM) * .985 + f * (.055 + swing + .10 * sit) + lc * z * .035
            rest = rest * (1 - sit) + (pel + f * .29 + lc * z * .085 + Y * .085) * sit
            wr, grip = rest, 0.0
            if q in want:
                k, a0, b0, fn, arc = want[q]; past = [h_ for h_ in s.H[q] if h_[3] and h_[1] <= t]
                if k == "hold": wr, grip = fn(t), 1.0
                elif k == "reach":
                    u = float(ss(np.clip((t - a0) / (b0 - a0), 0, 1) ** .88)); prev = [h_ for h_ in past if h_[1] < a0 and h_[0] == "hold" and h_[2] >= a0 - .02]; o = prev[-1][3](a0) if prev else rest; wr = o + (fn(max(t, b0)) - o) * u + Y * arc * sin(pi * u) + fc * arc * .6 * sin(pi * u); grip = 1.0 if t >= b0 else 0.0
                else: u = float(ss((t - a0) / (b0 - a0))); o = past[-1][3](a0); wr = o + (rest - o) * u - f * .05 * sin(pi * u); grip = 0.0
            el, palm = ik(sh, wr, UP, FORE + PALM, -Y * .8 + lc * z * .55 - fc * .45); wr = el + unit(palm - el) * FORE; hd = unit(palm - el) if q in want and not (want[q][0] == "free" and t > want[q][2]) else unit(-Y + f * .12 + f * .9 * sit); J[q] = dict(hip=hp, knee=kn, ank=a2, sh=sh, el=el, wr=wr, palm=palm, hd=hd, tilt=tilt, heading=h, on=on, grip=grip, busy=q in want and not (want[q][0] == "free" and t > want[q][2]))
        if right is None: v = A(eye[0] - pel[0], 0, eye[2] - pel[2]); toward = unit(v); right = A(toward[2], 0, -toward[0])
        x0 = float(A(pel[0], 0, pel[2]) @ right); r = lambda v: tuple(round(float(q), 4) for q in v); 
        def P(p, seen=False):
            if seen and eye is not None:  # the person is a picture standing at his place: put the hand where the eye sees the thing it holds
                e = A(*eye); v = p - e; k = float((A(pel[0], 0, pel[2]) - e) @ toward) / min(-1e-6, float(v @ toward)); p = e + v * k
            return r((float(p @ right) - x0, p[1]))
        D = lambda p: r((float(p @ right), p[1]))
        for j in J.values():  # on the paper the palm lies .049 beyond the wrist along the forearm: put the wrist so that this palm covers the thing
            e2, g2 = np.array(P(j["el"], True)), np.array(P(j["palm"], True)); v = (g2 - e2) / max(np.hypot(*(g2 - e2)), 1e-6); j["seen"] = r(g2 - v * .049); j["aim"] = r(v)
        hand = lambda j: j["aim"] if j["busy"] else D(j["hd"])
        hy = yaw + float(s.neck(t)); fh = flat(hy); cam = degrees(np.arctan2(toward[2], toward[0])); away = near(0.0, hy - cam)
        if abs(away) > 80: hy = cam + np.sign(away) * max(80.0, abs(away) - 52); fh = flat(hy)   # people of these films never show the back of the head: they look a little to us
        hx, hc = float(fh @ right), float(fh @ toward)
        N = front or s.front or ("R" if J["R"]["sh"] @ toward > J["L"]["sh"] @ toward else "L"); F = "L" if N == "R" else "R"; ln = ("R", "L") if J["R"]["hip"] @ toward > J["L"]["hip"] @ toward else ("L", "R"); a, b, c, d = J[N], J[F], J[ln[0]], J[ln[1]]
        wide = float(np.clip(hypot(f @ toward, .80 * (f @ right)), .80, 1)); foot = lambda j: (lambda q: (1.0 if q >= 0 else -1.0, float(np.clip(abs(q), .55, 1))))(flat(j["heading"]) @ right)
        S = Skel(P(pel), P(mid), P(neck), round(wide, 3), P(d["hip"]), P(d["knee"]), P(d["ank"]), round(d["tilt"], 3), *foot(d), P(c["hip"]), P(c["knee"]), P(c["ank"]), round(c["tilt"], 3), *foot(c), P(b["sh"]), P(b["el"], True), b["seen"], hand(b), P(a["sh"]), P(a["el"], True), a["seen"], hand(a),
            round(float(np.clip(hx * 1.02, -1, 1)), 3), round(float(s.nod(t)), 3), 0.0, bool(hc < -.10), 0.0, round(.04 * sin(w * 1.3) * s.life, 4))
        return S, A(pel[0], 0, pel[2]), dict(pel=pel, neck=neck, J=J, near=N, back=hc < -.10, yaw=yaw)


def critic(P, t0, t1, fps=30, eye=(0, 1.2, 5), handles=(), limit=.010):
    """Faults of a performance, measured on the solved joints in space at every frame that will be shown.
    handles: (side, function of time) of the things that are held."""
    out, last, v = [], None, {}; add = lambda t, k, x, w: out.append((round(t, 3), k, round(float(x), 4), w)); n = round((t1 - t0) * fps); stood = {}
    for i in range(n + 1):
        t = t0 + i / fps; S, at, I = P.pose(t, eye); pts = {"pel": I["pel"], "neck": I["neck"]}
        if I["back"]: add(t, "back of the head", 0, "")
        tw = max(abs(near(0.0, I["yaw"] - j["heading"])) for j in I["J"].values())
        if tw > 75: add(t, "body turned over standing feet", tw, "degrees")
        for q, j in I["J"].items():
            for a, b, l in (("hip", "knee", THIGH), ("knee", "ank", SHIN), ("sh", "el", UP), ("el", "wr", FORE)):
                d = np.linalg.norm(j[b] - j[a]);
                if abs(d - l) > .004: add(t, "bone", d - l, q + " " + b)
            bend = (j["knee"] - (j["hip"] + j["ank"]) / 2) @ flat(j["heading"])
            if bend < -.02: add(t, "knee", bend, q)
            f = j["ank"] - flat(j["heading"]) * ((TOE - TOE * cos(j["tilt"]) + SOLE * abs(sin(j["tilt"]))) if j["tilt"] > 0 else (-HEEL + HEEL * cos(j["tilt"]) - SOLE * abs(sin(j["tilt"]))))
            y = j["ank"][1] - ((SOLE * cos(j["tilt"]) + TOE * abs(sin(j["tilt"]))) if j["tilt"] > 0 else (SOLE * cos(j["tilt"]) + HEEL * abs(sin(j["tilt"])))); ground = min(P.foot(q, t)[2][1], *(p[2][1] for p in P.prints[q] if p[0] <= t))
            if j["on"]:
                if q in stood: d = np.linalg.norm((f - stood[q])[[0, 2]]); d > limit and add(t, "slide", d, q)
                else: stood[q] = f
                if abs(y - P.foot(q, t)[2][1]) > limit: add(t, "foot not on its ground", y - P.foot(q, t)[2][1], q)
            else: stood.pop(q, None); y < ground - limit and add(t, "sink", y - ground, q)
            pts.update({q + k: j[k] for k in ("knee", "ank", "el", "wr")})
        for q, h in handles:
            if P.held(q, t): d = np.linalg.norm(I["J"][q]["palm"] - h(t)); d > limit and add(t, "grip", d, q)
        if last:
            for k in pts:
                w = (pts[k] - last[k]) * fps
                if k in v and np.linalg.norm(w - v[k]) * fps > 34 + (26 if k[1:] in ("wr", "ank", "el", "knee") else 0): add(t, "pop", np.linalg.norm(w - v[k]) * fps, k + " m/s2")
                v[k] = w
        last = pts
    return out
