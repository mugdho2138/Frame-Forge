"""Put a prop next to its real counterpart before filming it.

python -m frameforge.quality.compare wagasa out.jpg [private_photo.jpg]

Shows four views over a 10 cm grid beside the reference facts, and the photo when one is given.
Keep photos in the private project. Look at silhouette, part count, thickness, joints and how light passes.
"""
import sys
import textwrap
from frameforge.core.cinematic import Film
from frameforge.core.engine import Renderer, Image, V, T
from frameforge.core.modeling import Build
from frameforge.environment import props
from frameforge.environment.blocks import look
from frameforge.physics.reference import REAL
from PIL import ImageDraw, ImageFont

# builder, size of the view in metres, height of the centre, transform for each view
SHOW = {
    "wagasa": (lambda i: props.umbrella((1, 1, 1, 0.35)[i]), 1.25, 0.55, (T(0, 0.80, 0, 0.5, 0, 0.25), T(0, 0.86, 0, -0.55), T(0, 0.86, 0), T(0, 0.86, 0))),
    "katana": (lambda i: props.katana(broken=0.4 if i == 3 else 0), 0.80, 0.36, (T(-0.22, 0.36, 0, 0, 0, -1.35) @ T(0, 0, 0, 0, 1.57), T(-0.22, 0.36, 0, 0, 0, -1.45) @ T(0, 0, 0, 0, 1.2), T(-0.22, 0.36, 0, 0, 0, -1.57) @ T(0, 0, 0, 0, 1.57), T(0, 0.36, 0, 0, 0, -1.4) @ T(0, 0, 0, 0, 1.57))),
    "tea_bowl": (lambda i: props.tea_bowl(gold=(0, 2, 1, 0)[i], glaze=("5b6f63", "5b6f63", "8c4a32", "33343a")[i]), 0.19, 0.04, (T(), T(), T(), T())),
    "paper_lantern": (lambda i: props.paper_lantern(light=(1.6, 1.6, 0.05, 0.6)[i]), 0.72, 0.36, (T(0, 0.62, 0), T(0, 0.62, 0, 0, 0, 0.18), T(0, 0.62, 0), T(0, 0.62, 0))),
}


def main(name, out, photo=None):
    make, size, mid, views = SHOW[name]
    fine, Build.fine = Build.fine, True
    r, tiles = Renderer(640, 480), []
    step = 0.10 if size > 0.3 else 0.01
    grid = Build().quad(V(-6, 0, -6), V(-6, 0, 6), V(6, 0, 6), V(6, 0, -6), "8f8b84", nrm=V(0, 1, 0))
    for i in range(-14, 15):
        for a, b in ((V(i * step, 0.0006 * size, 0), V(0.0035 * size, 0.0005 * size, 28 * step)), (V(0, 0.0006 * size, i * step), V(28 * step, 0.0005 * size, 0.0035 * size))):
            grid.box(a, b, "5e5b56", bevel=0)
    grid = grid.mesh()
    for i in range(4):
        s = Film()
        d = size * 2.1
        eye = ((0.75, 0.55, 0.85), (0.35, 0.10, 1.0), (0.0, 0.30, 1.1), (-0.6, 0.55, 0.9))[i]
        s.cam = V(eye[0] * d, mid + eye[1] * d, eye[2] * d), V(0, mid, 0), 30
        s.aperture, s.near = 0.0004, 0.01
        look(s, "noon", (0, mid, 0), size * 1.6, sun=((-0.5, 0.7, 0.5), (0.3, 0.7, -0.6), (-0.5, 0.7, 0.5), (0.5, 0.6, 0.3))[i], fog=0.0)
        s.draw(grid)
        s.draw(make(i), views[i])
        tiles.append(Image.frombytes("RGB", (640, 480), r.frame(s)).transpose(Image.Transpose.FLIP_TOP_BOTTOM))
    Build.fine = fine
    sheet = Image.new("RGB", (1920, 960), "#f2efe9")
    for i, m in enumerate(tiles):
        sheet.paste(m, (i % 2 * 640, i // 2 * 480))
    ref, d = REAL[name], ImageDraw.Draw(sheet)
    big, small = ImageFont.load_default(34), ImageFont.load_default(20)
    y = 24
    if photo:
        p = Image.open(photo).convert("RGB")
        p.thumbnail((600, 420))
        sheet.paste(p, (1300, 20))
        y = 40 + p.height
    d.text((1304, y), name.replace("_", " "), font=big, fill="#1c1a17")
    y += 54
    lines = [f"{k}: {a} to {b}" for k, (a, b) in ref.size.items()] + ["", f"grid: {step * 100:.0f} cm", "", *textwrap.wrap("Made: " + ref.made, 58), "", *textwrap.wrap("Moves: " + ref.moves, 58)]
    for line in lines:
        d.text((1304, y), line, font=small, fill="#3a362f")
        y += 27
    sheet.save(out, quality=92)
    print("source:", ref.source)


if __name__ == "__main__":
    main(*sys.argv[1:])
