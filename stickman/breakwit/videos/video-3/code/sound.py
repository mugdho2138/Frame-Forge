"""The sound of the film -> au/mix.wav. Real CC0 recordings from video 2's library (see SOURCES.md there); rain, cups, coins of metal and the gulp are made here from noise and tones."""
import os
import re
import subprocess

import numpy as np
from scipy.signal import butter, sosfilt

os.chdir(os.path.dirname(os.path.abspath(__file__)))
LIB = "../../video-2/code/au/cc0/"
SR, D = 48000, 59.5
N, g = int(D * SR), np.random.default_rng(3)


def rd(f):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout, "f4").reshape(-1, 2).copy()


def filt(x, lo=None, hi=None):
    if lo:
        x = sosfilt(butter(2, lo, "high", fs=SR, output="sos"), x, axis=0)
    return sosfilt(butter(2, hi, "low", fs=SR, output="sos"), x, axis=0) if hi else x


rms = lambda x: np.sqrt(np.mean(x ** 2) + 1e-12)
S = {n: rd(LIB + n + ".mp3") for n in "step_stone land_body heart2 wind room boom_big boom_mid music_doc knife door fluor".split()}
cut = lambda n, a, d: S[n][int(a * SR):int((a + d) * SR)].copy()
tt = lambda d: np.arange(int(d * SR)) / SR
st = lambda x: np.repeat(np.asarray(x)[:, None], 2, 1)
noise = lambda d: g.normal(0, 1, (int(d * SR), 2))
fx, bed = np.zeros((N, 2)), np.zeros((N, 2))


def pitch(x, k):
    i = np.linspace(0, len(x) - 1, int(len(x) / k))
    return np.stack([np.interp(i, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)


def put(x, t, db, a=.004, r=.08, pan=0, dst=None):
    """db: how loud its loudest tenth of a second is; the voice lies at -17."""
    x = x.copy()
    w = SR // 10
    x *= 10 ** (db / 20) / np.sqrt(np.convolve((x ** 2).mean(1), np.ones(w) / w, "same").max() + 1e-12)
    na, nr = min(len(x), int(a * SR)), min(len(x), int(r * SR))
    x[:na] *= np.linspace(0, 1, na)[:, None]
    x[len(x) - nr:] *= np.linspace(1, 0, nr)[:, None]
    x *= np.array([1 - max(0, pan), 1 + min(0, pan)])
    i = int(t * SR)
    x = x[:N - i]
    (fx if dst is None else dst)[i:i + len(x)] += x


def ring(d, parts, hit=.004, dull=7000):
    """Something struck: a knock and the tones it rings with (Hz, loudness, seconds to die)."""
    t = tt(d)
    x = sum(a * np.sin(2 * np.pi * f * t + i) * np.exp(-t / q) for i, (f, a, q) in enumerate(parts))
    return st(x) + filt(noise(d) * np.exp(-t / hit)[:, None], 300, dull) * .8


china = lambda k=1.0: ring(.35, [(1870 * k, .5, .035), (3120 * k, .35, .05), (4680 * k, .2, .03), (420, .7, .02)], .004)
metal = lambda k=1.0: ring(.4, [(640 * k, .5, .03), (1510 * k, .4, .05), (2730 * k, .3, .04), (170, .9, .03)], .009)
paper = lambda d: filt(noise(d) * (np.sin(np.linspace(0, np.pi, int(d * SR))) ** 2 * (.5 + .5 * np.sin(tt(d) * 61) ** 2))[:, None], 1400, 7000)
cloth = lambda d: filt(noise(d) * (np.sin(np.linspace(0, np.pi, int(d * SR))) ** 2)[:, None], 350, 2600)
slide = lambda d: filt(noise(d) * (np.sin(np.linspace(0, np.pi, int(d * SR))) ** .7 * (.7 + .3 * np.sin(tt(d) * 170)))[:, None], 180, 1500)
STEPS, turn = (.08, .67, 1.24, 1.79, 2.38, 2.99), [0]


def step(t, db, pan=0, hi=None):
    turn[0] += 1
    put(filt(pitch(cut("step_stone", STEPS[turn[0] % 6], .36), g.uniform(.86, .95)), None, hi), t, db, pan=pan)


def rain(d, near):
    x = filt(noise(d), 500, 9000) * .5 + filt(noise(d), 120, 700) * .6
    n = int(d * 260 * near)                                                      # single drops over the hiss
    k = np.zeros((int(d * SR), 2))
    i = g.integers(0, len(k), n)
    k[i, g.integers(0, 2, n)] = g.exponential(1, n)
    return x + filt(k, 900, 6000) * 30


def beat(t, n, gap, db):
    b = cut("heart2", 2.50, min(gap, .82))
    b = np.tanh(2.5 * b / np.abs(b).max())
    for i in range(n):
        put(b, t + i * gap, db, r=.1)


# ── the booth
put(cut("room", 10, 13), 0, -38, a=.05, r=.1, dst=bed)
put(metal(1.5), .10, -15), put(metal(1.1), .17, -18), put(cut("boom_mid", 0, 2.2), .02, -16, r=1.4)
put(metal(.9), 4.48, -14), put(paper(.35), 4.62, -24), put(slide(.95), 5.18, -20, a=.1, r=.2)
put(paper(.4), 6.6, -20), put(paper(.42), 10.62, -17), put(cut("boom_mid", 0, 2), 11.2, -15, r=1.2)
put(filt(cut("fluor", 91, .5), 110), 12.28, -20, r=.05), put(metal(.7), 12.6, -14)
# ── the street
put(rain(2.8, 1), 12.93, -25, a=.02, r=.06, dst=bed), put(cut("wind", 2, 2.8), 12.93, -33, a=.2, r=.1, dst=bed)
for a, d in ((12.96, .06), (13.10, .12), (13.30, .08), (13.46, .5)):
    put(filt(cut("fluor", 91, d), 110), a, -21, a=.002, r=.03)
E = 12.0                                                                          # his recorded walk: a foot comes down every .53 s
for i in range(5):
    step(13.12 + i * .47, -21 + i * .7, pan=.3 - .15 * i)
# ── the diner: rain behind glass, the hum of the tubes
put(filt(rain(43.9, .4), None, 1300), 15.6, -36, a=.05, r=.5, dst=bed)
put(filt(cut("fluor", 100, 21), 90), 15.6, -45, a=.4, r=.6, dst=bed), put(filt(cut("fluor", 100, 21), 90), 36.2, -45, a=.6, r=.6, dst=bed)
put(cut("door", .30, 1.4), 15.62, -20, r=.6, pan=-.3)
for i in range(10):
    step(16.05 + i * .52, -25 + .4 * i, pan=-.35, hi=3800)
put(cloth(.7), 21.25, -23), put(filt(cut("land_body", .10, .5), 60, 900), 21.85, -24, r=.3)
put(cloth(.4), 22.35, -25), put(metal(.8), 23.62, -13), put(metal(1.2), 23.70, -20)
put(cloth(.35), 27.5, -28), put(china(), 27.98, -22), put(slide(.95), 28.02, -25, a=.1, r=.2), put(china(.94), 28.99, -18), put(china(1.05), 29.03, -21)


def gulp(t, k=1.0):
    u = tt(.16)
    put(filt(st(np.sin(2 * np.pi * np.cumsum(np.interp(u, [0, .05, .16], [230 * k, 120 * k, 330 * k])) / SR) * np.sin(np.pi * u / .16) ** 2) + noise(.16) * .05, 90, 1500), t, -21, r=.05)


gulp(30.18), gulp(30.52, .92), put(china(.9), 31.08, -15)
# ── the scarf, and six years ago
put(cloth(.8), 33.55, -22), put(cloth(.5), 34.5, -25), put(cut("wind", 8, 1.2), 36.2, -30, a=.8, r=.1)
put(rain(2.6, 1), 37.02, -25, a=.02, r=.05, dst=bed), put(cut("wind", 20, 2.6), 37.02, -24, a=.05, r=.1, dst=bed)
u = tt(.5)
put(filt(noise(.5) * np.exp(-u / .035)[:, None], 250, 5200) + st(np.sin(2 * np.pi * 95 * u) * np.exp(-u / .06)) * 1.6, 38.20, -10, a=.001, r=.2)   # a silenced shot
put(metal(2.2), 38.27, -24), put(cut("boom_big", 0, 1.3), 38.22, -14, r=.9), put(cloth(.5), 39.0, -26)
# ── the hand that will not move
put(cloth(.8), 46.5, -23), put(cut("boom_mid", 0, 2.2), 47.95, -13, r=1.4), beat(48.1, 3, .78, -18)
put(cut("boom_big", 0, 2.0), 53.62, -15, r=1.2)
# ── he dies: only sounds
beat(55.15, 1, .8, -14), beat(55.9, 1, .8, -17)
put(filt(noise(.9) * (np.sin(np.linspace(0, np.pi, int(.9 * SR))) ** 2)[:, None], 500, 2200), 55.3, -27, a=.1, r=.3)
put(cloth(.5), 56.1, -21), put(filt(cut("land_body", .10, .8), 50, 1600), 56.55, -11, r=.5), put(china(.9), 56.62, -17), put(china(.8), 56.96, -14)
for i, x in enumerate((57.12, 57.24, 57.33, 57.40)):
    put(china(.85 + .03 * i), x, -20 - 3 * i)
beat(57.0, 1, .8, -22), put(cut("boom_mid", 0, 2.2), 57.9, -19, a=.3, r=1.4)

v = rd("au/voice.mp3")[:N]
v = np.vstack([v, np.zeros((N - len(v), 2))])
v = filt(v, 70)
v *= 10 ** (-17 / 20) / rms(v[np.abs(v).mean(1) > .01])
m = filt(np.resize(S["music_doc"], (N, 2)).copy(), 35, 12000)
m *= 10 ** (-31 / 20) / rms(m)
m *= np.interp(np.arange(N) / SR, [0, 11, 12.4, 12.7, 13.2, 27, 30, 31, 33, 36.5, 38.2, 38.4, 39.6, 41, 46, 49.8, 50.3, 53.6, 55.2, 56.4, 57.2, 59, 59.45],
               [1.3, 1.5, .5, .1, 1.2, 1.4, 1.7, .8, 1.0, 1.6, 1.8, .4, .5, 1.0, 1.5, 1.7, 1.0, 1.5, 1.9, 1.6, 1.8, 1.4, 0])[:, None]
e = np.convolve(np.abs(v).mean(1), np.ones(6000) / 6000, "same")
duck = 1 - .40 * np.clip(e / .05, 0, 1)[:, None]
y = v + (m + 1.5 * bed) * duck + fx * (1 - .45 * (1 - duck) / .4)
y *= np.interp(np.arange(N) / SR, [0, 58.9, 59.47], [1, 1, 0])[:, None]


def enc(*a):
    return subprocess.run(["ffmpeg", "-y", "-hide_banner", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", *a], input=y.astype("f4").tobytes(), capture_output=True).stderr.decode()


loud = lambda t: float(re.findall(r"I:\s+(-?[\d.]+) LUFS", t)[-1])
k = -14.5 - loud(enc("-af", "ebur128", "-f", "null", "-"))
enc("-af", f"volume={k}dB,alimiter=limit=0.8:attack=3:release=80:level=0", "-ar", str(SR), "au/mix.wav")
db = lambda x: round(20 * np.log10(rms(x)), 1)
print("voice", db(v), "effects", db(fx), "room", db(bed), "music", db(m), "gain", round(k, 1))
