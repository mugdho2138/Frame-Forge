"""Work out the light of a place once, on the graphics chip, and keep it on disk."""
import hashlib
import os
import time

import moderngl
import numpy as np

from .bvh import build

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.environ.get("FRAMEFORGE_CACHE") or os.path.join(os.path.expanduser("~"), ".cache", "frameforge")


def source(*names, head=""):
    return "#version 430\n" + head + "\n" + "\n".join(open(os.path.join(HERE, "shaders", n)).read() for n in names)


def noise(n=2048, cells=8, seed=5):
    """A repeating fBm picture: value, slope per cell (x, y), and a rougher one. Kept on disk."""
    fn = os.path.join(CACHE, "live_noise2_%d_%d.npy" % (n, seed))
    if os.path.exists(fn):
        return np.load(fn)
    r = np.random.default_rng(seed)
    x = np.arange(n) / n * cells

    def layer(f):
        c = int(cells * f)
        a = r.random((c, c)) * 2 * np.pi
        g = np.stack([np.cos(a), np.sin(a)], 2).astype("f4")
        t = x * f
        i = t.astype(int) % c
        u = (t - np.floor(t)).astype("f4")
        w = u * u * u * (u * (u * 6 - 15) + 10)
        j = (i + 1) % c
        d = lambda iy, ix, oy, ox: g[iy][:, ix, 0] * (u[None] - ox) + g[iy][:, ix, 1] * (u[:, None] - oy)
        p, q = d(i, i, 0, 0), d(i, j, 0, 1)
        s, t2 = d(j, i, 1, 0), d(j, j, 1, 1)
        return (p + (q - p) * w[None]) * (1 - w[:, None]) + (s + (t2 - s) * w[None]) * w[:, None]
    A = [np.zeros((n, n), "f4"), np.zeros((n, n), "f4")]
    tot = [0., 0.]
    f, k = 1, 0
    while cells * f <= n // 2:
        L = layer(f)
        for z, ro in enumerate((.56, .66)):
            A[z] += L * ro ** k
            tot[z] += ro ** k
        f, k = f * 2, k + 1
    A = [a / t * .63 + .5 for a, t in zip(A, tot)]
    sm = A[0]
    gx = (np.roll(sm, -1, 1) - np.roll(sm, 1, 1)) * n / (2 * cells)
    gy = (np.roll(sm, -1, 0) - np.roll(sm, 1, 0)) * n / (2 * cells)
    out = np.stack([A[0], gx, gy, A[1]], 2).astype("f2")
    os.makedirs(CACHE, exist_ok=True)
    np.save(fn, out)
    return out


class Lit:
    """A place on the graphics chip: triangles, box tree, materials, lamps and its light map."""

    def __init__(self, ctx, place, eyes, size=2048, detail=260.0, fine=.7, spp=(64, 48, 256), log=print, texture=noise):
        self.ctx, self.place, t0 = ctx, place, time.time()
        place.layout(eyes, size, detail, fine)
        self.V, self.I, solid = place.triangles()
        t, self.I = self.I[solid % 2 == 1], self.I[solid >= 2]
        P, U = self.V[:, :3], self.V[:, 6:8]
        self.groups = 1 + max([int(l[19]) for l in place.lights], default=0)
        p0, p1, p2 = P[t[:, 0]], P[t[:, 1]], P[t[:, 2]]
        nodes, order = build(np.minimum(np.minimum(p0, p1), p2), np.maximum(np.maximum(p0, p1), p2))
        t, p0, p1, p2 = t[order], p0[order], p1[order], p2[order]
        pack = lambda uv: (lambda q: (q[:, 0] | (q[:, 1] << 16)).view("f4"))(np.clip(uv * 65535 + .5, 0, 65535).astype("u4"))
        tri = np.concatenate([np.c_[p0, pack(U[t[:, 0]])], np.c_[p1 - p0, pack(U[t[:, 1]])], np.c_[p2 - p0, pack(U[t[:, 2]])]], 1).astype("f4")
        buf = lambda a: ctx.buffer(np.ascontiguousarray(a).tobytes() or b"\0" * 80)
        self.buffers = [buf(nodes), buf(tri), buf(self.V[t[:, 0], 8].astype("i4")), buf(np.array(place.mats, "f4")), buf(np.array(place.lights, "f4"))]
        nz = texture()
        self.noise = ctx.texture(nz.shape[1::-1], 4, nz.tobytes(), dtype="f2")
        self.noise.build_mipmaps()
        self.noise.filter, self.noise.anisotropy = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR), 8.0
        im, tint, rz = place.sky_map if place.sky_map else (np.zeros((1, 1, 3), "f4"), place.world, 0.0)
        self.sky = ctx.texture(im.shape[1::-1], 3, np.ascontiguousarray(im).astype("f4").tobytes(), dtype="f4")
        self.sky.repeat_y = False
        self.uni = dict(world=tuple(map(float, tint)), sky_rot=(np.cos(rz), np.sin(rz), float(place.sky_map is not None), 0.0), n_lights=len(place.lights))
        self.size, self.E, self.D = size, [], []
        log("place: %d charts, %d triangles, light detail %.0f, %.1fs" % (len(place.laid), len(t), place.detail, time.time() - t0))
        t0 = time.time()
        key = self._key(spp)
        fn = os.path.join(CACHE, "light_%s.npz" % key)
        if os.path.exists(fn):
            z = np.load(fn)
            for g in range(self.groups):
                self.E.append(self._tex(z["e%d" % g].tobytes())), self.D.append(self._tex(z["d%d" % g].tobytes()))
            log("light: from disk, %.1fs" % (time.time() - t0))
        else:
            self._bake(spp)
            ctx.finish()
            os.makedirs(CACHE, exist_ok=True)
            tmp = fn + ".%d.tmp.npz" % os.getpid()
            np.savez(tmp, **{k + str(g): np.frombuffer(x.read(), "f2") for g in range(self.groups) for k, x in (("e", self.E[g]), ("d", self.D[g]))})
            os.replace(tmp, fn)
            log("light: worked out in %.1fs" % (time.time() - t0))

    def _key(self, spp):
        h = hashlib.sha1(repr((spp, self.size, self.uni)).encode())
        for a in (self.V, self.I, np.array(self.place.mats, "f4"), np.array(self.place.lights, "f4"), self.place.sky_map[0] if self.place.sky_map else np.zeros(1)):
            h.update(np.ascontiguousarray(a).tobytes())
        for n in ("common.glsl", "bake.comp", "smooth.comp"):
            h.update(open(os.path.join(HERE, "shaders", n), "rb").read())
        return h.hexdigest()[:20]

    def _tex(self, data=None):
        t = self.ctx.texture((self.size, self.size), 4, data, dtype="f2")
        t.filter = (moderngl.LINEAR, moderngl.LINEAR)
        t.repeat_x = t.repeat_y = False
        return t

    def bind(self, prog):
        for i, b in enumerate(self.buffers):
            b.bind_to_storage_buffer(i)
        self.noise.use(0), self.sky.use(1)
        for k, v in dict(self.uni, noise_tex=0, sky_tex=1).items():
            if k in prog:
                prog[k].value = v

    def _bake(self, spp):
        ctx = self.ctx
        XY, P, N = self.place.texels()
        n = len(P)
        ids = np.repeat(np.arange(len(self.place.laid)), [(c.tw + 2) * (c.th + 2) for c in self.place.laid]).astype("f4")
        # neighbours share work: keep texels in map order
        o = np.lexsort((XY[:, 0], XY[:, 1] // 8))
        XY, P, N, ids = XY[o], P[o], N[o], ids[o]
        at = np.full((self.size, self.size), -1, "i4")
        at[XY[:, 1], XY[:, 0]] = np.arange(n)
        tp = np.c_[P, (XY[:, 0].astype("u4") | (XY[:, 1].astype("u4") << 16)).view("f4")].astype("f4")
        z = b"\0" * (n * 32)
        bufs = {5: ctx.buffer(tp.tobytes()), 6: ctx.buffer(np.c_[N, ids].astype("f4").tobytes()), 7: ctx.buffer(z), 8: ctx.buffer(z), 9: ctx.buffer(at.tobytes()), 10: ctx.buffer(z)}
        cs = ctx.compute_shader(source("common.glsl", "bake.comp", head="#define FLAT_TEX\n#define fwidth_(x) 0."))
        sm = ctx.compute_shader(source("smooth.comp"))

        def run(p, chunk, **u):
            for k, v in dict(u, total=n).items():
                if k in p:
                    p[k].value = v
            for a in range(0, n, chunk):
                if "first" in p:
                    p["first"].value = a
                p.run((min(chunk, n - a) + 63) // 64)
                ctx.memory_barrier()
                if chunk < n:
                    ctx.finish()       # short jobs only: the driver stops long ones
        for g in range(self.groups):
            e, d = self._tex(), self._tex()
            self.bind(cs)
            for i, b in bufs.items():
                b.bind_to_storage_buffer(i)
            prev = self._tex(b"\0" * (self.size ** 2 * 8))
            for i in (7, 8):
                bufs[i].clear()
            nd = max(1, spp[0] // 8)
            for s in range(nd):
                run(cs, 1 << 18, what=0, spp=8, seed=s, group=g)
            passes = [(spp[1], 3)] + [(spp[1], 3)] + [(spp[2], 3)]
            for k, (sp, _) in enumerate(passes):
                # what the last round left on the map, lamps included, is what this round sees
                self._show(run, sm, bufs, nd, smooth=1, n=n, e=e, d=d)
                prev.write(e.read())
                prev.use(2)
                cs["prev"].value = 2
                self.bind(cs)
                bufs[7].clear()
                for s in range(max(1, sp // 8)):
                    run(cs, 1 << 17, what=1, spp=8, seed=s, group=g)
            self._show(run, sm, bufs, nd, smooth=3, n=n, e=e, d=d)
            self.E.append(e), self.D.append(d)
            prev.release()
        for b in bufs.values():
            b.release()

    def _show(self, run, sm, bufs, nd, smooth, n, e, d):
        sm["width"].value = self.size
        q = lambda w, **k: run(sm, n, what=w, **k)
        q(0)
        for i in range(smooth):
            q(1, step_=1 << i, power=.35 if smooth > 1 else .8), q(3)
        q(4, weight=1.0 / nd), q(3)
        for _ in range(4):
            q(2, step_=1), q(3)
        e.bind_to_image(3, read=False, write=True), d.bind_to_image(4, read=False, write=True)
        q(5)
