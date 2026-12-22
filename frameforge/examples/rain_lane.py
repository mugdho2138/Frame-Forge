"""Rain Lane: one unbroken shot that shows the block style, a real paper umbrella, real rain and a flowing camera.

python -m frameforge.examples.rain_lane out.mp4 [WIDTH] [FPS]     or still.png with a time: out.png WIDTH 3.2
"""
import sys
from functools import lru_cache
import numpy as np
from math import sin, pi
from frameforge.core.cinematic import Film
from frameforge.core.engine import V, T, unit
from frameforge.core.modeling import Build
from frameforge.characters.folk import *
from frameforge.characters.wardrobe import kimono, haori
from frameforge.environment import props
from frameforge.environment.blocks import World, slab, tree, fallen, look, mirror, water
from frameforge.physics.carry import Carried
from frameforge.physics import weather
from frameforge.cinema.flow import Move

SECONDS, SPEED, HAND = 7.0, 0.88, -1
WIND = lambda t: V(0.9 + 0.5 * sin(1.1 * t) + 2.4 * np.exp(-((t - 4.1) / 0.45) ** 2), 0, 0.3)
LANTERNS = ((-2.25, 3.05, 0.6), (2.25, 3.05, -2.6), (-2.25, 3.05, -6.0), (2.25, 3.05, -9.5))
OLD, WOOD_, STONE_ = "4a2f1f", "6e4a30", "7c8085"


@lru_cache(maxsize=1)
def sets():
    w, side, g, land, leaf = World(), World(), Build(), Build(), Build()
    for x in range(-22, 23):
        for z in range(-44, 12):
            if not -3 <= x < 3:
                side.put(x, -1, z, "4c6636", "grass")
    side.build(land)
    houses = [(-9, -3, 5, 4), (3, -7, 6, 5), (-9, -11, 7, 4), (3, -16, 8, 4), (-10, -21, 9, 5), (3, -26, 9, 5)]
    for n, (x, z, d, h) in enumerate(houses):
        q = 1 if x < 0 else -1
        W, wall = 6, ("e4d8c0", "d8c8aa", "cfc4b4")[n % 3]
        w.fill((x, 0, z), (x + W, 1, z + d), STONE_, "brick")
        w.fill((x, 1, z), (x + W, h, z + d), wall, "noise")
        fx = x + W if q > 0 else x
        for k in range(d - 1):
            if k % 2 == 0:
                zc = z + k + 1
                slab(g, (fx + q * 0.03, 1.95, zc), (0.10, 1.5, 1.35), "f0c48a", "shoji", 0.75 if (k + n) % 3 else 0.12)
                for a in (-0.72, 0.72):
                    slab(g, (fx + q * 0.07, 1.95, zc + a), (0.14, 1.7, 0.10), OLD, "log")
                for y in (1.12, 2.78):
                    slab(g, (fx + q * 0.08, y, zc), (0.16, 0.12, 1.62), OLD, "plank")
        for a in (0.12, d - 0.12):
            slab(g, (fx, h / 2, z + a), (0.34, h, 0.34), OLD, "log", bev=0.03)
        slab(g, (fx + q * 0.16, 0.92, z + d / 2), (0.72, 0.16, d), WOOD_, "plank", bev=0.02)
        for k in range(8):  # stepped tile roof running along the lane
            y, e = h + 0.02 + 0.26 * k, 1.0 - 0.42 * k
            slab(g, (x + W / 2, y, z + d / 2), (W + 2 * e if e > -W / 2 + 0.3 else 0.6, 0.28, d + 1.1), ("35454e", "3b4b54")[k % 2], "tile", bev=0.03)
        slab(g, (x + W / 2, h + 2.12, z + d / 2), (0.62, 0.34, d + 1.3), "28353d", "tile", bev=0.04)
    for z in range(-44, -30):
        for x in range(-22, 23):
            H = int(4 + 4 * sin(x * 0.21 + 1) + 3 * sin(x * 0.5) + (-30 - z) * 0.7)
            for y in range(max(0, H - 3), max(0, H)):
                w.put(x, y, z, "4d6a4c", "turf")
    w.build(g)
    for x, y, z in LANTERNS:  # posts
        q = np.sign(x)
        slab(g, (x + q * 0.45, 1.75, z), (0.14, 3.5, 0.14), OLD, "log", bev=0.02)
        slab(g, (x + q * 0.10, 3.36, z), (0.95, 0.10, 0.10), OLD, "plank", bev=0.02)
        slab(g, (x + q * 0.45, 0.12, z), (0.40, 0.24, 0.40), STONE_, "brick", bev=0.03)
        g.tube([V(x, 3.32, z), V(x, 3.06, z)], 0.006, "1b1613", 6)
    tree(g, leaf, (3.9, 0, 1.6), 5.2, "cherry", 5, 1.1, lean=(-0.20, 0.0))
    tree(g, leaf, (-4.0, 0, -8.6), 5.6, "cherry", 9, 1.0, lean=(0.20, 0.0))
    fallen(land, (2.0, 0, 1.4), 1.3, 500)
    return g.mesh(), leaf.mesh(), land.mesh(), water(-3, -44, 3, 12, 0.0, "3a4249", wet="stone")


@lru_cache(maxsize=1)
def walker():
    k = Kit(21)
    s = "c89068"
    face(k, s, eyes="3a2a1c", brow="2a211c", age=0.35, stubble=0.5)
    hair(k, "short", "221a16")
    kimono(k, "39465c", inner="e2dac6", edge="222c3e", hakama="2c2f38", sash="7a3a26", skin=s, seed=8)
    haori(k, "4c3d33")
    hands(k, s)
    return k.mesh()


Z0 = -4.6


def root(t):
    return T(0, 0, Z0 + SPEED * t)


def body(t):
    w = walk(SPEED * t, stride=0.50, swing=0.30, carry=HAND)
    hip = w["hip"]
    w["arms"][HAND] = hold(HAND, (-0.260, 1.590 + hip[1] * 0.75, 0.235), (0.10, 0.35, 1), (1, 0, 0), (-0.8, -1, 0.1))
    up = 0.35 * float(np.clip((t - 4.7) / 0.8, 0, 1)) ** 2
    return pose(**{**w, "head": (w["head"][0] - 0.30 * up, w["head"][1], 0)}, curl={HAND: 1.38, -HAND: 0.55}, thumb={HAND: (0.9, 0.5)}, look=(0, up), blink=blink_at(t, 3), brow=(0.9 * up, 0.10), mouth=(0, 0.75 * up, 0))


def grip(t):
    W = root(t) @ body(t)[ARM[HAND][2]]
    return (W @ V(0.006, -0.108, 0.010, 1))[:3]


@lru_cache(maxsize=1)
def carried():
    return Carried(grip, SECONDS + 0.2, wind=WIND)


def umbrella_at(t):
    c = carried()
    return c.matrix(t, grip(t), lean=(0.03, -0.04), yaw=0.4, local=(0, props.GRIP * props.FIT, 0)) @ np.diag([props.FIT] * 3 + [1.0]), 0.985 + c.spring(t)


def clearance(t):
    """Paper to hair, checked by the tests on every sampled frame."""
    H = root(t) @ body(t)[HEAD]
    return props.head_room(*umbrella_at(t), [(H @ V(x, 0.54, z, 1))[:3] for x in (-0.24, 0.24) for z in (-0.23, 0.23)])


def rim(t):
    m, o = umbrella_at(t)
    return props.rib_tips(o) @ m[:3, :3].T + m[:3, 3]


@lru_cache(maxsize=1)
def camera():
    return Move(
        (0.0, (1.15, 0.55, 0.9), (0, 0.10, 0), 40),
        (2.4, (0.95, 1.20, 1.55), (0, 0.16, 0), 40),
        (4.6, (0.20, 1.38, 2.25), (0, 0.20, 0), 42),
        (SECONDS, (-0.42, 1.30, 3.35), (0.02, 0.36, 0), 38),
        subject=lambda t: V(0, 1.32, Z0 + SPEED * t),
    )


def scene(t, *_, exposure=1 / 60):
    s = Film()
    s.t = t
    B, M = body(t), root(t)
    face_ = (M @ B[HEAD] @ V(0, 0.22, 0.2, 1))[:3]
    s.cam = camera().camera(t, focus=face_)
    s.aperture = 0.007
    look(s, "rain", (0, 1.5, face_[2] - 1.5), 9.0)
    U, o = umbrella_at(t)
    sway = [Tilt(i, t) for i in range(len(LANTERNS))]
    s.lamps = [((T(*p) @ q @ V(0, -0.27, 0, 1))[:3], (1.45, 0.72, 0.27), 1.7) for p, q in zip(LANTERNS, sway)]
    s.lamps += [(face_ + V(0.7, 0.35, 1.5), (0.20, 0.22, 0.26), 1.4)]
    g, leaf, land, wet = sets()
    s.draw(land)

    def draw(R, **o_):
        s.draw(g, R, **o_)
        s.draw(leaf, R, **o_)
        for p, q in zip(LANTERNS, sway):
            s.draw(props.paper_lantern(), R @ T(*p) @ q, shadow=False)
        s.draw(walker(), R @ M, bones=B, **o_)
        s.draw(props.umbrella(o, paper="b8472e", ring="e6dcc4"), R @ U, **o_)

    mirror(s, draw, wet)
    crown = U[:3, 3]
    cover = [(tuple(crown), 0.57 * props.FIT, 0.24 * props.FIT)]
    w = WIND(t)
    weather.rain(s, t, (0, 0, face_[2] + 0.2), n=4200, half=(4.2, 3.4, 5.5), mm=2.0, wind=w * 0.8, covers=cover, shutter=exposure)
    weather.drips(s, t, rim, every=2.6, shutter=exposure)
    return s


def Tilt(i, t):
    w = WIND(t)[0]
    return T(0, 0, 0, 0.03 * sin(2.3 * t + i), 0, 0.022 * w + 0.03 * sin(2.6 * t + 1.7 * i))


def main(out, width=960, x=None):
    from frameforge.core.engine import Renderer, Image
    import subprocess as sp
    if x is None:
        x = 60 if out.endswith(".mp4") else SECONDS / 2
    W = int(width)
    H = W * 9 // 16 // 2 * 2
    r = Renderer(W, H)
    if not out.endswith(".mp4"):
        Image.frombytes("RGB", (W, H), r.frame(scene(float(x)))).transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(out, quality=94)
        return
    fps = int(x)
    p = sp.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-vf", "vflip", "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=sp.PIPE)
    prev = None
    for i in range(int(SECONDS * fps)):
        s = scene(i / fps, exposure=0.5 / fps)
        s.prev, s.shutter = prev, 0.5
        prev = s.cam[:3]
        p.stdin.write(r.frame(s))
    p.stdin.close()
    if p.wait():
        raise SystemExit("encode failed")


if __name__ == "__main__":
    main(*sys.argv[1:])
