"""Sable's skeleton: real bone lengths, joints that bend only as human joints do, and a balance check.

Metres. x: to the right of the picture when he faces us, y: up, z: towards us. "l" is the limb on the left of the picture.
A pose says where the hands and feet ARE; the elbows and knees are found from the bone lengths, so no limb ever stretches.
"""
from dataclasses import dataclass, replace
from math import sin, cos, radians, pi
import numpy as np

UPPER, FORE, THIGH, SHIN, ANKLE = .256, .240, .455, .445, .04
SPINE, NECK, HEAD_UP, SHOULDER, HIPJ, HEAD_R = .50, .04, .175, .122, .062, .132
MAX_ELBOW, MAX_KNEE, MAX_WRIST, MAX_HEAD = 145, 150, 55, 55


@dataclass(frozen=True)
class Pose:
    hips: tuple = (0.0, .912, 0.0)
    lean: tuple = (2.0, 0.0)          # forward, to the right of the picture (degrees)
    slump: float = 0.0                # the upper back rounds forward
    twist: float = 0.0                # shoulders turn against the hips
    head: tuple = (0.0, 0.0, 0.0)     # turn, nod down (chin a little down: he looks from under the brow), tilt
    lw: tuple = (-.202, .905, .02)    # wrists
    rw: tuple = (.202, .905, .02)
    le: tuple = (-1.0, -.1, -.6)      # which way the elbows point
    re: tuple = (1.0, -.1, -.6)
    lh: str = "relax"                 # hand shapes, see sable.HANDS
    rh: str = "relax"
    ld: tuple = ()                    # which way the hand points; empty follows the forearm
    rd: tuple = ()
    lf: tuple = (-.19, ANKLE, 0.0)    # ankles
    rf: tuple = (.19, ANKLE, 0.0)
    lk: tuple = (-.12, 0.0, 1.0)      # which way the knees point
    rk: tuple = (.12, 0.0, 1.0)
    view: float = 0.0                 # the whole body turned, degrees (never past 75: we do not see the back of his head)
    ground: bool = True               # False: in the air, sitting or lying, so balance is not asked for
    face: str = "calm"
    mouth: str = ""
    scarf: float = 8.0                # the tail: 0 flies level to the right, 90 hangs, 180 flies left
    scale_hands: float = 1.0


def _n(v): v = np.asarray(v, float); return v / max(np.linalg.norm(v), 1e-9)
def _rx(a): c, s = cos(radians(a)), sin(radians(a)); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def _ry(a): c, s = cos(radians(a)), sin(radians(a)); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def _rz(a): c, s = cos(radians(a)), sin(radians(a)); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def reach(root, target, a, b, hint, max_bend):
    """Two bones from root towards target. Returns the middle joint, the end, and whether the target was within reach."""
    root, target = np.asarray(root, float), np.asarray(target, float); d = target - root; L = np.linalg.norm(d); u = d / max(L, 1e-9)
    short = (a * a + b * b + 2 * a * b * cos(radians(max_bend))) ** .5; lo, hi = short, a + b - 1e-4
    Lc = min(hi, max(lo, L)); ok = abs(Lc - L) < .03
    x = (a * a - b * b + Lc * Lc) / (2 * Lc); h = max(a * a - x * x, 0) ** .5
    n = np.asarray(hint, float) - u * np.dot(hint, u); n = _n(n) if np.linalg.norm(n) > 1e-6 else _n(np.cross(u, (0, 0, 1)))
    mid = root + u * x + n * h
    return mid, root + u * Lc, ok


def solve(P: Pose):
    """All joints in metres, and a list of anything a body could not do."""
    bad = []; hips = np.array(P.hips, float)
    if P.ground and hips[1] >= .875:    # somebody who is simply standing has straight legs
        tops = []
        for s, sx in (("l", -HIPJ), ("r", HIPJ)):
            f = np.array(getattr(P, s + "f"), float); flat = (f[0] - hips[0] - sx) ** 2 + (f[2] - hips[2]) ** 2
            tops.append(f[1] + max((THIGH + SHIN - .0008) ** 2 - flat, 0) ** .5)
        hips[1] = min(tops)
    fw, sd = P.lean
    low = _rz(-sd) @ _rx(fw); up = _rz(-sd) @ _rx(fw + P.slump)
    mid = hips + low @ (0, SPINE * .52, 0); neck = mid + up @ (0, SPINE * .48, 0)
    top = up @ _ry(P.twist)
    J = dict(hips=hips, mid=mid, neck=neck, lsh=neck + top @ (-SHOULDER, -.055, 0), rsh=neck + top @ (SHOULDER, -.055, 0))
    turn, nod, tilt = P.head
    nodded = _rz(-sd * .5 - tilt) @ _rx(fw * .35 + nod * .45)
    J["head"] = neck + nodded @ (0, NECK + HEAD_UP * .86, .012)
    J["face"] = (turn, nod, tilt)
    for s in "lr":
        hip = hips + _rz(-sd * .4) @ ((-HIPJ if s == "l" else HIPJ), 0, 0); f = np.array(getattr(P, s + "f"), float)
        knee, ankle, ok = reach(hip, f, THIGH, SHIN, getattr(P, s + "k"), MAX_KNEE)
        if not ok and P.ground: bad.append(f"{s} foot cannot be reached")
        J[s + "hip"], J[s + "knee"], J[s + "ankle"] = hip, knee, ankle
        sh = J[s + "sh"]; w = np.array(getattr(P, s + "w"), float)
        d0 = w - sh; L0 = np.linalg.norm(d0)
        if L0 > .93 * (UPPER + FORE) and d0[1] < -.9 * L0: w = sh + d0 / L0 * (UPPER + FORE - .0008)   # a hanging arm hangs straight
        el, wr, ok = reach(sh, w, UPPER, FORE, top @ np.array(getattr(P, s + "e"), float), MAX_ELBOW)
        if not ok and np.linalg.norm(w - sh) > UPPER + FORE + .03: bad.append(f"{s} hand out of reach")
        J[s + "el"], J[s + "wr"] = el, wr
        fore = _n(wr - el); d = getattr(P, s + "d"); hd = _n(d) if len(d) else fore
        ang = np.degrees(np.arccos(np.clip(np.dot(fore, hd), -1, 1)))
        if ang > MAX_WRIST:  # a wrist only bends so far
            perp = _n(hd - fore * np.dot(hd, fore)); hd = fore * cos(radians(MAX_WRIST)) + perp * sin(radians(MAX_WRIST))
        J[s + "hand"] = hd
    if P.ground: bad += balance(J)
    return J, bad


def centre(J):
    parts = ((J["head"], .07), ((J["neck"] + J["mid"]) / 2, .28), ((J["mid"] + J["hips"]) / 2, .22))
    for s in "lr":
        parts += (((J[s + "sh"] + J[s + "el"]) / 2, .03), ((J[s + "el"] + J[s + "wr"]) / 2, .022), ((J[s + "hip"] + J[s + "knee"]) / 2, .10), ((J[s + "knee"] + J[s + "ankle"]) / 2, .06))
    return sum(p * w for p, w in parts) / sum(w for _, w in parts)


def balance(J):
    """Somebody who stands must have the weight over the feet."""
    c = centre(J); low = min(J["lankle"][1], J["rankle"][1]); on = [J[s + "ankle"] for s in "lr" if J[s + "ankle"][1] < low + .05]
    xs = [p[0] for p in on]; zs = [p[2] for p in on]; out = []
    if not (min(xs) - .09 <= c[0] <= max(xs) + .09): out.append(f"off balance sideways {c[0]:+.2f}")
    if not (min(zs) - .07 <= c[2] <= max(zs) + .17): out.append(f"off balance front or back {c[2]:+.2f} (feet {min(zs):+.2f}..{max(zs):+.2f})")
    return out
