"""The three thumbnails: diner, people, solid things, one light.   thumb.py ASSETS_DIR OUT_DIR [A B C]"""
import json
import os
import sys

import cv2
import numpy as np

import thumb_people as T

AS, OUT = sys.argv[1:3]
W, H = 1080, 1920
yy, xx = np.mgrid[:H, :W].astype("f4")
src = open(os.environ["SABLE"] + "/stickman/sable/brand.py", encoding="utf8").read().replace("from stickman.sable import art, banner as B", "")
B = {}
exec(src.split("def banner")[0], B)
blur = lambda m, s: cv2.GaussianBlur(m, (0, 0), s)
RED, BLUE = np.array((1., .16, .13)), np.array((.30, .52, 1.))


def pre(a):
    a = a.astype("f4").copy()
    a[..., :3] *= a[..., 3:]
    return a


def person(n, head, k=1.0, rot=0.0, flip=False):
    """A person with the middle of the head at this point -> premultiplied picture, joints, pixels per unit."""
    a = cv2.imread(f"{AS}/{n}.png", -1)[..., [2, 1, 0, 3]].astype("f4") / 255
    j = json.load(open(f"{AS}/{n}.json"))
    c = j["J"]["head"]
    if not n.startswith("hit"):                                                                    # no light between the head and the scarf
        Y, X = np.mgrid[:a.shape[0], :a.shape[1]].astype("f4")
        d = np.hypot(X - c[0], Y - c[1]) / j["px"]
        m = (d > 41.5) & (d < 46) & (Y > c[1]) & (np.abs(X - c[0]) < .66 * d * j["px"]) & ~((a[..., 0] - a[..., 1] > .2) & (a[..., 3] > .5))
        m = blur(m.astype("f4"), 1.2)[..., None]
        a = a * (1 - m) + np.array((.045, .045, .06, 1), "f4") * m
    M = cv2.getRotationMatrix2D(c, rot, k)
    if flip:
        M = M @ np.array([[-1, 0, 2 * c[0]], [0, 1, 0], [0, 0, 1.]])
    M[:, 2] += np.array(head) - c
    if k < .8:
        a = blur(a, .4 / k)
    return cv2.warpAffine(pre(a), M, (W, H), flags=cv2.INTER_LINEAR), {q: M @ (*v, 1) for q, v in j["J"].items()}, j["px"] * k


def solid(n):
    a = cv2.imread(f"{AS}/p_{n}.png", -1)[..., [2, 1, 0, 3]].astype("f4") / 65535
    return pre(cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 1))


def put(U, a, k=1.0):
    return U * (1 - a[..., 3:]) + a[..., :3] * k


def shadow(U, a, d=(8, 26), s=18, k=.6):
    m = blur(cv2.warpAffine(a[..., 3], np.float32([[1, 0, d[0]], [0, 1, d[1]]]), (W, H)), s)[..., None]
    return U * (1 - k * m)


def halo(U, a, col, s=34, k=.5):
    return 1 - (1 - U.clip(0, 1)) * (1 - blur(a[..., 3], s)[..., None] * col * k)


def room(n, s, dark, cx=.5, cy=.45, zoom=1.0, tint=(1, 1, 1), at=(540, 960)):
    p = cv2.imread(f"{AS}/plate_{n}.png")[..., ::-1].astype("f4") / 255
    p = cv2.warpAffine(p, cv2.getRotationMatrix2D(at, 0, zoom), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    p = blur(p, s) * np.array(tint)
    d = np.hypot((xx / W - cx) / .75, (yy / H - cy) / .7)[..., None]
    return p * dark * (1.15 - .75 * np.clip(d, 0, 1))


def table(U, top, edge=None):
    """The table in front of everybody: its top from here down, a steel edge above it."""
    p = cv2.imread(f"{AS}/plate_a.png")[1300:1860, 330:750, ::-1].astype("f4") / 255
    p = p.mean(2, keepdims=True) * np.array((.93, .97, 1.08))                                       # cool, never brown
    h = H - top
    t = cv2.resize(p, (W, h), interpolation=cv2.INTER_CUBIC)
    t = t * (.10 + .56 * np.linspace(1, 0, h) ** 1.3)[:, None, None]
    x = np.linspace(0, 1, W)[None, :, None]
    t = t * (.62 + .1 * x) + t * (np.clip(1 - np.abs(x - .5) * 2.6, 0, 1) ** 1.2 * RED * .85 + np.clip(np.abs(x - .5) * 2.6 - .35, 0, 1) ** 1.2 * BLUE * .7)
    U = U.copy()
    U[top:] = t
    for i, v in ((-16, .10), (-13, .55), (-10, .85), (-6, .45), (-1, .20), (4, .07)):
        U[top + i:top + i + 6] = v * (.75 + .25 * np.sin(x[0] * 9 + 1)) * (np.array((1, .8, .8)) * (1 - x[0]) + np.array((.75, .9, 1.15)) * x[0])
    return U


def A():
    top = 1254
    U = room("a", 7, .85, zoom=1.55, tint=(1.0, .82, .95), at=(0, 200))
    U = table(U, top)
    h, Jh, ph = person("hitd", (288, 815), .82)
    s, Js, ps = person("sabd", (818, 805), .86)
    for a, J, p, c in ((h, Jh, ph, RED), (s, Js, ps, BLUE)):
        a = a * np.clip(top - 16 - yy, 0, 1)[..., None]                                    # the table hides the rest
        U = halo(U, a, c, 40, .5)
        U = put(shadow(U, a), a, 1.02)
    g = solid("A2")
    U = put(shadow(U, g, (6, 20), 12, .75), g, 1.25)
    n = solid("A")
    U = put(halo(shadow(U, n, (0, 22), 20, .8), n, RED, 44, .55), n)
    return B["grade"](U.astype("f4"), bloom=.20, s=20, vig=.34, c=(.5, .5), grain=.005)


def Bb():
    U = room("b", 13, .60, zoom=1.15, tint=(.85, .72, 1.0))
    U = 1 - (1 - U.clip(0, 1)) * (1 - np.clip(1 - np.hypot(xx - 1000, yy - 380) / 1000, 0, 1)[..., None] ** 1.5 * RED * .55)
    f, J, px = person("face", (372, 905), .92)
    U = put(halo(U, f, BLUE, 50, .55), f, .93)
    g = solid("B")
    U = put(halo(shadow(U, g, (-20, 34), 26, .8), g, RED, 26, .35), g, 1.0)
    return B["grade"](U.astype("f4"), bloom=.20, s=20, vig=.34, c=(.5, .48), grain=.005)


def grip(side):
    """His hand on the edge of the card: what is behind the card and the thumb before it."""
    C = T.C
    sl = [(-70, 190), (-42, 92), (-20, 34)]
    ln, co = C.solid(C.limb(sl, [(0, 40), (.5, 34), (1, 30)], True, .1), C.COAT)
    g = C.solid(C.limb([(-24, 44), (-12, 6), (6, -14)], [(0, 24), (.5, 27), (1, 20)], True, .3), C.GLOVE)
    cuff = C.part("M-66 52L-10 78L-20 100L-78 74Z", C.COAT2, 4)
    th = C.part(C.limb([(-20, 14), (6, -4), (34, -14)], [(0, 13), (.5, 12.5), (1, 10.5)], True, 1.0), C.GLOVE, 4.4)
    box = (-120, -60, 200, 280)
    return [T.lit(T.raster(q, box, 5), side=1) for q in (g[0] + ln + g[1] + co + cuff, th)]


def place(a, at, k, flip):
    o = np.array((120., 60.)) * 5
    M = np.array([[-k if flip else k, 0, 0], [0, k, 0.]])
    M[:, 2] = np.array(at) - M[:, :2] @ o
    return cv2.warpAffine(pre(a), M, (W, H), flags=cv2.INTER_LINEAR)


def Cc():
    U = room("c", 9, .72, zoom=1.4, tint=(1, .85, .95), at=(900, 1400))
    s, J, px = person("sit", (540, 440), .84)
    U = put(halo(U, s, BLUE, 44, .5), s, .96)
    U = table(U, 1380)
    c = solid("C")
    bk, th = grip(0)
    for x, f in ((196, 0), (884, 1)):
        U = put(U, place(bk, (x, 1185), .70, f))
    U = put(shadow(U, c, (0, 30), 26, .7), c, .92)
    for x, f in ((196, 0), (884, 1)):
        t = place(th, (x, 1185), .70, f)
        U = put(shadow(U, t, (4, 12), 9, .6), t)
    return B["grade"](U.astype("f4"), bloom=.16, s=20, vig=.30, c=(.5, .5), grain=.005)


os.makedirs(OUT, exist_ok=True)
for i, (k, f) in enumerate(dict(A=A, B=Bb, C=Cc).items()):
    if k in (sys.argv[3:] or "ABC"):
        cv2.imwrite(f"{OUT}/thumbnail-{i + 1}.jpg", (f().clip(0, 1) * 255 + .5).astype("u1")[..., ::-1], [1, 94])
