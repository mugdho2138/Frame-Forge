"""Period clothing for folk people. Each function dresses a Kit; layers sit in the order they are worn."""
import numpy as np
from math import sin, pi
from frameforge.core.engine import T
from frameforge.core.modeling import *
from frameforge.characters.folk import HIP, CHEST, HEAD, ARM, LEG, SKINS, shade


def kimono(k, c, inner="e6dfcf", edge=None, sash="1a1a22", hakama=None, skin="c99467", patched=False, sleeve=1.0, seed=3):
    """Crossed collar (wearer's left side over right), knotted sash, pleated hakama, split socks and sandals."""
    r = np.random.default_rng(seed)
    edge, hak, skin = edge or shade(c, 0.62), hakama or shade(c, 0.55), SKINS.get(skin, skin)
    k.box(CHEST, (0, 0.30, 0), (0.445, 0.60, 0.236), c, bev=0.03)
    for q, cc, z, w, sh in ((-1, inner, 0.122, 0.060, 0), (1, inner, 0.122, 0.060, 0), (-1, edge, 0.129, 0.052, 0.040), (1, edge, 0.135, 0.052, 0.040)):
        k.box(CHEST, (q * (0.052 + sh), 0.475 - sh * 0.3, z), (w, 0.33, 0.014), cc, r=(0, 0, -q * 0.40), bev=0.005)
        k.box(CHEST, (q * (0.092 + sh * 0.95), 0.600 - sh * 0.2, 0.02), (0.044, 0.036, 0.215 + sh * 0.2), cc, bev=0.010)
    k.box(CHEST, (0, 0.602, -0.105), (0.19, 0.07, 0.04), inner, bev=0.010)
    k.box(CHEST, (0, 0.590, -0.125), (0.21, 0.06, 0.04), edge, bev=0.010)
    k.box(CHEST, (0, 0.06, 0), (0.458, 0.10, 0.252), sash, bev=0.012)
    k.box(CHEST, (0, 0.06, 0.128), (0.46, 0.008, 0.003), shade(sash, 1.9), bev=0.001)
    k.box(CHEST, (0.03, 0.06, 0.136), (0.07, 0.06, 0.022), shade(sash, 1.25), bev=0.010)
    for q in (-1, 1):
        k.box(CHEST, (0.03 + q * 0.03, -0.03, 0.138), (0.028, 0.13, 0.012), shade(sash, 1.2), r=(0, 0, q * 0.22), bev=0.004)
    k.box(HIP, (0, -0.02, 0), (0.45, 0.20, 0.27), hak, bev=0.03)
    for i in range(4):
        k.box(CHEST, (r.uniform(-0.17, 0.17), 0.14 + 0.09 * i, 0.120), (0.10, 0.010, 0.006), shade(c, 0.82), r=(0, 0, r.uniform(-0.7, 0.7)), bev=0.003)
    for q in (1, -1):
        a, b, _ = ARM[q]
        k.box(a, (0, -0.13, 0), (0.148, 0.33, 0.163), c, bev=0.03)
        k.box(b, (0, -0.115, 0), (0.132, 0.20, 0.15), c, bev=0.03)
        if sleeve:
            k.box(b, (0, -0.13, -0.075 * sleeve), (0.105, 0.165, 0.15 + 0.11 * sleeve), c, bev=0.022)
            k.box(b, (0, -0.214, -0.075 * sleeve), (0.111, 0.016, 0.156 + 0.11 * sleeve), edge, bev=0.005)
        k.box(b, (0, -0.235, 0), (0.064, 0.10, 0.068), skin, kind=SKIN, bev=0.018)
        for i in range(3):
            k.box(a, (q * 0.03 * (i - 1), -0.08 - 0.06 * i, 0.083), (0.10, 0.011, 0.007), shade(c, 0.78), r=(0, 0, q * (0.5 - 0.3 * i)), bev=0.004)
        t, l, f = LEG[q]
        k.box(t, (q * 0.012, -0.18, 0), (0.222, 0.43, 0.262), hak, bev=0.03)
        k.box(l, (q * 0.018, -0.125, 0), (0.238, 0.33, 0.286), shade(hak, 0.95), bev=0.03)
        for i in range(5):
            for bone, y, H, z in ((t, -0.18, 0.40, 0.131), (l, -0.125, 0.31, 0.143)):
                k.box(bone, (q * 0.014 - 0.085 + 0.042 * i, y, z), (0.009, H, 0.007), shade(hak, 0.68 if i % 2 else 1.25), bev=0.002)
        k.box(l, (0, -0.31, 0), (0.105, 0.10, 0.115), inner, bev=0.02)
        k.box(f, (0, -0.030, 0.05), (0.092, 0.060, 0.205), inner, bev=0.02)
        k.box(f, (0, -0.072, 0.05), (0.108, 0.024, 0.236), "b8945a", kind=WOOD, bev=0.006)
        for z in (-1, 1):
            k.box(f, (z * 0.022, -0.012, 0.085), (0.018, 0.016, 0.12), "2a2018", r=(0, z * 0.30, 0), bev=0.004)
    if patched:  # mended cloth with visible stitches
        for x, y, w, h, cc in ((-0.13, 0.20, 0.10, 0.09, shade(c, 0.68)), (0.15, 0.33, 0.07, 0.08, "6a7a86")):
            k.box(CHEST, (x, y, 0.121), (w, h, 0.006), cc, r=(0, 0, 0.08), bev=0.002)
            for s in (-1, 1):
                for j in range(4):
                    k.box(CHEST, (x + s * w / 2, y - h / 2 + h * (j + 0.5) / 4, 0.1255), (0.018, 0.005, 0.003), "e6dfcf", bev=0.001)


def haori(k, c="4a3a30", cord="d8cfb8"):
    """Open outer coat with a chest cord."""
    for q in (-1, 1):
        a, b, _ = ARM[q]
        k.box(CHEST, (q * 0.185, 0.20, 0.008), (0.10, 0.80, 0.272), c, bev=0.02)
        k.box(CHEST, (q * 0.128, 0.22, 0.146), (0.030, 0.76, 0.012), shade(c, 1.5), r=(0, 0, -q * 0.05), bev=0.004)
        k.box(a, (0, -0.12, 0), (0.168, 0.34, 0.182), c, bev=0.03)
        k.box(b, (0, -0.10, -0.05), (0.155, 0.20, 0.28), c, bev=0.026)
    k.box(CHEST, (0, 0.20, -0.125), (0.42, 0.80, 0.03), c, bev=0.012)
    k.box(CHEST, (0, 0.33, 0.160), (0.17, 0.012, 0.012), cord, bev=0.005)
    k.box(CHEST, (0, 0.33, 0.166), (0.035, 0.035, 0.016), cord, bev=0.010)


def straw_hat(k, c="c8a566", cord="9c241c", width=0.92):
    """Woven travel hat, tied under the chin."""
    for i in range(9):
        w = width * (1 - 0.106 * i)
        k.box(HEAD, (0, 0.405 + 0.028 * i, 0), (w, 0.032, w), shade(c, 1.05 if i % 2 else 0.88), kind=WOOD, bev=0.008)
    for q in (-1, 1):
        k.box(HEAD, (q * 0.20, 0.20, 0.10), (0.012, 0.42, 0.012), cord, r=(0, 0, q * 0.28), bev=0.003)


def armour(k, plate="1c2630", lace="5a86b0", gold="c9a24a", cloth="242a34"):
    """Laced samurai armour: helmet with neck guard and crest, half mask, laced plates, sleeves, shin guards."""
    g = dict(kind=GLOSS)
    k.box(HEAD, (0, 0.22, 0), (0.38, 0.40, 0.37), "15181c", bev=0.02)
    k.box(HEAD, (0, 0.115, 0.195), (0.29, 0.15, 0.05), "2a1614", rough=0.35, bev=0.016, **g)
    k.box(HEAD, (0, 0.18, 0.225), (0.06, 0.08, 0.04), "2a1614", rough=0.35, bev=0.01, **g)
    for y, w in ((0.40, 0.50), (0.46, 0.47), (0.52, 0.39), (0.565, 0.27)):
        k.box(HEAD, (0, y, -0.01), (w, 0.072, w * 1.04), plate, rough=0.3, bev=0.02, **g)
    for a in range(9):
        k.box(HEAD, (0, 0, 0), (0.014, 0.15, 0.010), gold, m=T(0, 0.475, -0.01, 0, a * 2 * pi / 9) @ T(0, 0, 0.222, -0.38), kind=METAL, rough=0.3, bev=0.003)
    k.box(HEAD, (0, 0.375, 0.255), (0.40, 0.020, 0.13), plate, r=(0.25, 0, 0), rough=0.3, bev=0.006, **g)
    for q in (-1, 1):
        for i in range(6):
            t = i / 5
            k.box(HEAD, (q * (0.045 + 0.20 * sin(t * 1.35)), 0.47 + 0.30 * t**1.25, 0.262), (0.055 - 0.036 * t, 0.085, 0.012), gold, r=(0, 0, -q * (0.95 - 0.95 * t)), kind=METAL, rough=0.28, bev=0.004)
    for i in range(5):
        w, y = 0.50 + 0.062 * i, 0.345 - 0.052 * i
        k.box(HEAD, (0, y, -0.215 - 0.024 * i), (w, 0.058, 0.028), plate, r=(0.35, 0, 0), rough=0.35, bev=0.006, **g)
        k.box(HEAD, (0, y - 0.024, -0.231 - 0.024 * i), (w, 0.010, 0.030), lace, r=(0.35, 0, 0), bev=0.003)
        for q in (-1, 1):
            k.box(HEAD, (q * w / 2, y, -0.09), (0.028, 0.058, 0.29), plate, r=(0, 0, q * 0.35), rough=0.35, bev=0.006, **g)
            k.box(HEAD, (q * (w / 2 + 0.010), y - 0.024, -0.09), (0.030, 0.010, 0.29), lace, r=(0, 0, q * 0.35), bev=0.003)

    def rows(bone, y0, n, w, d, grow=0.0):
        for i in range(n):
            ww, dd, y = w + grow * i, d + grow * i * 0.6, y0 - 0.066 * i
            k.box(bone, (0, y, 0), (ww, 0.064, dd), plate, rough=0.34, bev=0.007, **g)
            for s in (1, -1):
                for j in range(int(ww / 0.042)):
                    k.box(bone, (-ww / 2 + 0.030 + 0.042 * j, y + 0.008, s * dd / 2), (0.020, 0.040, 0.007), shade(lace, 1.15 if j % 2 else 0.85), bev=0.002)

    rows(CHEST, 0.54, 8, 0.47, 0.28)
    rows(HIP, 0.02, 4, 0.50, 0.32, grow=0.028)
    k.box(CHEST, (0, 0.03, 0), (0.50, 0.05, 0.31), "d8cfb8", bev=0.012)
    for q in (1, -1):
        a, b, _ = ARM[q]
        k.box(a, (0, -0.14, 0), (0.13, 0.33, 0.15), cloth, bev=0.03)
        k.box(b, (0, -0.12, 0), (0.115, 0.27, 0.125), cloth, bev=0.02)
        for i in range(4):
            k.box(b, (q * 0.058, -0.05 - 0.05 * i, 0), (0.012, 0.036, 0.085), gold if i == 0 else plate, kind=METAL, rough=0.35, bev=0.004)
        for i in range(6):
            k.box(a, (q * 0.105, 0.055 - 0.062 * i, 0), (0.026, 0.060, 0.33), plate, r=(0, 0, q * 0.10), rough=0.34, bev=0.007, **g)
            for j in range(7):
                k.box(a, (q * 0.121, 0.062 - 0.062 * i, -0.135 + 0.045 * j), (0.007, 0.036, 0.021), shade(lace, 1.15 if j % 2 else 0.85), r=(0, 0, q * 0.10), bev=0.002)
        t, c, f = LEG[q]
        k.box(t, (0, -0.18, 0), (0.21, 0.42, 0.21), cloth, bev=0.04)
        k.box(c, (0, -0.17, 0), (0.15, 0.36, 0.16), plate, rough=0.4, bev=0.03, **g)
        k.box(f, (0, -0.04, 0.05), (0.10, 0.08, 0.22), "1c1613", bev=0.02)
