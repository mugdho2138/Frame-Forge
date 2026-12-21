"""Render an edit from previously baked clean shots, with optional word captions and sound."""

from frameforge.editor.cutroom import Edit
from pathlib import Path
from math import sin, cos, pi
import subprocess as sp, json, argparse
import numpy as np
import tempfile, shutil


def stamp(t):
    cs = round(t * 100)
    return f"{cs//360000}:{cs//6000%60:02}:{cs//100%60:02}.{cs%100:02}"


def captions(words, duration, path, accent=()):
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,Montserrat,131,&H00FFFFFF,&H00FFFFFF,&H00000000,&H66000000,-1,0,0,0,98,105,-2,0,1,11,4,5,30,30,30,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    last = 0
    with open(path, "w", encoding="utf8") as f:
        f.write(header)
        for i, row in enumerate(words):
            a, b, word = row[:3]
            if (
                not last <= a < b <= duration + 0.001
                or not word.strip()
                or len(word.split()) != 1
                or any(c in word for c in "{}\\\n\r")
            ):
                raise ValueError(f"invalid word at {a}")
            last = b
            text = word.upper().strip(".,")
            size = min(138, 1230 // max(len(text), 1))
            color = "51DFFF" if text in accent else "FFFFFF"
            tags = rf"{{\pos(534,1458)\fs{size}\1c&H{color}&\fscx94\fscy100\t(0,65,\fscx98\fscy105)}}"
            b = min(b + 0.08, words[i + 1][0] if i + 1 < len(words) else duration)
            f.write(f"Dialogue: 0,{stamp(a)},{stamp(b)},Main,,0,0,0,,{tags}{text}\n")


def timeline(clips, w, h, fps, extra=(), fade=0.14, progress=False):
    cuts = {}
    offset = 0
    for n, clip in enumerate(clips):
        if n:
            w0 = min(round(fade * fps), clip.frames // 3, clips[n - 1].frames // 3)
            if w0:
                cuts[offset] = (
                    w0,
                    0.17 if clips[n - 1].reverse != clip.reverse else 0.015,
                )
        offset += clip.frames
    for t in extra:
        cuts[round(t * fps)] = (round(0.09 * fps), 0.025)
    size = w * h

    def stream():
        i = 0
        for clip in clips:
            if progress:
                print("Edit", i, clip.path, clip.reverse, flush=True)
            for j, raw in enumerate(clip.pixels(w, h, fps)):
                if clip.reverse:
                    # Keep the face clear. Grade the reverse pass in the chroma planes.
                    strength = min(1, (j + 1) / 7, (clip.frames - j) / 7)
                    out = raw.copy()
                    out[size : size + size // 4] = (
                        (
                            raw[size : size + size // 4] * 0.85
                            + (0.15 * 128 + 12 * strength)
                        )
                        .clip(0, 255)
                        .astype("uint8")
                    )
                    out[size + size // 4 :] = (
                        (raw[size + size // 4 :] * 0.85 + (0.15 * 128 - 9 * strength))
                        .clip(0, 255)
                        .astype("uint8")
                    )
                    raw = out
                yield raw
                i += 1

    it = stream()
    buf = {}
    radius = max((a for a, _ in cuts.values()), default=1)
    for i in range(offset):
        for j in range(i + radius if i else 0, min(i + radius + 1, offset)):
            buf[j] = next(it)
        c = buf[i]
        for cut, (k, flash) in cuts.items():
            d = i - cut + 0.5
            if abs(d) >= k:
                continue
            f = (1 - cos(pi * (0.5 + d / (2 * k)))) / 2
            first = buf[min(i, cut - 1)]
            last = buf[max(i, cut)]
            c = first.astype("f") * (1 - f) + last.astype("f") * f
            g = sin(pi * f) * flash
            c[:size] = c[:size] * (1 - g) + 228 * g
            c = c.astype("uint8")
            break
        yield c
        buf.pop(i - radius, None)
    if next(it, None) is not None:
        raise ValueError("edit length mismatch")


def export(
    clips,
    output,
    *,
    width=810,
    height=1440,
    fps=60,
    mix=None,
    words=None,
    accent=(),
    extra=(),
    fonts=None,
    draft=False,
):
    n = sum(c.frames for c in clips)
    if width * 16 != height * 9 or not clips:
        raise ValueError("use portrait 9:16 sources")
    for clip in clips:
        clip.indices()
    with tempfile.TemporaryDirectory() as tmp:
        fpath = Path(tmp)
        vf = "null" if draft else "scale=1080:1920:flags=lanczos"
        if words:
            captions(words, n / fps, fpath / "words.ass", accent)
            shutil.copytree(fonts or Path(__file__).resolve().parents[2] / "fonts", fpath / "fonts")
            vf += ",ass=words.ass:fontsdir=fonts"
        vf += f",fade=t=out:st={max(0,n/fps-.42)}:d=0.42"
        args = [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "yuv420p",
            "-s",
            f"{width}x{height}",
            "-r",
            str(fps),
            "-i",
            "-",
        ]
        if mix:
            args += [
                "-i",
                str(Path(mix).resolve()),
                "-af",
                f"volume=-0.9dB,apad,atrim=duration={n/fps}",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
            ]
        args += [
            "-filter_threads",
            "2",
            "-vf",
            vf,
            "-c:v",
            "libx264",
            "-threads",
            "4",
            "-preset",
            "veryfast",
            "-crf",
            "17",
            "-movflags",
            "+faststart",
            str(Path(output).resolve()),
        ]
        p = sp.Popen(args, stdin=sp.PIPE, cwd=tmp)
        try:
            for raw in timeline(clips, width, height, fps, extra, progress=True):
                p.stdin.write(raw)
        finally:
            p.stdin.close()
            code = p.wait()
        if code:
            raise RuntimeError("encode failed")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest")
    ap.add_argument("output")
    opt = ap.parse_args()
    data = json.loads(Path(opt.manifest).read_text(encoding="utf8"))
    clips = [Edit(**c) for c in data.pop("clips")]
    if data.get("words"):
        data["words"] = json.loads(Path(data["words"]).read_text(encoding="utf8"))
    export(clips, opt.output, **data)
