from frameforge.examples.movie import *
import sys, pathlib

pathlib.Path("rev").mkdir(exist_ok=True)
r = Renderer(324, 576)
for v in sys.argv[1:]:
    t = float(v)
    s = movie(t)
    raw = r.frame(s)
    Image.frombytes("RGB", (324, 576), raw).transpose(
        Image.Transpose.FLIP_TOP_BOTTOM
    ).save(f"rev/{t:05.2f}.png")
