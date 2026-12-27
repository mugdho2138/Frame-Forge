"""Breakwit banner and logo: Sable put into the 3D prison.   python3 -m stickman.sable.brand assets|banner|logo DIR"""
import sys, os, json
import numpy as np, cv2
from PIL import Image
from stickman.sable import art, banner as B


def save(p, a): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(p)


def sky(n, moon, r, seed, tint=(.93, .96, 1.0)):
    g = np.random.default_rng(seed); y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n
    f = np.zeros((n, n), np.float32)
    for o in range(7): k = 3 * 2 ** o; f += cv2.resize(g.random((k + 2, int(k * .55) + 3)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC) * .55 ** o
    f = (f - f.min()) / np.ptp(f); cloud = np.clip((f - .44) / .4, 0, 1); cloud = cloud * cloud * (3 - 2 * cloud)
    d = np.hypot(x - moon[0], y - moon[1]); glow = np.exp(-d / .16) * .75 + np.exp(-d / .5) * .30
    c = np.array((.030, .062, .135)) + (y[..., None] * np.array((.03, .055, .09)))
    st = np.zeros((n, n), np.float32)
    for _ in range(170): cv2.circle(st, (int(g.integers(n)), int(g.integers(n))), int(g.integers(1, 3)), float(g.uniform(.3, 1)), -1, cv2.LINE_AA)
    c = c + (st * (1 - cloud))[..., None] * .7
    c = c * (1 - cloud[..., None] * .5) + cloud[..., None] * (np.array((.05, .085, .15)) + glow[..., None] * np.array((.62, .78, 1.0))) + glow[..., None] * np.array((.16, .25, .42))
    m = np.clip((r - d) * n / 1.5, 0, 1)[..., None]; q = cv2.GaussianBlur(g.standard_normal((n, n)).astype(np.float32), (0, 0), n * r * .22); q /= np.abs(q).max(); q2 = cv2.GaussianBlur(g.standard_normal((n, n)).astype(np.float32), (0, 0), n * r * .05); q2 /= np.abs(q2).max()
    limb = np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1)) * .22 + .78
    pits = np.zeros((n, n), np.float32)
    for _ in range(90):
        a_, e_ = g.uniform(0, 6.28), r * n * g.uniform(0, .97) ** .6; c_ = (int(moon[0] * n + np.cos(a_) * e_), int(moon[1] * n + np.sin(a_) * e_)); w_ = r * n * g.choice((.02, .035, .06, .10), p=(.45, .3, .18, .07))
        cv2.circle(pits, c_, int(w_), -float(g.uniform(.2, .6)), -1, cv2.LINE_AA); cv2.circle(pits, (int(c_[0] + w_ * .12), int(c_[1] + w_ * .12)), int(w_ * 1.05), float(g.uniform(.2, .5)), max(1, int(w_ * .16)), cv2.LINE_AA)
    pits = cv2.GaussianBlur(pits, (0, 0), r * n * .008) * .16
    face = np.array(tint) * ((.90 + np.clip(q, -.6, .05) * .75 + q2 * .10 + pits) * limb)[..., None]; veil = (cloud * .35)[..., None]
    return c * (1 - m) + (face * (1 - veil) + c * veil) * m


def assets(d):
    os.makedirs(d, exist_ok=True)
    save(d + "/sky.png", sky(1400, (.47, .33), .085, 4)); save(d + "/sky_logo.png", sky(2000, (.5, .368), .212, 9, (.50, .68, .98)))
    base = np.zeros((B.H, B.W, 3), np.float32); B.noise_tile = B.noise(1.6, 1.0); B.chalk(base)
    a = np.clip(base.max(-1) * 2.4, 0, 1); a[575:640, 1290:1540] = 0; a[640:, :] = 0; a[490:640, 850:1290] = 0; a[:, 300:520] = 0
    save(d + "/chalk.png", np.dstack((np.full((B.H, B.W, 3), .85, np.float32), a)))
    im, seat, px = art.boss(); save(d + "/boss.png", im)
    json.dump(dict(seat_px=SEAT, k=K, sx=float(seat[0] / px), sy=float(seat[1] / px), w=im.shape[1] / px, h=im.shape[0] / px), open(d + "/boss.json", "w"))


SEAT, K, TOP = 1003, .84, 731                     # where he sits on the B, banner pixels per drawing unit, top of the letters


def put(img, im, x, y, k):
    """Composite a premultiplied, scaled picture with its (0,0) at (x, y)."""
    p = im.copy(); p[..., :3] *= p[..., 3:]; M = np.float32([[k, 0, x], [0, k, y]])
    s = max(1, int(1 / k)); p = cv2.GaussianBlur(p, (0, 0), .42 / k) if k < 1 else p
    q = cv2.warpAffine(p, M, (img.shape[1], img.shape[0]), flags=cv2.INTER_LINEAR); img[:] = img * (1 - q[..., 3:]) + q[..., :3]; return q[..., 3]


def grade(img, bloom=.32, s=22, vig=.45, c=(.5, .5), grain=.008):
    """What a lens does: glow round bright things, darker corners, a little grain."""
    H, W = img.shape[:2]; lum = np.clip(img - .62, 0, None); q = cv2.resize(lum, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    b = cv2.GaussianBlur(q, (0, 0), s / 4) + cv2.GaussianBlur(q, (0, 0), s) * .8; img = img + cv2.resize(b, (W, H)) * bloom
    t = np.clip(img, 0, 1); img = img * .45 + (t * t * (3 - 2 * t)) * .62                     # a little more contrast
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); d = np.hypot((x / W - c[0]) / .72, (y / H - c[1]) / .80); img = img * (1 - vig * np.clip(d - .35, 0, 1) ** 1.4)[..., None]
    img = img + np.random.default_rng(1).normal(0, grain, (H, W, 1)).astype(np.float32); return np.clip(img, 0, 1)


def banner(d, render="banner_3d.png", out="Breakwit banner.png"):
    img = cv2.imread(f"{d}/{render}", -1)[..., 2::-1].astype(np.float32) / 65535; img = cv2.resize(img, (B.W, B.H), interpolation=cv2.INTER_CUBIC) if img.shape[1] != B.W else img
    im = np.asarray(Image.open(d + "/boss.png"), np.float32) / 255; j = json.load(open(d + "/boss.json")); k = K * j["w"] / im.shape[1]
    img = grade(img.astype(np.float32), c=(.48, .5)); put(img, im, SEAT - j["sx"] * K, TOP + 1 - j["sy"] * K, k); img = np.clip(img, 0, 1)
    save(f"{d}/{out}", img); Image.fromarray((img[508:931, 507:2053] * 255).astype(np.uint8)).save(d + "/phone.png")


def bend(ch, n):
    """Redraw his left arm from wrist to mid upper arm as one limb with a round elbow, meeting the old drawing at both ends."""
    from stickman.sable import sable
    P, K = (np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255 for c in (sable.PAPER, sable.INK))
    pap = (ch[..., :3].min(-1) > .5) & (ch[..., 3] > .5)
    ya, xb = int(.655 * n), int(.262 * n)                                 # where new meets old: a row on the forearm, a column on the upper arm
    row = np.where(pap[ya, :int(.25 * n)])[0]; colm = np.where(pap[int(.65 * n):int(.9 * n), xb])[0] + int(.65 * n)
    A = np.array((row.mean(), ya)); B = np.array((xb, colm.mean())); E = np.array((.066 * n, .806 * n)); inkw = .0215 * n
    u, v = (E - A) / np.linalg.norm(E - A), (B - E) / np.linalg.norm(B - E)
    hA, hB = np.ptp(row) / 2 * abs(u[1]), np.ptp(colm) / 2 * abs(v[0]); r = .062 * n
    p0, p2 = E - u * r, E + v * r; t = np.linspace(0, 1, 60)[:, None]
    line = np.vstack([A - u * .07 * n + (p0 - A + u * .07 * n) * t, ((1 - t) ** 2 * p0 + 2 * (1 - t) * t * E + t * t * p2)[1:], (p2 + (B + v * .03 * n - p2) * t)[1:]])
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]; L /= L[-1]; h = np.interp(L, (0, .47, 1), (hA, (hA + hB) / 2 * 1.10, hB))
    def disc(extra):
        m = np.zeros((n, n), np.uint8)
        for q, w in zip(line, h + extra): cv2.circle(m, (int(q[0] * 16), int(q[1] * 16)), int(w * 16), 255, -1, cv2.LINE_AA, 4)
        for a, b, w in zip(line[:-1], line[1:], h + extra): cv2.line(m, tuple(int(z * 16) for z in a), tuple(int(z * 16) for z in b), 255, max(1, int(round(2 * w))), cv2.LINE_AA, 4)
        return cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.0)
    pa, ink = disc(0), disc(inkw); yy, xx = np.mgrid[0:n, 0:n]
    zone = np.clip((yy - .612 * n) / 6 + .5, 0, 1) * np.clip((xb - xx) / 6 + .5, 0, 1) * (yy < .95 * n)
    new = np.dstack((K * (1 - pa[..., None]) + P * pa[..., None], np.maximum(ink, pa))).astype(np.float32); z = zone[..., None].astype(np.float32)
    out = (ch * (1 - z) + new * z).astype(np.float32)                    # the fist hides one join; melt the other
    w = np.clip((.06 - np.abs(xx / n - xb / n)) / .03, 0, 1) * (yy > .66 * n) * (yy < .86 * n); w = w[..., None].astype(np.float32)
    return out * (1 - w) + art.calm_edges(out, n * .012) * w


def bust(n=2048):
    """Head and shoulders for the logo, his left fist forcing a bar."""
    import re
    from stickman.sable import sable
    from stickman.sable.bones import solve
    k, cx, cy = 4.35, 500, 418; m = lambda px, py: ((px - cx) / k / sable.UNITS, 1.62 - (py - cy) / k / sable.UNITS)
    HL, HR = (182, 520), (818, 520)                                       # his fists on the bars, in thousandths of the picture
    (lx, ly), (rx, ry) = m(*HL), m(*HR)
    P = art.Pose(view=0, head=(6, 2, 0), face="confident", scarf=58, lw=(lx - .006, ly - .035, .20), rw=(rx + .006, ry - .035, .20), le=(-1, -.9, 0), re=(1, -.9, 0), lh="fist", rh="fist", ld=(.2, 1, 0), rd=(-.2, 1, 0))
    v = art.smooth_svg(P); inner = v[v.index(">") + 1:-6]
    thin = lambda q: re.sub(r'stroke-width="([\d.]+)"', lambda g: f'stroke-width="{float(g[1]) * .66:.2f}"', q)
    fist = lambda c, s: f'<g transform="translate({cx + (c[0] - cx) / 1:.1f} {c[1]}) rotate({s * 9}) scale({s * k * 1.0} {k * 1.0})">' + "".join(
        f'<rect x="-15" y="{y}" width="{w}" height="12.5" rx="6" fill="{sable.PAPER}" stroke="{sable.INK}" stroke-width="3.6"/>' for y, w in ((-22, 28), (-11.5, 30), (-1, 29), (9.5, 26))) + "</g>"
    doc = lambda b: f'<svg xmlns="http://www.w3.org/2000/svg" width="{n}" height="{n}" viewBox="0 0 1000 1000">{b}</svg>'
    body = sable.raster(doc(f'<g transform="translate({cx - 3.6 * k * 0:.1f} {cy + 491 * k:.1f}) scale({k})">{thin(inner)}</g>')).copy()
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n                    # smooth the small step where shoulder meets arm
    body = bend(bend(body, n)[:, ::-1], n)[:, ::-1].copy()
    out = art.light(body, rim_k=.95)
    h = art.light(sable.raster(doc(fist(HL, 1) + fist(HR, -1))).copy(), rim_k=.6); a = h[..., 3:]
    return np.dstack((out[..., :3] * (1 - a) + h[..., :3] * a, np.maximum(out[..., 3], h[..., 3]))).astype(np.float32)


def logo(d, render="logo_3d.png"):
    n = 2048; img = cv2.imread(f"{d}/{render}", -1)[..., 2::-1].astype(np.float32) / 65535; img = cv2.resize(img, (n, n), interpolation=cv2.INTER_CUBIC)
    ch = bust(n); a = ch[..., 3]
    img *= 1 - (cv2.GaussianBlur(cv2.warpAffine(a, np.float32([[1, 0, 14], [0, 1, 26]]), (n, n)), (0, 0), 34) * .55)[..., None]
    img = grade(img.astype(np.float32), s=40, vig=.45, grain=.006); img = img * (1 - a[..., None]) + ch[..., :3] * a[..., None]; im = Image.fromarray((img * 255 + .5).astype(np.uint8)); im.resize((1024, 1024), Image.LANCZOS).save(d + "/Breakwit logo.png")
    from PIL import ImageDraw
    sh = Image.new("RGB", (1180, 640), (255, 255, 255)); x = 20
    for r in (600, 300, 98, 48, 32):
        m = Image.new("L", (r * 4, r * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, r * 4 - 1, r * 4 - 1), fill=255); sh.paste(im.resize((r, r), Image.LANCZOS), (x, 20), m.resize((r, r), Image.LANCZOS)); x += r + 16
    sh.save(d + "/logo_check.png")


if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
