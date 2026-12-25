"""Faces that change the way faces do.

    from stickman.cinema.faces import Face
    f = Face("calm", seed=3).to(1.0, "surprise").to(2.1, "worry", strength=.8).look(.9, .7, .1)
    rig.draw_skel(who, skel, f.act(t), px)          # lips from the voice: f.act(t, lips=("a", .8))

A mood is a set of numbers (MOODS), so any mood can be had by half, and one flows into the next. Parts do not move together:
the eyes go first, then the brows, then the mouth, and each comes to rest in its own time. Moods may lean to one side.
Nobody's lips move unless lips= is given. Every person blinks by his own seed.
"""
from functools import lru_cache
from math import exp, sin, cos, sqrt
import numpy as np
from stickman.stick import shape, mixed
from stickman.cinema.rig import Act

KEYS = "brow lift skew lids squint cheek eyes".split()
# eyes lead, brows follow, the mouth is last: delay in seconds, speed (1/s) and damping (under 1: goes a little too far and settles)
PART = dict(gaze=(-.07, 26, 1.0), eyes=(0.0, 20, .82), lids=(0.0, 20, .95), squint=(0.0, 13, 1.0), brow=(.03, 13, .85), lift=(.02, 14, .75), skew=(.03, 11, .9), cheek=(.08, 10, 1.0), mouth=(.09, 11, .9))
m = lambda name, **k: dict(mouth=shape(name), **{**dict.fromkeys(KEYS, 0.0), "lids": .12, **k})
MOODS = dict(calm=m("flat"), content=dict(m("smile", lids=.14, cheek=.25, lift=.1), mouth=mixed("flat", "smile", .55)), joy=m("grin", lift=.35, cheek=.75, lids=.05), smile=m("smile", cheek=.45, lids=.10, lift=.15, skew=.06),
    surprise=m("o", eyes=1.0, lids=0.0, lift=.95, brow=.10), wonder=dict(m("o", eyes=.55, lids=.02, lift=.70, skew=.12), mouth=mixed("flat", "o", .55)), worry=dict(m("sad", eyes=.30, lids=.08, lift=.40, brow=.85, skew=.05), mouth=mixed("flat", "sad", .75)),
    fear=dict(m("e", eyes=1.0, lids=0.0, lift=.60, brow=1.0), mouth=mixed("sad", "teeth", .45)), sad=m("sad", brow=.95, lids=.34, lift=.10), anger=m("sad", brow=-.95, lids=.22, lift=-.25, skew=.05),
    doubt=dict(m("flat", brow=-.10, lift=.12, skew=.42, squint=.12, lids=.18), mouth=mixed("flat", "sad", .35)), tired=m("flat", lids=.46, brow=.30, lift=-.05), think=m("flat", brow=-.25, lids=.22, skew=.20))


def respond(dt, w, z):
    """How much of a change has happened dt seconds after it began: a weight on a spring, starting from rest."""
    if dt <= 0: return 0.0
    if z >= .999: return 1 - exp(-w * dt) * (1 + w * dt)
    d = w * sqrt(1 - z * z); return 1 - exp(-z * w * dt) * (cos(d * dt) + z * w / d * sin(d * dt))


class Face:
    def __init__(s, mood="calm", seed=1, strength=1.0):
        s.seed, s.first, s.K, s.G = seed, s.vector(mood, strength), [], []; r = np.random.default_rng(seed * 7919 + 13); s.blinks = np.cumsum(np.clip(r.gamma(3.0, 1.15, 400), .9, 8.0)); s.long = r.random(400) < .12

    @staticmethod
    def vector(mood, k=1.0):
        a, b = MOODS["calm"], MOODS[mood] if isinstance(mood, str) else mood
        return {q: (tuple(x + (y - x) * k for x, y in zip(a[q], b[q])) if q == "mouth" else a[q] + (b[q] - a[q]) * k) for q in a}

    def to(s, t, mood, strength=1.0, slow=1.0): s.K.append((t, s.vector(mood, strength), slow)); s.K.sort(key=lambda q: q[0]); return s
    def look(s, t, x, y=0.0): s.G.append((t, (x, y))); s.G.sort(key=lambda q: q[0]); return s

    def track(s, q, t, first, keys):
        """Every change adds itself to what was there, so a new one may begin before the last is over, without a jump."""
        late, w, z = PART[q]; v = p = np.asarray(first, float)
        for a, b, slow in keys: b = np.asarray(b, float); v = v + (b - p) * respond((t - a - late) / slow, w, z); p = b
        return v

    def blink(s, t):
        o = 0.0; i = int(np.searchsorted(s.blinks, t))
        for j in (i - 1, i):
            if 0 <= j < len(s.blinks): u = t - s.blinks[j]; n = .17 if s.long[j] else .10; o = max(o, np.clip((u + .07) / .07, 0, 1) if u < 0 else np.clip(1 - (u - .03) / n, 0, 1))
        return float(o * o * (3 - 2 * o))

    def values(s, t):
        v = {q: float(s.track(q, t, s.first[q], [(a, k[q], w) for a, k, w in s.K])) for q in KEYS}
        v["mouth"] = tuple(s.track("mouth", t, s.first["mouth"], [(a, k["mouth"], w) for a, k, w in s.K])); g = s.track("gaze", t, (0.0, 0.0), [(a, k, 1.0) for a, k in s.G])
        v["gaze"] = (float(g[0]), float(g[1])); v["blink"] = s.blink(t); return v

    def act(s, t, lips=None, **k):
        """lips: (shape, how far open) of the sound that is spoken now; None keeps the mouth to the mood."""
        v = s.values(t); r = lambda x, n=40: round(float(x) * n) / n; mo = v["mouth"]
        if lips and lips[0] not in ("_", "rest"): b = shape(*lips); mo = tuple(p + (q - p) * .85 for p, q in zip(mo, b))
        lid = v["lids"] + (1 - v["lids"]) * v["blink"]
        return Act(**{**dict(glide=True,mouth=tuple(round(float(x), 3) for x in mo), eyes=r(np.clip(v["eyes"], 0, 1.05)), lids=r(np.clip(lid, 0, 1)), brow=r(np.clip(v["brow"], -1, 1.05)), lift=r(v["lift"]), skew=r(v["skew"]), squint=r(v["squint"] * (1 - v["blink"])), cheek=r(np.clip(v["cheek"], 0, 1)), gaze=(r(v["gaze"][0], 24), r(v["gaze"][1], 24))), **k})

    def controls(s, ts):
        """For qa.face(): the slow controls of the face, without blinks, which are meant to be quick."""
        return np.array([[*(s.values(t)[q] for q in ("brow", "lift", "cheek", "eyes", "lids")), *(np.array(s.values(t)["mouth"][:3]) * 8)] for t in ts])
