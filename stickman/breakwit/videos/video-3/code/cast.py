"""The cast of 'Why This Man Paid His Own Killer': Sable untouched, the hitman, and the things on the table that move."""
import importlib.util
import os
from math import atan2, cos, degrees, exp, pi, radians, sin

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("cast_v2", os.path.join(HERE, "..", "..", "video-2", "code", "cast.py"))
v2 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(v2)
from stickman.sable import face                                                                    # noqa: E402
from stickman.sable.bones import Pose, solve                                                       # noqa: E402,F401
from stickman.sable.poses import CHAIR, POSES                                                      # noqa: E402,F401
from stickman.sable.sable import INK, LINE, PAPER, UNITS, _yaw, hand, limb, part, solid, stroke     # noqa: E402

_sable2, make, save, U, f2, SKIN = v2.sable_svg, v2.make, v2.save, v2.U, v2.f2, v2.SKIN
COAT, COAT2, LOW, GLOVE, HAT, SHOE = "#3d4860", "#4d5a76", "#2d3342", "#6a3a33", "#38425a", "#2b2730"
_figure2 = v2.figure
from stickman.sable import sable as S                                                              # noqa: E402
RED, RED2 = S.RED, "#8f2a1f"


# ── Sable, seated or still: whole limbs. Each arm and leg is one closed shape; it lies over the body or joins it, never both ──
def _limbs(P, R, p, torso_map, zmid):
    k0 = LINE / 2
    LEG = [(t, v - k0) for t, v in ((0, 14.5), (.2, 13.5), (.5, 11.5), (.75, 14), (1, 23))]
    ARM = [(t, v - k0) for t, v in ((0, 11.5), (.3, 10), (.55, 10.5), (.8, 9.6), (1, 8.8))]
    neck, hips = p(R["neck"]), p(R["hips"])
    fill = lambda pts, w: f'<path d="{limb(pts, w, True, .5)}" fill="{PAPER}"/>'

    def leg(s):
        a, kn, f = (p(R[s + n]) for n in ("hip", "knee", "ankle"))
        a = a * .7 + hips * .3
        ln, co = solid(limb([a, kn, f], LEG, True, .25))
        d = U(f - kn)
        n, c = np.array((-d[1], d[0])), f - d * 15
        co += stroke(f"M{f2(c + n * 18)}Q{f2(c + d * 8)} {f2(c - n * 18)}", 4)
        return ln, co

    def arm(s):
        q = -1 if s == "l" else 1
        a, e, w = (p(R[s + n]) for n in ("sh", "el", "wr"))
        a = a * .78 + neck * .22 + U(hips - neck) * 5
        d = p(R[s + "hand"])
        d = d if np.linalg.norm(d) > 1 else w - e
        near = float(np.clip(1 + (R[s + "wr"][2] - zmid) * .35, 1, 1.18)) * P.scale_hands
        hi, hc = hand(getattr(P, s + "h"), w, d, q, near)
        ln, co = solid(limb([a, e, w], ARM, True, .3))
        wrist = fill([e + (w - e) * .7, w + U(w - e) * 4], [(0, 5.4), (1, 5.0)])
        root = fill([a - U(e - a) * 9, a, a + (e - a) * .30], [(0, 6.4), (.4, 7.2), (1, 6.2)])
        return ln + hi, co + root + wrist + hc

    G, A = {s: leg(s) for s in "lr"}, {s: arm(s) for s in "lr"}
    far, near = sorted("lr", key=lambda s: R[s + "hip"][2] * .5 + R[s + "knee"][2] + R[s + "ankle"][2])
    back = [s for s in "lr" if (R[s + "el"][2] + R[s + "wr"][2]) / 2 < zmid - .045]
    front = sorted((s for s in "lr" if s not in back), key=lambda s: R[s + "wr"][2])
    body = S._d(np.vstack([torso_map(S._torso(-1)), torso_map(S._torso(1))[::-1]]))
    a, kn = p(R[near + "hip"]), p(R[near + "knee"])
    d = U(kn - a)
    n, c = np.array((-d[1], d[0])), a + d * 21
    cut = np.array([c + n * 900, c + n * 900 + d * 900, c - n * 900 + d * 900, c - n * 900])
    cid = f"th{int(abs(c[0]) * 97 + abs(c[1]) * 13)}"
    out = [A[s][0] + A[s][1] for s in back]
    out += [f'<defs><clipPath id="{cid}"><path d="{S._d(cut)}"/></clipPath></defs>', G[far][0], G[near][0], part(body), G[far][1], f'<g clip-path="url(#{cid})">{G[near][0]}</g>', G[near][1]]
    out.append(f'<path d="{body}" fill="{PAPER}"/>')                     # the body closes over the tops of the legs: no seam at the hip
    out.append(stroke(S._d(torso_map(S._quad((-S.WW + 1, S.YW), (0, S.YW + 7), (S.WW - 1, S.YW))), False), 5))
    lap = [s for s in front if s not in _T["hold"]]
    out += [A[s][0] + A[s][1] for s in lap]
    return out, [A[s][0] + A[s][1] for s in front if s in _T["hold"]]


_T = dict(tail=None, hold="")


def ribbon(C, w0=8.5, w1=15.5, pinch=None, line=6):
    """A length of knitted scarf along the points C (its middle line), with a notch in its end and two soft folds."""
    C = np.asarray(C, float)
    u = np.linspace(0, 1, len(C))
    x = np.linspace(0, 1, 40)
    from scipy.interpolate import CubicSpline
    q = CubicSpline(u, C)(x)
    d = np.gradient(q, axis=0)
    d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6)
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    w = w0 + (w1 - w0) * np.clip(x * 1.5, 0, 1) ** .8
    if pinch is not None:                                                 # a hand gathers the cloth
        w = w * (1 - .50 * pinch[1] * np.exp(-((x - pinch[0]) / .10) ** 2))
    a, b = q + n * w[:, None], q - n * w[:, None]
    e = q[-1] - d[-1] * 11
    path = "M" + "L".join(f2(v) for v in a) + "L" + f2(e) + "L" + "L".join(f2(v) for v in b[::-1]) + "Z"
    s = part(path, RED, line)
    for k in (.36, -.30):
        f = q + n * (w * k)[:, None]
        s += stroke("M" + "L".join(f2(v) for v in f[5:35]), 2.4, RED2)
    for j in (31, 34):                                                    # stripes near the end
        k = max(0, 1 - 3.8 / w[j])                                        # they end where the outline begins
        s += stroke(f"M{f2(q[j] + n[j] * w[j] * k)}L{f2(q[j] - n[j] * w[j] * k)}", 2.6, "#f0d9cf")
    return s


class Cloth:
    """The loose end of a scarf as a hanging chain: weight, drag, wind, and a hand that may hold it. Points in drawing units, y down."""

    def __init__(self, anchor, end, hold=None, wind=None, n=10, seg=11.5, fps=60, start=None):
        """anchor(t) -> xy; hold(t) -> (xy, how firmly 0..1, which point); wind(t) -> xy push"""
        self.fps, self.n, self.P = fps, n, []
        a = np.asarray(anchor(0), float)
        x = np.array([a + (i * 1.0, i * seg) for i in range(n)]) if start is None else np.asarray(start, float)
        v, sub = x.copy(), 2
        dt = 1 / fps / sub
        for f in range(-60, int(end * fps) + 3):
            t = max(f, 0) / fps
            a1 = np.asarray(anchor(t), float)
            h = hold(t) if hold else None
            for j in range(sub):
                w = np.asarray(wind(t + j * dt) if wind else (0, 0), float)
                acc = np.array((0, 2300.0)) + w * np.linspace(.3, 1.2, n)[:, None]
                x, v = x + (x - v) * .97 + acc * dt * dt, x
                a0 = a1 if f == -60 else a_ + (a1 - a_) * (j + 1) / sub
                for _ in range(10):
                    x[0], x[1] = a0, x[1] + (a0 + (0, seg) - x[1]) * .10
                    if h and h[1] > 0:
                        x[h[2]] += (np.asarray(h[0]) - x[h[2]]) * h[1]
                    d = x[1:] - x[:-1]
                    L = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
                    c = d * (1 - seg / L) * .5
                    x[:-1] += c
                    x[1:] -= c
                    m = (x[:-2] + x[2:]) / 2 - x[1:-1]                    # cloth does not fold like a string
                    x[1:-1] += m * .06
            a_ = a1
            if f >= 0:
                self.P.append(x.copy())
        self.P = np.array(self.P)

    def at(self, t):
        f = min(max(t * self.fps, 0), len(self.P) - 1.001)
        i = int(f)
        return self.P[i] * (1 - f + i) + self.P[i + 1] * (f - i)


def sable_svg(P, J=None):
    """J may carry tail=(points of the scarf's loose end, (where a hand gathers it, how much)) and hold: the hands drawn over the scarf."""
    J = dict(solve(P)[0] if J is None else J)
    _T["tail"], _T["hold"] = J.pop("tail", None), J.pop("hold", "")
    J.setdefault("moving", True)
    keep, S._moving = S._moving, _limbs
    try:
        s, info = _sable2(P, J)
    finally:
        S._moving = keep
    if _T["tail"] is not None:
        i = s.rfind('<g transform', 0, s.index("M0 0Q50 22 88 8"))        # the drawn tail of the sheet gives way to the cloth
        j = s.index("</g>", i) + 4
        k = s.rfind('<g transform', 0, i)                                 # the wrap round the neck lies over the root of the tail
        s = s[:k] + ribbon(_T["tail"][0], pinch=_T["tail"][1]) + s[k:i] + s[j:]
    return s, info


v2.sable_svg = sable_svg


def held(svg, at, rot=0.0, side=-1, col="#6a3a33", k=1.0, spots=((-27, 0), (-19, 1), (-11, 0)), reachx=(20, 3)):
    """Something in a hand: the thing, with three fingers that come round it from `side`."""
    s = svg
    for y, dx in spots:
        s += part(limb([(side * reachx[0], y + 1), (side * (reachx[1] - dx), y)], [(0, 4.2), (1, 3.9)], True, 1.2), col, 3.6)
    return f'<g transform="translate({at[0]:.1f} {at[1]:.1f}) rotate({rot:.1f}) scale({k})">{s}</g>'


def glove(kind, at, d, flip, k):
    return tuple(q.replace(PAPER, GLOVE) for q in hand(kind, at, d, flip, k))


def reach(a, w, kind="grip"):
    """His sleeve and glove from the shoulder a to the wrist w, for an arm that goes over the table and what stands on it."""
    a, w = np.asarray(a, float), np.asarray(w, float)
    t, v = 12.2 * 1.16, U(w - a)
    n = np.array((-v[1], v[0]))
    e, cut = (a + w) / 2 + n * 5, w - v * 9
    hi, hc = glove(kind, w, v, -1, 1.02)
    ln, co = solid(limb([a, e, cut], [(0, t * 1.12), (.5, t), (1, t * .92)], True, .1), COAT)
    gl = solid(limb([w - v * 20, w + v * 3], [(0, 7 * 1.16), (1, 6.4 * 1.16)], True, .2), GLOVE)
    c0, c1 = cut - v * 13, cut + v
    cuff = part(f"M{f2(c0 - n * t * .98)}L{f2(c0 + n * t * .98)}L{f2(c1 + n * t * 1.02)}L{f2(c1 - n * t * 1.02)}Z", COAT2, 3.4)
    return gl[0] + hi + ln + gl[1] + hc + co + cuff


# his own eyes: narrow, pale, under heavy lids. face -> (how open, tilt of the brow, how far down he looks)
STEEL = {"cold": (.62, 2.5, 0), "suspicious": (.42, 4.5, 0), "determined": (.7, 6, 0), "calm": (.72, .5, 0), "sad": (.8, -3, .7), "worried": (.95, -5, .8)}


def steel(kind, gx, gy):
    o, b, dn = STEEL[kind]
    s = ""
    for q in (-1, 1):
        x, h = q * 14.5, 11 * o
        top = f"M{x - q * 10.5} {-3 + b * .5:.1f}L{x + q * 11} {-3 - b * .5:.1f}"
        s += f'<path d="{top}Q{x + q * 9} {-3 + h * 1.15:.1f} {x} {-3 + h * 1.2:.1f}Q{x - q * 10} {-3 + h:.1f} {x - q * 10.5} {-3 + b * .5:.1f}Z" fill="#fbfaf6" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
        cx, cy = x + gx * 4.6, -3 + h * (.55 + .3 * dn) + gy * 2
        r = min(4.6, h * .56)
        s += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#7f95ad"/><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * .52:.1f}" fill="{INK}"/>'
        s += stroke(top, 5) + stroke(f"M{x - q * 11} {-10.5 + b * .9:.1f}L{x + q * 12} {-11.5 - b * .7:.1f}", 4.6, "#6f6d76")
    return s


def hitman(P, J=None):
    J = solve(P)[0] if J is None else J
    R, k, r, th = _yaw(J, P.view), UNITS * 1.03, 40, 1.16
    p = lambda n: np.array((R[n][0], -R[n][1])) * k
    hips, mid, neck, head = (p(n) for n in ("hips", "mid", "neck", "head"))
    nar, sd = .76 + .24 * abs(cos(radians(P.view))), 1 if P.view >= 0 else -1
    sw, ww, hw = 38 * nar, 31 * nar, 31 * nar
    up = U(neck - mid)
    ac = np.array((-up[1], up[0]))
    ac = ac if ac[0] > 0 else -ac
    zc = (R["neck"][2] + R["hips"][2]) / 2
    fr = ac * sin(radians(P.view)) * sw * .75
    N = lambda a, b: neck + ac * a + fr * np.clip(-b / 60, .1, 1) + up * b

    def arm(s):
        a, e, w = p(s + "sh"), p(s + "el"), p(s + "wr")
        a, q, t = a + U(hips - neck) * 3, 1 if s == "r" else -1, 12.2 * th
        d = R[s + "hand"]
        d = np.array((d[0], -d[1]))
        d = d if np.linalg.norm(d) > .15 else w - e
        cut = e + (w - e) * .93
        hi, hc = glove(getattr(P, s + "h"), w, d, q * (-1 if getattr(P, s + "w")[1] > 1.3 else 1), 1.02)
        ln, co = solid(limb([a, e, cut], [(0, t * 1.12), (.45, t * 1.0), (.55, t), (1, t * .92)], True, .1), COAT)
        gl = solid(limb([e + (w - e) * .8, w + U(w - e) * 3], [(0, 7 * th), (1, 6.4 * th)], True, .2), GLOVE)
        n = np.array((-U(w - e)[1], U(w - e)[0]))
        c0, c1 = cut - U(w - e) * 13, cut + U(w - e) * 1
        cuff = part(f"M{f2(c0 - n * t * .98)}L{f2(c0 + n * t * .98)}L{f2(c1 + n * t * 1.02)}L{f2(c1 - n * t * 1.02)}Z", COAT2, 3.4)
        fold = "".join(stroke(f"M{f2(e + U(a - e) * j - n * t * .8)}q{U(w - a)[0] * 5 + 3:.1f} 4 {n[0] * t * .9:.1f} {n[1] * t * .9:.1f}", 2.4) for j in (6, -7))
        sa = a + (e - a) * .28
        wh = solid(limb([sa, e, cut], [(0, t * 1.08), (.45, t), (.55, t), (1, t * .92)], True, .1), COAT)
        again = wh[0] + gl[0] + hi + gl[1] + hc + wh[1] + f'<path d="{limb([a + (e - a) * .08, sa + (e - a) * .16], [(0, t * 1.08 - 3), (1, t * 1.06 - 2.6)], True, .1)}" fill="{COAT}"/>' + cuff
        return dict(z=(R[s + "wr"][2] + R[s + "el"][2]) / 2, ln=gl[0] + hi + ln, co=gl[1] + hc + co + cuff + fold, again=again)

    def leg(s):
        a, kn, f = p(s + "hip"), p(s + "knee"), p(s + "ankle")
        t, q = 13 * th, 1 if s == "r" else -1
        ln, co = solid(limb([a, kn, f + (0, -2)], [(0, t * 1.2), (.5, t), (1, t * .95)], True, .1), LOW)
        dx = sd * (10 + 18 * abs(sin(radians(P.view)))) if abs(P.view) > 12 else q * 7
        s0, s1 = solid(limb([f + np.array((-dx * .3, 3)), f + np.array((dx, 5))], [(0, 9.4 * th), (1, 8 * th)], True, 1.1), SHOE)
        return ln + s0, co + s1, R[s + "ankle"][2] + R[s + "knee"][2]

    A, G = {s: arm(s) for s in "lr"}, {s: leg(s) for s in "lr"}
    sh = neck - up * 15
    n0, n1, a0, a1 = neck - ac * 11, neck + ac * 11, sh - ac * sw, sh + ac * sw
    m0, m1, h0, h1 = mid - up * 10 - ac * ww, mid - up * 10 + ac * ww, hips - ac * hw, hips + ac * hw
    bl, bc = solid(f"M{f2(n0 + up * 2)}Q{f2(a0 + up * 13)} {f2(a0)}C{f2(a0 - up * 34)} {f2(m0 + up * 26)} {f2(m0)}Q{f2(h0 + up * 22)} {f2(h0)}Q{f2(hips - up * 8)} {f2(h1)}Q{f2(h1 + up * 22)} {f2(m1)}C{f2(m1 + up * 26)} {f2(a1 - up * 34)} {f2(a1)}Q{f2(a1 + up * 13)} {f2(n1 + up * 2)}Z", COAT)
    # the long skirt of the coat, open in front
    kl, kr = p("lknee"), p("rknee")
    low = hips + ((kl + kr) / 2 - hips) * (1.42 if P.ground else 1.02)
    dn = U(low - hips)
    si = np.array((-dn[1], dn[0]))
    si = si if si[0] > 0 else -si
    fl, w0 = abs(np.dot(kr - kl, si)) / 2 + 24, mid - up * 12
    q0, q1, b0, b1 = w0 - ac * ww, w0 + ac * ww, low - si * fl, low + si * fl
    s0, s1 = solid(f"M{f2(q0)}C{f2(q0 - up * 34 - ac * 9)} {f2(b0 - dn * 60)} {f2(b0)}Q{f2(low + dn * 12)} {f2(b1)}C{f2(b1 - dn * 60)} {f2(q1 - up * 34 + ac * 9)} {f2(q1)}Z", COAT)
    skirt = s0 + s1
    for u, v in ((-.55, .5), (.62, .55)):
        skirt += stroke(f"M{f2(w0 + (low - w0) * (1 - v) + ac * ww * u)}Q{f2(w0 + (low - w0) * .7 + si * fl * u * .8)} {f2(low + si * fl * u + dn * 3)}", 3)
    o = fr * .9
    skirt += stroke(f"M{f2(w0 + o)}Q{f2(w0 + (low - w0) * .55 + o)} {f2(low + si * fl * (.10 + .4 * sin(radians(P.view))) + dn * 5)}", 4)
    # shirt, tie, lapels, buttons, belt
    det = part(f"M{f2(N(-11, 2))}L{f2(N(0, -60))}L{f2(N(11, 2))}Z", "#e9e6de", 3.4)
    det += part(f"M{f2(N(-4.5, -4))}L{f2(N(4.5, -4))}L{f2(N(5, -40))}L{f2(N(0, -56))}L{f2(N(-5, -40))}Z", "#232733", 2.6)
    for q in (-1, 1):
        det += part(f"M{f2(N(q * 9, 4))}L{f2(N(q * 25, -13))}L{f2(N(q * 17, -25))}L{f2(N(q * 21, -32))}L{f2(N(q * 1, -72))}L{f2(N(q * 5, -28))}Z", COAT2, 3.6)
        for b in (-82, -97):
            z = N(q * 10, b)
            det += f'<circle cx="{z[0]:.1f}" cy="{z[1]:.1f}" r="3.2" fill="#aab3c4" stroke="{INK}" stroke-width="2"/>'
    det += stroke(f"M{f2(N(1, -72))}L{f2(N(2, -100))}", 3.4)
    w1 = mid - up * 14
    det += part(f"M{f2(w1 - ac * ww * 1.03 + up * 6)}Q{f2(w1 + up)} {f2(w1 + ac * ww * 1.03 + up * 6)}L{f2(w1 + ac * ww * 1.05 - up * 7)}Q{f2(w1 - up * 12)} {f2(w1 - ac * ww * 1.05 - up * 7)}Z", "#2f394e", 3.4)
    z = w1 + fr * .9 - up
    det += f'<rect x="{z[0] - 8:.1f}" y="{z[1] - 8:.1f}" width="16" height="15" rx="2" fill="#aab3c4" stroke="{INK}" stroke-width="3"/>'
    # head
    tn, nod, ti = J["face"]
    look = np.clip(tn + P.view * .8, -55, 55)
    fx, fy = sin(radians(look)) * r * .46, sin(radians(nod)) * r * .5
    rol = degrees(atan2((head - neck)[0], -(head - neck)[1])) * .7 + ti * .4
    kk, m = 1 - abs(look) / 260, 1 if look >= 0 else -1
    beard = f'<path d="M{-r * .95 - fx} {r * .20}Q{-r * .60} {r * .40} {-r * .32} {r * .34}Q0 {r * .27} {r * .32} {r * .34}Q{r * .60} {r * .40} {r * .95 - fx} {r * .20}L{r - fx} {r * 1.1}L{-r - fx} {r * 1.1}Z" fill="#b3b0b2"/>'
    beard += "".join(stroke(f"M{x} {y}l{dx} 4", 1.6, "#7f7d84") for x, y, dx in ((-21, 21, 1), (-14, 31, 1), (-6, 34, 0), (6, 34, 0), (14, 31, -1), (21, 21, -1), (-25, 14, 1), (25, 14, -1), (-1, 32, 0)))
    mo = f"<g transform=\"translate(0 -6)\">{face.mouth(P.mouth, 0, 2)}</g>" if P.mouth not in ("", "smirk") else stroke("M-9 24q8 -2 19 -1", 3.6)
    if P.mouth == "smirk":
        mo = stroke("M-10 25Q4 28 15 17M12 14q5 1 6 5", 3.8)
    scar = stroke("M25 7L17 21", 2.6, "#a85a50") + "".join(stroke(f"M{x} {y}l4.4 2.6", 1.7, "#a85a50") for x, y in ((21.6, 9), (18.4, 14.5)))
    eyes = steel(P.face, np.clip(look / 40, -1, 1), nod / 25) if P.face in STEEL else face.eyes(P.face, 0, 2)
    side = "".join(part(f"M{q * r * .99} {-r * .5}q{q * 4} {r * .35} {-q * 1} {r * .66}l{-q * 7} {-r * .16}v{-r * .46}Z", "#9a9aa3", 3.2) for q in (-1, 1))
    hx = fx * .55
    hat = part(f"M{hx * .4 - r * .98} {-r * .55}C{hx * .3 - r * 1.0} {-r * 1.2} {hx * .3 - r * .86} {-r * 1.72} {hx * .3 - r * .42} {-r * 1.68}Q{hx * .3} {-r * 1.42} {hx * .3 + r * .40} {-r * 1.70}C{hx * .3 + r * .86} {-r * 1.72} {hx * .3 + r * 1.0} {-r * 1.2} {hx * .4 + r * .98} {-r * .55}Z", HAT, 6)
    hat += stroke(f"M{hx * .3 - r * .30} {-r * 1.50}Q{hx * .3 - r * .05} {-r * 1.2} {hx * .3 + r * .02} {-r * 1.05}", 2.6, "#222938")
    hat += part(f"M{hx * .4 - r * 1.0} {-r * .92}Q{hx} {-r * .70} {hx * .4 + r * 1.0} {-r * .92}L{hx * .4 + r * 1.0} {-r * .56}Q{hx} {-r * .34} {hx * .4 - r * 1.0} {-r * .56}Z", "#8d97ab", 3.4)
    hat += part(f"M{hx - r * 1.62} {-r * .70}Q{hx - r * 1.1} {-r * .74} {hx - r * .95} {-r * .66}Q{hx} {-r * .36} {hx + r * .95} {-r * .66}Q{hx + r * 1.1} {-r * .74} {hx + r * 1.62} {-r * .70}Q{hx + r * 1.2} {-r * .22} {hx} {-r * .16}Q{hx - r * 1.2} {-r * .22} {hx - r * 1.62} {-r * .70}Z", "#465270", 5)
    G0 = f'<g transform="translate({f2(head)}) rotate({rol:.1f})">'
    nk = solid(limb([neck - up * 6, neck + (head - neck) * .7], [(0, 10.6), (1, 10)], True, .2), SKIN)
    hd = G0 + f'<defs><clipPath id="hcm"><circle r="{r + 1}"/></clipPath></defs><circle r="{r}" fill="{SKIN}" stroke="{INK}" stroke-width="{LINE}"/><g clip-path="url(#hcm)">'
    hd += f'<g transform="translate({fx * .86:.1f} {fy + 6:.1f}) scale({kk * (1 - .10 * abs(look) / 55):.3f} 1)">{beard}{eyes}{scar}<g transform="scale({m} 1)">{mo}</g></g>'
    hd += f'</g><circle r="{r}" fill="none" stroke="{INK}" stroke-width="{LINE}"/>{side}{hat}</g>'
    # the collar, turned up against the rain, stands in front of the jaw
    col = ""
    for q in (-1, 1):
        g = lambda a, b: neck + ac * (a * q) + fr * .22 + up * b
        col += part(f"M{f2(g(6, -10))}Q{f2(g(15, 3))} {f2(g(21, 24))}L{f2(g(35, 15))}Q{f2(g(34, -6))} {f2(g(22, -18))}Z", COAT2, 4)
    far, near = sorted("lr", key=lambda s: G[s][2])
    beh = [s for s in "lr" if A[s]["z"] < zc - .045]
    fro = [s for s in "lr" if s not in beh]
    over = [s for s in fro if R[s + "wr"][2] > zc + .12]
    out = [A[s]["ln"] + A[s]["co"] for s in beh] + [G[far][0], G[far][1], G[near][0], G[near][1], nk[0], nk[1]] + [A[s]["ln"] for s in fro] + [bl, bc, skirt] + [A[s]["co"] for s in fro] + [det, hd, col] + [A[s]["again"] for s in over]
    return "".join(out), dict(head=head, neck=neck, hips=hips, lwr=p("lwr"), rwr=p("rwr"), fx=fx)


def figure(who, P, extra="", J=None):
    if who in ("prop", "rain", "pane"):                                   # nothing but what is handed over as svg
        return "", {}
    return hitman(P, J) if who == "hitman" else _figure2(who, P, extra, J)


v2.figure = figure

# ── things that move, drawn in the same line; (0, 0) is where they touch the table ──


def cup(band="#c8323c", side=1, level=1.0):
    """A thick diner mug. band: whose it is. level: how much coffee is left."""
    s = stroke(f"M{side * 17} -27C{side * 35} -30 {side * 35} -8 {side * 15} -9", 11.5) + stroke(f"M{side * 17} -27C{side * 35} -30 {side * 35} -8 {side * 15} -9", 5.6, "#f1eee7")
    s += part("M-19 -36C-19 -20 -18 -10 -14 -2Q0 4 14 -2C18 -10 19 -20 19 -36Z", "#f1eee7", 4)
    s += f'<path d="M-18.2 -24Q0 -17.5 18.2 -24L17 -15.5Q0 -9 -17 -15.5Z" fill="{band}"/>'
    s += f'<path d="M-15 -32C-15 -20 -14 -11 -11.5 -5" fill="none" stroke="#fff" stroke-width="3" opacity=".8" stroke-linecap="round"/>'
    s += f'<ellipse cx="0" cy="-36" rx="19" ry="6.4" fill="#fbf9f4" stroke="{INK}" stroke-width="3.6"/><ellipse cx="0" cy="-35.4" rx="15.4" ry="4.4" fill="#b9b4a8"/>'
    s += f'<ellipse cx="0" cy="{-35.2 + (1 - level) * 1.8:.1f}" rx="{5 + 10 * level:.1f}" ry="{1.4 + 2.8 * level:.1f}" fill="#3a2016"/>'
    return s + f'<ellipse cx="-5" cy="-36.2" rx="5" ry="1.1" fill="#a9744f" opacity="{.8 * max(level * 2 - 1, 0):.2f}"/>'


def steam(t, seed=0, k=1.0):
    """Three soft ribbons that rise, bend and thin out. They come from many faint round puffs, so nothing has an edge."""
    s = '<defs><radialGradient id="st"><stop offset="0" stop-color="#eef2f6" stop-opacity="1"/><stop offset="1" stop-color="#eef2f6" stop-opacity="0"/></radialGradient></defs>'
    for j in range(3):
        for i in range(26):
            u = ((i / 26 + t * .34 + j * .37 + seed * .21) % 1)
            x = (j - 1) * 6 * (1 - u * .3) + sin(u * 6.2 + t * 1.5 + j * 2.1 + seed) * (2 + 17 * u) + sin(u * 13 - t * 2.1 + j) * 4 * u
            a = .20 * k * min(u * 8, 1) * (1 - u) ** 1.3
            s += f'<ellipse cx="{x:.1f}" cy="{-40 - u * 118:.1f}" rx="{4 + 11 * u:.1f}" ry="{8 + 13 * u:.1f}" fill="url(#st)" opacity="{a:.3f}"/>'
    return s


def gun(flat=.62):
    """His silenced pistol, lying on its side with the grip towards him (left)."""
    s = part("M-52 -30H22V-13H-20L-24 -8H-31L-39 21Q-41 25 -46 24L-60 20Q-64 18 -62 14L-52 -12Z", "#5a6270", 4)
    s += part("M-54 -33H22V-20H-56Q-58 -28 -54 -33Z", "#79828f", 3.6) + part("M22 -31H74Q77 -31 77 -28V-20Q77 -17 74 -17H22Z", "#474e5b", 4)
    s += stroke("M-23 -12C-22 0 -10 1 -8 -13", 3.8) + stroke("M-18 -13l-1 8", 3) + "".join(stroke(f"M{x} -30v8", 2.2) for x in (-48, -43, -38, -33))
    s += part("M-49 -8L-34 -8L-42 16L-56 13Z", "#3b3134", 2.6) + stroke("M28 -28H70", 2.4, "#8a93a0") + stroke("M-28 -30H14", 2.2, "#b4bcc8")
    return f'<g transform="scale(1 {flat}) translate(0 -18)">{s}</g>'


def case(lid=1.0):
    """An open steel case full of money, facing the camera."""
    y = -52 - 81 * lid
    s = part(f"M-84 -52L-78 {y + 5:.1f}Q-77 {y:.1f} -72 {y:.1f}H72Q77 {y:.1f} 78 {y + 5:.1f}L84 -52Z", "#8a94a3", 5) + (part(f"M-74 -57L-69 {y + 11:.1f}H69L74 -57Z", "#3c4356", 3) if lid > .3 else "") if lid else ""
    if lid == 0:
        s = part("M-86 -58H86V-6Q86 -2 82 -2H-82Q-86 -2 -86 -6Z", "#a7b0bd", 5) + stroke("M-86 -32H86", 3.4)
        s += "".join(part(f"M{x} -40h18v16h-18Z", "#d7dce3", 3) for x in (-62, 44)) + stroke("M-20 -25V-14H20V-25", 6)
        return s + stroke("M-78 -52H70", 3, "#e2e7ee")
    s += part("M-88 -52H88V-8Q88 -2 82 -2H-82Q-88 -2 -88 -8Z", "#a7b0bd", 5) + part("M-79 -52L-74 -70H74L79 -52Z", "#2f3547", 3)
    for r in range(2):
        for i in range(5):
            x, y = -70 + i * 28.5 + r * 1.0, -76 + r * 9
            s += part(f"M{x} {y}h25l2 14h-29Z", "#7fae86", 2.6) + f'<path d="M{x + 9} {y}h8l.6 14h-9.4Z" fill="#ece7d6"/>'
    return s + "".join(part(f"M{x} -40h18v14h-18Z", "#d7dce3", 3) for x in (-62, 44)) + stroke("M-20 -25V-14H20V-25", 6)


def drops(t, seed=1, n=230, w=400, h=560):
    """Rain in the street: long thin streaks, three depths."""
    R = np.random.default_rng(seed)
    X, Z, D, F = R.uniform(-w, w, n), R.uniform(0, 1, n), R.integers(0, 3, n), R.uniform(.85, 1.15, n)
    s = ""
    for x, z, d, f in zip(X, Z, D, F):
        L, v = (13, 20, 30)[d], (1.5, 2.0, 2.7)[d]
        y = -h + ((z + t * v * f) % 1) * (h + 60)
        s += f"M{x - y * .05:.1f} {y:.1f}l{-L * .05:.1f} {L}"
    return f'<path d="{s}" stroke="#b9cbe6" stroke-width="1.0" stroke-linecap="round" opacity=".42" fill="none"/>'


def pane(t, seed=3, n=150, w=330, h=390):
    """Drops that sit and run on the window itself. They bend the light, so each has a dark rim above and a bright one below."""
    R = np.random.default_rng(seed)
    s = ""
    for i in range(n):
        x, y, r = R.uniform(-w, w), -R.uniform(4, h), R.uniform(.7, 2.4) ** 1.25
        if i % 9 == 0:
            y = -h + ((R.uniform() + t * R.uniform(.03, .10)) % 1) * h
            x += sin(y * .05 + i) * 3
            s += f'<path d="M{x:.1f} {y:.1f}q{sin(i) * 3:.1f} -22 {sin(i * 2) * 2:.1f} {-R.uniform(30, 70):.0f}" stroke="#cfe0f5" stroke-width="1.6" opacity=".22" fill="none" stroke-linecap="round"/>'
            r = 2.8
        s += f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r:.1f}" ry="{r * 1.25:.1f}" fill="#0c1420" opacity=".38"/><ellipse cx="{x:.1f}" cy="{y + r * .45:.1f}" rx="{r * .62:.1f}" ry="{r * .5:.1f}" fill="#e6f1ff" opacity=".55"/>'
    return s


def card(flip=1.0, lay=1.0):
    """The order: a box for a photograph with nobody in it, a line for a name with nothing on it. On the back: the one rule.
    flip: 1 front, -1 back, between: turning. lay: 1 held up, .15 lying flat. (0, 0) is the middle."""
    F = 'font-family="DejaVu Sans Mono" font-weight="bold" text-anchor="middle"'
    s = part("M-48 -66H48V66H-48Z", "#efece2", 4)
    if flip >= 0:
        s += part("M-32 -54H32V14H-32Z", "#c3c9d2", 3) + f'<path d="M-24 14C-24 -8 -12 -10 -8 -14A15 16 0 1 1 8 -14C12 -10 24 -8 24 14Z" fill="#8d95a3"/>'
        s += f'<text x="0" y="-14" font-size="34" fill="#efece2" {F}>?</text><text x="-17" y="36" font-size="13" fill="{INK}" {F}>NAME</text>' + stroke("M4 37H38", 2.6) + stroke("M-38 53H38", 2.6)
    else:
        s += stroke("M-36 -52H36M-36 52H36", 3, "#b3261e") + f'<text x="0" y="-8" font-size="24" fill="#b3261e" {F}>TRUST</text><text x="0" y="24" font-size="19.5" fill="#b3261e" {F}>NOBODY</text>'
    return f'<g transform="scale({max(abs(flip), .04):.3f} {lay:.3f})">{s}</g>'


def wrap(neck, k=1.0):
    """The same red scarf round another neck."""
    x, y = neck
    return part(f"M{x - 24 * k:.1f} {y - 13 * k:.1f}Q{x:.1f} {y + 3 * k:.1f} {x + 24 * k:.1f} {y - 13 * k:.1f}L{x + 27 * k:.1f} {y + 8 * k:.1f}Q{x:.1f} {y + 27 * k:.1f} {x - 27 * k:.1f} {y + 8 * k:.1f}Z", RED, 6) + stroke(f"M{x - 20 * k:.1f} {y:.1f}Q{x:.1f} {y + 14 * k:.1f} {x + 20 * k:.1f} {y:.1f}", 2.4, RED2)
