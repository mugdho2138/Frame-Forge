from frameforge.examples.movie import *
from pathlib import Path
import sys, time, subprocess as sp

fps = 48
cuts = [
    0,
    2.01,
    3.85,
    7,
    10.83,
    12.89,
    15.36,
    16.86,
    19.46,
    21.21,
    22.67,
    25.1,
    26.98,
    29.41,
    31.82,
    33.33,
    35.01,
    36.83,
    39.71,
    43.04,
    45.71,
    47.19,
    48.8,
    49.64,
    51.71,
    54.7,
    56.71,
    59.73,
    62.43,
    63.81,
    66,
]


def frame(t):
    return int(np.ceil(t * fps - 1e-6))


if __name__ == "__main__":
    start = time.monotonic()
    r = Renderer(1080, 1920)
    Path("takes").mkdir(exist_ok=True)
    for j in range(int(sys.argv[1]), int(sys.argv[2])):
        path = Path(f"takes/{j:02}.mp4")
        p = sp.Popen(
            [
                "ffmpeg",
                "-y",
                "-loglevel",
                "error",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-s",
                "1080x1920",
                "-r",
                str(fps),
                "-i",
                "-",
                "-vf",
                "vflip",
                "-threads",
                "3",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "15",
                "-pix_fmt",
                "yuv420p",
                "-video_track_timescale",
                "48000",
                f"takes/temp{sys.argv[1]}.mp4",
            ],
            stdin=sp.PIPE,
        )
        for i in range(frame(cuts[j]), frame(cuts[j + 1])):
            p.stdin.write(r.frame(movie(i / fps)))
        p.stdin.close()
        assert p.wait() == 0
        Path(f"takes/temp{sys.argv[1]}.mp4").replace(path)
        print(j, time.monotonic() - start, flush=True)
