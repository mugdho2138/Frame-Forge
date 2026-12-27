"""Sable drawn from his skeleton: an outline person with flared trousers, real hands and a red scarf.

draw() returns a premultiplied RGBA card for world.Sheet (its size HIGH, its ground line FOOT).
"""
import io
from dataclasses import replace
from math import sin, cos, radians, atan2, degrees
import numpy as np, cv2, cairosvg
from PIL import Image
from stickman.sable import face
from stickman.sable.bones import Pose, solve, HEAD_R, MAX_HEAD

INK = "#17151a"; PAPER = "#e9e4da"; RED = "#c9402c"; LINE = 7.0
UNITS = 303.0; W, H, BASE, PX = 760, 760, 700, 2.6
HIGH, FOOT = H / UNITS, (H - BASE) / UNITS


def _curve(p, n=14):
    p = np.asarray(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    for i in range(1, len(q) - 2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]; a, b, c, d = q[i - 1:i + 3]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out + [p[-1:]])


def _d(pts, close=True): return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + ("Z" if close else "")


def limb(pts, widths, cap0=True, cap1=.6):
    """Outline round a jointed limb. pts: joints; widths: half thickness at points spread along it (position, width)."""
    pts = [np.asarray(p, float) for p in pts]
    dense = [pts[0]]                       # keep the joint crisp: extra points close on both sides of it
    for a, j, b in zip(pts[:-2], pts[1:-1], pts[2:]):
        dense += [a * .5 + j * .5, j * .86 + a * .14, j, j * .86 + b * .14]
    dense += [(dense[-1] + pts[-1]) / 2, pts[-1]] if len(pts) > 2 else [(pts[0] + pts[-1]) / 2, pts[-1]]
    c = _curve(dense, 7); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); u = L / max(L[-1], 1e-6)
    pos, val = zip(*widths); w = np.interp(u, pos, val)
    d = np.gradient(c, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); n = np.stack([-d[:, 1], d[:, 0]], 1)
    a, b = c + n * w[:, None], c - n * w[:, None]
    e = c[-1] + d[-1] * w[-1] * cap1; s = c[0] - d[0] * w[0] * .9
    path = _d(a, False) + f"Q{e[0]:.1f} {e[1]:.1f} {b[-1][0]:.1f} {b[-1][1]:.1f}L" + "L".join(f"{x:.1f} {y:.1f}" for x, y in b[::-1])
    return path + (f"Q{s[0]:.1f} {s[1]:.1f} {a[0][0]:.1f} {a[0][1]:.1f}Z" if cap0 else "")


def part(d, fill=None, w=LINE, open_=False):
    """A filled shape with its line. An open path keeps no line across the joint where it leaves the body."""
    return f'<path d="{d}" fill="{fill or PAPER}" stroke="{INK}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'
def stroke(d, w=4.4, c=INK): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def union(ds, fill=None):
    fill = fill or PAPER
    return "".join(f'<path d="{d}" fill="{INK}" stroke="{INK}" stroke-width="{LINE*2}" stroke-linejoin="round"/>' for d in ds) + "".join(f'<path d="{d}" fill="{fill}"/>' for d in ds)


# ── hands: fingers as (root x, root y, tip x, tip y, thickness); the wrist is at 0,0, the hand points down +y, thumb on -x
def _f(*f): return f
HANDS = {
    "relax": dict(palm=(14, 12), fingers=[(5, 17, 8, 30, 6.5), (0, 20, 2, 35, 6.5), (-5, 19, -5, 34, 6.5)], thumb=(-9, 7, -13, 22, 7)),
    "open":  dict(palm=(14, 13), fingers=[(8, 18, 19, 36, 6.2), (3, 21, 8, 43, 6.2), (-3, 21, -3, 44, 6.2), (-8, 19, -13, 39, 6.2)], thumb=(-10, 8, -26, 20, 7)),
    "flat":  dict(palm=(13, 13), fingers=[(5, 19, 6, 40, 7), (0, 21, 0, 44, 7), (-5, 20, -6, 41, 7)], thumb=(-9, 7, -15, 24, 7)),
    "fist":  dict(palm=(16, 15), fingers=[], thumb=(-9, 9, 4, 20, 8), knuckles=True),
    "grip":  dict(palm=(15, 14), fingers=[(6, 16, -8, 20, 8), (7, 8, -8, 12, 8)], thumb=(-10, 4, -6, 24, 8)),
    "point": dict(palm=(14, 13), fingers=[(-4, 17, -6, 47, 7)], thumb=(-9, 7, 1, 19, 7.5), knuckles=True),
    "peace": dict(palm=(14, 13), fingers=[(3, 18, 12, 46, 7), (-5, 18, -10, 46, 7)], thumb=(-9, 8, 4, 18, 7.5), knuckles=True),
    "thumb": dict(palm=(15, 14), fingers=[], thumb=(-9, 9, -31, 10, 8.5), knuckles=True),
    "claw":  dict(palm=(14, 13), fingers=[(8, 17, 20, 30, 6.2), (3, 20, 10, 37, 6.2), (-3, 20, -1, 39, 6.2), (-8, 18, -10, 34, 6.2)], thumb=(-10, 8, -23, 22, 7)),
}


def solid(q, fill=None, cap="round"):
    """A shape as two layers: (its line, its colour). Draw every line first and every colour after, and shapes that
    touch become one outline, with no line where they join."""
    return (f'<path d="{q}" fill="{INK}" stroke="{INK}" stroke-width="{LINE*2}" stroke-linecap="{cap}" stroke-linejoin="round"/>',
            f'<path d="{q}" fill="{fill or PAPER}"/>')


def hand(kind, at, direction, flip, k=1.0):
    """-> (line layer, colour layer with the finger lines)"""
    h = HANDS[kind]; ang = degrees(atan2(direction[1], direction[0])) - 90; pw, ph = h["palm"]
    g = lambda body: f'<g transform="translate({at[0]:.1f} {at[1]:.1f}) rotate({ang:.1f}) scale({flip*k*.9} {k*.9})">{body}</g>'
    if kind == "relax":                    # the hand of the character sheet: a closed mitten with one thumb line
        ink, col = solid("M-8 -2C-15 6 -16 31 0 31C16 31 15 6 8 -2Z")
        return g(ink), g(col + stroke("M-3 14q3 9 10 10", 4))
    def cap(f): x0, y0, x1, y1, t = f; return limb([(x0, y0), (x1, y1)], [(0, t * .62), (1, t * .52)], True, 1.2)
    palm = f"M-8 -2Q{-pw} 6 {-pw*.8} {ph+5}Q-6 {ph+11} 1 {ph+9}Q9 {ph+10} {pw*.8} {ph+4}Q{pw} 7 8 -2Z"
    parts = [solid(q) for q in [palm] + [cap(f) for f in h["fingers"]] + [cap(h["thumb"])]]
    lines = ""
    if kind == "grip":
        lines = "".join(part(cap(f), w=4.4) for f in h["fingers"]) + part(cap(h["thumb"]), w=4.4)
    else:                                  # palm and fingers share one outline, like the sheet's mitten
        near_ = sorted(h["fingers"])
        for p_, q_ in zip(near_, near_[1:]):
            if kind in ("open", "flat", "claw"):
                x0, y0, x1, y1 = (p_[0] + q_[0]) / 2, (p_[1] + q_[1]) / 2, (p_[2] + q_[2]) / 2, (p_[3] + q_[3]) / 2
                lines += stroke(f"M{x0:.1f} {y0+2:.1f}L{x0*.35+x1*.65:.1f} {y0*.35+y1*.65:.1f}", 2.6)
        if h.get("knuckles"): lines += stroke(f"M-6 {ph+1}q1 5 -1 8M1 {ph+1}q1 6 0 9", 2.8)
        t = h["thumb"]; lines += stroke(f"M{t[0]+3} {t[1]+2}q2 7 {(t[2]-t[0])*.5+3:.0f} {(t[3]-t[1])*.6:.0f}", 3)
    return g("".join(p[0] for p in parts)), g("".join(p[1] for p in parts) + lines)


# ── the model: the outline of the approved character sheet, point for point. Poses bend THIS drawing; nothing redraws it.
YS, YW, YC, HY, R_HEAD, SW, WW, HIP, FX, FL = -440, -305, -262, -492, 40, 36, 19, 23, 56, 34
HIPS0, MID0, NECK0 = (0, -281), (0, -357), (0, -433)


def _bez(a, b, c, d, n=16):
    t = np.linspace(0, 1, n)[1:, None]; a, b, c, d = (np.array(q, float) for q in (a, b, c, d))
    return (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d
def _quad(a, b, c, n=12):
    a, b, c = (np.array(q, float) for q in (a, b, c)); return _bez(a, a + (b - a) * 2 / 3, c + (b - c) * 2 / 3, c, n)
def _path(start, *segs):
    out = [np.array([start], float)]; at = start
    for g in segs:
        out.append(_bez(at, *g) if len(g) == 3 else _quad(at, *g) if len(g) == 2 else np.linspace(at, g[0], 8)[1:]); at = g[-1]
    return np.vstack(out)


def _torso(k):
    """One side of the chest and waist, from the neck down. k: -1 left of the picture, 1 right."""
    return _path((k * 9, YS), ((k * SW * .6, YS), (k * SW, YS + 2), (k * SW, YS + 16)), ((k * (SW - 8), YS + 50), (k * WW, YW - 40), (k * WW, YW)),
                 ((k * HIP, YW + 12), (k * HIP, YW + 32)))
def _leg_out(k):
    return _path((k * HIP, YW + 32), ((k * (HIP + 2), YW + 70), (k * (FX - FL * .25), YC + 40), (k * (FX + FL), -8)))
def _hem(k):
    return _path((k * (FX + FL), -8), ((k * (FX + FL * .2), 8), (k * (FX - FL * .75), -4)))
def _leg_in(k):                                                       # from the hem up to the crotch
    return _path((k * (FX - FL * .75), -4), ((k * (FX - FL * .1), YC + 60), (k * 8, YC + 20), (0, YC)))
def _cuff(k):
    return _path((k * (FX + FL * .45), -30), ((k * FX, -20), (k * (FX - FL * .45), -28)))


def _arm(k, fist=True):
    out, f, w = 24, 15, SW + 24
    wx, wy = k * w, YW + 28
    a = _path((k * (SW - 4), YS + 6), ((k * (SW + 16), YS + 14), (k * (SW + 10), YS + 62), (k * (SW + out * .55 + 8), YS + 84)), ((wx + k * 6, wy - 34), (wx + k * 8, wy)))
    if fist:
        h = _path((wx + k * 8, wy), ((wx + k * (f + 6), wy + 6), (wx + k * f, wy + f * 2.1), (wx, wy + f * 2)), ((wx - k * f, wy + f * 2.1), (wx - k * f, wy + 8), (wx - k * 9, wy)))
    else:
        h = _path((wx + k * 8, wy), ((wx - k * 9, wy),))
    b = _path((wx - k * 9, wy), ((wx - k * 14, wy - 34), (k * (SW + out * .45 - 12), YS + 84)), ((k * (SW - 8), YS + 62), (k * (SW - 10), YS + 52), (k * (SW - 12), YS + 40)))
    return a, h[1:], b[1:]


def _uv(pts, a, b):
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; n = np.array((-d[1], d[0])); q = pts - a
    return q @ d / L, q @ n


def _skin(u, v, A, M, B):
    """Lays (how far along, how far to the side) onto a bent bone A-M-B. The bend is rounded over a short stretch."""
    A, M, B = (np.asarray(q, float) for q in (A, M, B)); d1, d2 = M - A, B - M
    L1, L2 = max(np.linalg.norm(d1), 1e-6), max(np.linalg.norm(d2), 1e-6); t1, t2 = d1 / L1, d2 / L2
    L = L1 + L2; m = L1 / L; x = u * L; w = np.clip((x - L1) / (L * .22) + .5, 0, 1); w = (w * w * (3 - 2 * w))[:, None]
    # keep the joint where it is: points before it run on the first bone, after it on the second
    t = t1 * (1 - w) + t2 * w; t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-6)
    r = .11 * L; c = np.where((u <= m)[:, None], A + t1 * x[:, None], M + t2 * (x - L1)[:, None])
    near = np.abs(x - L1) < r
    if near.any():
        s = ((x[near] - (L1 - r)) / (2 * r))[:, None]; p0, p2 = M - t1 * r, M + t2 * r
        c[near] = (1 - s) ** 2 * p0 + 2 * (1 - s) * s * M + s * s * p2
        t[near] = (1 - s) * t1 + s * t2; t[near] /= np.maximum(np.linalg.norm(t[near], axis=1, keepdims=True), 1e-6)
    n = np.stack([-t[:, 1], t[:, 0]], 1)
    return c + n * v[:, None]


def _yaw(J, view):
    c, s = cos(radians(view)), sin(radians(view))
    def f(p): return np.array((p[0] * c + p[2] * s, p[1], -p[0] * s + p[2] * c))
    return {k: (v if k in ("face", "moving") else f(v)) for k, v in J.items()}


def _moving(P, R, p, torso_map, zmid):
    """The body while he moves: every leg and arm is its own soft tube, far ones behind the body, near ones in front,
    joined to the body with no line at the hip or the shoulder."""
    def widths(w): return [(t, v - LINE / 2) for t, v in w]
    LEG = widths([(0, 14), (.15, 13), (.5, 10), (.75, 15), (1, 25)]); ARM = widths([(0, 11), (.3, 9), (.55, 10.5), (.75, 9.6), (1, 8.4)])
    def unit(v): return v / max(np.linalg.norm(v), 1e-6)
    def fill(pts, w): return f'<path d="{limb(pts, w, True, .5)}" fill="{PAPER}"/>'
    def leg(s):
        a, kn, f = (p(R[s + n]) for n in ("hip", "knee", "ankle"))
        line, col = solid(limb([a, kn, f], LEG, True, .25))
        d = unit(f - kn); n = np.array((-d[1], d[0])); c = f - d * 16; h = 19
        cuff = stroke(f"M{(c + n * h)[0]:.1f} {(c + n * h)[1]:.1f}Q{(c + d * 8)[0]:.1f} {(c + d * 8)[1]:.1f} {(c - n * h)[0]:.1f} {(c - n * h)[1]:.1f}", 4)
        root = fill([a - unit(kn - a) * 17, a, a + (kn - a) * .34], [(0, 8), (.35, 9.6), (1, 8)])
        return line, col + cuff, root
    def arm(s):
        k = -1 if s == "l" else 1; a, e, w = (p(R[s + n]) for n in ("sh", "el", "wr")); neck = p(R["neck"]); hips = p(R["hips"])
        a = a * .8 + neck * .2 + unit(hips - neck) * 4
        line, col = solid(limb([a, e, w], ARM, True, .3))
        d = p(R[s + "hand"]); d = d if np.linalg.norm(d) > 1 else w - e
        kind = getattr(P, s + "h"); hi, hc = hand(kind, w, d, k, P.scale_hands)
        end = fill([e + (w - e) * .6, w + unit(w - e) * 3], [(0, 5.2), (1, 4.6)])
        root = fill([a - unit(e - a) * 8, a, a + (e - a) * .3], [(0, 6), (.4, 6.8), (1, 5.8)])
        fore = solid(limb([e + (w - e) * .25, w], widths([(0, 10), (1, 8.4)]), True, .3))
        return dict(back=line + col + hi + end + hc, line=line, col=col + root + hi + end + hc, again=fore[0] + fore[1] + hi + end + hc)
    legs = {s: leg(s) for s in "lr"}; arms = {s: arm(s) for s in "lr"}
    far, near = sorted("lr", key=lambda s: R[s + "hip"][2] * .5 + R[s + "knee"][2] + R[s + "ankle"][2])
    behind = [s for s in "lr" if (R[s + "el"][2] + R[s + "wr"][2]) / 2 < zmid - .045]
    body = _d(np.vstack([torso_map(_torso(-1)), torso_map(_torso(1))[::-1]]))
    out = [arms[s]["back"] for s in behind]
    # both leg outlines lie under the body, so none runs across the hip; the near leg's outline is drawn again from
    # a little way down the thigh, so the two legs still read apart where they cross
    a, kn = (p(R[near + n]) for n in ("hip", "knee")); d = unit(kn - a); n = np.array((-d[1], d[0])); c = a + (kn - a) * .3
    cid = f"thigh{int(abs(c[0]) * 97 + abs(c[1]) * 13)}"
    cut = [c + n * 900, c + n * 900 + d * 900, c - n * 900 + d * 900, c - n * 900]
    out += [f'<defs><clipPath id="{cid}"><path d="{_d(np.array(cut))}"/></clipPath></defs>']
    out += [legs[far][0], legs[near][0], part(body), legs[far][1], f'<g clip-path="url(#{cid})">{legs[near][0]}</g>', legs[near][1]]
    out.append(stroke(_d(torso_map(_quad((-WW + 1, YW), (0, YW + 7), (WW - 1, YW))), False), 5))
    for s in "lr":
        if s not in behind: out += [arms[s]["line"], arms[s]["col"]]
    head = p(R["head"])
    over = [arms[s]["again"] for s in "lr" if s not in behind and np.linalg.norm(p(R[s + "wr"]) - head) < R_HEAD + 45]
    return out, over


def svg(P: Pose, J=None):
    if J is None: J, _ = solve(P)
    view = max(-75, min(75, P.view)); R = _yaw(J, view)
    p = lambda v: np.array((v[0] * UNITS, -v[1] * UNITS))
    hips, mid, neck, head = (p(R[k]) for k in ("hips", "mid", "neck", "head"))
    thin = abs(cos(radians(view))); narrow = 1 - .3 * (1 - thin)          # turned, the chest shows less of its width
    zmid = (R["neck"][2] + R["hips"][2]) / 2
    sgn = dict(l=-1, r=1)


    def torso_map(pts):
        u, v = _uv(pts, HIPS0, NECK0); return _skin(u, v * narrow, hips, mid, neck)

    def leg(s):
        k = sgn[s]; a, kn, f = (p(R[s + n]) for n in ("hip", "knee", "ankle"))
        a0, b0 = (k * 16, -281), (k * FX * 1.04, -12)
        def put(pts):
            u, v = _uv(pts, a0, b0)
            if thin < .95:                                                # from the side both edges flare alike
                even = np.interp(u, [0, .15, .5, .75, 1.0, 1.2], [14, 13, 10, 17, 28, 30])
                v = v * thin + np.sign(v) * even * (1 - thin)
            down = -(neck - hips) / max(np.linalg.norm(neck - hips), 1e-6)
            straight = np.dot(kn - a, down) / max(np.linalg.norm(kn - a), 1e-6)
            join = np.clip(1 - u / .18, 0, 1)[:, None] * np.clip((straight - .85) / .12, 0, 1)    # a leg hanging under him grows out of the body
            return _skin(u, v, a, kn, f) * (1 - join) + torso_map(pts) * join
        return put(_leg_out(k)), put(_hem(k)), put(_leg_in(k)), put(_cuff(k))

    def arm(s):
        k = sgn[s]; a, e, w = (p(R[s + n]) for n in ("sh", "el", "wr")); kind = getattr(P, s + "h")
        a0, b0 = (k * 37, -424), (k * (SW + 24), YW + 28)
        hd = R[s + "hand"]; hd = np.array((hd[0], -hd[1]))
        if np.linalg.norm(hd) < .15: hd = w - e
        near = float(np.clip(1 + (R[s + "wr"][2] - zmid) * .9, .9, 1.45))          # nearer is bigger
        parts = _arm(k, fist=kind == "relax"); n0 = len(parts[0]); n1 = n0 + len(parts[1])
        u1, u2 = e - a, w - e
        bend = np.dot(u1, u2) / max(np.linalg.norm(u1) * np.linalg.norm(u2), 1e-6)
        hanging = w[1] - a[1] > 100 and abs(w[0] - a[0]) < 110 and bend > .9
        if not hanging:                                                    # raised or bent: one smooth tube, the sheet's widths
            d = [(0, 11), (.3, 9), (.55, 10.5), (.75, 9.6), (1, 8.4)]
            a = a + (neck - hips) / max(np.linalg.norm(neck - hips), 1e-6) * 3 + ((neck - a) * (1, 0)) * .16   # rooted inside the shoulder
            inset = lambda wd: [(t, v - LINE / 2) for t, v in wd]           # the line sits half in, half out, like the body's
            whole = solid(limb([a, e, w], inset(d), False, .3)); whole_from = a
            # the forearm gets its own line only where it lies across the chest or across its own upper arm
            up_ = (neck - hips) / max(np.linalg.norm(neck - hips), 1e-6); side_n = np.array((-up_[1], up_[0]))
            def on_chest(q): return abs(np.dot(q - hips, side_n)) < 30 and -10 < np.dot(q - hips, up_) < np.linalg.norm(neck - hips)
            crosses = bend < -.1 or any(on_chest(e + (w - e) * t) for t in (.4, .6, .8, 1.0))
            # one smooth shoulder: a curve from beside the neck onto the top of the upper arm
            v_ = (e - whole_from) / max(np.linalg.norm(e - whole_from), 1e-6); nv = np.array((-v_[1], v_[0]))
            if np.dot(nv, (k, -1.2)) < 0: nv = -nv
            p0 = torso_map(np.array([(k * 17.0, YS + 1.2)]))[0]
            q0 = whole_from + v_ * np.linalg.norm(e - whole_from) * .42; p1 = q0 + nv * 9.7
            c_ = whole_from + nv * 11
            curve = f"M{p0[0]:.1f} {p0[1]:.1f}Q{c_[0]:.1f} {c_[1]:.1f} {p1[0]:.1f} {p1[1]:.1f}"
            cap_ = ("", f'<path d="{curve}L{q0[0]:.1f} {q0[1]:.1f}L{whole_from[0]:.1f} {whole_from[1]:.1f}Z" fill="{PAPER}"/>' + stroke(curve, LINE))
            whole = (whole[0] + cap_[0], whole[1] + cap_[1])
            # forearm pieces drawn again over the body: only long side lines and plain colour, no closed ends that could show
            f_ = (w - e) / max(np.linalg.norm(w - e), 1e-6); n_ = np.array((-f_[1], f_[0]))
            def band(t0, t1, h0, h1):
                A, B = e + (w - e) * t0, e + (w - e) * t1
                q = [A + n_ * h0, B + n_ * h1, B - n_ * h1, A - n_ * h0]
                return f'<path d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in q)}Z" fill="{PAPER}"/>'
            def sides(t0, h0, h1):
                A = e + (w - e) * t0
                return "".join(stroke(f"M{(A + n_ * h0 * g)[0]:.1f} {(A + n_ * h0 * g)[1]:.1f}L{(w + n_ * h1 * g)[0]:.1f} {(w + n_ * h1 * g)[1]:.1f}", LINE) for g in (1, -1))
            end = band(.78, 1.04, 5.2, 4.7)                                  # takes the hand's line off the wrist
            fore = sides(.6, 9.4, 8.4) + band(.55, 1.0, 5.7, 4.9) if crosses else ""
            if kind == "relax": hi, hc = hand(kind, w, hd, k, near)
            else:
                flip = k * (-1 if getattr(P, s + "w")[1] > 1.3 else 1)
                hi, hc = hand(kind, w, hd, -flip if kind == "thumb" else flip, P.scale_hands * near)
            # under the body: the arm's line. Over the body: its colour alone, so the shoulder has no border.
            return whole[0], whole[1], hi + fore + end + hc
        pts = np.vstack(parts); u, v = _uv(pts, a0, b0)
        v = v * np.where(u > .8, near, 1.0)
        q = _skin(u, v, a, e, w)
        root = np.clip(1 - u / .2, 0, 1)[:, None]                          # the root of the arm belongs to the body
        root[n1:] = np.clip(1 - u[n1:] / .3, 0, 1)[:, None]
        q = q * (1 - root) + torso_map(pts) * root
        art = part(_d(q, False), w=LINE)
        if kind == "relax":
            thumb = _path((k * (SW + 24) - k * 3, YW + 28 + 13.5), ((k * (SW + 24), YW + 28 + 22.5), (k * (SW + 24) + k * 6, YW + 28 + 24)))
            tu, tv = _uv(thumb, a0, b0); art += stroke(_d(_skin(tu, tv * near, a, e, w), False), 4)
            return "", "", art
        flip = k * (-1 if getattr(P, s + "w")[1] > 1.3 else 1)
        if kind == "thumb": flip = -flip
        hi, hc = hand(kind, w, hd, flip, P.scale_hands * near)
        return "", "", hi + art + hc

    moving = "moving" in J
    if moving:
        out, over = _moving(P, R, p, torso_map, zmid)
    else:
        legs = {s: leg(s) for s in "lr"}
        order = sorted("lr", key=lambda s: R[s + "ankle"][2] + R[s + "knee"][2]); far, near_leg = order
        behind = [s for s in "lr" if (R[s + "el"][2] + R[s + "wr"][2]) / 2 < zmid - .045]
        arms = {s: arm(s) for s in "lr"}
        out = ["".join(arms[s]) for s in behind]
        # one outline for chest, waist and both legs, exactly as on the sheet
        lo, lh, li, _ = legs["l"]; ro, rh, ri, _ = legs["r"]
        body = np.vstack([torso_map(_torso(-1)), lo, lh, li, ri[::-1], rh[::-1], ro[::-1], torso_map(_torso(1))[::-1]])
        out += [arms[s][0] for s in "lr" if s not in behind]
        out.append(part(_d(body)))
        # a bent or turned leg folds the outline over the hips: paint the inside clean, so no line is left across the join
        down = -(neck - hips) / max(np.linalg.norm(neck - hips), 1e-6)
        moved = {s: np.dot(p(R[s + "knee"]) - p(R[s + "hip"]), down) / max(np.linalg.norm(p(R[s + "knee"]) - p(R[s + "hip"])), 1e-6) < .9 for s in "lr"}
        if thin < .9 or any(moved.values()):
            for s_ in "lr":
                a_, kn_ = p(R[s_ + "hip"]), p(R[s_ + "knee"])
                out.append(f'<path d="{limb([hips * .7 + a_ * .3 - down * 12, a_, a_ + (kn_ - a_) * .34], [(0, 7.5), (.45, 6.5), (1, 4)], True, .5)}" fill="{PAPER}"/>')
        o, h, i, _ = legs[near_leg]
        if thin < .9 or np.linalg.norm(p(R["lankle"]) - p(R["rankle"])) < 45:     # the near leg crosses the other: keep its line
            start = len(o) * 11 // 20                                              # below the thigh: no line at the hip
            out.append(part(_d(np.vstack([o[start:], h, i[:len(i) * 9 // 20]]), False)))
        for s in "lr": out.append(stroke(_d(legs[s][3], False), 4))
        out.append(stroke(_d(torso_map(_quad((-WW + 1, YW), (0, YW + 7), (WW - 1, YW)))[:], False), 5))
        front = [s for s in "lr" if s not in behind]
        over = [s for s in front if R[s + "wr"][2] > zmid + .2 or R[s + "wr"][1] > R["neck"][1] - .05]
        out += [arms[s][1] for s in front]
        out += [arms[s][2] for s in front if s not in over]
    # neck, head, face, scarf: the sheet's own shapes
    r = R_HEAD; turn, nod, tilt = J["face"]
    look = max(-MAX_HEAD, min(MAX_HEAD, turn + view * .8))
    up = head - neck; na = degrees(atan2(up[0], -up[1]))
    roll = na * .7 + tilt * .4
    foot = neck + (head - neck) * .1; chin = head - up / max(np.linalg.norm(up), 1e-6) * (r - 6)
    side_ = np.array((-up[1], up[0])) / max(np.linalg.norm(up), 1e-6)
    out.append(part(_d([chin - side_ * 9, foot - side_ * 10, foot + side_ * 10, chin + side_ * 9])))
    fx = sin(radians(look)) * r * .46; fy = sin(radians(nod)) * r * .5
    out.append(f'<g transform="translate({head[0]:.1f} {head[1]:.1f}) rotate({roll:.1f})"><circle r="{r}" fill="{PAPER}" stroke="{INK}" stroke-width="{LINE}"/>'
               f'<g transform="translate({fx:.1f} {fy:.1f}) scale({1-abs(look)/260:.3f} 1)">{face.eyes(P.face, 0, 2)}{face.mouth(P.mouth, 0, 2)}</g></g>')
    out.append(f'<g transform="translate({neck[0]:.1f} {neck[1]:.1f}) rotate({na*.8:.1f})">' + part("M-26 -21Q0 -3 28 -21L32 1Q0 21 -30 1Z", RED, 6) + "</g>")
    ang = P.scarf; side = -1 if ang > 90 else 1; a = ang if side > 0 else 180 - ang
    out.append(f'<g transform="translate({neck[0]+side*12:.1f} {neck[1]+7:.1f}) scale({side} 1) rotate({a-8:.1f})">' + part("M0 0Q50 22 88 8L76 30L92 48Q36 52 -8 10Z", RED, 6) + "</g>")
    if moving: out += over
    else: out += [arms[s][2] for s in over]
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*PX:.0f}" height="{H*PX:.0f}" viewBox="{-W/2} {-BASE} {W} {H}">{"".join(out)}</svg>'


def raster(svg_text, width=None):
    b = cairosvg.svg2png(bytestring=svg_text.encode(), **({"output_width": width} if width else {}))
    return np.asarray(Image.open(io.BytesIO(b)).convert("RGBA"), np.float32) / 255


def draw(P: Pose, key=(1.0, .96, .9), shade=(.62, .60, .72), side=-1, rim=(1.0, .8, .5), rim_k=.8, low=.86, px=PX):
    """The card for the 3D place. side: where the main light comes from, -1 left of the picture, 1 right."""
    im = raster(svg(P), int(W * px)); rgb, a = im[..., :3], im[..., 3]; h, w = a.shape
    moved = lambda dx, dy: cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, dy]]), (w, h))
    fill = np.clip((rgb @ np.array((.3, .6, .1), np.float32) - .16) / .2, 0, 1) * a
    far = cv2.GaussianBlur(np.clip(a - moved(side * 13 * px, -5 * px), 0, 1), (0, 0), .7 * px) * fill
    edge = cv2.GaussianBlur(np.clip(a - moved(side * 10 * px, 3 * px), 0, 1), (0, 0), .5 * px) * cv2.erode(fill, np.ones((int(5 * px) | 1,) * 2, np.uint8))
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    lit = np.array(key, np.float32) * (1 - (1 - low) * np.clip((y - .5) / .5, 0, 1))[..., None]
    col = rgb * lit * (1 - far[..., None] * (1 - np.array(shade, np.float32)))
    col += (edge * rim_k)[..., None] * np.array(rim, np.float32) * .35
    col = np.where(fill[..., None] > 0, col, rgb)
    return (np.dstack([np.clip(col, 0, 1) * a[..., None], a]) * 255 + .5).astype(np.uint8)
