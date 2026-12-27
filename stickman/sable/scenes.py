"""Three places for long videos with Sable:  python -m stickman.sable.scenes [halt camp cabin] [--small]"""
import sys, time
from math import pi, sin, cos
from pathlib import Path
import numpy as np, cv2
from stickman.cinema.world import look, persp, Film, Place, Lamp, Sheet, inst, GROUND, PLAIN, PLANT, BARK, WOOD, CLAY, TIN, GLOW, WATER, STRAW
from stickman.cinema import nature as N
from stickman.cinema.nature import Soup, hexc, Hills, terrain
from stickman.sable import sable
from stickman.sable.bones import Pose

OUT = Path(__file__).resolve().parent / "images"


def person(pose, at, glow=1.0, **light):
    return Sheet(sable.draw(pose, **light), at, sable.HIGH, sable.FOOT, glow)


def sky(horizon, zenith, sun=None, sun_col=(1, .7, .4), clouds=0.0, cloud_col=(1.1, .9, .72), ground=(.3, .26, .2), stars=0, disc=0.0, seed=4):
    h, w = 512, 1024
    th = (np.arange(h) + .5) / h * pi; ph = ((np.arange(w) + .5) / w - .5) * 2 * pi
    y = np.cos(th)[:, None] * np.ones(w); x = np.sin(th)[:, None] * np.sin(ph); z = -np.sin(th)[:, None] * np.cos(ph)
    u = np.clip(y, 0, 1)[..., None]
    c = np.array(horizon) * (1 - u) ** 4 + np.array(zenith) * (1 - (1 - u) ** 4)
    r = np.random.default_rng(seed)
    if clouds:
        n = sum(cv2.resize(r.random((k // 2 * 1 + 2, k)).astype("f4"), (w, h), interpolation=cv2.INTER_CUBIC) / i for i, k in enumerate((10, 22, 48, 100, 220), 1))
        n = (n - n.mean()) / n.std()
        a = np.abs(np.linspace(-1, 1, w)) ** 6; n = n * (1 - a) + np.roll(n, w // 2, 1) * a      # no seam behind the camera
        k = np.clip((n - .2) * .7, 0, 1)[..., None] * np.clip(y * 7, 0, 1)[..., None] * np.clip(1.2 - y * 1.6, 0, 1)[..., None] * clouds
        c = c * (1 - k) + np.array(cloud_col) * k
    if sun is not None:
        s = np.array(sun) / np.linalg.norm(sun); d = x * s[0] + y * s[1] + z * s[2]
        c = c + np.array(sun_col) * (np.exp((d - 1) * 8) * .55 + disc * np.clip((d - .9996) * 9000, 0, 1) + np.exp((d - 1) * 300) * .35)[..., None]
    c = np.where(y[..., None] < 0, np.array(ground), c).astype("f4")
    if stars:
        i = r.integers(0, h // 2, stars); j = r.integers(0, w, stars); c[i, j] += (r.random(stars) ** 4 * 1.6)[:, None].astype("f4")
    return c


def scatter(n, seed, box, keep, scale=(.8, 1.25), tint=.2, height=None, lean=.1):
    r = np.random.default_rng(seed); x = r.uniform(box[0], box[1], n); z = r.uniform(box[2], box[3], n); k = keep(x, z, r); x, z = x[k], z[k]; n = len(x)
    t = np.clip(1 + r.normal(0, tint * .5, (n, 1)) + r.normal(0, tint * .2, (n, 3)), .45, 1.6)
    y = np.zeros(n) if height is None else height(x, z)
    return np.concatenate([np.stack([x, y, z], 1), np.stack([r.uniform(0, 6.3, n), r.uniform(*scale, n)], 1), t, r.normal(0, lean, (n, 2))], 1)


def sow(rows, makers):
    return [m.done(rows[i::len(makers)]) for i, m in enumerate(makers) if len(rows[i::len(makers)])]


def pine(seed=1, high=9.0, spread=2.1):
    """A fir: straight trunk and whorls of drooping needle branches."""
    r = np.random.default_rng(seed); s = Soup()
    s.tube([(0, -.2, 0), (.03, high * .5, 0), (0, high, 0)], [high * .022, high * .013, .01], hexc("4a382a"), BARK, 12, 1, 0, (2, 1))
    R, T, B, W = [], [], [], []
    for u in np.linspace(.13, .985, 34):
        for a in r.uniform(0, 2 * pi) + np.arange(6) * 1.047 + r.normal(0, .25, 6):
            L = spread * (1 - u) ** .8 * r.uniform(.7, 1.15) + .12; d = np.array([cos(a), 0, sin(a)]); side = np.array([-sin(a), 0, cos(a)])
            p0 = np.array([0, u * high + r.normal(0, .08), 0]); p2 = p0 + d * L - [0, L * .42, 0]; p1 = p0 + d * L * .55 - [0, L * .05, 0]
            s.tube([p0, p1, p2], [.022 * (1 - u) + .006, .012, .004], hexc("3a2c20"), BARK, 5)
            n = int(34 * L) + 8
            for t in r.uniform(.12, 1.02, n):
                q = (1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t * t * p2; sg = r.choice((-1, 1)); le = r.uniform(.10, .26) * (1.15 - .5 * t)
                tip = q + (side * sg * .8 + d * .6) * le + [0, r.uniform(-.11, .02), 0]
                R.append(q); T.append(tip); B.append((q + tip) / 2 + [0, .02, 0]); W.append(r.uniform(.022, .045))
    col = np.array([hexc(x) for x in r.choice(["233b22", "2c4a2a", "1d3120", "34532b"], len(R))])
    s.blades(R, T, B, W, col * .8, col * 1.25, PLANT, 2, .55, .35)
    return s


def planks(s, x0, x1, z0, z1, y, wide, colours, seed, thick=.05, along="x"):
    r = np.random.default_rng(seed)
    a0, a1, b0, b1 = (x0, x1, z0, z1) if along == "x" else (z0, z1, x0, x1)
    for b in np.arange(b0, b1 - 1e-6, wide):
        a = a0 - r.uniform(0, 1.5)
        while a < a1:
            L = r.uniform(1.4, 2.8); lo, hi = max(a, a0), min(a + L, a1); a += L + .012
            if hi - lo < .05: continue
            c = hexc(r.choice(colours)) * r.uniform(.82, 1.15); mid, w = (lo + hi) / 2, min(wide, b1 - b) - .012
            pos, size = ((mid, y, b + w / 2), (hi - lo, thick, w)) if along == "x" else ((b + w / 2, y, mid), (w, thick, hi - lo))
            s.box(pos, size, c, WOOD)


def lantern(s, at, on=True):
    at = np.array(at, float); tin = hexc("3c3a36")
    s.tube([at, at + [0, .035, 0]], .095, tin, TIN, 16, cap=True)
    s.tube([at + [0, .035, 0], at + [0, .11, 0], at + [0, .19, 0], at + [0, .24, 0]], [.055, .085, .075, .045], (3.4, 2.0, .75) if on else (.2, .2, .18), GLOW, 16, tr=1.0)
    for k in range(4):
        a = k * pi / 2 + .4; s.tube([at + [.09 * cos(a), .03, .09 * sin(a)], at + [.085 * cos(a), .25, .085 * sin(a)]], .007, tin, TIN, 6)
    s.tube([at + [0, .24, 0], at + [0, .29, 0], at + [0, .315, 0]], [.10, .055, .015], tin, TIN, 16, cap=True)
    s.tube([at + [-.09, .25, 0], at + [-.07, .37, 0], at + [0, .41, 0], at + [.07, .37, 0], at + [.09, .25, 0]], .006, tin, TIN, 6)


# ── 1. the last halt: a country platform in the evening ─────────────────────────────────────────────
def halt(q=1.0):
    eye = (1.10, 1.90, 4.85); H = Hills(5); sun = (-.72, .26, -.38)
    ground = lambda x, z: (H(x, z, .02) - .5) * .06 * np.clip(np.abs(x + 2.6) - 2.2, 0, 1) - .42 + .5 * np.clip((-x - 6.5) / 14, 0, 1) * (H(x, z, .008, 1))
    mask = lambda x, z, y: (np.clip((np.abs(x + 2.3) - 2.1) * .7, 0, 1) * (.6 + .4 * H(x, z, .05, 1)), 0 * x, np.clip(1.6 - np.abs(x + 2.3) * .6, 0, 1))
    ms = [terrain(ground, mask, (-1, -3), 5, 120, int(850 * q))]; s = Soup(); r = np.random.default_rng(1)
    # the track: ballast stones, sleepers, two rails running away
    n = int(9000 * q); px = r.uniform(-3.9, -1.0, n); pz = r.uniform(-34, 5, n) if True else 0
    stone = Soup()
    for i in range(3):
        c = hexc(("5c5248", "4a433c", "6e6358")[i]); stone.box((0, 0, 0), (.085, .05, .065), c, PLAIN, yaw=i)
        ms.append(stone.done(np.stack([px[i::3], -.395 + r.uniform(-.012, .012, len(px[i::3])), pz[i::3], r.uniform(0, 6.3, len(px[i::3])), r.uniform(.6, 1.4, len(px[i::3])), *np.ones((3, len(px[i::3]))), r.normal(0, .3, len(px[i::3])), r.normal(0, .3, len(px[i::3]))], 1))); stone = Soup()
    for z in np.arange(5.5, -90, -.62):
        s.box((-2.45, -.34, z), (2.5, .11, .24), hexc(r.choice(["4a3626", "57402c", "3f2f22"])), WOOD, yaw=r.normal(0, .012))
    for x in (-3.17, -1.73):
        s.box((x, -.20, -44), (.07, .13, 101), hexc("6e625a"), TIN); s.box((x, -.128, -44), (.085, .022, 101), hexc("c4b8a8"), TIN)
    # the platform: stone face, plank deck, worn edge
    s.box((3.0, -.24, -4.0), (7.0, .40, 24), hexc("74695c"), CLAY)
    for z in np.arange(8, -16, -.55): s.box((-.51, -.23, z), (.03, .36, .53), hexc(r.choice(["8c8071", "776b5e"])), CLAY)
    planks(s, -.55, 6.5, -16, 8, -.025, .24, ["8a6440", "7a5636", "96704a", "6d4c30"], 2)
    s.box((-.47, .004, -4), (.13, .022, 24), hexc("d6b65a"), PLAIN)
    # the shelter: timber posts, a tin roof, a plank back wall
    wood = hexc("5a3c28")
    for x, z in ((1.55, -1.7), (1.55, -5.2), (4.3, -1.7), (4.3, -5.2)):
        s.box((x, 1.35, z), (.13, 2.7, .13), wood, WOOD); s.box((x, .06, z), (.21, .12, .21), hexc("6e6458"), CLAY)
        s.tube([(x, 2.25, z), (x - .38, 2.66, z)], .035, wood, WOOD, 8)
    for z in (-1.7, -5.2): s.box((2.85, 2.72, z), (3.3, .14, .10), wood, WOOD)
    for x in (1.55, 4.3): s.box((x, 2.74, -3.45), (.10, .14, 3.9), wood, WOOD)
    gx, gz = np.meshgrid(np.linspace(1.0, 4.9, 130), np.linspace(-5.7, -1.2, 40))
    gy = 3.18 - .34 * np.abs(gx - 2.95) / 1.95 + .018 * np.sin(gz * 38)
    s.grid(np.stack([gx, gy, gz], -1), np.stack([gx, gz], -1), hexc("9a4f36"), TIN, 1.0, 0, flip=True)
    s.grid(np.stack([gx, gy - .012, gz], -1), np.stack([gx, gz], -1), hexc("4a3428"), TIN, .5, 0)
    for k in range(17): s.box((1.72 + k * .157, 1.25, -5.26), (.145, 2.5, .035), hexc(r.choice(["7d5a3c", "6c4c32", "8a6644"])), WOOD)
    # a window in the wall, a clock, a bench with a suitcase
    s.box((2.95, 1.65, -5.225), (.86, .9, .02), (.07, .055, .04), TIN)
    for dx in (-.44, 0, .44): s.box((2.95 + dx, 1.65, -5.20), (.055, .96, .04), hexc("d8cdb4"), WOOD)
    for dy in (-.46, 0, .46): s.box((2.95, 1.65 + dy, -5.195), (.94, .055, .04), hexc("d8cdb4"), WOOD)
    a = np.linspace(0, 2 * pi, 37)[:-1]; cx, cy, cz = 1.55, 2.3, -1.60
    rim = [(cx + .19 * cos(t), cy + .19 * sin(t), cz) for t in np.linspace(0, 2 * pi, 40)]
    s.add(np.concatenate([[(cx, cy, cz)], np.stack([cx + .185 * np.cos(a), cy + .185 * np.sin(a), 0 * a + cz], 1)]), (0, 0, 1), (0, 0), hexc("efe6cf"), PLAIN, 1, 0, [(0, 1 + i, 1 + (i + 1) % 36) for i in range(36)])
    s.tube(rim, .022, hexc("2f2a24"), TIN, 8); s.tube([(cx, cy, cz + .01), (cx, cy + .13, cz + .01)], .008, (.01, .01, .01), PLAIN, 6); s.tube([(cx, cy, cz + .01), (cx + .085, cy - .04, cz + .01)], .010, (.01, .01, .01), PLAIN, 6)
    bx, bz = 2.55, -2.75
    for k in range(4): s.box((bx, .46, bz - .18 + k * .12), (1.55, .04, .10), hexc("8c5f3a"), WOOD)
    for k in range(3): s.box((bx, .64 + k * .14, bz - .27 - k * .025), (1.55, .10, .035), hexc("835836"), WOOD)
    for dx in (-.7, .7):
        s.box((bx + dx, .23, bz + .16), (.055, .46, .055), (.02, .02, .02), TIN); s.box((bx + dx, .46, bz - .24), (.055, .92, .055), (.02, .02, .02), TIN)
    s.box((bx - .42, .66, bz), (.56, .36, .22), hexc("7a3b28"), PLAIN); s.box((bx - .42, .66, bz + .114), (.56, .05, .01), hexc("caa45a"), TIN)
    s.tube([(bx - .52, .84, bz), (bx - .50, .91, bz), (bx - .34, .91, bz), (bx - .32, .84, bz)], .016, hexc("3a241a"), PLAIN, 8)
    # lamp posts along the edge and telegraph poles beyond the track
    for z in (-4.4, -13.0):
        s.tube([(.05, 0, z), (.05, 2.9, z), (-.05, 3.1, z), (-.3, 3.14, z)], [.055, .04, .035, .03], hexc("26302c"), TIN, 12)
        s.tube([(-.3, 3.13, z), (-.3, 3.04, z)], [.05, .14], hexc("26302c"), TIN, 16); s.tube([(-.3, 3.04, z), (-.3, 2.93, z)], [.085, .05], (3.2, 2.0, .8), GLOW, 14, tr=1.0, cap=True)
    for z in np.arange(-3.5, -90, -11):
        s.tube([(-5.6, -.4, z), (-5.6, 4.9, z)], [.09, .065], hexc("4a3a2c"), BARK, 10); s.box((-5.6, 4.6, z), (.85, .07, .07), hexc("4a3a2c"), WOOD)
        for dx in (-.36, .36): s.tube([(-5.6 + dx, 4.66, z), (-5.6 + dx, 4.42, z - 5.5), (-5.6 + dx, 4.66, z - 11)], .006, (.02, .02, .02), PLAIN, 4)
    ms.append(s.done())
    far_side = lambda x, z, r: ((x < -4.3 - .5 * r.random(len(x))) | ((x > -1.0) & (x < -.7)))
    G = scatter(int(30000 * q), 3, (-13, -.7, -28, 5), far_side, (.7, 1.7), height=ground)
    ms += sow(G, [N.tuft(i, high=(.08, .34), green=("6d7a2e", "8a8c3a", "a59248", "59682a", "b8a055")) for i in range(5)])
    ms += sow(scatter(int(900 * q), 9, (-13, -4.4, -26, 4), far_side, (.5, 1.1), height=ground), [N.tuft(40 + i, 26, high=(.25, .70), spread=.16, green=("8a8a3c", "b39a4c", "6e7430")) for i in range(3)])
    trees = [N.trunk_tree(3, 8.5, 15000, 4.2, (.09, .17), stem=.20), N.trunk_tree(9, 6.0, 12000, 3.6, (.09, .17), stem=.12), N.trunk_tree(21, 10.0, 15000, 4.4, (.09, .17), stem=.24)]
    put = lambda x, z, a, k: [x, -.45, z, a, k, 1, 1, 1, 0, 0]
    ms += [trees[0].done([put(-11.5, -12, .4, 1.0), put(8.6, -13, 2.0, 1.0)]), trees[1].done([put(-9.0, -24, 1.4, 1.1), put(6.8, -22, .2, 1.2)])]
    n = 80; aa = r.uniform(-1.3, 1.3, n); d = r.uniform(42, 75, n); F = np.stack([d * np.sin(aa) - 2, 0 * aa - .5, -d * np.cos(aa), r.uniform(0, 6.3, n), r.uniform(.6, 1.15, n), *np.full((3, n), .8), 0 * aa, 0 * aa], 1)
    F = F[np.abs(F[:, 0] + 2.4) > 4.5]; ms += sow(F, trees)
    me = person(Pose(head=(-26, 5, 0), scarf=8), (.42, 0.0, .7), glow=1.0, key=(1.05, .90, .72), shade=(.56, .48, .62), side=-1, rim=(1.0, .66, .32), rim_k=1.3)
    lamps = [Lamp("sun", sun, (-1, 0, -4), (3.5, 2.3, 1.2), size=22, haze=.16, blur=1.4)]
    grade = dict(shadow=(.0, .002, .014), light=(.022, .006, -.022), sat=1.08, contrast=1.09, bloom=.42, edge=.30, grain=.003)
    return Place(ms, lamps, [me], eye, (-.25, 1.12, -2.0), 40, sky((1.15, .74, .42), (.22, .40, .72), sun, (1.2, .72, .34), .85, (1.2, .82, .58), disc=6), .95, 0, .80, .012, 3.5, -.4, (.98, .70, .46), .45, None, .08, 5.2, .55, .92, grade)


# ── 2. a camp in the fir forest at night ────────────────────────────────────────────────────────────
def flame(seed=3, px=600):
    """Tongues of fire on a card: orange edges, a yellow heart, ragged tips."""
    r = np.random.default_rng(seed); w, h = px * 3 // 4, px
    y, x = np.mgrid[0:h, 0:w].astype("f4"); x = (x - w / 2) / (w / 2); v = 1 - y / h
    wave = cv2.resize(r.random((14, 9)).astype("f4"), (w, h), interpolation=cv2.INTER_CUBIC) - .5
    def tongues(shapes):
        a = np.zeros((h, w), "f4")
        for cx, top, wd, ph, bend in shapes:
            t = np.clip(v / top, 0, 1); cen = cx * (1 - t * .7) + bend * np.sin(t * 5.5 + ph) * t + wave * .22 * t
            half = wd * np.clip(np.sin((t * .78 + .22) * pi), 0, 1) * np.clip(1 - t, 0, 1) ** .55
            a = np.maximum(a, np.clip((half - np.abs(x - cen)) / .045, 0, 1) * (t < .999))
        return cv2.GaussianBlur(a, (0, 0), px / 210)
    outer = tongues(((.02, .98, .50, .3, .17), (-.40, .60, .30, 2.2, .12), (.42, .68, .28, 4.1, -.13), (-.18, .80, .26, 1.3, -.16), (.24, .52, .32, 3.0, .10)))
    inner = tongues(((.0, .62, .32, .8, .12), (-.20, .40, .18, 2.6, .08), (.22, .45, .18, 4.6, -.09)))
    heart = tongues(((.02, .30, .22, 1.0, .05),))
    col = np.zeros((h, w, 3), "f4") + (1.0, .34, .02)
    col += inner[..., None] * (np.array((1.0, .58, .06), "f4") - col)
    col += heart[..., None] * (np.array((1.0, .90, .52), "f4") - col)
    a = outer * np.clip(1.15 - v * .55, 0, 1) * .97
    return (np.clip(np.dstack([col * a[..., None], a]), 0, 1) * 255).astype("u1")


def camp(q=1.0):
    eye = (-.55, 1.45, 5.0); H = Hills(11); fire = np.array((-.55, 0, .25))
    ground = lambda x, z: (H(x, z, .015) - .5) * .12 * np.clip(np.hypot(x, z) - 2.5, 0, 1) + (H(x, z, .12, 1) - .5) * .03 + .9 * np.clip((-z - 16) / 30, 0, 1)
    mask = lambda x, z, y: (np.clip((np.hypot(x + .2, z) - 2.2) * .5, 0, .8), 0 * x + .12, np.clip(1.5 - np.hypot(x + .5, z - .3) * .6, 0, 1) * .5)
    ms = [terrain(ground, mask, (0, 0), 5, 110, int(850 * q))]; s = Soup(); r = np.random.default_rng(4)
    # the fire: a ring of stones, crossed wood, embers
    for k in range(13):
        a = k * 2 * pi / 13; c = fire + [.40 * cos(a), .05, .40 * sin(a)]
        t = np.linspace(-1, 1, 7); s.tube(c + np.stack([t * .10 * -sin(a), 0 * t, t * .10 * cos(a)], 1), .075 * np.sqrt(1 - .85 * t * t) * r.uniform(.8, 1.15), hexc(r.choice(["6e6a66", "57534f", "7d776e"])), PLAIN, 9, cap=True, rough=.09, seed=k)
    for k in range(7):
        a = k * 2 * pi / 7 + .3; b = fire + [.33 * cos(a), .05, .33 * sin(a)]; t = fire + [-.05 * cos(a), .36, -.05 * sin(a)]
        s.tube([b, (b + t) / 2, t], [.045, .038, .026], hexc("3a281c"), BARK, 9, cap=True)
    for k in range(60):
        a, d = r.uniform(0, 2 * pi), .28 * r.random() ** .5; c = fire + [d * cos(a), r.uniform(.015, .05), d * sin(a)]
        s.box(c, (.05, .03, .04), (3.0 * r.uniform(.4, 1.2), .55, .06), GLOW, yaw=a, tr=1.0)
    # the pot on a tripod
    top = fire + [0, 1.12, 0]
    for a in (.25, 2.35, 4.45): s.tube([fire + [.62 * cos(a), 0, .62 * sin(a)], top + [-.03 * cos(a), .08, -.03 * sin(a)]], .016, hexc("55432f"), BARK, 8)
    s.tube([top, fire + [0, .80, 0]], .004, (.02, .02, .02), PLAIN, 5)
    s.tube([fire + [0, y, 0] for y in (.55, .58, .68, .77, .79)], [.07, .14, .165, .13, .14], hexc("232220"), TIN, 24, cap=True)
    s.tube([fire + [-.13, .78, 0], fire + [0, .86, 0], fire + [.13, .78, 0]], .006, (.02, .02, .02), TIN, 6)
    # the tent: canvas over a ridge, open at the front
    tc = np.array((2.05, 0, -1.5)); yaw = -.42; R = np.array([[cos(yaw), 0, sin(yaw)], [0, 1, 0], [-sin(yaw), 0, cos(yaw)]]); P = lambda x, y, z: tc + R @ (x, y, z)
    u, v = np.meshgrid(np.linspace(0, 1, 30), np.linspace(0, 1, 40))
    for sg in (-1, 1):
        z = 1.05 - 2.2 * v; x = sg * 1.12 * u; y = 1.55 * (1 - u) - .07 * np.sin(pi * u) * (1 + .3 * np.sin(v * 9)) - .06 * np.sin(pi * v) * (1 - u) + .02
        G = np.stack([x, y, z], -1) @ R.T + tc; s.grid(G, np.stack([x, z], -1), hexc("6e6038") * (.9 + .12 * np.sin(z * 4.2 + sg) + .06 * np.sin(u * 23 + z * 7))[..., None], PLAIN, 1.0, .5, flip=sg > 0)
        for j in (0, 13, 26, 39): s.tube(G[j] + [0, .008, 0], .007, hexc("4a3f24"), PLAIN, 5)
        s.tube(G[:, -1] + [0, .008, 0], .009, hexc("4a3f24"), PLAIN, 5)
    for sg in (-1, 1):
        a, b, c = P(sg * 1.12, .02, 1.05), P(0, 1.55, 1.05), P(sg * .60, .02, 1.12)
        s.add([a, b, c], R @ (0, 0, 1), (0, 0), hexc("8a7848"), PLAIN, 1, .5, [(0, 1, 2)])
    s.add([P(-1.0, .02, -.9), P(0, 1.45, -.9), P(1.0, .02, -.9)], R @ (0, 0, 1), (0, 0), hexc("2a2418"), PLAIN, .4, 0, [(0, 1, 2)])
    s.tube([P(0, 0, 1.08), P(0, 1.62, 1.08)], .024, hexc("5a432c"), WOOD, 8); s.tube([P(0, 1.56, 1.08), P(0, 1.55, -1.15)], .018, hexc("5a432c"), WOOD, 8)
    for sg in (-1, 1): s.tube([P(0, 1.58, 1.08), P(sg * .55, .02, 1.85)], .006, hexc("b8a77f"), PLAIN, 4)
    s.box(P(.05, .07, .55), (.62, .12, .9), hexc("7a3226"), PLAIN, yaw=yaw)
    # a log to sit on, cut wood, a pack, a lantern
    def log(a, b, rad, seed):
        a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a)
        s.tube([a, (a + b) / 2, b], rad, hexc("4e3a28"), BARK, 18, 1, 0, (2, 1.5), rough=.05, seed=seed)
        for e, sg in ((a, -1), (b, 1)):
            for k, c in enumerate(("b89468", "96734c", "b08c60", "6e5034")):
                s.tube([e + d * sg * (.002 + k * .002), e + d * sg * (.004 + k * .002)], rad * (.93 - k * .24), hexc(c), WOOD, 18, cap=True)
    log((-2.55, .17, -.15), (-1.45, .17, -.95), .17, 2)
    for k, (dx, dy) in enumerate(((0, 0), (.2, 0), (.4, 0), (.1, .16), (.3, .16), (.2, .32))):
        log((.55 + dx + 3.0, .09 + dy, .2), (.55 + dx + 2.85, .09 + dy, -.45), .09, 20 + k)
    lantern(s, (.80, .02, .85))
    ms.append(s.done())
    clear = lambda x, z, r: (np.hypot(x, z - .3) > 1.5 + r.random(len(x))) & ~((x > .7) & (x < 3.4) & (z > -3) & (z < .2)) & (np.hypot(x - eye[0], z - eye[2]) > 1.0)
    ms += sow(scatter(int(9000 * q), 3, (-9, 9, -14, 4.6), clear, (.5, 1.3), height=ground), [N.tuft(i, high=(.05, .22), green=("2f4a26", "3d5a2c", "566a30", "26381f")) for i in range(5)])
    ms += sow(scatter(int(700 * q), 8, (-3.5, 3.5, -3, 4), lambda x, z, r: np.hypot(x + .5, z - .3) > .6, (.5, 1.0), height=lambda x, z: ground(x, z) + .004, lean=0), [N.litter(i, 30) for i in range(3)])
    P3 = [pine(1, 9.0, 2.1), pine(2, 7.0, 1.7), pine(3, 11.0, 2.4)]
    near = np.array([[-4.9, -4.2, 1, 1.0], [-3.2, -7.8, 2, 1.05], [4.9, -5.2, 0, 1.05], [-7.6, -8.5, 0, 1.15], [1.0, -11.5, 1, 1.2], [7.8, -9.5, 2, 1.0], [-5.8, -1.6, 2, .85], [6.3, -1.8, 1, .9], [3.0, -9.0, 0, .9], [-1.2, -13, 2, 1.0]])
    a = r.uniform(-1.25, 1.25, 170); d = r.uniform(15, 48, 170); far = np.stack([d * np.sin(a), -d * np.cos(a), r.integers(0, 3, 170), r.uniform(.7, 1.25, 170)], 1)
    T = np.concatenate([near, far])
    for i, tree in enumerate(P3):
        t = T[T[:, 2] == i]; n = len(t); ms.append(tree.done(np.stack([t[:, 0], ground(t[:, 0], t[:, 1]) - .1, t[:, 1], r.uniform(0, 6.3, n), t[:, 3], *np.ones((3, n)), 0 * t[:, 0], 0 * t[:, 0]], 1)))
    me = person(Pose(head=(-30, 9, 0), lh="fist", rh="fist", scarf=28), (.50, 0.0, .35), glow=(.80, .72, .66),
                key=(1.12, .84, .58), shade=(.34, .34, .56), side=-1, rim=(1.0, .50, .16), rim_k=1.9, low=1.0)
    fl = Sheet(flame(), (fire[0], .02, fire[2] + .30), .72, 0, (2.7, 2.3, 1.9))
    f = (fire[0], .55, fire[2])
    lamps = [Lamp("sun", (.45, .62, -.55), (0, 0, -3), (.34, .48, .80), size=20, haze=.55, blur=1.8),
             Lamp("spot", (fire[0], .42, fire[2] + .1), (1.4, 1.0, -1.0), (7.5, 3.1, .95), cone=75, soft=.6, haze=.20, blur=4, reach=14),
             Lamp("spot", (fire[0], .42, fire[2]), (-3.0, .7, -1.2), (5.5, 2.3, .7), cone=75, soft=.7, haze=.12, blur=4, reach=12),
             Lamp("spot", (fire[0], 1.9, fire[2] + .2), (fire[0], 0, fire[2]), (3.4, 1.5, .5), cone=62, soft=.9, haze=.06, blur=4, reach=8)]
    grade = dict(shadow=(-.002, .004, .016), light=(.022, .006, -.02), sat=1.02, contrast=1.08, bloom=.62, edge=.36, grain=.005)
    moon = (-.30, .36, -.88)
    return Place(ms, lamps, [fl, me], eye, (.12, 1.12, -.9), 42, sky((.075, .125, .215), (.010, .020, .055), moon, (.45, .55, .75), .35, (.11, .15, .24), (.02, .025, .03), 900, disc=5),
                 1.0, 0, .55, .034, 3.0, 0, (.20, .32, .55), .50, None, .10, 5.0, .6, 1.25, grade)


# ── 3. the cabin room on a winter evening ───────────────────────────────────────────────────────────
def cabin(q=1.0):
    eye = (.25, 1.55, 4.55); r = np.random.default_rng(6); s = Soup()
    planks(s, -3.3, 3.3, -2.4, 5.5, -.025, .21, ["7c5536", "6a4830", "8a6240", "5e402a"], 3, along="z")
    logs = ["8a6038", "7a5230", "946a42", "70492c"]
    def wall_x(x0, x1, y0, y1, z):
        for k in range(int(y0 / .19), int(y1 / .19) + 1):
            y = k * .19 + .095
            if y0 < y < y1: s.tube([(x0, y, z), ((x0 + x1) / 2, y + .004 * sin(k * 5), z), (x1, y, z)], .108, hexc(logs[k % 4]) * r.uniform(.85, 1.12), WOOD, 16, cap=True)
    # back wall with a window hole x -1.55..-.15, y .95..2.3
    for x0, x1, y0, y1 in ((-3.3, -1.55, 0, 3.2), (-.15, 3.3, 0, 3.2), (-1.55, -.15, 0, .95), (-1.55, -.15, 2.3, 3.2)): wall_x(x0, x1, y0, y1, -2.4)
    for sx in (-3.25, 3.25):
        for k in range(-1, 17): s.tube([(sx, k * .19 + .19, -2.4), (sx, k * .19 + .19, 4.5)], .108, hexc(logs[(k + 1) % 4]) * r.uniform(.8, 1.1), WOOD, 14)
    wall_x(-3.3, 3.3, 3.2, 3.9, -2.4)
    for sx in (-3.25, 3.25):
        for k in range(17, 21): s.tube([(sx, k * .19 + .19, -2.4), (sx, k * .19 + .19, 4.5)], .108, hexc(logs[(k + 1) % 4]), WOOD, 14)
    planks(s, -3.4, 3.4, -2.5, 5.2, 3.62, .26, ["6a482e", "5a3c26", "755033"], 8, along="z")
    for z in (-1.6, .1, 1.8): s.box((0, 3.48, z), (6.6, .22, .18), hexc("4a3020"), WOOD)
    # outside the window: night sky, snow, a few firs
    frame = hexc("4a2f1c")
    for x in (-1.58, -.85, -.12): s.box((x, 1.625, -2.30), (.075 if x != -.85 else .045, 1.43, .12), frame, WOOD)
    for y in (.93, 1.62, 2.32): s.box((-.85, y, -2.30), (1.53, .075 if y != 1.62 else .045, .12), frame, WOOD)
    s.box((-.85, .885, -2.19), (1.66, .06, .26), hexc("7a5232"), WOOD)
    for x, sg in ((-1.80, -1), (.10, 1)):  # curtains, tied back
        u, v = np.meshgrid(np.linspace(-.5, .5, 40), np.linspace(0, 1, 40)); w = .46 - .26 * np.exp(-((v - .68) / .16) ** 2)
        s.grid(np.stack([x + u * w, 2.46 - v * 1.62, -2.16 + .045 * np.sin(u * 30) + 0 * v], -1), np.stack([u, v], -1), hexc("7d2f26") * (.85 + .3 * np.sin(u * 30))[..., None], PLAIN, 1, .2, flip=True)
    s.tube([(-2.1, 2.48, -2.14), (.4, 2.48, -2.14)], .018, (.03, .025, .02), TIN, 8)
    # a bed with a quilt
    bx = -2.25
    s.box((bx, .22, -.85), (1.25, .18, 2.3), hexc("5a3a24"), WOOD)
    for dx in (-.60, .60):
        for z, h in ((-1.98, 1.05), (.30, .62)): s.box((bx + dx, h / 2, z), (.10, h, .10), hexc("553520"), WOOD)
    s.box((bx, .37, -.86), (1.17, .15, 2.14), hexc("cfc4ac"), PLAIN)
    s.box((bx, .68, -1.98), (1.2, .50, .06), hexc("684428"), WOOD)
    u, v = np.meshgrid(np.linspace(-1, 1, 60), np.linspace(0, 1, 70))
    y = .48 - .26 * np.clip(np.abs(u) - .80, 0, 1) / .20 + .022 * np.sin(u * 9 + v * 13) * np.sin(v * 17)
    cell = ((np.floor((u + 1) * 4) + np.floor(v * 9)) % 4).astype(int); cols = np.array([hexc(c) for c in ("8c3b2e", "c9b48a", "3f5c52", "b0743a")])
    s.grid(np.stack([bx + u * .70, y, -1.35 + v * 1.62], -1), np.stack([u, v], -1), cols[cell], PLAIN, 1, .15, flip=True)
    t = np.linspace(-1, 1, 12); s.tube(np.stack([bx + t * .44, 0 * t + .53, 0 * t - 1.68], 1), .15 * np.sqrt(1 - .75 * t ** 4), hexc("e6ddc8"), PLAIN, 18, cap=True)
    # a woven rug
    s.box((.15, .004, .45), (2.5, .008, 1.55), hexc("7a2f28"), PLAIN)
    for k, (dz, wd, c) in enumerate(((-.62, .07, "c4a066"), (-.50, .035, "33504a"), (-.28, .16, "33504a"), (0, .06, "c4a066"), (.28, .16, "33504a"), (.50, .035, "33504a"), (.62, .07, "c4a066"))):
        s.box((.15, .010, .45 + dz), (2.5, .004, wd), hexc(c), PLAIN)
    for x in np.arange(-1.08, 1.4, .055):
        for sg in (-1, 1): s.tube([(x, .008, .45 + sg * .775), (x + .006, .006, .45 + sg * .87)], .005, hexc("d8c8a0"), PLAIN, 4)
    # a table with a lamp, books and a cup; a stool
    tx, tz = 1.05, -1.75
    s.box((tx, .76, tz), (1.2, .055, .68), hexc("7e5533"), WOOD); s.box((tx, .69, tz), (1.06, .09, .56), hexc("5f3f27"), WOOD)
    for dx in (-.52, .52):
        for dz in (-.27, .27): s.box((tx + dx, .37, tz + dz), (.065, .74, .065), hexc("5f3f27"), WOOD)
    lantern(s, (tx + .22, .79, tz))
    for k, (c, w) in enumerate((("34506a", .30), ("8a3a2c", .27), ("a98a4a", .24))): s.box((tx - .30, .815 + k * .052, tz + .05), (w, .05, .21), hexc(c), PLAIN, yaw=.18 * (k - 1))
    s.tube([(tx - .02, .79, tz + .18), (tx - .02, .90, tz + .18)], [.042, .05], hexc("d9d2c2"), CLAY, 20)
    s.tube([(tx + .025, .875, tz + .18), (tx + .075, .85, tz + .18), (tx + .022, .815, tz + .18)], .009, hexc("d9d2c2"), CLAY, 8)
    s.tube([(tx - .02, .901, tz + .18), (tx - .02, .902, tz + .18)], .042, hexc("2c1a10"), CLAY, 20, cap=True)
    # shelves of books and jars
    for yy in (1.55, 2.02):
        s.box((1.15, yy, -2.22), (1.5, .045, .24), hexc("5c3c24"), WOOD)
        x = .45
        while x < 1.82:
            w = r.uniform(.035, .075)
            if r.random() < .12:
                s.tube([(x + .07, yy + .02, -2.2), (x + .07, yy + .17, -2.2), (x + .07, yy + .21, -2.2)], [.065, .065, .035], hexc(r.choice(["8a9a8a", "a06a3c"])), CLAY, 16, cap=True); x += .16
            else:
                h = r.uniform(.20, .34); s.box((x + w / 2, yy + .022 + h / 2, -2.21), (w * .9, h, .17), hexc(r.choice(["7a2e24", "2f4858", "8a6a34", "3f5a3a", "5a3a52", "b09a70"])), PLAIN); x += w
    # the iron stove, its door open on the fire, the pipe going up
    ox, oz = 2.45, -1.55; iron = hexc("2e2c2a")
    s.tube([(ox, y, oz) for y in (.14, .18, .78, .84)], [.30, .34, .34, .37], iron, TIN, 32, cap=True)
    for k in range(3):
        a = k * 2.094 + 1.0; s.tube([(ox + .2 * cos(a), .18, oz + .2 * sin(a)), (ox + .3 * cos(a), 0, oz + .3 * sin(a))], .03, iron, TIN, 8)
    s.box((ox, .46, oz + .335), (.30, .26, .03), (3.8, 1.25, .2), GLOW, tr=1.0)
    for x in (ox - .09, ox - .03, ox + .03, ox + .09): s.box((x, .46, oz + .36), (.018, .28, .012), iron, TIN)
    for y in (.32, .60): s.box((ox, y, oz + .355), (.36, .035, .03), iron, TIN)
    s.tube([(ox, .84, oz), (ox, 3.3, oz)], .085, iron, TIN, 20)
    for y in (1.3, 2.1): s.tube([(ox, y, oz), (ox, y + .05, oz)], .098, iron, TIN, 20)
    for k in range(7): s.tube([(2.80 + (k % 3) * .14, .08 + (k // 3) * .13, -1.0), (2.80 + (k % 3) * .14, .08 + (k // 3) * .13, -.35)], .065, hexc("6a4a30"), BARK, 12, cap=True)
    # a picture, and a coat hook with a cap
    s.box((-2.45, 1.78, -2.26), (.62, .46, .04), hexc("3c2818"), WOOD); s.box((-2.45, 1.78, -2.235), (.52, .36, .01), hexc("8fa6b0"), PLAIN)
    s.add([(-2.71, 1.60, -2.225), (-2.52, 1.86, -2.225), (-2.33, 1.60, -2.225)], (0, 0, 1), (0, 0), hexc("4a5a58"), PLAIN, 1, 0, [(0, 2, 1)])
    s.add([(-2.52, 1.60, -2.22), (-2.34, 1.80, -2.22), (-2.19, 1.60, -2.22)], (0, 0, 1), (0, 0), hexc("33443f"), PLAIN, 1, 0, [(0, 2, 1)])
    ms = [s.done()]
    g = Soup(); gx, gz = np.meshgrid(np.linspace(-14, 12, 90), np.linspace(-26, -2.62, 90)); H = Hills(2)
    g.grid(np.stack([gx, .1 + .5 * (H(gx, gz, .02) - .5), gz], -1), np.stack([gx, gz], -1), hexc("dfe6f2"), PLAIN, 1.0, 0, flip=True); ms.append(g.done())
    firs = [pine(5, 6.0, 1.5), pine(6, 4.2, 1.2)]
    spots = [(-3.6, -11, 0, 1.0), (-.9, -15, 1, 1.2), (-5.5, -17, 1, 1.3), (-2.2, -21, 0, 1.2), (.6, -19, 0, .8), (-7.5, -13, 0, .9), (-4.0, -24, 0, 1.3), (-.2, -9.5, 1, .55)]
    for i, fir in enumerate(firs): ms.append(fir.done([[x, 0, z, x, k, 1, 1, 1, 0, 0] for x, z, j, k in spots if j == i]))
    me = person(Pose(head=(30, 6, 0), scarf=58), (.42, 0.0, .55), glow=(.84, .78, .72), key=(1.08, .90, .70), shade=(.52, .42, .50), side=1, rim=(1.0, .58, .22), rim_k=1.4)
    lx = (tx + .22, .97, tz)
    lamps = [Lamp("spot", (-.85, 2.6, -3.9), (-.3, .2, .2), (16, 23, 42), cone=28, soft=.6, haze=.55, blur=2.5, reach=16),
             Lamp("spot", (lx[0] - .1, 1.25, tz + .5), (-.6, .4, .6), (13, 7.8, 3.6), cone=75, soft=.9, haze=.05, blur=4.5, reach=10),
             Lamp("spot", (ox - .05, .46, oz + .5), (.4, .1, 1.2), (11, 4.2, 1.1), cone=72, soft=.8, haze=.05, blur=4, reach=8),
             Lamp("spot", (-.6, 2.9, 3.2), (.3, .7, -1.2), (8.5, 6.4, 4.8), cone=66, soft=1.0, haze=.02, blur=5, reach=12)]
    grade = dict(shadow=(.003, -.001, .010), light=(.022, .006, -.02), sat=1.04, contrast=1.07, bloom=.50, edge=.34, grain=.004)
    return Place(ms, lamps, [me], eye, (.0, 1.08, -1.0), 44, sky((.16, .25, .45), (.02, .05, .14), (-.20, .16, -.97), (.5, .62, .9), .5, (.20, .27, .42), (.05, .07, .10), 700, disc=5),
                 1.0, 0, 1.25, .006, 3.0, 0, (.30, .24, .20), .2, None, .05, 4.3, .45, 2.15, grade)


def ground_feet(im, place, strength=.55):
    """A soft dark patch under each foot, so that he stands on the floor and not in front of it."""
    h, w = im.shape[:2]; eye = np.array(place.eye, float); M = persp(place.fov, w / h) @ look(eye, place.at)
    def px(p): q = M @ (*p, 1); return ((q[0] / q[3] + 1) * w / 2, (1 - q[1] / q[3]) * h / 2)
    for me in place.sheets:
        if me.high != sable.HIGH: continue
        at = np.array(me.at, float); d = at - eye; rt = np.array((-d[2], 0, d[0])) / np.hypot(d[0], d[2]); fw = np.array((-rt[2], 0, rt[0]))
        dark = np.zeros((h, w), "f4")
        for off, rx, rz, k in ((-.22, .17, .11, 1.0), (.22, .17, .11, 1.0), (0, .50, .30, .55)):
            m = np.zeros((h, w), "u1"); c = at + rt * off
            cv2.fillPoly(m, [np.int32([px(c + rt * rx * cos(a) + fw * rz * sin(a)) for a in np.linspace(0, 2 * pi, 40)])], 255, cv2.LINE_AA)
            dark = np.maximum(dark, cv2.GaussianBlur(m.astype("f4") / 255, (0, 0), h * rx * .022) * k)
        ph, pw = me.pic.shape[:2]; wide = me.high * pw / ph; up = np.array((0, 1.0, 0))
        quad = [at + rt * sx * wide / 2 + up * (y - me.foot) for sx, y in ((-1, me.high), (1, me.high), (1, 0), (-1, 0))]
        T = cv2.getPerspectiveTransform(np.float32([(0, 0), (pw, 0), (pw, ph), (0, ph)]), np.float32([px(q) for q in quad]))
        body = cv2.warpPerspective(me.pic[..., 3], T, (w, h), flags=cv2.INTER_AREA).astype("f4") / 255
        im = (im * (1 - strength * dark * (1 - body))[..., None]).astype(im.dtype)
    return im


PLACES = dict(halt=halt, camp=camp, cabin=cabin)

if __name__ == "__main__":
    small = "--small" in sys.argv; names = [a for a in sys.argv[1:] if a in PLACES] or list(PLACES)
    film = Film(960, 540, 1.2) if small else Film(1920, 1080, 2.0); OUT.mkdir(exist_ok=True)
    for n in names:
        t = time.time(); p = PLACES[n](.6 if small else 1.0); im = ground_feet(film.shot(p), p); print(n, round(time.time() - t, 1), "s", flush=True)
        cv2.imwrite(f"/tmp/{n}.png" if small else str(OUT / f"{n}.png"), im[..., ::-1])
