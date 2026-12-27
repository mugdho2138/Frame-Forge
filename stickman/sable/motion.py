"""Sable's moves: walking, climbing, fighting and the rest, taken from recordings of real people and made steady.

    from stickman.sable import motion
    m = motion.Move("walk")             # any name in motion.MOVES
    svg = m.svg(t)                      # t: seconds; loops go round for ever, other moves hold their last frame
    python3 -m stickman.sable.motion     # test clips of every move (small and fast)

The bones are always Sable's own, so he never stretches. Only the directions of the limbs come from the person.
Recordings: CMU Graphics Lab Motion Capture Database, mocap.cs.cmu.edu, free to use in films.
"""
import sys
from functools import lru_cache
from pathlib import Path
from math import sin, cos, radians, degrees, asin, atan2
import numpy as np
from stickman.cinema.motion import MOVES as SHARED, I, smooth
from stickman.sable.bones import Pose, UPPER, FORE, THIGH, SHIN, ANKLE, HIPJ, reach

OWN = Path(__file__).with_name("moves")
FPS = 30

# name: recording, frames used, and how he carries it.
#   loop: goes round without a jump.  bend: how much of the person's lean is kept, most: degrees it may never pass.
#   tall: how far the standing leg is stretched.  low: a move on the ground.  view: how far he is turned to us.
MOVES = {
    "walk":        dict(src="walk", loop=True, round=(28, 46), bend=.3, most=6, tall=.6),
    "scared walk": dict(src="91_32", use=(400, 760), loop=True, round=(28, 55), bend=.5, most=14, tall=.4, face="scared"),
    "run":         dict(src="02_03", use=(0, 46), loop=True, round=(18, 28), bend=.7, most=14, face="determined", hands="fist"),
    "sneak":       dict(src="77_29", use=(80, 330), loop=True, bend=.5, most=22, tall=.3, face="suspicious", hands="open"),
    "crawl":       dict(src="111_03", use=(140, 300), loop=True, low=True, face="determined", hands="flat"),
    "limp":        dict(src="77_19", use=(30, 200), loop=True, bend=.4, most=18, tall=.3, face="pain"),
    "zombie walk": dict(src="104_41", use=(90, 320), loop=True, bend=.6, most=10, tall=.5, face="empty", hands="open"),
    "sit and stand": dict(src="sit_stand", bend=.7, most=35, seat=True),
    "stairs":      dict(src="stairs_up", bend=.4, most=12),
    "ladder":      dict(src="13_33", use=(40, 210), bend=.5, most=15, face="determined", hands="grip", ladder=True, air=True),
    "jump down":   dict(src="82_02", use=(255, 420), bend=.6, most=30, face="determined", air=True),
    "stumble":     dict(src="stumble", bend=.8, most=45, face="shocked", hands="open"),
    "fall":        dict(src="90_18", use=(0, 70), low=True, face="shocked", hands="open"),
    "get up":      dict(src="111_06", use=(100, 340), low=True, face="tired", hands="flat"),
    "look around": dict(src="search", use=(0, 48), bend=.5, most=18, face="suspicious", view=55),
    "duck":        dict(src="77_09", use=(35, 140), bend=.8, most=45, face="shocked", view=40),
    "push":        dict(src="81_06", use=(20, 190), bend=.8, most=45, face="determined", hands="flat", box=True),
    "pull":        dict(src="81_07", use=(15, 190), bend=.8, most=40, face="determined", hands="grip", box=True, faces=True),
    "pick up":     dict(src="115_06", use=(3, 70), bend=.8, most=40, hands="open"),
    "dig":         dict(src="79_04", use=(0, 240), bend=.7, most=35, face="determined", hands="grip"),
    "punch":       dict(src="02_05", use=(150, 262), bend=.6, most=18, face="angry", hands="fist"),
    "kick":        dict(src="74_04", use=(0, 62), bend=.6, most=22, face="angry", hands="fist"),
    "throw":       dict(src="124_01", use=(0, 105), bend=.6, most=22, face="determined"),
    "swing a bat": dict(src="02_07", use=(300, 420), bend=.5, most=15, face="determined", hands="grip"),
}
UP = np.array((0.0, 1.0, 0.0))


def raw(name):
    src = MOVES[name]["src"]; f = OWN / f"{src}.npy"
    P = np.load(f if f.exists() else SHARED / f"{src}.npy").astype(float) / 1000
    return P


def _u(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def _tame(d, keep, most):
    """A direction brought nearer to upright: the lean is scaled by keep and never more than most degrees."""
    a = np.arccos(np.clip(d[:, 1], -1, 1)); side = d.copy(); side[:, 1] = 0; side = _u(side)
    a = np.minimum(a * keep, radians(most))
    return side * np.sin(a)[:, None] + UP * np.cos(a)[:, None]


def _cycle(P, size=None):
    """The longest round of a recording that ends where it begins: (from, to)."""
    Q = P[:, [I[n] for n in ("LeftLeg", "RightLeg", "LeftFoot", "RightFoot", "LeftHand", "RightHand")]] - P[:, :1]
    V = np.gradient(Q, axis=0); n = len(Q); least, longest = size or (min(26, n // 2), n); best = (1e9, 0, n - 1)
    sp = smooth(np.linalg.norm(np.gradient(P[:, 0], axis=0)[:, [0, 2]], axis=1), 3)
    run_ = np.concatenate([[0], np.cumsum(sp)]); need = .85 * np.percentile(sp, 70)          # only rounds in which he is really under way
    for i in range(0, n - least):
        j = np.arange(i + least, min(n, i + longest + 1))
        if not len(j): continue
        e = np.abs(Q[j] - Q[i]).mean((1, 2)) + 6 * np.abs(V[j] - V[i]).mean((1, 2)) - .00012 * (j - i)
        e = np.where((run_[j] - run_[i]) / (j - i) >= need, e, 1e9)
        k = int(e.argmin())
        if e[k] < best[0]: best = (e[k], i, int(j[k]))
    return best[1], best[2]


@lru_cache(64)
def build(name):
    """-> dict of joints over time in Sable's bones, and the way he goes."""
    o = MOVES[name]; P = raw(name)
    if "use" in o and len(P) > o["use"][1] - o["use"][0] + 1: P = P[o["use"][0]:o["use"][1]]
    P = smooth(P, 1.1)
    # one fixed camera: from the side of the way he goes, or of the way he faces
    lat = P[:, I["LeftUpLeg"]] - P[:, I["RightUpLeg"]]; fw = np.cross(lat, UP); fw[:, 1] = 0
    go = P[-1, 0] - P[0, 0]; go[1] = 0
    h = go if np.linalg.norm(go) > .8 and not o.get("faces") else _u(fw).mean(0)
    h = _u(h); x = np.cross(UP, h); P = np.stack([P @ x, P[..., 1], P @ h], -1)
    g = lambda n: P[:, I[n]]
    leg = np.median(np.linalg.norm(g("LeftUpLeg") - g("LeftLeg"), axis=1) + np.linalg.norm(g("LeftLeg") - g("LeftFoot"), axis=1))
    k = (THIGH + SHIN) / leg
    low, keep, most = o.get("low", False), o.get("bend", 1.0), o.get("most", 180)
    hips = (g("LeftUpLeg") + g("RightUpLeg")) / 2 * k
    d1, d2 = _u(g("Spine1") - g("Hips")), _u(g("Neck1") - g("Spine1")); dh = _u(g("HeadEnd") - g("Neck1"))
    if not low: d1, d2, dh = _tame(d1, keep, most), _tame(d2, keep, most), _tame(dh, .5, 22)
    J = dict(hips=hips); J["mid"] = hips + d1 * .26; J["neck"] = J["mid"] + d2 * .24; J["head"] = J["neck"] + dh * .19
    across = _u(g("LeftUpLeg") - g("RightUpLeg"))
    for s, m, sx in (("l", "Right", -1), ("r", "Left", 1)):                    # "l" is the limb on the left of the picture
        J[s + "sh"] = J["neck"] + _u(g(m + "Arm") - g("Neck1")) * .134
        J[s + "el"] = J[s + "sh"] + _u(g(m + "ForeArm") - g(m + "Arm")) * UPPER
        J[s + "wr"] = J[s + "el"] + _u(g(m + "Hand") - g(m + "ForeArm")) * FORE
        J[s + "hand"] = _u(g(m + "FingerBase") - g(m + "Hand"))
        J[s + "hip"] = hips + across * sx * HIPJ
        J[s + "knee"] = J[s + "hip"] + _u(g(m + "Leg") - g(m + "UpLeg")) * THIGH
        J[s + "ankle"] = J[s + "knee"] + _u(g(m + "Foot") - g(m + "Leg")) * SHIN
    move = [n for n in J if not n.endswith("hand")]
    # the floor
    feet = np.stack([J["lankle"][:, 1], J["rankle"][:, 1]], 1).min(1)
    if low: floor = np.percentile(np.stack([J[n][:, 1] for n in move], 1).min(1), 30) - .05
    elif o.get("air"): floor = np.percentile(feet[-10:], 50) - ANKLE if name == "jump down" else np.percentile(feet[:8], 50) - ANKLE
    else: floor = np.percentile(feet, 12) - ANKLE
    for n in move: J[n][:, 1] -= floor
    # stand tall on the leg that carries him
    if o.get("tall"):
        need = []
        for s in "lr":
            d = J[s + "hip"] - J[s + "ankle"]; full = np.sqrt(np.maximum((THIGH + SHIN) ** 2 * .992 - d[:, 0] ** 2 - d[:, 2] ** 2, 0))
            need.append(np.where(J[s + "ankle"][:, 1] < ANKLE + .09, full - d[:, 1], 9.0))
        up = np.clip(np.minimum(*need), 0, .14); up[up > 1] = 0; up = smooth(up, 3) * o["tall"]
        for n in move:
            if not n.endswith("ankle"): J[n][:, 1] += up
    # a foot that carries weight stays where it is; knees are found again from the bone lengths
    n_ = len(hips)
    for s in "lr":
        a = J[s + "ankle"].copy()
        if not low:
            speed = np.linalg.norm(np.gradient(a, axis=0)[:, [0, 2]], axis=1) * FPS
            on = (a[:, 1] < ANKLE + .07) & (speed < .45); i = 0
            while i < n_:
                if not on[i]: i += 1; continue
                j = i
                while j < n_ and on[j]: j += 1
                if j - i >= 4:
                    w = np.ones(j - i); e = min(4, (j - i) // 2); w[:e] = np.linspace(.2, 1, e); w[-e:] = np.minimum(w[-e:], np.linspace(1, .2, e))
                    at = np.median(a[i:j], 0); at[1] = ANKLE
                    a[i:j] += (at - a[i:j]) * w[:, None]
                i = j
        a[:, 1] = np.maximum(a[:, 1], ANKLE)
        a = smooth(a, .7)
        for i in range(n_):
            hip = J[s + "hip"][i]; hint = J[s + "knee"][i] - (hip + J[s + "ankle"][i]) / 2
            J[s + "knee"][i], J[s + "ankle"][i], _ = reach(hip, a[i], THIGH, SHIN, hint if np.linalg.norm(hint) > .02 else (0, 0, 1), 155)
    for n in move: J[n] = smooth(J[n], .6); J[n][:, 1] = np.maximum(J[n][:, 1], .035)
    # where he looks
    look = smooth(_u(g("Look") - g("Head")), 2.5)
    turn = np.clip(np.degrees(np.arctan2(look[:, 0], look[:, 2])) * .5, -28, 28)
    nod = np.clip(-np.degrees(np.arcsin(np.clip(look[:, 1], -1, 1))) * .4, -20, 20)
    # loops: cut where the end meets the beginning and lead one softly into the other
    way = J["hips"][:, [0, 2]].copy()
    if o.get("loop"):
        i, j = _cycle(P, o.get("round")); m = min(6, i, (j - i) // 3)
        def cut(a):
            c = a[i:j].copy()
            if m:
                u = (np.arange(1, m + 1) / (m + 1)).reshape((m,) + (1,) * (a.ndim - 1))
                c[-m:] = c[-m:] * (1 - u) + a[i - m:i] * u
            return c
        step = (way[j] - way[i]) / (j - i)
        rel = dict(J)
        for n in move: rel[n] = J[n].copy(); rel[n][:, 0] -= way[:, 0]; rel[n][:, 2] -= way[:, 1]
        J = {n: cut(v) for n, v in rel.items()}; turn, nod = cut(turn), cut(nod)
        way = step[None, :] * np.arange(j - i)[:, None]
    else:
        steady = smooth(way, 8) if np.linalg.norm(way[-1] - way[0]) > .5 else np.repeat(way.mean(0)[None], len(way), 0)
        for n in move: J[n][:, 0] -= steady[:, 0]; J[n][:, 2] -= steady[:, 1]
        way = steady - steady[0]
        step = None
    return dict(J=J, turn=turn, nod=nod, way=way, step=step, n=len(turn))


class Move:
    def __init__(self, name):
        self.name, self.o = name, MOVES[name]; d = build(name); self.d, self.n = d, d["n"]
        self.view = self.o.get("view", 68)
        self.speed = float(np.linalg.norm(d["step"])) * FPS if d["step"] is not None else 0.0

    @property
    def seconds(self): return self.n / FPS

    def index(self, t):
        i = int(round(t * FPS))
        return i % self.n if self.o.get("loop") else min(i, self.n - 1)

    def joints(self, t):
        i = self.index(t); J = {n: v[i] for n, v in self.d["J"].items()}
        J["face"] = (float(self.d["turn"][i]), float(self.d["nod"][i]), 0.0); J["moving"] = True
        return J

    def travelled(self, t):
        """Metres gone to the right of the picture."""
        v = radians(self.view)
        w = self.d["step"] * t * FPS if self.o.get("loop") else self.d["way"][self.index(t)]
        return float(w[0] * cos(v) + w[1] * sin(v))

    def pose(self, t, face=None):
        hand = self.o.get("hands", "relax")
        go = self.speed > .25
        scarf = 172 + 7 * sin(t * 11) if go and self.speed > 1.4 else 158 + 5 * sin(t * 8) if go else 8 + 3 * sin(t * 2.4)
        return Pose(view=self.view, face=face or self.o.get("face", "calm"), lh=hand, rh=hand, scarf=scarf)

    def svg(self, t, face=None):
        from stickman.sable import sable
        return sable.svg(self.pose(t, face), self.joints(t))


# ── test clips ──
def _world(m):
    """Every frame's joints in the picture's own metres: (name -> (frames, x and height))."""
    v = radians(m.view); n = m.n
    way = m.d["way"]
    W = {k: np.stack([a[:, 0] * cos(v) + a[:, 2] * sin(v) + way[:, 0] * cos(v) + way[:, 1] * sin(v), a[:, 1]], 1) for k, a in m.d["J"].items() if not k.endswith("hand")}
    return W, way[:, 0] * cos(v) + way[:, 1] * sin(v), float(W["head"][:, 1].max())


def _frame(m, t, W_, H):
    """One small picture: the floor moves under him as fast as he goes, so a sliding foot shows at once."""
    import cv2
    from stickman.sable import sable
    world, cam, high = _world(m)
    px = min(W_ / 2.7, (H - 34) / (high + .42))                            # 2.7 m wide, further back for high moves
    J = m.joints(t); rise = max(float(J["head"][1]) - 1.8, 0.0)             # drawn lower, pasted back up: the canvas is 2.3 m tall
    J = {n: (v if n == "face" or n == "moving" else v - (0, rise, 0)) for n, v in J.items()}
    im = sable.raster(sable.svg(m.pose(t), J), int(sable.W * px / sable.UNITS))
    k = px / sable.UNITS
    i = m.index(t)
    loop = m.o.get("loop"); c = m.travelled(t) if loop else cam[i]; up = 0.0
    bg = np.full((H, W_, 3), (232, 236, 237), np.uint8)
    floor = H - int(.16 * px)
    def at(x, y): return int(round(W_ / 2 + (x - c) * px)), int(round(floor - (y - up) * px))
    wood, edge, iron = (96, 132, 170), (52, 72, 96), (70, 66, 72)
    def block(x0, x1, y0, y1):
        cv2.rectangle(bg, at(x0, y1), at(x1, y0), wood, -1, cv2.LINE_AA); cv2.rectangle(bg, at(x0, y1), at(x1, y0), edge, 2, cv2.LINE_AA)
    cv2.line(bg, (0, at(0, 0)[1] + 3), (W_, at(0, 0)[1] + 3), (140, 140, 146), 2, cv2.LINE_AA)
    for q in np.arange(-8, 9) * .5:
        x = int(W_ / 2 + (q - c % .5) * px); y = at(0, 0)[1]; cv2.line(bg, (x, y + 5), (x - 8, y + 17), (158, 158, 164), 2, cv2.LINE_AA)
    hands = lambda f: (world["lwr"][f], world["rwr"][f])
    if m.o.get("ladder"):
        x = np.median(np.maximum(world["lwr"][:, 0], world["rwr"][:, 0]))
        for dx in (.0, .22): cv2.line(bg, at(x + dx, 0), at(x + dx, 6), wood, 5, cv2.LINE_AA)
        for y in np.arange(.25, 6, .3): cv2.line(bg, at(x, y), at(x + .22, y), wood, 4, cv2.LINE_AA)
    if m.name == "stairs":
        pts = []
        for z in ("lankle", "rankle"):
            a = world[z]; still = np.linalg.norm(np.gradient(a, axis=0), axis=1) * FPS < .3
            pts += [q for q in a[still] if q[1] > ANKLE + .1]
        steps = []                                                        # one tread for each height he stands on
        for q in sorted(pts, key=lambda q: q[1]):
            if not steps or q[1] - steps[-1][-1][1] > .09: steps.append([])
            steps[-1].append(q)
        end = max(q[0] for q in pts) + .45
        for g in steps:
            g = np.array(g); block(g[:, 0].min() - .13, end, 0, float(np.median(g[:, 1])) - ANKLE)
    if m.name == "jump down":
        a = np.concatenate([world["lankle"][:12], world["rankle"][:12]])
        block(a[:, 0].min() - 2, a[:, 0].max() + .12, 0, max(a[:, 1].min() - ANKLE, 0))
    if m.o.get("seat"):
        j = int(world["hips"][:, 1].argmin()); q = world["hips"][j]; block(q[0] - .25, q[0] + .1, 0, q[1] - .09)
    if m.o.get("box"):
        a, b = hands(i); x = max(a[0], b[0]) + .05; block(x, x + .55, 0, .95)
    front = None
    if m.name == "pick up":
        j = int(world["hips"][:, 1].argmin()); a, b = hands(max(i, j)); mid = (a + b) / 2
        front = lambda: block(mid[0] - .13, mid[0] + .17, max(mid[1] - .14, 0), max(mid[1] - .14, 0) + .24)
    h, w = im.shape[:2]
    rel = c - cam[i] if not loop else 0.0
    M = np.float32([[1, 0, W_ / 2 - rel * px - w / 2], [0, 1, floor - rise * px - sable.BASE * k]])
    im = cv2.warpAffine(im, M, (W_, H))
    def lay():
        nonlocal bg
        a = im[..., 3:4]; bg = (bg * (1 - a) + im[..., 2::-1] * 255 * a + .5).astype(np.uint8)
    lay()
    if front: front()
    if m.name in ("dig", "swing a bat"):
        a, b = hands(i); hi, lo = (a, b) if a[1] > b[1] else (b, a)
        d = lo - hi if m.name == "dig" else hi - lo; d = d / max(np.linalg.norm(d), 1e-6)
        if m.name == "dig":
            reach_ = min(.95, (lo[1] - .04) / -d[1]) if d[1] < -.2 else .6              # down to the ground when he points it down
            end = lo + d * max(reach_, .45); end = np.array((end[0], max(end[1], .03)))
            cv2.line(bg, at(*(hi - d * .08)), at(*end), edge, 5, cv2.LINE_AA)
            cv2.ellipse(bg, at(*end), (int(.07 * px), int(.05 * px)), 0, 0, 360, iron, -1, cv2.LINE_AA)
        else:
            cv2.line(bg, at(*(lo - d * .06)), at(*(hi + d * .55)), edge, 7, cv2.LINE_AA)
    cv2.putText(bg, m.name, (10, 22), cv2.FONT_HERSHEY_DUPLEX, .6, (40, 38, 42), 1, cv2.LINE_AA)
    return bg


def clips(names, path, cols=4, seconds=6.0, fps=15, W=320, H=320):
    import subprocess
    ms = [Move(n) for n in names]; rows = -(-len(ms) // cols)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{cols*W}x{rows*H}", "-r", str(fps), "-i", "-",
                           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "24", str(path)], stdin=subprocess.PIPE)
    for f in range(int(seconds * fps)):
        S = np.full((rows * H, cols * W, 3), 255, np.uint8)
        for i, m in enumerate(ms):
            t = f / fps
            if not m.o.get("loop"): t = t % (m.seconds + .8)               # short moves play again after a small hold
            r, c = divmod(i, cols); S[r * H:(r + 1) * H, c * W:(c + 1) * W] = _frame(m, t, W, H)
            S[r * H, c * W:(c + 1) * W] = 190; S[r * H:(r + 1) * H, c * W] = 190
        ff.stdin.write(S.tobytes())
    ff.stdin.close(); ff.wait()


def strip(names, path, n=10, W=220, H=260):
    """Ten moments of each move in a row, for looking closely."""
    import cv2
    rows = []
    for name in names:
        m = Move(name)
        rows.append(np.hstack([_frame(m, i * (m.seconds - 1 / FPS) / (n - 1) if not m.o.get("loop") else i * m.seconds / n, W, H) for i in range(n)]))
    cv2.imwrite(str(path), np.vstack(rows))


SETS = {"1 getting about": ["walk", "run", "scared walk", "sneak", "crawl", "limp", "zombie walk", "look around"],
        "2 escaping": ["ladder", "stairs", "jump down", "push", "pull", "pick up", "sit and stand"],
        "3 danger and fighting": ["punch", "kick", "swing a bat", "throw", "duck", "stumble", "fall", "get up"]}

if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/moves"); out.mkdir(exist_ok=True)
    for title, names in SETS.items():
        clips(names, out / f"Sable moves {title}.mp4"); print(title, flush=True)
