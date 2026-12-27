"""The Breakwit logo: Sable coming through bent bars.   python3 -m stickman.sable.logo OUTDIR"""
import sys, os, re
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from stickman.sable import sable
from stickman.sable.bones import Pose

S = 2000                                   # drawn at 2000, saved at 1024
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"


def layer(body, size=S):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 1000 1000">{body}</svg>'
    return sable.raster(svg).copy()


def over(base, lay):
    a = lay[..., 3:4]; base[:] = base * (1 - a) + lay[..., :3] * a


def bar(d, w=46):
    """A round steel bar: dark edge, body, and light from the gap on one side."""
    s = lambda c, wd, dx=0, op=1: f'<path d="{d}" transform="translate({dx} 0)" fill="none" stroke="{c}" stroke-width="{wd}" stroke-linecap="round" opacity="{op}"/>'
    return s("#07070b", w + 14) + s("#3a3d4a", w) + s("#5b6070", w * .55, -4) + s("#9096a8", w * .16, -9)


def background():
    """His world: a stone cell, a moonlit opening with the dead below it, a watchtower, wire and chain."""
    from stickman.sable import banner as B, motion                 # here, because banner imports this file
    from stickman.sable.people import Person, SKIN, TOPS, LOWS
    col = B.col
    B.W = B.H = 1000; B.FLOOR = 1000; B.OPEN = (130, 90, 870, 880); B.rng = np.random.default_rng(5)
    img = cv2.resize(B.wall().astype(np.float32), (S, S), interpolation=cv2.INTER_CUBIC) * .9
    B.W = B.H = S; B.noise_tile = B.noise(1.6, 1.0)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)

    arch = [(270, 1800)] + [(1000 - 730 * np.cos(t), 760 - 600 * np.sin(t)) for t in np.linspace(0, np.pi, 80)] + [(1730, 1800)]
    arch = np.array(arch, np.int32)
    m = np.zeros((S, S), np.uint8); cv2.fillPoly(m, [arch], 255, cv2.LINE_AA)
    # the night outside
    t = np.clip((yy - 160) / 1500, 0, 1)[..., None]
    sky = col(70, 112, 170) * (1 - t) + col(20, 34, 62) * t
    sky += np.exp(-(((xx - 900) / 520) ** 2) - (((yy - 820) / 520) ** 2))[..., None] * col(92, 112, 140)
    sky *= (1 + B.noise(38, .09) + B.noise(9, .03))[..., None]
    for _ in range(90):                                             # stars
        c = (int(B.rng.integers(290, 1710)), int(B.rng.integers(180, 900)))
        cv2.circle(sky, c, int(B.rng.integers(2, 5)), (.8, .86, .95), -1, cv2.LINE_AA)
    halo = np.exp(-(np.hypot(xx - 1370, yy - 520) / 230) ** 2)[..., None]
    sky += halo * col(70, 84, 104)
    moon = np.clip(146 - np.hypot(xx - 1370, yy - 520), 0, 1)[..., None]
    face = col(240, 244, 248) * (1 + np.minimum(B.noise(20, .09), .04) + B.noise(6, .025))[..., None]
    sky = sky * (1 - moon) + face * moon
    beam = np.zeros((S, S), np.float32); cv2.fillPoly(beam, [np.array([(1520, 990), (270, 420), (270, 720)])], 1.0, cv2.LINE_AA)
    sky += cv2.GaussianBlur(beam, (0, 0), 22)[..., None] * .16
    # watchtower
    d = np.zeros((S, S), np.uint8)
    cv2.fillPoly(d, [np.array([(1420, 930), (1545, 850), (1670, 930)])], 255, cv2.LINE_AA)
    cv2.rectangle(d, (1450, 930), (1640, 1060), 255, -1); cv2.rectangle(d, (1425, 1055), (1665, 1085), 255, -1)
    for a_, b_ in (((1470, 1085), (1430, 1750)), ((1620, 1085), (1660, 1750)), ((1465, 1120), (1640, 1330)), ((1625, 1120), (1450, 1330)), ((1450, 1350), (1655, 1560))):
        cv2.line(d, a_, b_, 255, 16, cv2.LINE_AA)
    a_ = (d / 255.0)[..., None]; sky = sky * (1 - a_) + col(12, 18, 32) * a_
    cv2.rectangle(sky, (1490, 965), (1550, 1020), (1.0, .93, .62), -1)
    # the dead, coming up from below
    walk = motion.Move("zombie walk")
    for i, (cx, top, k, tm, view) in enumerate(((420, 1225, 1.75, 1.7, 18), (1540, 1315, 1.55, .9, -22))):
        z = Person(("man", "thin man")[i], SKIN[0], TOPS[i], LOWS[1], style="crop", wear="tee")
        v = z.svg(walk.joints(tm), view=view); inner = v[v.index(">") + 1:-6]
        r = sable.raster(f'<svg xmlns="http://www.w3.org/2000/svg" width="{S}" height="{S}" viewBox="0 0 {S} {S}">'
                         f'<g transform="translate({cx} {top + 491 * k}) scale({k})">{inner}</g></svg>')
        za = r[..., 3]
        body = r[..., :3].mean(-1, keepdims=True) * col(120, 196, 164) * .9
        rim = cv2.GaussianBlur(np.clip(za - cv2.warpAffine(za, np.float32([[1, 0, 0], [0, 1, 12]]), (S, S)), 0, 1), (0, 0), 2.5)
        sky = sky * (1 - za[..., None]) + body * za[..., None] + rim[..., None] * col(120, 225, 180) * .7
        ys, xs = np.where(za > .5); y_ = ys.min(); hx = xs[ys < y_ + 40].mean()
        for dx in (-15 * k, 15 * k):
            e = (int(hx + dx), int(y_ + 40 * k))
            sky += np.exp(-((xx - e[0]) ** 2 + (yy - e[1]) ** 2) / (13 * k) ** 2)[..., None] * col(150, 255, 120) * .6
            cv2.circle(sky, e, int(6 * k), (.93, 1.0, .75), -1, cv2.LINE_AA)
    a_ = (m / 255.0)[..., None]
    img = img * (1 - a_) + sky * a_
    # the opening's stone rim and the depth of the wall
    inside = cv2.GaussianBlur(np.clip(m.astype(np.float32) / 255 - cv2.warpAffine(m, np.float32([[1, 0, 0], [0, 1, 46]]), (S, S)) / 255, 0, 1), (0, 0), 6)
    img *= 1 - inside[..., None] * .6
    cv2.polylines(img, [arch], False, (.05, .06, .10), 46, cv2.LINE_AA)
    cv2.polylines(img, [arch], False, (.25, .31, .43), 26, cv2.LINE_AA)
    for p_ in arch[1:-1:7]:
        u = p_ - (1000, 760); u = u / np.linalg.norm(u)
        cv2.line(img, tuple((p_ - u * 14).astype(int)), tuple((p_ + u * 18).astype(int)), (.05, .06, .10), 7, cv2.LINE_AA)
    B.wire(img, -40, 2040, 205, 58, 8)
    for x_, y_ in ((300, 640), (1760, 420)): B.chain(img, x_ - 90, 0, x_ - 90, y_, 36)
    for x_, y_ in ((60, 1000), (1810, 700)):                      # nights counted on the wall
        for i_ in range(4): cv2.line(img, (x_ + i_ * 34, y_), (x_ + i_ * 34 - 8, y_ + 110), (.55, .62, .74), 8, cv2.LINE_AA)
        cv2.line(img, (x_ - 22, y_ + 92), (x_ + 128, y_ + 22), (.55, .62, .74), 8, cv2.LINE_AA)
    return np.clip(img, 0, 1).astype(np.float32)


def character(face="confident"):
    svg = sable.svg(Pose(view=18, face=face, scarf=-15))
    inner = svg[svg.index(">") + 1:-6]
    inner = re.sub(r'stroke-width="([\d.]+)"', lambda g: f'stroke-width="{float(g[1]) * .66:.2f}"', inner)
    k = 5.25; hx, hy = 3.6, -491.0          # Sable's head in his own drawing
    return layer(f'<g transform="translate({440 - hx * k:.1f} {432 - hy * k:.1f}) scale({k})">{inner}</g>')


def volume(ch, body_from=.66):
    """Round the flat fills into solid forms: cool shade on the near side, warm light from the gap behind. Shapes stay exact."""
    a = ch[..., 3]; rgb = ch[..., :3]
    solid = (a > .5).astype(np.uint8)                       # the whole silhouette, so eyes and brows leave no dents
    cnt, _ = cv2.findContours(solid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(solid, cnt, -1, 1, -1)
    ink = (rgb.mean(-1) < .2).astype(np.uint8)
    lines = cv2.morphologyEx(ink, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    solid[cv2.distanceTransform(1 - lines, cv2.DIST_L2, 3) < 1] = 0        # outlines split head, scarf and body
    n_, lab, st, _ = cv2.connectedComponentsWithStats(solid, 4)
    h = np.zeros(a.shape, np.float32)
    for c in range(1, n_):
        if st[c, cv2.CC_STAT_AREA] < 3000: continue
        m = (lab == c).astype(np.uint8)
        cnt, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(m, cnt, -1, 1, -1)
        d = cv2.distanceTransform(m, cv2.DIST_L2, 5); R = d.max()
        h = np.maximum(h, np.sqrt(np.clip(d * (2 * R - d), 0, None)) * .8)
    h = cv2.GaussianBlur(h, (0, 0), 38)
    fill = ((a > .9) & (rgb.mean(-1) > .28)).astype(np.uint8)
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=5) / 128; gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=5) / 128
    n = np.dstack((-gx, -gy, np.ones_like(h))); n /= np.linalg.norm(n, axis=2, keepdims=True)
    L = np.array((-.45, -.55, .70), np.float32); L /= np.linalg.norm(L)
    lit = np.clip((n * L).sum(-1), 0, 1)[..., None]
    light = np.array((.54, .54, .56), np.float32) + lit * np.array((.52, .52, .50), np.float32)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    body = cv2.GaussianBlur(((yy > S * body_from) & (rgb.max(-1) - rgb.min(-1) < .2)).astype(np.float32), (0, 0), 2)[..., None]
    side = np.clip(n[..., 0] * 1.2 - .15, 0, 1)[..., None] * np.array((.04, .08, .14), np.float32)
    f = (cv2.GaussianBlur(fill.astype(np.float32), (0, 0), 1) * a)[..., None]
    scarf = ((rgb[..., 0] - rgb[..., 1] > .25)).astype(np.float32)[..., None]
    shaded = rgb * light + side * (1 - scarf)                              # no coloured light on the scarf: it stays its own red
    across = np.clip((xx / S - .18) / .5, 0, 1)[..., None]                  # his chest: one smooth fall of light
    chest = rgb * (1.03 - across * .18)                                  # neutral, so he stays bone white
    shaded = shaded * (1 - body) + chest * body
    ch[..., :3] = np.clip(rgb * (1 - f) + shaded * f, 0, 1)
    return ch


def mark(face="confident"):
    img = background()
    sides = ""
    bent = bar("M205 -40V70C205 190 118 250 118 420C118 590 205 660 205 790V1040") + bar("M795 -40V70C795 190 882 250 882 420C882 590 795 660 795 790V1040")
    steel = layer(sides + bent)
    g = np.random.default_rng(3).standard_normal((S // 4, S // 4)).astype(np.float32)
    g = cv2.resize(cv2.GaussianBlur(g, (0, 0), 1.6), (S, S)); g /= g.std()
    rust = np.clip(g - .4, 0, 1)[..., None]
    steel[..., :3] *= 1 + g[..., None] * .07
    steel[..., :3] = steel[..., :3] * (1 - rust * .35) + np.array((.30, .17, .10), np.float32) * rust * .35 * steel[..., 3:4]
    over(img, steel)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    glow = np.clip(1 - np.hypot(xx - .5, yy - .42) / .6, 0, 1)[..., None]
    img *= 1 + glow * np.array((.02, .05, .09), np.float32)
    ch = volume(character(face))
    cv2.circle(ch, (1192, 1513), 9, (23 / 255, 21 / 255, 26 / 255, 1.0), -1)          # a speck where three outlines meet
    a = ch[..., 3]
    shadow = cv2.GaussianBlur(cv2.warpAffine(a, np.float32([[1, 0, -22], [0, 1, 26]]), (S, S)), (0, 0), 22)[..., None] * .55
    img *= 1 - shadow
    over(img, ch)
    # warm light from the gap catching his outline, and a soft edge darkening
    rim = np.clip(a - cv2.warpAffine(a, np.float32([[1, 0, 16], [0, 1, 14]]), (S, S)), 0, 1)
    rim = (cv2.GaussianBlur(rim, (0, 0), 4) * a)[..., None]
    img += rim * np.array((.55, .75, 1.0), np.float32) * .40 * (1 - ((ch[..., 0] - ch[..., 1]) > .25))[..., None]
    low = np.clip((np.mgrid[0:S, 0:S][0] / S - .55) / .45, 0, 1)[..., None]
    img *= 1 - low * .18
    img += cv2.GaussianBlur(np.random.default_rng(7).normal(0, .022, (S, S)).astype(np.float32), (0, 0), .8)[..., None]
    return (np.clip(img, 0, 1) * 255 + .5).astype(np.uint8)


def wordmark(m):
    W, H = 3200, 900
    c = Image.new("RGB", (W, H), (13, 15, 28))
    r = 760; disc = Image.fromarray(m).resize((r, r), Image.LANCZOS)
    msk = Image.new("L", (r * 4, r * 4), 0); ImageDraw.Draw(msk).ellipse((0, 0, r * 4 - 1, r * 4 - 1), fill=255)
    c.paste(disc, (120, 70), msk.resize((r, r), Image.LANCZOS))
    d = ImageDraw.Draw(c); f = ImageFont.truetype(FONT, 520)
    x = 1040; box = f.getbbox("BREAKWIT"); y = H // 2 - (box[1] + box[3]) // 2
    d.text((x, y), "BREAK", font=f, fill=(233, 228, 218))
    d.text((x + d.textlength("BREAK", font=f) + 8, y), "WIT", font=f, fill=(201, 64, 44))
    end = x + d.textlength("BREAKWIT", font=f) + 8
    return c.crop((0, 0, int(end) + 140, H))


if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    m = mark()
    Image.fromarray(m).resize((1024, 1024), Image.LANCZOS).save(f"{out}/Breakwit logo.png")
    wordmark(m).save(f"{out}/Breakwit logo with name.png")
    # how YouTube shows it: cut to a circle, down to comment size
    sheet = Image.new("RGB", (1180, 640), (255, 255, 255)); x = 20
    for r in (600, 300, 98, 48, 32):
        msk = Image.new("L", (r * 4, r * 4), 0); ImageDraw.Draw(msk).ellipse((0, 0, r * 4 - 1, r * 4 - 1), fill=255)
        sheet.paste(Image.fromarray(m).resize((r, r), Image.LANCZOS), (x, 20), msk.resize((r, r), Image.LANCZOS)); x += r + 16
    sheet.save(f"{out}/check.png")
