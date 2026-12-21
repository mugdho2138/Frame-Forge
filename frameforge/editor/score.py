"""Synthesized stereo underscore and Foley. No sample downloads."""

from scipy import signal
from scipy.io.wavfile import write
import numpy as np
import subprocess as sp, sys, os

R = 48000


def soundtrack(film):
    length = 66
    n = length * R
    rng = np.random.default_rng(film)
    track = np.zeros((n, 2))

    def mix(t, v, pan=0):
        j = round(t * R)
        v = v[: n - j]
        track[j : j + len(v)] += v[:, None] * np.sqrt([(1 - pan) / 2, (1 + pan) / 2])

    def noise(d, lo, hi):
        x = signal.sosfilt(
            signal.butter(2, [lo, hi], fs=R, btype="band", output="sos"),
            rng.normal(size=round(d * R)),
        )
        return x / x.std()

    def sweep(t, d, lo, hi, amp=0.055, pan=0.32):
        x = np.arange(round(d * R)) / R
        phase = 2 * np.pi * (lo * x + 0.5 * (hi - lo) * x * x / d)
        mix(
            t,
            amp
            * (np.sin(phase) + 0.13 * np.sin(phase * 2))
            * np.sin(np.pi * x / d) ** 0.56,
            pan,
        )

    def brush(t, d, lo=390, hi=2600, amp=0.017, pan=-0.3):
        mix(t, noise(d, lo, hi) * np.hanning(round(d * R)) * amp, pan)

    def key(t, midi, amp=0.075, decay=0.61, pan=0):
        f = 440 * 2 ** ((midi - 69) / 12)
        x = np.arange(int(decay * 6 * R)) / R
        wave = sum(
            np.sin(2 * np.pi * f * x * k) * a * np.exp(-x * b / decay)
            for k, a, b in [
                (1, 1, 1),
                (1.002, 0.22, 1.2),
                (2.002, 0.36, 1.63),
                (3.007, 0.105, 2.4),
                (4.004, 0.076, 4.7),
            ]
        )
        wave *= amp * (1 - np.exp(-x * 240))
        mix(t, wave, pan)
        mix(t + 0.022, wave * 0.12, -pan)
        mix(t + 0.165, wave * 0.069, -pan)

    def chord(t, notes, amp=0.048):
        for j, m in enumerate(notes):
            key(t + j * 0.046, m, amp, 1.15, (-0.51, 0.31, -0.17, 0.46)[j % 4])

    def wash(t, d, start, end, lo, hi, v):
        x = np.arange(int(d * R)) / R
        env = np.clip(np.minimum(x / start, (d - x) / end), 0, 1)
        for k in [-1, 1]:
            mix(t, noise(d, lo, hi) * env * v, k)

    wash(0, 17, 1, 1, 250, 4200, 0.003)
    wash(15.85, 36.1, 2, 2, 320, 5100, 0.006)
    wash(16, 36, 1.7, 2.3, 40, 375, 0.009)
    for t in [4.19, 7.2, 17.8, 21.02, 27.7, 29.6, 32.02, 48, 50.2, 52.69, 56.5, 60.69]:
        brush(t, 2.53, 142, 819, 0.009, 0.02)

    def horn(t):
        for f in [102, 153, 204, 309]:
            sweep(t, 1.39, f * 0.981, f, 0.022, -0.4)

    horn(4.24)
    horn(21.19)
    horn(51.16)
    for t in [0.25, 1.26, 2.26]:
        sweep(t, 0.158, 585, 331, 0.047)
    for t in [8.93, 13.6, 63.913]:
        for j, m in enumerate([72, 76, 79]):
            key(t + j * 0.52, m, 0.063, 0.49)
            if t > 12:
                sweep(t + j * 0.52, 0.131, 613 + j * 106, 815 + j * 86, 0.053)
    # rumble and impact
    for a in [17.27, 17.54]:
        sweep(a, 0.43, 117, 29, 0.128)
        brush(a - 0.05, 0.172, 123, 4517, 0.081)
        wash(a, 2.064, 0.05, 1.79, 35, 110, 0.046)
    for i in range(16):
        t = 22.74 + i * 0.278
        brush(t, 0.089, 115, 716, 0.031)
        sweep(t, 0.083, 144, 55, 0.046, -0.35)
    for i in range(15):
        t = 22.74 + i * 0.282
        sweep(t, 0.049, 1749, 854, 0.022, 0.33)
    for a in [27.8, 29.85, 37.41, 45.61, 48.74]:
        brush(a, 0.658, 280, 2906, 0.018, 0.33)
    for a in [28.67, 30.57, 31.11, 38.55]:
        sweep(a, 0.131, 182, 55, 0.087)
        brush(a, 0.104, 140, 1600, 0.038, 0.219)
    sweep(38.63, 0.28, 679, 262, 0.039)
    sweep(44.42, 0.237, 312, 642, 0.055)
    sweep(44.69, 0.35, 673, 417, 0.045)
    sweep(45.72, 1.4, 133, 609, 0.029)
    wash(46.7, 2.8, 0.31, 2, 212, 4169, 0.021)
    for j in range(3):
        brush(49.02 + 0.117 * j, 0.068, 300, 1230, 0.047)
    for j in range(6):
        brush(51.99 + j * 0.36, 0.084, 130, 684, 0.026)
    sweep(62.06, 0.156, 301, 520, 0.041)
    # piano / strings
    for t, notes in [
        (0, [45, 52, 60, 64]),
        (3.78, [41, 48, 57, 60]),
        (7, [36, 48, 55, 64]),
        (10.8, [43, 50, 59, 62]),
        (13.28, [41, 48, 55, 60]),
        (15.69, [45, 52, 60]),
        (19.19, [38, 45, 53, 59]),
        (21.27, [40, 47, 55]),
        (33.17, [41, 48, 57, 60]),
        (36.67, [38, 45, 53]),
        (39.72, [45, 52, 60, 64]),
        (43.31, [41, 48, 55, 60]),
        (45.73, [36, 43, 52, 59]),
        (47.32, [41, 48, 57, 64]),
        (49.64, [43, 50, 55, 59]),
        (51.63, [36, 48, 55, 64]),
        (54.71, [45, 52, 60]),
        (57.24, [41, 48, 55, 60]),
        (59.862, [43, 50, 59]),
        (64.98, [36, 48, 55, 64]),
    ]:
        chord(t, notes, 0.029)
        for j, m in enumerate(notes[:3]):
            d = 3.29
            x = np.arange(round(d * R)) / R
            f = 440 * 2 ** ((m - 69) / 12)
            mix(
                t,
                0.011
                * (np.sin(2 * np.pi * f * x) + 0.5 * np.sin(2 * np.pi * f * 2.009 * x))
                * np.sin(x * np.pi / d) ** 0.77,
                (-1) ** j * 0.49,
            )
    for j in range(40):
        t = 22.42 + j * 0.27
        key(
            t,
            [45, 52, 57, 60, 52, 64, 60, 52][j % 8] + [0, -4, -7, -2, -5][j // 8],
            0.042,
            0.237,
        )
    for t, m in [
        (2.96, 64),
        (3.36, 67),
        (6.76, 69),
        (11, 72),
        (11.43, 76),
        (11.84, 79),
        (15.451, 69),
        (34.76, 72),
        (35.38, 71),
        (36, 69),
        (41.98, 67),
        (42.65, 64),
        (45.93, 60),
        (46.12, 64),
        (46.32, 67),
        (46.51, 72),
        (46.72, 76),
        (46.92, 79),
        (47.24, 84),
        (51.94, 76),
        (52.48, 72),
        (53.28, 67),
        (55.84, 64),
        (58.83, 60),
    ]:
        key(t, m, 0.048, 0.795)
    from frameforge.editor.soundtrack_input import dialogue

    voice = signal.resample_poly(dialogue()[1].astype(float) / 32768, 2, 1)
    env = np.repeat(np.sqrt(np.mean(voice.reshape(-1, 480) ** 2, axis=1)), 480)
    gain = signal.sosfilt(
        signal.butter(1, 4, fs=R, output="sos"), np.minimum(env * 12, 1)
    )
    track *= 1 - 0.47 * gain[:, None]
    track[int(61.3 * R) : int(63.9 * R)] *= 0.43
    track += voice[:, None] * 0.993
    for i in range(7):
        delay = int(R * (0.019 + i * 0.017))
        track[delay:] += track[:-delay, ::-1] * 0.028
    track[-24000:] *= np.linspace(1, 0, 24000)[:, None]
    write("mix.wav", R, np.int16(28700 * np.tanh(track * 1.86)))


if __name__ == "__main__":
    soundtrack(4)
