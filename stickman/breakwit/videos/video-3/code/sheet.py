"""The two sheets of this film.  python sheet.py people OUT.png | place OUT.png"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.abspath(os.path.join(HERE, *[".."] * 5))]
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONTS = os.path.join(HERE, "..", "..", "video-2", "code", "fonts")
W = 2160


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


BIG, SMALL = "Anton-Regular.ttf", "ArchivoBlack-Regular.ttf"


def ground(h):
    y, x = np.mgrid[0:h, 0:W].astype("f4")
    g = .20 + .14 * np.exp(-((x - W * .55) / 900) ** 2 - ((y - h * .45) / 420) ** 2)
    return np.dstack((g * .92, g, g * 1.13))


def put(B, im, cx, by, an):
    h, w = im.shape[:2]
    x0, y0 = int(cx - an[0]), int(by - an[1])
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(B.shape[1], x0 + w), min(B.shape[0], y0 + h)
    s = im[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    B[Y0:Y1, X0:X1] = B[Y0:Y1, X0:X1] * (1 - s[..., 3:]) + s[..., :3] * s[..., 3:]


def row(C, who, name, role, views, faces, h=790):
    B, base = ground(h), h - 70
    y, x = np.mgrid[0:h, 0:W].astype("f4")
    for i, p in enumerate(views):
        cx = 560 + i * 275
        B *= (1 - np.exp(-((x - cx) / 85) ** 2 - ((y - base - 4) / 13) ** 2) * .6)[..., None]
        im, _, an, _ = C.make(who, p, 1.12)
        put(B, im, cx, base, an)
    spots = [(1430 + (i % 3) * 265, 190 + (i // 3) * 345) for i in range(len(faces))]
    for (p, _), (cx, cy) in zip(faces, spots):
        im, _, _, J = C.make(who, p, 1.65)
        hx, hy = J["head"]
        T = np.zeros((290, 245, 3), "f4") + np.array((.42, .47, .55))
        put(T, im, 122, 165, (hx, hy))
        B[int(cy) - 145:int(cy) + 145, int(cx) - 122:int(cx) + 123] = T
    I = Image.fromarray((B.clip(0, 1) * 255).astype("u1"))
    d = ImageDraw.Draw(I)
    d.text((60, 70), name, font=font(BIG, 74), fill=(240, 236, 226))
    for i, line in enumerate(role.split("|")):
        d.text((62, 185 + i * 38), line, font=font(SMALL, 23), fill=(190, 200, 214))
    for (_, lab), (cx, cy) in zip(faces, spots):
        d.text((cx, cy + 152), lab, font=font(SMALL, 20), fill=(205, 212, 224), anchor="ma")
    d.line((40, h - 3, W - 40, h - 3), fill=(70, 80, 98), width=3)
    return np.asarray(I)


def things(C, h=430):
    B = ground(h)
    items = [(C.steam(1, 3, .9) + C.cup("#2f8f8a", 1, 1), "his own cup: poisoned", 2.6, 640), (C.steam(1, 1, .9) + C.cup("#c8323c", -1, 1), "the hitman's cup", 2.6, 1010),
             (C.gun(), "the gun", 2.0, 1400), (C.case(1.0), "one million dollars", 1.5, 1840)]
    P = C.Pose()
    for svg, _, px, cx in items:
        im, _, an, _ = C.make("prop", P, px, over=svg)
        a = np.argwhere(im[..., 3] > .5)
        (y0, x0), (y1, x1) = a.min(0), a.max(0)
        put(B, im, cx, h - 95, ((x0 + x1) / 2, y1))
    I = Image.fromarray((B.clip(0, 1) * 255).astype("u1"))
    d = ImageDraw.Draw(I)
    d.text((60, 70), "THINGS", font=font(BIG, 74), fill=(240, 236, 226))
    for _, lab, _, cx in items:
        d.text((cx, h - 66), lab, font=font(SMALL, 22), fill=(205, 212, 224), anchor="ma")
    return np.asarray(I)


def people(out):
    from stickman.live import people as L
    C = L.library(HERE)
    from stickman.sable.bones import Pose as P
    hit = row(C, "hitman", "THE HITMAN", "The best in the world|Slate coat, collar up,|fedora, dark red gloves,|scar on the cheek",
              [P(face="cold"), P(view=38, face="cold"), P(view=68, face="suspicious")],
              [(P(face="cold"), "arrives"), (P(view=20, face="suspicious"), "the coffee"), (P(view=20, face="devious", mouth="smirk"), "switches the cups"),
               (P(view=20, face="laughing", mouth="a"), "laughs"), (P(view=20, face="sad"), "something is wrong"), (P(view=20, face="terrified", mouth="o"), "cannot move")])
    sab = row(C, "sable", "SABLE", "The man who paid|Approved design,|unchanged. Calm: he|has already won",
              [P(face="calm"), P(view=-38, face="serious"), P(view=-68, face="cold")],
              [(P(view=-20, face="calm"), "waiting"), (P(view=-20, face="serious"), "watches him drink"), (P(view=-20, face="sad"), "the scarf"),
               (P(view=-20, face="determined"), "six years ago"), (P(view=-20, face="cold"), "it was the only way"), (P(view=-20, face="smug"), "I poisoned mine")])
    Image.fromarray(np.vstack((hit, sab, things(C)))).save(out)


def place(out):
    import moderngl
    import film
    import place as PL
    from stickman.live import people as L
    from stickman.live.bake import Lit
    from stickman.live.fly import Plan, Stop
    from stickman.live.record import Recorder
    from stickman.live.view import View
    C = film.C
    A = Plan([Stop((.25, 1.8, 1.35), 3.05, leave=1, push=0), Stop((0, 1.6, 1.15), 2.0, leave=3, go=1, push=0), Stop((-1.9, 2.2, 1.2), 2.6, go=1, turn=-14, push=0)], 6, 1600, 900)
    c = moderngl.create_standalone_context(require=430)
    lit = Lit(c, PL.make(), np.array([A.at(x)[0] for x in np.linspace(0, 6, 12)]))
    A = Plan([Stop((.72, 1.8, 1.42), 3.5, leave=1, push=0), Stop((0, 1.6, 1.15), 2.0, leave=3, go=1, push=0), Stop((-1.9, 2.2, 1.2), 2.6, go=1, turn=-14, push=0)], 6, 1600, 900)
    v = View(c, 2160, 1216)
    v.load(lit)
    folk = L.People(HERE)

    def act(t):
        out = [film.thing(C.drops(t, k), (x, 4.6 - k * .1, -.1), 0, "rain", .5) for k, x in ((1, -.2), (2, -3.4), (3, 2.6))]
        out.append(film.thing(C.pane(t), (.1, PL.WALL + .04, PL.WIN[2]), .02, "pane"))
        for k, s in (("#c8323c", -1), ("#2f8f8a", 1)):
            out.append(film.thing(C.steam(t, s + 2, .9) + f'<g transform="scale(.92)">{C.cup(k, s, 1)}</g>', (s * .155, 1.42, PL.TABLE), .34))
        return out
    r = Recorder(v, lit, A, folk, act, film.look, [], os.path.join(FONTS, SMALL))
    f = [r.frame(x) for x in (.5, 2.5, 5)]
    folk.close()
    half = [cv2.resize(x, (1080, 608), interpolation=cv2.INTER_AREA) for x in f[1:]]
    half[1][:, :4] = 12
    I = Image.fromarray(np.vstack((f[0], np.full((8, W, 3), 12, np.uint8), np.hstack(half))))
    I.save(out)


if __name__ == "__main__":
    dict(people=people, place=place)[sys.argv[1]](sys.argv[2])
