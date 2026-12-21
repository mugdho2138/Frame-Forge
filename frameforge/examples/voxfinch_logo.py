"""Voxfinch channel logo.

python -m frameforge.examples.voxfinch_logo logo.png --size 1600
"""

import argparse
import numpy as np
from PIL import Image
from frameforge.characters import milo
from frameforge.core.cinematic import Film
from frameforge.core.engine import *
from frameforge.core.modeling import *


def scene():
    s = Film()
    s.t = 0
    s.fog = 0
    s.clouds = (9000.0, 9500.0, 0.0)
    s.cloud_steps = 1
    s.sun = unit(V(-0.55, 0.60, 0.90))
    s.sun_color = (2.75, 2.3, 1.8)
    s.ambient = 1.05
    g = np.linspace(-2.2, 2.2, 61)
    X, Y = np.meshgrid(g, g, indexing="ij")
    d = np.clip(np.hypot(X - 0.10, Y - 0.12) / 2.15, 0, 1)[..., None]
    col = np.array(rgb("2f8fe8")) * (1 - d) ** 1.5 + np.array(rgb("061a4a")) * (1 - (1 - d) ** 1.5)
    q = np.arange(60 * 61).reshape(60, 61)[:, :60].ravel()
    s.draw(
        Build()
        .add(
            np.stack([X * 14 - 10.7, Y * 14 + 0.73, X * 0 - 100.0], -1),
            np.tile(V(0, 0, 1), (3721, 1)),
            np.concatenate([np.stack([q, q + 61, q + 62], 1), np.stack([q, q + 62, q + 1], 1)]),
            col.reshape(-1, 3),
            rough=1,
        )
        .mesh(),
        shadow=False,
    )
    k = 0.37
    C = V(0, 0.985, 0)
    M = T(*C, 0, 0.40) @ np.diag([k, k, k, 1])
    milo.draw(s, M, (0.02, 0.05, -0.075), full=False)
    s.lamps = [
        (V(0.60, 1.35, -0.40), (0.75, 0.55, 0.32)),
        (V(-0.65, 1.15, -0.45), (0.38, 0.50, 0.75)),
    ]
    s.shadow = (V(0, 0.9, 0), 0.85)
    s.cam = (V(0.26, 0.93, 2.55), V(-0.012, 0.925, 0), 24.2, 2.32)
    s.aperture = 0.0012
    return s


def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("output")
    a.add_argument("--size", type=int, default=1600)
    a = a.parse_args()
    raw = Renderer(a.size, a.size).frame(scene())
    Image.frombytes("RGB", (a.size, a.size), raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(
        a.output
    )


if __name__ == "__main__":
    main()
