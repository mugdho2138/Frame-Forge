"""Original underscoring, footfalls, firefly chimes and forest air."""

from pathlib import Path
import subprocess
import numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter, sosfilt
from frameforge.examples.firefly import siblings

R = 48000
out = np.zeros((10 * R, 2))
rng = np.random.default_rng(843)


def times(d):
    return np.arange(round(d * R)) / R


def mix(t, x, pan=0):
    i = round(t * R)
    x = x[: len(out) - i]
    out[i : i + len(x)] += x[:, None] * np.sqrt([0.5 - 0.5 * pan, 0.5 + 0.5 * pan])


def air(x, low, high):
    y = sosfilt(
        butter(2, [low, high], btype="bandpass", fs=R, output="sos"),
        rng.normal(size=len(x)),
    )
    return y / y.std()


def tone(t, midi, level, decay, pan=0, attack=0.009):
    x = times(min(10 - t, decay * 5))
    w = 2 * np.pi * 440 * 2 ** ((midi - 69) / 12) * x
    y = (
        np.sin(w)
        + 0.26 * np.sin(2.003 * w) * np.exp(-x * 3)
        + 0.11 * np.sin(3.015 * w) * np.exp(-x * 6)
    )
    mix(t, level * y * (1 - np.exp(-x / attack)) * np.exp(-x / decay), pan)


x = times(10)
for p in [-0.84, 0.84]:
    mix(
        0,
        0.013 * air(x, 210, 1260) * (0.68 + 0.26 * np.sin(2.15 * x + p))
        + 0.003 * air(x, 2500, 6500),
        p,
    )
for t in [0.21, 0.384, 1.17, 7.43, 7.61, 9.22]:
    a = times(0.124)
    mix(
        t,
        0.014
        * np.sin(2 * np.pi * (2460 * a + 370 * np.sin(a * 26) * a))
        * np.sin(np.pi * a / 0.124) ** 2,
        0.65,
    )
for i, _, walk, _ in siblings(0):
    for n in range(walk.steps):
        t = (n + 0.945) * walk.period - walk.time
        u = times(0.25)
        thud = np.sin(2 * np.pi * (138 + 17 * i) * u) * np.exp(-u * 29)
        mix(
            t,
            (0.11 if i else 0.165)
            * (
                thud
                + 0.42 * air(u, 280, 2200) * np.exp(-u * 49)
                + 0.19 * air(u, 160, 550) * np.exp(-u * 19)
            )
            * (1 - np.exp(-u * 740)),
            0.46 if i else -0.27,
        )
for t, notes in [
    (0, [50, 57, 62, 66]),
    (2.14, [47, 54, 62, 69]),
    (4.43, [43, 55, 62, 71]),
    (6.56, [50, 57, 66, 73, 76]),
]:
    for j, n in enumerate(notes):
        tone(t + 0.104 * j, n, 0.088, 1.47, j * 0.27 - 0.52, 0.125)
for j, (t, n) in enumerate(
    [
        (0.06, 74),
        (0.85, 69),
        (1.39, 66),
        (2.16, 78),
        (2.53, 81),
        (3.67, 76),
        (4.38, 74),
        (5.23, 83),
        (5.45, 90),
        (6.48, 78),
        (6.69, 81),
        (6.89, 86),
        (7.23, 93),
        (7.82, 90),
        (8.22, 88),
        (8.71, 86),
    ]
):
    tone(t, n, 0.069 if n > 80 else 0.104, 0.78, 0.42 * np.sin(j))
for t in [2.23, 4.21, 6.34]:
    a = times(0.8)
    mix(t, 0.021 * air(a, 540, 3200) * np.sin(a / 0.8 * np.pi) ** 3, 0.4)
for j in range(24):
    tone(
        6.94 + rng.uniform(0, 2.48),
        rng.choice([86, 90, 93, 97, 100]),
        0.016,
        0.28,
        rng.uniform(-1, 1),
    )
for d, g in [(0.091, 0.14), (0.174, 0.12), (0.231, 0.09)]:
    n = int(d * R)
    out[n:] += g * out[:-n, ::-1]
out *= np.clip(x / 0.055, 0, 1)[:, None] * np.clip((10 - x) / 0.89, 0, 1)[:, None]
Path("rev").mkdir(exist_ok=True)
write("rev/forest.wav", R, (30100 * np.tanh(out * 2.85)).astype("int16"))
subprocess.run(
    [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-i",
        "rev/firefly.mp4",
        "-i",
        "rev/forest.wav",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        "rev/FrameForge-061.mp4",
    ],
    check=True,
)
