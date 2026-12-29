"""The face of the order card: his own photograph, a red aim on it, and the price."""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

out = sys.argv[1]
W, H = 1520, 1720
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "video-2", "code", "fonts", "Anton-Regular.ttf")
c = Image.new("RGB", (W, H), (236, 231, 219))
d = ImageDraw.Draw(c)
x0, y0, x1, y1 = 130, 130, 1390, 1250
g = np.linspace(0, 1, y1 - y0)[:, None, None] * np.array((-46, -46, -44)) + np.array((126, 142, 166))
c.paste(Image.fromarray(np.broadcast_to(g, (y1 - y0, x1 - x0, 3)).astype("u1").copy()), (x0, y0))
p = Image.open(out + "/id.png")
import json                                                                               # noqa: E402
j = json.load(open(out + "/id.json"))
a = np.asarray(p.convert("RGBA")).copy()                                                  # no light between the chin and the scarf
Y, X = np.mgrid[:a.shape[0], :a.shape[1]].astype("f4")
X, Y = X - j["J"]["head"][0], Y - j["J"]["head"][1]
r = np.hypot(X, Y) / j["px"]
red = (a[..., 0].astype(int) - a[..., 1] > 50) & (a[..., 3] > 128)
a[(r > 41.5) & (r < 46) & (Y > 0) & (np.abs(X) < .66 * r * j["px"]) & ~red] = (11, 11, 15, 255)
p = Image.fromarray(a)
k = 2.1
q = p.resize((int(p.width * k), int(p.height * k)), Image.LANCZOS)
hx, hy = (v * k for v in j["J"]["head"])
lay = Image.new("RGBA", c.size)
lay.paste(q, (int(W / 2 - hx), int(680 - hy)))
m = Image.new("L", c.size, 0)
ImageDraw.Draw(m).rectangle((x0, y0, x1, y1), fill=255)
lay.putalpha(Image.fromarray((np.asarray(lay)[..., 3] * (np.asarray(m) > 0)).astype("u1")))
c.paste(lay, (0, 0), lay)
R = (208, 20, 18)
for r in (500, 310):
    d.ellipse((W / 2 - r, 680 - r, W / 2 + r, 680 + r), outline=R, width=26)
for s in (-1, 1):
    d.line((W / 2 + s * 235, 680, W / 2 + s * 560, 680), fill=R, width=26)
    d.line((W / 2, 680 + s * 235, W / 2, 680 + s * 540), fill=R, width=26)
d.rectangle((x0, y0, x1, y1), outline=(28, 28, 34), width=16)
s = 100
while ImageDraw.Draw(c).textlength("$1,000,000", font=ImageFont.truetype(FONT, s)) < 1300:
    s += 4
d.text((W / 2, 1488), "$1,000,000", font=ImageFont.truetype(FONT, s), fill=R, anchor="mm")
c.save(out + "/card.png")
