"""Contact sheet of chosen moments, without encoding video.

python -m frameforge.quality.sheet MODULE out.jpg WIDTH shot:0.5,1.2 shot2:0.8
"""
import sys
from importlib import import_module
from frameforge.core.engine import Renderer, Image


def main(module, out, width, *picks):
    film, w = import_module(module), int(width)
    h, r, shots = w * 16 // 9, Renderer(w, w * 16 // 9), []
    for pick in picks:
        name, times = pick.split(":")
        for t in times.split(","):
            raw = r.frame(film.scene(float(t), name))
            shots.append(Image.frombytes("RGB", (w, h), raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM))
    n = min(len(shots), max(1, 2160 // w))
    sheet = Image.new("RGB", (w * n, h * -(-len(shots) // n)))
    for i, m in enumerate(shots):
        sheet.paste(m, (i % n * w, i // n * h))
    sheet.save(out, quality=92)


if __name__ == "__main__":
    main(*sys.argv[1:])
