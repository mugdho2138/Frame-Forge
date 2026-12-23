"""Lettering in Bangla, Hindi, English or any script with a font: shop signs in one atlas, word captions with an ink edge."""
import unicodedata
from functools import lru_cache
from pathlib import Path
import numpy as np, uharfbuzz as hb
from PIL import Image, ImageDraw, ImageFilter
from stickman.stick import cr
from frameforge.paths import ROOT

FONTS = Path(__file__).with_name("fonts")
# First font that has the letter wins: captions and sign titles use the round heavy set, small print the plain one.
HEAVY = ("Montserrat_700Bold.ttf", "BalooDa2-ExtraBold-Bengali.ttf", "Baloo2-ExtraBold-Devanagari-Latin.ttf")
PLAIN = ("Montserrat_700Bold.ttf", "HindSiliguri-Bold-Bengali.ttf", "Hind-Bold-Devanagari-Latin.ttf")


@lru_cache(maxsize=2)
def stack(plain=False):
    """The fonts to try, in order. Any other .ttf or .otf put in stickman/fonts is tried last, so a new script needs no code."""
    first = PLAIN if plain else HEAVY
    files = [FONTS / f if (FONTS / f).exists() else ROOT / "fonts" / f for f in first]
    known = set(HEAVY + PLAIN)
    return files + sorted(f for f in FONTS.iterdir() if f.suffix.lower() in (".ttf", ".otf") and f.name not in known)


@lru_cache(maxsize=4096)
def font_for(ch, plain=False):
    for i, f in enumerate(stack(plain)):
        if _font(f)[0].get_nominal_glyph(ord(ch)):
            return i
    return None


def runs(text, plain=False):
    """Split into stretches one font can write. Spaces, joiners and vowel signs stay with the letters before them."""
    out = []
    for ch in text:
        i = font_for(ch, plain)
        if out and (ch in " \u200c\u200d" or unicodedata.category(ch)[0] == "M"):
            i = out[-1][0]
        if i is None:
            if ch in " \u200c\u200d":
                i = 0
            else:
                raise ValueError(f"no font in stickman/fonts can write {ch!r} (U+{ord(ch):04X}); add one that covers this script")
        if out and out[-1][0] == i:
            out[-1][1] += ch
        else:
            out.append([i, ch])
    return out


@lru_cache(maxsize=32)
def _font(path):
    f = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
    return f, f.face.upem


class _Pen:
    """Glyph outlines into a cairo path."""

    def __init__(self, k):
        self.k = k

    def moveTo(self, p):
        self.k.move_to(*p)

    def lineTo(self, p):
        self.k.line_to(*p)

    def curveTo(self, *p):
        self.k.curve_to(*p[0], *p[1], *p[2])

    def qCurveTo(self, c, e):
        x, y = self.k.get_current_point()
        self.k.curve_to(x + (c[0] - x) * 2 / 3, y + (c[1] - y) * 2 / 3, e[0] + (c[0] - e[0]) * 2 / 3, e[1] + (c[1] - e[1]) * 2 / 3, *e)

    def closePath(self):
        self.k.close_path()

    endPath = closePath


def shape(text, size, plain=False):
    """Shaped glyphs of one line: (font, glyph, x, y, scale) and the total width. Works the same on every system."""
    out, x = [], 0.0
    for b, s in runs(text, plain):
        font, upem = _font(stack(plain)[b])
        k = (size if b else size * 0.80) / upem  # Montserrat runs larger than the others
        buf = hb.Buffer(); buf.add_str(s); buf.guess_segment_properties()
        hb.shape(font, buf)
        for i, p in zip(buf.glyph_infos, buf.glyph_positions):
            out.append((font, i.codepoint, x + p.x_offset * k, p.y_offset * k, k))
            x += p.x_advance * k
    return out, x


def _paint(text, size, plain, pad, paint):
    glyphs, w = shape(text, size, plain)
    W, H = int(w + 2 * pad + size * 0.4), int(size * 1.9 + 2 * pad)
    s = cr.ImageSurface(cr.FORMAT_ARGB32, W, H)
    k = cr.Context(s)
    k.set_line_join(cr.LINE_JOIN_ROUND)
    for font, g, x, y, q in glyphs:
        k.save(); k.translate(pad + size * 0.2 + x, pad + size * 1.30 - y); k.scale(q, -q)
        font.draw_glyph_with_pen(g, _Pen(k)); k.restore()
    paint(k)
    s.flush()
    return np.frombuffer(bytes(s.get_data()), "u1").reshape(H, W, 4)[:, :, [2, 1, 0, 3]]


def letters(text, size, plain=False):
    """Alpha mask of one line, shaped so that conjuncts and vowel signs are right."""
    a = _paint(text, size, plain, 2, lambda k: (k.set_source_rgba(1, 1, 1, 1), k.fill()))[:, :, 3]
    im = Image.fromarray(np.ascontiguousarray(a))
    return im.crop(im.getbbox()) if im.getbbox() else im


def outlined(text, size, fill="ffffff", edge="141012", width=None, plain=False):
    """Word with a round ink edge and a soft drop, premultiplied 0 to 1."""
    w = width or max(3, size // 9)
    rgb = lambda c: [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]

    def paint(k):
        k.set_source_rgb(*rgb(edge)); k.set_line_width(2 * w); k.stroke_preserve(); k.set_source_rgb(*rgb(fill)); k.fill()
    a = _paint(text, size, plain, w * 3, paint)
    drop = np.array(Image.fromarray(np.ascontiguousarray(np.roll(a[:, :, 3], w // 2 + 2, 0))).filter(ImageFilter.GaussianBlur(w * 0.6))) / 255 * 0.45
    a = a / 255
    a = a + np.dstack([np.zeros((*drop.shape, 3)), drop]) * (1 - a[:, :, 3:])
    y, x = np.where(a[:, :, 3] > 0.02)
    return a[y.min():y.max() + 1, x.min():x.max() + 1]


@lru_cache(maxsize=128)
def caption(word, color="ffffff", size=150):
    """Premultiplied picture for Frame.overlay."""
    return (np.clip(outlined(word, size, color), 0, 1) * 255 + 0.5).astype("u1")


class Atlas:
    """Packs signs into one picture. put() returns uv (left, bottom, right, top) for Shape.quad."""

    def __init__(self, n=4096):
        self.n, self.im = n, Image.new("RGBA", (n, n), (255, 255, 255, 255))
        self.x = self.y = self.row = 4

    def put(self, im):
        w, h = im.size
        if self.x + w + 8 > self.n:
            self.x, self.y, self.row = 4, self.y + self.row + 8, 0
        if self.y + h + 8 > self.n:
            raise ValueError("the sign atlas is full")
        self.im.paste(im, (self.x, self.y))
        u = (self.x / self.n, (self.y + h) / self.n, (self.x + w) / self.n, self.y / self.n)
        self.x += w + 8
        self.row = max(self.row, h)
        return u

    def sign(self, text, sub="", bg="b3202a", fg="fff4d6", w=768, h=190, frame="", seed=0, wear=0.5):
        """A painted shop board, a little faded and streaked."""
        r = np.random.default_rng(seed + len(text))
        col = lambda c: tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
        y = np.linspace(1.10, 0.86, h)[:, None, None]
        im = Image.fromarray((np.clip(np.array(col(bg)) * y * np.ones((h, w, 1)), 0, 255)).astype("u1"))
        d = ImageDraw.Draw(im)
        if frame:
            d.rectangle((7, 7, w - 8, h - 8), outline=col(frame), width=7)
        m = letters(text, int(h * (0.52 if sub else 0.66)))
        k = min(1, (w - 60) / m.width, h * (0.62 if sub else 0.76) / m.height)
        m = m.resize((max(1, int(m.width * k)), max(1, int(m.height * k))), Image.LANCZOS)
        x0, y0 = (w - m.width) // 2, int(h * (0.40 if sub else 0.5) - m.height / 2)
        im.paste(tuple(int(c * 0.35) for c in col(bg)), (x0 + 4, y0 + 4), m); im.paste(col(fg), (x0, y0), m)
        if sub:
            q = letters(sub, int(h * 0.17), True); k = min(1, (w - 80) / q.width); q = q.resize((max(1, int(q.width * k)), max(1, int(q.height * k))))
            im.paste(col(fg), ((w - q.width) // 2, int(h * 0.83 - q.height / 2)), q)
        a = np.array(im).astype(float)
        n = np.repeat(np.array(Image.fromarray((r.random((1, w // 5)) * 255).astype("u1")).resize((w, 1), Image.BICUBIC)), h, 0) / 255
        g = np.array(Image.fromarray((r.random((h // 12 + 2, w // 12 + 2)) * 255).astype("u1")).resize((w, h), Image.BICUBIC)) / 255
        a *= (1 - wear * (0.20 * np.clip(n - 0.55, 0, 1) * np.linspace(0.3, 1.8, h)[:, None] + 0.22 * np.clip(g - 0.55, 0, 1)))[..., None]
        return self.put(Image.fromarray(np.clip(a, 0, 255).astype("u1")).convert("RGBA"))

    def array(self):
        return np.array(self.im)

    def packets(self, words, n=30, seed=2):
        """Small invented product fronts for shelves."""
        r = np.random.default_rng(seed)
        pal = ("d8352a", "f0b62a", "1f6fbf", "2f9a55", "f6f0e0", "ea6a22", "8a3f98", "1aa3a8", "c2185b", "7a4a2a")
        col = lambda c: tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
        out = []
        for i in range(n):
            w, h = 128, int(r.choice([128, 170, 190]))
            a, b, c = (col(pal[j]) for j in r.choice(len(pal), 3, replace=False))
            im = Image.new("RGB", (w, h), a); d = ImageDraw.Draw(im)
            k = i % 5
            if k == 0:
                d.rectangle((0, h * 0.62, w, h), fill=b); d.ellipse((34, h * 0.52, 94, h * 0.52 + 60), fill=c, outline=(255, 255, 255), width=3)
            elif k == 1:
                d.polygon([(0, h), (w, h * 0.45), (w, h)], fill=b); d.ellipse((60, h * 0.60, 116, h * 0.60 + 44), fill=c)
            elif k == 2:
                for j in range(0, w, 32):
                    d.rectangle((j, h * 0.55, j + 15, h), fill=b)
            elif k == 3:
                d.ellipse((-20, h * 0.35, w + 20, h * 1.35), fill=b); d.ellipse((38, h * 0.62, 90, h * 0.62 + 40), fill=c)
            else:
                d.rectangle((0, h * 0.44, w, h * 0.56), fill=c); d.rectangle((10, h * 0.62, w - 10, h * 0.92), fill=b)
            m = letters(words[i % len(words)], 56); q = min(1, 112 / m.width, h * 0.30 / m.height); m = m.resize((max(1, int(m.width * q)), max(1, int(m.height * q))), Image.LANCZOS)
            p = ((w - m.width) // 2, int(h * 0.24 - m.height / 2))
            light = sum(a) > 520
            im.paste((20, 16, 18) if light else (40, 10, 12), (p[0] + 2, p[1] + 2), m); im.paste((190, 24, 30) if light else (255, 250, 232), p, m)
            d.rectangle((0, 0, w - 1, h - 1), outline=tuple(int(x * 0.55) for x in a), width=3)
            out.append(self.put(im.convert("RGBA")))
        return out
