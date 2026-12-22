"""Fast look at the motion of any film before the full render.

    python -m frameforge.pipeline.fast my_film:scene 0 60 --output test.mp4

my_film:scene is a function that takes a second and returns a Film or Stage. Frames are shared between
workers, one per processor core. The draft picture has smaller shadow maps, no edge multisampling and a
coarser level of detail; camera, acting, light and timing are those of the final picture.
"""
import argparse, importlib, os, subprocess, sys, tempfile, time
from pathlib import Path


def worker(scene, times, size, folder):
    """Draw numbered raw frames. times is a list of (number, second)."""
    from frameforge.core.engine import Renderer

    sys.path.insert(0, os.getcwd())
    name, func = scene.split(":")
    film = getattr(importlib.import_module(name), func)
    r = Renderer(*size)
    row = size[0] * 3
    for i, t in times:
        raw = r.frame(film(t))
        (Path(folder) / f"{i:06d}.rgb").write_bytes(b"".join(raw[k : k + row] for k in range(len(raw) - row, -1, -row)))


def render(scene, start, end, output, fps=10, size=(480, 270), workers=None, audio=None, draft=True):
    """Render scene(t) for start <= t < end and encode it. Returns the seconds it took."""
    if end <= start or fps <= 0:
        raise ValueError("end must be after start and fps must be positive")
    n = max(1, round((end - start) * fps))
    workers = max(1, min(n, workers or os.cpu_count() or 1))
    env = dict(os.environ, FRAMEFORGE_DRAFT="1" if draft else "0")
    if workers > 1:  # each worker draws on its own core instead of competing for all of them
        env.update(LP_NUM_THREADS="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    begun = time.time()
    with tempfile.TemporaryDirectory() as folder:
        jobs = [
            subprocess.Popen([sys.executable, "-m", __spec__.name if __spec__ else "frameforge.pipeline.fast", "--worker", str(k), str(workers), scene, str(start), str(end), "--fps", str(fps), "--size", f"{size[0]}x{size[1]}", "--output", folder], env=env)
            for k in range(workers)
        ]
        codes = [j.wait() for j in jobs]
        if any(codes):
            raise RuntimeError("a render worker failed; its message is above")
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}", "-r", str(fps), "-i", "-"]
        # The selected picture range owns the timeline, even after narration ends.
        if audio:
            cmd += ["-ss", str(start), "-i", str(audio), "-c:a", "aac", "-b:a", "128k",
                    "-af", f"apad,atrim=duration={n / fps}"]
        enc = subprocess.Popen([*cmd, "-c:v", "libx264", "-crf", "21", "-preset", "fast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(output)], stdin=subprocess.PIPE)
        for i in range(n):
            enc.stdin.write((Path(folder) / f"{i:06d}.rgb").read_bytes())
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError("ffmpeg could not encode the test")
    return time.time() - begun


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("scene", help="module:function")
    p.add_argument("start", type=float)
    p.add_argument("end", type=float)
    p.add_argument("--fps", type=float, default=10)
    p.add_argument("--size", default="480x270")
    p.add_argument("--workers", type=int)
    p.add_argument("--audio")
    p.add_argument("--full", action="store_true", help="final picture quality instead of the draft")
    p.add_argument("--output", default="fast_test.mp4")
    p.add_argument("--worker", nargs=2, type=int, help=argparse.SUPPRESS)
    a = p.parse_args()
    size = tuple(int(x) // 2 * 2 for x in a.size.lower().split("x"))
    if a.worker:
        k, of = a.worker
        n = max(1, round((a.end - a.start) * a.fps))
        worker(a.scene, [(i, a.start + i / a.fps) for i in range(k, n, of)], size, a.output)
    else:
        print(f"{a.output}: {render(a.scene, a.start, a.end, a.output, a.fps, size, a.workers, a.audio, not a.full):.0f} s")


if __name__ == "__main__":
    main()
