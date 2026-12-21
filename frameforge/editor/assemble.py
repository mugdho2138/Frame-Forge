from frameforge.editor.soundtrack_input import timings
import json, subprocess as sp, sys
from pathlib import Path


def stamp(t):
    t = round(t * 100)
    return f"0:{t//6000:02d}:{(t//100)%60:02d}.{t%100:02d}"


def captions():
    words = timings()
    f = open("oneword.ass", "w", encoding="utf-8")
    f.write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,Montserrat,114,&H00FFFFFF,&H00FFFFFF,&H00130909,&H74070814,-1,0,0,0,100,100,-2,0,1,8,5,5,30,30,30,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""")
    for i, (a, b, w, c) in enumerate(words):
        text = w.upper().strip(".,")
        assert len(text.split()) == 1
        sz = min(121, 900 // max(1, len(text)) + 17)
        color = (
            "53DFFF"
            if text
            in "FLASHED PIP PIP! MOM THREE ONE MINUTE BATTERY LIGHTHOUSE DEAD LOVE HOME EVERYTHING BAY LOOK SAFE WAIT! ROCKS! TONIGHT".split()
            else "FFFFFF"
        )
        pos = 1435 if a < 54.69 else 1502
        style = rf"{{\pos(536,{pos})\fs{sz}\1c&H{color}&\fscx90\fscy90\t(0,54,\fscx105\fscy105)\t(54,111,\fscx100\fscy100)}}"
        b = min(b + 0.065, words[i + 1][0] if i + 1 < len(words) else 66)
        f.write(f"Dialogue: 0,{stamp(a)},{stamp(b)},Main,,0,0,0,,{style}{text}\n")
    f.close()


if __name__ == "__main__":
    captions()
    if "--test" in sys.argv:
        sys.exit()
    Path("reel.txt").write_text(
        "".join(f"file 'takes/{j:02}.mp4'\n" for j in range(30))
    )
    sp.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            "reel.txt",
            "-i",
            "mix.wav",
            "-vf",
            "setpts=N/(48*TB),ass=oneword.ass:fontsdir=fonts",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-threads",
            "7",
            "-r",
            "48",
            "-crf",
            "16",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            "-metadata",
            "title=Three Flashes",
            "Three-Flashes-Harbor.mp4",
        ],
        check=True,
    )
