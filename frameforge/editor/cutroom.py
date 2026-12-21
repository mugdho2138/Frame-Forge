"""Local production cache and frame-accurate edits. No external API calls."""

from pathlib import Path
from dataclasses import dataclass
import json, hashlib, os, subprocess as sp, tempfile
import numpy as np


def inspect_clip(path):
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=nb_frames,width,height,r_frame_rate",
        "-of",
        "json",
        str(path),
    ]
    raw = sp.check_output(cmd, stderr=sp.DEVNULL)
    data = json.loads(raw)["streams"][0]
    from fractions import Fraction

    return (
        int(data["nb_frames"]),
        int(data["width"]),
        int(data["height"]),
        Fraction(data["r_frame_rate"]),
    )


def bake(cache, name, dependencies, settings, render):
    """Call render(temp_path) only on a cache miss. Pin every input in the dependency list."""
    if not name or Path(name).name != name or not dependencies:
        raise ValueError("name and dependencies required")
    cache = Path(cache)
    cache.mkdir(exist_ok=True, parents=True)
    digest = hashlib.sha256(
        json.dumps(settings, sort_keys=True, allow_nan=False).encode()
    )
    for file in sorted(map(Path, dependencies)):
        digest.update(str(file).encode() + b"\0")
        with file.open("rb") as f:
            digest.update(hashlib.file_digest(f, "sha256").digest())
    path = cache / (name + "-" + digest.hexdigest()[:24] + ".mp4")
    target = tuple(settings[k] for k in ("frames", "width", "height", "fps"))
    if path.is_file():
        try:
            if inspect_clip(path) == target:
                return path
        except (sp.CalledProcessError, KeyError, ValueError, IndexError):
            pass
    fd, tmp = tempfile.mkstemp(dir=cache, suffix=".mp4")
    os.close(fd)
    try:
        render(Path(tmp))
        if inspect_clip(tmp) != target:
            raise ValueError("render length, size or fps mismatch")
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)
    return path


def curve(x, ramp=0.12):
    """Ease at both ends with constant velocity through the middle."""
    if not 0 < ramp < 0.5:
        raise ValueError("ramp must be between zero and one half")
    x = np.clip(x, 0.0, 1.0)
    f = np.where(
        x < ramp,
        x * x / (2 * ramp),
        np.where(x > 1 - ramp, 1 - ramp - (1 - x) ** 2 / (2 * ramp), x - ramp / 2),
    )
    return f / (1 - ramp)


@dataclass(frozen=True)
class Edit:
    path: str
    start: int
    stop: int
    frames: int
    reverse: bool = False

    def indices(self):
        n = self.stop - self.start
        if self.start < 0 or n < 2 or self.frames < 2:
            raise ValueError("invalid trim")
        if self.reverse and (n - 1) > (self.frames - 1) * 0.88 * 1.85:
            raise ValueError("reverse is too fast")
        x = np.linspace(0, 1, self.frames)
        if self.reverse:
            x = 1 - curve(x)
        return self.start + (n - 1) * x

    def audio(self, src, rate, fps):
        """Supply isolated effects, never the narrator or score."""
        if rate % fps:
            raise ValueError("audio rate must divide into whole frames")
        ratio = rate // fps
        x = self.indices()
        if len(src) < self.stop * ratio:
            raise ValueError("short effects stem")
        out = np.arange(self.frames * ratio)
        idx = np.interp(
            out,
            np.arange(self.frames) * ratio + ratio / 2 - 0.5,
            x * ratio + ratio / 2 - 0.5,
        )
        if not self.reverse and self.frames == self.stop - self.start:
            return src[self.start * ratio : self.stop * ratio].copy()
        lo = np.floor(idx).astype(int)
        f = idx - lo
        if src.ndim == 2:
            f = f[:, None]
        return src[lo] * (1 - f) + src[np.minimum(lo + 1, len(src) - 1)] * f

    def pixels(self, width, height, fps, limit=640 * 1024**2):
        """Yield YUV420 planes. Decode forward once. Only cache a trimmed reverse interval."""
        n, w, h, hz = inspect_clip(self.path)
        if (w, h, hz) != (width, height, fps) or n < self.stop or w % 2 or h % 2:
            raise ValueError("source format or range")
        size = w * h * 3 // 2
        if self.reverse and (self.stop - self.start) * size > limit:
            raise ValueError("split long reverse clip")
        indices = self.indices() - self.start
        cmd = [
            "ffmpeg",
            "-v",
            "error",
            "-threads",
            "2",
            "-ss",
            str(self.start / fps),
            "-i",
            str(self.path),
            "-frames:v",
            str(self.stop - self.start),
            "-pix_fmt",
            "yuv420p",
            "-f",
            "rawvideo",
            "-",
        ]
        p = sp.Popen(cmd, stdout=sp.PIPE)
        buf = {}
        hi = -1
        try:
            for t in indices:
                j = int(np.floor(t))
                k = min(self.stop - self.start - 1, j + 1)
                while hi < k:
                    data = p.stdout.read(size)
                    if len(data) != size:
                        raise ValueError("truncated frame")
                    hi += 1
                    buf[hi] = np.frombuffer(data, np.uint8)
                    if not self.reverse:
                        buf.pop(hi - 2, None)
                a = t - j
                if a < 0.01:
                    yield buf[j]
                elif a > 0.99:
                    yield buf[k]
                else:
                    yield (
                        buf[j].astype("f") * (1 - a) + buf[k].astype("f") * a + 0.5
                    ).astype("uint8")
            if p.wait():
                raise RuntimeError("decoder failed")
        finally:
            p.stdout.close()
            if p.poll() is None:
                p.terminate()
                p.wait()
