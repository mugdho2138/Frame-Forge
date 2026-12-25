"""NOT FOR FILMS: the owner prefers the recorded walks and runs of motion.py and body.py. Kept for its measurements and tests.

Walking and running that stand on the ground.

    from stickman.cinema import gait
    S, x = gait.go("walk", 4.0, fps=60, start=.5, stop=.7)      # one Skel a frame, metres gone; standing, walking, standing
    S, x = gait.plant(S, x, fps)                                  # the same for any movement you made yourself

plant() finds when each foot carries weight and fixes the foot to one place in the world for that time. The foot rolls as a real
one does: down on the heel, flat, up over the toes. The pelvis sinks a little where a leg would not reach, and knees are solved again
with thigh and shin of fixed length. What the arms, the back and the head do is not touched.
The recordings of motion.py stay as they are; films made with them do not change.
"""
from dataclasses import replace
from functools import lru_cache
from math import hypot
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d, minimum_filter1d
from stickman.cinema import motion as M, body as B
from stickman.cinema.rig import Skel, UP, FORE
from stickman.cinema.qa import THIGH, SHIN, stance, runs, arr

HEEL, TOE, SOLE = .036, .112, .050          # of the shoe as rig._leg draws it: behind and before the ankle, and below it
UPPER = "pel mid neck shf elf wrf shn eln wrn".split()
ss = lambda u: (lambda v: v * v * v * (v * (6 * v - 15) + 10))(np.clip(u, 0, 1))


def roll(A, s, t):
    """Ankle of a foot that stands with its flat ankle place at A and is tilted t round the heel (t<0) or the toes (t>0)."""
    c, q = np.cos(t), np.sin(np.abs(t)); up = t > 0
    return A + s * np.where(up, TOE - TOE * c + SOLE * q, -HEEL + HEEL * c - SOLE * q), np.where(up, SOLE * c + TOE * q, SOLE * c + HEEL * q) + .001


def legs(hip, ank, s):
    """Knees for hips and ankles, bones of fixed length, always bent forward."""
    d = ank - hip; L = np.hypot(*d.T); m = (THIGH + SHIN) * .9995; L_ = np.minimum(L, m); u = d / np.maximum(L, 1e-6)[:, None]
    a = (L_ * L_ + THIGH ** 2 - SHIN ** 2) / (2 * L_); h = np.sqrt(np.maximum(0, THIGH ** 2 - a * a)); p = np.stack([-u[:, 1], u[:, 0]], 1); p *= np.where(p[:, 0] * s >= 0, 1, -1)[:, None]
    return hip + u * a[:, None] + p * h[:, None]


def plant(S, x, fps=30, low=.012, heel=-.40, tall=0.0):
    """tall 0 to 1: how far the pelvis rides up over the leg that stands, so that this leg is nearly straight, as in a healthy walk."""
    x = np.asarray(x, float); n = len(S); F = {}; t = np.arange(n); way = np.sign(x[-1] - x[0]) if abs(x[-1] - x[0]) > .25 else 0
    for z in "nf":
        a = arr(S, "ank" + z); a[:, 0] += x; s = arr(S, "s" + z) if not way else np.full(n, float(way)); k = arr(S, "n" + z); k = np.full(n, float(np.median(k))) if way else k; tilt = arr(S, "tilt" + z); st = stance(S, z, low); tilt = tilt - .16 * np.tanh(tilt / .16)  # markers never lie quite level: a foot that is meant flat is flat
        on = np.zeros(n, bool); goal = a.copy(); R = []
        for i, j in runs(st):
            if j - i < max(3, .08 * fps): continue
            if R and i - R[-1][1] <= max(2, .07 * fps): R[-1][1] = j   # a flicker inside one step
            else: R.append([i, j])
        for i, j in R:
            w = np.exp(-(tilt[i:j] / .18) ** 2) + 1e-4; o = np.argsort(a[i:j, 0]); A = a[i:j, 0][o][np.searchsorted(np.cumsum(w[o]), w.sum() / 2)]  # where the flat foot is
            v = np.clip(tilt[i:j], heel, None); q = float(np.median(s[i:j])); s[i:j] = q; tilt[i:j] = v; gx, gy = roll(A, q * float(np.median(k[i:j])), v); goal[i:j, 0] = gx; goal[i:j, 1] = gy; on[i:j] = True
        e = goal - a; I = [(i, j) for i, j in R]  # in the air the foot takes over from one anchor to the next
        for (i0, j0), (i1, j1) in zip([(0, 0)] + I, I + [(n, n)]):
            if i1 <= j0: continue
            u = ss((t[j0:i1] - j0 + 1) / (i1 - j0 + 1))[:, None]; p = e[j0 - 1] if j0 else (e[i1] if i1 < n else 0 * e[0]); q = e[i1] if i1 < n else p; g = a[j0:i1] + p * (1 - u) + q * u
            if j0 and i1 < n:  # the free foot swings as people's do: speed grows and falls like a bell, and it rests before it takes weight
                T_ = i1 - j0 + 1; w = t[1:T_] / T_; v0 = (goal[j0 - 1, 0] - goal[j0 - 2, 0]) * T_ if j0 > 1 else 0.0; D = goal[i1, 0] - goal[j0 - 1, 0]
                g[:, 0] = goal[j0 - 1, 0] + v0 * w * (1 - w) ** 3 * (1 + 3 * w) + D * ss(w)
            c, sn = np.cos(tilt[j0:i1]), np.sin(tilt[j0:i1]); g[:, 1] = np.maximum(g[:, 1], SOLE * c + np.where(sn > 0, TOE, HEEL) * np.abs(sn) + .001 + .014 * np.sin(np.pi * (t[j0:i1] - j0 + 1) / (i1 - j0 + 1)) ** .5 * (1 if j0 and i1 < n else 0)); goal[j0:i1] = g
        F[z] = dict(a=goal, s=s, k=k, tilt=tilt, on=on)
    # the pelvis goes down where a leg is too short, softly and before it is needed
    m = (THIGH + SHIN) * .993; need = np.zeros(n)
    for z in "nf":
        h = arr(S, "hip" + z); dx = F[z]["a"][:, 0] - (h[:, 0] + x); need = np.maximum(need, h[:, 1] - (F[z]["a"][:, 1] + np.sqrt(np.maximum(m * m - dx * dx, .01))))
    r = max(1, round(.09 * fps)); drop = gaussian_filter1d(-minimum_filter1d(-need, 2 * r + 1, mode="nearest"), r * .5, mode="nearest"); drop = np.maximum(drop, need)
    if tall:
        top = np.full(n, np.inf); hy = np.zeros(n)
        for z in "nf":
            h = arr(S, "hip" + z); dx = F[z]["a"][:, 0] - (h[:, 0] + x); y = F[z]["a"][:, 1] + np.sqrt(np.maximum((m * .998) ** 2 - dx * dx, .01)) - h[:, 1]
            top = np.where(F[z]["on"], np.minimum(top, y), top)
        ok = np.isfinite(top); top = np.interp(t, t[ok], top[ok]) if ok.any() else -drop; q = gaussian_filter1d(np.clip(top, -.08, .06), .055 * fps, mode="nearest"); drop = np.maximum(drop * (1 - tall) - q * tall, need)
    T = lambda q: (float(q[0]), float(q[1])); K = {}
    for z in "nf":
        h = arr(S, "hip" + z); h[:, 1] -= drop; a = F[z]["a"].copy(); a[:, 0] -= x; K[z] = h, legs(h, a, F[z]["s"]), a
    out = []
    for i, b in enumerate(S):
        d = {q: (getattr(b, q)[0], getattr(b, q)[1] - float(drop[i])) for q in UPPER}
        for z in "nf":  # arms keep their bones too
            a, e, w = (np.array(d[q + z]) for q in ("sh", "el", "wr")); f = w - e; e = a + (e - a) * min(1, UP / max(hypot(*(e - a)), 1e-6)); d["el" + z] = T(e); d["wr" + z] = T(e + f * min(1, FORE / max(hypot(*f), 1e-6)))
        for z in "nf": h, k, a = K[z]; d.update({"hip" + z: T(h[i]), "knee" + z: T(k[i]), "ank" + z: T(a[i]), "tilt" + z: float(F[z]["tilt"][i]), "s" + z: float(F[z]["s"][i]), "n" + z: float(F[z]["k"][i])})
        out.append(replace(b, **d))
    return out, x


NUM = [f for f in Skel.__dataclass_fields__ if f != "back"]
def pack(S): return np.array([np.concatenate([np.atleast_1d(np.asarray(getattr(s, f), float)) for f in NUM]) for s in S])
def unpack(A, back=False):
    o = []
    for r in A:
        d = {}; i = 0
        for f in NUM:
            if f in ("wide", "tiltf", "sf", "nf", "tiltn", "sn", "nn", "turn", "nod", "roll", "sway", "swing"): d[f] = float(r[i]); i += 1
            else: d[f] = (float(r[i]), float(r[i + 1])); i += 2
        for z in "nf": d["s" + z] = 1.0 if d["s" + z] >= 0 else -1.0
        o.append(Skel(back=back, **d))
    return o


@lru_cache(32)
def cycle(name, view, easy):
    """One endless round of a recording: poses, metres; its end is led softly into its beginning."""
    S, x = M.play(name, view=view, upright=1.0 if easy else .25); x = np.abs(x - x[0]); i, j, _ = B._loop(name)
    if j - i < 8: i, j = 0, 22   # the short recordings of runners hold one round
    P = pack([B.stroll(k, view) for k in range(len(S))] if easy else B.plumb(S)); C = P[i:j].copy(); m = min(10, i, (j - i) // 4)
    if m > 1: u = ss(np.arange(1, m + 1) / (m + 1))[:, None]; C[-m:] = C[-m:] * (1 - u) + P[i - m:i] * u
    return C, x[i:j + 1] - x[i]


def go(name="walk", seconds=3.0, fps=30, view=14.0, rate=1.0, start=0.0, stop=0.0, stand=None, tall=None):
    """start, stop: seconds in which the person gets going from standing, and comes to rest. stand: the Skel to stand in."""
    N = round(seconds * fps); seconds += 0 if stop else .8  # the step after the last picture says where the last foot lands
    C, X = cycle(name, view, name == "walk"); L = len(C); t = np.arange(round(seconds * fps)) / fps; g = np.ones(len(t))
    if start: g = np.minimum(g, ss((t + 1e-9) / start))
    if stop: g = np.minimum(g, ss((seconds - .35 - t) / stop))
    q = np.cumsum(g) * 30 * rate / fps; q -= q[0]; k, f = np.divmod(q, L)
    A = CubicSpline(np.arange(L + 1), np.vstack([C, C[:1]]), bc_type="periodic")(f); x = k * X[-1] + np.interp(f, np.arange(L + 1), X)
    if start or stop:
        if stand is None: stand = B.body(.3, np.array([1., 0, 0]), np.array([0, 0, 1.]), face=view, life=0)[0]
        Z = pack([stand])[0]; w = ss(g / .75)[:, None]; lift = {}
        for z, a, b in (("n", .40, .55), ("f", .0, .40)):  # one foot after the other steps to its place; none is dragged there
            v = ss((g - a) / b)[:, None]; o = 0
            for q in NUM:
                m = 1 if q in ("wide", "tiltf", "sf", "nf", "tiltn", "sn", "nn", "turn", "nod", "roll", "sway", "swing") else 2
                if q in ("ank" + z, "tilt" + z): lift[o] = v, q
                o += m
        Q = A * w + Z * (1 - w)
        for o, (v, q) in lift.items():
            m = 2 if q.startswith("ank") else 1; Q[:, o:o + m] = A[:, o:o + m] * v + Z[o:o + m] * (1 - v)
            if m == 2: Q[:, o + 1] += .045 * np.sin(np.pi * v[:, 0])
        A = Q
    S, x = plant(unpack(A), x, fps, tall=(1.0 if name in ("walk", "happy") else .5 if not name.startswith("run") else 0.0) if tall is None else tall)
    return S[:N], x[:N]
