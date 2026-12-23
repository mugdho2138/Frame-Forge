"""The cutaway house of "Panchta nam": six homes, one stair, one street. Rooms are lit by baked lamps with soft shadows."""
from dataclasses import replace
from math import sin, cos, pi, hypot
import numpy as np
from PIL import Image
import cairocffi as cr
from stickman import dhaka, stick, geom
from stickman.geom import Shape, mat, ATLAS, GLASS, lin
from stickman.lettering import letters
from stickman.render import Set, NIGHT
import cast

W, H, D = 3.4, 2.78, 3.1  # one room
FL = (0.32, 3.32, 6.32)  # floor levels
CX = (-1.8, 1.8)
WHERE = dict(chor=(CX[0], FL[2]), rakib=(CX[1], FL[2]), nusrat=(CX[1], FL[1]), tanvir=(CX[0], FL[1]), mim=(CX[0], FL[0]), sadia=(CX[1], FL[0]), stair=(-4.75, FL[2]))
SW = 2.3  # stair width
RGB = stick._rgb
MOOD = replace(NIGHT, sun=(-0.35, 0.62, 0.70), sun_color=(0.30, 0.40, 0.78), sky_color=(0.20, 0.25, 0.50), bounce=(0.13, 0.11, 0.17), fog=(0.13, 0.14, 0.30), fog_density=0.0045, exposure=1.0,
               sky_horizon=(0.62, 0.36, 0.42), sky_zenith=(0.07, 0.09, 0.28), sky_glow=(0.18, 0.10, 0.10), cloud=0.5, cloud_lit=(0.62, 0.42, 0.55), cloud_shade=(0.20, 0.17, 0.36),
               card_sun=(0.97, 0.96, 1.0), card_shade=(0.95, 0.93, 0.95), glow=1.0, bloom=0.55, saturation=1.12)


# ---- drawn pictures ----------------------------------------------------------------------------------------------
def canvas(w, h, bg="ffffff"):
    s = cr.ImageSurface(cr.FORMAT_ARGB32, w, h); k = cr.Context(s)
    k.set_source_rgb(*RGB(bg)); k.paint()
    return s, k


def pil(s):
    s.flush(); a = np.frombuffer(s.get_data(), "u1").reshape(s.get_height(), s.get_width(), 4)
    return Image.fromarray(a[:, :, [2, 1, 0, 3]].copy(), "RGBA")


def write(im, text, box, c="201a1c", plain=False, size=90):
    m = letters(text, size, plain); x, y, w, h = box
    q = min(w / m.width, h / m.height); m = m.resize((max(1, int(m.width * q)), max(1, int(m.height * q))), Image.LANCZOS)
    im.paste(tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)), (int(x + (w - m.width) / 2), int(y + (h - m.height) / 2)), m)


def note(lines, bg="fff3a8", c="2a2430", w=260, h=260, red=()):
    s, k = canvas(w, h, bg); im = pil(s); n = len(lines)
    for i, t in enumerate(lines):
        write(im, t, (18, 12 + i * (h - 24) / n, w - 36, (h - 24) / n - 6), "c8262a" if i in red else c)
    return im


def portrait(who, name, bg):
    s, k = canvas(220, 270, "f7f2e6"); im = pil(s)
    a = Image.fromarray(stick.draw(stick.CAST[who], stick.Pose(turn=0.05, mouth="smile"), 760))
    y = np.flatnonzero(np.array(a)[:, :, 3].max(1))[0]
    a = a.crop((a.width // 2 - 100, y - 14, a.width // 2 + 100, y + 186))
    b = Image.new("RGBA", (200, 200), (*[int(bg[i:i + 2], 16) for i in (0, 2, 4)], 255)); al = np.array(a).astype(float)
    b = Image.fromarray((np.array(b) * (1 - al[:, :, 3:] / 255) + al).clip(0, 255).astype("u1")); im.paste(b, (10, 10)); write(im, name, (14, 216, 192, 46), "c8262a")
    return im.convert("RGBA")


def tv():
    s, k = canvas(512, 300, "3aa34f")
    for i in range(8):
        k.rectangle(i * 64, 90, 32, 210); k.set_source_rgba(1, 1, 1, 0.07); k.fill()
    k.rectangle(0, 0, 512, 92); k.set_source_rgb(*RGB("27406e")); k.fill()
    r = np.random.default_rng(2)
    for i in range(420):
        k.arc(r.uniform(0, 512), r.uniform(8, 86), 4.5, 0, 7); k.set_source_rgb(*RGB(r.choice(["e84a4a", "f4d35e", "ffffff", "4aa3e8", "e88a3a"]))); k.fill()
    k.move_to(215, 300); k.line_to(240, 110); k.line_to(272, 110); k.line_to(297, 300); k.close_path(); k.set_source_rgb(*RGB("d9b981")); k.fill()
    for x, y, q, c in ((250, 122, 0.55, "f4d35e"), (255, 205, 1.15, "2f6fd0")):  # bowler and batter
        k.set_line_width(7 * q); k.set_source_rgb(0.12, 0.08, 0.08)
        for dx in (-9, 9):
            k.move_to(x, y + 28 * q); k.line_to(x + dx * q, y + 60 * q); k.stroke()
        k.rectangle(x - 11 * q, y - 6 * q, 22 * q, 36 * q); k.set_source_rgb(*RGB(c)); k.fill_preserve(); k.set_source_rgb(0.12, 0.08, 0.08); k.set_line_width(3 * q); k.stroke()
        k.arc(x, y - 17 * q, 13 * q, 0, 7); k.set_source_rgb(*RGB("f3d2ac")); k.fill_preserve(); k.set_source_rgb(0.12, 0.08, 0.08); k.stroke()
        k.set_line_width(6 * q); k.move_to(x + 10 * q, y + 4 * q); k.line_to(x + 34 * q, y - 16 * q); k.stroke()
    k.rectangle(0, 262, 512, 38); k.set_source_rgb(*RGB("16213a")); k.fill()
    im = pil(s); write(im, "শেষ বল · দরকার ৬ রান", (20, 266, 330, 30), "ffd94a"); write(im, "LIVE", (430, 12, 66, 24), "ff4a4a"); return im


def screen_map():
    s, k = canvas(420, 270, "0c2230")
    k.set_line_width(1.5)
    for i in range(12):
        k.set_source_rgba(0.3, 0.9, 0.8, 0.22); k.move_to(i * 38, 0); k.line_to(i * 38 + 30, 270); k.stroke(); k.move_to(0, i * 26); k.line_to(420, i * 26 - 24); k.stroke()
    k.set_line_width(8); k.set_source_rgba(0.35, 0.7, 0.85, 0.6); k.move_to(0, 190); k.curve_to(120, 120, 230, 250, 420, 90); k.stroke()
    for q in (18, 38, 60):
        k.arc(262, 122, q, 0, 7); k.set_line_width(4); k.set_source_rgba(1, 0.25, 0.25, 1.2 - q / 60); k.stroke()
    k.arc(262, 122, 10, 0, 7); k.set_source_rgb(1, 0.25, 0.25); k.fill()
    im = pil(s); write(im, "কল ট্রেস হচ্ছে… ৯৮%", (16, 10, 250, 34), "7dffd9"); write(im, "৩য় তলা", (286, 100, 110, 34), "ffffff"); return im


def screen_chat():
    s, k = canvas(300, 200, "101820"); im = pil(s)
    for i, (t, c) in enumerate((("টার্গেট: ৫ জন", "ff5a4a"), ("রাকিব — কোড দিছে!", "7dff9a"), ("নুসরাত — পোস্ট দিতেছে", "ffd94a"), ("তানভীর — ১৩ টাকা", "ffd94a"), ("মিম — ঘুমায়", "9fd0ff"))):
        write(im, t, (14, 10 + i * 37, 260, 28), c)
    return im


def rug(a, b, c):
    s, k = canvas(420, 300, a)
    for i, q in enumerate((14, 34, 46)):
        k.rectangle(q, q, 420 - 2 * q, 300 - 2 * q); k.set_source_rgb(*RGB((b, c, a)[i])); k.fill()
    for i in range(7):
        for j in range(4):
            x, y = 78 + i * 44, 80 + j * 47
            k.move_to(x, y - 15); k.line_to(x + 15, y); k.line_to(x, y + 15); k.line_to(x - 15, y); k.close_path(); k.set_source_rgb(*RGB((b, c)[(i + j) % 2])); k.fill()
    return pil(s)


def poster(kind):
    s, k = canvas(240, 330, dict(guitar="e85d3a", heart="ffd1e0", moon="2a2f6a", sun="f7d774", tea="fff0d0", city="8fd0d8")[kind])
    cx, cy = 120, 140
    if kind == "guitar":
        k.arc(cx, 60 + 90, 78, 0, 7); k.set_source_rgb(*RGB("ffd94a")); k.fill(); k.set_line_width(18); k.move_to(70, 250); k.line_to(175, 60); k.set_source_rgb(*RGB("3a201a")); k.stroke()
        for x, y, r in ((82, 222, 42), (104, 184, 30)):
            k.arc(x, y, r, 0, 7); k.set_source_rgb(*RGB("8a3b20")); k.fill()
        k.arc(94, 205, 12, 0, 7); k.set_source_rgb(0.1, 0.05, 0.05); k.fill()
    elif kind == "heart":
        k.move_to(120, 225); k.curve_to(-10, 130, 60, 50, 120, 115); k.curve_to(180, 50, 250, 130, 120, 225); k.set_source_rgb(*RGB("e8366f")); k.fill()
    elif kind == "moon":
        k.arc(125, 130, 62, 0, 7); k.set_source_rgb(*RGB("fff0b0")); k.fill(); k.arc(152, 112, 54, 0, 7); k.set_source_rgb(*RGB("2a2f6a")); k.fill()
        for i in range(24):
            k.arc((i * 71) % 236, (i * 97) % 300, 2 + i % 3, 0, 7); k.set_source_rgb(1, 1, 0.85); k.fill()
    elif kind == "sun":
        for i in range(12):
            k.save(); k.translate(cx, cy); k.rotate(i * pi / 6); k.rectangle(-7, 66, 14, 34); k.set_source_rgb(*RGB("e8693a")); k.fill(); k.restore()
        k.arc(cx, cy, 56, 0, 7); k.set_source_rgb(*RGB("e8693a")); k.fill()
    elif kind == "tea":
        k.move_to(60, 120); k.line_to(180, 120); k.line_to(162, 230); k.line_to(78, 230); k.close_path(); k.set_source_rgb(*RGB("b5622a")); k.fill()
        k.set_line_width(12); k.arc(184, 165, 24, -1.6, 1.6); k.stroke()
        for x in (92, 120, 148):
            k.set_line_width(7); k.move_to(x, 104); k.curve_to(x - 18, 84, x + 18, 68, x, 46); k.set_source_rgba(0.55, 0.3, 0.2, 0.5); k.stroke()
    else:
        r = np.random.default_rng(1)
        for i in range(9):
            h = r.uniform(60, 190); k.rectangle(i * 28 - 6, 260 - h, 26, h); k.set_source_rgb(*RGB(("2f6f7a", "e8a23a", "d8554a")[i % 3])); k.fill()
        k.rectangle(0, 258, 240, 80); k.set_source_rgb(*RGB("2a4a55")); k.fill()
    im = pil(s); write(im, dict(guitar="ব্যান্ড শো", heart="আমি সেরা", moon="ঘুমই জীবন", sun="শুভ সকাল", tea="চা আগে", city="প্রিয় ঢাকা")[kind], (20, 272, 200, 42), "fff6e0" if kind in ("guitar", "moon", "city") else "7a2430")
    return im


def windows(seed, w=384, h=768):
    s, k = canvas(w, h, "1a1a33"); r = np.random.default_rng(seed)
    for y in range(12, h - 12, 27):
        for x in range(10, w - 12, 24):
            q = r.random()
            k.rectangle(x, y, 11, 14); k.set_source_rgb(*RGB("ffd98a" if q < 0.28 else "ffb35a" if q < 0.4 else "9fc8ff" if q < 0.46 else "2a2c4c")); k.fill()
    return pil(s)


class House(dhaka.Lane):
    def __init__(self):
        super().__init__(7, "bn")
        self.lights = []  # (world position, colour, power, room box)
        self.base = np.eye(4)
        s = self.s; at = Shape.at
        s.at = lambda m=None: at(s, self.base if m is None else self.base @ m)
        self.room = None

    def place(self, m):
        self.base = m; self.s.at()

    # ---- small things, in the coordinates of the room -----------------------------------------------------------
    def pic(self, im, a, u, v, glow=0.0, step=0.6, frame=None, z=0.02):
        """A drawn picture with corner a. frame gives it wooden edges."""
        self.s.quad(a, u, v, "ffffff" if glow > 0.5 else "dcdad6", ATLAS, uv=self.a.put(im) if not isinstance(im, tuple) else im, glow=glow, step=step)
        if frame:
            a, u, v = map(np.asarray, (a, u, v)); t = 0.045
            for p, q in ((a, u), (a + v, u)):
                self.s.box(p + q / 2, (abs(q[0]) + t, t, 0.05), frame, "wood", step=1)
            for p in (a, a + u):
                self.s.box(p + v / 2, (t, abs(v[1]) + t, 0.05), frame, "wood", step=1)

    def soft(self, p, d, c, e=0.45, layer="cloth", n=20, **kw):
        """A cushion: a box with full, round edges."""
        f = lambda x: np.sign(x) * np.abs(x) ** e
        a = np.linspace(-pi / 2, pi / 2, n // 2 + 1); b = np.arange(n) * 2 * pi / n
        A, B = np.meshgrid(a, b, indexing="ij")
        q = np.stack([f(np.cos(A)) * f(np.cos(B)), f(np.sin(A)), f(np.cos(A)) * f(np.sin(B))], 2) * np.asarray(d) / 2 + np.asarray(p, float)
        self.s.grid(q, c, layer, closed=True, tile=0.8, **kw)

    def cyl(self, p, r, h, c, n=14, layer="plain", **kw):
        self.s.lathe([(0.001, 0), (r, 0), (r, h), (0.001, h)], c, layer, n=n, p=p, **kw)

    def legs(self, x, y, z, w, d, h, c, t=0.05):
        for i in (-1, 1):
            for j in (-1, 1):
                self.s.box((x + i * (w / 2 - t), y + h / 2, z + j * (d / 2 - t)), (t, h, t), c, "wood")

    def table(self, x, z, w, d, h, c):
        self.s.box((x, h - 0.025, z), (w, 0.05, d), c, "wood", step=0.25, tile=1.2); self.legs(x, 0, z, w, d, h - 0.05, c)

    def light(self, p, c, k, r=0.12):
        m = self.base @ np.array([*p, 1.0])
        c = lin(c); self.lights.append((m[:3], 0.45 * c + 0.55 * c.mean(), k, r))

    def bulb(self, x, z, drop, c="ffe2a8", k=3.2, y=H, shade=None):
        s = self.s
        s.tube([(x, y, z), (x, y - drop, z)], 0.008, "1c1a1a", n=4); s.lathe([(0.02, 0.05), (0.03, 0), (0.055, -0.06), (0.05, -0.11), (0.001, -0.135)], c, n=12, p=(x, y - drop, z), glow=5)
        s.lathe([(0.03, 0.09), (0.032, 0.02), (0.001, 0.09)], "2a2624", n=10, p=(x, y - drop, z))
        if shade:
            q = [[(x + r * cos(t), y - drop + h, z + r * sin(t)) for t in np.linspace(0, 2 * pi, 25)[:-1]] for r, h in ((0.05, 0.10), (0.12, 0.06), (0.24, -0.08))]
            s.grid(q, shade, "cloth", closed=True, glow=0.35)
        self.light((x, y - drop - 0.20, z), c, k)

    def books(self, x, y, z, w, seed, h=0.24):
        r = np.random.default_rng(seed); q = x
        while q < x + w:
            k, t = r.uniform(0.025, 0.055), h * r.uniform(0.75, 1.0)
            self.s.box((q + k / 2, y + t / 2, z), (k * 0.92, t, 0.17), r.choice(["b8322f", "2f6f9a", "e0a030", "3f8a5a", "7a4a8a", "f0e6d0", "2a2f4a", "d86a3a"]), "paint"); q += k

    def shelf(self, x, y, w, c="7a4a2a", z=-D + 0.13):
        self.s.box((x, y - 0.015, z), (w, 0.03, 0.24), c, "wood", step=0.3)

    def pot(self, x, y, z, k=1.0, c="b8562f", n=16, green="4f8a35"):
        self.s.lathe([(0.001, 0), (0.09 * k, 0), (0.13 * k, 0.20 * k), (0.145 * k, 0.20 * k), (0.145 * k, 0.24 * k), (0.12 * k, 0.24 * k), (0.001, 0.21 * k)], c, n=16, p=(x, y, z))
        r = self.r
        for i in range(n):  # broad leaves on thin stems
            a, l, t = i * 2.4, k * r.uniform(0.22, 0.42), r.uniform(0.5, 1.25)
            e = np.array([x + cos(a) * l * cos(t), y + 0.22 * k + l * sin(t) + 0.08 * k, z + sin(a) * l * cos(t)])
            b = np.array([x, y + 0.22 * k, z]); self.s.tube([b, (b + e) / 2 + (0, 0.04, 0), e], 0.006, "3a6a2a", n=4)
            o = np.array([-sin(a), 0, cos(a)]); f = np.array([cos(a), -0.35, sin(a)]) * 0.15 * k
            g = [[e + f * u * 1.25 + o * v * 0.062 * k * sin(pi * min(1, u * 0.92 + 0.08)) * 1.5 + (0, -0.05 * k * u * u + 0.012 * abs(v), 0) for v in (-1, 0, 1)] for u in np.linspace(0, 1, 6)]
            self.s.grid(g, green if i % 3 else "76a83f", "cloth", tile=1)

    def curtain(self, x, y, z, w, h, c, folds=5, layer="cloth", **kw):
        self.s.grid([[(x + w * i / (folds * 6), y - h * j / 8, z + 0.045 * sin(i * pi / 3) * (0.6 + 0.4 * j / 8)) for i in range(folds * 6 + 1)] for j in range(9)], c, layer, tile=0.9, **kw)

    def window(self, x, y, w, h, frame="f0e6d2", sky="24305a", curtain=None, bars=True, z=-D):
        s = self.s
        s.quad((x - w / 2, y, z + 0.012), (w, 0, 0), (0, h, 0), sky, glow=0.9, step=0.4)
        for i in range(5):
            s.quad((x - w / 2 + w * (0.08 + 0.18 * i), y + 0.02, z + 0.016), (w * 0.15, 0, 0), (0, h * (0.20 + 0.13 * ((i * 3) % 4)), 0), "141a38", glow=0.8, step=2)
            s.quad((x - w / 2 + w * (0.12 + 0.18 * i), y + h * 0.12, z + 0.020), (w * 0.035, 0, 0), (0, h * 0.05, 0), "ffd37a", glow=2.2, step=2)
        for dx in (-w / 2, 0, w / 2):
            s.box((x + dx, y + h / 2, z + 0.05), (0.06, h + 0.06, 0.09), frame, "wood", step=0.4)
        for dy in (0, h):
            s.box((x, y + dy, z + 0.05), (w + 0.06, 0.06, 0.10), frame, "wood", step=0.4)
        if bars:
            for i in range(1, int(w / 0.12)):
                s.box((x - w / 2 + i * 0.12, y + h / 2, z + 0.05), (0.012, h, 0.012), "2c2c34")
        if curtain:
            s.tube([(x - w / 2 - 0.18, y + h + 0.12, z + 0.13), (x + w / 2 + 0.18, y + h + 0.12, z + 0.13)], 0.014, "caa24a", n=8, gloss=0.6)
            for d in (-1, 1):
                self.curtain(x + d * (w / 2 + 0.14) - (0.34 if d > 0 else 0), y + h + 0.12, z + 0.13, 0.34, h + 0.42, curtain, 4)

    def clock(self, x, y, z=-D + 0.03, r=0.15, c="d8352a", hands=True):
        s = self.s; m = s.m.copy(); Shape.at(s, m @ mat((x, y, z), 0, pi / 2))
        self.cyl((0, 0, 0), r, 0.04, c, 24); self.cyl((0, 0.012, 0), r * 0.84, 0.035, "fffaf0", 24); Shape.at(s, m)
        for a, l, t in ((0.6, 0.55, 0.016), (2.4, 0.72, 0.010)) if hands else ():
            s.tube([(x, y, z + 0.055), (x + sin(a) * r * l, y + cos(a) * r * l, z + 0.055)], t * 0.5, "1c1a1a", n=4)

    def fan(self, x, z, c="e9e2d4", y=H):
        if z > 0.2:  # the outside air conditioner fans of the lane
            return super().fan(x, z)
        s = self.s; s.tube([(x, y, z), (x, y - 0.30, z)], 0.014, "c9c2b4", n=6); s.lathe([(0.001, 0), (0.10, 0.01), (0.12, 0.05), (0.09, 0.10), (0.001, 0.11)], c, n=16, p=(x, y - 0.40, z), gloss=0.4)
        for i in range(3):
            a = 0.5 + i * 2 * pi / 3; u = np.array([cos(a), 0, sin(a)]); v = np.array([-sin(a), 0.12, cos(a)])
            s.quad(np.array([x, y - 0.35, z]) + u * 0.12 - v * 0.06, u * 0.58, v * 0.13, c, "cloth", step=0.3)

    def switch(self, x, y, z=-D + 0.02):
        s = self.s; s.box((x, y, z), (0.16, 0.10, 0.03), "f2ede0")
        for i in range(3):
            s.box((x - 0.045 + i * 0.045, y, z + 0.018), (0.024, 0.045, 0.012), "d8d0c0" if i != 1 else "e84a3a")
        s.tube([(x, y + 0.05, z), (x, H, z)], 0.008, "e8e0d0", n=4)

    def laptop(self, x, y, z, im, yaw=0.0, c="3a3d48", glow=1.3):
        s = self.s; m = s.m.copy(); Shape.at(s, m @ mat((x, y, z), yaw))
        s.box((0, 0.012, 0), (0.40, 0.024, 0.27), c, gloss=0.3); s.box((0, 0.15, -0.155), (0.40, 0.26, 0.018), c, gloss=0.3)
        self.pic(im, (-0.18, 0.035, -0.143), (0.36, 0, 0), (0, 0.23, 0), glow=glow)
        for i in range(4):
            s.box((0, 0.026, -0.08 + i * 0.045), (0.34, 0.006, 0.032), "15161c")
        Shape.at(s, m)

    def bottle(self, x, y, z, c, k=1.0, cap="f0e6d0"):
        self.s.lathe([(0.001, 0), (0.038 * k, 0), (0.040 * k, 0.13 * k), (0.016 * k, 0.18 * k), (0.016 * k, 0.22 * k), (0.001, 0.22 * k)], c, n=12, p=(x, y, z), gloss=0.75); self.cyl((x, y + 0.20 * k, z), 0.020 * k, 0.03 * k, cap, 10)

    def jar(self, x, y, z, c, lid="c8322f", k=1.0):
        self.s.lathe([(0.001, 0), (0.05 * k, 0), (0.055 * k, 0.02 * k), (0.055 * k, 0.12 * k), (0.045 * k, 0.14 * k)], c, n=12, p=(x, y, z), gloss=0.7); self.cyl((x, y + 0.135 * k, z), 0.050 * k, 0.030 * k, lid, 12)

    def mug(self, x, y, z, c="e84a3a"):
        self.s.lathe([(0.001, 0.0), (0.038, 0), (0.040, 0.085), (0.034, 0.085), (0.030, 0.07), (0.001, 0.07)], c, n=12, p=(x, y, z), gloss=0.6)
        t = np.linspace(-1.5, 1.5, 7); self.s.tube(np.stack([x + 0.038 + 0.026 * np.cos(t), y + 0.045 + 0.026 * np.sin(t), z + 0 * t], 1), 0.007, c, n=5)

    def shoes(self, x, z, c, yaw=0.0, y=0.0):
        for i in (-1, 1):
            self.soft((x + i * 0.065, y + 0.04, z), (0.10, 0.09, 0.25), c, 0.6, "plain", 12); self.s.box((x + i * 0.065, y + 0.008, z), (0.10, 0.016, 0.26), "f4f0e6")

    def cloth_on_line(self, x, y, z, w, h, c, trim=None):
        """A shirt hanging from a line: body and two sleeves."""
        s = self.s
        q = [(-0.5, 0), (-0.95, -0.16), (-0.80, -0.38), (-0.48, -0.27), (-0.46, -1), (0.46, -1), (0.48, -0.27), (0.80, -0.38), (0.95, -0.16), (0.5, 0), (0.16, -0.02), (0, -0.09), (-0.16, -0.02)]
        p = [(x + a * w / 2, y + b * h, z + 0.02 * sin(a * 5)) for a, b in q]
        s.add(p, np.tile((0, 0, 1), (len(p), 1)), [(a, b) for a, b in q], [[11, i, i + 1] for i in range(0, 10)] + [[11, 12, 0]], c, "cloth")
        if trim:
            s.quad((x - w * 0.23, y - h * 0.98, z + 0.03), (w * 0.46, 0, 0), (0, h * 0.09, 0), trim, "cloth")

    def shell(self, who, wall, floor, tile="wood", dado=None, layer="plain", floor_tile=1.6, skirt="f0e6d2", side=True):
        """The empty room: floor, ceiling, three walls, skirting and the lamp-ready wall grid."""
        x, y = WHERE[who]; self.place(mat((x, y, 0))); s = self.s; st = 0.17
        s.quad((-W / 2, 0, 0), (W, 0, 0), (0, 0, -D), floor, tile, tile=floor_tile, step=st)
        s.quad((-W / 2, H, -D), (W, 0, 0), (0, 0, D), "d9d2c6", "plain", tile=3, step=0.3)
        gap = who == "chor"  # its left wall has a doorway
        sides = [((-W / 2, 0, -D), (W, 0, 0), 0), ((W / 2, 0, -D), (0, 0, D), 0)] + ([((-W / 2, 0, 0), (0, 0, -0.20), 0), ((-W / 2, 0, -1.04), (0, 0, -D + 1.04), 0), ((-W / 2, 0, -0.20), (0, 0, -0.84), 2.07)] if gap else [((-W / 2, 0, 0), (0, 0, -D), 0)])
        for a, u, y0 in sides:
            if dado and y0 < 1:
                s.quad(a, u, (0, 1.0, 0), dado, "plain", tile=2, step=st); y0 = 1.0
            s.quad((a[0], y0, a[2]), u, (0, H - y0, 0), wall, layer, tile=2.4, step=st)
        s.box((0, 0.05, -D + 0.015), (W, 0.10, 0.03), skirt, "wood", step=0.4)
        for i in (-1, 1):
            s.box((i * (W / 2 - 0.015), 0.05, -D / 2 - 0.52 * (gap and i < 0)), (0.03, 0.10, D - 1.04 * (gap and i < 0)), skirt, "wood", step=0.4)
        if dado:
            s.box((0, 1.0, -D + 0.012), (W, 0.035, 0.024), skirt, "wood", step=0.4)


def disc(q, x, y, z, r, c, layer="plain", **kw):
    a = np.linspace(0, 2 * pi, 29)[:-1]
    q.s.grid([[(x + k * cos(t), y, z + k * sin(t)) for t in a] for k in (0.001, r * 0.5, r)], c, layer, closed=True, **kw)


# ---- the homes -----------------------------------------------------------------------------------------------------
def thief(q):
    s = q.s; q.shell("chor", "7f9474", "6f5a4a", "wood", dado="55705a", layer="plaster")
    q.bulb(1.22, -1.45, 0.42, "ffb066", 4.6, shade="b8322f"); q.light((-0.2, 2.2, -0.7), "ffc890", 1.8); q.light((-1.05, 1.9, -1.0), "ff5a3a", 0.7)
    # the hunting board
    s.box((0.42, 1.72, -D + 0.03), (1.72, 1.06, 0.05), "7a4a2a", "wood", step=0.3); s.quad((-0.40, 1.23, -D + 0.06), (1.64, 0, 0), (0, 0.98, 0), "c99a62", "dirt", tile=0.6, step=0.2)
    P = [("rakib", "রাকিব", "f0b050", -0.10, 1.90, 0.10), ("nusrat", "নুসরাত", "f7b7cc", 0.42, 1.98, -0.06), ("tanvir", "তানভীর", "a9bccb", 0.94, 1.90, 0.05), ("mim", "মিম", "b9bff0", 0.10, 1.45, -0.05), ("sadia", "সাদিয়া", "8fd0c0", 0.76, 1.44, 0.07)]
    for w, n, bg, x, y, r in P:
        m = s.m.copy(); Shape.at(s, m @ mat((x, y, -D + 0.075), 0, 0, r)); q.pic(portrait(w, n, bg), (-0.155, -0.19, 0), (0.31, 0, 0), (0, 0.38, 0), step=0.2, glow=0.10); s.ball((0, 0.165, 0.02), 0.018, "e8322a", 8, gloss=0.6); Shape.at(s, m)
    for a, b in ((0, 1), (1, 2), (2, 4), (4, 3), (3, 0), (1, 4)):
        s.tube([(P[a][3], P[a][4] + 0.16, -D + 0.10), (P[b][3], P[b][4] + 0.16, -D + 0.10)], 0.005, "e8322a", n=4)
    m = s.m.copy(); Shape.at(s, m @ mat((-0.02, 2.47, -D + 0.05), 0, 0, -0.05))
    q.pic(q.a.sign("ভরসা ব্যাংক", "হেড অফিস (একদম আসল)", "1d4e89", "fff4d6", 768, 210, "f2c94c", 3), (-0.80, -0.19, 0.0), (1.60, 0, 0), (0, 0.38, 0), glow=0.25); Shape.at(s, m)
    # the call centre desk
    q.table(0.12, -1.18, 1.75, 0.66, 0.78, "8a5a34")
    s.quad((-0.74, 0.16, -0.86), (1.72, 0, 0), (0, 0.58, 0), "a06a3c", "wood", tile=1.1, step=0.15)
    q.pic(note(["আজকের", "টার্গেট: ৫"], red=(1,)), (0.50, 0.34, -0.845), (0.30, 0, 0), (0, 0.30, 0))
    q.laptop(-0.42, 0.78, -1.10, screen_chat(), pi * 0.92)
    for i, (c, g) in enumerate((("e84a3a", "9fe0ff"), ("2f7fc4", "b8ffb0"), ("f2b51d", "ffd0e0"), ("1c1c24", "9fe0ff"), ("3f9a63", "ffe9a0"))):
        x = 0.10 + i * 0.165; s.box((x, 0.79, -1.03), (0.085, 0.014, 0.165), c, gloss=0.4); s.quad((x - 0.034, 0.7985, -0.955), (0.068, 0, 0), (0, 0, -0.14), g, glow=1.5)
        q.pic(note([("ডাচ", "সোনা", "রূপা", "মধু", "তারা")[i]], "fff8e0", w=110, h=60), (x - 0.05, 0.785, -0.925), (0.10, 0, 0), (0, 0.004, 0.052))
    q.cyl((-0.10, 0.78, -1.36), 0.07, 0.13, "f4f0e4"); s.lathe([(0.071, 0.03), (0.075, 0.10)], "e8322a", n=14, p=(-0.10, 0.78, -1.36)); s.tube([(-0.12, 0.90, -1.36), (-0.02, 1.08, -1.30)], 0.006, "d8b070", n=4); s.tube([(-0.10, 0.90, -1.36), (0.02, 1.07, -1.33)], 0.006, "d8b070", n=4)
    q.mug(0.90, 0.78, -1.32, "4a90c0")
    for i in range(7):  # loose notes on the floor
        x, z = q.r.uniform(-1.3, 1.3), q.r.uniform(-0.75, -0.15); a = q.r.uniform(0, 6)
        s.quad((x, 0.008 + i * 0.001, z), (0.17 * cos(a), 0, 0.17 * sin(a)), (0.22 * sin(a), 0.0, -0.22 * cos(a)), "f6f0de", "paint")
    # mattress, bag of masks, clothesline
    q.soft((-1.18, 0.12, -2.25), (0.92, 0.24, 1.55), "7a86a8", 0.3); q.soft((-1.18, 0.29, -2.75), (0.62, 0.16, 0.36), "e8d8b8", 0.5); q.soft((-1.08, 0.27, -2.0), (0.80, 0.14, 0.75), "a83a3a", 0.35)
    s.tube([(-W / 2, 2.32, -1.9), (-0.9, 2.20, -2.2), (-0.35, 2.34, -D)], 0.008, "d8d0c0", n=4)
    q.cloth_on_line(-1.32, 2.24, -2.02, 0.44, 0.62, "f0e8d8", "c8322f"); q.clock(-0.86, 1.80, r=0.21, c="c8322f", hands=False)
    for i in range(12):
        s.box((-0.86 + 0.155 * sin(i * pi / 6), 1.80 + 0.155 * cos(i * pi / 6), -D + 0.082), (0.016, 0.016, 0.004), "2a2624")
    # side table with a safe that is a rice cooker
    s.box((1.32, 0.30, -2.62), (0.62, 0.60, 0.62), "3f4a58", "paint", step=0.2); m = s.m.copy(); Shape.at(s, m @ mat((1.30, 0.32, -2.30), 0, pi / 2)); q.cyl((0, 0, 0), 0.09, 0.05, "c9ced2", 18, gloss=0.8); Shape.at(s, m)
    q.pic(note(["চুরির", "টাকা"], "e8e0cc", w=200, h=120), (1.12, 0.46, -2.305), (0.24, 0, 0), (0, 0.13, 0)); q.pot(1.35, 0.60, -2.68, 0.75, "6a5a4a", 9, "8a8a3a")
    q.switch(1.42, 1.35); q.pic(note(["ব্যাংক বন্ধ:", "শুক্রবার"], "ffd0c0"), (-1.36, 1.22, -D + 0.02), (0.30, 0, 0), (0, 0.30, 0))
    for i in range(3):
        q.bottle(-1.45 + i * 0.12, 0, -0.95 + 0.07 * (i % 2), ("3a7a4a", "7a4a2a", "3a7a4a")[i], 1.15)
    q.shoes(-1.28, -0.42, "4a3a34")
    # frame of the doorway; the door itself is a moving thing, see door()
    for z in (-0.17, -1.07):
        s.box((-W / 2 + 0.04, 1.05, z), (0.09, 2.14, 0.07), "5a3420", "wood", step=0.4)
    s.box((-W / 2 + 0.04, 2.10, -0.62), (0.09, 0.08, 0.97), "5a3420", "wood")

def rakib(q):
    s = q.s; q.shell("rakib", "f2b65a", "b5743c", "wood")
    q.bulb(0.0, -1.5, 0.40, "ffe0a0", 5.0, shade="f7f0de"); q.light((1.05, 1.25, -2.35), "9fd8ff", 0.6); q.fan(-0.95, -1.7)
    for i in range(9):  # wallpaper stripes
        s.quad((-W / 2 + 0.10 + i * 0.38, 0.10, -D + 0.006), (0.13, 0, 0), (0, H - 0.1, 0), "f7cb82", "plain", tile=2.4, step=0.2)
    # sofa
    for x in (-0.86, -0.12):
        q.soft((x, 0.42, -2.22), (0.76, 0.24, 0.78), "d8452f", 0.32); q.soft((x, 0.82, -2.62), (0.76, 0.66, 0.24), "e2553a", 0.35)
    q.soft((-0.49, 0.22, -2.25), (1.66, 0.34, 0.86), "b8372a", 0.2)
    for x in (-1.36, 0.38):
        q.soft((x, 0.48, -2.25), (0.22, 0.62, 0.90), "c8402c", 0.35)
    q.soft((-1.02, 0.72, -2.32), (0.42, 0.40, 0.16), "f7d774", 0.5); q.soft((0.06, 0.70, -2.30), (0.40, 0.38, 0.16), "2f8f8a", 0.5)
    for i in range(3):
        q.pic(poster(("city", "guitar", "sun")[i]), (-1.36 + i * 0.62, 1.42 + 0.05 * (i % 2), -D + 0.03), (0.46, 0, 0), (0, 0.62, 0), frame="5a3420")
    # television
    s.box((1.14, 0.27, -2.70), (0.98, 0.54, 0.46), "7a4526", "wood", step=0.2, tile=0.8)
    for i in (-1, 1):
        s.box((1.14 + i * 0.24, 0.28, -2.465), (0.44, 0.42, 0.02), "94592f", "wood"); s.ball((1.14 + i * 0.05, 0.30, -2.44), 0.018, "e0b040", 8, gloss=0.7)
    s.box((1.14, 0.95, -2.78), (0.98, 0.62, 0.07), "15161c", gloss=0.5); s.box((1.14, 0.60, -2.74), (0.30, 0.10, 0.16), "15161c"); q.pic(tv(), (0.69, 0.67, -2.742), (0.90, 0, 0), (0, 0.55, 0), glow=1.5)
    q.shelf(1.14, 1.62, 1.0)
    for i in range(4):  # trophies
        x = 0.78 + i * 0.24; k = (1.0, 1.25, 0.9, 1.1)[i]
        q.cyl((x, 1.62, -D + 0.13), 0.045 * k, 0.05, "3a2418", 12); s.lathe([(0.012, 0.05), (0.014, 0.11), (0.055, 0.17), (0.065, 0.25), (0.055, 0.25), (0.001, 0.18)], "f0b62a", n=14, p=(x, 1.62, -D + 0.13), gloss=0.85)
    q.pic(note(["পিন: ১২৩৪", "ভুলে যাই তাই", "লিখে রাখছি"], "aef0b0", red=(0,)), (0.82, 1.95, -D + 0.02), (0.36, 0, 0), (0, 0.36, 0)); q.clock(1.40, 2.16, c="2f7fc4")
    q.pic(rug("b8322f", "f2d79a", "2f5f7a"), (-1.15, 0.012, -0.35), (2.0, 0, 0), (0, 0.0, -1.35), step=0.2)
    # low table with snacks
    q.table(-1.05, -1.05, 0.72, 0.48, 0.40, "8a4a28"); s.lathe([(0.001, 0), (0.08, 0), (0.14, 0.09), (0.13, 0.09), (0.001, 0.05)], "f4f0e4", n=16, p=(-1.18, 0.40, -1.05), gloss=0.5)
    for i in range(26):
        a = i * 2.4; r = 0.022 * i ** 0.5; s.ball((-1.18 + r * cos(a), 0.485 + 0.012 * (i % 3), -1.05 + r * sin(a)), 0.022, "f7dc8a" if i % 3 else "fff4c8", 6)
    q.mug(-0.86, 0.40, -0.98); s.box((-0.98, 0.41, -0.88), (0.06, 0.02, 0.17), "1c1c24")
    s.tube([(1.42, 0.02, -1.62), (1.50, 0.60, -1.78)], 0.024, "e0b070", "wood", n=8); s.box((1.515, 0.72, -1.81), (0.10, 0.34, 0.05), "f0d8a0", "wood"); s.ball((1.22, 0.05, -1.30), 0.045, "d8302a", 12, gloss=0.3)
    q.pot(-1.45, 0, -2.80, 1.35, "2f7a8a", 20); q.switch(0.52, 1.35); q.shoes(1.10, -0.42, "f2ede0")


def nusrat(q):
    s = q.s; q.shell("nusrat", "f7a8c0", "e8d0b8", "wood", dado="fff0ea")
    q.light((0.15, 2.45, -1.3), "ffe6d8", 3.6); q.light((-1.0, 1.55, -0.7), "fff2ea", 1.6); q.light((0.9, 2.1, -2.7), "ff5aa8", 0.9)
    s.lathe([(0.001, -0.10), (0.20, -0.08), (0.24, 0), (0.001, 0.01)], "fff6ea", n=22, p=(0.15, H, -1.3), glow=2.6)
    # neon
    im = Image.new("RGBA", (520, 190), (0, 0, 0, 0)); m = letters("লাইক দেন", 120); m = m.resize((500, int(500 * m.height / m.width))); im.paste((255, 90, 170, 255), (10, (190 - m.height) // 2), m)
    s.box((0.86, 2.18, -D + 0.02), (1.30, 0.44, 0.02), "5a2a4a", gloss=0.4); q.pic(im, (0.26, 1.99, -D + 0.045), (1.20, 0, 0), (0, 0.42, 0), glow=3.0)
    # dressing table and mirror with bulbs
    s.box((0.90, 0.74, -2.72), (1.20, 0.05, 0.54), "fffaf4", "wood", step=0.2)
    for x in (0.46, 1.34):
        s.box((x, 0.36, -2.72), (0.32, 0.72, 0.50), "fff2ee", "plain", step=0.2)
        for i in range(3):
            s.box((x, 0.14 + i * 0.23, -2.46), (0.28, 0.20, 0.02), "ffdfe6", "plain"); s.ball((x, 0.14 + i * 0.23, -2.44), 0.016, "e0b040", 8, gloss=0.8)
    s.box((0.90, 1.28, -2.93), (0.86, 0.98, 0.05), "fffaf4", "plain", step=0.3); s.quad((0.54, 0.86, -2.90), (0.72, 0, 0), (0, 0.84, 0), "b9d6e6", gloss=0.95, glow=0.35)
    for i in range(5):
        for x in (0.505, 1.295):
            s.ball((x, 0.88 + i * 0.20, -2.89), 0.028, "fff0c8", 10, glow=4.5)
    r = np.random.default_rng(5)
    for i in range(11):
        x = 0.36 + i * 0.108
        (q.bottle if i % 3 else q.jar)(x, 0.765, -2.60 + 0.10 * (i % 2), ("e8366f", "ffd94a", "9f7fd0", "f7a8c0", "4ac0b8")[i % 5], 0.62 + 0.25 * (i % 4 == 1))
    q.soft((0.90, 0.40, -2.12), (0.44, 0.20, 0.40), "e8609a", 0.5); q.legs(0.90, 0, -2.12, 0.36, 0.32, 0.32, "e0b86a", 0.035)
    # ring light on a tripod
    x, y, z = -1.12, 1.62, -0.72; t = np.linspace(0, 2 * pi, 33)
    s.tube(np.stack([x + 0.23 * np.cos(t) * 0.86, y + 0.23 * np.sin(t), z - 0.23 * np.cos(t) * 0.5], 1), 0.030, "fffaf0", n=8, glow=5.0); s.tube(np.stack([x - 0.02 + 0.23 * np.cos(t) * 0.86, y + 0.23 * np.sin(t), z + 0.03 - 0.23 * np.cos(t) * 0.5], 1), 0.036, "2a2a30", n=8)
    s.tube([(x, 1.38, z), (x, 0.55, z)], 0.014, "2a2a30", n=6)
    for a in (0.3, 2.4, 4.5):
        s.tube([(x, 0.62, z), (x + 0.30 * cos(a), 0.0, z + 0.30 * sin(a))], 0.012, "2a2a30", n=6)
    s.box((x + 0.01, y, z), (0.085, 0.17, 0.02), "e8366f", gloss=0.4)
    # fairy lights, photos on a string, posters
    for k in range(3):
        a, b = -W / 2 + k * W / 3, -W / 2 + (k + 1) * W / 3; f = lambda u: (a + (b - a) * u, 2.66 - 0.36 * u * (1 - u) * 2, -D + 0.05); s.tube([f(u) for u in np.linspace(0, 1, 9)], 0.006, "f0e0d0", n=4)
        for i in range(6):
            c = f((i + 0.5) / 6); s.ball((c[0], c[1] - 0.03, c[2] + 0.02), 0.022, ("ffe08a", "ff9ac0", "a0e0ff")[(i + k) % 3], 8, glow=4)
    q.pic(poster("heart"), (-1.42, 1.32, -D + 0.03), (0.52, 0, 0), (0, 0.70, 0), frame="f0c8a0")
    q.shelf(-0.42, 1.35, 0.86, "fff2ee"); q.books(-0.80, 1.35, -D + 0.12, 0.36, 4); q.soft((-0.20, 1.45, -D + 0.14), (0.20, 0.22, 0.16), "ffd0a0", 0.8); q.soft((-0.20, 1.60, -D + 0.15), (0.17, 0.15, 0.15), "ffd0a0", 0.8)
    for i in (-1, 1):
        s.ball((-0.20 + i * 0.055, 1.67, -D + 0.15), 0.030, "f0b880", 8)
    for i in range(4):
        q.pic(portrait(("nusrat", "sadia", "mim", "nusrat")[i], ("সেলফি", "সই", "ঘুমকাতুরে", "আবার আমি")[i], ("ffd0e0", "c8f0e0", "d0d4ff", "ffe0a8")[i]), (-0.84 + i * 0.235, 1.78 - 0.02 * (i % 2), -D + 0.025), (0.20, 0, 0), (0, 0.245, 0))
    # bed corner with cushions
    s.box((-1.18, 0.20, -2.30), (0.96, 0.34, 1.50), "fff6f0", "wood", step=0.2); q.soft((-1.18, 0.44, -2.30), (0.94, 0.24, 1.48), "ffffff", 0.28); q.soft((-1.18, 0.52, -2.05), (0.98, 0.18, 0.96), "e8609a", 0.32)
    q.soft((-1.34, 0.70, -2.78), (0.44, 0.36, 0.18), "ffd94a", 0.5); q.soft((-0.98, 0.68, -2.74), (0.36, 0.32, 0.16), "a08fe0", 0.5)
    disc(q, 0.25, 0.012, -1.10, 0.80, "ffd0dc", "cloth"); disc(q, 0.25, 0.016, -1.10, 0.62, "fff4f0", "cloth"); q.pot(1.48, 0, -1.70, 1.1, "fff2ea", 14, "5f9a4a"); q.shoes(-0.55, -0.42, "e8366f")


def tanvir(q):
    s = q.s; q.shell("tanvir", "8fa6b0", "8f8578", "tile", layer="plaster", floor_tile=1.5, skirt="6a6a6a")
    q.bulb(0.05, -1.35, 0.62, "fff0c8", 4.6); q.light((1.2, 1.4, -0.9), "a8d0ff", 0.5)
    for i in range(3):  # bare brick where the plaster fell
        x, y, r = ((-0.10, 2.25, 0.34), (0.42, 0.55, 0.26), (1.30, 2.2, 0.30))[i]; a = np.linspace(0, 2 * pi, 17)[:-1]; k = r * (1 + 0.22 * np.sin(a * 3 + i) + 0.12 * np.sin(a * 5))
        k = k * (1 + 0.10 * np.sin(a * 7 + i)); e = np.c_[x + k * np.cos(a) * 1.25, y + k * np.sin(a) * 0.8, np.full(16, -D + 0.010)]; o = np.array([[x, y, -D + 0.010]])
        for g, c, l in ((1.12, "c4ccc8", "plain"), (1.0, "a8583c", "brick")):
            v = np.r_[(e - o) * g + o, o] + (0, 0, 0.004 * (l == "brick")); s.add(v, np.tile((0, 0, 1), (17, 1)), v[:, :2] / 1.3, [[16, j, (j + 1) % 16] for j in range(16)], c, l)
    # bunk bed
    for x in (-1.62, -0.62):
        for z in (-2.95, -1.35):
            s.tube([(x, 0, z), (x, 2.05, z)], 0.028, "4a6a8a", n=8, gloss=0.3)
    for y, c, b in ((0.42, "c98a4a", "3f6f9a"), (1.42, "a8b0a0", "a8503a")):
        for x in (-1.62, -0.62):
            s.box((x, y, -2.15), (0.05, 0.07, 1.60), "4a6a8a", gloss=0.2)
        s.box((-1.12, y, -1.35), (1.0, 0.07, 0.05), "4a6a8a", gloss=0.2); q.soft((-1.12, y + 0.10, -2.15), (0.96, 0.18, 1.56), c, 0.28); q.soft((-1.10, y + 0.20, -1.85), (0.94, 0.16, 0.86), b, 0.4); q.soft((-1.12, y + 0.24, -2.74), (0.56, 0.16, 0.34), "e8e0d0", 0.5)
    s.quad((-0.80, 0.98, -1.33), (0.30, 0, 0.01), (0, 0.50, 0.03), "d8a23a", "cloth", step=0.1)
    for i in range(5):
        s.tube([(-0.62, 0.30 + i * 0.26, -1.60), (-0.62, 0.30 + i * 0.26, -1.34)], 0.014, "4a6a8a", n=6)
    # laundry
    s.tube([(-W / 2, 2.52, -0.95), (0, 2.40, -1.0), (W / 2, 2.52, -0.95)], 0.008, "e0d8c8", n=4)
    for i, (x, c, w) in enumerate(((-1.10, "e8a23a", 0.44), (-0.60, "f0ece0", 0.42), (0.62, "3f7a9a", 0.46), (1.16, "b8423a", 0.42))):
        q.cloth_on_line(x, 2.45, -0.98, w, 0.56, c, "f0ece0" if i % 2 == 0 else "3a4a6a")
    # window, notes
    q.window(0.42, 1.30, 0.80, 0.72, "6a4a30")
    q.pic(note(["ভাড়া বাকি", "৩ মাস!"], "ffb0a0", red=(1,)), (1.02, 1.48, -D + 0.02), (0.36, 0, 0), (0, 0.36, 0)); q.pic(note(["ব্যালেন্স", "৳ ১৩.০০"], red=(1,)), (1.12, 1.04, -D + 0.022), (0.32, 0, 0), (0, 0.32, 0)); q.pic(poster("guitar"), (-0.42, 1.30, -D + 0.02), (0.40, 0, 0), (0, 0.55, 0))
    # study table that is also a kitchen
    q.table(0.98, -2.62, 1.12, 0.62, 0.74, "a5723f"); q.books(0.48, 0.74, -2.78, 0.44, 9, 0.28); q.books(1.18, 0.74, -2.80, 0.22, 3, 0.24)
    s.lathe([(0.001, 0), (0.15, 0), (0.17, 0.05), (0.17, 0.17), (0.15, 0.20)], "f0ece2", n=20, p=(1.24, 0.74, -2.50), gloss=0.4); s.lathe([(0.155, 0.20), (0.12, 0.25), (0.02, 0.27), (0.02, 0.30), (0.001, 0.30)], "c9d6dc", n=20, p=(1.24, 0.74, -2.50), gloss=0.8); s.box((1.24, 0.82, -2.33), (0.07, 0.05, 0.02), "e84a3a", glow=1)
    q.mug(0.92, 0.74, -2.46, "f2b51d"); s.box((0.72, 0.755, -2.46), (0.24, 0.03, 0.17), "2f7fc4")
    q.soft((0.62, 0.42, -1.92), (0.36, 0.06, 0.34), "c8322f", 0.4); q.legs(0.62, 0, -1.92, 0.34, 0.32, 0.42, "6a4a30", 0.03); s.box((0.62, 0.74, -1.77), (0.34, 0.30, 0.03), "6a4a30", "wood")
    # floor mess
    s.lathe([(0.001, 0), (0.17, 0), (0.21, 0.30), (0.19, 0.30), (0.001, 0.05)], "e84a3a", n=18, p=(-0.24, 0, -2.62), gloss=0.3); q.soft((-0.24, 0.30, -2.62), (0.34, 0.20, 0.32), "7a8fb0", 0.7); q.shoes(0.15, -0.40, "c8322f"); q.shoes(-1.30, -0.62, "3a3a40")
    for i in range(6):
        q.soft((q.r.uniform(0.7, 1.5), 0.035, q.r.uniform(-1.4, -0.3)), (0.09, 0.07, 0.09), "f0ecdc", 0.9, "plain", 8)
    q.bottle(-0.45, 0, -0.85, "8fd0e0", 1.5, "2f7fc4"); m = s.m.copy(); Shape.at(s, m @ mat((1.38, 0.0, -1.55), 0.35, 0, 0.22)); q.soft((0, 0.32, 0), (0.30, 0.42, 0.13), "8a4a28", 0.7, "wood"); q.soft((0, 0.62, 0), (0.22, 0.28, 0.12), "8a4a28", 0.7, "wood"); q.cyl((0, 0.36, 0.05), 0.05, 0.02, "1c1210"); s.box((0, 1.0, 0), (0.05, 0.62, 0.035), "3a2418", "wood"); Shape.at(s, m)
    s.lathe([(0.001, 0), (0.17, 0), (0.17, 0.05), (0.03, 0.06), (0.02, 0.52), (0.001, 0.52)], "3f8a9a", n=16, p=(0.30, 0, -2.72)); t = np.linspace(0, 2 * pi, 21); s.tube(np.stack([0.30 + 0.19 * np.cos(t), 0.70 + 0.19 * np.sin(t), -2.66 + 0 * t], 1), 0.014, "3f8a9a", n=6)
    for i in range(3):
        a = i * 2.1; q.soft((0.30 + 0.08 * cos(a), 0.70 + 0.08 * sin(a), -2.67), (0.15, 0.13, 0.03), "a8d8e0", 0.8)
    q.switch(1.50, 2.0)


def mim(q):
    s = q.s; q.shell("mim", "6f78c0", "8a6a58", "wood", dado="565fa8", skirt="d8d4f0")
    q.light((0.95, 2.1, -2.2), "a8c0ff", 1.9); q.light((-1.30, 1.18, -2.3), "ffc070", 1.6); q.light((0.4, 1.9, -0.3), "8f9fff", 1.1)
    r = np.random.default_rng(8)
    for i in range(34):  # stars that shine in the dark
        x, y = r.uniform(-1.6, 1.6), r.uniform(1.7, 2.7); k = r.uniform(0.018, 0.042); a = np.arange(10) * pi / 5 + pi / 2; e = np.where(np.arange(10) % 2, 0.45, 1) * k
        p = np.c_[x + e * np.cos(a), y + e * np.sin(a), np.full(10, -D + 0.012)]; p = np.r_[p, [[x, y, -D + 0.012]]]; s.add(p, np.tile((0, 0, 1), (11, 1)), p[:, :2], [[10, j, (j + 1) % 10] for j in range(10)], "fff0b0", glow=1.6)
    q.window(0.72, 1.18, 1.02, 0.96, "f0ecff", "30408a", "a58fe0", bars=False); s.ball((0.98, 1.88, -D + 0.05), (0.10, 0.10, 0.02), "fff6d8", 16, glow=3.2)
    # bed, long side to us
    s.box((0.10, 0.24, -1.72), (2.42, 0.22, 1.06), "f4eee6", "wood", step=0.2, tile=1.2); s.box((-1.12, 0.62, -1.72), (0.08, 0.98, 1.12), "f4eee6", "wood", step=0.2); s.box((1.32, 0.40, -1.72), (0.07, 0.54, 1.12), "f4eee6", "wood", step=0.2)
    for x in (-1.02, 1.24):
        s.box((x, 0.07, -1.24), (0.09, 0.14, 0.09), "d8cfc0", "wood")
    q.soft((0.10, 0.44, -1.72), (2.34, 0.26, 1.02), "fbf8ff", 0.22); q.soft((-0.84, 0.64, -1.78), (0.46, 0.24, 0.78), "ffffff", 0.45); q.soft((-0.92, 0.72, -1.98), (0.36, 0.34, 0.50), "ffd0e0", 0.5)
    g = []  # quilt, puffed squares, over the sleeper from the chest down
    for i in range(41):
        x = -0.42 + 1.70 * i / 40; row = []
        for j in range(33):
            v = j / 32; a = pi * (0.02 + 0.98 * v); hump = 0.30 * (1 - 0.35 * i / 40)
            z = -1.72 + 0.57 * cos(a); y = 0.55 + hump * sin(a) ** 0.55 if 0.0 < v else 0.55
            y = max(y, 0.30) + 0.018 * abs(sin(i * pi / 5) * sin(j * pi / 4)); row.append((x, y if 0 < j else 0.26, z + (0.02 if j == 0 else 0)))
        g.append(row)
    g = np.array(g); s.grid(g, "7f6fd8", "cloth", tile=0.7)
    for i in range(0, 40, 10):
        s.grid(g[i:i + 6] + (0, 0.004, 0.004), "f2c8e8" if i % 20 else "ffe6a8", "cloth", tile=0.7)
    # bedside: lamp, five alarm clocks, 37 missed calls
    s.box((-1.42, 0.30, -2.42), (0.50, 0.60, 0.50), "d8cfc0", "wood", step=0.2); s.box((-1.42, 0.40, -2.16), (0.42, 0.22, 0.02), "f0e8dc", "wood"); s.ball((-1.42, 0.40, -2.14), 0.02, "e0b040", 8, gloss=0.8)
    s.lathe([(0.001, 0), (0.08, 0), (0.03, 0.04), (0.02, 0.22), (0.001, 0.22)], "e0b86a", n=14, p=(-1.46, 0.60, -2.52), gloss=0.5); s.lathe([(0.17, 0.20), (0.10, 0.42)], "ffd9a0", n=20, p=(-1.46, 0.60, -2.52), glow=2.4)
    q.shelf(-0.62, 1.42, 1.30, "f0ecff")
    for i, c in enumerate(("e8483a", "f2b51d", "3f9a8a", "e8609a", "2f7fc4")):
        x = -1.14 + i * 0.26; q.clock(x, 1.555, -D + 0.17, 0.095, c)
        for d in (-1, 1):
            s.ball((x + d * 0.055, 1.66, -D + 0.18), (0.032, 0.026, 0.032), "e8e0c8", 8, gloss=0.6); s.tube([(x + d * 0.04, 1.47, -D + 0.18), (x + d * 0.06, 1.425, -D + 0.18)], 0.008, c, n=4)
    q.pic(note(["অ্যালার্ম দিছি", "উঠব না তাও"], "d8d4ff", w=300, h=200), (-1.50, 1.88, -D + 0.02), (0.44, 0, 0), (0, 0.30, 0)); q.pic(poster("moon"), (-0.80, 1.86, -D + 0.02), (0.46, 0, 0), (0, 0.63, 0), frame="f0ecff")
    x, z = 0.95, -0.62; q.table(x, z, 0.46, 0.36, 0.42, "d8cfc0"); s.box((x - 0.05, 0.54, z - 0.04), (0.155, 0.28, 0.018), "1c1c28", gloss=0.4); s.box((x - 0.05, 0.44, z - 0.08), (0.08, 0.04, 0.08), "8a8a98"); q.pic(note(["৩৭টা", "মিসড কল"], "15203a", "ffffff", 150, 260, (0,)), (x - 0.118, 0.41, z - 0.028), (0.136, 0, 0), (0, 0.26, 0), glow=1.8); q.mug(x + 0.14, 0.42, z, "ffd0e0")
    # plush cat on the bed end and slippers with ears
    q.soft((1.10, 0.92, -1.42), (0.28, 0.26, 0.22), "f2b06a", 0.8); q.soft((1.10, 1.12, -1.38), (0.24, 0.20, 0.20), "f2b06a", 0.8)
    for d in (-1, 1):
        s.lathe([(0.045, 0), (0.001, 0.08)], "f2b06a", n=6, p=(1.10 + d * 0.075, 1.19, -1.38)); s.ball((1.10 + d * 0.045, 1.13, -1.285), 0.014, "2a1c1a", 8); q.soft((-0.35 + d * 0.09, 0.05, -0.62), (0.13, 0.10, 0.25), "ffb8d0", 0.7)
        for e in (-1, 1):
            q.soft((-0.35 + d * 0.09 + e * 0.03, 0.13, -0.58), (0.03, 0.11, 0.03), "ffd8e6", 0.8)
    s.ball((1.10, 1.10, -1.28), 0.012, "e8609a", 6)
    disc(q, -0.10, 0.012, -0.72, 0.72, "8f84d8", "cloth"); disc(q, -0.10, 0.016, -0.72, 0.52, "c8c0f4", "cloth"); q.pot(1.46, 0, -2.72, 1.15, "f0ecff", 15, "4a7a6a"); q.books(-1.62, 0, -0.62, 0.30, 6)


def sadia(q):
    s = q.s; q.shell("sadia", "f4e6c8", "d8c8a8", "tile", floor_tile=1.5, skirt="2f8f86")
    q.bulb(-0.25, -1.45, 0.42, "ffe6b8", 5.0, shade="2f8f86"); q.light((0.62, 1.35, -2.2), "ffb870", 0.9)
    s.quad((-W / 2, 0.88, -D + 0.008), (W, 0, 0), (0, 0.56, 0), "7fc8bc", "tile", tile=1.15, step=0.17)
    # counter with gas stove
    s.box((0.42, 0.42, -2.72), (2.40, 0.84, 0.64), "2f8f86", "plain", step=0.2); s.box((0.42, 0.865, -2.70), (2.46, 0.055, 0.70), "e8e2d6", "concrete", step=0.2, gloss=0.2)
    for i in range(4):
        x = -0.48 + i * 0.60; s.box((x, 0.42, -2.385), (0.54, 0.66, 0.025), "3aa59a", "plain", step=0.3); s.box((x + 0.19, 0.50, -2.36), (0.025, 0.16, 0.025), "e0b040", gloss=0.7)
    s.box((0.52, 0.925, -2.62), (0.82, 0.07, 0.42), "c9ced2", gloss=0.75)
    for x, f in ((0.32, 0), (0.72, 1)):
        q.cyl((x, 0.96, -2.62), 0.10, 0.025, "2a2a30", 16)
        for i in range(12):
            a = i * pi / 6; s.lathe([(0.012, 0), (0.007, 0.03), (0.001, 0.055)], "5ab0ff", n=5, p=(x + 0.085 * cos(a), 0.975, -2.62 + 0.085 * sin(a)), glow=4.5)
        s.lathe([(0.018, 0), (0.018, 0.02), (0.001, 0.02)], "e84a3a", n=8, p=(x, 0.905, -2.40))
    s.lathe([(0.001, 0), (0.10, 0.005), (0.18, 0.07), (0.205, 0.12), (0.195, 0.12), (0.17, 0.075), (0.001, 0.045)], "3a3a42", n=24, p=(0.72, 1.01, -2.62), gloss=0.5); disc(q, 0.72, 1.095, -2.62, 0.175, "c8641e")
    for i in range(26):
        a, k = i * 2.4, 0.032 * i ** 0.5; s.ball((0.72 + k * cos(a), 1.10, -2.62 + k * sin(a)), 0.024, ("d8352a", "5a9a3a", "f2c04a", "e07a2a")[i % 4], 7)
    for d in (-1, 1):
        t = np.linspace(-1.4, 1.4, 7); s.tube(np.stack([0.72 + d * (0.20 + 0.045 * np.cos(t)), 1.115 + 0 * t, -2.62 + 0.05 * np.sin(t)], 1), 0.012, "2a2a30", n=5)
    s.lathe([(0.001, 0), (0.12, 0), (0.135, 0.03), (0.135, 0.16), (0.145, 0.17)], "d8dce0", n=22, p=(0.32, 0.985, -2.62), gloss=0.85); s.lathe([(0.14, 0.17), (0.09, 0.21), (0.02, 0.22), (0.02, 0.25), (0.001, 0.25)], "c9ced2", n=22, p=(0.32, 0.985, -2.62), gloss=0.85)
    # laptop that follows the call, chopping board
    q.laptop(-0.42, 0.89, -2.60, screen_map(), 0.12, "2a2f3a", 1.7)
    s.box((1.28, 0.905, -2.55), (0.42, 0.03, 0.28), "c98a4a", "wood")
    for i in range(6):
        s.ball((1.14 + 0.055 * (i % 3), 0.94, -2.60 + 0.07 * (i // 3)), 0.030, ("d8352a", "7fb03f", "f0e0f0")[i % 3], 9, gloss=0.4)
    s.box((1.36, 0.93, -2.50), (0.20, 0.008, 0.04), "dfe4e8", gloss=0.8); s.box((1.50, 0.932, -2.50), (0.10, 0.02, 0.03), "3a2418")
    # spice shelves and hanging pans
    for lv, y in enumerate((1.62, 2.00)):
        q.shelf(0.98, y, 1.26)
        for i in range(9):
            q.jar(0.42 + i * 0.140, y, -D + 0.13, ("d8352a", "e8a020", "8a4a1c", "5a8a3a", "f0d8a0", "b8501c")[(i * 5 + lv) % 6], ("c8322f", "2f8f86", "e0b040")[lv], 1.05 + 0.25 * (i % 2))
    s.tube([(-0.55, 1.93, -D + 0.12), (0.28, 1.93, -D + 0.12)], 0.012, "8a8f94", n=6, gloss=0.7)
    for i in range(3):
        x = -0.42 + i * 0.28; s.tube([(x, 1.93, -D + 0.12), (x, 1.68, -D + 0.12)], 0.012, "3a2418", n=5); m = s.m.copy(); Shape.at(s, m @ mat((x, 1.58, -D + 0.10), 0, pi / 2)); q.cyl((0, 0, 0), (0.11, 0.09, 0.075)[i], 0.035, ("3a3a42", "c86a2e", "c9ced2")[i], 20, gloss=0.6); Shape.at(s, m)
    # fridge with magnets, cylinder
    s.box((-1.32, 0.86, -2.70), (0.66, 1.72, 0.66), "e8483a", "plain", step=0.2, gloss=0.35); s.box((-1.32, 1.16, -2.365), (0.66, 0.02, 0.012), "8a2420"); s.box((-1.06, 1.36, -2.34), (0.03, 0.26, 0.03), "e8e4da", gloss=0.7); s.box((-1.06, 0.84, -2.34), (0.03, 0.42, 0.03), "e8e4da", gloss=0.7)
    q.pic(note(["তরকারি", "পোড়াবি না!", "— মা"], red=(1,)), (-1.58, 1.30, -2.362), (0.26, 0, 0), (0, 0.26, 0)); q.pic(portrait("sadia", "আমি", "8fd0c0"), (-1.56, 0.80, -2.362), (0.20, 0, 0), (0, 0.25, 0)); s.box((-1.42, 1.80, -2.70), (0.30, 0.16, 0.30), "c98a4a", "wood"); q.pot(-1.14, 1.72, -2.66, 0.7, "f2ede0", 12)
    # the uniform nobody has noticed yet, on the right wall
    m = s.m.copy(); Shape.at(s, m @ mat((-W / 2 + 0.05, 0, -1.35), pi / 2)); s.box((0, 2.12, 0), (0.66, 0.06, 0.05), "6a4428", "wood"); q.cloth_on_line(0.0, 2.06, 0.07, 0.62, 0.86, "4d6b8a", "1c2430")
    s.quad((-0.02, 1.30, 0.105), (0.02, 0, 0), (0, 0.68, 0), "2a3a50"); s.quad((-0.17, 1.66, 0.11), (0.12, 0, 0), (0, 0.10, 0), "3f5a78", "cloth"); s.quad((0.06, 1.66, 0.11), (0.12, 0, 0), (0, 0.10, 0), "3f5a78", "cloth"); s.ball((-0.11, 1.82, 0.12), 0.025, "f0c040", 8, gloss=0.8); q.soft((0.0, 2.28, 0.10), (0.34, 0.15, 0.24), "23395b", 0.7); s.box((0, 2.21, 0.20), (0.26, 0.02, 0.10), "10141c", gloss=0.6); s.ball((0, 2.28, 0.225), 0.030, "f0c040", 8, gloss=0.8); Shape.at(s, m)
    s.lathe([(0.001, 0), (0.15, 0), (0.165, 0.05), (0.165, 0.46), (0.10, 0.56), (0.05, 0.58), (0.05, 0.64), (0.001, 0.64)], "d8442a", n=20, p=(1.44, 0, -2.10), gloss=0.35); s.tube([(1.44, 0.64, -2.10), (1.30, 0.80, -2.25), (0.95, 0.86, -2.38)], 0.014, "e8803a", n=6)
    q.clock(-0.62, 2.30, c="e0a030"); q.pic(poster("tea"), (-0.32, 2.05, -D + 0.02), (0.36, 0, 0), (0, 0.48, 0), frame="2f8f86"); q.pic(rug("2f8f86", "f2e0b0", "e8803a"), (-0.62, 0.012, -1.15), (1.36, 0, 0), (0, 0, -0.78), step=0.2); q.shoes(1.15, -0.42, "c9962c")
    q.table(-1.12, -1.02, 0.60, 0.48, 0.70, "a5723f")
    s.lathe([(0.001, 0), (0.10, 0), (0.19, 0.10), (0.18, 0.10), (0.001, 0.03)], "f2e0b0", n=20, p=(-1.12, 0.70, -1.02))
    for i in range(7):
        s.ball((-1.12 + 0.085 * cos(i * 0.9), 0.79 + 0.05 * (i % 2), -1.02 + 0.085 * sin(i * 0.9)), 0.05, ("e8a020", "d8352a", "7fb03f")[i % 3], 10, gloss=0.3)


def stair(q):
    """The stairwell on the left, with a landing at the thief's door."""
    x = WHERE["stair"][0]; q.place(mat((x, 0, 0))); s = q.s; w = SW
    top = FL[2] + H
    s.quad((-w / 2, 0, -D), (w, 0, 0), (0, top, 0), "d8b98a", "plaster", tile=2.4, step=0.22); s.quad((-w / 2, 0, 0), (0, 0, -D), (0, top, 0), "c8a878", "plaster", tile=2.4, step=0.3)
    
    y = FL[2]
    for a, u, h in (((w / 2 - 0.05, 0, -D), (0, 0, D), y), ((w / 2 - 0.05, y, -D), (0, 0, D - 1.04), H), ((w / 2 - 0.05, y, -0.20), (0, 0, 0.20), H), ((w / 2 - 0.05, y + 2.07, -1.04), (0, 0, 0.84), H - 2.07)):
        s.quad(a, u, (0, h, 0), "d8b98a", "plaster", tile=2.4, step=0.22)
    s.quad((-w / 2, top, -D), (w, 0, 0), (0, 0, D), "d9d2c6", "plain", step=0.3)
    for f in range(3):
        y = FL[f]; q.place(mat((x, y, 0)))
        s.quad((-w / 2, 0.0, 0), (w, 0, 0), (0, 0, -1.35), "b8a48c", "tile", tile=1.5, step=0.17); s.box((0, -0.11, -0.675), (w, 0.20, 1.35), "c8bca8", "concrete", step=0.4)
        s.quad((-w / 2, 0, -D + 0.006), (w, 0, 0), (0, 1.0, 0), "b5603f", "paint", tile=2, step=0.2)
        if f < 2:
            n = 15
            for i in range(n):
                s.box((w / 2 - 0.22 - i * (w - 0.44) / n, (i + 0.5) * (3.0 / n) / 1, -2.25 if False else -1.95), ((w - 0.44) / n + 0.02, 3.0 / n, 1.0), "c8bca8", "concrete", step=0.5)
            for i in range(8):
                s.tube([(w / 2 - 0.25 - i * (w - 0.5) / 7, 3.0 * i / 7, -1.43), (w / 2 - 0.25 - i * (w - 0.5) / 7, 3.0 * i / 7 + 0.82, -1.43)], 0.014, "3a3a42", n=5)
            s.tube([(w / 2 - 0.25, 0.82, -1.43), (-w / 2 + 0.25, 3.82, -1.43)], 0.028, "8a4a28", "wood", n=8)
        q.bulb(-0.25, -0.8, 0.30, "ffd890", 2.8 if f == 2 else 2.0)
    q.place(mat((x, FL[2], 0)))
    q.pic(note(["এই বাসায়", "চোর নাই", "→"], "fff3a8", red=(1,), w=260, h=230), (0.40, 1.86, -D + 0.02), (0.50, 0, 0), (0, 0.44, 0), step=0.3); q.pot(-0.92, 0, -0.95, 1.0, "b8562f", 14); q.shoes(0.72, -0.98, "c8322f"); q.shoes(0.45, -1.02, "3a3a40")
    s.box((-0.45, 1.62, -D + 0.05), (0.42, 0.52, 0.10), "8a9298", "paint")
    for i in range(6):
        q.cyl((-0.57 + 0.12 * (i % 3), 1.50 + 0.20 * (i // 3), -D + 0.09), 0.04, 0.05, "e8ece8", 12, gloss=0.6)
    for f, (n, t) in enumerate((("১ম তলা", "মিম · সাদিয়া"), ("২য় তলা", "তানভীর · নুসরাত"), ("৩য় তলা", "ব্যাংক (আসল) · রাকিব"))):
        q.place(mat((x, FL[f], 0))); q.pic(note([n, t], "f7f2e6", w=340, h=150, red=(0,)), (-0.98, 1.72 if f < 2 else 2.12, -D + 0.02), (0.62 if f < 2 else 0.56, 0, 0), (0, 0.27, 0))


def outside(q):
    """Frame of the house, roof, street in front, neighbours and the city behind."""
    s = q.s; q.place(np.eye(4)); L, R = -4.75 - SW / 2, CX[1] + W / 2; w = R - L; mx = (L + R) / 2; T = FL[2] + H
    wall = "e0795a"
    for y in (FL[0], FL[1], FL[2]):
        s.box((mx, y - 0.11, 0.05), (w + 0.42, 0.22, 0.14), "f4e8d0", "plaster", step=0.4); s.box((mx, y - 0.24, 0.02), (w + 0.36, 0.06, 0.10), "b8543a", "plaster", step=0.5)
    s.box((mx, T + 0.12, 0.05), (w + 0.42, 0.26, 0.14), "f4e8d0", "plaster", step=0.4)
    for x in (L - 0.10, -4.75 + SW / 2 + 0.0, CX[0] + W / 2 + 0.1, R + 0.10):
        s.box((x, (T + 0.1) / 2, 0.02), (0.18, T + 0.1, 0.12), wall, "plaster", step=0.4, tile=2.5)
    s.box((L - 0.12, T / 2, -D / 2), (0.20, T, D + 0.1), wall, "plaster", step=0.5, tile=2.5); s.box((R + 0.12, T / 2, -D / 2), (0.20, T, D + 0.1), wall, "plaster", step=0.5, tile=2.5)
    s.box((mx, 0.14, -D / 2), (w + 0.4, 0.30, D), "a89c8a", "concrete", step=1)
    s.quad((L - 0.2, T + 0.25, 0.1), (w + 0.4, 0, 0), (0, 0, -D - 0.3), "b8ac9c", "concrete", tile=3, step=0.4)
    for f in range(3):  # drain pipes, wires and an air conditioner on the outside edges
        s.tube([(R + 0.24, 0.2, 0.02), (R + 0.24, T, 0.02)], 0.045, "c9c4b8", n=8)
    for z in (0.02, -D):
        s.box((mx, T + 0.62, z), (w + 0.4, 0.74 if z < 0 else 0.10, 0.10), wall if z < 0 else "f4e8d0", "plaster", step=0.5)
    for i in range(30):
        s.box((L + (i + 0.5) * w / 30, T + 0.42, 0.02), (0.07, 0.36, 0.07), "f4e8d0", "plaster")
    # solid slabs and walls inside the house, so no gap between two panels shows the sky
    s.box((mx, T / 2, -D - 0.09), (w + 0.4, T, 0.12), "b8543a", "plaster", step=2)
    for y in (FL[1], FL[2], T + 0.21):
        s.box((mx, y - 0.11, -D / 2 - 0.03), (w, 0.18, D), "8a8070", step=2)
    s.box((0, T / 2, -D / 2 - 0.03), (0.17, T, D), "8a8070", step=2)
    s.box((-3.55, FL[2] / 2, -D / 2 - 0.03), (0.06, FL[2] - 0.05, D), "8a8070", step=2)
    # roof life
    q.tank(2.4, T + 0.25, -1.7); s.box((-4.6, T + 1.35, -1.8), (2.0, 2.2, 2.2), "e8c89a", "plaster", step=0.5, tile=2.4); s.quad((-5.1, T + 0.25, -0.69), (0.85, 0, 0), (0, 1.75, 0), "2f6f7a", "wood"); s.box((-4.0, T + 1.75, -0.68), (0.5, 0.5, 0.04), "ffd98a", glow=1.6)
    for i in range(7):
        q.pot(-2.9 + i * 0.62, T + 0.25, -0.45, 0.95 + 0.2 * (i % 3), ("b8562f", "2f7a8a", "e0b04a")[i % 3], 12, ("4f8a35", "6a9a3a")[i % 2])
    for x in (-3.0, 1.2):
        s.tube([(x, T + 0.25, -2.2), (x, T + 2.15, -2.2)], 0.03, "6a6a72", n=6)
    s.tube([(x, T + 2.05 - 0.22 * 4 * u * (1 - u), -2.2) for u, x in ((k / 10, -3.0 + 4.2 * k / 10) for k in range(11))], 0.010, "e8e0d0", n=4)
    for i, c in enumerate(("e84a3a", "f4f0e4", "3f7ab0", "f2b51d", "e8609a", "3f9a63")):
        q.cloth_on_line(-2.5 + i * 0.62, T + 1.93 - 0.05 * min(i, 5 - i), -2.18, 0.50, 0.66, c, "f4f0e4" if i != 1 else "c8322f")
    for x, k in ((0.3, 1.0), (3.1, 0.8)):  # dishes
        a = np.linspace(0, 2 * pi, 21)[:-1]; e = np.array([0.35, 0.55, 0.75]); e /= np.linalg.norm(e); u = np.cross(e, (0, 1, 0)); u /= np.linalg.norm(u); v = np.cross(u, e); c = np.array([x, T + 1.1, -0.9])
        s.grid([[c + k * (0.36 * r * (cos(t) * u + sin(t) * v) + 0.12 * r * r * e) for t in a] for r in (0.001, 0.5, 1)], "d8dce0", "cloth", closed=True); s.tube([(x, T + 0.25, -0.95), c], 0.025, "6a6a72", n=6); s.tube([c, c + e * 0.34 * k], 0.010, "3a3a42", n=4)
    # street
    s.quad((-26, 0.0, 14), (52, 0, 0), (0, 0, -9.6), "6a6670", "asphalt", tile=5, step=1.0); s.quad((-26, 0.14, 4.4), (52, 0, 0), (0, 0, -12), "a89a90", "pavers", tile=2.4, step=0.7)
    for i in range(60):
        s.box((-25.6 + i * 0.86, 0.07, 4.45), (0.82, 0.17, 0.20), "e8e2d2" if i % 2 else "3a3838", "concrete")
    for i in range(9):
        s.quad((-20 + i * 4.6, 0.01, 8.9), (2.4, 0, 0), (0, 0, -0.14), "d9cfae", "paint")
    # neighbours: the lane's own houses, turned to face the street
    for x, w0, fl, c in ((-12.6, 9.6, 2, "7fb3c9"), (9.0, 9.4, 1, "e3a53a"), (19.6, 11.0, 3, "8fc1a9"), (-23.6, 11.5, 3, "d98072")):
        # side=1 puts the front at x=7.4 looking to -x; turn it to look at +z
        q.place(mat((x, 0, 0.35)) @ mat((0, 0, 0), pi / 2) @ mat((-dhaka.FRONT, 0, 0))); q.building(1, 0.0, w0, fl, c, detail=True, depth=6)
        q.place(np.eye(4)); q.light((x, 3.0, 1.6), "ffd090", 7.0, 0.3)
    q.place(np.eye(4))
    q.place(mat((3.2, 0, 2.6))); q.base = q.base @ np.eye(4); q.tree(3.4, 0.4, 5.6, "e2401f", 120, 2.0)
    q.place(np.eye(4)); q.tea_stall(-8.3, 2.0, 0.10); q.light((-8.0, 2.1, 3.2), "ffd080", 3.4)
    q.pole(-6.75, 3.6, True); q.light((-5.2, 6.2, 3.7), "ffe0a0", 8.0, 0.25); q.pole(12.5, 3.6); q.light((11.0, 6.2, 3.7), "ffe0a0", 8.0, 0.25)
    q.wires((-6.7, 8.1, 3.5), (12.5, 8.1, 3.5), 9, 0.3, 0.8) if False else None
    for x in (-24, -6.7):
        q.wires((x - 14, 8.0, 3.5), (x, 8.0, 3.5), 7, 0.25, 0.7)
    for i in range(3):
        q.wires((-6.7, 7.4, 3.5), (L, 3.0 + i * 3, 0.1), 2, 0.1, 0.3)
    # city
    r = np.random.default_rng(3); uv = [q.a.put(windows(i)) for i in range(4)]
    for i in range(80):
        x, z = r.uniform(-90, 90), -r.uniform(26, 95); h = r.uniform(7, 19) * (0.7 + abs(z) / 80); b = r.uniform(6, 12)
        c = r.choice(["3a3560", "4a3f6a", "35406a", "5a4568"]); s.box((x, h / 2, z), (b, h, b), c, "plaster", tile=8, step=6, skip="-y+z"); s.quad((x - b / 2, 0, z + b / 2), (b, 0, 0), (0, h, 0), "ffffff", ATLAS, uv=uv[i % 4], glow=0.65, step=8)
        if r.random() < 0.5:
            s.box((x + r.uniform(-2, 2), h + 0.8, z), (1.4, 1.6, 1.4), "2a2848")
    s.quad((-90, -0.03, 60), (180, 0, 0), (0, 0, -160), "4a4658", "dirt", tile=9, step=10)


def door():
    """The thief's door: hinge at the origin, leaf along +z when shut."""
    s = Shape(); s.box((0, 1.025, 0.42), (0.05, 2.05, 0.83), "a8653a", "wood", step=0.5, tile=0.9, glow=0.62)
    for d in (-1, 1):
        for y in (0.55, 1.45):
            s.box((d * 0.027, y, 0.42), (0.012, 0.66, 0.56), "8a4a28", "wood", glow=0.55)
        s.ball((d * 0.06, 1.0, 0.76), 0.035, "e8b83a", 10, gloss=0.8, glow=0.4)
    for i in range(3):
        s.box((0.045, 1.34 + i * 0.15, 0.72), (0.03, 0.045, 0.16), "c9ced4", gloss=0.6, glow=0.5)
    return s.done()


def small_things():
    """What moves in the film besides people: clock hands, cups, coin, popcorn, paper, alarm clock, curry."""
    out = {}
    def make(n, f):
        s = Shape(); f(s); out[n] = s.done()
    make("hand_h", lambda s: s.box((0, 0.045, 0), (0.022, 0.12, 0.008), "1c1a1a", glow=0.3)); make("hand_m", lambda s: s.box((0, 0.070, 0.008), (0.014, 0.17, 0.008), "c8322f", glow=0.5))
    def cup(s):
        s.lathe([(0.001, 0), (0.055, 0), (0.070, 0.13), (0.066, 0.13), (0.001, 0.11)], "f4f0e4", n=16, glow=0.55); s.lathe([(0.0592, 0.03), (0.0672, 0.10)], "e8322a", n=16, glow=0.5)
        for d in (-0.02, 0.02):
            s.tube([(d, 0.10, 0), (d + 0.07, 0.29, 0.03)], 0.006, "d8b070", n=4, glow=0.5)
    make("cup", cup)
    make("coin", lambda s: s.lathe([(0.001, -0.008), (0.062, -0.008), (0.062, 0.008), (0.001, 0.008)], "ffcf3a", n=20, gloss=0.8, glow=0.7))
    def corn(s):
        for d in ((0, 0, 0), (0.016, 0.010, 0.004), (-0.014, 0.012, 0), (0.002, 0.020, 0.008)):
            s.ball(d, 0.017, "fff0b8", 7, glow=0.7)
    make("corn", corn)
    make("paper", lambda s: s.box((0, 0, 0), (0.20, 0.26, 0.004), "fbf6e6", glow=0.6))
    for i, c in enumerate(("d8352a", "5a9a3a", "f2c04a")):
        make(f"bit{i}", lambda s: s.ball((0, 0, 0), 0.026, c, 8, glow=0.55))
    def alarm(s):
        m = s.m.copy(); Shape.at(s, m @ mat((0, 0.13, 0), 0, pi / 2)); s.lathe([(0.001, -0.03), (0.115, -0.03), (0.115, 0.03), (0.001, 0.03)], "e8483a", n=24, glow=0.6); s.lathe([(0.001, 0.031), (0.095, 0.031), (0.001, 0.0315)], "fffaf0", n=24, glow=0.9); Shape.at(s, m)
        for d in (-1, 1):
            s.ball((d * 0.07, 0.255, 0), (0.042, 0.034, 0.042), "f2c04a", 10, gloss=0.6, glow=0.6); s.tube([(d * 0.05, 0.04, 0), (d * 0.09, 0.0, 0)], 0.012, "2a2624", n=5)
        s.tube([(0, 0.13, 0.04), (0, 0.20, 0.04)], 0.007, "1c1a1a", n=4); s.tube([(0, 0.13, 0.04), (0.045, 0.10, 0.04)], 0.007, "1c1a1a", n=4)
    make("alarm", alarm)
    return out


# ---- lamp light ------------------------------------------------------------------------------------------------------
def lamplight(solid, lights, rays=10, n=768):
    """Adds the light of every lamp to the vertices, with soft shadows: depth pictures around several points of each lamp."""
    import moderngl as gl
    from stickman.render import ClipRenderer, lens, look
    R = ClipRenderer(64, 64); c = R.c
    P, N = solid.v[:, :3].astype(float), solid.v[:, 3:6].astype(float)
    E = np.zeros((len(P), 3)); t = c.depth_texture((n, n)); fb = c.framebuffer([], t)
    vb, ib = c.buffer(solid.v.tobytes()), c.buffer(solid.f.tobytes())
    va = c.vertex_array(R.depth, [(vb, "3f 48x", "v")], ib)
    rng = np.random.default_rng(1); near, far = 0.05, 60.0
    A = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -(far + near) / (far - near), -2 * far * near / (far - near)], [0, 0, -1, 0]])
    glow = solid.v[:, 14] > 0.9
    for p, col, k, r in lights:
        reach = 5.2 if k < 6 else 16.0
        d = p - P; d2 = (d * d).sum(1); idx = np.flatnonzero(d2 < reach * reach)
        acc = np.zeros(len(idx)); L = max(1, rays)
        for _ in range(L):
            q = p + rng.normal(size=3) * r * 0.6
            w = q - P[idx]; l = np.linalg.norm(w, axis=1); cosn = np.einsum("ij,ij->i", w / l[:, None], N[idx])
            X = P[idx] + N[idx] * 0.035 - q
            for f, u in (((1, 0, 0), 0), ((-1, 0, 0), 0), ((0, 1, 1e-4), 1), ((0, -1, 1e-4), 1), ((0, 0, 1), 2), ((0, 0, -1), 2)):
                ax = np.abs(X); s_ = np.sign(f[u]); ok = np.flatnonzero((ax.argmax(1) == u) & (np.sign(X[:, u]) == s_) & (cosn > -0.2))
                if not len(ok):
                    continue
                V = look(q, q + np.array(f, float)); M = A @ V
                fb.use(); fb.clear(depth=1.0); c.enable_only(gl.DEPTH_TEST); R.put(R.depth, vp=M, model=np.eye(4)); va.render()
                z = np.frombuffer(t.read(alignment=1), "f4").reshape(n, n)
                h = np.c_[X[ok] + q, np.ones(len(ok))] @ M.T; g = h[:, :2] / h[:, 3:] * 0.5 + 0.5; g = np.clip((g * n).astype(int), 0, n - 1)
                zl = z[g[:, 1], g[:, 0]] * 2.0 - 1; dist = 2 * far * near / (far + near - zl * (far - near)); see = h[:, 3] < dist + 0.03 + 0.01 * h[:, 3]
                acc[ok] += see * np.maximum(cosn[ok] * 0.85 + 0.15, 0) / (0.95 + l[ok] ** 2)
        fall = np.maximum(0, 1 - d2[idx] / reach ** 2)
        E[idx] += (acc / L * fall * k)[:, None] * col
        # light that comes back from the walls: soft, from everywhere, only inside the same room
        room = (np.abs(P[idx, 1] - p[1]) < 2.8) & (d2[idx] < 12)
        if k < 6:
            E[idx] += (0.085 * k / (1 + 0.25 * d2[idx]) * room)[:, None] * (0.6 * col + 0.4 * col.mean())
    # vertex light: brightness smooth in the glow channel, hue in the colour
    E *= 0.98; E = E / (1 + 0.30 * E.max(1))[:, None]; m = E.max(1); hue = np.where(m[:, None] > 1e-5, E / np.maximum(m, 1e-5)[:, None], 1.0)
    keep = ~glow
    solid.v[keep, 8:11] *= hue[keep]; solid.v[keep, 14] += m[keep]
    return solid


def build():
    q = House()
    q.boards = q.boards
    for f in (outside, stair, thief, rakib, nusrat, tanvir, mim, sadia):
        f(q)
    solid = q.s.done(); lamplight(solid, q.lights)
    print("triangles", len(solid.f), "lamps", len(q.lights), "atlas row", q.a.y, flush=True)
    return dict(**small_things(), door=door(), world=Set(solid, MOOD, q.a.array(), centre=(-1, 5, -6), radius=30, probe=(1.8, 4.6, 1.5)))
