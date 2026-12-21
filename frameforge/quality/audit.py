"""Technical checks on the encoded cut and timed captions."""
from frameforge.editor.soundtrack_input import timings

import subprocess as sp, json, numpy as np
from pathlib import Path
from frameforge.examples.render import cuts, frame
from frameforge.editor.assemble import stamp

movie = "Three-Flashes-Harbor.mp4"


def probe(file):
    return json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", file]
        )
    )["streams"]


v, a = probe(movie)
assert (
    v["avg_frame_rate"] == "48/1"
    and int(v["width"]) == 1080
    and int(v["height"]) == 1920
)
assert int(v["nb_frames"]) == 3168 and abs(float(a["duration"]) - 66) < 1 / 48
assert all(
    int(probe(f"takes/{i:02}.mp4")[0]["nb_frames"]) == frame(y) - frame(x)
    for i, (x, y) in enumerate(zip(cuts, cuts[1:]))
)
words = timings()
captions = [
    l.split(",", 9)
    for l in Path("oneword.ass").read_text(encoding="utf-8").splitlines()
    if l.startswith("Dialogue:")
]
assert len(words) == len(captions)
for i, line in enumerate(captions):
    assert (
        line[1] == stamp(words[i][0])
        and len(line[-1].split("}")[-1].split()) == 1
        and line[2] > line[1]
    )
    if i:
        assert captions[i - 1][2] <= line[1]
raw = sp.check_output(
    [
        "ffmpeg",
        "-loglevel",
        "error",
        "-xerror",
        "-i",
        movie,
        "-vf",
        "scale=90:160",
        "-fps_mode",
        "passthrough",
        "-pix_fmt",
        "gray",
        "-f",
        "rawvideo",
        "-",
    ]
)
x = np.frombuffer(raw, np.uint8).reshape(-1, 160, 90)
assert len(x) == 3168
light = x.mean((1, 2))
delta = np.abs(np.diff(x.astype("int16"), axis=0)).mean((1, 2))
assert light.min() > 5
report = dict(
    frames=len(x),
    duration=float(v["duration"]),
    audio_seconds=float(a["duration"]),
    fps=48,
    resolution=[v["width"], v["height"]],
    shots=len(cuts) - 1,
    captions=len(captions),
    overlaps=0,
    mean_luminance_range=[light.min(), light.max()],
    unexpected_delta_frames=[
        int(t + 1)
        for t in np.where(delta > 30)[0]
        if t + 1 not in set(map(frame, cuts))
    ],
    static_half_seconds=[
        int(i) for i in range(len(delta) - 24) if delta[i : i + 24].max() < 0.03
    ],
)
print(report)
Path("audit.json").write_text(json.dumps(report, indent=2))
