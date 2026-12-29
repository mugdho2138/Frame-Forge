"""Things that make a room look used, ready to put into any Place. All of them face the camera side (y smaller).

    a = Atlas(p, FONT)            one picture shared by every number, dial, stamp and note of the place
    deposit_boxes(p, a, ...)      numbered lockers with key holes and hinges
    vault_door(p, a, ...)         round door with bolts, wheel, two number dials and a weight plate
    gold_stack(p, a, ...)         cast bars with stamps, laid crosswise on a pallet
    cash_trolley(p, a, ...)       trays full of banded notes
    a.done()                      last, once
"""
import math

import numpy as np

INK, PAPER = (20, 20, 24, 255), (255, 255, 255, 255)


class Atlas:
    """Many small pictures on one sheet. put() draws one the first time it is asked for, face() hangs it on a wall."""

    def __init__(self, p, font, size=2048):
        from PIL import Image
        self.p, self.font, self.size, self.at, self.x, self.y, self.row = p, font, size, {}, 0, 0, 0
        self.im = Image.new("RGBA", (size, size), (255, 255, 255, 0))
        self.data = np.zeros((size, size, 4), np.uint8)
        self.index = p.picture(self.data)

    def ft(self, px):
        from PIL import ImageFont
        return ImageFont.truetype(self.font, px)

    def put(self, name, w, h, draw):
        from PIL import Image, ImageDraw
        if name not in self.at:
            if self.x + w > self.size:
                self.x, self.y, self.row = 0, self.y + self.row + 6, 0
            if self.y + h > self.size:
                raise ValueError(f"the sheet is full, no room for {name}")
            im = Image.new("RGBA", (w, h), (255, 255, 255, 0))
            draw(ImageDraw.Draw(im), w, h)
            self.im.paste(im, (self.x, self.y))
            self.at[name] = (self.x + 1, self.y + 1, self.x + w - 1, self.y + h - 1)
            self.x, self.row = self.x + w + 6, max(self.row, h)
        return name

    def text(self, s, px=96, fill=PAPER):
        f = self.ft(px)
        b = f.getbbox(s)
        return self.put(f"{s}|{px}|{fill}", b[2] - b[0] + 12, b[3] - b[1] + 12, lambda d, w, h: d.text((6 - b[0], 6 - b[1]), s, font=f, fill=fill))

    def ratio(self, name):
        a = self.at[name]
        return (a[2] - a[0]) / (a[3] - a[1])

    def ink(self, col, rough=.6, metal=0):
        """A material that prints the sheet in this colour."""
        n = f"sheet{self.index}{col}{rough}{metal}"
        return self.p.names.get(n) if n in self.p.names else self.p.mat(n, col, rough, metal, kind=4, picture=self.index)

    def uv(self, name):
        x0, y0, x1, y1 = np.array(self.at[name]) / self.size
        return (x0, y0), (x1, y0), (x1, y1), (x0, y1)

    def quad(self, corners, name, m):
        self.p.quad(*corners, m, self.uv(name))

    def face(self, name, x, y, z, h, m, w=None, rz=0.0):
        """Hang it upright with its middle at x, z; h tall; rz turns the wall it hangs on."""
        w = h * self.ratio(name) if w is None else w
        c, s = math.cos(rz) * w / 2, math.sin(rz) * w / 2
        self.quad([(x - c, y - s, z + h / 2), (x + c, y + s, z + h / 2), (x + c, y + s, z - h / 2), (x - c, y - s, z - h / 2)], name, m)

    def done(self):
        self.data[:] = np.asarray(self.im)


def _palette(p):
    m = p.mat
    if "v_steel0" in p.names:
        return
    for k, c in enumerate(((.43, .44, .46), (.36, .375, .40), (.48, .48, .48))):                  # no two lockers from quite the same sheet
        m(f"v_steel{k}", c, .33 + .04 * k, 1, bump=((34, .05, .002),), extra=(.7, .55, .30, .55))
    m("v_door", (.40, .42, .45), .30, 1, extra=(.5, .45, .35, .35))
    m("v_plate", (.24, .26, .29), .36, 1, extra=(.7, .5, .35, .5))
    m("v_iron", (.055, .060, .068), .50, .7, bump=((40, .10, .003),), extra=(.8, .5, .2, 0))
    m("v_chrome", (.72, .73, .75), .16, 1, extra=(0, .2, .25, 0))
    m("v_brass", (.86, .60, .26), .24, 1, extra=(.4, .45, .35, 0))
    m("v_gold", (1.0, .70, .24), .21, 1, bump=((26, .10, .004), (90, .05, .001)), extra=(.55, .07, .40, 0))
    m("v_gold2", (1.0, .66, .20), .27, 1, bump=((22, .14, .004), (90, .05, .001)), extra=(.55, .12, .45, 0))
    m("v_cream", (.72, .69, .60), .45, extra=(.3, .5, .2, 0))
    m("v_hole", (.006, .006, .007), .6)
    m("v_note", (.47, .53, .43), .85, extra=(0, .25, 0, 1.0))
    m("v_band0", (.62, .50, .22), .7), m("v_band1", (.50, .16, .12), .7), m("v_band2", (.16, .28, .48), .7)
    m("v_wood", (.27, .165, .085), .62, bump=((20, .3, .005),), col2=(.14, .08, .042), vscale=6, extra=(.3, .5, .2, .8))
    m("v_rubber", (.03, .03, .032), .7)


FRONT = (math.pi / 2, 0, 0)


def deposit_boxes(p, a, x0, z0, cols, rows, y, w=.30, h=.20, first=1, step=1, skip=lambda x, z: False, seed=1):
    """Lockers on the wall at y, counted from the top left. A few stand a little proud, one key is still in its lock. Returns the next number."""
    _palette(p)
    R, n, black = np.random.default_rng(seed), first, a.ink((.03, .03, .035), .5)
    gap = .010
    p.B(x0 - .03, y + .012, z0 - .03, x0 + cols * (w + gap) + .02, y + .06, z0 + rows * (h + gap) + .02, "v_iron", .004)
    keyed = int(R.integers(cols * rows))
    for j in reversed(range(rows)):
        for i in range(cols):
            x, z = x0 + i * (w + gap), z0 + j * (h + gap)
            if skip(x + w / 2, z + h / 2):
                continue
            out = y - .012 - (.010 if R.random() < .08 else .003 * R.random())
            k = int(R.integers(3))
            p.B(x, out, z, x + w, y + .02, z + h, f"v_steel{k}", .006)
            p.B(x + .016, out - .006, z + .016, x + w - .016, out + .004, z + h - .016, f"v_steel{(k + 1) % 3 if R.random() < .3 else k}", .005)
            f = out - .006
            p.B(x + .034, f - .004, z + h / 2 - .043, x + .150, f + .002, z + h / 2 + .043, "v_cream", .003)            # number plate
            a.face(a.text(str(n)), x + .092, f - .0052, z + h / 2, .062, black)
            for q in (0, 1):                                                                                          # two keys open it
                c = (x + w * .73, f - .004, z + h * (.66 - .32 * q))
                p.cyl(c, .019, .010, "v_brass", FRONT, seg=16)
                p.B(c[0] - .0028, c[1] - .0060, c[2] - .010, c[0] + .0028, c[1] - .004, c[2] + .008, "v_hole", 0)
            for q in (.22, .78):
                p.cyl((x + .007, out - .004, z + h * q), .006, .034, "v_chrome", seg=8)
            if n - first == keyed * step:
                c = (x + w * .73, f - .02, z + h * .34)
                p.B(c[0] - .002, c[1] - .03, c[2] - .004, c[0] + .002, c[1] + .012, c[2] + .004, "v_chrome", 0)
                p.T([(c[0], c[1] - .03 + .014 * math.cos(t) - .012, c[2] + .014 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 13)], .003, "v_brass")
            n += step
    return n


def _dial(d, w, h):
    from PIL import ImageFont
    f, c = ImageFont.truetype(_dial.font, int(w * .105)), w / 2
    d.ellipse((2, 2, w - 2, h - 2), fill=(16, 16, 18, 255), outline=(200, 200, 200, 255), width=5)
    for k in range(100):
        t, r = k * math.pi / 50, (.36 if k % 10 == 0 else .40 if k % 5 == 0 else .425)
        d.line([(c + w * r * math.sin(t), c - w * r * math.cos(t)), (c + w * .455 * math.sin(t), c - w * .455 * math.cos(t))], fill=(255, 255, 255, 255), width=4 if k % 10 == 0 else 2)
    for k in range(10):
        t = k * math.pi / 5
        d.text((c + w * .29 * math.sin(t), c - w * .29 * math.cos(t)), str(k * 10), font=f, fill=(255, 255, 255, 255), anchor="mm")


def vault_door(p, a, c, r=.86, plate="10 TON"):
    """Round door on the wall behind c = (x, y of the wall, z)."""
    _palette(p)
    x, y, z = c
    at = lambda q, t, yy: (x + q * math.cos(t), yy, z + q * math.sin(t))
    ring = lambda q, yy, n=73: [at(q, t, yy) for t in np.linspace(0, 2 * math.pi, n)]
    disc = lambda q, y0, y1, m: p.cyl((x, (y0 + y1) / 2, z), q, y0 - y1, m, FRONT)
    disc(r * 1.13, y, y - .05, "v_iron"), disc(r * 1.05, y - .04, y - .10, "v_plate"), disc(r * .93, y - .09, y - .17, "v_door")
    disc(r * .74, y - .16, y - .205, "v_plate"), disc(r * .30, y - .20, y - .235, "v_door")
    p.T(ring(r * 1.09, y - .055), .020, "v_chrome"), p.T(ring(r * .93, y - .168), .012, "v_chrome"), p.T(ring(r * .74, y - .205), .013, "v_brass")
    for k in range(36):                                                                                               # rivets in the frame
        p.ball(at(r * 1.09 if k % 3 else r * 1.0, k * math.pi / 18, y - (.075 if k % 3 else .10)), .011, "v_chrome", nu=8, nv=5)
    for k in range(16):                                                                                               # the bolts that hold it shut
        t = (k + .5) * math.pi / 8
        rot = (0, math.pi / 2 - t, 0)
        p.cyl(at(r * .86, t, y - .20), .027, r * .20, "v_chrome", rot, seg=16)
        p.cyl(at(r * .80, t, y - .20), .036, r * .05, "v_brass", rot, seg=16)
        p.cyl(at(r * .915, t, y - .20), .036, r * .03, "v_plate", rot, seg=16)
    for k in range(8):                                                                                                # rods from the wheel to the ring
        t = (k + .5) * math.pi / 4
        p.T([at(r * .28, t, y - .222), at(r * .70, t, y - .222)], .011, "v_chrome")
        p.cyl(at(r * .52, t, y - .222), .020, .05, "v_brass", (0, math.pi / 2 - t, 0), seg=12)
    R = r * .27                                                                                                       # the wheel
    p.cyl((x, y - .30, z), .030, .16, "v_chrome", FRONT, seg=20), p.cyl((x, y - .375, z), .055, .03, "v_brass", FRONT, seg=24)
    p.T(ring(R, y - .37, 49), .015, "v_brass", res=6)
    for k in range(5):
        t = k * 2 * math.pi / 5 + .35
        p.T([at(.04, t, y - .372), at(R + .085, t, y - .372)], .010, "v_brass")
        p.ball(at(R + .095, t, y - .372), .021, "v_brass", nu=12, nv=8)
    _dial.font = a.font
    a.put("dial", 300, 300, _dial)
    ink = a.ink((.95, .93, .86), .35)
    for s in (-1, 1):                                                                                                 # number locks, left and right of the wheel
        o = (x + s * r * .50, y, z + r * .02)
        p.cyl((o[0], y - .225, o[2]), .118, .05, "v_brass", FRONT, seg=40)
        a.face("dial", o[0], y - .2515, o[2], .215, ink)
        p.cyl((o[0], y - .275, o[2]), .036, .05, "v_chrome", FRONT, seg=24), p.cyl((o[0], y - .303, o[2]), .030, .012, "v_brass", FRONT, seg=24)
        p.B(o[0] - .006, y - .262, o[2] + .108, o[0] + .006, y - .25, o[2] + .135, "v_chrome", 0)
    w = r * .52                                                                                                       # what it weighs
    p.B(x - w / 2, y - .222, z - r * .60, x + w / 2, y - .20, z - r * .42, "v_brass", .005)
    a.face(a.text(plate, 110), x, y - .2235, z - r * .51, r * .125, a.ink((.05, .035, .02), .5))
    for s in (-1, 1):
        p.ball((x + s * (w / 2 - .02), y - .222, z - r * .51), .008, "v_iron", nu=8, nv=5)
    hx = x + r * 1.17                                                                                                 # hinge
    for s in (-1, 1):
        p.B(x + r * .80, y - .15, z + s * r * .42 - .06, hx + .05, y - .09, z + s * r * .42 + .06, "v_plate", .008)
        p.cyl((hx, y - .13, z + s * r * .42), .055, .20, "v_door", seg=24)
        for q in (-1, 1):
            p.cyl((hx, y - .13, z + s * r * .42 + q * .108), .060, .018, "v_brass", seg=24)


def _stamp(d, w, h):
    from PIL import ImageFont
    f = lambda px: ImageFont.truetype(_stamp.font, px)
    d.rounded_rectangle((6, 6, w - 6, h - 6), 16, outline=PAPER, width=6)
    d.text((w / 2, h * .32), "FINE GOLD", font=f(int(h * .36)), fill=PAPER, anchor="mm")
    d.text((w / 2, h * .72), "999.9", font=f(int(h * .36)), fill=PAPER, anchor="mm")


def gold_stack(p, a, x, y, z, layers=11, nx=3, ny=4, bar=(.27, .105, .058), seed=2):
    """Cast bars on a pallet, every other layer laid crosswise, the last ones left unfinished. Only bars that can be seen are built."""
    _palette(p)
    R, (L, W, H) = np.random.default_rng(seed), bar
    X, Y = nx * L, ny * W
    m0 = a.ink((.36, .20, .05), .42, 1)
    _stamp.font = a.font
    a.put("stamp", 330, 130, _stamp)
    for q in (-.42, 0, .42):
        p.B(x + q * X - .045, y - Y / 2 - .03, z, x + q * X + .045, y + Y / 2 + .03, z + .085, "v_wood", .005)
    for q in np.linspace(-.5, .5, 5):
        p.B(x - X / 2 - .03, y + q * (Y - .07) - .045, z + .085, x + X / 2 + .03, y + q * (Y - .07) + .045, z + .108, "v_wood", .005)
    z += .109
    cross = max(1, int(round(X / W)))
    rows = max(1, int(round(Y / L)))
    for k in range(layers):
        along = k % 2 == 0
        n, d = (nx, ny) if along else (cross, rows)
        sx, sy = X / n, Y / d
        size = (L - .006, W - .005, H) if along else (min(W, sx) - .005, min(L, sy) - .006, H)
        for i in range(n):
            for j in range(d):
                top = k >= layers - 2
                if j and 0 < i < n - 1 and not top:
                    continue
                if k == layers - 1 and (i + .5) / n > .67 or k == layers - 2 and (i + .5) / n > .86:
                    continue                                                                                          # someone is still counting
                c = (x - X / 2 + (i + .5) * sx + R.normal(0, .0015), y - Y / 2 + (j + .5) * sy + R.normal(0, .002), z + k * H)
                rz = R.normal(0, .010)
                p.ingot(c, size, "v_gold" if R.random() < .7 else "v_gold2", taper=.011, rz=rz, b=.007)
                if j == 0 and along:                                                                                  # its mark on the side you see
                    g = c[1] - size[1] / 2
                    lo, hi, t = .008, H - .010, .011 / H
                    w2 = (hi - lo) * a.ratio("stamp") / 2
                    e = lambda zz: g + t * zz - .0009
                    a.quad([(c[0] - w2, e(hi) - w2 * math.sin(rz), c[2] + hi), (c[0] + w2, e(hi) + w2 * math.sin(rz), c[2] + hi), (c[0] + w2, e(lo) + w2 * math.sin(rz), c[2] + lo), (c[0] - w2, e(lo) - w2 * math.sin(rz), c[2] + lo)], "stamp", m0)
    return z + layers * H


def _note(d, w, h):
    from PIL import ImageFont
    f = ImageFont.truetype(_note.font, int(h * .44))
    d.rectangle((0, 0, w, h), fill=(206, 214, 190, 255))
    d.rectangle((8, 8, w - 8, h - 8), outline=(74, 104, 78, 255), width=5)
    for k in range(0, w, 9):
        d.line([(k, 16), (k + 30, h - 16)], fill=(180, 196, 168, 255), width=2)
    d.ellipse((w * .36, h * .14, w * .64, h * .86), fill=(150, 174, 146, 255), outline=(74, 104, 78, 255), width=4)
    d.text((w * .19, h / 2), "100", font=f, fill=(48, 80, 56, 255), anchor="mm"), d.text((w * .81, h / 2), "100", font=f, fill=(48, 80, 56, 255), anchor="mm")


def _edges(d, w, h):
    R = np.random.default_rng(3)
    for k in range(h):
        g = int(150 + 80 * R.random())
        d.line([(0, k), (w, k)], fill=(g, g + 6, g - 14, 255))


def cash(p, a, x, y, z, R, w=.165, d=.075, h=.040):
    """One brick of notes with a paper band."""
    _palette(p)
    _note.font = a.font
    a.put("note", 330, 150, _note), a.put("edges", 256, 40, _edges)
    m, x, y = a.ink((1, 1, 1), .8), x + R.normal(0, .003), y + R.normal(0, .004)
    p.B(x - w / 2, y - d / 2, z, x + w / 2, y + d / 2, z + h, "v_note", .002)
    a.face("edges", x, y - d / 2 - .0007, z + h / 2, h * .96, m, w * .99)
    a.quad([(x - w / 2, y + d / 2, z + h + .0007), (x + w / 2, y + d / 2, z + h + .0007), (x + w / 2, y - d / 2, z + h + .0007), (x - w / 2, y - d / 2, z + h + .0007)], "note", m)
    p.B(x - .016, y - d / 2 - .0018, z - .0004, x + .016, y + d / 2 + .0018, z + h + .0018, f"v_band{int(R.integers(3))}", .001)


def cash_trolley(p, a, x, y, z, w=.78, d=.42, trays=(.16, .47, .78), seed=4):
    """A steel trolley: every tray has a lip and is full of banded notes, the top one heaped."""
    _palette(p)
    R = np.random.default_rng(seed)
    top = trays[-1] + .20
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.T([(x + sx * w / 2, y + sy * d / 2, z + .10), (x + sx * w / 2, y + sy * d / 2, z + top)], .011, "v_chrome")
            p.cyl((x + sx * w / 2, y + sy * d / 2, z + .045), .045, .028, "v_rubber", FRONT, seg=20), p.cyl((x + sx * w / 2, y + sy * d / 2 - .001, z + .045), .020, .034, "v_chrome", FRONT, seg=12)
            p.B(x + sx * w / 2 - .016, y + sy * d / 2 - .022, z + .05, x + sx * w / 2 + .016, y + sy * d / 2 + .022, z + .11, "v_plate", .004)
        p.T([(x + sx * w / 2, y - d / 2, z + top), (x + sx * w / 2, y + d / 2, z + top)], .011, "v_chrome")
    for k, t in enumerate(trays):
        zz = z + t
        p.B(x - w / 2, y - d / 2, zz - .012, x + w / 2, y + d / 2, zz, "v_steel0", .004)
        for sy in (-1, 1):
            p.B(x - w / 2, y + sy * d / 2 - .004, zz - .012, x + w / 2, y + sy * d / 2 + .004, zz + .034, "v_steel1", .003)
        for sx in (-1, 1):
            p.B(x + sx * w / 2 - .004, y - d / 2, zz - .012, x + sx * w / 2 + .004, y + d / 2, zz + .034, "v_steel1", .003)
        n, last = int((w - .03) / .175), k == len(trays) - 1
        for i in range(n):
            cx = x + (i - (n - 1) / 2) * .175
            for j in range(3):
                high = (3 if j else 2) if not last else int(R.integers(2, 5)) - (j == 0)
                for q in range(high):
                    if q < high - 1 and j:
                        continue                                                                                      # hidden behind the row in front
                    cash(p, a, cx, y - d / 2 + .065 + j * .115, zz + .001 + q * .042, R)


def eye_in_the_corner(p, at, to=(0, -1, -.5)):
    """A small guard camera hanging from the ceiling."""
    _palette(p)
    x, y, z = at
    p.cyl((x, y, z - .01), .045, .02, "v_iron", seg=20), p.T([(x, y, z), (x, y, z - .11)], .012, "v_iron")
    p.B(x - .042, y - .16, z - .19, x + .042, y + .06, z - .11, "v_cream", .008)
    p.cyl((x, y - .168, z - .15), .030, .02, "v_hole", FRONT, seg=20), p.cyl((x, y - .176, z - .15), .016, .012, "v_chrome", FRONT, seg=14)
    p.mat("v_red", (1, .1, .05), emit=(1, .06, .03), strength=6)
    p.ball((x + .028, y - .165, z - .125), .005, "v_red", nu=8, nv=5)
