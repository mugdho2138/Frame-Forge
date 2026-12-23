"""Tileable painted surfaces. rgb multiplies the vertex colour, alpha is height for relief."""
import numpy as np
from functools import lru_cache

N = 512


def noise(beta=1.8, seed=0, stretch=(1, 1), n=N):
    """Tileable cloud noise, 0 to 1, with a flat histogram."""
    r = np.random.default_rng(seed)
    f = np.hypot(np.fft.fftfreq(n)[:, None] * stretch[0], np.fft.rfftfreq(n)[None] * stretch[1])
    f[0, 0] = 1
    a = np.fft.irfft2(np.fft.rfft2(r.normal(size=(n, n))) / f ** beta, s=(n, n))
    a = (a - a.mean()) / a.std()
    return np.clip(a * 0.22 + 0.5, 0, 1)


def step(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def bricks(w, h, joint, seed, shift=0.5):
    """w, h in pixels. Returns a per-brick random number and a joint mask."""
    y, x = np.mgrid[:N, :N]
    row = y // h
    u = (x + (row % 2) * int(w * shift)) % N
    r = np.random.default_rng(seed).random((N // h + 1, N // w + 1))
    e = np.minimum(np.minimum(u % w, w - 1 - u % w), np.minimum(y % h, h - 1 - y % h))
    return r[row, u // w], step(e + 1.5 * (noise(1.0, seed + 1) - 0.5), joint * 0.4, joint)


@lru_cache(maxsize=1)
def layers():
    """All layers as uint8 [layer, y, x, rgba], in the order of geom.LAYER."""
    A, B, F, S = noise(1.8, 1), noise(1.3, 2), noise(0.6, 3), noise(1.6, 4, (0.12, 1.0))
    g = lambda v: np.repeat(np.asarray(v)[..., None], 3, 2)
    flat = np.ones((N, N))
    out = []

    def put(rgb, h):
        out.append(np.dstack([np.clip(rgb, 0, 1), np.clip(h, 0, 1)]))

    put(g(0.93 + 0.10 * (A - 0.5)), 0.5 + 0.05 * F)
    # plaster: streaks under rain, damp patches, hairline cracks, flaking paint
    crack = 1 - step(np.abs(noise(1.7, 9) - 0.5), 0.0, 0.007)
    crack *= step(noise(1.6, 19), 0.5, 0.62)
    damp = step(noise(1.9, 7), 0.58, 0.85)
    chip = step(noise(1.35, 8), 0.76, 0.79)
    c = g(0.95 + 0.14 * (A - 0.5) - 0.16 * step(S, 0.52, 0.95) - 0.07 * (F - 0.5)) * (1 - damp[..., None] * np.array([0.20, 0.17, 0.22]))
    c = c * (1 - 0.45 * crack[..., None])
    c = c + (np.array([0.80, 0.74, 0.68]) - c) * (0.75 * chip[..., None])
    put(c, 0.6 + 0.10 * F - 0.4 * crack - 0.35 * chip)
    r, j = bricks(64, 32, 3.2, 5)
    c = np.array([1.0, 0.93, 0.90]) * (0.74 + 0.38 * r[..., None]) * (0.92 + 0.18 * (B[..., None] - 0.5))
    put(c * j[..., None] + np.array([0.80, 0.76, 0.70]) * (1 - j[..., None]), 0.25 + 0.55 * j + 0.12 * F)
    # asphalt: aggregate, repairs, cracks
    grit = noise(0.25, 11)
    seam = 1 - step(np.abs(noise(1.8, 12) - 0.5), 0.0, 0.005)
    seam *= step(noise(1.8, 22), 0.48, 0.60)
    patch = step(noise(2.2, 13), 0.62, 0.64)
    put(g((0.86 + 0.42 * (grit - 0.5) + 0.22 * (A - 0.5) - 0.13 * patch) * (1 - 0.45 * seam)), 0.5 + 0.35 * (grit - 0.5) - 0.3 * seam)
    r, j = bricks(128, 128, 3.0, 6, 0.0)
    put(g((0.84 + 0.16 * r + 0.16 * (A - 0.5) + 0.12 * (F - 0.5)) * (0.55 + 0.45 * j) * (1 - 0.25 * crack)), 0.25 + 0.5 * j + 0.1 * F)
    pit = step(noise(0.8, 14), 0.80, 0.92)
    put(g((0.92 + 0.22 * (A - 0.5) - 0.13 * step(S, 0.55, 0.9)) * (1 - 0.35 * pit) * (1 - 0.35 * crack)), 0.6 - 0.35 * pit + 0.08 * F)
    x = np.arange(N) / N
    wave = 0.5 + 0.5 * np.sin(2 * np.pi * 12 * x)[None] * flat
    rust = step(0.5 * S + 0.5 * B, 0.55, 0.72)[..., None]
    put(g(0.80 + 0.22 * wave + 0.10 * (B - 0.5)) * (1 - rust) + np.array([0.55, 0.30, 0.17]) * rust, wave)
    y = np.arange(N)[:, None] * flat
    pl = np.random.default_rng(8).random(8)[(y // 64).astype(int)]
    e = step(np.minimum(y % 64, 63 - y % 64), 0.5, 2.5)
    gr = noise(1.3, 15, (1.0, 0.07))
    put(np.array([1.0, 0.95, 0.88]) * ((0.72 + 0.26 * pl + 0.40 * (gr - 0.5)) * (0.45 + 0.55 * e))[..., None], 0.3 + 0.4 * e + 0.25 * gr)
    scr = step(noise(1.2, 16, (0.10, 1.0)), 0.80, 0.86) * 0.5 + chip * 0.7
    put(g(0.96 + 0.07 * (A - 0.5)) * (1 - 0.35 * scr[..., None]), 0.55 - 0.1 * scr)
    wv = 0.5 + 0.25 * np.sin(2 * np.pi * 128 * x)[None] + 0.25 * np.sin(2 * np.pi * 128 * x)[:, None]
    put(g(0.90 + 0.10 * wv + 0.10 * (A - 0.5)), wv * 0.3 + 0.35 + 0.3 * A)
    bk = noise(1.2, 17, (0.16, 1.0))
    put(g(0.55 + 0.75 * bk), bk)
    sl = (np.arange(N)[:, None] % 32) / 32
    put(g((0.72 + 0.34 * np.sin(np.pi * sl) * flat) * (0.95 + 0.14 * (B - 0.5)) - 0.12 * step(S, 0.6, 0.9)), np.sin(np.pi * sl) * flat)
    put(g(0.80 + 0.45 * (A - 0.5) + 0.35 * (grit - 0.5)), 0.5 + 0.4 * (B - 0.5) + 0.2 * (grit - 0.5))
    r, j = bricks(64, 64, 2.0, 21, 0.0)
    put(g((0.90 + 0.12 * r) * (0.62 + 0.38 * j)), 0.3 + 0.4 * j)
    put(*leaves())
    # grass: short strokes; foliage: a closed crown of small leaves for trees seen from some way off
    bl = noise(0.9, 31, (0.22, 1.0)); cl = noise(1.5, 32)
    put(np.dstack([0.80 + 0.42 * (bl - 0.5) + 0.26 * (cl - 0.5), 0.83 + 0.40 * (bl - 0.5) + 0.20 * (cl - 0.5), 0.78 + 0.34 * (bl - 0.5) + 0.2 * (cl - 0.5)]), 0.3 + 0.5 * bl)
    put(*crown())
    # rock: tilted strata, cracks and lichen
    st = noise(1.1, 41, (1.0, 0.16)); ck = 1 - step(np.abs(noise(1.5, 42) - 0.5), 0.0, 0.022); fc = step(noise(1.9, 43), 0.35, 0.65)
    c = (0.72 + 0.42 * (st - 0.5) + 0.20 * fc + 0.16 * (F - 0.5)) * (1 - 0.42 * ck)
    li = step(noise(1.4, 44), 0.66, 0.78)[..., None] * 0.35
    put(g(c) * (1 - li) + np.array([0.72, 0.76, 0.48]) * li, 0.35 + 0.4 * st + 0.2 * fc - 0.35 * ck)
    return (np.array(out) * 255 + 0.5).astype("u1")


def crown():
    """Tileable tree crown: dark gaps below, lit leaves on top."""
    from stickman.stick import cr

    s = cr.ImageSurface(cr.FORMAT_ARGB32, N, N); k = cr.Context(s); r = np.random.default_rng(6)
    k.set_source_rgb(0.34, 0.36, 0.36); k.paint()
    n = 2600
    for i in range(n):
        x, y, a, l = r.uniform(0, N), r.uniform(0, N), r.uniform(0, 6.28), r.uniform(9, 19)
        b = 0.42 + 0.58 * (i / n) ** 0.8 + r.uniform(-0.08, 0.08)
        for dx in (-N, 0, N):
            for dy in (-N, 0, N):
                if -20 < x + dx < N + 20 and -20 < y + dy < N + 20:
                    k.save(); k.translate(x + dx, y + dy); k.rotate(a); k.move_to(-l, 0); k.curve_to(-l * 0.3, -l * 0.55, l * 0.5, -l * 0.45, l, 0); k.curve_to(l * 0.5, l * 0.45, -l * 0.3, l * 0.55, -l, 0)
                    k.set_source_rgb(b, b, b * 0.90); k.fill(); k.restore()
    s.flush()
    a = np.frombuffer(s.get_data(), "u1").reshape(N, N, 4).astype(float) / 255
    return a[:, :, 2::-1], a[:, :, 1]


def leaves():
    """A tile of overlapping leaflets. Alpha is the cut-out."""
    from stickman.stick import cr

    s = cr.ImageSurface(cr.FORMAT_ARGB32, N, N)
    k = cr.Context(s)
    r = np.random.default_rng(4)
    for i in range(420):
        px, py = N / 2 + (r.normal(0, 0.19, 2) * N)
        a, l = r.uniform(0, 6.28), r.uniform(26, 46)
        if not (l < px < N - l and l < py < N - l):
            continue
        b = 0.50 + 0.50 * i / 420 + r.uniform(-0.09, 0.09)
        k.save(); k.translate(px, py); k.rotate(a)
        k.move_to(-l, 0); k.curve_to(-l * 0.3, -l * 0.42, l * 0.5, -l * 0.36, l, 0); k.curve_to(l * 0.5, l * 0.36, -l * 0.3, l * 0.42, -l, 0)
        k.set_source_rgba(b, b, b * 0.90, 1); k.fill_preserve(); k.set_line_width(1.4); k.set_source_rgba(b * 0.66, b * 0.68, b * 0.60, 1); k.stroke(); k.move_to(-l * 0.8, 0); k.line_to(l * 0.8, 0); k.set_line_width(1.1); k.set_source_rgba(b * 0.78, b * 0.80, b * 0.70, 1); k.stroke()
        k.restore()
    s.flush()
    a = np.frombuffer(s.get_data(), "u1").reshape(N, N, 4).astype(float) / 255
    rgb = a[:, :, 2::-1] / np.maximum(a[:, :, 3:], 1e-3)
    return np.where(a[:, :, 3:] > 0.02, rgb, 0.55), a[:, :, 3]


def sky(sun, horizon, zenith, glow, cloud=0.5, lit=(1, 1, 1), shade=(0.62, 0.68, 0.80), seed=3, w=2048, h=1024):
    """Painted sky as an equirectangular picture in display values: gradient, sun glow and lit cumulus."""
    y, x = np.mgrid[:h, :w]
    el = (0.5 - (y + 0.5) / h) * np.pi
    az = (x + 0.5) / w * 2 * np.pi - np.pi
    d = np.stack([np.cos(el) * np.sin(az), np.sin(el), -np.cos(el) * np.cos(az)], -1)
    up = np.clip(d[..., 1], 0, 1)[..., None]
    c = np.array(horizon) + (np.array(zenith) - np.array(horizon)) * (1 - np.exp(-up * 3.4))
    mu = np.clip(d @ np.asarray(sun), 0, 1)[..., None]
    c = c + np.array(glow) * (0.30 * mu ** 5 + 0.35 * mu ** 50)
    if cloud > 0:
        big, mid, fine = noise(2.0, seed, n=1024), noise(1.55, seed + 1, n=1024), noise(1.25, seed + 2, n=1024)
        f = 0.60 * big + 0.30 * mid + 0.13 * fine

        def dens(ox, oz):
            k = 1 / np.maximum(d[..., 1] + 0.10, 0.03)
            u = ((d[..., 0] + ox) * k * 150 + 300).astype(int) % 1024
            v = ((d[..., 2] + oz) * k * 150 + 100).astype(int) % 1024
            return f[v, u]

        a, s = dens(0, 0), dens(sun[0] * 0.05, sun[2] * 0.05)
        m = step(a, 0.70 - 0.32 * cloud, 0.80 - 0.32 * cloud) * step(d[..., 1], 0.0, 0.07)
        light = np.clip(0.62 + (a - s) * 6.0 - (a - 0.62) * 1.5, 0, 1)[..., None]
        cc = np.array(shade) + (np.array(lit) - np.array(shade)) * light
        c = c + (cc - c) * (m[..., None] * 0.94)
    return np.clip(c, 0, 1)
