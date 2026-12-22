"""Jointed block people for photographic films: tailored clothes, real joints, working faces.

One skinned mesh per person. Local axes: +Y up, +Z forward, so the right hand is on -X.
Heights are metres; an adult stands about 1.8. Poses are matrices from pose(), with two-bone
IK for hands and feet so contacts can be planted exactly.
"""
import numpy as np
from math import sin, cos, pi, acos, atan2
from frameforge.core.engine import V, T, unit
from frameforge.core.cinematic import Mesh
from frameforge.core.modeling import *

HIP, CHEST, HEAD = 0, 1, 2
ARM = {1: (3, 4, 5), -1: (6, 7, 8)}  # +1 is the left side (+X)
LEG = {1: (9, 10, 11), -1: (12, 13, 14)}
FING = {1: 15, -1: 24}  # eight finger segments then the thumb
EYE, LID, BROW, MOUTH, JAW, LOLID = {1: 33, -1: 34}, {1: 35, -1: 36}, {1: 37, -1: 38}, 39, 40, {1: 41, -1: 42}
PROP = {1: 43, -1: 44}  # carried objects, follow the hand
SHUT = {1: 45, -1: 46}  # lid skin, stretched down from the brow bone
LIPS = {1: 47, -1: 48}  # mouth corners
NB = 49
HIP_Y, UA, FA, TH, SH, FOOT = 0.845, 0.29, 0.27, 0.36, 0.35, 0.09
SHO = 0.285, 0.545  # shoulder offset and height above the chest joint
HX = 0.115
NECK = 0.62


def shade(c, k):
    return "%02x%02x%02x" % tuple(np.clip(np.array(list(bytes.fromhex(c))) * k, 0, 255).astype(int))


class Kit:
    """Collects parts per bone and bakes one skinned mesh."""

    def __init__(self, seed=0):
        self.b, self.r = {}, np.random.default_rng(seed)

    def on(self, bone):
        return self.b.setdefault(bone, Build())

    def box(self, bone, p, d, c, r=(0, 0, 0), bev=0.008, m=None, **k):
        k.setdefault("kind", CLOTH)
        self.on(bone).box(V(0, 0, 0), V(*d), c, bevel=bev, m=(np.eye(4) if m is None else m) @ T(*p, *r), **k)

    def mesh(self):
        rows, tris, n = [], [], 0
        for bone, b in self.b.items():
            v, f = np.concatenate(b.v), np.concatenate(b.f)
            w = np.zeros((len(v), 8))
            w[:, 0], w[:, 4] = bone, 1
            rows.append(np.hstack([v, w]))
            tris.append(f + n)
            n += len(v)
        m = Mesh(np.concatenate(rows), np.concatenate(tris), skin=True)
        m.c, m.r = V(0, 0.95, 0), 1.35
        return m


SKINS = dict(fair="d9a27e", tan="c98d63", olive="b98058", brown="8a5a3a", dark="5b3826")


def face(k, skin="fair", eyes="4a6a7c", brow="3a2a20", age=0.0, female=False, lip=None, stubble=0.0):
    s = SKINS.get(skin, skin)
    lo, hi = shade(s, 0.80), shade(s, 1.05)
    B = lambda p, d, c, **q: k.box(HEAD, p, d, c, kind=q.pop("kind", SKIN), **q)
    B((0, 0.235, 0), (0.42, 0.45, 0.41), s, bev=0.020)
    B((0, 0.045, 0.012), (0.34, 0.060, 0.375), shade(s, 0.96), bev=0.018)  # jaw
    k.box(CHEST, (0, NECK - 0.02, -0.005), (0.19, 0.16, 0.19), shade(s, 0.90), bev=0.03, kind=SKIN)
    for q in (-1, 1):  # ears with an inner fold
        B((q * 0.222, 0.225, -0.01), (0.040, 0.115, 0.085), shade(s, 0.98), bev=0.012)
        B((q * 0.240, 0.225, 0.004), (0.012, 0.070, 0.045), shade(s, 0.74), bev=0.004)
        B((q * 0.105, 0.232, 0.2035), (0.112, 0.072, 0.008), shade(s, 0.72), bev=0.003)  # socket shadow
        B((q * 0.105, 0.232, 0.206), (0.098, 0.058, 0.010), "efe9df", kind=GLOSS, rough=0.2, bev=0.003)
        e = EYE[q]
        k.box(e, (0, 0, 0), (0.044, 0.054, 0.006), eyes, kind=GLOSS, rough=0.12, bev=0.002)
        k.box(e, (0, 0, 0.002), (0.040, 0.020, 0.005), shade(eyes, 1.5), kind=GLOSS, rough=0.12, bev=0.002)
        k.box(e, (0, 0.002, 0.004), (0.022, 0.030, 0.005), "0a0808", kind=GLOSS, rough=0.08, bev=0.002)
        k.on(e).box(V(-0.010, 0.013, 0.0075), V(0.009, 0.010, 0.002), "ffffff", bevel=0.001, kind=GLOW, extra=0.35)
        l = LID[q]
        k.box(SHUT[q], (0, -0.5, 0.004), (0.108, 1.0, 0.013), shade(s, 0.90), kind=SKIN, bev=0.0)
        k.box(l, (0, 0.0015, 0.009), (0.108, 0.007 if not female else 0.010, 0.012), "1a100c", kind=GEN, bev=0.002)
        k.box(LOLID[q], (0, -0.014, 0.004), (0.110, 0.028, 0.012), shade(s, 0.92), kind=SKIN, bev=0.004)
        h = 0.016 if female else 0.023
        k.box(BROW[q], (0, 0, 0), (0.108, h, 0.016), brow, kind=GEN, rough=0.8, bev=0.004)
        k.box(BROW[q], (q * 0.045, -0.004, -0.001), (0.036, h * 0.8, 0.014), brow, r=(0, 0, -q * 0.30), kind=GEN, rough=0.8, bev=0.003)
        if age > 0.3:
            B((q * 0.105, 0.193, 0.2065), (0.088, 0.004, 0.003), shade(s, 0.74), bev=0.001)
            B((q * 0.082, 0.118, 0.2065), (0.005, 0.070, 0.004), shade(s, 0.76), r=(0, 0, q * 0.30), bev=0.001)
            for i in range(3):
                B((q * 0.192, 0.232 + (i - 1) * 0.013, 0.2015), (0.022, 0.0035, 0.004), shade(s, 0.76), r=(0, 0, q * (i - 1) * -0.35), bev=0.001)
    if age > 0.3:
        for i in range(3):
            B((0, 0.335 + i * 0.022, 0.2055), (0.20 - 0.03 * i, 0.004, 0.003), shade(s, 0.82), bev=0.001)
    # nose: bridge, tip, wings
    B((0, 0.195, 0.214), (0.046, 0.085, 0.030), s, r=(-0.16, 0, 0), bev=0.010)
    B((0, 0.158, 0.224), (0.060, 0.038, 0.046), hi, bev=0.012)
    B((0, 0.141, 0.220), (0.044, 0.006, 0.034), shade(s, 0.55), bev=0.002)
    lipc = lip or shade(s, 0.70)
    k.box(MOUTH, (0, 0.0, 0.0), (0.100, 0.010, 0.010), "35100e", kind=GEN, bev=0.002)
    k.box(MOUTH, (0, 0.010, 0.001), (0.108, 0.013, 0.012), lipc, kind=SKIN, bev=0.004)
    for q in (-1, 1):
        k.box(LIPS[q], (0, 0, 0), (0.018, 0.011, 0.011), shade(lipc, 0.80), kind=SKIN, bev=0.003)
    k.box(JAW, (0, -0.012, 0.001), (0.096, 0.016, 0.013), shade(lipc, 1.10), kind=SKIN, bev=0.005)
    if stubble:
        for q in (-1, 1):
            B((q * 0.128, 0.075, 0.2042), (0.130, 0.125, 0.003), shade(s, 1 - 0.10 * stubble), bev=0.001)
        B((0, 0.045, 0.2042), (0.140, 0.062, 0.003), shade(s, 1 - 0.11 * stubble), bev=0.001)
        for i in range(int(420 * stubble)):
            x, y = k.r.uniform(-0.185, 0.185), k.r.uniform(0.016, 0.132)
            if abs(x) < 0.062 and 0.076 < y < 0.116:
                continue
            B((x, y, 0.2058), (0.0024, 0.0036, 0.0012), shade(s, k.r.uniform(0.70, 0.80)), bev=0.0002, kind=GEN)


def hair(k, style="short", c="3a2a20", grey=0.0):
    r = k.r

    def L(p, d, j=1.0, rot=(0, 0, 0), bev=0.007):
        col = shade(c, r.uniform(0.82, 1.18) * j)
        if r.random() < grey:
            col = shade("9a958c", r.uniform(0.85, 1.12))
        k.box(HEAD, p, d, col, r=rot, bev=bev, kind=ENAMEL if False else GEN, rough=0.48)
        n = max(1, int(d[0] / 0.022))
        if d[1] > 0.07 and n > 1:  # strand grooves on the front face of a lock
            for i in range(1, n):
                k.box(HEAD, (0, 0, 0), (0.0022, d[1] * 0.92, 0.002), shade(col, 0.62), bev=0.0005, kind=GEN, m=T(*p, *rot) @ T((i / n - 0.5) * d[0], 0, d[2] / 2 + 0.0004))

    top = 0.462
    if style != "bald":
        k.box(HEAD, (0, 0.445, -0.010), (0.428, 0.060, 0.415), shade(c, 0.6), kind=GEN, rough=0.6, bev=0.014)
    back = {"short": 0.20, "side": 0.17, "long": -0.10, "bob": 0.03, "afro": 0.10, "receding": 0.18, "bald": 0.16, "bun": 0.16, "shag": 0.02}[style]
    front = {"short": 0.40, "side": 0.385, "long": 0.36, "bob": 0.335, "afro": 0.39, "receding": 0.452, "bald": 0.47, "bun": 0.40, "shag": 0.345}[style]
    if style == "afro":
        for i in range(420):
            a, e = r.uniform(0, 2 * pi), r.uniform(-0.25, 1)
            h = np.sqrt(max(0, 1 - e * e))
            p = V(cos(a) * h * 0.275, 0.36 + e * 0.225, sin(a) * h * 0.255 - 0.025)
            if p[2] > 0.13 and p[1] < 0.41:
                continue
            z = r.uniform(0.045, 0.075)
            L(p, (z, z, z), rot=tuple(r.uniform(-0.6, 0.6, 3)), bev=0.012)
        return
    for q in (-1, 1):  # sides, layered from the temple back
        for i in range(6):
            z = 0.150 - i * 0.066
            lo_ = max(back, 0.255 if i < 2 and style in ("short", "side", "receding", "bald", "bun") else back) + r.uniform(-0.012, 0.012)
            hi_ = 0.40 if style == "bald" else top
            if style == "bald" and i < 1:
                continue
            L((q * (0.218 + (0.014 if style in ("long", "bob", "shag") else 0)), (lo_ + hi_) / 2, z), (0.030 if style not in ("long", "bob", "shag") else 0.046, hi_ - lo_, 0.072), rot=(r.uniform(-0.05, 0.05), 0, q * 0.02))
        if style in ("short", "side", "receding"):
            L((q * 0.216, 0.20, 0.118), (0.016, 0.10, 0.040), 0.9)  # sideburn, long for 1978
    for i in range(7):  # nape
        for v in range(2):
            hi_, lo_ = (0.40 if style == "bald" else top), back - (0.02 if style in ("long",) else 0)
            m = (hi_ + lo_) / 2
            a, b = (m, hi_) if v else (lo_, m + 0.02)
            L((-0.186 + i * 0.062, (a + b) / 2, -0.218 - 0.008 * v), (0.066, b - a, 0.036 + (0.02 if style in ("long", "bob") else 0)), rot=(0.03, 0, r.uniform(-0.04, 0.04)))
    if style == "bald":
        return
    lean = {"short": -0.10, "side": -0.34, "receding": -0.22}.get(style, 0.05)
    for j in range(6):  # crown rows combed over
        for i in range(7):
            x, z = -0.186 + i * 0.062, 0.176 - j * 0.074
            h = 0.040 + 0.018 * (1 - (x / 0.21) ** 2) + r.uniform(-0.006, 0.008)
            if style == "receding" and j == 0 and abs(x) > 0.07:
                continue
            L((x, top + h / 2 - 0.004, z), (0.070, h, 0.084), rot=(r.uniform(-0.08, 0.08), 0, lean * 0.5 + r.uniform(-0.05, 0.05)))
    for i in range(8):  # fringe
        x = -0.186 + i * 0.053
        if style == "receding":
            continue
        d = {"side": 0.05 * (x + 0.19) / 0.38, "long": 0.10 * abs(x) / 0.19, "bob": 0.0, "bun": -0.02, "shag": 0.03}.get(style, 0.0)
        lo_ = front - d + r.uniform(-0.010, 0.010)
        L((x, (lo_ + top + 0.012) / 2, 0.214), (0.060, top + 0.012 - lo_, 0.030), rot=(-0.05, 0, lean + r.uniform(-0.05, 0.05)))
    if style == "bun":
        for i in range(26):
            a, e = r.uniform(0, 2 * pi), r.uniform(-1, 1)
            h = np.sqrt(1 - e * e)
            L((cos(a) * h * 0.075, 0.43 + e * 0.075, -0.285 + sin(a) * h * 0.06), (0.05, 0.05, 0.04), rot=tuple(r.uniform(-0.5, 0.5, 3)), bev=0.010)


def hands(k, c, ring=False, kind=SKIN, fat=1.0):
    for q in (-1, 1):
        w = ARM[q][2]
        k.box(w, (0, -0.045, 0), (0.044 * fat, 0.090, 0.088 * fat), c, kind=kind, bev=0.012)
        k.box(w, (0, 0.012, 0), (0.050 * fat, 0.070, 0.064 * fat), shade(c, 0.96), kind=kind, bev=0.014)
        for i in range(4):
            a = FING[q] + 2 * i
            k.box(a, (0, -0.020, 0), (0.024 * fat, 0.044, 0.0205 * fat), shade(c, 1.0 - 0.02 * i), kind=kind, bev=0.006)
            k.box(a + 1, (0, -0.017, 0), (0.021 * fat, 0.038, 0.0190 * fat), shade(c, 1.02), kind=kind, bev=0.006)
            if kind == SKIN:
                k.box(a + 1, (q * 0.0102, -0.026, 0), (0.0025, 0.014, 0.013), shade(c, 1.22), kind=GLOSS, rough=0.35, bev=0.001)
        k.box(FING[q] + 8, (0, -0.026, 0), (0.025 * fat, 0.056, 0.026 * fat), c, kind=kind, bev=0.007)


def trousers(k, c, flare=0.0, crease=True, shoe="1c130e", heel=0.0, belt="2a1a12", sole="0e0b0a"):
    k.box(HIP, (0, -0.015, 0), (0.405, 0.20, 0.235), c, bev=0.016)
    k.box(HIP, (0, 0.085, 0), (0.412, 0.036, 0.243), belt, kind=GLOSS, rough=0.4, bev=0.006)
    k.box(HIP, (0, 0.085, 0.124), (0.046, 0.036, 0.010), "b79a55", kind=METAL, rough=0.3, bev=0.003)
    k.box(HIP, (0, 0.085, 0.127), (0.030, 0.021, 0.008), belt, kind=GLOSS, rough=0.4, bev=0.002)
    for x in (-0.15, -0.075, 0.075, 0.15):
        k.box(HIP, (x, 0.085, 0.122), (0.010, 0.046, 0.008), shade(c, 0.9), bev=0.002)
    k.box(HIP, (0, -0.03, 0.119), (0.026, 0.13, 0.006), shade(c, 0.86), bev=0.002)
    for q in (-1, 1):
        k.box(HIP, (q * 0.168, 0.02, 0.112), (0.004, 0.09, 0.016), shade(c, 0.6), r=(0, 0, q * 0.25), bev=0.001)
        a, b, f = LEG[q]
        k.box(a, (0, -0.165, 0), (0.198, 0.40, 0.215), c, bev=0.022)
        k.box(b, (0, -0.145 - 0.01 * (flare > 0), 0), (0.182 + flare * 0.4, 0.37, 0.200 + flare * 0.5), shade(c, 0.98), bev=0.020)
        k.box(b, (0, -0.300, 0.004), (0.186 + flare, 0.075, 0.206 + flare * 1.2), shade(c, 0.95), bev=0.012)
        if crease:
            k.box(a, (0, -0.18, 0.1085), (0.004, 0.34, 0.004), shade(c, 1.28), bev=0.001)
            k.box(b, (0, -0.16, 0.1015), (0.004, 0.32, 0.004), shade(c, 1.28), bev=0.001)
        for i in range(3):  # knee folds
            k.box(b, (q * 0.004, 0.012 - 0.022 * i, 0.097 - 0.003 * i), (0.150 - 0.02 * i, 0.007, 0.010), shade(c, 0.74), r=(0, 0, q * (0.12 - 0.1 * i)), bev=0.003)
        k.box(f, (0, -0.030, 0.030), (0.120, 0.075, 0.275), shoe, kind=GLOSS, rough=0.28, bev=0.022)
        k.box(f, (0, -0.012, 0.115), (0.112, 0.045, 0.100), shade(shoe, 1.12), kind=GLOSS, rough=0.22, bev=0.018)
        k.box(f, (0, -0.074, 0.030), (0.126, 0.018, 0.284), sole, kind=GEN, bev=0.004)
        k.box(f, (0, -0.072, -0.070), (0.118, 0.026 + heel, 0.080), sole, kind=GEN, bev=0.004)
        for i in range(3):
            k.box(f, (0, 0.011, 0.075 - i * 0.022), (0.062, 0.006, 0.006), shade(shoe, 0.5), kind=GEN, bev=0.002)


def shirt(k, c="e9e6dd", rolled=False, skin="d9a27e", tie=None, loose=0.0, open_=False, tie_len=7):
    k.box(CHEST, (0, 0.30, 0), (0.440, 0.58, 0.225), c, bev=0.030)
    k.box(CHEST, (0, 0.30, 0.1135), (0.032, 0.52, 0.005), shade(c, 0.97), bev=0.001)
    for i in range(0 if tie else 6):
        k.box(CHEST, (0, 0.50 - 0.082 * i, 0.117), (0.010, 0.010, 0.004), "d8d2c4", kind=GLOSS, rough=0.2, bev=0.003)
    for q in (-1, 1):  # collar points
        k.box(CHEST, (q * 0.056, 0.572, 0.112), (0.092, 0.050, 0.016), shade(c, 1.02), r=(0.30, q * 0.10, -q * 0.42), bev=0.006)
        k.box(CHEST, (q * 0.101, 0.588, 0.004), (0.018, 0.044, 0.212), shade(c, 1.02), r=(0, 0, q * 0.10), bev=0.007)
        k.box(CHEST, (q * 0.05, 0.600, -0.104), (0.110, 0.050, 0.020), shade(c, 1.02), bev=0.007)
        for i in range(4):  # drag folds
            k.box(CHEST, (q * (0.115 + 0.012 * i), 0.12 + 0.09 * i, 0.1125), (0.09, 0.011, 0.007), shade(c, 0.95), r=(0, 0, q * (0.5 - 0.2 * i)), bev=0.004)
        a, b, h = ARM[q]
        k.box(a, (0, -0.120, 0), (0.152, 0.36, 0.165), c, bev=0.026)
        for i in range(4):
            k.box(a, (0.012 * (-1) ** i, -0.15 - 0.034 * i, 0.0805), (0.105 - 0.008 * i, 0.013, 0.007), shade(c, 0.95), r=(0, 0, 0.16 * (-1) ** i), bev=0.004)
            k.box(a, (q * 0.0745, -0.14 - 0.036 * i, 0.010), (0.006, 0.012, 0.100), shade(c, 0.95), r=(0.14 * (-1) ** i, 0, 0), bev=0.004)
        if rolled:
            k.box(b, (0, -0.125, 0), (0.098, 0.285, 0.104), skin, kind=SKIN, bev=0.022)
            for i in range(3):
                k.box(b, (0, -0.006 - 0.024 * i, 0), (0.160 - 0.005 * i, 0.036, 0.170 - 0.005 * i), shade(c, 1.0 - 0.025 * i), r=(0.025 * (i - 1), 0, 0.015 * (1 - i)), bev=0.011)
            k.box(b, (0, 0.022, 0), (0.148, 0.055, 0.160), c, bev=0.020)
        else:
            k.box(b, (0, -0.105, 0), (0.136, 0.27, 0.146), c, bev=0.022)
            k.box(b, (0, -0.232, 0), (0.122, 0.044, 0.130), shade(c, 1.02), bev=0.008)
    if tie:
        y = 0.548 - 0.055 * loose
        k.box(CHEST, (0.004 * loose, y, 0.128), (0.050, 0.044, 0.030), tie, r=(0, 0, 0.08 * loose), bev=0.010)
        for i in range(tie_len):
            k.box(CHEST, (0.003 * i * loose, y - 0.052 - 0.060 * i, 0.128 - 0.0012 * i), (0.052 + 0.0065 * i, 0.066, 0.012), shade(tie, 1.0 + 0.06 * (i % 2)), r=(0, 0, 0.02 * loose), bev=0.003)
            k.box(CHEST, (0.003 * i * loose, y - 0.052 - 0.060 * i, 0.1345 - 0.0012 * i), (0.046 + 0.0055 * i, 0.009, 0.002), shade(tie, 1.7), r=(0, 0, 0.55), bev=0.0005)
        if loose > 0.3:
            k.box(CHEST, (0, 0.570, 0.105), (0.040, 0.045, 0.012), skin, kind=SKIN, bev=0.004)


def waistcoat(k, c="33363d"):
    for q in (-1, 1):
        k.box(CHEST, (q * 0.112, 0.175, 0.008), (0.228, 0.36, 0.247), c, bev=0.024)
        k.box(CHEST, (q * 0.156, 0.335, 0.006), (0.132, 0.42, 0.246), c, bev=0.026)
        k.box(CHEST, (q * 0.118, 0.385, 0.120), (0.080, 0.30, 0.012), c, r=(0, 0, -q * 0.22), bev=0.004)
        k.box(CHEST, (q * 0.079, 0.405, 0.1265), (0.026, 0.30, 0.010), shade(c, 1.18), r=(0, 0, -q * 0.22), bev=0.003)
        k.box(CHEST, (q * 0.135, 0.13, 0.132), (0.090, 0.012, 0.006), shade(c, 1.2), r=(0, 0, q * 0.06), bev=0.002)
    k.box(CHEST, (0, 0.27, -0.112), (0.40, 0.54, 0.03), shade(c, 0.75), bev=0.012)
    for i in range(4):
        k.box(CHEST, (0.008, 0.29 - 0.078 * i, 0.133), (0.014, 0.014, 0.006), "191512", kind=GLOSS, rough=0.25, bev=0.004)


def jacket(k, c="4a3f35", length=0.20, lapel=0.062, buttons=2, square=None, coat=False, kind=CLOTH):
    d = 0.262
    for q in (-1, 1):
        k.box(CHEST, (q * 0.140, 0.29, 0.0), (0.205, 0.60, d), c, bev=0.030, kind=kind)
        k.box(CHEST, (q * 0.225, 0.515, 0.0), (0.090, 0.110, 0.225), shade(c, 1.03), r=(0, 0, -q * 0.22), bev=0.026, kind=kind)
        k.box(HIP, (q * 0.112, -length / 2 + 0.045, 0.004), (0.222, length + 0.10, d + 0.004), shade(c, 0.99), r=(0, 0, q * 0.03), bev=0.018, kind=kind)
        # peaked wide lapel, two planes
        k.box(CHEST, (q * 0.086, 0.385, 0.137), (lapel, 0.270, 0.013), shade(c, 1.12), r=(0, 0, -q * 0.26), bev=0.004, kind=kind)
        k.box(CHEST, (q * 0.128, 0.500, 0.136), (lapel * 1.15, 0.046, 0.013), shade(c, 1.12), r=(0, 0, q * 0.16), bev=0.004, kind=kind)
        k.box(CHEST, (q * 0.100, 0.553, 0.134), (0.044, 0.088, 0.016), shade(c, 1.07), r=(0, 0, q * 0.42), bev=0.004, kind=kind)
        k.box(HIP, (q * 0.135, 0.02, 0.138), (0.120, 0.044, 0.010), shade(c, 1.10), bev=0.004, kind=kind)
        a, b, h = ARM[q]
        k.box(a, (0, -0.125, 0), (0.166, 0.37, 0.180), c, bev=0.030, kind=kind)
        k.box(b, (0, -0.110, 0), (0.150, 0.285, 0.162), shade(c, 0.98), bev=0.024, kind=kind)
        k.box(b, (0, -0.262, 0), (0.118, 0.030, 0.128), "e9e6dd", bev=0.006)
        for i in range(3):
            k.box(b, (q * 0.03, -0.205 - 0.018 * i, -0.082), (0.010, 0.010, 0.005), "191512", kind=GLOSS, rough=0.25, bev=0.003)
            k.box(b, (0, 0.010 - 0.024 * i, 0.079), (0.120 - 0.02 * i, 0.007, 0.010), shade(c, 0.74), r=(0, 0, q * (0.2 - 0.15 * i)), bev=0.003, kind=kind)
    k.box(CHEST, (0, 0.555, -0.085), (0.23, 0.075, 0.060), shade(c, 1.08), bev=0.014, kind=kind)
    k.box(HIP, (0, -length / 2 + 0.03, -0.130), (0.006, length, 0.012), shade(c, 0.55), bev=0.001)
    for i in range(buttons):
        k.box(CHEST if not coat else CHEST, (0.012, 0.225 - 0.10 * i, 0.136), (0.018, 0.018, 0.008), "1d1611", kind=GLOSS, rough=0.25, bev=0.005)
    if square:
        k.box(CHEST, (0.135, 0.405, 0.137), (0.050, 0.020, 0.010), square, r=(0, 0, 0.1), bev=0.003)
    if coat:
        k.box(CHEST, (0, 0.045, 0), (0.425, 0.046, d + 0.020), shade(c, 0.86), bev=0.006)
        k.box(CHEST, (0.05, 0.045, 0.146), (0.050, 0.054, 0.010), "3a2a1a", kind=GLOSS, rough=0.3, bev=0.004)
        for q in (-1, 1):
            a, b, _ = LEG[q]
            k.box(a, (q * 0.006, -0.185, 0.0), (0.228, 0.37, 0.262), shade(c, 0.97), bev=0.018, kind=kind)
            k.box(CHEST, (q * 0.235, 0.565, 0), (0.090, 0.012, 0.050), shade(c, 1.1), r=(0, 0, -q * 0.22), bev=0.004, kind=kind)


def skirt(k, c, skin, shoe="3a1a16", length=0.40, tights="8a5f45", pleat=True):
    k.box(HIP, (0, 0.03, 0), (0.390, 0.16, 0.232), c, bev=0.016)
    k.box(HIP, (0, 0.100, 0), (0.392, 0.030, 0.236), shade(c, 0.7), kind=GLOSS, rough=0.4, bev=0.006)
    k.box(HIP, (0, -0.05 - length * 0.42, 0), (0.392, length * 0.86, 0.262), c, bev=0.024)
    for q in (-1, 1):
        a, b, f = LEG[q]
        k.box(a, (-q * 0.004, -length / 2 + 0.01, 0), (0.200, length + 0.06, 0.250), c, bev=0.020)
        if pleat:
            for i in range(5):
                k.box(a, (-0.09 + 0.045 * i, -length / 2, 0.126), (0.006, length, 0.004), shade(c, 0.78 if i % 2 else 1.16), bev=0.001)
        k.box(b, (0, -0.135, 0), (0.108, 0.40, 0.118), tights, kind=SKIN, bev=0.030)
        k.box(b, (0, -0.110, -0.018), (0.112, 0.19, 0.112), tights, kind=SKIN, bev=0.034)
        k.box(f, (0, -0.040, 0.055), (0.086, 0.040, 0.205), shoe, kind=GLOSS, rough=0.2, bev=0.014)
        k.box(f, (0, -0.040, -0.040), (0.074, 0.062, 0.070), shoe, kind=GLOSS, rough=0.2, bev=0.014)
        k.box(f, (0, -0.066, -0.055), (0.036, 0.042, 0.036), shade(shoe, 0.5), kind=GEN, bev=0.004)
        k.box(f, (0, 0.0, 0.035), (0.080, 0.035, 0.13), tights, kind=SKIN, bev=0.014)


def glasses(k, c="2a1c14", tint=None):
    for q in (-1, 1):
        for p, d in (((0.105, 0.272), (0.128, 0.011)), ((0.105, 0.189), (0.122, 0.009)), ((0.046, 0.231), (0.010, 0.088)), ((0.165, 0.231), (0.010, 0.088))):
            k.box(HEAD, (q * p[0], p[1], 0.236), (*d, 0.010), c, kind=GLOSS, rough=0.22, bev=0.003)
        k.box(HEAD, (q * 0.216, 0.262, 0.120), (0.008, 0.014, 0.235), c, kind=GLOSS, rough=0.22, bev=0.003)
        k.box(HEAD, (q * 0.224, 0.245, -0.012), (0.008, 0.045, 0.016), c, kind=GLOSS, rough=0.22, bev=0.003)
    k.box(HEAD, (0, 0.248, 0.240), (0.090, 0.010, 0.010), c, kind=GLOSS, rough=0.22, bev=0.003)


def fedora(k, c="4a4038", band="1e1814"):
    m = T(0, 0.435, -0.005, -0.06)
    b = k.on(HEAD)
    b.lathe([(0.0, 0.175), (0.10, 0.182), (0.185, 0.150), (0.222, 0.030), (0.226, 0.0), (0.330, -0.012), (0.336, -0.004), (0.332, 0.004), (0.232, 0.012)], c, 28, kind=CLOTH, m=m @ np.diag([1, 1, 1.08, 1]))
    b.lathe([(0.2275, 0.004), (0.2285, 0.040), (0.2225, 0.044)], band, 28, kind=CLOTH, m=m @ np.diag([1, 1, 1.08, 1]))
    k.box(HEAD, (0.232, 0.462, 0.0), (0.012, 0.036, 0.06), band, bev=0.003)


def welder_gear(k, c="6b4a2e", visor=True):
    """Split-leather jacket and apron, cuffed gauntlets, fibre helmet with a dark window."""
    d = 0.275
    k.box(CHEST, (0, 0.29, 0), (0.455, 0.60, d), c, bev=0.034, kind=PLY if False else CLOTH)
    k.box(CHEST, (0.03, 0.30, 0.141), (0.030, 0.56, 0.006), shade(c, 0.8), bev=0.002)
    for i in range(6):
        k.on(CHEST).ball(V(0.03, 0.52 - 0.088 * i, 0.147), 0.0075, "8d8f92", 10, kind=METAL, rough=0.3)
    for q in (-1, 1):
        a, b, h = ARM[q]
        k.box(CHEST, (q * 0.215, 0.525, 0), (0.12, 0.10, 0.25), shade(c, 1.12), r=(0, 0, -q * 0.2), bev=0.030)
        k.box(a, (0, -0.125, 0), (0.178, 0.38, 0.192), c, bev=0.032)
        k.box(b, (0, -0.070, 0), (0.160, 0.20, 0.172), shade(c, 0.94), bev=0.026)
        k.box(b, (0, -0.195, 0), (0.176, 0.135, 0.186), "b9854a", bev=0.016)
        for i in range(8):
            k.box(b, (-0.07 + 0.02 * i, -0.135, 0.094), (0.010, 0.004, 0.003), "5b3a1c", bev=0.001)
        for i in range(3):
            k.box(a, (0, -0.10 - 0.06 * i, 0.094), (0.13, 0.008, 0.010), shade(c, 0.7), r=(0, 0, q * 0.2 * (i - 1)), bev=0.003)
    k.box(CHEST, (0, 0.555, -0.02), (0.27, 0.10, 0.25), shade(c, 1.05), bev=0.024)
    k.box(HIP, (0, -0.10, 0.128), (0.37, 0.36, 0.020), shade(c, 0.86), bev=0.006)  # apron skirt
    k.box(HIP, (0, 0.07, 0), (0.45, 0.10, d + 0.006), c, bev=0.014)
    if visor:
        s = "2b2d2b"
        k.box(HEAD, (0, 0.225, 0.190), (0.470, 0.500, 0.155), s, bev=0.040, kind=GLOSS, rough=0.45)
        k.box(HEAD, (0, 0.045, 0.205), (0.360, 0.160, 0.150), s, r=(0.20, 0, 0), bev=0.040, kind=GLOSS, rough=0.45)
        k.box(HEAD, (0, 0.265, 0.272), (0.250, 0.130, 0.018), shade(s, 1.5), bev=0.006, kind=GLOSS, rough=0.4)
        k.box(HEAD, (0, 0.265, 0.282), (0.205, 0.088, 0.006), "0a1a12", bev=0.003, kind=WINDOW, rough=0.05)
        for q in (-1, 1):
            k.on(HEAD).lathe([(0.0, 0.012), (0.030, 0.012), (0.034, 0.0)], "8d8f92", 16, kind=METAL, rough=0.35, m=T(q * 0.238, 0.29, 0.10, 0, 0, -q * pi / 2))
        for x, y, rz in ((-0.15, 0.13, 0.5), (0.13, 0.10, -0.3), (0.16, 0.38, 0.9), (-0.17, 0.40, -0.6)):
            k.box(HEAD, (x, y, 0.2685), (0.045, 0.004, 0.002), "6a6d68", r=(0, 0, rz), bev=0.0005, kind=GEN)
        k.box(HEAD, (0, 0.455, -0.03), (0.445, 0.050, 0.40), "7a3a2a", bev=0.020)  # welding cap
        k.box(HEAD, (0, 0.40, -0.05), (0.440, 0.10, 0.38), "7a3a2a", bev=0.016)


def _limb(a, b, pole):
    """Frame at a whose -Y runs to b, with +Z toward the pole."""
    y = unit(a - b)
    z = unit(pole - y * (pole @ y))
    m = np.eye(4)
    m[:3, :3] = np.array([np.cross(y, z), y, z]).T
    m[:3, 3] = a
    return m


def reach(s, w, la, lb, pole):
    """Two-bone IK. Returns the joint position; the target is pulled in if it is out of reach."""
    d = w - s
    n = np.linalg.norm(d)
    L = min(n, (la + lb) * 0.9995)
    u = d / max(n, 1e-9)
    x = (la * la - lb * lb + L * L) / (2 * L)
    h = np.sqrt(max(0.0, la * la - x * x))
    p = unit(pole - u * (pole @ u))
    return s + u * x + p * h, s + u * L


def pose(hip=(0, 0, 0), hrot=(0, 0, 0), spine=(0, 0, 0), head=(0, 0, 0), arms=None, feet=None, curl=None, thumb=None, look=(0, 0), blink=0.0, brow=(0, 0), mouth=(0, 0, 0), squint=0.0, neck=0.0, props=None):
    """arms[q]: dict(at=wrist, pole=elbow side, hand=3x3 or None) or dict(rot=(rx,ry,rz), elbow=a).
    feet[q]: (ankle position, pitch, yaw). brow: (raise, frown). mouth: (open, smile, press)."""
    B = [np.eye(4)] * NB
    H = T(hip[0], HIP_Y + hip[1], hip[2], *hrot)
    B[HIP] = H
    C = H @ T(0, 0.08, 0) @ T(0, 0, 0, *spine)
    B[CHEST] = C
    N = C @ T(0, NECK, neck) @ T(0, 0, 0, *head)
    B[HEAD] = N
    arms, feet, curl, thumb = arms or {}, feet or {}, curl or {}, thumb or {}
    for q in (1, -1):
        a = arms.get(q, dict(rot=(0, 0, q * 0.07), elbow=0.12))
        S = C @ T(q * SHO[0], SHO[1], 0)
        if "at" in a:
            s, w = S[:3, 3], np.asarray(a["at"], float)
            e, w = reach(s, w, UA, FA, np.asarray(a.get("pole", (q * 0.5, -0.6, -0.6)), float))
            fr = np.cross(e - s, w - e)
            up = unit(np.cross(unit(w - s), unit(fr) if np.linalg.norm(fr) > 1e-6 else V(q, 0, 0)))
            U, F = _limb(s, e, unit(w - e) * 0.9 + 1e-3 * up), _limb(e, w, unit(e - s) * -0.0 + np.asarray(a.get("roll", (0, 0.2, 1)), float))
            W = F @ T(0, -FA, 0)
            if a.get("hand") is not None:
                R = np.eye(4)
                R[:3, :3] = a["hand"]
                R[:3, 3] = w
                W = R
        else:
            U = S @ T(0, 0, 0, *a["rot"])
            F = U @ T(0, -UA, 0, -a.get("elbow", 0.1))
            W = F @ T(0, -FA, 0, *a.get("wrist", (0, 0, 0)))
        i, j, h = ARM[q]
        B[i], B[j], B[h] = U, F, W
        cu = np.broadcast_to(np.asarray(curl.get(q, 0.35), float), 4)
        for f in range(4):
            K = W @ T(0, -0.088, 0.033 - 0.022 * f, 0, 0, -q * cu[f])
            B[FING[q] + 2 * f] = K
            B[FING[q] + 2 * f + 1] = K @ T(0, -0.040, 0, 0, 0, -q * cu[f] * 1.15)
        th = thumb.get(q, (0.55, 0.25))
        B[FING[q] + 8] = W @ T(-q * 0.004, -0.028, 0.046, -th[0], 0, -q * th[1])
        P = (props or {}).get(q)
        if P is None:  # a carried case hangs plumb from the grip, trailing the swing slightly
            P = T(*(W @ V(0, -0.085, 0, 1))[:3], 0.25 * atan2(-W[2, 1], W[1, 1])) @ T(0, 0.085, 0)
            B[PROP[q]] = P
        else:
            B[PROP[q]] = W @ P
        L = H @ T(q * HX, -0.05, 0)
        ank, fp, fy = feet.get(q, (V(q * HX, FOOT, 0), 0, 0))
        kn, an = reach(L[:3, 3], np.asarray(ank, float), TH, SH, H[:3, 2] + 0.12 * q * H[:3, 0])
        i, j, h = LEG[q]
        fwd = H[:3, 2]
        B[i], B[j] = _limb(L[:3, 3], kn, fwd + V(0, 0.4, 0)), _limb(kn, an, fwd + V(0, 0.2, 0))
        B[h] = T(*an, fp, atan2(fwd[0], fwd[2]) + fy)
        ex, ey = look
        B[EYE[q]] = N @ T(q * 0.105 + 0.026 * ex, 0.232 + 0.012 * ey, 0.2125)
        shut = np.clip(blink + 0.10 + 0.25 * squint - 0.05 * brow[0] + 0.10 * max(0, -ey), 0, 1)
        B[LID[q]] = N @ T(q * 0.105, 0.2625 - 0.058 * shut, 0.2115)
        B[SHUT[q]] = N @ T(q * 0.105, 0.266, 0.2105) @ np.diag([1, 0.0035 + 0.058 * shut, 1, 1])
        B[LOLID[q]] = N @ T(q * 0.105, 0.203 + 0.010 * squint + 0.010 * blink, 0.2115)
        B[BROW[q]] = N @ T(q * (0.108 - 0.010 * brow[1]), 0.292 + 0.022 * brow[0] - 0.012 * brow[1], 0.211, 0, 0, q * (0.30 * brow[1] - 0.05 - 0.10 * brow[0]))
    o, sm, pr = mouth
    M = N @ T(0, 0.098, 0.2085)
    B[MOUTH] = M @ np.diag([1 + 0.16 * sm - 0.10 * pr, 1 + 2.6 * o, 1, 1])
    for q in (1, -1):
        B[LIPS[q]] = M @ T(q * (0.055 + 0.006 * sm), 0.001 + 0.016 * sm - 0.012 * o, 0.001, 0, 0, q * 0.55 * sm)
    B[JAW] = M @ T(0, -0.030 * o, 0) @ np.diag([1 + 0.12 * sm - 0.1 * pr, 1 - 0.35 * pr, 1, 1])
    return np.array(B)


def blink_at(t, seed=0, rate=3.7):
    """0..1 lid closure with natural irregular timing."""
    k = int(t / rate)
    for j in (k - 1, k):
        c = j * rate + 0.4 + (np.sin(j * 12.9898 + seed * 78.233) * 43758.5453 % 1) * (rate - 1)
        d = t - c
        if 0 <= d < 0.26:
            return float(np.clip(d / 0.07, 0, 1) if d < 0.11 else np.clip((0.26 - d) / 0.15, 0, 1))
    return 0.0


def walk(s, stride=0.56, lift=0.085, swing=0.42, bob=0.022, carry=0, sway=0.02, seed=0.0, arms=True):
    """Pose at distance s along the path. Feet stay planted on the ground through each stance."""
    p = s / (2 * stride)
    feet = {}
    for q in (1, -1):
        u = (p + (0.0 if q > 0 else 0.5)) % 1.0
        st = 0.60
        reach_ = stride * 2 * st
        if u < st:
            z, y = reach_ * (0.5 - u / st), 0.0
            pitch = -0.28 * max(0, 1 - u / 0.09) + 0.62 * max(0, (u - 0.44) / (st - 0.44)) ** 1.6
            y += 0.115 * max(0, sin(pitch)) * 0.95
        else:
            v = (u - st) / (1 - st)
            e = v * v * (3 - 2 * v)
            # match the ground speed at toe-off and heel-strike
            z = reach_ * (-0.5 + e) + stride * 2 * (1 - st) * (v * (1 - v) * (2 * v - 1)) * 1.0
            pitch = 0.62 * (1 - v) ** 2 - 0.28 * v**3
            y = lift * sin(pi * v) ** 1.0 + 0.115 * max(0, sin(pitch)) * 0.95
        feet[q] = (V(q * 0.088, FOOT + y, z), pitch, 0.06 * q)
    c = cos(4 * pi * p)
    yaw = 0.10 * sin(2 * pi * p + 0.9)
    A = {}
    if arms:
        for q in (1, -1):
            g = swing * (0.35 if q == carry else 1.0)
            a = -g * sin(2 * pi * p + 1.25 + (0 if q > 0 else pi)) - 0.05
            A[q] = dict(rot=(-a, 0, q * 0.075), elbow=0.16 + 0.22 * max(0, a) + 0.05)
    return dict(hip=(sway * sin(2 * pi * p + 0.6), -0.048 - bob * c, 0), hrot=(0.03, -yaw * 0.6, 0.03 * sin(2 * pi * p + 0.6)), spine=(0.03, yaw * 1.5, -0.035 * sin(2 * pi * p + 0.6)), head=(-0.04, -yaw * 0.8, 0), feet=feet, arms=A)


def palm(fingers, face, q):
    """Hand rotation from two directions: where the fingers point and where the palm faces."""
    y = -unit(np.asarray(fingers, float))
    x = np.asarray(face, float) * -q
    x = unit(x - y * (x @ y))
    return np.array([x, y, np.cross(x, y)]).T


def hold(q, at, fingers, face, pole=None):
    """Arm entry for pose(): wrist position, finger direction, palm direction, elbow side."""
    return dict(at=V(*at), pole=pole or (q * 0.9, -0.6, -0.2), hand=palm(fingers, face, q))
