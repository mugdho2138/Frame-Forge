"""The Breakwit YouTube banner, 2560x1440. Phones show only the middle 1546x423.   python3 -m stickman.sable.banner OUTDIR"""
import sys, os, re
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from stickman.sable import sable
from stickman.sable.bones import Pose, solve
from stickman.sable.logo import FONT, volume
from stickman.sable.sable import _yaw
from stickman.sable.people import Person, SKIN, TOPS, LOWS
from stickman.sable import motion

W, H = 2560, 1440
FLOOR = 872                                     # where wall meets floor
OPEN = (520, 518, 850, 842)                     # the barred opening behind him
rng = np.random.default_rng(11)
col = lambda *c: np.array(c, np.float32) / 255


def noise(sig, amp):
    n = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), sig)
    return n / n.std() * amp


noise_tile = None


def wall():
    """Rough stone blocks: a height map lit from the opening."""
    h = np.zeros((H, W), np.float32); tone = np.ones((H, W), np.float32)
    bh, y, row = 118, FLOOR, 0
    while y > 0:
        top = y - bh; x = -int(rng.integers(40, 200)) - (row % 2) * 90
        while x < W:
            bw = int(rng.integers(200, 330))
            cv2.rectangle(h, (x + 5, top + 5), (x + bw - 5, y - 5), 14.0, -1)
            cv2.rectangle(tone, (x, top), (x + bw, y), float(rng.uniform(.78, 1.12)), -1)
            x += bw
        y = top; row += 1
    h = cv2.GaussianBlur(h, (0, 0), 3.5) + noise(1.4, .55) + noise(5, 1.7) + noise(18, 3.0)
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8; gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8
    n = np.dstack((-gx, -gy, np.ones_like(h))); n /= np.linalg.norm(n, axis=2, keepdims=True)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    lx, ly = (OPEN[0] + OPEN[2]) / 2, OPEN[1] + 120
    L = np.dstack((lx - xx, ly - yy, np.full_like(xx, 260))); L /= np.linalg.norm(L, axis=2, keepdims=True)
    lit = np.clip((n * L).sum(-1), 0, 1); fall = 1 / (1 + (np.hypot(xx - lx, (yy - ly) * 1.25) / 620) ** 2)
    stone = col(96, 104, 116) * (tone * (1 + noise(2.5, .06) + noise(30, .07)))[..., None]
    return stone * (col(58, 64, 84) + lit[..., None] * fall[..., None] * col(225, 245, 285) * 1.05)


def floor(img):
    yy, xx = np.mgrid[FLOOR:H, 0:W].astype(np.float32)
    f = col(66, 70, 78) * (1 + noise(1.2, .07) + noise(7, .09) + noise(40, .10))[FLOOR:, :, None]
    lx = (OPEN[0] + OPEN[2]) / 2 + 70
    pool = np.exp(-(((xx - lx - (yy - FLOOR) * .9) / 260) ** 2) - (((yy - FLOOR - 40) / 150) ** 2))
    f = f * (.55 + .1 * np.clip((yy - FLOOR) / 300, 0, 1))[..., None] + pool[..., None] * col(78, 102, 140)
    img[FLOOR:] = f
    img[FLOOR - 4:FLOOR + 3] *= .4


def opening(img):
    x0, y0, x1, y1 = OPEN
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    t = np.clip((yy - y0) / (y1 - y0), 0, 1)[..., None]
    sky = col(150, 182, 220) * (1 - t) + col(62, 90, 136) * t
    sky += np.exp(-((xx - x0 - 186) ** 2 + (yy - y0 - 66) ** 2) / 90 ** 2)[..., None] * col(120, 130, 140)
    sky *= (1 + noise(16, .05)[y0:y1, x0:x1])[..., None]
    moon = np.clip(36.5 - np.hypot(xx - x0 - 196, yy - y0 - 58), 0, 1)[..., None]
    sky = sky * (1 - moon) + col(238, 244, 250) * (1 + noise(3, .06)[y0:y1, x0:x1])[..., None] * moon
    img[y0:y1, x0:x1] = sky
    outside(img)
    img[y0:y0 + 22, x0:x1] *= .35; img[y0:y1, x0:x0 + 18] *= .45          # thickness of the wall
    img[y1 - 16:y1, x0:x1] *= 1.12
    steel = np.zeros((H, W, 3), np.float32); a = np.zeros((H, W), np.float32)
    mid = (x0 + x1) // 2
    for off, bend in ((-140, 0), (-50, -70), (50, 70), (140, 0)):          # only the middle two are forced apart
        x = mid + off
        t_ = np.linspace(0, 1, 120)
        pts = np.stack((x + bend * np.sin(np.pi * np.clip((t_ - .08) / .84, 0, 1)) ** 2, y0 - 6 + t_ * (y1 - y0 + 12)), 1).astype(np.int32)
        for w, c, dx in ((18, (18, 20, 26), 0), (13, (52, 56, 68), 0), (6, (98, 108, 128), 2), (2, (185, 205, 232), 3)):
            cv2.polylines(steel, [pts + (dx, 0)], False, [v / 255 for v in c], w, cv2.LINE_AA)
        cv2.polylines(a, [pts], False, 1.0, 18, cv2.LINE_AA)
    rust = (1 + noise(2, .10) + noise(9, .12))[..., None]
    a[:y0] = 0; a[y1:] = 0
    img[:] = img * (1 - a[..., None]) + steel * rust * a[..., None]
    cv2.rectangle(img, (x0, y0), (x1, y1), (.05, .06, .09), 7, cv2.LINE_AA)


def rod(img, pts, w, base=(52, 56, 68), shine=(185, 205, 232), rust=True):
    """A round steel rod along pts, antialiased, lit from one side."""
    m = [np.zeros((H, W), np.uint8) for _ in range(3)]
    q = (np.asarray(pts, np.float64) * 16).astype(np.int32)
    for k, (wd, dx) in enumerate(((w + 5, 0), (w, 0), (max(1, w // 4), w // 5))):
        cv2.polylines(m[k], [q + (dx * 16, 0)], False, 255, int(wd), cv2.LINE_AA, 4)
    x, y, bw, bh = cv2.boundingRect(np.maximum(m[0], m[2]))
    if not bw: return
    roi = img[y:y + bh, x:x + bw]
    grain = (1 + noise_tile[y:y + bh, x:x + bw] * (.16 if rust else .03))[..., None]
    for k, c in enumerate(((14, 16, 22), base, shine)):
        a = (m[k][y:y + bh, x:x + bw] / 255.0)[..., None] * (1 if k < 2 else .85)
        roi[:] = roi * (1 - a) + col(*c) * (grain if k == 1 else 1) * a


def chain(img, x0, y0, x1, y1, r=15):
    n = int(np.hypot(x1 - x0, y1 - y0) / (r * 1.5))
    u = np.array((x1 - x0, y1 - y0), float); u /= np.linalg.norm(u); v = np.array((-u[1], u[0]))
    for i in range(n + 1):
        c = np.array((x0, y0), float) + u * i * r * 1.5
        t = np.linspace(0, 2 * np.pi, 30)
        wide = .62 if i % 2 == 0 else .08
        rod(img, c + np.outer(np.cos(t) * r, u) + np.outer(np.sin(t) * r * wide, v), 7)


def wire(img, x0, x1, y, r=30, w=3):
    """A coil of barbed wire."""
    t = np.linspace(0, (x1 - x0) / (r * 2.3) * 2 * np.pi, int((x1 - x0) * 1.6))
    xs = x0 + t / t[-1] * (x1 - x0) + np.cos(t) * r * .75; ys = y + np.sin(t) * r + np.sin(t * .13) * 5
    rod(img, np.stack((xs, ys), 1), w, (112, 122, 140), (205, 220, 240), False)
    for i in range(20, len(t), 74):
        for dx, dy in ((8, 8), (8, -8)):
            rod(img, [(xs[i] - dx, ys[i] - dy), (xs[i] + dx, ys[i] + dy)], 2, (150, 162, 182), (210, 225, 245), False)


def chalk(img):
    """The escape plan and puzzle somebody has been working on."""
    a = np.zeros((H, W), np.uint8)
    def ln(pts, w=3):
        p = np.asarray(pts, float)
        for q, r in zip(p[:-1], p[1:]):
            n = max(2, int(np.linalg.norm(r - q) / 14))
            seg = q + np.linspace(0, 1, n)[:, None] * (r - q) + rng.normal(0, 1.1, (n, 2))
            cv2.polylines(a, [seg.astype(np.int32)], False, 255, w, cv2.LINE_AA)
    def txt(t, x, y, k=1.0): cv2.putText(a, t, (x, y), cv2.FONT_HERSHEY_SCRIPT_SIMPLEX, k, 255, 2, cv2.LINE_AA)
    def arrow(p, q): 
        ln([p, q]); u = np.subtract(q, p) / np.hypot(*np.subtract(q, p)); v = np.array((-u[1], u[0]))
        ln([q - u * 18 + v * 10, q, q - u * 18 - v * 10])
    def maze(x, y, c, nx, ny):
        ln([(x, y), (x + nx * c, y), (x + nx * c, y + ny * c), (x, y + ny * c), (x, y + c)])
        for i in range(nx):
            for j in range(ny):
                if rng.random() < .55:
                    ln([(x + i * c, y + j * c), (x + i * c + (c if rng.random() < .5 else 0), y + j * c)] if rng.random() < .5 else [(x + i * c, y + j * c), (x + i * c, y + j * c + c)], 2)
    for k in range(4):                                                    # days counted
        x = 1110 + k * 70
        for i in range(4): ln([(x + i * 11, 516), (x + i * 11 - 3, 552)])
        ln([(x - 8, 546), (x + 42, 522)])
    txt("night 17", 1130, 612)
    txt("guard: 12:40", 1330, 600, .9); arrow((1338, 614), (1508, 614))
    maze(1000, 884, 14, 9, 3); arrow((1140, 906), (1215, 906)); txt("EXIT ?", 1225, 914, .9)
    txt("3 + 7 + ? = 17", 1370, 914, .9)
    cv2.circle(a, (1650, 898), 22, 255, 2, cv2.LINE_AA); txt("?", 1640, 910, 1.1)
    # bigger plan on the wall above, for wide screens
    maze(1080, 180, 34, 8, 6); arrow((1360, 282), (1490, 282)); txt("tunnel", 1500, 292, 1.4)
    for i, t in enumerate(("1.  key", "2.  lights out", "3.  RUN")): txt(t, 1760, 250 + i * 66, 1.3)
    txt("4 - 8 - ? - 2", 640, 300, 1.4); ln([(636, 320), (900, 316)])
    for x, y in ((330, 560), (2250, 600)):
        for k in range(3):
            for i in range(5): ln([(x + k * 70 + i * 11, y), (x + k * 70 + i * 11, y + 34)])
    g = np.clip(.62 + noise_tile * .45, 0, 1)
    al = (a / 255.0 * g * .62)[..., None]
    img[:] = img * (1 - al) + col(214, 224, 238) * al


def outside(img):
    """Watchtower, searchlight and wire beyond the window."""
    x0, y0, x1, y1 = OPEN
    roi = img[y0:y1, x0:x1]; h, w = roi.shape[:2]
    beam = np.zeros((h, w), np.float32)
    cv2.fillPoly(beam, [np.array([(262, 150), (0, 20), (0, 112)])], 1.0, cv2.LINE_AA)
    roi += cv2.GaussianBlur(beam, (0, 0), 7)[..., None] * .22
    d = np.zeros((h, w), np.uint8); ink = 255
    cv2.fillPoly(d, [np.array([(246, 128), (300, 104), (344, 128)])], ink, cv2.LINE_AA)        # roof
    cv2.rectangle(d, (254, 128), (336, 176), ink, -1); cv2.rectangle(d, (246, 176), (344, 186), ink, -1)
    for p, q in (((262, 186), (244, 330)), ((328, 186), (346, 330)), ((262, 200), (336, 270)), ((328, 200), (254, 270))):
        cv2.line(d, p, q, ink, 6, cv2.LINE_AA)
    cv2.rectangle(d, (0, 262), (w, h), ink, -1)                                               # the outer wall
    for x in range(0, w, 22): cv2.circle(d, (x + 11, 256), 11, ink, 2, cv2.LINE_AA)
    a = (d / 255.0)[..., None]
    roi[:] = roi * (1 - a) + col(16, 22, 36) * a


def zombie_gate(img):
    """A barred doorway on the right with the dead pressing against it."""
    x0, y0, x1, y1 = 1716, 516, 2044, 884
    h, w = y1 - y0, x1 - x0
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    fog = np.exp(-(((xx - w / 2) / 190) ** 2) - (((yy - h * .62) / 190) ** 2))[..., None]
    room = col(10, 18, 18) + fog * col(78, 132, 108) * (1 + noise_tile[y0:y1, x0:x1, None] * .12)
    m = motion.Move("zombie walk")
    for i, (cx, k, t, shade) in enumerate(((66, .66, .9, .55), (272, .68, 1.7, .55), (112, .86, .2, 1.0), (230, .92, 1.25, 1.0))):
        J = m.joints(t)
        z = Person(("man", "thin man", "woman", "man")[i], SKIN[0], TOPS[i], LOWS[1], style="crop", wear="tee")
        svg = z.svg(J, view=(30, -28, 22, -12)[i])
        inner = svg[svg.index(">") + 1:-6]
        doc = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><g transform="translate({cx} {(108 if shade < 1 else 150 + 26 * (i == 2)) + 491 * k}) scale({k})">{inner}</g></svg>'
        r = sable.raster(doc); a = r[..., 3]
        tex = r[..., :3].mean(-1, keepdims=True) * col(96, 150, 122) * (.62 if shade == 1 else .34)
        rim = np.clip(a - cv2.warpAffine(a, np.float32([[1, 0, 0], [0, 1, 5]]), (w, h)), 0, 1)
        room = room * (1 - a[..., None]) + tex * a[..., None] + cv2.GaussianBlur(rim, (0, 0), 1.2)[..., None] * col(150, 235, 190) * .8 * shade
        ys, xs = np.where(a > .5)
        top = ys.min(); hx = int(xs[ys < top + 22].mean()); r_ = 40 * k
        for dx in (-r_ * .36, r_ * .36):
            eye = (int(hx + dx), int(top + r_ * 1.02))
            g = np.exp(-((xx - eye[0]) ** 2 + (yy - eye[1]) ** 2) / (7 * k) ** 2)[..., None]
            room += g * col(190, 255, 150) * .9
            cv2.circle(room, eye, max(2, int(4 * k)), (.9, 1.0, .75), -1, cv2.LINE_AA)
    img[y0:y1, x0:x1] = room
    img[y0:y0 + 18, x0:x1] *= .4
    for x in range(x0 + 24, x1, 56): rod(img, [(x, y0), (x + rng.integers(-2, 3), y1)], 11)
    for y in (y0 + 58, y1 - 74): rod(img, [(x0, y), (x1, y)], 13)
    for bx, by in ((x0 + 80, y0 + 232), (x0 + 136, y0 + 262), (x0 + 248, y0 + 222), (x0 + 304, y0 + 268)):   # fingers round the bars
        rod(img, [(bx - 26, by + 56), (bx - 8, by + 22)], 13, (40, 70, 58), (100, 150, 124), False)
        for k in range(4):
            rod(img, [(bx - 12, by + k * 11), (bx + 2, by - 3 + k * 11), (bx + 12, by + 1 + k * 11)], 9, (60, 100, 80), (130, 185, 155), False)
    cv2.rectangle(img, (x0 - 6, y0 - 6), (x1 + 6, y1 + 4), (.05, .06, .09), 14, cv2.LINE_AA)
    cv2.rectangle(img, (x0 - 14, y0 - 14), (x1 + 14, y1 + 4), (.22, .25, .32), 4, cv2.LINE_AA)
    chain(img, x0 + 24, y0 + 292, x0 + 178, y0 + 324, 13); chain(img, x0 + 178, y0 + 324, x0 + 306, y0 + 290, 13)
    lx, ly = x0 + 178, y0 + 320
    rod(img, [(lx - 16, ly + 8), (lx - 14, ly - 16), (lx + 14, ly - 16), (lx + 16, ly + 8)], 8, (140, 148, 164))
    cv2.rectangle(img, (lx - 26, ly + 2), (lx + 26, ly + 46), (.55, .47, .24), -1, cv2.LINE_AA)
    cv2.rectangle(img, (lx - 26, ly + 2), (lx + 26, ly + 46), (.07, .07, .09), 4, cv2.LINE_AA)
    cv2.circle(img, (lx, ly + 20), 6, (.07, .07, .09), -1, cv2.LINE_AA); cv2.line(img, (lx, ly + 22), (lx, ly + 34), (.07, .07, .09), 5, cv2.LINE_AA)


def rubble(img, n, x0, x1, y0, y1, lo, hi):
    for _ in range(n):
        c = np.array((rng.uniform(x0, x1), rng.uniform(y0, y1))); r = rng.uniform(lo, hi)
        ang = np.sort(rng.uniform(0, 2 * np.pi, 7))
        pts = (c + np.stack((np.cos(ang) * r, np.sin(ang) * r * .6), 1) * rng.uniform(.6, 1.1, (7, 1))).astype(np.int32)
        cv2.ellipse(img, (int(c[0] + r * .5), int(c[1] + r * .4)), (int(r * 1.2), int(r * .35)), 0, 0, 360, (.03, .035, .05), -1, cv2.LINE_AA)
        v = float(rng.uniform(.8, 1.25))
        cv2.fillPoly(img, [pts], tuple(float(z) for z in col(58, 66, 82) * v), cv2.LINE_AA)
        top = pts[pts[:, 1] <= c[1]]
        if len(top) > 1: cv2.polylines(img, [top[np.argsort(top[:, 0])]], False, tuple(float(z) for z in col(130, 148, 178) * v), 2, cv2.LINE_AA)


def surroundings(img):
    """What wide screens see around the middle strip."""
    for y, w in ((46, 34), (108, 18)): rod(img, [(0, y), (W, y + 6)], w)
    for x in range(180, W, 420): rod(img, [(x, 20), (x, 74)], 26)
    wire(img, 0, W, 150, 34)
    for x, y in ((230, 520), (420, 300), (2170, 360), (2400, 580)): chain(img, x, 110, x + 6, y, 17)
    for x0 in (60, 2190):                                                   # more cells at the edges
        arch = np.array([(x0, FLOOR), (x0, 660)] + [(x0 + 150 - 150 * np.cos(t), 660 - 92 * np.sin(t)) for t in np.linspace(0, np.pi, 24)] + [(x0 + 300, FLOOR)], np.int32)
        cv2.fillPoly(img, [arch], (.022, .03, .05), cv2.LINE_AA)
        for x in range(x0 + 34, x0 + 300, 46):
            top = 660 - 92 * np.sin(np.arccos(np.clip((x0 + 150 - x) / 150, -1, 1)))
            rod(img, [(x, top), (x, FLOOR)], 10)
        rod(img, [(x0, 718), (x0 + 300, 718)], 12)
        for dx in (112, 152): cv2.circle(img, (x0 + dx, 690), 4, (.45, .92, .7), -1, cv2.LINE_AA)
        cv2.polylines(img, [arch[1:-1]], False, (.20, .24, .33), 18, cv2.LINE_AA)
        cv2.polylines(img, [arch[1:-1] - (0, 9)], False, (.34, .40, .52), 3, cv2.LINE_AA)
    img[1180:] *= np.linspace(1, .25, H - 1180)[:, None, None] ** .6
    cv2.line(img, (0, 1182), (W, 1182), (.30, .36, .48), 5, cv2.LINE_AA)
    for x in range(40, W, 92):                                              # the spike trap along the front
        tip = (x + int(rng.integers(-6, 7)), 1215 + int(rng.integers(-18, 18)))
        cv2.fillPoly(img, [np.array([(x - 26, 1330), tip, (x, 1330)])], (.30, .34, .43), cv2.LINE_AA)
        cv2.fillPoly(img, [np.array([(x, 1330), tip, (x + 26, 1330)])], (.11, .13, .19), cv2.LINE_AA)
    rod(img, [(0, 1332), (W, 1332)], 22)
    rubble(img, 14, 60, 430, 884, 960, 8, 30); rubble(img, 14, 2120, 2500, 884, 960, 8, 30); rubble(img, 12, 0, W, 1000, 1150, 3, 9)


# the boss on top of the B: knees wide, shins hanging clear, leaning in with one arm over his knee, rifle upright
SIT = Pose(hips=(0, .82, 0), ground=False, view=-18, lean=(14, 14), head=(-10, -12, 0), face="confident", scarf=-4,
           lf=(-.34, .11, .26), lk=(-1, .5, .7), rf=(.44, .36, .44), rk=(.8, .5, 1),
           lw=(-.24, 1.00, .30), le=(-1, -.5, -.3), lh="grip", ld=(1, .15, .3),
           rw=(.52, .90, .40), re=(1, .6, -.2), rh="relax", rd=(.1, -1, .3))


def rifle(butt, grip):
    """A carbine standing with its butt on his thigh, leaning through his fist."""
    d = grip - butt; turn = np.degrees(np.arctan2(d[0], -d[1]))
    m = 'fill="#262a35" stroke="#08090d" stroke-width="5" stroke-linejoin="round"'
    hi = 'stroke="#aebbd0" stroke-width="3" stroke-linecap="round" fill="none"'
    rail = "".join(f'M-10 {y}h20' for y in range(-214, -158, 9))
    return (f'<g transform="translate({butt[0]:.1f} {butt[1]:.1f}) rotate({turn:.1f}) scale(1 .92)">'
            f'<path d="M-15 0L13 2L9 -30L7 -82L-7 -82L-9 -48L-17 -30Z" {m}/>'                 # stock
            f'<path d="M7 -84L30 -68L24 -56L7 -68Z" {m}/>'                                    # pistol grip
            f'<path d="M-9 -120L-34 -108Q-44 -96 -46 -80L-30 -77Q-27 -92 -9 -100Z" {m}/>'     # magazine
            f'<path d="M-11 -82L11 -82L12 -150L-11 -150Z" {m}/>'                              # receiver
            f'<path d="M-9 -150L9 -150L8 -222L-8 -222Z" {m}/>'                                # handguard
            f'<path d="{rail}" stroke="#08090d" stroke-width="3" fill="none"/>'
            f'<path d="M-4 -222H4V-272H-4Z" {m}/><path d="M-6 -272H6V-290H-6Z" {m}/>'         # barrel, muzzle
            f'<path d="M-9 -222v-14" stroke="#08090d" stroke-width="5"/>'                     # front sight
            f'<path d="M-5 -10L-4 -74M-6 -90V-144M-4 -156V-216" {hi}/></g>')


def fingers(at, turn=6):
    """Drawn over the rifle so his hand closes round it."""
    f = "".join(f'<rect x="-15" y="{y}" width="27" height="9.5" rx="4.7" fill="{sable.PAPER}" stroke="{sable.INK}" stroke-width="3.6"/>' for y in (-18, -8.5, 1, 10.5))
    return f'<g transform="translate({at[0]:.1f} {at[1]:.1f}) rotate({turn})">{f}</g>'


def sitter():
    """-> (his picture with soft rounding, pixel of the seat in it, pixels per drawing unit)"""
    svg = sable.svg(SIT)
    inner = svg[svg.index(">") + 1:-6]
    inner = re.sub(r'stroke-width="([\d.]+)"', lambda g: f'stroke-width="{float(g[1]) * .8:.2f}"', inner)
    J = _yaw(solve(SIT)[0], SIT.view)
    at = lambda v: np.array((v[0] * sable.UNITS, -v[1] * sable.UNITS))
    fist = at(J["lwr"]) + at(J["lhand"]) / np.linalg.norm(at(J["lhand"])) * 17
    butt = at(J["lhip"] * .22 + J["lknee"] * .78) + (0, -15)        # standing on the thigh of the planted leg
    S = 1.6                                                   # drawing units -> 1000-unit canvas
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" width="2000" height="2000" viewBox="0 0 1000 1000">'
           f'<g transform="translate(500 900) scale({S})">{inner}{rifle(butt, fist)}{fingers(fist)}</g></svg>')
    ch = volume(sable.raster(doc).copy(), body_from=.215)
    seat = np.array((500, 900)) * 2 + at(J["hips"]) * S * 2 + (0, 13 * S * 2)
    ys, xs = np.where(ch[..., 3] > .02)
    x0, y0 = xs.min() - 4, ys.min() - 4
    return ch[y0:ys.max() + 4, x0:xs.max() + 4], seat - (x0, y0), S * 2


def sit(img, cx, top, k=.75):
    """Put him on the ledge at (cx, top); k is banner pixels per drawing unit."""
    ch, seat, unit = sitter(); f = k / unit
    pre = ch.copy(); pre[..., :3] *= pre[..., 3:4]
    pre = cv2.resize(pre, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    h, w = pre.shape[:2]; x, y = int(cx - seat[0] * f), int(top - seat[1] * f)
    a = np.zeros((H, W), np.float32); a[y:y + h, x:x + w] = pre[..., 3]
    cast = cv2.GaussianBlur(cv2.warpAffine(a, np.float32([[1, 0, 14], [0, 1, 12]]), (W, H)), (0, 0), 7)
    img *= 1 - (np.clip(cast - a, 0, 1) * .6)[..., None]          # his shadow on the letters and wall
    low = np.where(a.max(1) > .5)[0].max()                        # the planted shoe's shadow
    sole = np.where(a[low - 3:low + 1].max(0) > .5)[0]
    pad = np.zeros_like(a); cv2.ellipse(pad, (int(sole.mean()) + 6, int(low)), (int(np.ptp(sole) * .8) + 14, 9), 0, 0, 360, 1.0, -1)
    img *= 1 - (cv2.GaussianBlur(pad, (0, 0), 6) * .85)[..., None]
    halo = cv2.GaussianBlur(cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))), (0, 0), 1.2)
    img *= 1 - (np.clip(halo - a, 0, 1) * .9)[..., None]           # a dark edge, so bone legs do not melt into bone letters
    roi = img[y:y + h, x:x + w]; al = pre[..., 3:4]
    roi[:] = roi * (1 - al) + pre[..., :3] * .98
    rim = cv2.GaussianBlur(np.clip(a - cv2.warpAffine(a, np.float32([[1, 0, -5], [0, 1, 4]]), (W, H)), 0, 1), (0, 0), 1.5) * a
    red = np.zeros((H, W), bool); red[y:y + h, x:x + w] = (pre[..., 0] - pre[..., 1]) > .2
    img += (rim * ~red)[..., None] * col(150, 200, 255) * .55


WORD_X = 975


def words(img):
    im = Image.fromarray((np.clip(img, 0, 1) * 255 + .5).astype(np.uint8))
    f = ImageFont.truetype(FONT, 192); g = ImageFont.truetype(FONT, 42)
    d = ImageDraw.Draw(im)
    wa = d.textlength("BREAK", font=f); tw = wa + d.textlength("WIT", font=f) + 6
    x = WORD_X; y = 704 - f.getbbox("B")[1]
    sh = Image.new("L", im.size, 0); ImageDraw.Draw(sh).text((x + 8, y + 12), "BREAKWIT", font=f, fill=255, stroke_width=8)
    arr = np.asarray(im, np.float32) * (1 - cv2.GaussianBlur(np.asarray(sh, np.float32) / 255, (0, 0), 14) * .85)[..., None]
    im = Image.fromarray(arr.astype(np.uint8)); d = ImageDraw.Draw(im)
    d.text((x, y), "BREAK", font=f, fill=(233, 228, 218)); d.text((x + wa + 6, y), "WIT", font=f, fill=(201, 64, 44))
    line = "ESCAPE.  THINK.  SURVIVE."
    spread = (tw - d.textlength(line, font=g)) / (len(line) - 1); cx = x
    for c in line:
        d.text((cx, f.getbbox("B")[3] + y + 8 - g.getbbox("E")[1]), c, font=g, fill=(190, 208, 232)); cx += d.textlength(c, font=g) + spread
    return im


def banner():
    global noise_tile
    noise_tile = noise(1.6, 1.0)
    img = wall().astype(np.float32)
    chalk(img)
    floor(img); surroundings(img)
    opening(img); zombie_gate(img)
    rubble(img, 26, 520, 620, 880, 925, 6, 20); rubble(img, 30, 840, 960, 876, 926, 5, 18); rubble(img, 16, 1760, 2040, 896, 926, 5, 14)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    img *= 1 - np.clip(np.hypot((xx - 1150) / 1500, (yy - 720) / 900) - .35, 0, .7)[..., None]
    img += noise(.8, .009)[..., None]
    img = np.asarray(words(img), np.float32) / 255
    img = img.copy(); sit(img, WORD_X + 26, 708)
    return Image.fromarray((np.clip(img, 0, 1) * 255 + .5).astype(np.uint8))


if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    im = banner()
    im.save(f"{out}/Breakwit banner.png")
    s = Image.new("RGB", (1280, 940), (255, 255, 255))
    s.paste(im.resize((1280, 720), Image.LANCZOS), (0, 0))                                  # TV
    s.paste(im.crop((507, 508, 2053, 931)).resize((773, 212), Image.LANCZOS), (0, 728))     # phone
    s.save(f"{out}/check.png")
