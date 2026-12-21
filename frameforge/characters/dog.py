"""Golden retriever. Anatomical proportions (0.57 m at the withers), skinned mesh and shell fur.

Bind pose is Y-up, facing +Z, paws on y=0. Feet are solved with two-link IK from planted
targets, so a paw in contact does not slide with the body.
"""
import numpy as np
from math import sin, cos, pi, sqrt
from functools import lru_cache
from pathlib import Path
from frameforge.core.engine import V, T, I, pos, unit, rgb, sat, ease
from frameforge.core.cinematic import Mesh
from frameforge.core.modeling import Build, GLOSS, GEN

J = dict(
    pelvis=V(0, 0.475, -0.235), loin=V(0, 0.485, -0.09), chest=V(0, 0.475, 0.09), neck=V(0, 0.515, 0.245),
    skull=V(0, 0.705, 0.385), nose=V(0, 0.665, 0.60), jaw=V(0, 0.672, 0.425), chin=V(0, 0.628, 0.572),
)
TAIL = [V(0, 0.50, -0.335), V(0, 0.475, -0.44), V(0, 0.425, -0.54), V(0, 0.385, -0.64), V(0, 0.375, -0.735)]
LEG = {}
for k in (-1, 1):
    LEG["f", k] = [V(k * 0.078, 0.415, 0.205), V(k * 0.086, 0.285, 0.135), V(k * 0.080, 0.095, 0.172), V(k * 0.080, 0.022, 0.215)]
    LEG["h", k] = [V(k * 0.070, 0.425, -0.235), V(k * 0.094, 0.275, -0.165), V(k * 0.084, 0.150, -0.315), V(k * 0.084, 0.022, -0.265)]
EAR = {k: (V(k * 0.066, 0.752, 0.372), V(k * 0.096, 0.640, 0.392)) for k in (-1, 1)}

BONES = ["pelvis", "loin", "chest", "neck", "head", "jaw"]
for e in "fh":
    for k in (-1, 1):
        BONES += [(e, k, i) for i in range(3)]
BONES += [("ear", -1), ("ear", 1)] + [("tail", i) for i in range(4)]
IDX = {b: i for i, b in enumerate(BONES)}


def _cone(p, a, b, ra, rb):
    d = b - a
    h = np.clip(((p - a) @ d) / (d @ d), 0, 1)
    return np.linalg.norm(p - a - h[..., None] * d, axis=-1) - (ra + (rb - ra) * h)


def _ell(p, c, r, m=None):
    q = p - c
    if m is not None:
        q = q @ m
    r = np.asarray(r, float)
    k0 = np.linalg.norm(q / r, axis=-1)
    k1 = np.linalg.norm(q / (r * r), axis=-1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def _smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def _rx(a):
    return T(0, 0, 0, a)[:3, :3]


def field(p):
    q = p.copy()
    q[..., 0] = abs(q[..., 0])
    # trunk: deep keel, tucked loin, muscled croup
    d = _ell(q, V(0, 0.415, 0.135), (0.112, 0.152, 0.205))
    d = _smin(d, _ell(q, V(0, 0.44, -0.04), (0.100, 0.112, 0.20)), 0.05)
    d = _smin(d, _ell(q, V(0, 0.445, -0.225), (0.098, 0.105, 0.125)), 0.05)
    d = _smin(d, _ell(q, V(0, 0.40, 0.275), (0.066, 0.095, 0.075)), 0.05)
    d = _smin(d, _cone(q, V(0, 0.485, 0.215), V(0, 0.668, 0.355), 0.094, 0.066), 0.055)
    # skull, stop, squared muzzle, cheeks, brow
    h = _ell(q, V(0, 0.712, 0.415), (0.067, 0.060, 0.083))
    m = _cone(q * V(1, 1, 1), V(0.012, 0.678, 0.485), V(0.011, 0.669, 0.578), 0.036, 0.0275)
    h = _smin(h, m, 0.022)
    h = _smin(h, _ell(q, V(0.040, 0.676, 0.445), (0.030, 0.034, 0.048)), 0.022)
    h = _smin(h, _ell(q, V(0.031, 0.741, 0.470), (0.021, 0.011, 0.020)), 0.016)
    h = _smin(h, _ell(q, V(0.020, 0.657, 0.560), (0.015, 0.018, 0.028)), 0.012)
    h = np.maximum(h, -(_ell(q, V(0.0385, 0.7205, 0.4955), (0.0150, 0.0125, 0.0145))))
    d = _smin(d, h, 0.03)
    # ears: folded leather flap
    a, b = EAR[1]
    e = _ell(q, (a + b) / 2 + V(0.004, 0, 0), (0.0165, 0.074, 0.044), T(0, 0, 0, 0.10, -0.42, 0.20)[:3, :3])
    d = _smin(d, e, 0.012)
    # limbs
    f, g = LEG["f", 1], LEG["h", 1]
    d = _smin(d, _cone(q, V(0.066, 0.445, 0.20), f[1], 0.066, 0.040), 0.035)
    l = _cone(q, f[1], f[2], 0.036, 0.0245)
    l = _smin(l, _cone(q, f[2], f[3] + V(0, 0.018, -0.012), 0.0245, 0.025), 0.015)
    l = _smin(l, _ell(q, f[3] + V(0, 0.003, 0.012), (0.033, 0.024, 0.043)), 0.014)
    d = _smin(d, l, 0.022)
    d = _smin(d, _cone(q, V(0.060, 0.43, -0.225), g[1] + V(-0.008, 0.02, -0.012), 0.088, 0.050), 0.035)
    l = _cone(q, g[1], g[2], 0.045, 0.0235)
    l = _smin(l, _cone(q, g[2], g[3] + V(0, 0.016, -0.01), 0.0235, 0.0235), 0.012)
    l = _smin(l, _ell(q, g[3] + V(0, 0.003, 0.012), (0.031, 0.024, 0.042)), 0.014)
    d = _smin(d, l, 0.022)
    for i in range(4):
        d = _smin(d, _cone(q, TAIL[i], TAIL[i + 1], 0.030 - 0.004 * i, 0.026 - 0.004 * i), 0.016)
    # paw pads end flat at the ground
    return np.maximum(d, 0.001 - q[..., 1])


SEG = {
    "pelvis": (J["pelvis"] - V(0, 0, 0.07), J["pelvis"] + V(0, 0, 0.03)), "loin": (J["loin"] - V(0, 0, 0.09), J["loin"] + V(0, 0, 0.05)),
    "chest": (J["chest"], V(0, 0.42, 0.25)), "neck": (J["neck"] + V(0, 0.03, 0.02), V(0, 0.665, 0.35)),
    "head": (V(0, 0.715, 0.40), V(0, 0.675, 0.59)), "jaw": (V(0, 0.60, 0.50), V(0, 0.60, 0.55)),
}


COAT = Path(__file__).with_name("assets") / "retriever_coat.npz"


def sculpt(target=11000):
    """Rebuild the coat surface from field(). Needs scikit-image and fast-simplification."""
    from skimage.measure import marching_cubes
    import fast_simplification

    lo, hi, st = V(-0.17, -0.012, -0.80), V(0.17, 0.80, 0.645), 0.0060
    g = np.stack(np.meshgrid(*[np.arange(lo[i], hi[i], st) for i in range(3)], indexing="ij"), -1)
    v, f, _, _ = marching_cubes(field(g).astype("f4"), 0.0, spacing=(st,) * 3)
    v = _project(v + lo)
    v, f = fast_simplification.simplify(v.astype("f4"), f.astype("i4"), target_count=target, agg=4)
    COAT.parent.mkdir(exist_ok=True)
    np.savez_compressed(COAT, v=_project(v.astype(float)).astype("f4"), f=f.astype("u2" if len(v) < 65536 else "i4"))


def _grad(v, e):
    return np.stack([field(v + e * np.eye(3)[i]) - field(v - e * np.eye(3)[i]) for i in range(3)], 1) / (2 * e)


def _project(v):
    for _ in range(2):  # Newton steps onto the exact surface
        n = _grad(v, 0.0016)
        v = v - n * (field(v) / np.maximum(0.2, (n * n).sum(1)))[:, None] * 0.9
    return v


@lru_cache(None)
def model():
    d = np.load(COAT)
    v, f = d["v"].astype(float), d["f"].astype(int)
    n = _grad(v, 0.003)
    n /= np.linalg.norm(n, axis=1)[:, None]
    # weights
    W = np.full((len(v), len(BONES)), 9.0)
    for b, i in IDX.items():
        if isinstance(b, str):
            a, c = SEG[b]
            r = dict(pelvis=0.09, loin=0.095, chest=0.12, neck=0.07, head=0.055, jaw=0.0)[b]
        elif b[0] in "fh" and len(b) == 3:
            q = LEG[b[0], b[1]]
            a, c, r = q[b[2]], q[b[2] + 1], [0.05, 0.028, 0.02][b[2]]
        elif b[0] == "ear":
            a, c = EAR[b[1]]
            r = 0.014
            a = a + (c - a) * 0.25
        else:
            a, c, r = TAIL[b[1]], TAIL[b[1] + 1], 0.024
        W[:, i] = np.maximum(_cone(v, a, c, r, r), 0) + 0.004
        if not isinstance(b, str) and b[0] in "fh" and len(b) == 3:
            W[:, i] += 9.0 * (v[:, 0] * b[1] < 0.004)
            W[:, i] += 9.0 * (v[:, 1] > 0.47)
        if not isinstance(b, str) and b[0] == "ear":
            W[:, i] += 9.0 * (abs(v[:, 0]) < 0.066) * (v[:, 2] > 0) + 9.0 * (v[:, 0] * b[1] < 0)
        if b == "jaw":
            W[:, i] = 9.0
    head = (v[:, 2] > 0.425) & (v[:, 1] > 0.6)
    W[head] = np.where(np.isin(np.arange(len(BONES)), [IDX["head"], IDX["ear", -1], IDX["ear", 1]]), W[head], 9.0)
    w = 1 / W ** 3.2
    w[W > 5] = 0
    w[:, IDX["head"]] += 1e-9
    top = np.argsort(-w, 1)[:, :4]
    tw = np.take_along_axis(w, top, 1)
    tw /= tw.sum(1, keepdims=True)
    # coat: cream belly and feathering, darker gold on back and ears
    x, y, z = abs(v[:, 0]), v[:, 1], v[:, 2]
    gold, cream, deep = np.array(rgb("b98a54")), np.array(rgb("d9cab0")), np.array(rgb("94683c"))
    S = lambda a, b, u: np.clip((u - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((u - a) / (b - a), 0, 1))
    k = S(0.1, -0.75, n[:, 1]) * S(0.1, 0.3, y)
    k = np.maximum(k, 0.75 * S(0.02, -0.7, n[:, 2]) * S(0.42, 0.25, y))
    k = np.maximum(k, 0.8 * S(0.60, 0.56, y) * S(0.2, 0.28, z) * S(0.0, 0.7, n[:, 2]))
    k = np.maximum(k, 0.55 * S(0.50, 0.56, z) * S(0.72, 0.68, y))
    k = np.maximum(k, 0.6 * (z < -0.36) * S(0.3, -0.7, n[:, 1]))
    c = gold + (cream - gold) * k[:, None]
    top_ = S(0.4, 1.0, n[:, 1]) * 0.45 * (y > 0.4)
    ear = (tw * np.isin(top, [IDX["ear", -1], IDX["ear", 1]])).sum(1)
    c = c + (deep - c) * np.maximum(top_, 0.7 * ear)[:, None]
    # fur length in metres
    L = np.full(len(v), 0.024)
    L += 0.020 * S(-0.1, -0.9, n[:, 1]) * ((y > 0.24) & (z < 0.33))
    L += 0.024 * S(0.60, 0.50, y) * S(0.2, 0.30, z) * S(0.0, 0.8, n[:, 2])
    L += 0.016 * S(0.0, -0.8, n[:, 2]) * ((y > 0.13) & (y < 0.42))
    L += (z < -0.36) * (0.012 + 0.036 * S(0.4, -0.6, n[:, 1]))
    L = np.where(y < 0.13, 0.007, L)
    L = np.where(y < 0.045, 0.0045, L)
    hd = S(0.36, 0.44, z) * S(0.60, 0.64, y)
    L = L * (1 - hd) + 0.0075 * hd
    L = np.where((z > 0.50) & (y > 0.6), 0.0026, L)
    L = L * (1 - ear) + 0.012 * ear
    eye = np.linalg.norm(np.stack([x, y, z], 1) - V(0.0385, 0.7205, 0.4955), axis=1)
    q = S(0.027, 0.014, eye)
    c = c + (np.array(rgb("38231a")) - c) * (0.92 * q)[:, None]
    L = L * (1 - 0.9 * q) + 0.0003
    cd = abs((v - V(0, 0.583, 0.291)) @ (_rx(0.65) @ V(0, 1, 0)))
    L = np.where((y > 0.5) & (z > 0.15) & (z < 0.42) & (ear < 0.2), L * (0.12 + 0.88 * S(0.013, 0.040, cd)), L)
    nose = S(0.026, 0.017, np.linalg.norm(v - V(0, 0.684, 0.597), axis=1))
    L *= 1 - nose
    lip = (z > 0.50) & (y < 0.651) & (n[:, 1] < -0.35)
    c[lip] = rgb("3a2622"); L[lip] = 0.0008
    pads = (y < 0.006) & (n[:, 1] < -0.6)
    c[pads] = rgb("2a201e"); L[pads] = 0
    rows = np.zeros((len(v), 21))
    rows[:, :3], rows[:, 3:6], rows[:, 6:9] = v, n, c
    rows[:, 9], rows[:, 11] = 0.6, L
    rows[:, 13:17], rows[:, 17:21] = top, tw
    return Mesh(rows, f[:, ::-1] if _flip(v, f, n) else f, skin=True)


def _flip(v, f, n):
    g = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    return (g * n[f[:, 0]]).sum() < 0


@lru_cache(None)
def features():
    """Rigid head parts: eyes with lids, wet nose, lower jaw with tongue and teeth."""
    b = Build()
    for k in (-1, 1):
        p = V(k * 0.0368, 0.7200, 0.4882)
        b.ball(p, 0.0128, "4a2610", 24, kind=GLOSS, rough=0.05)
        b.ball(p + V(k * 0.0022, 0.0004, 0.0052), (0.0093, 0.0093, 0.0088), "060303", 20, kind=GLOSS, rough=0.04)
        b.ball(p + V(k * 0.0010 + 0.0028, 0.0047, 0.0128), 0.0014, "fffaf0", 8, kind=13, extra=1.6)
    b.ball(V(0, 0.6845, 0.5985), (0.0185, 0.0135, 0.0125), "14100f", 24, kind=17, rough=0.2)
    b.ball(V(0, 0.673, 0.599), (0.009, 0.011, 0.009), "14100f", 16, kind=17, rough=0.2)
    for k in (-1, 1):
        b.ball(V(k * 0.0095, 0.6825, 0.6075), (0.0038, 0.0042, 0.0036), "020101", 10)
    lids = Build()
    a = np.linspace(-0.12, pi / 2, 9)
    q = np.arange(28) * 2 * pi / 28
    cap = np.stack([np.cos(a)[:, None] * np.cos(q), np.repeat(np.sin(a)[:, None], 28, 1), np.cos(a)[:, None] * np.sin(q)], 2) * 0.0139
    lids.grid(cap, "7d5a36", closed=True, inside=np.zeros((9, 3)), rough=0.7)
    j = Build()
    u = 1 - (1 - np.linspace(0, 1, 9)) ** 1.6
    line = V(0, 0.650, 0.44) + u[:, None] * V(0, -0.010, 0.128)
    w = (0.029 - 0.010 * u) * np.sqrt(np.maximum(0.03, 1 - np.maximum(0, (u - 0.72) / 0.28) ** 2))
    ang = np.linspace(-pi, 0, 15)
    ring = np.stack([w[:, None] * np.cos(ang), 0.019 * np.sin(ang) * np.minimum(1, w[:, None] / 0.018), np.zeros((9, 15))], 2) + line[:, None]
    j.grid(ring, "d9b684", inside=line + V(0, 0.01, 0), rough=0.7)
    j.fan(ring[-1], V(0, 0, 1), "d9b684")
    top = np.stack([w[:, None] * 0.96 * np.linspace(-1, 1, 5), np.zeros((9, 5)), np.zeros((9, 5))], 2) + line[:, None] - V(0, 0.003, 0)
    j.add(top, np.tile(V(0, 1, 0), (45, 1)), [t for i in range(8) for k in range(4) for t in ([i * 5 + k, i * 5 + k + 1, i * 5 + k + 6], [i * 5 + k, i * 5 + k + 6, i * 5 + k + 5])], "4a1c1c", kind=17)
    for k in (-1, 1):
        j.tube([line[i] + V(k * w[i] * 0.98, 0.001, 0) for i in range(9)], 0.0032, "241614", 6, kind=17, rough=0.3)
        j.add(*_cone_mesh(line[6] + V(k * 0.013, 0, 0), 0.0032, 0.012), "f4ead6")
    tongue = Build()
    n = 16
    s = np.linspace(0, 1, n)
    path = np.stack([0 * s, 0.652 + 0.012 * np.sin(s * pi * 0.8) - 0.052 * np.maximum(0, s - 0.62) ** 1.0 * 2.1, 0.45 + 0.135 * np.minimum(1, s * 1.25) + 0.008 * s], 1)
    wt = 0.017 + 0.004 * np.sin(s * pi) - 0.014 * np.maximum(0, (s - 0.8) / 0.2) ** 2
    a = np.arange(14) * 2 * pi / 14
    rg = path[:, None] + np.stack([wt[:, None] * np.cos(a), 0.0038 * np.sin(a) * np.ones((n, 1)), np.zeros((n, 14))], 2)
    tongue.grid(rg, "e0686c", closed=True, kind=17, rough=0.25)
    collar = Build()
    a = np.linspace(0, 2 * pi, 40, endpoint=False)
    R = _rx(0.93)
    for w0, r0, col in ((0.0, 0, "1f5fa8"),):
        rr = np.stack([np.stack([(0.0965) * np.cos(a), np.full(40, h), (0.0975) * np.sin(a)], 1) * V(1, 1, 1) * (1.0 + e) for h, e in ((-0.012, 0.0), (-0.011, 0.05), (0.011, 0.05), (0.012, 0.0))])
        rr = rr @ _rx(0.65).T + V(0, 0.583, 0.291)
        collar.grid(rr, col, closed=True, rough=0.55)
    tag = V(0, 0.505, 0.372)
    collar.lathe([(0, -0.0012), (0.015, -0.0012), (0.015, 0.0012), (0, 0.0012)], "d8b04a", 24, kind=7, rough=0.25, m=T(*tag, pi / 2 - 0.3))
    collar.tube([V(0, 0.522, 0.363), tag + V(0, 0.012, 0)], 0.003, "b8b8b8", 8, kind=7, rough=0.3)
    return b.mesh(), lids.mesh(), j.mesh(), tongue.mesh(), collar.mesh()


def _cone_mesh(p, r, h):
    a = np.arange(8) * pi / 4
    ring = np.stack([np.cos(a), 0 * a, np.sin(a)], 1)
    v = np.concatenate([p + ring * r, [p + V(0, h, 0)]])
    return v, np.concatenate([ring + V(0, 0.3, 0), [V(0, 1, 0)]]), [[i, (i + 1) % 8, 8] for i in range(8)]


def _aim(a, b):
    a, b = unit(a), unit(b)
    v, c = np.cross(a, b), a @ b
    if c < -0.9999:
        return np.diag([1.0, -1, -1])
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


def _seg(a0, b0, a1, b1, R):
    r = _aim(R @ (b0 - a0), b1 - a1) @ R
    m = np.eye(4)
    m[:3, :3] = r
    m[:3, 3] = a1 - r @ a0
    return m


def _ik(a, c, la, lb, hint):
    d = c - a
    n = np.linalg.norm(d)
    m = min(n, (la + lb) * 0.9985)
    u = d / n
    c = a + u * m
    x = (la * la - lb * lb + m * m) / (2 * m)
    h = unit(hint - u * (hint @ u))
    return a + u * x + h * sqrt(max(0, la * la - x * x)), c


def _about(p, r):
    return T(*p) @ r @ T(*-p)


def pose(root=(0, 0, 0), pitch=0.0, flex=0.0, neck=(0, 0), head=(0, 0, 0), paws=None, tail=(0, 0), wag=0.0, ears=(0, 0), yaw=0.0, bank=0.0):
    """root offsets the trunk. paws maps (end, side) to (dx, y, dz, pitch) from the bind footprint.

    pitch>0 raises the chest. flex>0 gathers the spine. neck=(raise, yaw); head=(raise, yaw, roll).
    """
    B = [None] * len(BONES)
    base = T(*root) @ _about(V(0, 0.44, 0), T(0, 0, 0, -pitch, yaw, bank))
    loin = base
    pel = base @ _about(J["loin"], T(0, 0, 0, -flex * 0.55))
    pelvis = pel @ _about(J["pelvis"] + V(0, 0, 0.05), T(0, 0, 0, -flex * 0.55))
    chest = base @ _about(J["loin"] + V(0, 0, 0.08), T(0, 0, 0, flex * 0.75))
    nk = chest @ _about(J["neck"], T(0, 0, 0, -neck[0], neck[1]))
    hd = nk @ _about(V(0, 0.675, 0.365), T(0, 0, 0, -head[0], head[1], head[2]))
    for n, m in dict(pelvis=pelvis, loin=loin, chest=chest, neck=nk, head=hd, jaw=hd).items():
        B[IDX[n]] = m
    tip = {}
    for (e, k), q in LEG.items():
        dx, y, dz, ang = (paws or {}).get((e, k), (0, 0, 0, 0))
        par = chest if e == "f" else pelvis
        R = par[:3, :3]
        a = (par @ np.append(q[0], 1))[:3]
        toe = V(q[3][0] + dx, q[3][1] + y, q[3][2] + dz)
        # ang tips the foot forward about the toes: heel lifts
        w = toe + _rx(ang) @ (q[2] - q[3])
        la, lb = np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[2] - q[1])
        el, w2 = _ik(a, w, la, lb, R @ (V(k * 0.1, 0, -1) if e == "f" else V(k * 0.12, 0.1, 1)))
        toe = toe + (w2 - w)
        B[IDX[e, k, 0]] = _seg(q[0], q[1], a, el, R)
        B[IDX[e, k, 1]] = _seg(q[1], q[2], el, w2, B[IDX[e, k, 0]][:3, :3])
        m = np.eye(4)
        m[:3, :3] = _aim(q[2] - q[3], w2 - toe)
        m[:3, 3] = toe - m[:3, :3] @ q[3]
        B[IDX[e, k, 2]] = m
        tip[e, k] = toe
    for k in (-1, 1):
        a = EAR[k][0]
        B[IDX["ear", k]] = hd @ _about(a, T(0, 0, 0, ears[1], 0, k * ears[0]))
    m = pelvis
    for i in range(4):
        m = m @ _about(TAIL[i], T(0, 0, 0, tail[0] + tail[1] * i, wag * (0.6 + 0.35 * i)))
        B[IDX["tail", i]] = m
    return np.array(B), hd, nk, tip


MOUTH = V(0, 0.655, 0.578)


def draw(s, m, B, jaw=0.0, blink=0.0, tongue=True, shells=14, blow=(0, 0, 0)):
    """jaw is opening in radians. Returns the world position of the mouth grip."""
    f = features()
    s.draw(model(), m, bones=B, shells=shells, blow=blow)
    hd, nk = B[IDX["head"]], B[IDX["neck"]]
    s.draw(f[0], m @ hd)
    for k in (-1, 1):
        e = m @ hd @ T(k * 0.0368, 0.7200, 0.4882, 0, 0, -k * 0.16)
        s.draw(f[1], e @ T(0, 0, 0, -0.92 + 1.45 * blink))
        s.draw(f[1], e @ np.diag([1.0, -1, 1, 1]) @ T(0, 0, 0, -1.02 + 0.45 * blink))
    J_ = hd @ _about(J["jaw"], T(0, 0, 0, jaw))
    s.draw(f[2], m @ J_)
    if tongue:
        s.draw(f[3], m @ J_)
    s.draw(f[4], m @ nk)
    return (m @ hd @ np.append(MOUTH, 1))[:3]


# --- gaits -----------------------------------------------------------------------------
def _limb(ph, duty, stride, lift, reach=0.0):
    """Phase 0 is touchdown. In stance the paw travels back exactly at body speed."""
    ph %= 1.0
    span = stride * duty
    if ph < duty:
        u = ph / duty
        return 0.0, span * (0.5 - u) + reach, max(0.0, u - 0.62) / 0.38 * 0.75
    u = (ph - duty) / (1 - duty)
    v = u * u * u * (u * (6 * u - 15) + 10)
    y = lift * sin(pi * u ** 0.85) ** 1.0
    return y, span * (-0.5 + v) + reach, 0.75 * (1 - u) ** 2 + 1.25 * sin(pi * min(1, u * 1.15)) * (1 - 0.35 * u)


def trot(dist, amount=1.0, stride=0.82):
    """Diagonal pairs; dist is ground travelled, so planted paws stay planted."""
    ph = dist / stride
    paws = {}
    for (e, k), o in {("f", -1): 0, ("h", 1): 0.02, ("f", 1): 0.5, ("h", -1): 0.52}.items():
        y, z, a = _limb(ph + o, 0.46, stride, 0.085)
        paws[e, k] = (0, y * amount, z * amount, a * amount * 0.8)
    b = cos(4 * pi * (ph - 0.23))
    return dict(root=(0.006 * sin(2 * pi * ph) * amount, (0.010 * -b - 0.012) * amount, 0), paws=paws, pitch=0.012 * sin(4 * pi * ph), bank=0.02 * sin(2 * pi * ph) * amount, neck=(0.05 + 0.03 * b * amount, 0), head=(-0.04, 0, 0), ears=(0.10 + 0.10 * b * amount, 0.0)), ph


def gallop(dist, stride=2.35):
    """Rotary gallop: RH, LH, extended flight, LF, RF, gathered flight."""
    ph = dist / stride
    paws = {}
    for (e, k), o in {("h", 1): 0.0, ("h", -1): 0.08, ("f", -1): 0.44, ("f", 1): 0.54}.items():
        duty = 0.205
        y, z, a = _limb(ph - o, duty, stride, 0.17 if e == "f" else 0.15, 0.04 if e == "f" else 0.05)
        paws[e, k] = (-k * 0.018, y, z, a)
    c = cos(2 * pi * (ph - 0.93))  # +1 gathered, -1 extended
    lift = 0.040 * cos(4 * pi * (ph - 0.35))
    return dict(root=(0, -0.025 + lift, 0), paws=paws, flex=0.42 * c - 0.02, pitch=0.13 * sin(2 * pi * (ph - 0.10)), neck=(-0.34 - 0.10 * c, 0), head=(0.26 + 0.05 * c, 0, 0),
                ears=(0.42 + 0.38 * sin(2 * pi * (ph - 0.12)), -0.55 - 0.2 * c), tail=(0.20 + 0.10 * sin(2 * pi * ph), 0.02)), ph
