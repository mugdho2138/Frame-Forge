"""Original score and synthesised effects, timed from the shot list. Usage: python -m frameforge.examples.balloon_day_audio out.wav"""
import sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
from frameforge.examples import balloon_day as F
SR = 48000
rng = np.random.default_rng(3)
starts, a = {}, 0.0
for k, (_, d) in F.SHOTS.items():
    starts[k] = a; a += round(d * 60) / 60
TOTAL = a
N = int(TOTAL * SR)
bus = {n: np.zeros((N + SR * 3, 2)) for n in ("music", "fx", "amb")}
def at(k, t): return starts[k] + t
def put(b, t, x, g=1.0, pan=0.0):
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    x = np.asarray(x)[: len(bus[b]) - i]
    if x.ndim == 1: x = np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.2
    bus[b][i:i + len(x)] += x * g
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
def tt(d): return np.arange(int(d * SR)) / SR
def noise(d): return rng.normal(0, 1, int(d * SR))
def ev(d, a=.005, r=.05):
    t = tt(d); return np.clip(t / a, 0, 1) * np.clip((d - t) / r, 0, 1)
S = lambda t, a, b: np.clip((t - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((t - a) / (b - a), 0, 1))

# ---- instruments
def pluck(f, d=1.6, bright=.5, g=1):
    n = int(SR / f); b = lp(rng.uniform(-1, 1, n * 3), 1500 + 6000 * bright, 1)[-n:]; b -= b.mean()
    out = np.empty(int(d * SR)); m = len(out); buf = b.copy(); i = 0; dec = .996 if f < 300 else .993
    while i < m:
        k = min(n, m - i); out[i:i + k] = buf[:k]; buf = dec * (.5 * buf + .5 * np.roll(buf, 1)); i += n
    return out / (abs(out).max() + 1e-9) * ev(d, .001, .2) * g
def piano(f, d=2.2, g=1):
    t = tt(d); x = sum(np.sin(2 * np.pi * f * k * np.sqrt(1 + .0004 * k * k) * t + k) * np.exp(-t * (1.3 + .8 * k)) / k ** 1.5 for k in range(1, 9))
    x += .15 * lp(noise(d), 900) * np.exp(-t * 70); return x * ev(d, .003, .3) * g * .5
def bell(f, d=1.6, g=1):
    t = tt(d); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 3.2) + .35 * np.sin(2 * np.pi * f * 3.98 * t) * np.exp(-t * 9)) * ev(d, .002, .1) * g * .5
def strings(f, d, g=1, a=.5):
    t = tt(d); x = 0
    for det in (-.004, -.0015, .0018, .0045):
        ph = 2 * np.pi * f * (1 + det) * t + .018 * np.sin(2 * np.pi * 5.1 * t + det * 900)
        x = x + sum(np.sin(k * ph + det * 1000 * k) / k * np.exp(-k * f / 5200) for k in range(1, 11))
    e = np.clip(t / a, 0, 1) ** 1.3 * np.clip((d - t) / .6, 0, 1); return lp(x, 3400) * e * g * .14
mid = lambda n: 440 * 2 ** ((n - 69) / 12)

# ---- score: 100 bpm in D, warm and playful, breaks for the comedy
B = .6
prog = {0: [50, 54, 57, 62], 1: [47, 54, 59, 62], 2: [43, 50, 59, 62], 3: [45, 52, 57, 61]}
def groove(t0, t1, lead=None, g=1.0, soft=False):
    bar = 0; t = t0
    while t < t1 - .15:
        ch = prog[bar % 4]
        for j in range(8):
            u = t + j * B / 2
            if u >= t1 - .1: break
            if j in (0, 3, 4, 6) or not soft and j in (2, 7):
                for q, n in enumerate(ch[1:]): put("music", u + q * .011, pluck(mid(n + 12), 1.1, .6), .115 * g * (1.25 if j in (0, 4) else .8), -.25)
            if j in (0, 4): put("music", u, pluck(mid(ch[0] - 0), 1.5, .15), .30 * g)
            if not soft and j % 2: put("music", u, hp(noise(.05), 6500) * np.exp(-tt(.05) * 90), .035 * g, .3)
        bar += 1; t += 4 * B
def tune(t0, notes, g=.24, f=bell):
    for b, n in notes: put("music", t0 + b * B, f(mid(n), 1.7), g, .18)
T0 = at("door", 1.62)
end1 = at("slip", F.SLIP0)
groove(T0, end1, g=1)
tune(T0, [(0, 78), (.5, 81), (1, 86), (2, 85), (2.5, 81), (3, 78), (4, 78), (4.5, 81), (5, 83), (6, 81), (7, 78), (8, 79), (8.5, 83), (9, 86), (10, 83)])
put("music", at("door", 0.0), strings(mid(62), 1.7, .5, .8), .5)
# loss: suspended strings and falling piano
g0 = at("slip", F.SLIP1)
put("music", g0, piano(mid(74), 2.6), .5)
for i, n in enumerate((74, 73, 69, 66, 64)): put("music", at("grab", .95) + i * .34, piano(mid(n), 2.4), .36 - .02 * i, .1)
for n in (50, 57, 62, 65): put("music", g0 + .2, strings(mid(n), 5.4, .8, 1.4), .42, (n - 58) / 20)
# flight: widening
p0 = at("sky", 0)
for n in (43, 55, 62, 67, 71): put("music", at("down", 1.0), strings(mid(n), 4.6, .8, 2.0), .46, (n - 58) / 22)
for i, n in enumerate((74, 79, 83, 86)): put("music", at("down", 1.4) + i * .6, bell(mid(n), 2.2), .15, -.3 + i * .2)
def chord(t, ns, d, g): [put("music", t, strings(mid(n), d, 1, .22), g, (n - 60) / 22) for n in ns]
hit = at("turn", 0)
chord(hit, (38, 50, 57, 62, 66, 74), 3.3, .55)
for i, n in enumerate((74, 78, 81, 86, 85, 81)): put("music", hit + i * .45, strings(mid(n), 1.0, 1, .08), .62, .15)
# chase: driving strings, plucks and drums
c0 = at("chase", 0); c1 = at("leap", 0)
def drum(t, g=1):
    d = .32; x = tt(d); put("music", t, np.sin(2 * np.pi * (52 * x + 45 * (1 - np.exp(-x * 26)) / 26 * 2)) * np.exp(-x * 13) + .25 * lp(noise(d), 500) * np.exp(-x * 45), .62 * g)
i = 0; t = c0
while t < c1 - .05:
    ch = [(50, 57, 62, 66), (47, 54, 59, 62), (43, 50, 55, 59), (45, 52, 57, 61)][int((t - c0) / .85) % 4]
    put("music", t, strings(mid(ch[i % 4] + 12), .24, 1, .015), .62, .3 * (-1) ** i); put("music", t, pluck(mid(ch[(i + 2) % 4] + 12), .5, .8), .16)
    if i % 4 in (0, 3): drum(t, .9 if i % 4 == 0 else .55)
    if i % 4 == 0: put("music", t, strings(mid(ch[0] - 12), .8, 1, .03), .6)
    i += 1; t += .85 / 4
# leap: held breath, then the catch
q = F.CATCH / F.SLOW
put("music", c1, strings(mid(81), q + .05, .8, .5), .4); put("music", c1, strings(mid(76), q + .05, .8, .5), .34)
r = tt(q); put("music", c1, bp(noise(q), 500, 4200) * (r / q) ** 3, .10)
k = c1 + q; drum(k, 1.2); chord(k, (38, 50, 57, 62, 66, 69, 74), 3.0, .52)
for i, n in enumerate((78, 81, 86, 90)): put("music", k + i * .085, bell(mid(n), 2), .2)
# reunion
h = at("hug", .35); groove(h, at("bark", .5), g=.8, soft=True)
tune(h, [(0, 78), (.5, 81), (1, 86), (2, 85), (2.5, 83), (3, 81), (4, 83), (4.5, 85), (5, 86), (6, 81)], .22)
for n in (50, 57, 62, 66): put("music", h, strings(mid(n), 4.6, .8, 1), .30, (n - 58) / 20)
# comic pause, bark, deflating slide
b0 = at("bark", F.BARK)
for i in range(3): put("music", at("bark", .95) + i * .42, pluck(mid(57 + i), .5, .3), .24)
d = 1.0; x = tt(d); f = 620 * np.exp(-x * 1.0); put("music", b0 + .42, np.sin(2 * np.pi * np.cumsum(f * (1 + .02 * np.sin(38 * x))) / SR) * ev(d, .04, .25), .075)
e0 = at("end", .15)
put("music", at("end", 1.0), pluck(mid(50), 1.2, .2), .3); put("music", at("end", 1.25), pluck(mid(45), 1.2, .2), .3)
e1 = at("end", 2.45); groove(e1, TOTAL - .75, g=.85)
tune(e1, [(0, 78), (.5, 81), (1, 86), (2, 85), (2.5, 81), (3, 86), (3.5, 90)], .24)
chord(e1, (50, 57, 62, 66), 3.0, .3)

# ---- ambience
n = noise(TOTAL + 1)
lev = np.interp(np.arange(len(n)) / SR, [0, starts["path"] + 2.5, starts["path"] + 3.3, starts["slip"] + 1.6, starts["grab"] + 1, starts["down"], starts["sky"], starts["chase"] - .02, starts["chase"], TOTAL], [.12, .14, .75, .85, .4, .5, .75, .8, .24, .22])
w = np.stack([bp(n, 160, 900) * (1 + .35 * np.sin(np.arange(len(n)) / SR * 1.7)), bp(np.roll(n, 900), 160, 900) * (1 + .35 * np.sin(np.arange(len(n)) / SR * 1.5 + 1))], 1)
put("amb", 0, w * lev[:, None], .13)
def bird(t, base, pan, g):
    for j in range(rng.integers(2, 5)):
        d = rng.uniform(.06, .13); x = tt(d); f = base * (1 + .16 * np.sin(np.pi * x / d * rng.uniform(.8, 2)) + .1 * x / d)
        put("amb", t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * x / d) ** 1.5, g, pan); t += d + rng.uniform(.03, .1)
ground = [(0, starts["sky"]), (starts["chase"], TOTAL)]
for lo, hi in ground:
    t = lo + .2
    while t < hi - .6: bird(t, rng.uniform(2700, 4600), rng.uniform(-.9, .9), rng.uniform(.012, .035)); t += rng.uniform(.5, 1.5)

# ---- effects
def tick(d=.03, f=2200, q=70): x = tt(d); return (np.sin(2 * np.pi * f * x) + .7 * hp(noise(d), 2500)) * np.exp(-x * q * 2)
def thump(f=90, d=.16, br=.4): x = tt(d); return np.sin(2 * np.pi * (f * x + 5 * (1 - np.exp(-x * 40)) / 6)) * np.exp(-x * 30) + br * lp(noise(d), 900) * np.exp(-x * 60)
D = lambda t: at("door", t)
put("fx", D(.36), tick(.05, 1700), .13, .15); put("fx", D(.52), tick(.05, 1250), .22, .15); put("fx", D(.55), thump(180, .08, .8), .24, .15)
d = 1.05; x = tt(d); fr = 210 + 120 * np.sin(np.pi * x / d) + 25 * np.sin(17 * x); ph = np.cumsum(fr) / SR  # hinge creak: stick-slip pulses
put("fx", D(.88), bp((np.mod(ph, 1) < .12) * 1.0 - .12, 500, 3200) * np.sin(np.pi * x / d) ** .8 * (.6 + .4 * np.sin(29 * x)), .085, -.2)
put("fx", D(.75), lp(noise(1.2), 420) * np.sin(np.pi * tt(1.2) / 1.2) ** 2, .16); put("fx", D(2.02), thump(120, .14, .5), .2, -.2)
def claws(t, g=.05, pan=0): put("fx", t, tick(.018, rng.uniform(2600, 3600), 110), g, pan)
def step(t, g=.2, soft=0, pan=0): put("fx", t, thump(95 if soft else 130, .11, .7) if not soft else thump(80, .1, .3) + np.pad(bp(noise(.09), 1800, 6000) * np.hanning(int(.09 * SR)) * .5, (0, int(.1 * SR) - int(.09 * SR))), g, pan)
last = 0
for i in range(int(4.2 * 60)):
    v = int(F.dog1(i / 60)[1] / .205)
    if v != last: claws(D(i / 60), .055, -.1); last = v
last = 0
for i in range(int(4.2 * 60)):
    v = int(F.boy1(i / 60)[1] / (1.51 * F.SIZE / 2))
    if v != last: step(D(i / 60), .22); last = v
for i in range(1, 14):
    t = i * (1.51 * F.SIZE / 2) / F.SP
    if t < 3.65: step(at("path", t), .17)
for i in range(1, 22):
    t = i * .155 / F.SP
    if t < 3.65: step(at("path", t), .05, 1, .4)
def pant(t0, t1, r=3.6, g=.05, pan=0):
    t = t0; k = 0
    while t < t1: d = .12; put("fx", t, bp(noise(d), 700 if k % 2 else 1100, 2600 if k % 2 else 3800) * np.hanning(int(d * SR)), g * (1 if k % 2 else .6), pan); t += .5 / r; k += 1
pant(D(1.7), at("path", 3.4), 3.6, .05, .2)
# string slip: rising zip through fingers
d = 1.0; x = tt(d); put("fx", at("slip", F.SLIP0), bp(noise(d), 1800, 5200) * (.3 + .7 * x) * ev(d, .12, .02) * (.7 + .3 * np.sin(2 * np.pi * 60 * x)), .022, .2)
put("fx", at("slip", F.SLIP1), tick(.05, 900, 40), .2, .2)
def gasp(t, g=.2): d = .34; x = tt(d); put("fx", t, (bp(noise(d), 700, 1500) + .8 * bp(noise(d), 2200, 3600)) * (x / d) ** .7 * ev(d, .02, .05), g)
gasp(at("slip", 1.80), .15)
def whoosh(t, d=.6, lo=200, hi=1500, g=.2, pan=0): put("fx", t, bp(noise(d), lo, hi) * np.sin(np.pi * tt(d) / d) ** 2, g, pan)
put("fx", at("grab", .5), thump(110, .12, .7), .3); whoosh(at("grab", .52), .4, 300, 2000, .1); put("fx", at("grab", .87), thump(85, .16, .8), .42)
def bark(t, g=.6, f0=430, d=.23, pan=0):
    x = tt(d); f = f0 * (.72 + .55 * np.sin(np.pi * np.clip(x / d, 0, 1) ** .7)) * (1 + .03 * rng.normal()); ph = 2 * np.pi * np.cumsum(f * (1 + .018 * lp(rng.normal(0, 1, len(x)), 90) * 9)) / SR
    src = sum(np.sin(k * ph) / k ** .75 for k in range(1, 18)) + 1.1 * noise(d) * np.exp(-((x - .03) / .06) ** 2)
    y = 1.0 * bp(src, 420, 900) + .85 * bp(src, 1000, 1900) + .28 * bp(src, 2600, 4200) + .3 * lp(src, 380)
    y = np.tanh(y * 1.3) * np.clip(x / .008, 0, 1) * np.exp(-np.maximum(0, x - .09) * 17); put("fx", t, y, g, pan)
for t in (.78, 1.08): bark(at("grab", t), .20, 450, .2, .3)
for t in (1.74, 2.05): bark(at("grab", t), .20, 470, .2, .3)
# aircraft: four-cylinder firing plus two-blade prop, Doppler and proximity from the real path
def plane(t0, dur, path, ear, g, near=9.0):
    fr = np.linspace(0, dur, int(dur * 60) + 2); P = np.array([path(u) for u in fr]); E_ = np.array([ear(u) for u in fr])
    r = np.linalg.norm(P - E_, axis=1); dop = 1 / (1 + np.gradient(r, fr) / 340); x = tt(dur)
    f = 80 * np.interp(x, fr, dop); amp = np.interp(x, fr, near / np.maximum(r, near * .5)) ** .8; ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum(np.sin(k * ph + k * k) / k ** .9 for k in range(1, 15)) + .5 * sum(np.sin(k * ph / 2 + k) / k for k in (1, 3, 5, 7)); y = y * (1 + .22 * np.sin(ph / 2)) + 1.1 * bp(noise(dur), 200, 1800)
    y = .55 * lp(y, 2600) ; pan = np.interp(x, fr, np.clip((P - E_)[:, 0] / np.maximum(r, 3), -1, 1)) * .5
    e = np.clip(x / .12, 0, 1) * np.clip((dur - x) / .15, 0, 1); put("fx", t0, np.stack([y * amp * (1 - pan) * e, y * amp * (1 + pan) * e], 1), g)
plane(at("sky", 0), 3.45, F.plane6, lambda t: np.array([-.42, F.ALT, 2.75]), .30)
plane(at("turn", 0), 3.1, F.plane7, lambda t: F.plane7(t) + np.array([-14, 4, 0]), .13, 14)
plane(at("end", .4), 4.9, lambda t: F.fly11(t + .4), lambda t: np.array([.5, .6, 55]), .13, 45)
whoosh(at("sky", F.PASS - .25), 1.1, 90, 900, .55)
# gallop footfalls from the same gait phase that drives the paws
for n in range(0, 14):
    for o, g in ((0.0, .30), (.08, .24), (.44, .34), (.54, .28)):
        t = ((n + o) * 2.35 - .4) / F.V7
        if 0 <= t < 3.38: step(at("chase", t), g, 1, .05)
pant(at("chase", 0), at("leap", .25), 3.1, .085)
L = lambda q_: at("leap", q_ / F.SLOW)
put("fx", L(F.T0), lp(thump(60, .4, .6), 700), .5); whoosh(L(F.T0), 1.0, 120, 800, .16); put("fx", L(F.CATCH), tick(.06, 700, 45) + .0, .35); put("fx", L(F.CATCH), thump(200, .1, 1), .3)
put("fx", L(F.T0 + 2 * F.UP8 / 9.80665), thump(65, .3, .8), .45)
for i in range(1, 5): step(at("hug", i * .19), .16 - .02 * i, 1, .4)
def giggle(t, n=4, g=.09):
    for j in range(n):
        d = .11; x = tt(d); f = (430 - 22 * j) * (1 + .12 * np.sin(np.pi * x / d)); ph = 2 * np.pi * np.cumsum(f) / SR; s = sum(np.sin(k * ph) / k for k in range(1, 12)); y = bp(s, 700, 1200) + .6 * bp(s, 1700, 2600) + .3 * lp(s, 500) + .25 * bp(noise(d), 1500, 4000)
        put("fx", t + j * .155, y * np.hanning(len(y)), g * (1 - .1 * j), .25)
giggle(D(2.75), 4, .075); giggle(at("hug", 1.4), 5, .10); giggle(at("hug", 3.35), 3, .08); giggle(at("end", 3.3), 4, .085)
for i in range(7): put("fx", at("hug", 1.55 + i * .30), bp(noise(.22), 1500, 5000) * np.hanning(int(.22 * SR)), .022)
for i in range(16): put("fx", at("hug", .3 + i * .165), thump(120, .07, .5), .045, -.4)
def whine(t, d=.45, g=.05): x = tt(d); f = 900 + 420 * np.sin(np.pi * x / d); put("fx", t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * x / d), g, -.1)
whine(at("bark", 1.15)); bark(b0 - .03, .85, 420, .26); whoosh(b0 + .06, .5, 900, 5000, .05, .1); whine(at("bark", 2.85), .4, .035); whine(at("end", .5), .5, .03)
gasp(at("end", .05), .11)

# ---- room, glue, duck
ir = rng.normal(0, 1, (int(1.5 * SR), 2)) * np.exp(-tt(1.5) * 4.6)[:, None]; ir = np.stack([lp(ir[:, i], 4200) for i in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0))
wet = lambda b, g: np.stack([fftconvolve(b[:, i], ir[:, i])[: len(b)] for i in (0, 1)], 1) * g
fx, mu, am = bus["fx"], bus["music"], bus["amb"]
env = lp(abs(fx).max(1), 6, 1); duck = 1 / (1 + 1.6 * np.clip(env - .05, 0, 1))
mix = (mu + wet(mu, .16)) * .80 * duck[:, None] + fx * .95 + wet(fx, .05) + am
mix = mix[:N]; mix = np.stack([hp(mix[:, i], 32) for i in (0, 1)], 1)
mix = np.tanh(mix / np.percentile(abs(mix), 99.7) * .85) * .92
t = np.arange(N) / SR; mix *= (np.clip(t / .05, 0, 1) * np.clip((TOTAL - t) / .5, 0, 1))[:, None]
wavfile.write(sys.argv[1], SR, (mix * 32767).astype("<i2"))
print(TOTAL, {k: round(v, 2) for k, v in starts.items()})
