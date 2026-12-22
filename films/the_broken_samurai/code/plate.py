"""Render a clean native 1080p Samurai plate directly to MP4, without JPEGs or titles."""
import argparse
from pathlib import Path
import subprocess
import time

import numpy as np
from clockwork import LEN, story
from onetake import Renderer, film_at, glide


def stages(start, count, fps):
    for i in range(count):
        o = start + i / fps
        t = story(o)
        x = glide((t - 66.1) / 1.9) if t > 66.1 else 0
        yield film_at(t, x >= 1, o)
        if 0 < x < 1:
            yield film_at(t, True, o)


def plates(renderer, start, count, fps, pipeline=None):
    frames = renderer.frames(stages(start, count, fps), pipeline=pipeline)
    try:
        for i in range(count):
            o = start + i / fps
            t = story(o)
            x = glide((t - 66.1) / 1.9) if t > 66.1 else 0
            raw = next(frames)
            fade = (glide(o) * (1 - glide((t + .45) / .35) * (1 - glide((t - .1) / .6)))
                    * (1 - glide((t - 34.95) / .33) * (1 - glide((t - 35.65) / .6)))
                    * (1 - glide((o - LEN + .7) / .65)))
            if 0 < x < 1 or fade != 1:
                a = np.frombuffer(raw, np.uint8).astype("f4")
                if 0 < x < 1:
                    a *= 1 - x
                    a += np.frombuffer(next(frames), np.uint8).astype("f4") * x
                raw = np.clip(a * fade, 0, 255).astype("u1").tobytes()
            yield raw
    finally:
        frames.close()


def render(path, start, count, fps):
    if fps <= 0 or count <= 0 or not 0 <= start or start + (count - 1) / fps >= LEN:
        raise ValueError("Choose a positive frame range inside the opening")
    path = Path(path)
    if path.exists():
        raise FileExistsError(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    begin = time.perf_counter()
    r = Renderer(1920, 1080)
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-n", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", "1920x1080", "-r", str(fps), "-i", "-", "-vf", "vflip,scale=out_color_matrix=bt709",
           "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p",
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
           "-movflags", "+faststart", str(path)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as p:
        for i, rgb in enumerate(plates(r, start, count, fps), 1):
            p.stdin.write(rgb)
            if i == 1:
                first = time.perf_counter()
            if i % 60 == 0:
                print(f"{i}/{count}", flush=True)
    if p.returncode:
        raise RuntimeError("FFmpeg failed")
    end = time.perf_counter()
    print(f"{count} frames in {end-begin:.2f}s including setup and encode")
    if count > 1:
        print(f"{(count-1)/(end-first):.2f} fps after first frame including encoder flush")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--start", type=float, default=0, help="seconds from start of edit")
    parser.add_argument("--frames", type=int, default=30)
    parser.add_argument("--fps", type=int, default=30)
    args = parser.parse_args()
    render(args.output, args.start, args.frames, args.fps)
