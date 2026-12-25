"""Tells whether a finished piece of film still shows what the film says now.

key(F, fn, frames, fps, *settings) looks at every frame as it will be drawn: camera, lamps, fog, meshes, pictures of the people.
The people are drawn very small for it, so a piece costs a second or two to judge. A change of one scene changes only its pieces;
a change of the renderer changes all; captions, voices and dissolves change none, because they are laid over later.
"""
import dataclasses, hashlib
from pathlib import Path
import numpy as np

HERE = Path(__file__).parent
ENGINE = None


def engine():
    global ENGINE
    if ENGINE is None:
        h = hashlib.blake2b(digest_size=16)
        for f in sorted([HERE / "world.py", HERE / "compose.c", HERE / "compose.py", HERE / "develop.c", HERE / "rig.py", *(HERE / "textures").glob("*.jpg")]): h.update(f.name.encode() + f.read_bytes())
        ENGINE = h.hexdigest()
    return ENGINE


def add(h, x, big):
    if isinstance(x, np.ndarray):
        if x.nbytes > 200000:  # the ground and the houses are the same in every frame
            if id(x) not in big: big[id(x)] = x, hashlib.blake2b(np.ascontiguousarray(x).data, digest_size=16).digest()
            h.update(big[id(x)][1])
        else: h.update(repr((x.shape, x.dtype.str)).encode() + x.tobytes())
    elif dataclasses.is_dataclass(x):
        for f in dataclasses.fields(x): h.update(f.name.encode()); add(h, getattr(x, f.name), big)
    elif isinstance(x, dict):
        for k in sorted(x): h.update(str(k).encode()); add(h, x[k], big)
    elif isinstance(x, (list, tuple)):
        h.update(b"["); [add(h, y, big) for y in x]; h.update(b"]")
    elif isinstance(x, (float, np.floating)): h.update(repr(round(float(x), 7)).encode() + b";")
    else: h.update(repr(x).encode() + b";")


def key(F, fn, frames, fps, *settings):
    h = hashlib.blake2b((engine() + repr((list(frames)[:1], len(frames), fps, settings))).encode(), digest_size=16); big = {}; H, F.H = F.H, 180; F.PIC.clear()
    try:
        for i in frames: F.SEEN.clear(); add(h, fn(i / fps), big)
    finally: F.H = H; F.PIC.clear(); F.SEEN.clear()
    return h.hexdigest()
