"""Draw a lit place from any camera, live. Each frame is a handful of quick passes with the lens, the shutter and the edge moved a hair."""
import os

import moderngl
import numpy as np

from .bake import HERE, source


def look(E, A, lens, w, h, near=.02, far=600., roll=0.0):
    """Camera matrix; lens in mm on a 36 mm long side, as in the sets."""
    E, A = np.asarray(E, float), np.asarray(A, float)
    f = A - E
    f /= np.linalg.norm(f)
    r = np.cross(f, (0, 0, 1.0))
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    if roll:
        r, u = r * np.cos(roll) + u * np.sin(roll), u * np.cos(roll) - r * np.sin(roll)
    k = 2 * lens / 36
    kx, ky = k * max(w, h) / w, k * max(w, h) / h
    V = np.eye(4)
    V[:3, :3] = np.stack([r, u, -f])
    V[:3, 3] = -V[:3, :3] @ E
    P = np.zeros((4, 4))
    P[0, 0], P[1, 1], P[2, 2], P[2, 3], P[3, 2] = kx, ky, -(far + near) / (far - near), -2 * far * near / (far - near), -1
    return P, V, (f, r, u)


HALTON = [((i * .7548776662) % 1 - .5, (i * .5698402910) % 1 - .5) for i in range(1, 65)]


class View:
    def __init__(self, ctx, w, h):
        self.ctx, self.w, self.h = ctx, w, h
        self.prog = ctx.program(vertex_shader=source("view.vert"), fragment_shader=source("common.glsl", "view.frag", head="#define fwidth_(x) fwidth(x)"))
        self.post = ctx.program(vertex_shader=open(os.path.join(HERE, "shaders", "full.vert")).read(), fragment_shader=open(os.path.join(HERE, "shaders", "post.frag")).read())
        self.air = ctx.program(vertex_shader=open(os.path.join(HERE, "shaders", "full.vert")).read(), fragment_shader=source("common.glsl", "sky.frag", head="#define fwidth_(x) fwidth(x)"))
        self.airv = ctx.vertex_array(self.air, [])
        self.vao = ctx.vertex_array(self.post, [])
        self.card = ctx.program(vertex_shader=open(os.path.join(HERE, "shaders", "card.vert")).read(), fragment_shader=open(os.path.join(HERE, "shaders", "card.frag")).read())
        self.cardv = ctx.vertex_array(self.card, [(ctx.buffer(np.float32([0, 0, 1, 0, 0, 1, 1, 1]).tobytes()), "2f", 0)])
        def tex(a, b, t="f2"):
            q = ctx.texture((a, b), 4, dtype=t)
            q.repeat_x = q.repeat_y = False
            return q
        self.color, self.sum, self.out = tex(w, h), tex(w, h), tex(w, h, "f1")
        self.shine, self.guide, self.ssum, self.gsum, self.s2, self.kept, self.keep2, self.gkept = [tex(w, h) for _ in range(8)]
        self.fk, self.fk2, self.fgk = [ctx.framebuffer([t]) for t in (self.kept, self.keep2, self.gkept)]
        self.before = None
        depth = ctx.depth_renderbuffer((w, h))
        self.fb = ctx.framebuffer([self.color, self.shine, self.guide], depth)
        self.folk, self.folksum = tex(w, h), tex(w, h)
        self.fp, self.fpc, self.fps = ctx.framebuffer([self.folk], depth), ctx.framebuffer([self.folk]), ctx.framebuffer([self.folksum])
        self.fm, self.fa, self.fb2 = [ctx.framebuffer([t]) for t in (self.ssum, self.s2, self.color)]
        self.fg, self.fs, self.fo = ctx.framebuffer([self.gsum]), ctx.framebuffer([self.sum]), ctx.framebuffer([self.out])
        self.small = []
        a, b = w, h
        for _ in range(5):
            a, b = max(1, a // 2), max(1, b // 2)
            t = tex(a, b)
            self.small.append((t, ctx.framebuffer([t]), a, b))
        z = np.load(os.path.join(HERE, "agx.npz"))["lut"]
        self.lut = ctx.texture3d((40, 40, 40), 3, (z.astype("f4") / 4095).tobytes(), dtype="f4")
        self.lut.repeat_x = self.lut.repeat_y = self.lut.repeat_z = False
        self.places = {}

    def load(self, lit):
        """Hand a lit place to this view once; later frames only name it."""
        c = self.ctx
        vb, ib = c.buffer(lit.V.astype("f4").tobytes()), c.buffer(lit.I.astype("i4").tobytes())
        va = c.vertex_array(self.prog, [(vb, "3f 3f 2f 1f 1f 4f", *range(6))], ib)
        n = lit.size
        arr = []
        for src in (lit.E, lit.D):
            t = c.texture_array((n, n, len(src)), 4, b"".join(x.read() for x in src), dtype="f2")
            t.filter, t.repeat_x, t.repeat_y = (moderngl.LINEAR, moderngl.LINEAR), False, False
            arr.append(t)
        pics = lit.place.pictures
        s = 1024
        if pics:
            import cv2
            data = b"".join(cv2.resize(p, (s, s), interpolation=cv2.INTER_AREA).tobytes() for p in pics)
        else:
            data = b"\xff" * (s * s * 4)
        t = c.texture_array((s, s, max(1, len(pics))), 4, data)
        t.build_mipmaps()
        t.filter, t.anisotropy = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR), 8.0
        self.places[id(lit)] = (lit, va, arr, t)
        return lit

    def _set(self, p, **k):
        for a, b in k.items():
            if a in p:
                p[a].value = b

    def frame(self, lit, cams, expo=0.0, fstop=None, weights=(1, 1, 1, 1), bloom=.04, vig=0.0, grain=0.0, seed=0, haze=0.0, haze_col=(0, 0, 0), clean=(1, 2, 4, 1), read=True, smear=None, people=(), follows=False, contrast=0.0, sat=1.0, shade=(1, 1, 1), sun=(1, 1, 1)):
        """cams: one (eye, look at, lens[, focus distance[, roll]]) per pass, spread over the open shutter. Returns rgb bytes, top row first.
        smear: for each pass the cameras where its share of the shutter opens and closes; people: people.Card, drawn after the tone curve.
        contrast, sat, shade, sun: the grade of the place (people are left alone); shade tints the dark parts, sun the bright ones.
        follows: this frame comes right after the one drawn last, so what is known about its shine is used again."""
        c, p = self.ctx, self.prog
        fb = self.fb
        _, va, (e, d), pics = self.places[id(lit)]
        lit.bind(self.air), lit.bind(p)
        e.use(2), d.use(3), pics.use(4)
        self._set(p, light_e=2, light_d=3, pics=4, groups=lit.groups, haze=haze, haze_col=tuple(haze_col))
        p["gw"].value = tuple(map(float, weights))
        run = self.before[3] + 1 if follows and self.before and self.before[0] == id(lit) else 0
        self._set(p, calm=int(run > 3 and len(cams) <= 4))        # in a fast move little can be carried over: look as often as before
        for f in (self.fs, self.fm, self.fg, self.fps):
            f.clear()
        n = len(cams)
        mid = np.mean([HALTON[i % 64] for i in range(n)], 0)       # keep the picture centred however few passes
        for i, q in enumerate(cams):
            E, A, L = q[:3]
            P, V, (f, r, u) = look(E, A, L, self.w, self.h, roll=q[4] if len(q) > 4 else 0.0)
            jx, jy = np.subtract(HALTON[i % 64], mid)
            S = np.eye(4)
            S[0, 3], S[1, 3] = jx * 2 * 1.1 / self.w, jy * 2 * 1.1 / self.h
            O = np.eye(4)
            ey = np.asarray(E, float)
            if fstop:
                F = q[3] if len(q) > 3 else float(np.linalg.norm(np.subtract(A, E)))
                a, rr = i * 2.399963, np.sqrt((i + .5) / n) * L / 1000 / fstop / 2
                lx, ly = rr * np.cos(a), rr * np.sin(a)
                O[0, 2], O[1, 2], O[0, 3], O[1, 3] = -lx / F * 1, -ly / F * 1, -lx, -ly
                ey = ey + r * lx + u * ly
            self._set(p, eye=tuple(ey), seed=seed * 64 + i, nth=i, many=n)
            p["mvp"].write((S @ P @ O @ V).T.astype("f4").tobytes())
            fb.use()
            fb.clear(0, 0, 0, 0, depth=1.0)
            c.enable(moderngl.DEPTH_TEST | moderngl.CULL_FACE)
            c.disable(moderngl.BLEND)
            c.disable(moderngl.CULL_FACE)
            c.depth_func = "<"
            fb.color_mask = ((False,) * 4,) * 3
            p["pass_"].value = 0
            va.render()
            fb.color_mask = ((True,) * 4,) * 3
            c.depth_func = "<="
            fb.depth_mask = False
            p["pass_"].value = 1
            va.render()
            self._set(self.air, open_=(P[0, 0], P[1, 1]), shift=(S[0, 3], S[1, 3]), haze=haze, haze_col=tuple(haze_col))
            self.air["way"].write(np.stack([r, u, -f]).astype("f4").tobytes())
            self.airv.render(moderngl.TRIANGLES, 3)
            c.enable(moderngl.BLEND)
            c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA
            p["pass_"].value = 2
            va.render()
            ends = [np.asarray(m[0] @ m[1], float) for m in (look(*z[:3], self.w, self.h, roll=z[4] if len(z) > 4 else 0.0)[:2] for z in smear[i])] if smear else [P @ V] * 2
            if people:
                self._people(people, S, P @ V, ends, ey)
            fb.depth_mask = True
            c.disable(moderngl.DEPTH_TEST)
            c.blend_func = moderngl.ONE, moderngl.ONE
            if smear:
                self.guide.use(8)
                self._set(self.post, guide=8, eye=tuple(map(float, E)), open_=(P[0, 0], P[1, 1]), shift=(S[0, 3], S[1, 3]))
                self.post["way"].write(np.stack([r, u, -f]).astype("f4").tobytes())
                for m, z in zip(("va", "vb"), ends):
                    self.post[m].write(z.T.astype("f4").tobytes())
            for f, t in ((self.fs, self.color), (self.fm, self.shine), (self.fg, self.guide), (self.fps, self.folk)):
                if t is self.folk and not people:
                    continue
                f.use()
                self._quad(t, what=5 if smear and (t is self.color or t is self.shine) else 0, weight=1.0 / n)
            c.disable(moderngl.BLEND)
        self.gsum.use(8)
        P, V, (f, r, u) = look(*cams[n // 2][:3], self.w, self.h, roll=cams[n // 2][4] if len(cams[n // 2]) > 4 else 0.0)
        E = tuple(map(float, cams[n // 2][0]))
        if run:
            self.post["way"].write(np.stack([r, u, -f]).astype("f4").tobytes())
            self.post["va"].write(self.before[1].T.astype("f4").tobytes())
            self.fk2.use()
            self.kept.use(9), self.gkept.use(6)
            self._quad(self.ssum, what=6, guide=8, base=9, glow=6, eye=E, was=self.before[2], open_=(P[0, 0], P[1, 1]), fresh=max(.16, 1 / (run + 1)))
        else:
            self.fk2.use()
            self._quad(self.ssum, what=0, weight=1.0)
        self.kept, self.keep2, self.fk, self.fk2 = self.keep2, self.kept, self.fk2, self.fk
        self.before = (id(lit), P @ V, E, run)
        a, b = (self.kept, None), (self.s2, self.fa)
        for k in clean:                  # calm the grain in rough metal, never across an edge
            b[1].use()
            self._quad(a[0], what=3, guide=8, step_=float(k))
            a, b = b, a if a[1] else (self.ssum, self.fm)
        self.fb2.use()
        a[0].use(9)
        self._quad(self.sum, what=4, base=9)
        src = self.color
        for t, fb, a, b in self.small if bloom else ():
            fb.use()
            self._quad(src, what=1, px=(1.0 / a, 1.0 / b))
            src = t
        self.fo.use()
        self.small[-1][0].use(6), self.lut.use(7), self.folksum.use(10)
        self._quad(self.color, what=2, glow=6, lut=7, folk=10, folks=len(people), expo=expo, bloom=bloom, vig=vig, grain=grain, seed=seed, contrast=contrast, sat=sat, shade=tuple(shade), sun=tuple(sun))
        self.gsum, self.gkept, self.fg, self.fgk = self.gkept, self.gsum, self.fgk, self.fg
        if read:
            return np.frombuffer(self.fo.read(components=3, alignment=1), np.uint8).reshape(self.h, self.w, 3)[::-1]

    def _people(self, people, S, VP, ends, eye):
        c, p = self.ctx, self.card
        p["vp"].write(VP.T.astype("f4").tobytes())
        for m, z in zip(("va", "vb"), ends):
            p[m].write(z.T.astype("f4").tobytes())
        self._set(p, eye=tuple(map(float, eye)), shift=(S[0, 3], S[1, 3]), size=(self.w, self.h), pic=11)
        self.fb.use()
        self.fb.color_mask = ((True,) * 4, (True,) * 4, (False,) * 4)
        c.blend_func = moderngl.ZERO, moderngl.ONE_MINUS_SRC_ALPHA
        for k in people:
            for kind, at, ax, ay, dark in k.shadows:
                k.tex.use(11)
                self._set(p, kind=kind, at=at, ax=ax, ay=ay, box=k.box, dark=dark, nearer=.03)
                self.cardv.render(moderngl.TRIANGLE_STRIP)
        self.fb.color_mask = ((True,) * 4,) * 3
        self.fpc.clear()
        self.fp.use()
        self.fp.depth_mask = False
        c.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA
        for k in sorted(people, key=lambda k: -np.linalg.norm(np.subtract(k.at, eye))):
            ax, ay = k.axes(eye)
            k.tex.use(11)
            self._set(p, kind=0, at=tuple(map(float, k.at)), ax=ax, ay=ay, box=k.box, tint=k.tint, nearer=k.nearer)
            self.cardv.render(moderngl.TRIANGLE_STRIP)
        self.fp.depth_mask = True
        self.fb.use()

    def _quad(self, tex, **k):
        tex.use(5)
        self._set(self.post, src=5, **k)
        self.vao.render(moderngl.TRIANGLES, 3)
