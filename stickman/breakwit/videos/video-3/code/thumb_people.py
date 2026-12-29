"""The two men for the thumbnails: drawn by cast.py, then given round form and a red and a blue edge of light."""
import json
import os
import re
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, *[".."] * 5)]
os.environ.setdefault("SABLE", os.path.join(HERE, *[".."] * 5, "_sable-ref"))
from stickman.live import people                                                                   # noqa: E402

C = people.library(HERE)
art, sable = C.v2.art, C.v2.sable
FLAT = dict(lh="flat", rh="flat")
POSES = dict(
    hit=("hitman", dict(view=40, face="cold", head=(2, 5, 0), lean=(7, 0), lw=(-.10, 1.02, .36), rw=(.22, 1.02, .34), **FLAT), 5.0),
    sab=("sable", dict(view=-40, face="calm", head=(-2, 4, 0), lean=(5, 0), lw=(-.22, 1.02, .34), rw=(.10, 1.02, .36), **FLAT), 5.0),
    hitd=("hitman", dict(view=40, face="cold", head=(2, 5, 0), lean=(7, 0)), 5.0),
    sabd=("sable", dict(view=-40, face="calm", head=(-2, 4, 0), lean=(5, 0)), 5.0),
    face=("sable", dict(view=-14, face="calm", head=(0, 2, 3), lean=(3, 0)), 9.0),
    sit=("sable", dict(view=0, face="calm", head=(0, 3, 0), lean=(4, 0), lw=(-.20, 1.02, .34), rw=(.20, 1.02, .34), **FLAT), 5.0),
    id=("sable", dict(view=0, face="serious", head=(0, 0, 0)), 5.0),
    man=("hitman", dict(view=0, face="cold", head=(0, 6, 0), lean=(4, 0)), 5.0),
)


def raster(svg, box, px):
    x, y, w, h = box
    return sable.raster(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w * px:.0f}" height="{h * px:.0f}" viewBox="{x} {y} {w} {h}">{svg}</svg>').copy()


def lit(ch, form=1.15, red=1.1, blue=1.1, side=1, px=5):
    """side 1: the red light stands on the left. The drawing itself does not change."""
    a = C.v2.shade(ch, form)
    n = art.light(ch, rim_k=0)
    b = art.light(ch, rim=(.40, .66, 1.0), rim_dir=(.9 * side, -.35), rim_k=blue)
    r = art.light(ch, rim=(1.0, .10, .07), rim_dir=(-.85 * side, .25), rim_k=red)
    al = np.asarray(a[..., 3], "f4")
    al = al / max(1.0, float(al.max()))
    for q in (b, r):                                                                              # soft, so that no seam shows on a white head
        d = np.clip(q - n, 0, 1)[..., :3].astype("f4") * al[..., None]
        d = cv2.GaussianBlur(d, (0, 0), 3.2 * px) / np.maximum(cv2.GaussianBlur(al, (0, 0), 3.2 * px), .05)[..., None]
        a[..., :3] = np.clip(a[..., :3] + d, 0, 1)
    return a.astype("f4")


def make(name, box=(-230, -640, 460, 560), **k):
    who, p, px = POSES[name]
    s, J = C.figure(who, C.Pose(**p)) if who == "hitman" else C.sable_svg(C.Pose(**p))
    s = re.sub(r'stroke-width="([\d.]+)"', lambda g: f'stroke-width="{float(g[1]) * .85:.2f}"', s)
    a = lit(raster(s, box, px), px=px, **k)
    return a, px, {j: [(v[0] - box[0]) * px, (v[1] - box[1]) * px] for j, v in J.items() if np.ndim(v) and len(v) == 2}


def main(out, names):
    os.makedirs(out, exist_ok=True)
    for n in names:
        a, px, J = make(n, side=-1 if n.startswith("hit") else 1)
        C.v2.save(f"{out}/{n}.png", a)
        json.dump(dict(px=px, J={k: list(map(float, v)) for k, v in J.items()}), open(f"{out}/{n}.json", "w"))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:] or list(POSES))
