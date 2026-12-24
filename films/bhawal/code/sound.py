"""Voice, effects and a quiet, dark tune, all made here from numbers: a low drone, a bamboo flute, a plucked string and a frame drum."""
import subprocess, wave, sys, json, numpy as np
from pathlib import Path
from scipy.signal import butter, sosfilt, fftconvolve
H = Path(__file__).resolve().parent; SR = 48000; SEC = 103.2; n = int(SEC * SR); rng = np.random.default_rng(1)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(H / "voice.wav"), "-af", "highpass=f=70,loudnorm=I=-15:TP=-1.5:LRA=7", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
v = np.frombuffer(raw, "<f4"); v = np.pad(v, (0, max(0, n - len(v))))[:n]
fx, mu, am = np.zeros(n + SR * 8), np.zeros(n + SR * 8), np.zeros(n); tt = np.arange(n) / SR
bp = lambda x, a, b: sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)
lp = lambda x, a: sosfilt(butter(2, a, "low", fs=SR, output="sos"), x)
T = lambda d: np.arange(int(d * SR)) / SR
seg = lambda a, b, f=0.6: np.clip((tt - a) / f, 0, 1) * np.clip((b - tt) / f, 0, 1)
def put(b, t, x, g): i = int(max(0, t) * SR); q = x[:max(0, len(b) - i)]; b[i:i + len(q)] += q * g
def whoosh(d=1.0, lo=180): t = T(d); x = rng.normal(size=len(t)); u = t / d; return (bp(x, lo, lo * 3.6) * (1 - u) + bp(x, lo * 3, lo * 10) * u * .6) * np.sin(np.pi * u) ** 2.2
def thud(f=70, d=.6, k=9): t = T(d); return np.sin(2 * np.pi * (f * t + 9 * (1 - np.exp(-t * 18)))) * np.exp(-t * k) + .25 * lp(rng.normal(size=len(t)), 500) * np.exp(-t * 30)
def thunder(d=3.6): t = T(d); x = rng.normal(size=len(t)); return (lp(x, 130) * 5 * np.exp(-t * 1.1) + bp(x, 200, 2600) * np.exp(-t * 11) * 1.3) * np.minimum(1, t * 60) * (1 + .5 * np.sin(t * 17) * np.exp(-t))
def bell(f=640, d=3.2): t = T(d); return sum(np.sin(2 * np.pi * f * k * t) * a * np.exp(-t * (1.2 + k * .8)) for k, a in ((1, 1), (2.76, .5), (5.4, .25), (.5, .4)))
def gavel(): t = T(.22); return (np.sin(2 * np.pi * 330 * t) + .7 * np.sin(2 * np.pi * 810 * t)) * np.exp(-t * 42) + bp(rng.normal(size=len(t)), 800, 5000) * np.exp(-t * 120)
def rustle(d=.7): t = T(d); return bp(rng.normal(size=len(t)), 1800, 9000) * np.abs(np.sin(t * 23) * np.sin(t * 9 + 1)) * np.sin(np.pi * t / d)
def whistle(d=1.5): t = T(d); a = np.minimum(1, t * 8) * np.minimum(1, (d - t) * 5); return a * (sum(np.sin(2 * np.pi * f * t + .3 * np.sin(2 * np.pi * 5 * t)) for f in (587, 740, 880)) / 3 + .25 * bp(rng.normal(size=len(t)), 900, 4000))
def step(g=1): t = T(.10); return bp(rng.normal(size=len(t)), 150, 1100) * np.exp(-t * 48)
# the air of each place
nz = rng.normal(size=n); wind, rainn, deep = bp(nz, 110, 600) * (.7 + .3 * np.sin(tt * .8)), bp(np.roll(nz, 4242), 900, 8000), lp(np.roll(nz, 999), 90)
crk = np.zeros(n); pops = rng.random(n) < 18 / SR; crk[pops] = rng.uniform(.2, 1, pops.sum()) * rng.choice((-1, 1), pops.sum()); crk = bp(crk, 700, 6500) * 5
fire = lambda a, b, g, f=.6: (lp(np.roll(nz, 777), 260) * 1.0 + crk) * seg(a, b, f) * g
am += wind * (.10 * seg(-1, 3.8) + .08 * seg(20, 24) + .24 * seg(23.7, 27.4) + .08 * seg(27, 35) + .05 * seg(40.7, 45) + .06 * seg(93.5, 104))
am += rainn * (.20 * seg(23.8, 27.6, .5) + .10 * seg(48.55, 49.75, .3)) + deep * .8 * seg(23.8, 27.4)
am += fire(-1, 3.7, .10) + fire(35.6, 41.3, .30) + fire(45.4, 48.6, .05) + fire(49.6, 51.4, .05) + fire(94, 104, .24) + fire(27.6, 34.5, .06)
crowd = sum(bp(np.roll(nz, 5000 * k), 260 + 70 * k, 520 + 150 * k) * (.6 + .4 * np.sin(tt * (1.1 + .37 * k) + k)) for k in range(5))
am += crowd * (.050 * seg(3.5, 7.8) + .018 * seg(7.8, 11.2) + .040 * seg(51.6, 55.2) + .020 * seg(61.6, 64.4) + .022 * seg(67.7, 70) + .62 * seg(73.4, 78.1, .35) + .028 * seg(78.2, 84.6))
water = bp(np.roll(nz, 31337), 350, 1800) * (.5 + .5 * np.sin(tt * 1.7) ** 2); am += water * .07 * seg(41.3, 46.5, .8)
for t in np.arange(11.25, 16.7, .26): put(fx, t, bp(rng.normal(size=int(.17 * SR)), 180, 1500) * np.exp(-T(.17) * 16), .20 if round((t - 11.25) / .26) % 4 == 0 else .10)
put(fx, 12.2, whistle(1.3), .045); put(fx, 13.6, whistle(.5), .03)
for a, g in ((23.98, .24), (24.95, .18), (26.2, .11)): put(fx, a + .05, thunder(), g)
for a in np.arange(20.3, 22.7, .5): put(fx, a, step(), .16)
for a in np.arange(25.5, 26.6, .16): put(fx, a, step(), .22)
for a in np.arange(27.6, 28.7, .30): put(fx, a, step(), .16)
for a in np.arange(31.4, 33.9, .5): put(fx, a, step(), .14)
for a in np.arange(58.1, 59.3, .42): put(fx, a, step(), .24)
for a in np.arange(51.7, 54.9, .65): put(fx, a, thud(48, .45, 11), .20)
put(fx, 1.35, rustle(.9), .10); put(fx, 19.0, rustle(.8), .06); put(fx, 31.2, rustle(.9), .05); put(fx, 35.75, whoosh(1.3, 140), .20); put(fx, 40.95, rustle(.9), .10); put(fx, 40.95, whoosh(2.2, 220), .12)
for a, g in ((2.35, .34), (28.72, .42), (30.55, .28), (60.45, .30), (80.62, .22), (91.15, .34)): put(fx, a, thud(52, 1.1, 4.5), g)
for a in (3.2, 11.0, 16.5, 51.3, 77.9, 88.7): put(fx, a, whoosh(.8), .035)
for a in (84.80, 85.50, 86.45): put(fx, a, gavel(), .26)
put(fx, 89.1, bell(620), .06); put(fx, 90.0, bell(620), .04); put(fx, 92.05, whoosh(.5, 500), .03)
# music: D, a sad raga colour (D Eb F# G A Bb C#), slow, always under the voice
hz = lambda p: 440 * 2 ** ((p - 69) / 12)
def pluck(f, d=3.4): t = T(d); return sum(np.sin(2 * np.pi * f * k * (1 + .0004 * k * k) * t + k) * a * np.exp(-t * (.9 + .55 * k)) for k, a in ((1, 1), (2, .5), (3, .34), (4, .16), (5, .12), (7, .05))) * np.minimum(1, t * 220) * np.minimum(1, (d - t) * 4)
def flute(p, d, bend=0.):
    t = T(d); f = hz(p + bend * np.exp(-t * 7)); vib = 1 + .0045 * np.sin(2 * np.pi * 5.1 * t) * np.clip((t - .35) * 2.5, 0, 1); ph = 2 * np.pi * np.cumsum(f * vib) / SR; a = np.minimum(1, t / .16) * np.minimum(1, (d - t) / .30)
    return a * (np.sin(ph) + .22 * np.sin(2 * ph) + .07 * np.sin(3 * ph) + .035 * bp(rng.normal(size=len(t)), 1200, 5000))
drone = sum(np.sin(2 * np.pi * hz(p) * (1 + e) * tt + p) * g for p, g in ((38, .50), (45, .24), (50, .26)) for e in (-.0013, .0013)) * (.78 + .22 * np.sin(tt * .55)); mu[:n] += drone * .10
strum = (50, 57, 62, 45)
beat = 60 / 66
for i in range(int(SEC / beat)):
    t = i * beat
    if t > SEC - 3: break
    calm = 41.3 < t < 51.4; hush = 67.6 < t < 72.4 or 27.4 < t < 28.7 or 91.2 < t < 92.6
    if not hush and i % 2 == 0: put(mu, t, pluck(hz(strum[(i // 2) % 4])), .10 if calm else .14)
    if 3.6 < t < 11 or 51.5 < t < 55 or 61.6 < t < 67.4 or 73.4 < t < 88.6 or 23.8 < t < 26.6:
        put(mu, t, thud(64, .5, 8), .24 if i % 4 == 0 else .13); put(mu, t + beat / 2, thud(118, .22, 18), .06)
mel = [(0.2, 62, 1.6), (2.0, 63, 1.4), (11.6, 69, 1.4), (13.2, 67, 1.2), (14.5, 66, 1.8), (17.0, 65, 1.4), (18.6, 63, 1.8), (30.9, 62, 1.2), (34.7, 62, 1.6), (36.4, 63, 1.4), (37.9, 66, 2.2), (41.5, 69, 1.8), (43.4, 70, 1.2), (44.7, 69, 1.8), (46.6, 67, 1.6), (48.4, 66, 1.6), (50.1, 62, 1.6), (55.3, 63, 1.4), (57.2, 66, 1.8), (59.4, 67, 2.2), (73.5, 74, 1.4), (75.0, 73, 1.0), (76.1, 74, 1.9), (78.4, 70, 1.4), (87.3, 69, 1.8), (89.3, 67, 1.6), (90.9, 66, 1.4), (92.5, 63, 1.8), (94.1, 62, 2.0), (96.4, 66, 1.6), (98.3, 67, 1.5), (99.9, 63, 1.4), (101.2, 62, 2.0)]
for a, p, d in mel: put(mu, a, flute(p, d, -.8), .085)
ir = rng.normal(size=int(2.8 * SR)) * np.exp(-T(2.8) * 2.4); ir = bp(ir, 160, 4200); ir /= np.sqrt((ir ** 2).sum()); mu = mu + .55 * fftconvolve(mu, ir)[:len(mu)]; fx = fx + .20 * fftconvolve(fx, ir)[:len(fx)]
fx, mu = fx[:n] + am * .55, mu[:n]
env = np.sqrt(np.convolve(v ** 2, np.ones(4800) / 4800, "same")); duck = 1 - .45 * np.convolve(np.clip(env / .05, 0, 1), np.ones(9600) / 9600, "same")
db = lambda x: round(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9), 1); sp = env > .02
mu *= 10 ** (-23.5 / 20) * np.sqrt(np.mean(v[sp] ** 2)) / np.sqrt(np.mean((mu * duck)[sp] ** 2)) * 1.75; mus = mu * duck; fxs = fx * (1 - .35 * (1 - duck) / .45)
mix = (v + fxs + mus) * np.clip((n - np.arange(n)) / (.9 * SR), 0, 1); mix = np.tanh(mix / .98) * .98; mix *= .86 / np.abs(mix).max()
with wave.open(str(H / "mix.wav"), "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(H / "mix.wav"), "-b:a", "192k", str(H / "sound.mp3")], check=True)
print("while he speaks: voice", db(v[sp]), "music", db(mus[sp]), "effects", db(fxs[sp])); [print(k, "fx over voice", round(db(fxs[int(a * SR):int(b * SR)]) - db(v[sp]), 1)) for k, a, b in (("storm", 24, 26.5), ("pyre", 36.5, 40), ("cheer", 74, 78), ("end", 96, 101))]
