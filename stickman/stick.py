"""Ink characters: a small vector rig drawn with cairo. Round heads, bean bodies, noodle limbs, Bangla clothes.

A Look is who someone is, a Pose is one drawing. draw() returns a picture for render.Card and remembers it, so a
drawing that is held costs nothing. Units are metres; a grown person stands about 1.7 m.
"""
from dataclasses import dataclass, replace, fields
from functools import lru_cache
from math import sin, cos, pi, hypot, atan2, acos
import json
from pathlib import Path
import numpy as np

try:  # the Windows package brings its own cairo library
    import cairo as cr
except ImportError:
    import cairocffi as cr

INK = "2a1c1a"
HIP, TORSO, HEAD, LEG = 0.655, 0.56, 0.90, 0.72  # metres and head scale: head, body and legs share the height about 30 : 31 : 39
WIDE, TALL, FOOT = 2.6, 2.7, 0.22  # picture size in metres and the space under the feet


@dataclass(frozen=True)
class Look:
    name: str = "mama"
    skin: str = "fbe3c6"
    hair: str = "2b2322"
    style: str = "short"  # short, bald, spiky, bun, long, none
    top: str = "f4f1e8"
    wear: str = "genji"  # genji, shirt, panjabi, police, saree, tee
    low: str = "lungi"  # lungi, none
    low_color: str = "2f6f8f"
    low_line: str = "f0d9a0"
    scarf: str = "c8322f"  # gamcha; empty for none
    hat: str = ""  # tupi, police, cap
    hat_color: str = "f7f5ee"
    beard: str = ""  # moustache, full, stubble
    beard_color: str = "2b2322"
    glasses: str = ""  # round, dark
    belly: float = 1.0
    size: float = 1.0
    trim: str = "c8322f"  # tie, orna or border
    lashes: bool = False  # drawn as a woman: lashes, fine brows, waist
    lips: str = ""  # lipstick
    shoes: str = ""  # colour of the shoes; empty leaves them in ink
    streak: str = ""  # lighter strands in the hair
    iris: str = ""  # eye colour; empty for plain ink eyes
    extra: tuple = ()  # names of your own drawings, see extra()


CAST = dict(
    mama=Look(),
    chacha=Look("chacha", style="bald", hair="d9d6cf", wear="panjabi", top="e9e4d6", low="none", scarf="", hat="tupi", beard="full", beard_color="ecebe6", glasses="round"),
    police=Look("police", wear="police", top="4d6b8a", low="none", scarf="", hat="police", hat_color="23395b", beard="moustache", belly=1.22),
    student=Look("student", style="spiky", wear="tee", top="e9a21b", low="none", scarf=""),
    apa=Look("apa", style="bun", wear="saree", top="b3204d", low="none", low_color="f0b429", scarf=""),
    cha=Look("cha", style="short", wear="shirt", top="3f8f6b", low_color="7a3b66", low_line="e8c9d8", scarf="d9842b", beard="stubble", belly=1.1),
    boss=Look("boss", style="short", wear="shirt", top="f3efe6", low="none", scarf="", glasses="dark", beard="moustache", belly=1.45),
)


CHOICES = dict(style="short bald spiky bun long pony braid curly messy jata none", wear="genji shirt panjabi police saree tee suit kameez jersey pyjama layers hoodie bare gown", low="lungi none dhuti langot", hat="tupi police cap", beard="moustache full chin stubble long", glasses="round dark")


def look(name, row):
    """A Look from plain values, checked, so that a typing mistake is named instead of drawn wrong."""
    base = row.pop("like", None)
    if base is not None:
        if base not in CAST:
            raise ValueError(f"{name}: there is no character called {base!r} to start from")
    else:
        row = {"scarf": "", "low": "none", **row}
    names = {f.name for f in fields(Look)}
    for k, v in row.items():
        if k not in names:
            raise ValueError(f"{name}: unknown entry {k!r}; use {', '.join(sorted(names - {'name'}))} or like")
        if k in CHOICES and v and v not in CHOICES[k].split():
            raise ValueError(f"{name}: {k} cannot be {v!r}; choose {CHOICES[k].replace(' ', ', ')}")
        if k in ("skin", "hair", "top", "low_color", "low_line", "scarf", "trim", "lips", "shoes", "streak", "iris", "hat_color", "beard_color") and v:
            v = row[k] = str(v).lstrip("#").lower()
            if len(v) != 6 or any(c not in "0123456789abcdef" for c in v):
                raise ValueError(f"{name}: {k} must be a colour like f4b183")
    row["extra"] = tuple(row.get("extra", ()))
    return replace(CAST[base] if base else Look(), **{**row, "name": name})


def add_cast(path):
    """Read characters from one JSON file, {name: {entry: value}}, into CAST."""
    for name, row in json.loads(Path(path).read_text("utf-8")).items():
        if not name.startswith("_"):
            CAST[name] = look(name, dict(row))


EXTRAS = {}


def extra(name, on="head"):
    """Teach the rig a drawing of your own: @extra("crown") def crown(p, L, P): ... on is "head" or "body"."""
    def keep(f):
        EXTRAS[name] = on, f
        return f
    return keep


PROPS = {}


def hold(name):
    """Teach the rig a thing for the right hand: @hold("lamp") def lamp(p, x, y, P): ... (x, y) is the hand."""
    def keep(f):
        PROPS[name] = f
        return f
    return keep


def _extras(on, p, L, P):
    for name in L.extra:
        if name not in EXTRAS:
            raise ValueError(f"{L.name}: nobody has drawn the extra {name!r} yet; define it with @stick.extra")
        if EXTRAS[name][0] == on or on == "back" and name + "@back" in EXTRAS:
            p.k.save(); EXTRAS[name + "@back" if on == "back" else name][1](p, L, P); p.k.restore()


@dataclass(frozen=True)
class Pose:
    x: float = 0.0
    y: float = 0.0  # hips up or down from standing
    lean: float = 0.0  # radians, positive to the right of the picture
    turn: float = 0.35  # face direction: -1 left, 0 to us, 1 right
    nod: float = 0.0  # -1 down, 1 up
    roll: float = 0.0
    squash: float = 0.0
    hl: tuple = (-0.29, -0.50)  # hands from the middle of the shoulders
    hr: tuple = (0.29, -0.50)
    el: float = 0.0  # elbow side; 0 picks the natural one, outward and down
    er: float = 0.0
    fl: tuple = (-0.085, 0.0)
    fr: tuple = (0.085, 0.0)
    kl: float = -0.4
    kr: float = 0.4
    brow: float = 0.0  # -1 angry, 1 worried
    lift: float = 0.0  # brows up
    lids: float = 0.12  # 0 wide open, 1 shut
    gaze: tuple = (0.0, 0.0)
    eyes: str = "dot"  # dot, wide, happy, shut
    mouth: str = "flat"  # flat, smile, grin, sad, o, a, e, m, teeth, shout
    open: float = 1.0  # how far a speaking mouth opens
    sweat: float = 0.0
    tear: float = 0.0
    prop: str = ""  # cup, phone, bag or one of your own (see hold) in the right hand
    front: bool = True  # right arm in front of the body


def blend(a, b, u):
    """Between two poses. Words such as the mouth change half way."""
    if u <= 0:
        return a
    if u >= 1:
        return b
    d = {}
    for f in fields(Pose):
        p, q = getattr(a, f.name), getattr(b, f.name)
        if isinstance(p, bool) or isinstance(p, str):
            d[f.name] = p if u < 0.5 else q
        elif isinstance(p, tuple):
            d[f.name] = tuple(i + (j - i) * u for i, j in zip(p, q))
        else:
            d[f.name] = p + (q - p) * u
    return Pose(**d)


def snap(t, t0, d=0.22, over=0.14):
    """Pose change with a small overshoot: 0 before t0, 1 after."""
    u = (t - t0) / d
    if u <= 0:
        return 0.0
    if u >= 1.8:
        return 1.0
    return float(1 - np.exp(-4.2 * u) * np.cos(4.6 * u) * (1 - over * 0)) if u < 1.8 else 1.0


def act(t, *keys):
    """keys: (time, Pose). Each pose is reached fast and settles, the way inked cartoons move."""
    p = keys[0][1]
    for t0, q in keys[1:]:
        u = snap(t, t0)
        if u > 0:
            p = q if u == 1 else mix(p, q, u)
    return p


def mix(a, b, u):
    """blend() that may pass its target a little."""
    r = blend(a, b, min(u, 0.9999))
    if u <= 1:
        return r
    k = {f.name: getattr(b, f.name) + (getattr(b, f.name) - getattr(a, f.name)) * (u - 1) for f in fields(Pose) if type(getattr(b, f.name)) is float}
    for n in ("hl", "hr"):
        k[n] = tuple(q + (q - p) * (u - 1) for p, q in zip(getattr(a, n), getattr(b, n)))
    return replace(b, **k)


def walk(t, base=Pose(), rate=1.9, stride=0.30, turn=0.8):
    """Walk cycle in place; move the card by speed(rate, stride) metres each second."""
    a = 2 * pi * rate / 2 * t
    s = 1 if turn >= 0 else -1
    foot = lambda q: (s * stride * cos(q), max(0.0, sin(q)) * 0.13)
    return replace(base, turn=turn, y=0.028 * cos(2 * a) - 0.02, lean=0.05 * s + 0.015 * sin(2 * a), roll=0.03 * sin(a),
                   fl=foot(a), fr=foot(a + pi), kl=0.75 * s, kr=0.75 * s,
                   hl=(-0.10 + s * 0.24 * cos(a + pi), -0.34 + 0.05 * abs(cos(a))), hr=(0.10 + s * 0.24 * cos(a), -0.34 + 0.05 * abs(cos(a))), el=-0.6 * s, er=-0.6 * s)


def pedal(turn, front=True, base=Pose()):
    """On a rickshaw saddle. turn is the crank angle in radians; put the card at the saddle, 0.44 m up."""
    f = lambda a: ((0.02 if front else 0.10) + 0.13 * sin(a) * (0 if front else 1), 0.02 + 0.155 * cos(a))
    a, b = f(turn), f(turn + pi)
    if front:
        return replace(base, fl=(-0.15, a[1]), fr=(0.15, b[1]), kl=-0.7, kr=0.7, hl=(-0.33, -0.28), hr=(0.33, -0.28), y=0.012 * sin(2 * turn) - 0.12, lean=0.035 * sin(turn), roll=-0.03 * sin(turn))
    return replace(base, fl=a, fr=b, kl=0.9, kr=0.9, hl=(0.42, -0.16), hr=(0.46, -0.18), lean=0.18 + 0.03 * sin(2 * turn), turn=0.85)


def speed(rate=1.9, stride=0.30):
    return 2 * stride * rate


def alive(p, t, seed=0.0):
    """Breath, blinks and tiny weight shifts on top of any pose."""
    q = t + seed * 1.7
    b = (q * 0.37 + 0.31 * sin(q * 0.21)) % 1.0
    p = replace(p, squash=p.squash + 0.012 * sin(q * 2.6), roll=p.roll + 0.012 * sin(q * 1.1), hl=(p.hl[0], p.hl[1] + 0.008 * sin(q * 2.6)), hr=(p.hr[0], p.hr[1] + 0.008 * sin(q * 2.6 + 0.5)))
    return replace(p, lids=1.0) if b < 0.035 else p


# ---- drawing ------------------------------------------------------------------------------------------------------
def _rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def _shade(h, k):
    return tuple(min(1.0, max(0.0, c * k)) for c in _rgb(h))


class Pen:
    def __init__(self, px, w=WIDE, h=TALL, foot=FOOT):
        s = px / h
        self.W, self.H = int(round(w * s)), int(px)
        self.s = cr.ImageSurface(cr.FORMAT_ARGB32, self.W, self.H)
        self.k = k = cr.Context(self.s)
        k.scale(s, -s); k.translate(w / 2, foot - h)
        k.set_line_cap(cr.LINE_CAP_ROUND); k.set_line_join(cr.LINE_JOIN_ROUND)

    def image(self):
        self.s.flush()
        a = np.frombuffer(self.s.get_data(), "u1").reshape(self.H, self.W, 4)
        return np.ascontiguousarray(a[:, :, [2, 1, 0, 3]])

    def ink(self, w, c=INK, a=1.0, keep=False):
        k = self.k
        k.set_source_rgba(*_rgb(c), a); k.set_line_width(w)
        (k.stroke_preserve if keep else k.stroke)()

    def soft(self, c, x0, y0, x1, y1, lo=0.80, hi=1.05):
        """Painted fill: light from (x1, y1), shade at (x0, y0)."""
        g = cr.LinearGradient(x0, y0, x1, y1)
        g.add_color_stop_rgb(0, *[a * b for a, b in zip(_shade(c, lo), (1, 0.97, 1.03))])
        g.add_color_stop_rgb(0.45, *_rgb(c))
        g.add_color_stop_rgb(1, *_shade(c, hi))
        self.k.set_source(g)

    def oval(self, x, y, rx, ry, roll=0.0):
        k = self.k
        k.save(); k.translate(x, y); k.rotate(roll); k.scale(rx, ry); k.new_sub_path(); k.arc(0, 0, 1, 0, 2 * pi); k.restore()

    def curve(self, pts, closed=False):
        """Smooth line through points."""
        p = np.asarray(pts, float)
        n = len(p)
        k = self.k
        k.move_to(*p[0])
        for i in range(n if closed else n - 1):
            a, b, c, d = (p[(i + j) % n] if closed else p[min(max(i + j, 0), n - 1)] for j in (-1, 0, 1, 2))
            q, r = b + (c - a) / 6, c - (d - b) / 6
            k.curve_to(*q, *r, *c)
        if closed:
            k.close_path()


def limb(a, b, length, bend):
    """Joint between a and b, plus the reachable end."""
    d = hypot(b[0] - a[0], b[1] - a[1])
    if d > length * 0.998:
        b = (a[0] + (b[0] - a[0]) * length * 0.998 / d, a[1] + (b[1] - a[1]) * length * 0.998 / d)
        d = length * 0.998
    h = (max(0.0, (length / 2) ** 2 - (d / 2) ** 2)) ** 0.5 * bend
    ux, uy = ((b[0] - a[0]) / max(d, 1e-6), (b[1] - a[1]) / max(d, 1e-6))
    return ((a[0] + b[0]) / 2 + uy * h, (a[1] + b[1]) / 2 - ux * h), b


@lru_cache(maxsize=80)
def draw(look, pose, px=900):
    p = Pen(px)
    figure(p, look, pose)
    return p.image()


def figure(p, L, P):
    k = p.k
    k.save(); k.scale(L.size, L.size)
    o = 0.036  # outline
    hip = np.array([P.x, HIP + P.y])
    up = np.array([sin(P.lean), cos(P.lean)])
    side = np.array([up[1], -up[0]])
    tall, fat = TORSO * (1 - P.squash), 0.196 * L.belly * (1 + 0.6 * P.squash)
    B = lambda x, y: tuple(hip + side * x + up * y)
    sho = np.array(B(0, tall * 0.80))
    head = np.array(B(P.turn * 0.03, tall + 0.190))
    robe = L.wear in ("panjabi", "saree", "kameez", "gown")
    _back(p, L, P, head, o)

    def leg(f, bend, dx):
        a = B(dx, 0.06)
        q = (f[0], f[1] + 0.035)
        d = hypot(q[0] - a[0], q[1] - a[1])
        # A leg that carries weight is straight; only a lifted foot or a crouch bends the knee.
        j, e = limb(a, q, LEG if f[1] > 0.02 or P.y < -0.06 else max(0.30, d * 1.0035), bend)
        p.curve([a, j, e]); p.ink(0.044)
        # A flat foot: level sole, toes to the side the body faces, or outwards when it faces us.
        s = (1 if P.turn > 0 else -1) if abs(P.turn) > 0.22 else (1 if dx > 0 else -1)
        y = e[1] - 0.034
        if L.shoes:
            k.move_to(e[0] - s * 0.036, y); k.line_to(e[0] - s * 0.036, y + 0.052); k.line_to(e[0] + s * 0.024, y + 0.052); k.curve_to(e[0] + s * 0.05, y + 0.044, e[0] + s * 0.104, y + 0.044, e[0] + s * 0.104, y); k.close_path()
            k.set_source_rgb(*_rgb(L.shoes)); k.fill_preserve(); p.ink(0.022); k.move_to(e[0] - s * 0.036, y); k.line_to(e[0] + s * 0.104, y); p.ink(0.022)
        else:
            k.move_to(e[0] - s * 0.012, y + 0.018); k.line_to(e[0] + s * 0.080, y + 0.018); p.ink(0.046)

    def arm(h, bend, s):
        a = tuple(sho + side * s * fat * 0.80)
        q = tuple(np.array(sho) + h)
        if not bend:
            bend = max((-1, 1), key=lambda b: (lambda j: s * j[0] - 0.55 * j[1])(limb(a, q, 0.66, b)[0]))
        j, e = limb(a, q, 0.66, bend)
        if L.wear not in ("genji", "bare"):
            full = L.wear in ("panjabi", "suit", "pyjama", "gown")
            m = tuple((np.array(a) * 0.45 + np.array(j) * 0.55)) if not full else tuple(np.array(j) * 0.35 + np.array(e) * 0.65)
            q = [a, m] if not full else [a, j, m]
            p.curve([a, j, e]); p.ink(0.046)
            p.curve(q); p.ink(0.125)
            p.curve(q); k.set_source_rgb(*_shade(L.top if L.wear != "saree" else L.low_color, 0.93)); k.set_line_width(0.125 - 1.5 * o); k.stroke()
        else:
            p.curve([a, j, e]); p.ink(0.046)
        p.oval(*e, 0.037, 0.037); k.set_source_rgb(*_rgb(INK)); k.fill()
        return e

    far = arm(P.hl, P.el, -1)
    leg(P.fl, P.kl, -0.075); leg(P.fr, P.kr, 0.075)

    if L.low in ("dhuti", "langot"):
        _wrap(p, L, P, B, fat, o)
    # clothes below the belt move with the feet
    if L.low == "lungi" or robe:
        y0 = 0.20 if L.low == "lungi" and not robe else (0.10 if L.wear == "saree" else 0.15 if L.wear == "gown" else 0.47 if L.low == "dhuti" else 0.36)
        a, b = min(P.fl[0], P.fr[0]) - 0.085, max(P.fl[0], P.fr[0]) + 0.085
        a, b = min(a, P.x - fat * 0.98), max(b, P.x + fat * 0.98)
        if L.wear == "kameez":  # flares out
            a, b = P.x - fat * 1.36, P.x + fat * 1.36
        up_ = max(P.fl[1], P.fr[1]) * 0.5
        col = L.low_color if not robe or L.wear == "saree" else L.top
        q = [B(-fat * 0.96, 0.16), (a, y0 + up_ * 0.3), ((a + b) / 2, y0 - 0.025), (b, y0 + up_), B(fat * 0.96, 0.16)]

        def skirt():
            k.move_to(*q[0]); k.curve_to(q[0][0] - 0.02, q[0][1] - 0.12, q[1][0], q[1][1] + 0.14, *q[1])
            k.curve_to(q[1][0] + 0.08, q[1][1] - 0.03, q[2][0] - 0.06, q[2][1], *q[2]); k.curve_to(q[2][0] + 0.06, q[2][1], q[3][0] - 0.08, q[3][1] - 0.03, *q[3])
            k.curve_to(q[3][0], q[3][1] + 0.14, q[4][0] + 0.02, q[4][1] - 0.12, *q[4]); k.close_path()
        skirt(); p.soft(col, a, y0, b, y0 + 0.4); k.fill()
        k.save(); skirt(); k.clip()
        if L.low == "lungi" and not robe:
            for i in range(9):
                u = i / 8
                k.move_to(*(np.array(q[0]) * (1 - u) + np.array(q[4]) * u)); k.line_to(a + (b - a) * u, y0 - 0.03); p.ink(0.011, L.low_line, 0.75)
            for i in range(6):
                y = y0 + 0.02 + i * 0.075
                k.move_to(a - 0.1, y); k.curve_to(a, y - 0.02, b, y - 0.02, b + 0.1, y); p.ink(0.011, L.low_line, 0.75)
        elif L.wear == "kameez":
            k.move_to(a - 0.1, y0 + 0.040); k.curve_to(a, y0 + 0.012, b, y0 + 0.012, b + 0.1, y0 + 0.040 + up_); p.ink(0.034, L.trim)
            for i in range(9):
                u = i / 8
                p.oval(a + (b - a) * u, y0 + 0.085 - 0.018 * sin(pi * u), 0.009, 0.013); k.set_source_rgb(*_rgb(L.trim)); k.fill()
        elif L.wear == "saree":
            k.move_to(a - 0.1, y0 + 0.035); k.curve_to(a, y0 + 0.01, b, y0 + 0.01, b + 0.1, y0 + 0.035 + up_); p.ink(0.05, L.top)
        fold = (a + b) / 2 + 0.05 * (1 if P.turn > 0 else -1)
        k.move_to(fold, y0 - 0.03); k.curve_to(fold + 0.02, y0 + 0.1, fold - 0.02, y0 + 0.2, fold, y0 + 0.34); p.ink(0.012, INK, 0.55)
        k.restore()
        skirt(); p.ink(o)

    # body: a bean
    waist, low = (0.80, 1.0) if L.lashes else (0.97, 1.0)

    def bean():
        p.curve([B(-fat * low, 0.13), B(-fat * waist, tall * 0.52), B(-fat * 0.80, tall * 0.86), B(-fat * 0.35, tall * 0.985), B(fat * 0.35, tall * 0.985), B(fat * 0.80, tall * 0.86), B(fat * waist, tall * 0.52), B(fat * low, 0.13), B(fat * 0.80, 0.022), B(0, -0.012), B(-fat * 0.80, 0.022)], True)
    base = L.skin if L.wear in ("genji", "bare") else L.top
    bean(); p.soft(base, *B(-fat, 0), *B(fat, tall)); k.fill()
    k.save(); bean(); k.clip()
    line = lambda *q, w=0.013, c=INK, a=0.9: (k.move_to(*B(*q[0])), [k.line_to(*B(*z)) for z in q[1:]], p.ink(w, c, a))
    mid = P.turn * fat * 0.45
    if L.wear == "genji":
        def vest():
            k.move_to(*B(-fat * 1.2, -0.1)); k.line_to(*B(-fat * 1.2, tall * 0.56)); k.curve_to(*B(-fat * 0.70, tall * 0.60), *B(-fat * 0.62, tall * 0.8), *B(-fat * 0.60, tall * 1.1))
            k.line_to(*B(-fat * 0.30, tall * 1.1)); k.curve_to(*B(-fat * 0.26, tall * 0.66), *B(fat * 0.26, tall * 0.66), *B(fat * 0.30, tall * 1.1))
            k.line_to(*B(fat * 0.60, tall * 1.1)); k.curve_to(*B(fat * 0.62, tall * 0.8), *B(fat * 0.70, tall * 0.60), *B(fat * 1.2, tall * 0.56)); k.line_to(*B(fat * 1.2, -0.1)); k.close_path()
        vest(); p.soft(L.top, *B(-fat, 0), *B(fat, tall)); k.fill(); vest(); p.ink(0.014)
        for x in (-0.55, -0.2, 0.15, 0.5):
            line((x * fat, 0.02), (x * fat * 0.94, tall * 0.5), w=0.006, a=0.18)
    elif L.wear in ("shirt", "police"):
        line((mid, -0.05), (mid, tall))
        for y in (0.12, 0.26, 0.40):
            p.oval(*B(mid + 0.026, tall * y * 1.9), 0.010, 0.010); k.set_source_rgb(*_rgb(INK)); k.fill()
        for s in (-1, 1):
            k.move_to(*B(mid, tall * 0.80)); k.line_to(*B(mid + s * 0.10, tall * 0.76)); k.line_to(*B(mid + s * 0.09, tall * 1.02)); k.close_path()
            k.set_source_rgb(*_shade(L.top, 1.12)); k.fill_preserve(); p.ink(0.014)
        k.rectangle(*B(mid + 0.055, tall * 0.42), 0.085, 0.075); k.set_source_rgb(*_shade(L.top, 0.90)); k.fill_preserve(); p.ink(0.010)
        if L.wear == "police":
            line((-fat * 1.2, 0.085), (fat * 1.2, 0.085), w=0.075, c="1d1a1c", a=1); p.oval(*B(mid, 0.085), 0.034, 0.028); k.set_source_rgb(*_rgb("e2b23c")); k.fill_preserve(); p.ink(0.010)
            line((fat * 0.75, 0.10), (-fat * 0.75, tall * 0.92), w=0.030, c="1d1a1c", a=1)
            p.oval(*B(mid - 0.085, tall * 0.62), 0.024, 0.027); k.set_source_rgb(*_rgb("e2b23c")); k.fill_preserve(); p.ink(0.009)
    elif L.wear == "panjabi":
        line((mid, tall * 0.42), (mid, tall)); line((mid + 0.04, tall * 0.42), (mid + 0.04, tall), w=0.008, a=0.5)
        for y in (0.55, 0.70, 0.84):
            p.oval(*B(mid + 0.02, tall * y), 0.009, 0.009); k.set_source_rgb(*_rgb("c69a3e")); k.fill()
    elif L.wear == "saree":
        k.move_to(*B(fat * 1.1, tall * 0.25)); k.line_to(*B(-fat * 0.9, tall * 1.05)); k.line_to(*B(-fat * 0.1, tall * 1.1)); k.line_to(*B(fat * 1.3, tall * 0.62)); k.close_path()
        k.set_source_rgb(*_rgb(L.low_color)); k.fill_preserve(); p.ink(0.016)
        k.move_to(*B(fat * 1.1, tall * 0.25)); k.line_to(*B(-fat * 0.9, tall * 1.05)); p.ink(0.040, L.top)
    elif L.wear == "tee":
        k.move_to(*B(-0.09 + mid, tall * 1.02)); k.curve_to(*B(-0.05 + mid, tall * 0.84), *B(0.05 + mid, tall * 0.84), *B(0.09 + mid, tall * 1.02)); k.set_source_rgb(*_rgb(L.skin)); k.fill_preserve(); p.ink(0.013)
        line((-fat * 1.2, tall * 0.40), (fat * 1.2, tall * 0.40), w=0.09, c="fff6dc", a=1)
    elif L.wear == "jersey":
        k.move_to(*B(-0.10 + mid, tall * 1.04)); k.line_to(*B(mid, tall * 0.80)); k.line_to(*B(0.10 + mid, tall * 1.04)); k.close_path(); k.set_source_rgb(*_rgb(L.skin)); k.fill_preserve(); p.ink(0.022, L.trim)
        p.oval(*B(mid, tall * 0.40), 0.098, 0.098); k.set_source_rgb(*_rgb(L.trim)); k.fill()
        for x in (-0.88, 0.88):
            line((x * fat, -0.05), (x * fat * 0.92, tall * 0.7), w=0.028, c=L.trim, a=1)
    elif L.wear == "layers":  # open shirt over a plain tee
        k.move_to(*B(mid - 0.085, tall * 1.1)); k.line_to(*B(mid - 0.060, -0.1)); k.line_to(*B(mid + 0.075, -0.1)); k.line_to(*B(mid + 0.085, tall * 1.1)); k.close_path(); k.set_source_rgb(0.97, 0.96, 0.93); k.fill()
        for y in (0.20, 0.42, 0.64):  # checks
            line((-fat * 1.2, tall * y), (mid - 0.075, tall * y), w=0.016, c=L.trim, a=0.75); line((mid + 0.085, tall * y), (fat * 1.2, tall * y), w=0.016, c=L.trim, a=0.75)
        for x in (-0.72, 0.80):
            line((x * fat, -0.05), (x * fat, tall), w=0.016, c=L.trim, a=0.75)
        for q in (-1, 1):
            line((mid + q * 0.075, -0.05), (mid + q * 0.085, tall * 0.80), w=0.016)
            k.move_to(*B(mid + q * 0.055, tall * 1.04)); k.line_to(*B(mid + q * 0.165, tall * 0.88)); k.line_to(*B(mid + q * 0.095, tall * 0.70)); k.close_path(); k.set_source_rgb(*_shade(L.top, 1.12)); k.fill_preserve(); p.ink(0.014)
        k.move_to(*B(mid - 0.055, tall * 0.98)); k.curve_to(*B(mid - 0.03, tall * 0.72), *B(mid + 0.03, tall * 0.72), *B(mid + 0.055, tall * 0.98)); p.ink(0.012, "c9a24a")
    elif L.wear == "hoodie":
        k.move_to(*B(-0.105, tall * 0.10)); k.line_to(*B(-0.075, tall * 0.34)); k.line_to(*B(0.075, tall * 0.34)); k.line_to(*B(0.105, tall * 0.10)); k.close_path(); k.set_source_rgb(*_shade(L.top, 0.88)); k.fill_preserve(); p.ink(0.014)
        line((-fat * 1.2, 0.035), (fat * 1.2, 0.035), w=0.016, a=0.7)
        p.curve([B(-0.175, tall * 0.95), B(-0.10, tall * 0.74), B(0.10, tall * 0.74), B(0.175, tall * 0.95)]); p.ink(0.090); p.curve([B(-0.175, tall * 0.95), B(-0.10, tall * 0.74), B(0.10, tall * 0.74), B(0.175, tall * 0.95)]); p.ink(0.060, L.top)
        for q in (-1, 1):
            line((mid + q * 0.035, tall * 0.72), (mid + q * 0.045, tall * (0.50 if q > 0 else 0.44)), w=0.016, c="fbf4e4", a=1); p.oval(*B(mid + q * 0.045, tall * (0.49 if q > 0 else 0.43)), 0.011, 0.016); k.set_source_rgb(*_rgb(L.trim)); k.fill()
    elif L.wear == "pyjama":
        for i, (x, y) in enumerate(((-0.62, 0.20), (0.55, 0.14), (-0.30, 0.42), (0.62, 0.46), (-0.60, 0.68), (0.30, 0.70), (0.10, 0.28))):  # moons and stars
            c = B(x * fat, tall * y)
            if i % 2:
                p.oval(*c, 0.026, 0.026); k.set_source_rgb(*_rgb(L.trim)); k.fill(); p.oval(c[0] + 0.012, c[1] + 0.007, 0.021, 0.021); k.set_source_rgb(*_rgb(L.top)); k.fill()
            else:
                for n in range(10):
                    r = 0.024 if n % 2 == 0 else 0.010; t = pi / 2 + n * pi / 5
                    (k.line_to if n else k.move_to)(c[0] + r * cos(t), c[1] + r * sin(t))
                k.close_path(); k.set_source_rgb(*_rgb(L.trim)); k.fill()
        for y in (0.18, 0.42, 0.66):
            p.oval(*B(mid, tall * y), 0.012, 0.012); k.set_source_rgb(1, 1, 1); k.fill_preserve(); p.ink(0.006)
        for q in (-1, 1):
            k.move_to(*B(mid, tall * 0.74)); k.line_to(*B(mid + q * 0.13, tall * 0.84)); k.line_to(*B(mid + q * 0.09, tall * 1.04)); k.close_path(); k.set_source_rgb(*_shade(L.top, 1.1)); k.fill_preserve(); p.ink(0.012)
    elif L.wear == "kameez":
        k.move_to(*B(-0.085 + mid, tall * 1.04)); k.curve_to(*B(-0.05 + mid, tall * 0.80), *B(0.05 + mid, tall * 0.80), *B(0.085 + mid, tall * 1.04)); k.set_source_rgb(*_rgb(L.skin)); k.fill_preserve(); p.ink(0.024, L.trim)
        line((mid, tall * 0.30), (mid, tall * 0.80), w=0.040, c=L.trim, a=1); line((mid, tall * 0.32), (mid, tall * 0.80), w=0.022, c=L.top, a=1)
        for y in (0.36, 0.46, 0.56, 0.66):
            p.oval(*B(mid, tall * y), 0.009, 0.009); k.set_source_rgb(*_rgb(L.trim)); k.fill()
        for q in (-1, 1):
            for y in (0.40, 0.54):
                p.oval(*B(mid + q * 0.045, tall * y), 0.014, 0.008, q * 0.7); k.set_source_rgb(*_rgb(L.trim)); k.fill()
    elif L.wear == "bare":
        for q in (-1, 1):
            k.move_to(*B(mid + q * 0.030, tall * 0.80)); k.curve_to(*B(mid + q * 0.07, tall * 0.84), *B(mid + q * 0.11, tall * 0.85), *B(mid + q * 0.15, tall * 0.84)); p.ink(0.010, INK, 0.6)
            k.move_to(*B(mid + q * 0.018, tall * 0.56)); k.curve_to(*B(mid + q * 0.06, tall * 0.50), *B(mid + q * 0.11, tall * 0.52), *B(mid + q * 0.14, tall * 0.60)); p.ink(0.010, INK, 0.45)
        p.oval(*B(mid, tall * 0.29), 0.008, 0.012); k.set_source_rgb(*_rgb(INK)); k.fill()
    elif L.wear == "gown":
        for q in (-1, 1):
            line((mid + q * 0.085, tall), (mid + q * 0.050, -0.05), w=0.012, c="6a6f7c", a=0.9)
            k.move_to(*B(mid + q * 0.004, tall * 0.93)); k.line_to(*B(mid + q * 0.045, tall * 0.92)); k.line_to(*B(mid + q * 0.062, tall * 0.58)); k.line_to(*B(mid + q * 0.012, tall * 0.58)); k.close_path(); k.set_source_rgb(0.98, 0.98, 0.95); k.fill_preserve(); p.ink(0.012)
        k.move_to(*B(mid - 0.10, tall * 1.06)); k.line_to(*B(mid, tall * 0.88)); k.line_to(*B(mid + 0.10, tall * 1.06)); k.close_path(); k.set_source_rgb(0.98, 0.98, 0.95); k.fill_preserve(); p.ink(0.012)
    elif L.wear == "suit":
        k.move_to(*B(mid - 0.105, tall * 1.06)); k.line_to(*B(mid, tall * 0.22)); k.line_to(*B(mid + 0.105, tall * 1.06)); k.close_path(); k.set_source_rgb(0.98, 0.98, 0.96); k.fill_preserve(); p.ink(0.010)
        k.move_to(*B(mid - 0.026, tall * 0.86)); k.line_to(*B(mid + 0.026, tall * 0.86)); k.line_to(*B(mid + 0.046, tall * 0.44)); k.line_to(*B(mid + 0.004, tall * 0.34)); k.line_to(*B(mid - 0.040, tall * 0.44)); k.close_path(); k.set_source_rgb(*_rgb(L.trim)); k.fill_preserve(); p.ink(0.012)
        for y in (0.50, 0.62, 0.74):
            line((mid - 0.040, tall * (y - 0.04)), (mid + 0.036, tall * (y + 0.05)), w=0.012, c="f6e9c8", a=0.9)
        p.oval(*B(mid, tall * 0.88), 0.034, 0.028); k.set_source_rgb(*_shade(L.trim, 0.85)); k.fill_preserve(); p.ink(0.012)
        for q in (-1, 1):  # lapels
            k.move_to(*B(mid + q * 0.10, tall * 1.06)); k.line_to(*B(mid + q * 0.165, tall * 0.70)); k.line_to(*B(mid + q * 0.115, tall * 0.64)); k.line_to(*B(mid, tall * 0.20)); k.line_to(*B(mid + q * 0.055, tall * 0.66)); k.close_path(); k.set_source_rgb(*_shade(L.top, 1.35)); k.fill_preserve(); p.ink(0.013)
        p.oval(*B(mid + 0.02, tall * 0.10), 0.013, 0.013); k.set_source_rgb(*_rgb("e2b23c")); k.fill()
    # contact shade under the head
    g = cr.LinearGradient(*B(0, tall * 0.62), *B(0, tall)); g.add_color_stop_rgba(0, 0.12, 0.06, 0.12, 0); g.add_color_stop_rgba(1, 0.12, 0.06, 0.12, 0.34)
    k.set_source(g); bean(); k.fill()
    k.restore()
    bean(); p.ink(o)
    k.save(); k.translate(*hip); k.rotate(-P.lean); _extras("body", p, L, P); k.restore()

    if L.scarf:  # gamcha: over the neck, both ends down the chest
        s = 1 if P.turn >= 0 else -1

        def cloth(q, w):
            k.set_line_cap(cr.LINE_CAP_BUTT)
            p.curve(q); p.ink(w + 0.030)
            p.curve(q); k.set_source_rgb(*_rgb(L.scarf)); k.set_line_width(w); k.stroke()
            k.set_dash([0.007, 0.022]); p.curve(q); k.set_source_rgba(*_rgb("fbeed2"), 0.9); k.set_line_width(w); k.stroke(); k.set_dash([])
            for d in (-0.27, 0.0, 0.27):
                p.curve([(x + d * w * (0.4 if n else 1), y) for x, y, n in ((*z, 0) for z in q)]); p.ink(0.006, "fbeed2", 0.9)
            k.set_line_cap(cr.LINE_CAP_ROUND)
        for a_, b_ in ((-1, 0.62), (1, 0.80)):
            cloth([B(a_ * s * 0.115, tall * 0.98), B(a_ * s * 0.150, tall * 0.74), B(a_ * s * 0.135, tall * (0.98 - b_))], 0.088)
        cloth([B(-0.19, tall * 0.93), B(-0.10, tall * 0.845), B(0.10, tall * 0.845), B(0.19, tall * 0.93)], 0.075)

    if L.wear == "kameez":  # orna: a soft loop in front, both ends behind
        for w_, c in ((0.092, INK), (0.062, L.trim)):
            k.set_line_cap(cr.LINE_CAP_ROUND); p.curve([B(-0.185, tall * 0.92), B(-0.13, tall * 0.74), B(0.0, tall * 0.64), B(0.13, tall * 0.74), B(0.185, tall * 0.92)]); p.ink(w_, c)
        p.curve([B(-0.17, tall * 0.88), B(-0.12, tall * 0.745), B(0.0, tall * 0.655), B(0.12, tall * 0.745), B(0.17, tall * 0.88)]); p.ink(0.008, "ffffff", 0.45)
    if L.style == "braid":
        s = -1 if P.turn >= 0 else 1
        q = [head + (s * 0.20, -0.20), np.array(B(s * 0.165, tall * 0.62)), np.array(B(s * 0.150, tall * 0.16))]
        for i in range(8):
            u = i / 7
            c = (q[0] * (1 - u) ** 2 + 2 * u * (1 - u) * q[1] + q[2] * u * u)
            p.oval(*c, 0.058 - 0.022 * u, 0.046 - 0.012 * u, 0.5 * (-1) ** i); p.soft(L.hair, c[0] - 0.05, c[1] - 0.04, c[0] + 0.05, c[1] + 0.05, 0.85, 1.9); k.fill_preserve(); p.ink(0.018)
        p.oval(*(q[2] + (0, 0.02)), 0.034, 0.020); k.set_source_rgb(*_rgb(L.trim)); k.fill_preserve(); p.ink(0.012)
        p.oval(*(q[2] + (0, -0.040)), 0.026, 0.044); k.set_source_rgb(*_rgb(L.hair)); k.fill_preserve(); p.ink(0.014)

    if P.front:
        e = arm(P.hr, P.er, 1); prop(p, P.prop, e, P)
    k.save(); k.translate(*head); k.rotate(-P.lean * 0.6 - P.roll); k.scale(HEAD, HEAD)
    face(p, L, P, o)
    k.restore()
    if not P.front:
        e = arm(P.hr, P.er, 1); prop(p, P.prop, e, P)
    k.restore()


def _wrap(p, L, P, B, fat, o):
    """dhuti: pleated cotton down to the ankles, each leg wrapped. langot: a short cloth round the hips."""
    k = p.k
    (l, r) = sorted((P.fl, P.fr))
    m = (l[0] + r[0]) / 2
    w0, w1 = B(-fat * 0.97, 0.15), B(fat * 0.97, 0.15)

    def cloth():
        k.move_to(*w0)
        if L.low == "dhuti":
            a, b = (l[0] - 0.095, l[1] + 0.120), (r[0] + 0.095, r[1] + 0.120)
            k.curve_to(w0[0] - 0.03, w0[1] - 0.16, a[0] - 0.03, a[1] + 0.22, *a); k.curve_to(a[0] + 0.05, a[1] - 0.022, l[0] + 0.03, a[1] - 0.015, l[0] + 0.062, l[1] + 0.150)
            k.line_to(m, max(l[1], r[1]) + 0.215); k.line_to(r[0] - 0.062, r[1] + 0.150)
            k.curve_to(r[0] - 0.03, b[1] - 0.015, b[0] - 0.05, b[1] - 0.022, *b); k.curve_to(b[0] + 0.03, b[1] + 0.22, w1[0] + 0.03, w1[1] - 0.16, *w1)
        else:
            y = 0.455 + P.y
            k.curve_to(w0[0] - 0.015, w0[1] - 0.10, m - 0.215, y + 0.08, m - 0.185, y + 0.03); k.curve_to(m - 0.09, y - 0.01, m + 0.09, y - 0.01, m + 0.185, y + 0.03); k.curve_to(m + 0.215, y + 0.08, w1[0] + 0.015, w1[1] - 0.10, *w1)
        k.close_path()
    cloth(); p.soft(L.low_color, m - 0.2, 0.1, m + 0.2, 0.7); k.fill()
    k.save(); cloth(); k.clip()
    if L.low == "dhuti":
        for q, c in ((l, -1), (r, 1)):
            k.move_to(q[0] - 0.12, q[1] + 0.135); k.curve_to(q[0] - 0.04, q[1] + 0.108, q[0] + 0.04, q[1] + 0.108, q[0] + 0.12, q[1] + 0.135); p.ink(0.022, L.low_line)
            for d in (-0.055, 0.0, 0.05):
                k.move_to(q[0] + d, q[1] + 0.12); k.curve_to(q[0] + d * 1.1, 0.30, m + c * 0.10 + d * 0.6, 0.42, m + c * 0.05, 0.62); p.ink(0.008, INK, 0.30)
    else:
        for d in (-0.13, -0.05, 0.10, 0.15):
            k.move_to(m + d * 0.6, 0.80); k.curve_to(m + d * 0.7, 0.66, m + d, 0.58, m + d * 1.1, 0.44); p.ink(0.009, INK, 0.38)
    k.restore(); cloth(); p.ink(o)
    if L.low == "dhuti":  # the gathered end hangs in front
        k.move_to(m - 0.030, 0.72)
        k.curve_to(m - 0.035, 0.5, m - 0.075, 0.36, m - 0.080, 0.235); k.line_to(m - 0.04, 0.215); k.line_to(m, 0.235); k.line_to(m + 0.04, 0.215); k.line_to(m + 0.080, 0.235); k.curve_to(m + 0.075, 0.36, m + 0.035, 0.5, m + 0.030, 0.72); k.close_path()
        p.soft(L.low_color, m - 0.1, 0.2, m + 0.1, 0.7, 0.88, 1.06); k.fill_preserve(); p.ink(0.018)
        for d in (-0.04, 0.0, 0.04):
            k.move_to(m + d * 0.4, 0.70); k.line_to(m + d, 0.24); p.ink(0.009, INK, 0.45)
    else:
        k.save(); k.translate(0, P.y)
        k.move_to(m - 0.075, 0.775); k.curve_to(m - 0.07, 0.6, m - 0.095, 0.5, m - 0.085, 0.405); k.curve_to(m - 0.03, 0.385, m + 0.03, 0.385, m + 0.075, 0.41); k.curve_to(m + 0.085, 0.5, m + 0.06, 0.6, m + 0.07, 0.775); k.close_path()
        p.soft(L.low_color, m - 0.1, 0.4, m + 0.1, 0.8, 0.86, 1.08); k.fill_preserve(); p.ink(0.018)

        k.restore()

def rope(p, pts, w, c):
    """One matted lock: a thick strand with twists in it."""
    p.curve(pts); p.ink(w + 0.028)
    p.curve(pts); p.ink(w, c)
    q = np.asarray(pts, float)
    for i in range(len(q) - 1):
        for u in (0.15, 0.5, 0.85):
            a, d = q[i] * (1 - u) + q[i + 1] * u, q[i + 1] - q[i]
            d = d / max(1e-6, hypot(*d))
            n = np.array([-d[1], d[0]]) * w * 0.40
            p.k.move_to(*(a - n - d * w * 0.22)); p.k.line_to(*(a + n + d * w * 0.22)); p.ink(0.010, INK, 0.55)
    p.curve([a + (w * 0.18, 0) for a in q]); p.ink(0.009, "ffffff", 0.16)


def _back(p, L, P, head, o):
    """Hair that hangs behind the body."""
    k, s = p.k, -1 if P.turn >= 0 else 1
    k.save(); k.translate(*head); k.rotate(-P.roll * 0.6); k.scale(HEAD, HEAD); _extras("back", p, L, P); k.restore()
    if L.style == "jata":
        k.save(); k.translate(*head); k.rotate(-P.roll * 0.6); k.scale(HEAD, HEAD)
        for i, x in enumerate((-0.05, 0.06, -0.15, 0.16, -0.25, 0.25, -0.33, 0.33)):
            n = (-0.52, -0.55, -0.62, -0.58, -0.70, -0.66, -0.60, -0.64)[i]
            rope(p, [(x * 0.75, 0.16), (x * 1.08, -0.10), (x * 1.18, -0.36), (x * 1.22 + 0.015 * (-1) ** i, n)], 0.078, L.hair)
        k.restore()
    if L.style not in ("long", "pony"):
        return
    k.save(); k.translate(*head); k.rotate(-P.roll * 0.6); k.scale(HEAD, HEAD)
    if L.style == "long":
        p.curve([(0, 0.335), (0.26, 0.26), (0.375, 0.03), (0.350, -0.18), (0.405, -0.36), (0.365, -0.54), (0.385, -0.68), (0.26, -0.735), (0.10, -0.66), (-0.10, -0.66), (-0.26, -0.735), (-0.385, -0.68), (-0.365, -0.54), (-0.405, -0.36), (-0.350, -0.18), (-0.375, 0.03), (-0.26, 0.26)], True)
    else:
        p.curve([(s * 0.20, 0.17), (s * 0.40, 0.25), (s * 0.56, 0.08), (s * 0.55, -0.20), (s * 0.47, -0.42), (s * 0.41, -0.18), (s * 0.35, 0.00), (s * 0.24, 0.06)], True)
    p.soft(L.hair, -0.3, -0.5, 0.2, 0.3, 0.75, 1.7); k.fill_preserve(); p.ink(o)
    if L.style == "long":
        for x in (-0.345, -0.285, 0.285, 0.345):
            k.move_to(x, 0.0); k.curve_to(x * 0.93, -0.2, x * 1.16, -0.36, x * 1.0, -0.52); k.curve_to(x * 0.98, -0.58, x * 1.06, -0.62, x * 0.96, -0.68); p.ink(0.012, L.streak or "ffffff", 0.75 if L.streak else 0.15)
    else:
        p.oval(s * 0.315, 0.165, 0.040, 0.055, s * 0.5); k.set_source_rgb(*_rgb(L.trim)); k.fill_preserve(); p.ink(0.014)
    k.restore()


def prop(p, name, e, P):
    k = p.k
    x, y = e
    if name in PROPS:
        k.save(); PROPS[name](p, x, y, P); k.restore(); return
    if name == "cup":
        def cup():
            k.move_to(x - 0.040, y + 0.095); k.line_to(x - 0.030, y - 0.02); k.line_to(x + 0.030, y - 0.02); k.line_to(x + 0.040, y + 0.095); k.close_path()
        cup(); k.set_source_rgba(0.93, 0.97, 1, 0.9); k.fill(); k.save(); cup(); k.clip(); k.rectangle(x - 0.05, y - 0.03, 0.1, 0.095); k.set_source_rgb(*_rgb("a8541f")); k.fill(); k.restore()
        cup(); p.ink(0.013)
        for i in (-1, 1):
            k.move_to(x + i * 0.014, y + 0.115); k.curve_to(x + i * 0.034, y + 0.15, x - i * 0.006, y + 0.175, x + i * 0.018, y + 0.215); p.ink(0.010, "ffffff", 0.75)
    elif name == "phone":
        k.rectangle(x - 0.038, y - 0.02, 0.076, 0.15); k.set_source_rgb(*_rgb("20242c")); k.fill_preserve(); p.ink(0.018); k.rectangle(x - 0.028, y - 0.004, 0.056, 0.118); k.set_source_rgb(*_rgb("8fd0f0")); k.fill()
    elif name == "bag":
        k.move_to(x - 0.09, y - 0.05); k.line_to(x, y + 0.01); k.line_to(x + 0.09, y - 0.05); p.ink(0.014)
        p.curve([(x - 0.10, y - 0.06), (x - 0.125, y - 0.27), (x, y - 0.30), (x + 0.125, y - 0.27), (x + 0.10, y - 0.06)], True); p.soft("d9b45a", x - 0.1, y - 0.3, x + 0.1, y); k.fill_preserve(); p.ink(0.022)


def face(p, L, P, o):
    k = p.k
    rx, ry = 0.300, 0.288
    T, N = P.turn, P.nod
    fx, fy = T * 0.118, N * 0.065 - 0.012  # the features slide over the ball as it turns
    w = 1 - 0.16 * abs(T)

    def skull():
        p.curve([(0, ry), (rx * 0.74, ry * 0.75), (rx, ry * 0.02), (rx * 0.80, -ry * 0.70), (0.02 * T, -ry * 1.0), (-rx * 0.80, -ry * 0.70), (-rx, ry * 0.02), (-rx * 0.74, ry * 0.75)], True)
    ear = -T * rx * 0.92 if abs(T) > 0.25 else None
    glide = getattr(P, "glide", False)  # for a head that turns: nothing appears, vanishes or changes sides in one picture
    G = max(-1.0, min(1.0, T / 0.40)); G = G * (1.5 - 0.5 * G * G) if glide else (1 if T >= 0 else -1)
    for s in (-1, 1) if glide else ():  # the ear on the side he turns to goes behind the cheek, bit by bit
        p.oval(s * rx * (0.985 - 0.40 * max(0.0, s * T)), -0.015, 0.048, 0.064); k.set_source_rgb(*_shade(L.skin, 0.90)); k.fill_preserve(); p.ink(o * 0.85)
    for s in (-1, 1) if not glide else ():
        x = ear if ear is not None else s * rx * 0.985
        p.oval(x if ear is None else (rx * 0.97 * (-1 if T > 0 else 1)), -0.015, 0.048, 0.064); k.set_source_rgb(*_shade(L.skin, 0.90)); k.fill_preserve(); p.ink(o * 0.85)
        if ear is not None:
            break
    if L.style == "bun":
        s = -G
        p.oval(s * rx * 0.95, -0.03, 0.105, 0.115); p.soft(L.hair, -0.2, -0.2, 0.2, 0.2, 0.8, 1.5); k.fill_preserve(); p.ink(o)
    skull()
    g = cr.RadialGradient(0.07, 0.09, 0.03, 0, 0, rx * 1.12)
    g.add_color_stop_rgb(0, *_shade(L.skin, 1.05)); g.add_color_stop_rgb(0.62, *_rgb(L.skin)); g.add_color_stop_rgb(1, *[a * b for a, b in zip(_shade(L.skin, 0.80), (1, 0.95, 0.98))])
    k.set_source(g); k.fill()
    k.save(); skull(); k.clip()
    for s in (-1, 1):  # warm cheeks
        g = cr.RadialGradient(fx + s * 0.155 * w, fy - 0.075, 0, fx + s * 0.155 * w, fy - 0.075, 0.062)
        g.add_color_stop_rgba(0, 0.93, 0.42, 0.33, 0.34); g.add_color_stop_rgba(1, 0.93, 0.42, 0.33, 0)
        k.set_source(g); k.paint()
    if L.beard == "full":
        u = fx * 0.6
        p.curve([(-rx * 1.1, 0.06), (-rx * 0.86, 0.02), (-rx * 0.70, -0.085), (u - 0.105, fy - 0.108), (u, fy - 0.088), (u + 0.105, fy - 0.108), (rx * 0.70, -0.085), (rx * 0.86, 0.02), (rx * 1.1, 0.06), (rx, -0.4), (-rx, -0.4)], True); p.soft(L.beard_color, 0, -0.3, 0, 0, 0.90, 1.03); k.fill_preserve(); p.ink(0.013, "a9a49a" if L.beard_color > "c" else INK)
    if L.beard == "chin":  # only along the jaw: the whole face above it stays one colour
        u = fx * 0.7
        p.curve([(u - 0.235, -0.150), (u - 0.150, fy - 0.128), (u, fy - 0.112), (u + 0.150, fy - 0.128), (u + 0.235, -0.150), (0.26, -0.40), (-0.26, -0.40)], True); p.soft(L.beard_color, 0, -0.3, 0, 0, 0.94, 1.03); k.fill_preserve(); p.ink(0.012, "b8b2a6")
    if L.beard == "stubble":
        r = np.random.default_rng(3)
        for a, b in zip(r.uniform(-0.9, 0.9, 60), r.uniform(-0.98, -0.45, 60)):
            p.oval(a * rx * 0.9 + fx * 0.3, b * ry, 0.0045, 0.0045); k.set_source_rgba(*_rgb(INK), 0.55); k.fill()
    if L.style not in ("bald", "none"):
        s = 1 if T >= 0 else -1
        def hair():
            k.move_to(-rx * 1.2 * s, -0.05); k.curve_to(-rx * 0.98 * s, 0.03, -rx * 0.86 * s, 0.05, -rx * 0.80 * s, 0.115)
            if L.style in ("bun", "long", "pony", "braid"):
                k.curve_to(-rx * 0.3 * s, 0.13, (fx + 0.0), 0.17, fx + 0.02 * s, 0.235); k.curve_to(fx + 0.10 * s, 0.16, rx * 0.8 * s, 0.12, rx * 1.1 * s, 0.02)
            else:
                k.curve_to(-rx * 0.45 * s, 0.150, -0.02 * s, 0.135, 0.09 * s, 0.170); k.curve_to(rx * 0.60 * s, 0.155, rx * 0.80 * s, 0.135, rx * 1.06 * s, 0.055)
            k.line_to(rx * 1.3 * s, 0.4); k.line_to(-rx * 1.3 * s, 0.4); k.close_path()
        hair(); p.soft(L.hair, 0, 0.05, 0.06, 0.32, 0.85, 1.9); k.fill(); hair(); p.ink(0.017)
        for a in (-0.35, 0.05, 0.42):
            k.move_to(a * rx * s, 0.27); k.curve_to(a * rx * s + 0.03, 0.24, a * rx * s + 0.05, 0.20, a * rx * s + 0.045, 0.165); p.ink(0.009, "ffffff", 0.16)
    k.restore()
    skull(); p.ink(o)
    if L.beard == "long":
        u = fx * 0.6
        def beard():
            k.move_to(-0.292, 0.055); k.curve_to(-0.335, -0.10, -0.300, -0.27, -0.225, -0.40); k.curve_to(-0.215, -0.50, -0.150, -0.53, -0.125, -0.60); k.curve_to(-0.085, -0.58, -0.05, -0.63, u * 0.5, -0.70)
            k.curve_to(0.05, -0.63, 0.085, -0.58, 0.125, -0.60); k.curve_to(0.150, -0.53, 0.215, -0.50, 0.225, -0.40); k.curve_to(0.300, -0.27, 0.335, -0.10, 0.292, 0.055)
            k.curve_to(0.255, 0.01, 0.235, -0.05, 0.205, -0.085); k.curve_to(0.16, -0.10, u + 0.10, fy - 0.10, u, fy - 0.085); k.curve_to(u - 0.10, fy - 0.10, -0.16, -0.10, -0.205, -0.085); k.curve_to(-0.235, -0.05, -0.255, 0.01, -0.292, 0.055); k.close_path()
        beard(); p.soft(L.beard_color, 0, -0.7, 0, 0, 0.72, 1.18); k.fill_preserve(); p.ink(0.026)
        for x in (-0.20, -0.13, -0.065, 0.0, 0.065, 0.13, 0.20):
            k.move_to(x * 1.05, -0.24); k.curve_to(x * 1.15, -0.34, x * 0.75, -0.44, x * 0.62 + 0.012, -0.56 + abs(x) * 0.35); p.ink(0.010, INK, 0.45)
            k.move_to(x + 0.028, -0.26); k.curve_to(x * 1.1 + 0.03, -0.34, x * 0.8 + 0.02, -0.42, x * 0.7 + 0.02, -0.48); p.ink(0.007, "ffffff", 0.22)
    if L.style == "jata":  # coiled on top, two locks before the ears
        for x, y, a, b in ((-0.10, 0.315, 0.115, 0.070), (0.10, 0.320, 0.115, 0.070), (0.0, 0.385, 0.120, 0.072), (0.01, 0.450, 0.075, 0.055)):
            p.oval(x, y, a, b); p.soft(L.hair, x - 0.08, y - 0.06, x + 0.08, y + 0.07, 0.85, 1.5); k.fill_preserve(); p.ink(0.024)
            for d in (-0.5, 0.0, 0.5):
                k.move_to(x + a * d - 0.02, y - b * 0.6); k.line_to(x + a * d + 0.02, y + b * 0.6); p.ink(0.010, INK, 0.5)
        for q in (-1, 1):
            rope(p, [(q * 0.225, 0.20), (q * 0.318, 0.06), (q * 0.335, -0.14), (q * 0.350, -0.36)], 0.058, L.hair)
    if L.style == "spiky":
        for a in np.linspace(-0.85, 0.75, 6):
            x = rx * 0.86 * a; y = ry * (1 - (a * 0.86) ** 2) ** 0.5
            k.move_to(x - 0.055, y - 0.03); k.line_to(x + 0.035 + 0.06 * a, y + 0.10 - 0.03 * abs(a)); k.line_to(x + 0.06, y - 0.03); p.soft(L.hair, x, y, x, y + 0.1, 0.9, 1.7); k.fill_preserve(); p.ink(0.022)

    if L.style == "curly":
        for a in np.linspace(-1.12, 1.12, 9):
            x, y = rx * 0.94 * sin(a), ry * 0.98 * cos(a) + 0.02
            p.oval(x, y, 0.074, 0.070); p.soft(L.hair, x - 0.05, y - 0.06, x + 0.05, y + 0.06, 0.85, 1.9); k.fill_preserve(); p.ink(0.022)
        for a in np.linspace(-0.80, 0.80, 6):
            x, y = rx * 0.74 * sin(a), ry * 0.62 * cos(a) + 0.035
            p.oval(x, y, 0.066, 0.058); p.soft(L.hair, x - 0.05, y - 0.06, x + 0.05, y + 0.06, 0.95, 1.9); k.fill(); k.arc(x, y, 0.050, 0.4, 2.6); p.ink(0.010, "ffffff", 0.16)
    if L.style == "messy":
        for a, h, d in ((-0.80, 0.09, -0.06), (-0.42, 0.13, -0.05), (-0.05, 0.15, 0.03), (0.30, 0.12, 0.07), (0.68, 0.09, 0.08)):
            x = rx * 0.86 * a; y = ry * (1 - (a * 0.86) ** 2) ** 0.5
            k.move_to(x - 0.05, y - 0.03); k.curve_to(x - 0.03, y + h * 0.5, x + d * 0.4, y + h * 0.9, x + d, y + h); k.curve_to(x + d * 0.6 + 0.02, y + h * 0.5, x + 0.05, y + 0.02, x + 0.055, y - 0.03); p.soft(L.hair, x, y, x, y + 0.1, 0.9, 1.7); k.fill_preserve(); p.ink(0.022)

    if L.style in ("long", "pony", "braid"):  # soft locks beside the cheeks
        for s in (-1, 1):
            n = 0.40 if L.style == "long" else 0.22
            k.move_to(s * 0.235, 0.165); k.curve_to(s * 0.330, 0.08, s * 0.335, -0.06, s * 0.300, -0.06 - n * 0.45); k.curve_to(s * 0.275, -0.06 - n * 0.75, s * 0.345, -0.06 - n * 0.8, s * 0.310, -0.06 - n)
            k.curve_to(s * 0.255, -0.06 - n * 0.85, s * 0.225, -0.06 - n * 0.55, s * 0.262, -0.09); k.curve_to(s * 0.285, 0.0, s * 0.262, 0.08, s * 0.165, 0.155); k.close_path(); p.soft(L.hair, s * 0.3 - 0.06, -0.3, s * 0.3 + 0.06, 0.15, 0.85, 1.8); k.fill_preserve(); p.ink(0.018)
            k.move_to(s * 0.290, 0.05); k.curve_to(s * 0.312, -0.02, s * 0.290, -0.06 - n * 0.3, s * 0.283, -0.06 - n * 0.6); p.ink(0.010, L.streak or "ffffff", 0.7 if L.streak else 0.16)

    # eyes
    ex, ey = 0.094 * w, fy + 0.030
    for s in (-1, 1):
        x = fx + s * ex
        near = 1 + 0.10 * T * s
        wide = P.eyes == "wide"
        free = None if isinstance(P.eyes, str) else float(P.eyes)
        lids_ = min(1.0, max(0.0, P.lids + getattr(P, "squint", 0.0) * s))
        if P.eyes == "happy":
            k.move_to(x - 0.036, ey - 0.012); k.curve_to(x - 0.020, ey + 0.036, x + 0.020, ey + 0.036, x + 0.036, ey - 0.012); p.ink(0.018); continue
        if P.eyes == "shut" or lids_ > 0.92:
            k.move_to(x - 0.036, ey); k.curve_to(x - 0.018, ey - 0.018, x + 0.018, ey - 0.018, x + 0.036, ey); p.ink(0.017); continue
        a, b = (0.060, 0.068) if wide else (0.047 * near, 0.056)
        if free is not None:
            a, b = 0.047 * near + (0.060 - 0.047 * near) * free, 0.056 + 0.012 * free
        if L.lashes:
            a, b = a * 1.10, b * 1.12
        k.save(); p.oval(x, ey, a, b); k.set_source_rgb(1, 1, 1); k.fill_preserve(); k.clip()
        gx, gy = x + P.gaze[0] * a * 0.5 + T * 0.012, ey + P.gaze[1] * b * 0.5
        r = (0.017 if wide else 0.030) * (1.28 if L.lashes and not wide else 1)
        if free is not None:
            r = (0.030 - 0.013 * free) * (1.28 - 0.28 * free if L.lashes else 1)
        if L.iris:
            p.oval(gx, gy, r * 1.22, r * 1.36); k.set_source_rgb(*_rgb(L.iris)); k.fill_preserve(); p.ink(0.006); p.oval(gx, gy, r * 0.62, r * 0.72); k.set_source_rgb(*_rgb(INK)); k.fill()
        else:
            p.oval(gx, gy, r, r * 1.15); k.set_source_rgb(*_rgb(INK)); k.fill()
        p.oval(gx + 0.009, gy + 0.012, r * 0.32, r * 0.32); k.set_source_rgb(1, 1, 1); k.fill()
        lid = b * (1 - 2 * lids_)
        if lids_ > 0.02:  # upper lid, tilted by the mood
            t = -P.brow * s * 0.35
            k.move_to(x - 0.1, ey + lid - 0.1 * t); k.line_to(x + 0.1, ey + lid + 0.1 * t); k.line_to(x + 0.1, ey + 0.2); k.line_to(x - 0.1, ey + 0.2); k.close_path(); k.set_source_rgb(*_shade(L.skin, 0.93)); k.fill()
            k.move_to(x - 0.1, ey + lid - 0.1 * t); k.line_to(x + 0.1, ey + lid + 0.1 * t); p.ink(0.016)
        cheek = getattr(P, "cheek", 0.0)
        if cheek > 0.02:  # a real smile lifts the lower lid
            k.move_to(x - 0.1, ey - b * (1 - 0.62 * cheek) - 0.012); k.curve_to(x - 0.03, ey - b * (1 - 0.95 * cheek), x + 0.03, ey - b * (1 - 0.95 * cheek), x + 0.1, ey - b * (1 - 0.62 * cheek) - 0.012); k.line_to(x + 0.1, ey - 0.2); k.line_to(x - 0.1, ey - 0.2); k.close_path(); k.set_source_rgb(*_shade(L.skin, 0.96)); k.fill_preserve(); p.ink(0.011)
        k.restore(); p.oval(x, ey, a, b); p.ink(0.015)
        if P.tear:
            p.oval(x + s * 0.03, ey - 0.075 - 0.03 * P.tear, 0.020, 0.030); k.set_source_rgb(*_rgb("8fd4f5")); k.fill_preserve(); p.ink(0.009)
    if L.lashes:  # one soft lid line with a wing, and three lashes
        for s in (-1, 1):
            x = fx + s * ex
            q = 1.25 if P.eyes == "wide" else 1.0
            if P.eyes in ("shut", "happy") or P.lids > 0.92:
                y = ey - (0.0 if P.eyes == "happy" else 0.006)
                for u, v, du, dv in ((0.040, 0.0, 0.026, -0.016), (0.028, -0.010, 0.018, -0.024)):
                    k.move_to(x + s * u, y + v); k.line_to(x + s * (u + du), y + v + dv); p.ink(0.012)
                continue
            y = ey + max(0.004, 0.058 * (1 - 1.7 * P.lids)) * q
            k.move_to(x - s * 0.050 * q, ey + (y - ey) * 0.45); k.curve_to(x - s * 0.028, y + 0.012, x + s * 0.026, y + 0.012, x + s * 0.052 * q, ey + (y - ey) * 0.50); k.curve_to(x + s * 0.064 * q, ey + (y - ey) * 0.62, x + s * 0.070 * q, y * 0.5 + ey * 0.5 + 0.016, x + s * 0.080 * q, y * 0.6 + ey * 0.4 + 0.026); p.ink(0.020)
            for u, du, dv in ((0.022, 0.012, 0.024), (0.040, 0.020, 0.022)):
                k.move_to(x + s * u * q, y + 0.004); k.line_to(x + s * (u + du) * q, y + 0.004 + dv); p.ink(0.011)
    for s in (-1, 1):  # brows
        x, y = fx + s * ex, ey + 0.083 + 0.042 * (P.lift + getattr(P, "skew", 0.0) * s) + (0.016 if P.eyes == "wide" else 0 if isinstance(P.eyes, str) else 0.016 * P.eyes)
        d = 0.040 * P.brow * s
        k.move_to(x - 0.050, y + d * 1.0 - 0.004); k.curve_to(x - 0.018, y + d * 0.4 + 0.014, x + 0.018, y - d * 0.4 + 0.014, x + 0.050, y - d * 1.0 - 0.004); p.ink(0.024 if not L.lashes else 0.016, L.hair if L.style != "bald" else "8d8a84")
    if L.glasses == "round":
        for s in (-1, 1):
            p.oval(fx + s * ex, ey, 0.076, 0.078); k.set_source_rgba(0.80, 0.92, 1, 0.20); k.fill_preserve(); p.ink(0.013, "5a4632")
        k.move_to(fx - 0.02, ey + 0.012); k.line_to(fx + 0.02, ey + 0.012); p.ink(0.013, "5a4632")
    if L.glasses == "dark":
        for s in (-1, 1):
            x = fx + s * (ex + 0.004); k.move_to(x - 0.074, ey + 0.045); k.line_to(x + 0.074, ey + 0.045); k.curve_to(x + 0.074, ey - 0.06, x + 0.03, ey - 0.066, x, ey - 0.064); k.curve_to(x - 0.05, ey - 0.066, x - 0.074, ey - 0.05, x - 0.074, ey + 0.045); p.soft("1a2230", x - 0.05, ey - 0.06, x + 0.05, ey + 0.05, 0.8, 2.6); k.fill_preserve(); p.ink(0.013)
        k.move_to(-rx * 0.96, ey + 0.05); k.line_to(rx * 0.96, ey + 0.05); p.ink(0.012)

    # nose and mouth
    nx = fx + T * 0.040
    k.move_to(nx - 0.013, fy - 0.030); k.curve_to(nx + 0.020 * G, fy - 0.050, nx + 0.016, fy - 0.062, nx - 0.012, fy - 0.058); p.ink(0.014)
    mouth(p, P.mouth, fx + T * 0.020, fy - 0.140, w, P.open, L.lips)
    if L.beard in ("moustache", "full", "chin", "long"):
        x, y = fx + T * 0.03, fy - 0.093
        def mo():
            k.move_to(x, y + 0.014)
            for s in (1, -1):
                pass
            k.curve_to(x + 0.035, y + 0.036, x + 0.085, y + 0.008, x + 0.122, y - 0.026); k.curve_to(x + 0.080, y - 0.034, x + 0.030, y - 0.030, x, y - 0.012)
            k.curve_to(x - 0.030, y - 0.030, x - 0.080, y - 0.034, x - 0.122, y - 0.026); k.curve_to(x - 0.085, y + 0.008, x - 0.035, y + 0.036, x, y + 0.014); k.close_path()
        mo(); p.soft(L.beard_color, x, y - 0.03, x, y + 0.03, 0.9, 1.5 if L.beard_color < "8" else 1.0); k.fill_preserve(); p.ink(0.012)
    if P.sweat:
        x, y = -rx * 0.66 * (1 if T >= 0 else -1), 0.105 - 0.05 * P.sweat
        k.move_to(x, y + 0.075); k.curve_to(x + 0.012, y + 0.035, x + 0.034, y + 0.02, x + 0.030, y - 0.006); k.curve_to(x + 0.024, y - 0.036, x - 0.024, y - 0.036, x - 0.030, y - 0.006); k.curve_to(x - 0.034, y + 0.02, x - 0.012, y + 0.035, x, y + 0.075); k.close_path(); k.set_source_rgb(*_rgb("9adcf7")); k.fill_preserve(); p.ink(0.012)
        p.oval(x - 0.009, y + 0.004, 0.006, 0.011); k.set_source_rgb(1, 1, 1); k.fill()
    hat(p, L, T, rx, ry, o)
    _extras("head", p, L, P)


# A mouth as numbers: half width, height of the corners, upper line (height, reach), lower line (height, reach), teeth, tongue.
# Shapes between two of them are shapes too, so a face can glide from one to the next: mouth=mixed("flat", "o", 0.3).
SHAPES = dict(flat=(.035, -.003, .006, .34, .006, .34, 0, 0), m=(.035, -.003, .006, .34, .006, .34, 0, 0), smile=(.060, .019, -.026, .5, -.026, .5, 0, 0), sad=(.050, -.022, .018, .5, .018, .5, 0, 0),
              o=(.028, 0, .045, 1, -.045, 1, 0, 0), a=(.052, 0, .064, 1, -.064, 1, 1, 1), e=(.058, 0, .035, 1, -.035, 1, 1, 0), grin=(.088, .022, .010, .5, -.090, .8, 1, 1), teeth=(.076, 0, .040, 1, -.040, 1, 1, 0), shout=(.080, 0, .104, 1, -.104, 1, 1, 1))


def shape(m, open=1.0):
    if not isinstance(m, str):
        return tuple(m)
    a, c, t, tx, b, bx, h, g = SHAPES[m]
    if t - b > .006:
        a *= .86 + .14 * open; q = .35 + .65 * open; t, b = t * q, b * q
    return a, c, t, tx, b, bx, h, g


def mixed(m, n, u):
    return tuple(p + (q - p) * u for p, q in zip(shape(m), shape(n)))


def free_mouth(p, m, x, y, w, lips=""):
    k = p.k
    a, c, t, tx, b, bx, h, g = m
    a *= w
    def top(): k.move_to(x - a, y + c); k.curve_to(x - a * tx, y + t, x + a * tx, y + t, x + a, y + c)
    def ring(): top(); k.curve_to(x + a * bx, y + b, x - a * bx, y + b, x - a, y + c); k.close_path()
    gap = max(0.0, t - b)
    if gap > .003:
        ring(); k.set_source_rgb(*_rgb("5a1a1f")); k.fill(); k.save(); ring(); k.clip()
        hi, lo = c * .25 + t * .75, c * .25 + b * .75
        if g > .02:
            p.oval(x, lo, a * .62, (hi - lo) * .28 * g); k.set_source_rgb(*_rgb("e2665f")); k.fill()
        if h > .02:
            k.rectangle(x - .12, hi - (hi - lo) * .32 * h, .24, .2); k.set_source_rgb(1, .99, .95); k.fill()
        k.restore()
    if lips:
        ring(); p.ink(.030); ring(); p.ink(.016, lips)
        if gap <= .003:
            top(); p.ink(.006)
        return
    ring() if gap > .003 else top()
    p.ink(.0165)


def mouth(p, m, x, y, w, open=1.0, lips=""):
    if not isinstance(m, str):
        return free_mouth(p, m, x, y, w, lips)
    k = p.k
    if lips and m in ("flat", "m", "smile", "sad"):
        d = dict(flat=0.0, m=0.0, smile=0.017, sad=-0.014)[m]; a = 0.044 * w + (0.008 if m == "smile" else 0)
        k.move_to(x - a, y + d); k.curve_to(x - a * 0.5, y + 0.016 - d * 0.2, x - 0.012, y + 0.024 - d * 0.4, x, y + 0.012 - d * 0.5); k.curve_to(x + 0.012, y + 0.024 - d * 0.4, x + a * 0.5, y + 0.016 - d * 0.2, x + a, y + d)
        k.curve_to(x + a * 0.5, y - 0.026 - d * 0.9, x - a * 0.5, y - 0.026 - d * 0.9, x - a, y + d); k.close_path(); k.set_source_rgb(*_rgb(lips)); k.fill_preserve(); p.ink(0.009)
        k.move_to(x - a, y + d); k.curve_to(x - a * 0.4, y - 0.004 - d * 0.8, x + a * 0.4, y - 0.004 - d * 0.8, x + a, y + d); p.ink(0.010); return
    if m in ("flat", "m"):
        k.move_to(x - 0.034 * w, y - 0.002); k.curve_to(x - 0.012, y + 0.006, x + 0.012, y + 0.006, x + 0.036 * w, y - 0.004); p.ink(0.016); return
    if m == "smile":
        k.move_to(x - 0.060 * w, y + 0.018); k.curve_to(x - 0.030, y - 0.026, x + 0.030, y - 0.026, x + 0.060 * w, y + 0.020); p.ink(0.017); return
    if m == "sad":
        k.move_to(x - 0.050 * w, y - 0.022); k.curve_to(x - 0.025, y + 0.018, x + 0.025, y + 0.018, x + 0.050 * w, y - 0.022); p.ink(0.017); return
    a, b, top, teeth, tongue = dict(o=(0.028, 0.034, 1, 0, 0), a=(0.052, 0.048, 1, 1, 1), e=(0.058, 0.026, 1, 1, 0), grin=(0.088, 0.060, 0, 1, 1), teeth=(0.076, 0.030, 1, 2, 0), shout=(0.080, 0.078, 1, 1, 1))[m]
    colour = lips
    a *= w * (0.86 + 0.14 * open)
    b *= 0.35 + 0.65 * open

    def lips():
        if top:
            p.oval(x, y, a, b)
        else:
            k.move_to(x - a, y + 0.022); k.curve_to(x - a * 0.5, y + 0.010, x + a * 0.5, y + 0.010, x + a, y + 0.022); k.curve_to(x + a * 0.8, y - b * 1.5, x - a * 0.8, y - b * 1.5, x - a, y + 0.022); k.close_path()
    lips(); k.set_source_rgb(*_rgb("5a1a1f")); k.fill()
    k.save(); lips(); k.clip()
    if tongue:
        p.oval(x, y - b * 1.0, a * 0.62, b * 0.55); k.set_source_rgb(*_rgb("e2665f")); k.fill()
    if teeth:
        k.rectangle(x - 0.12, y + (b * 0.36 if teeth == 1 else -0.1), 0.24, 0.2); k.set_source_rgb(1, 0.99, 0.95); k.fill()
        if teeth == 2:
            for i in range(-3, 4):
                k.move_to(x + i * 0.022, y - 0.05); k.line_to(x + i * 0.022, y + 0.05); p.ink(0.006, INK, 0.6)
            k.move_to(x - 0.1, y); k.line_to(x + 0.1, y); p.ink(0.008)
    k.restore()
    if colour:
        lips(); p.ink(0.030); lips(); p.ink(0.016, colour); return
    lips(); p.ink(0.016)


def hat(p, L, T, rx, ry, o):
    k = p.k
    if not L.hat:
        return
    s = 1 if T >= 0 else -1
    if L.hat == "tupi":
        def f():
            k.move_to(-rx * 0.86, 0.130); k.curve_to(-rx * 0.80, 0.315, -rx * 0.62, 0.365, 0, 0.368); k.curve_to(rx * 0.62, 0.365, rx * 0.80, 0.315, rx * 0.86, 0.130); k.curve_to(rx * 0.4, 0.170, -rx * 0.4, 0.170, -rx * 0.86, 0.130); k.close_path()
        f(); p.soft(L.hat_color, -0.2, 0.13, 0.2, 0.36, 0.82, 1.03); k.fill()
        k.save(); f(); k.clip()
        for i in range(-6, 7):
            k.move_to(i * 0.045, 0.1); k.line_to(i * 0.038, 0.4); p.ink(0.006, "9c927e", 0.55)
        k.move_to(-rx, 0.178); k.curve_to(-rx * 0.4, 0.220, rx * 0.4, 0.220, rx, 0.178); p.ink(0.010, "9c927e", 0.9); k.restore(); f(); p.ink(o)
    elif L.hat == "police":
        def crown():
            k.move_to(-rx * 0.92, 0.165); k.curve_to(-rx * 1.24, 0.250, -rx * 1.15, 0.350, -rx * 0.60, 0.372); k.curve_to(0, 0.440, rx * 0.30, 0.440, rx * 0.62, 0.385); k.curve_to(rx * 1.15, 0.350, rx * 1.24, 0.250, rx * 0.92, 0.165); k.close_path()
        crown(); p.soft(L.hat_color, -0.3, 0.16, 0.2, 0.42, 0.75, 1.5); k.fill_preserve(); p.ink(o)
        def band():
            k.move_to(-rx * 0.94, 0.105); k.curve_to(-rx * 0.4, 0.140, rx * 0.4, 0.140, rx * 0.94, 0.105); k.line_to(rx * 0.95, 0.175); k.curve_to(rx * 0.4, 0.215, -rx * 0.4, 0.215, -rx * 0.95, 0.175); k.close_path()
        band(); k.set_source_rgb(*_rgb("16181f")); k.fill_preserve(); p.ink(0.018)
        def peak():
            k.move_to(s * -rx * 0.42 + T * 0.05, 0.128); k.curve_to(s * 0.02, 0.060, s * rx * 0.95, 0.045, s * rx * 1.18, 0.080); k.curve_to(s * rx * 1.10, 0.120, s * rx * 1.0, 0.130, s * rx * 0.86, 0.135); k.curve_to(s * rx * 0.4, 0.160, 0, 0.155, s * -rx * 0.42 + T * 0.05, 0.128); k.close_path()
        peak(); p.soft("16181f", 0, 0.05, 0, 0.15, 1.0, 2.6); k.fill_preserve(); p.ink(0.018)
        x = T * 0.10
        k.move_to(x, 0.205); k.line_to(x + 0.034, 0.235); k.line_to(x + 0.030, 0.285); k.line_to(x, 0.300); k.line_to(x - 0.030, 0.285); k.line_to(x - 0.034, 0.235); k.close_path(); k.set_source_rgb(*_rgb("e8bb42")); k.fill_preserve(); p.ink(0.012)
    elif L.hat == "cap":
        k.move_to(-rx * 0.95, 0.11); k.curve_to(-rx * 0.95, 0.34, -rx * 0.4, 0.36, 0, 0.36); k.curve_to(rx * 0.4, 0.36, rx * 0.95, 0.34, rx * 0.95, 0.11); k.close_path(); p.soft(L.hat_color, -0.2, 0.1, 0.2, 0.36, 0.8, 1.2); k.fill_preserve(); p.ink(o)
        k.move_to(s * rx * 0.1, 0.12); k.curve_to(s * rx * 0.8, 0.14, s * rx * 1.4, 0.12, s * rx * 1.5, 0.085); k.curve_to(s * rx * 1.2, 0.06, s * rx * 0.6, 0.07, s * rx * 0.1, 0.12); k.close_path(); k.set_source_rgb(*_shade(L.hat_color, 0.85)); k.fill_preserve(); p.ink(0.026)


for _f in sorted(Path(__file__).with_name("characters").glob("*.json")):
    add_cast(_f)
