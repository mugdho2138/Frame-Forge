"""Optional photographic render path for FrameForge.

Smooth and skinned meshes, shell fur, latex, glazing, foliage wind, a movable sun shadow,
contact occlusion, volumetric clouds and lens blur. Voxel characters drawn with Stage.box
share the same light. World units are metres. Older stages never enter this path.
"""
import numpy as np, moderngl as gl, os
from math import tan, pi
from pathlib import Path
from functools import lru_cache
from scipy import ndimage
from frameforge.core.engine import Stage, V, T, view, unit

SH = Path(__file__).with_name("shaders")
FAR = 4000.0

_LINEAR = ((np.arange(256) / 255.0) ** 2.2).astype("f4")


class Mesh:
    """rows: position3 normal3 linear-colour3 material4(rough, kind, extra, aux) [bone4 weight4]"""

    count = 0

    def __init__(self, rows, tris, skin=False):
        self.rows = np.asarray(rows, "f4")
        self.tris = np.asarray(tris, "i4")
        self.skin = skin
        lo, hi = self.rows[:, :3].min(0), self.rows[:, :3].max(0)
        # Group triangles by material so each group runs its own compact shader.
        kd = np.rint(self.rows[self.tris[:, 0], 10]).astype(int)
        o = np.argsort(kd, kind="stable")
        self.tris, kd = self.tris[o], kd[o]
        self.ranges = {int(k): (int(np.searchsorted(kd, k)), int((kd == k).sum())) for k in np.unique(kd)}
        if skin:
            r = self.rows
            comb = np.array([0, -0.55, -0.8], "f4")
            self.comb = comb - r[:, 3:6] * (r[:, 3:6] @ comb)[:, None]
            self.bi, self.bw = r[:, 13:17].astype(int), r[:, 17:21]
            self.fixed = np.concatenate([r[:, 6:13], r[:, :3]], 1).astype("f4")
        self.c, self.r = (lo + hi) / 2, float(np.linalg.norm(hi - lo) / 2)
        Mesh.count += 1
        self.id = Mesh.count


# horizon, zenith, sun glow, low haze, ambient from above, ambient from below
DAY = ((0.47, 0.68, 0.98), (0.045, 0.165, 0.52), (1.0, 0.72, 0.42), (0.88, 0.80, 0.68), (0.36, 0.47, 0.66), (0.235, 0.215, 0.13))
SUNSET = ((0.95, 0.42, 0.20), (0.085, 0.10, 0.36), (1.5, 0.66, 0.24), (1.25, 0.60, 0.27), (0.44, 0.38, 0.56), (0.30, 0.20, 0.20))
NIGHT = ((0.032, 0.095, 0.27), (0.0035, 0.010, 0.050), (0.20, 0.38, 0.80), (0.055, 0.150, 0.37), (0.080, 0.140, 0.32), (0.036, 0.052, 0.11))


class Part:
    """A material range inside a shared index buffer."""

    def __init__(self, va, first, count):
        self.va, self.first, self.count = va, first, count

    def render(self):
        self.va.render(vertices=self.count, first=self.first)


class Film(Stage):
    """A Stage with meshes. draw() accepts a model matrix and optional bone matrices."""

    cinematic = True

    def __init__(self):
        super().__init__()
        self.items = []
        self.sun = unit(V(-0.52, 0.42, 0.76))
        self.sun_color = (3.1, 2.45, 1.72)
        self.shadow = (V(0, 0, 0), 8.0)
        self.t = 0.0
        self.gust = 1.0
        self.fog = 0.0016
        self.exp = 0.92
        self.aperture = 0.008
        self.ambient = 1.0
        self.clouds = (420.0, 900.0, 0.50)
        self.cloud_steps = 26
        self.cloud_wind = (0.0, 0.0)
        self.lamps = []
        self.sky = DAY
        self.unit = 1.0  # size of a "metre" for contact shade, fog and lamps: lets one take move between scales
        self.sun_range = 60.0  # distance to the sun shadow camera; raise it for tall casters
        self.shadow_far = None  # optional (centre, radius) of a second, wide shadow window
        self.spot = None  # optional (point, inner radius, outer radius): confine the sun to a lamp cone
        self.env = 0.0  # 1 tints reflections and the ground half of the sky with the current palette
        self.lamp_spec = 0.0
        self.storm = 0.0, 0.0, 0.0, 0.0  # hurricane sky: strength, rotation, sideways drift, lightning
        self.night = 0.0  # share of lit windows for FACADE
        self.morph = 1e6, 1.0  # STREET: radius of the city wave, softness
        self.atlas = None  # RGB image array for ATLAS materials
        self.prev = None  # camera of the previous frame, for motion blur
        self.shutter = 0.0  # fraction of the frame interval the shutter is open
        self.shafts = 0.0  # sunlit air: about 0.3 for clear haze, 1 for mist or smoke
        self.tone = (1.0, 1.0, 1.0), (1.0, 1.0, 1.0), 1.0, 1.0  # shadow tint, highlight tint, contrast, saturation
        self.exposures = None  # stages spread over one open shutter; the renderer averages them

    def draw_set(self, meshes, m=None, **kw):
        """Draw a spatially split set; pieces outside the lens are culled individually."""
        for q in meshes:
            self.draw(q, m, **kw)

    def draw(self, mesh, m=None, bones=None, tint=(1, 1, 1), shells=0, blow=(0, 0, 0), shadow=True, glass=False, fade=0.0):
        if fade < 0.999:
            self.items.append((mesh, np.eye(4) if m is None else m, bones, tint, shells, blow, shadow, glass, fade))


def noise3(n=64):
    r = np.random.default_rng(7)

    def smooth(s, cells):
        g = r.random((cells,) * 3)
        g = np.tile(g, (3, 3, 3))
        z = ndimage.zoom(g, n / cells, order=3, mode="grid-wrap", grid_mode=True)
        return z[n : 2 * n, n : 2 * n, n : 2 * n]

    def worley(cells):
        p = (np.stack(np.meshgrid(*[np.arange(cells)] * 3, indexing="ij"), -1) + r.random((cells,) * 3 + (3,))).reshape(-1, 3) / cells
        from scipy.spatial import cKDTree

        g = (np.stack(np.meshgrid(*[np.arange(n)] * 3, indexing="ij"), -1).reshape(-1, 3) + 0.5) / n
        d, _ = cKDTree(p, boxsize=1.0000001).query(g)
        return 1 - np.clip(d * cells, 0, 1).reshape((n,) * 3)

    nrm = lambda a: (a - a.min()) / (a.max() - a.min())
    base = nrm(0.6 * smooth(0, 4) + 0.28 * smooth(0, 8) + 0.12 * smooth(0, 16))
    w = 0.55 * worley(4) + 0.3 * worley(8) + 0.15 * worley(16)
    R = nrm(base * 0.55 + w * 0.62)
    G = nrm(0.6 * worley(6) + 0.4 * worley(12))
    B = ndimage.gaussian_filter(r.random((n,) * 3), 0.62, mode="wrap")
    B = np.argsort(np.argsort(B.ravel())).reshape(B.shape) / B.size
    return (np.stack([R, G, B, np.ones_like(R)], -1) * 255).astype("u1")


def rounded_cube():
    """Corner points with split normals, so the vertex stage can bevel any box size."""
    v, f = [], []

    def add(c, n):
        v.append([*c, *unit(np.array(n, float))])
        return len(v) - 1

    S = [-1, 1]
    face = {}
    for ax in range(3):
        for s in S:
            n = np.zeros(3); n[ax] = s
            for a in S:
                for b in S:
                    c = np.zeros(3); c[ax] = s; c[(ax + 1) % 3] = a; c[(ax + 2) % 3] = b
                    face[ax, tuple(c)] = add(c, n)
    mid = {}
    for c in [(x, y, z) for x in S for y in S for z in S]:
        for ax in range(3):
            n = np.array(c, float); n[ax] = 0
            mid[ax, c] = add(c, n)
        mid[3, c] = add(c, c)

    def tri(a, b, c):
        n = np.array(v[a][3:]) + v[b][3:] + v[c][3:]
        p = [np.array(v[i][:3]) + 0.2 * np.array(v[i][3:]) for i in (a, b, c)]
        f.append([a, b, c] if np.cross(p[1] - p[0], p[2] - p[0]) @ n > 0 else [a, c, b])

    for ax in range(3):
        o = [(ax + 1) % 3, (ax + 2) % 3]
        for s in S:
            q = []
            for a, b in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
                c = [0, 0, 0]; c[ax] = s; c[o[0]] = a; c[o[1]] = b
                q.append(face[ax, tuple(map(float, c))])
            tri(q[0], q[1], q[2]); tri(q[0], q[2], q[3])
        for a in S:
            for b in S:
                e = []
                for s in S:
                    c = [0, 0, 0]; c[ax] = s; c[o[0]] = a; c[o[1]] = b
                    k = tuple(map(float, c))
                    e.append((face[o[0], k], mid[ax, tuple(c)], face[o[1], k]))
                for i in (0, 1):
                    tri(e[0][i], e[1][i], e[1][i + 1]); tri(e[0][i], e[1][i + 1], e[0][i + 1])
    for c in [(x, y, z) for x in S for y in S for z in S]:
        k = tuple(map(float, c))
        F = [face[i, k] for i in range(3)]
        E = [mid[i, c] for i in range(3)]
        m = mid[3, c]
        for i in range(3):
            tri(F[i], E[(i + 2) % 3], m); tri(F[i], m, E[(i + 1) % 3])
    return np.array(v, "f4"), np.array(f, "i4")


class Cinematic:
    def __init__(self, ctx, W, H, quality=None):
        """quality scales internal shading (0.5 to 1). The grade and output stay at native size."""
        q = float(quality or os.environ.get("FRAMEFORGE_QUALITY", 0) or 1)
        if not 0.5 <= q <= 1:
            raise ValueError("quality must be 0.5 to 1")
        self.OW, self.OH = W, H
        W, H = round(W * q / 2) * 2, round(H * q / 2) * 2
        self.c, self.W, self.H = ctx, W, H
        c = ctx
        com = (SH / "cine_common.glsl").read_text()
        vert = (SH / "cine.vert").read_text()
        frag = (SH / "cine.frag").read_text()
        post = (SH / "cine_post.frag").read_text()

        def prog(tag, kind):
            d = "".join(f"#define {x}\n" for x in tag) + f"#define KIND {kind}\n#define LAMPS 8\n#define TAPS {8 if q >= 1 else 5}\n"
            vs = vert.replace("#version 330\n", "#version 330\n" + d)
            fs = com + d + frag
            return c.program(vertex_shader=vs, fragment_shader=fs), c.program(vertex_shader=vs, fragment_shader="#version 330\nvoid main(){}")

        self.make, self.tags = prog, dict(mesh=[], skin=["SKIN"], fur=["SKIN", "FUR"], box=["BOX"])
        self.p, self.common = {}, None
        self.p["box"] = prog(["BOX"], 11)
        full = "#version 330\nout vec2 uv;void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2-1,0,1);}"
        self.q = {}
        for k in ["AO", "CLOUD", "SHAFT", "COMB", "MOTION", "BRIGHT", "BLUR", "LENS", "FINAL"]:
            pr = c.program(vertex_shader=full, fragment_shader=com + f"#define {k}\n" + post)
            self.q[k] = (pr, c.vertex_array(pr, []))
        self.skyp = c.program(
            vertex_shader="#version 330\nout vec2 uv;void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2-1,.999999,1);}",
            fragment_shader=com + (SH / "cine_sky.frag").read_text(),
        )
        self.skyv = c.vertex_array(self.skyp, [])
        self.nz = c.texture3d((64, 64, 64), 4, noise3().tobytes())
        self.nz.build_mipmaps()
        self.nz.filter = (gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR)
        self.sm = c.depth_texture((2048, 2048))
        self.sm.repeat_x = self.sm.repeat_y = False
        self.sf = c.framebuffer([], self.sm)
        self.sm2 = c.depth_texture((2048, 2048))
        self.sm2.repeat_x = self.sm2.repeat_y = False
        self.sf2 = c.framebuffer([], self.sm2)
        self.atl = c.texture((1, 1), 3, b"\xff\xff\xff")
        self.atl_id = None
        self.ms = c.framebuffer([c.renderbuffer((W, H), 4, samples=4, dtype="f2")], c.depth_renderbuffer((W, H), samples=4))

        def tex(k, n=4):
            t = c.texture((max(1, W // k), max(1, H // k)), n, dtype="f2")
            t.repeat_x = t.repeat_y = False
            return t, c.framebuffer([t])

        self.raw, self.rawf = tex(1)
        self.comb, self.combf = tex(1)
        self.mb, self.mbf = tex(1)
        self.ao, self.aof = tex(2)
        self.cl, self.clf = tex(4)
        self.shf, self.shff = tex(4)
        self.ln, self.lnf = tex(2)
        self.b0, self.b0f = tex(4)
        self.b1, self.b1f = tex(4)
        self.out = c.simple_framebuffer((self.OW, self.OH))
        self.gpu = {}
        cv, cf = rounded_cube()
        self.cube = c.buffer(cv.tobytes()), c.buffer(cf.tobytes())
        self.box = c.buffer(reserve=19 * 4 * 6000)
        self.boxv = [
            c.vertex_array(p, [(self.cube[0], "3f 3f", "v", "n"), (self.box, "4f 4f 4f 3f 4f/i", "a", "b", "d", "size", "paint")], self.cube[1], skip_errors=True)
            for p in self.p["box"]
        ]

    def program(self, key):
        """Compile on first use, then receive this frame's shared uniforms."""
        if key not in self.p:
            self.p[key] = self.make(self.tags[key[0]], key[1])
            if self.common:
                self.put(self.p[key][0], **self.common[0])
                self.put(self.p[key][1], **self.common[1])
        return self.p[key]

    def vao(self, mesh, key, shadow):
        k = (mesh.id, key, shadow)
        if k not in self.gpu:
            if mesh.id not in self.gpu:
                if mesh.skin:
                    self.gpu[mesh.id] = self.c.buffer(reserve=len(mesh.rows) * 36, dynamic=True), self.c.buffer(mesh.tris.tobytes()), self.c.buffer(mesh.fixed.tobytes())
                else:
                    self.gpu[mesh.id] = self.c.buffer(mesh.rows.tobytes()), self.c.buffer(mesh.tris.tobytes())
            vb, ib = self.gpu[mesh.id][:2]
            if mesh.skin:
                buf = [(vb, "3f 3f 3f", "v", "n", "o"), (self.gpu[mesh.id][2], "3f 4f 3f", "c", "m", "bind")]
            else:
                buf = [(vb, "3f 3f 3f 4f", "v", "n", "c", "m")]
            first, count = mesh.ranges[key[1]] if key[1] in mesh.ranges else (0, len(mesh.tris))
            va = self.c.vertex_array(self.program(key)[shadow], buf, ib, skip_errors=True)
            self.gpu[k] = Part(va, first * 3, count * 3)
        return self.gpu[k]

    def skin(self, mesh, bones):
        """One linear-blend pass per frame, shared by shadow, coat base and every fur layer."""
        self.vao(mesh, ("skin", 0), 1)
        B = np.asarray(bones, "f4")
        M = np.einsum("nk,nkij->nij", mesh.bw, B[mesh.bi][:, :, :3], optimize=True)
        r = mesh.rows
        out = np.empty((len(r), 9), "f4")
        R = M[:, :, :3]
        out[:, :3] = np.einsum("nij,nj->ni", R, r[:, :3]) + M[:, :, 3]
        out[:, 3:6] = np.einsum("nij,nj->ni", R, r[:, 3:6])
        out[:, 6:9] = np.einsum("nij,nj->ni", R, mesh.comb)
        self.gpu[mesh.id][0].write(out.tobytes())

    @staticmethod
    def put(p, **kw):
        for k, x in kw.items():
            if k in p:
                if isinstance(x, (int, float)):
                    p[k].value = x
                else:
                    a = np.asarray(x, "f4")
                    p[k].write((a.swapaxes(-1, -2) if a.ndim >= 2 and a.shape[-1] == a.shape[-2] and k[:4] != "lamp" else a).tobytes())

    def frame(self, s, target=None):
        if s.exposures:  # true motion blur for people and props: average in linear light
            total = 0.0
            for e in s.exposures:
                total = total + _LINEAR[np.frombuffer(self.frame(e), "u1")]
            out = np.clip((total / len(s.exposures)) ** (1 / 2.2) * 255 + 0.5, 0, 255).astype("u1").tobytes()
            if target is None:
                return out
            target.write(out)
            return
        c, W, H, put = self.c, self.W, self.H, self.put
        eye, tgt, fov = s.cam[:3]
        focus = s.cam[3] if len(s.cam) > 3 else np.linalg.norm(eye - tgt)
        f = 1 / tan(fov * pi / 360)
        near = getattr(s, "near", 0.08)
        A, B = -(FAR + near) / (FAR - near), -2 * FAR * near / (FAR - near)
        proj = np.array([[f * H / W, 0, 0, 0], [0, f, 0, 0], [0, 0, A, B], [0, 0, -1, 0]])
        vw = view(eye, tgt)
        roll = getattr(s, "roll", 0)
        if roll:
            vw = T(0, 0, 0, 0, 0, roll) @ vw
        vp = proj @ vw
        sc, sr = s.shadow
        def sun_view(sc, sr, D):
            lv = view(sc + s.sun * D, sc)
            # Snap the light window to whole texels: no crawling shadow edges.
            tx = 2 * sr / 2048
            for i in (0, 1):
                lv[i, 3] = round(lv[i, 3] / tx) * tx
            return np.diag([1 / sr, 1 / sr, -1 / (1.5 * D), 1]) @ T(0, 0, D) @ lv

        D = float(s.sun_range)
        lvp = sun_view(sc, sr, D)
        sc2, sr2 = s.shadow_far or (sc, 0.0)
        lvp2 = sun_view(sc2, sr2, D) if sr2 else lvp
        rays = np.linalg.inv(vw[:3, :3]) @ np.diag([W / (H * f), 1 / f, -1])
        lp, lc = np.zeros((8, 4)), np.zeros((8, 3))
        for i, (p, col, *w) in enumerate(s.lamps[:8]):
            lp[i] = [*p, 1 / (w[0] if w else 1) ** 2]
            lc[i] = col
        sp = s.spot or (V(0, 0, 0), 1.0, 2.0)
        if s.atlas is not None and self.atl_id != id(s.atlas):
            self.atl_id = id(s.atlas)
            h_, w_ = s.atlas.shape[:2]
            self.atl = c.texture((w_, h_), 3, np.ascontiguousarray(s.atlas).tobytes(), alignment=1)
            self.atl.build_mipmaps()
            self.atl.filter = (gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR)
            self.atl.anisotropy = 8.0
        base = dict(eye=eye, sun=s.sun, sunCol=s.sun_color, clock=float(s.t), gust=float(s.gust), envK=float(s.env), **dict(zip(("skyH", "skyZ", "skyG", "skyL", "ambS", "ambD"), s.sky)))
        self.common = (
            dict(vp=vp, lv=lvp, shadowR=float(sr), fogK=float(s.fog), ambK=float(s.ambient), lampP=lp, lampC=lc, nL=max(2, len(s.lamps[:8])), lampS=float(s.lamp_spec), aur=0.0, shell=0.0, sm=0, nz=1, sm2=3, atl=2, lv2=lvp2, shadowR2=float(sr2), unit=float(s.unit), spotC=sp[0], spotR=(sp[1], sp[2]), spotK=float(s.spot is not None), night=float(s.night), morph=s.morph, fade=0.0, **base),
            dict(vp=lvp, shell=0.0, clock=float(s.t), gust=float(s.gust)),
        )
        for a, b in self.p.values():
            put(a, **self.common[0])
            put(b, **self.common[1])
        self.sm.use(0)
        self.nz.use(1)
        self.atl.use(2)
        self.sm2.use(3)
        rows = np.asarray(s.data, "f4").reshape(-1, 19)
        if len(rows):
            if rows.nbytes > self.box.size:
                self.box.orphan(rows.nbytes)
            self.box.write(rows.tobytes())
        planes = [(vp[3] + k * vp[i]) for i in (0, 1) for k in (1, -1)] + [vp[3] + vp[2]]

        def seen(mesh, m):
            ctr = m[:3, :3] @ mesh.c + m[:3, 3]
            r = mesh.r * np.linalg.norm(m[:3, 0])
            off, off2 = ctr - sc, ctr - sc2
            if s.sun_range > 60:  # long light column: measure across the sun axis
                off, off2 = off - s.sun * (off @ s.sun), off2 - s.sun * (off2 @ s.sun)
            return all(p[:3] @ ctr + p[3] > -r * np.linalg.norm(p[:3]) for p in planes), np.linalg.norm(off) - r, ctr, np.linalg.norm(off2) - r, r

        info = [seen(i[0], i[1]) for i in s.items]
        for it in s.items:
            if it[0].skin:
                self.skin(it[0], it[2])
        c.enable_only(gl.DEPTH_TEST)
        for fb, tx_, R, col_ in [(self.sf, self.sm, sr, 1)] + ([(self.sf2, self.sm2, sr2, 3)] if sr2 else []):
            fb.use()
            fb.clear(depth=1.0)
            for it, inf in zip(s.items, info):
                mesh, m, bones, tint, shells, blow, shadow, glass, fade = it
                if not shadow or glass or fade > 0.5 or inf[col_] > R * 1.5 or (col_ == 3 and inf[4] < R * 0.004):
                    continue
                for kind in mesh.ranges:
                    key = ("skin" if mesh.skin else "mesh", kind)
                    pr = self.program(key)[1]
                    put(pr, model=m, vp=lvp if col_ == 1 else lvp2)
                    self.vao(mesh, key, 1).render()
            if len(rows) and col_ == 1:
                put(self.p["box"][1], vp=lvp)
                self.boxv[1].render(instances=len(rows))
            tx_.compare_func = "<="
        self.ms.use()
        self.ms.clear(0, 0, 0, FAR, depth=1.0)
        order = sorted(range(len(info)), key=lambda i: np.linalg.norm(info[i][2] - eye))
        for i in order:
            mesh, m, bones, tint, shells, blow, shadow, glass, fade = s.items[i]
            if glass or fade > 0 or not info[i][0]:
                continue
            for kind in mesh.ranges:
                key = ("fur" if shells else "skin" if mesh.skin else "mesh", kind)
                p = self.program(key)[0]
                put(p, model=m, tint=tint, blow=blow)
                va = self.vao(mesh, key, 0)
                if shells:
                    # Strand layers follow on-screen coat depth. Outermost first: hidden layers fail the depth test early.
                    px = 0.03 * f * H / 2 / max(0.3, np.linalg.norm(info[i][2] - eye) - 0.3)
                    n = int(np.clip(round(px * 0.40), 5, shells))
                    c.enable(gl.CULL_FACE)
                    for k in range(n, 0, -1):
                        put(p, shell=k / n)
                        va.render()
                put(p, shell=0.0)
                va.render()
                if shells:
                    c.disable(gl.CULL_FACE)
        if len(rows):
            put(self.p["box"][0], tint=(1, 1, 1))
            self.boxv[0].render(instances=len(rows))
        put(self.skyp, rays=rays, storm=s.storm, **base)
        c.depth_func = "<="
        self.skyv.render(vertices=3)
        c.depth_func = "<"
        soft = [i for i in order[::-1] if s.items[i][8] > 0 and not s.items[i][7] and info[i][0]]
        if soft:  # dissolving objects: depth first, then one clean blended layer
            def each(**kw):
                for i in soft:
                    mesh, m, bones, tint, *_, fade = s.items[i]
                    for kind in mesh.ranges:
                        key = ("skin" if mesh.skin else "mesh", kind)
                        put(self.program(key)[0], model=m, tint=tint, fade=kw.get("fade", fade))
                        self.vao(mesh, key, 0).render()
                        put(self.program(key)[0], fade=0.0)
            self.ms.color_mask = False, False, False, False
            self.ms.use()
            each()
            self.ms.color_mask = True, True, True, True
            self.ms.use()
            c.depth_func = "<="
            c.enable(gl.BLEND)
            c.blend_func = gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE
            each()
            c.disable(gl.BLEND)
            self.ms.color_mask = False, False, False, True
            self.ms.use()
            soft = [i for i in soft if s.items[i][8] < 0.5]
            each(fade=0.0)
            self.ms.color_mask = True, True, True, True
            self.ms.use()
            c.depth_func = "<"
        if any(i[7] for i in s.items):
            c.enable(gl.BLEND)
            c.blend_func = gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE
            self.ms.depth_mask = False
            for i in order[::-1]:
                mesh, m, bones, tint, *_, glass, fade = s.items[i]
                if glass and info[i][0]:
                    for kind in mesh.ranges:
                        key = ("mesh", kind)
                        put(self.program(key)[0], model=m, tint=tint, fade=fade)
                        self.vao(mesh, key, 0).render()
                        put(self.program(key)[0], fade=0.0)
            self.ms.depth_mask = True
            c.disable(gl.BLEND)
        c.copy_framebuffer(self.rawf, self.ms)
        c.disable(gl.DEPTH_TEST)

        def go(k, fb, binds, **u):
            p, va = self.q[k]
            fb.use()
            names = {}
            for j, (n, t) in enumerate(binds.items()):
                t.use(j)
                names[n] = j
            put(p, **names, **base, rays=rays, px=(1 / W, 1 / H), **u)
            va.render(vertices=3)

        cb, ct, cov = s.clouds
        krays = np.diag([W / (H * f), 1 / f, 1])
        fb = self.aof
        p, va = self.q["AO"]
        fb.use(); self.raw.use(0)
        put(p, raw=0, rays=krays, px=(1 / W, 1 / H), unit=float(s.unit), **base)
        va.render(vertices=3)
        go("CLOUD", self.clf, dict(raw=self.raw, nz=self.nz), cbase=float(cb), ctop=float(ct), cover=float(cov), cwind=s.cloud_wind, far=FAR, cq=int(s.cloud_steps))
        if s.shafts:
            go("SHAFT", self.shff, dict(raw=self.raw, smap=self.sm), lv=lvp, shaft=float(s.shafts), unit=float(s.unit))
        go("COMB", self.combf, dict(raw=self.raw, ao=self.ao, cl=self.cl, sh=self.shf), shaft=float(s.shafts))
        comb = self.comb
        if s.shutter and s.prev is not None:
            pe, pt, pf = s.prev[:3]
            pv = view(pe, pt)
            pr_ = s.prev[4] if len(s.prev) > 4 else 0
            if pr_:
                pv = T(0, 0, 0, 0, 0, pr_) @ pv
            g_ = 1 / tan(pf * pi / 360)
            go("MOTION", self.mbf, dict(raw=self.comb), pvp=np.array([[g_ * H / W, 0, 0, 0], [0, g_, 0, 0], [0, 0, -1, 0], [0, 0, -1, 0]]) @ pv, shut=float(s.shutter))
            comb = self.mb
        go("BRIGHT", self.b0f, dict(raw=comb))
        go("BLUR", self.b1f, dict(raw=self.b0), dir=(4 / W, 0))
        go("BLUR", self.b0f, dict(raw=self.b1), dir=(0, 4 / H))
        go("LENS", self.lnf, dict(raw=comb), focus=float(focus), apert=float(s.aperture))
        go("FINAL", self.out, dict(raw=comb, bl=self.b0, ln=self.ln), focus=float(focus), apert=float(s.aperture), expo=float(s.exp), toneLo=s.tone[0], toneHi=s.tone[1], toneK=(s.tone[2], s.tone[3]))
        if target is not None:
            self.out.read_into(target, components=3, alignment=1)
            return
        return self.out.read(components=3, alignment=1)


def split(mesh, size=2.5):
    """Partition a large static mesh into cells so close shots skip everything off screen."""
    ctr = mesh.rows[mesh.tris][:, :, :3].mean(1)
    key = np.floor(ctr / size).astype(int)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.ravel()
    out = []
    for k in range(inv.max() + 1):
        t = mesh.tris[inv == k]
        u, j = np.unique(t, return_inverse=True)
        out.append(Mesh(mesh.rows[u], j.reshape(-1, 3)))
    return out
