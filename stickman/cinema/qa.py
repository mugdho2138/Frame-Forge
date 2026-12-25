"""Holds a movement against what a body can do, joint by joint and frame by frame, before anything is drawn.

    from stickman.cinema import qa
    faults = qa.check(skels, travel, fps=30)          # [(second, kind, how much, where)]; empty is good
    python -m stickman.cinema.qa                      # every clip and gait of the library

It reads the solved joints (Skel) and the way the root really went, not what was intended.
Lengths are metres of the figure. A limb seen at an angle looks shorter, so only longer than the bone is a fault.
"""
import sys
import numpy as np
from math import hypot

THIGH, SHIN, ANK = .345, .309, .051
LIMIT = dict(slide=.010, sink=.010, bone=.004, knee=.030, pop=.030, grip=.010, prop=.010, face=.34)


def arr(S, k): return np.array([getattr(s, k) for s in S], float)


def ground(S, side):
    """Lowest point of the sole under the ankle: heel, ball or toe, for the way the foot is tilted. 0 is the ground."""
    a, t = arr(S, "ank" + side), arr(S, "tilt" + side)
    return a[:, 1] - np.maximum(.05 * np.cos(t) + .112 * np.maximum(0, np.sin(t)), .05 * np.cos(t) + .036 * np.maximum(0, -np.sin(t)))


def ball(S, side):
    """x from the root of the place a foot stands on. It is taken from the point that really touches: the heel while the toes are up,
    the toes while the heel is up. A foot that rolls without sliding keeps it exactly."""
    t = arr(S, "tilt" + side); c, q = np.cos(t), np.sin(np.abs(t)); o = np.where(t > 0, .112 - .112 * c + .05 * q, -.036 + .036 * c - .05 * q)
    return arr(S, "ank" + side)[:, 0] - arr(S, "s" + side) * arr(S, "n" + side) * o


def stance(S, side, low=.012):
    """Which frames this foot carries weight: its sole is down and it is lower than, or level with, the other one."""
    g, o = ground(S, side), ground(S, "f" if side == "n" else "n"); return (g < low) & (g <= o + .008)


def runs(m):
    i = 0
    while i < len(m):
        if not m[i]: i += 1; continue
        j = i
        while j < len(m) and m[j]: j += 1
        yield i, j; i = j


def check(S, travel, fps=30, limit=None, standing=False):
    from stickman.cinema.rig import UP, FORE
    L = {**LIMIT, **(limit or {})}; X = np.asarray(travel, float); out = []; n = len(S); add = lambda i, k, v, w: out.append((round(i / fps, 3), k, round(float(v), 4), w))
    way = np.sign(X[-1] - X[0]) if abs(X[-1] - X[0]) > .1 else 0
    for z, side in (("n", "near"), ("f", "far")):
        h, k, a, sh, e, w = (arr(S, q + z) for q in ("hip", "knee", "ank", "sh", "el", "wr"))
        for p, q, l, name in ((h, k, THIGH, "thigh"), (k, a, SHIN, "shin"), (sh, e, UP, "upper arm"), (e, w, FORE, "forearm")):
            d = np.hypot(*(q - p).T); i = int(d.argmax())
            if d[i] > l * 1.0 + L["bone"]: add(i, "bone", d[i] - l, f"{side} {name}, {(d > l + L['bone']).sum()} frames")
        if way:  # the knee lies before the line from hip to ankle, never behind it
            u = a - h; v = k - h; off = (v[:, 0] * -u[:, 1] + v[:, 1] * u[:, 0]) / np.maximum(np.hypot(*u.T), 1e-6) * way; i = int(off.argmin())
            if off[i] < -L["knee"]: add(i, "knee", off[i], side + " knee bends backwards")
        g = ground(S, z); i = int(g.argmin())
        if g[i] < -L["sink"]: add(i, "sink", g[i], f"{side} foot in the ground, {(g < -L['sink']).sum()} frames")
        x = ball(S, z) + X
        for i, j in runs(stance(S, z, .006)):
            if j - i >= max(3, round(.10 * fps)):
                q = x[i + 1:j - 1]
                if len(q) > 1 and np.ptp(q) > L["slide"]: add(i + 1 + int(np.abs(q - np.median(q)).argmax()), "slide", np.ptp(q), f"{side} foot {j - i} frames on the ground")
    # a jump: one step that breaks with both the step before and the step after it (metres a frame at 30)
    # a shin is stopped by the ground with 2 to 5 g in a walk (.055 is 5 g) and with more in a run;
    # legs swing faster the faster somebody goes, so their limit grows with the speed of the root
    speed = np.abs(np.gradient(X)).max() * fps * .8 if n > 2 else 0
    names = "mid neck hipn kneen ankn hipf kneef ankf shn eln wrn shf elf wrf".split()
    for k in names:
        p = arr(S, k) + np.c_[X, 0 * X]; v = np.diff(p, axis=0); m = np.hypot(*v.T)
        if len(m) < 3: continue
        d = np.hypot(*(v[1:-1] - (v[:-2] + v[2:]) / 2).T) * (fps / 30); i = int(d.argmax()); most = L["pop"] + (.025 + .020 * speed if k[:3] in ("kne", "ank") else .008 * speed if k[:2] in ("el", "wr") else 0)
        if d[i] > most: add(i + 1, "pop", d[i], f"{k}, {(d > most).sum()} times")
    return sorted(out)


def grip(hand, handle, held):
    """hand, handle: places (n, 2 or 3) of the palm and of the part it holds; held: which frames. A held thing stays in the hand,
    a thing that nobody holds does not move."""
    hand, handle, held = np.asarray(hand, float), np.asarray(handle, float), np.asarray(held, bool); d = np.linalg.norm(hand - handle, axis=1); out = []
    if held.any() and (d * held).max() > LIMIT["grip"]: i = int((d * held).argmax()); out.append((i, "grip", round(float(d[i]), 4)))
    m = np.linalg.norm(np.diff(handle, axis=0), axis=1); first = int(np.argmax(held)) if held.any() else len(held)
    if first > 1 and m[:first - 1].sum() > LIMIT["prop"]: out.append((int(m[:first - 1].argmax()), "prop moves before the hand has it", round(float(m[:first - 1].sum()), 4)))
    end = len(held) - int(np.argmax(held[::-1])) if held.any() else len(held)   # let go: it stays where it was left (cut the list where it falls or is pushed)
    if end + 1 < len(m) and m[end + 1:].sum() > LIMIT["prop"]: out.append((end + 1 + int(m[end + 1:].argmax()), "prop moves after the hand let go", round(float(m[end + 1:].sum()), 4)))
    return out


def face(values):
    """values: (n, controls) between -1 and 1, such as brow, lids, corners of the mouth. A face glides; a step this large in a frame is a cut."""
    d = np.abs(np.diff(np.asarray(values, float), axis=0)).max(1); return [(int(i), "face jumps", round(float(d[i]), 3)) for i in np.nonzero(d > LIMIT["face"])[0]]


def captions(rows, reveals):
    """rows: (from, to, text); reveals: {word: second at which the picture shows it}."""
    return [(a, "caption tells it first", w) for a, b, x in rows for w, t in reveals.items() if w in x and a < t]


def caption_text(rows, width=None, most=.90, seconds=.7):
    """rows: (from, to, text). width: function text -> share of the picture it covers. Bangla captions use Bangla digits, stand long
    enough to be read (about 17 letters a second), keep inside the safe margin, and never lie over each other."""
    out = []
    for i, (a, b, x) in enumerate(rows):
        if any("\u0980" <= c <= "\u09ff" for c in x) and any(c in "0123456789" for c in x): out.append((round(a, 2), "Latin digits in Bangla", x))
        n = sum(not ("\u09be" <= c <= "\u09cd" or c.isspace()) for c in x)
        if b - a < min(seconds, .3 + n / 17): out.append((round(a, 2), "too short to read", x))
        if width and width(x) > most: out.append((round(a, 2), f"too wide {width(x):.2f}", x))
        if i and a < rows[i - 1][1] - .30: out.append((round(a, 2), "over the caption before it", x))
    return out


def library():
    from stickman.cinema import motion as M, body as B
    for f in sorted(M.MOVES.glob("*.npy")): yield f.stem, *M.play(f.stem, view=14.0)
    R, C = np.array([1., 0, 0]), np.array([0, 0, 1.]); t = np.arange(90) / 30
    for name, fn in (("body.walk", lambda q: B.walk(q, R, C, 10)), ("body.jog", B.jog), ("body.flee", B.flee)): q = [fn(float(x)) for x in t]; yield name, [s for s, _ in q], np.array([d for _, d in q])


if __name__ == "__main__":
    bad = 0
    for name, S, x in library():
        f = check(S, x); bad += bool(f); w = {}
        for t, k, v, where in f: w.setdefault(k, []).append((abs(v), t, where))
        print(f"{name:12s}", "good" if not f else " | ".join(f"{k} x{len(v)} worst {max(v)[0] * 100:.1f} cm at {max(v)[1]} s ({max(v)[2]})" for k, v in w.items()))
    sys.exit(bool(bad))
