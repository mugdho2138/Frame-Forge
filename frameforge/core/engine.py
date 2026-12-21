"""Small instanced voxel film renderer. World is Y-up. Front is +Z."""

import os, sys
from pathlib import Path as _Path
_SHADER_DIR = _Path(__file__).with_name("shaders")
import numpy as np, moderngl as gl
from math import sin, cos, tan, pi
from functools import lru_cache
from PIL import Image

V = lambda *a: np.array(a, dtype=float)
I = np.eye(4)


def unit(v):
    return v / max(1e-8, np.linalg.norm(v))


def T(x=0, y=0, z=0, rx=0, ry=0, rz=0):
    a, b, c, d, e, f = cos(rx), sin(rx), cos(ry), sin(ry), cos(rz), sin(rz)
    return np.array(
        [
            [e * c, e * d * b - f * a, e * d * a + f * b, x],
            [f * c, f * d * b + e * a, f * d * a - e * b, y],
            [-d, c * b, c * a, z],
            [0.0, 0.0, 0.0, 1.0],
        ]
    )


def pos(m):
    return m[:3, 3]


def view(p, q):
    z = unit(p - q)
    x = unit(np.cross(V(0, 1, 0), z))
    y = np.cross(z, x)
    m = I.copy()
    m[:3, :3] = [x, y, z]
    return m @ T(*-p)


@lru_cache(None)
def rgb(h):
    return tuple((np.array(list(bytes.fromhex(h))) / 255) ** 2.2)


def sat(x):
    return max(0, min(1, x))


def ease(x):
    x = sat(x)
    return x * x * (3 - 2 * x)


def E(t, a, b):
    return ease((t - a) / (b - a))


def keys(t, *args):
    for (a, x), (b, y) in zip(args, args[1:]):
        if t < b:
            return x + (y - x) * E(t, a, b)
    return args[-1][1]


def cube():
    vs = []
    for i in range(3):
        for s in [-1, 1]:
            n = np.roll(V(s, 0, 0), i)
            a, b = np.roll(V(0, s, 0), i), np.roll(V(0, 0, 1), i)
            for u, v in [(-1, -1), (1, -1), (1, 1), (-1, -1), (1, 1), (-1, 1)]:
                vs.append([*(0.5 * (n + u * a + v * b)), *n])
    return np.float32(vs)


class Stage:
    def __init__(self):
        self.data = []
        self.amb = 1.0
        self.lights = []

    def box(self, m, p, d, c, g=0):
        w = m @ T(*p)
        self.data.append([*w[:3, :].ravel(), *d, *rgb(c), g])
        return w

    def lamp(self, p, c, intensity):
        self.lights.append([*p, *(np.array(rgb(c)) * intensity)])

    def bar(self, a, b, w, c, h=None, g=0):
        y = unit(b - a)
        x = unit(np.cross(y, V(0, 0, 1) if abs(y[2]) < 0.96 else V(1, 0, 0)))
        m = I.copy()
        m[:3, :3] = np.array([x, y, np.cross(x, y)]).T
        m[:3, 3] = (a + b) * 0.5
        return self.box(m, (0, 0, 0), (w, np.linalg.norm(a - b) + 0.01, h or w), c, g)


class StaticSet:
    """Conservative world-space bounds for a fixed set of boxes and triangles."""

    def __init__(self, rows):
        self.rows = np.asarray(rows, dtype="f")
        transforms = self.rows[:, :12].reshape(-1, 3, 4)
        self.center = transforms[:, :, 3].copy()
        size = self.rows[:, 12:15]
        self.half = np.einsum("nij,nj->ni", abs(transforms[:, :, :3]), abs(size) * 0.5)
        tri = size[:, 0] < 0
        if tri.any():
            pts = transforms[tri, :, :3]
            lo, hi = pts.min(1), pts.max(1)
            self.center[tri] = (lo + hi) * 0.5
            self.half[tri] = (hi - lo) * 0.5

    def visible(self, matrix):
        mask = np.ones(len(self.rows), bool)
        for row in matrix[:3]:
            for plane in (matrix[3] + row, matrix[3] - row):
                dist = np.einsum("ij,j->i", self.center, plane[:3]) + plane[3]
                radius = np.einsum("ij,j->i", self.half, abs(plane[:3]))
                mask &= dist + radius >= -0.01
        return self.rows[mask]


class Renderer:
    def __init__(self, W, H):
        self.W = W
        self.H = H
        backend = os.environ.get("FRAMEFORGE_GL", "auto")
        if backend not in ("auto", "native", "egl"):
            raise ValueError("FRAMEFORGE_GL must be auto, native or egl")
        if backend == "native" or (backend == "auto" and sys.platform != "linux"):
            c = gl.create_standalone_context()
        else:
            try:
                c = gl.create_standalone_context(backend="egl")
            except Exception:
                if backend == "egl":
                    raise
                c = gl.create_standalone_context()
        self.ctx = c
        self.software = any(
            tag in c.info["GL_RENDERER"].lower()
            for tag in (
                "llvmpipe",
                "softpipe",
                "swiftshader",
                "gdi generic",
                "basic render",
                "swrast",
            )
        )
        self.light_view = np.diag([0.31, 0.31, -0.066, 1]) @ view(
            V(-4, 7, 5), V(0, 1, 0)
        )
        self.shadow_set = None
        self.static_depth = None
        print(c.info["GL_RENDERER"], flush=True)
        self.buf = c.buffer(reserve=8000000)
        self.unit = c.buffer(cube().tobytes())

        def make(f, shadow=False):
            p = c.program(
                vertex_shader=(_SHADER_DIR / "box.vert").read_text(), fragment_shader=(_SHADER_DIR / f).read_text()
            )
            return p, c.vertex_array(
                p,
                [
                    (self.unit, "3f 3f", "v", "n"),
                    (self.buf, "4f 4f 4f 3f 4f /i", "a", "b", "d", "size", "paint"),
                ],
                skip_errors=True,
            )

        self.depth, self.dv = make("depth.frag")
        self.paint, self.pv = make("paint.frag")
        self.shadow = c.depth_texture((1024, 1024))
        self.shadow.repeat_x = self.shadow.repeat_y = False
        self.sf = c.framebuffer(
            [c.renderbuffer(self.shadow.size, 1)], depth_attachment=self.shadow
        )
        self.raw = c.texture((W, H), 4, dtype="f2")
        self.raw.repeat_x = self.raw.repeat_y = False
        self.rf = c.framebuffer([self.raw], c.depth_renderbuffer((W, H)))
        wh = (W // 3, H // 3)
        self.ref = c.texture(wh, 4, dtype="f2")
        self.ref.repeat_x = self.ref.repeat_y = False
        self.mirror = c.framebuffer([self.ref], c.depth_renderbuffer(wh))
        self.out = c.simple_framebuffer((W, H))
        self.post = c.program(
            vertex_shader="""#version 330
out vec2 uv;void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2-1,0,1);}""",
            fragment_shader=(_SHADER_DIR / "post.frag").read_text(),
        )
        self.quad = c.vertex_array(self.post, [])

    def frames(self, stages, *, pipeline=None):
        """On GPUs, queue the next draw before reading the previous RGB buffer."""
        if pipeline is None:
            pipeline = not self.software
        if not pipeline:
            for stage in stages:
                yield self.frame(stage)
            return
        buffers = []
        pending = None
        try:
            for _ in range(2):
                buffers.append(self.ctx.buffer(reserve=self.W * self.H * 3))
            for i, stage in enumerate(stages):
                target = buffers[i % 2]
                self.frame(stage, target)
                if pending is not None:
                    yield pending.read()
                pending = target
            if pending is not None:
                yield pending.read()
        finally:
            for buf in buffers:
                buf.release()

    def frame(self, s, target_buffer=None):
        if hasattr(s, "direction"):
            s.direction.check(
                s.shot, s.presentation_time, s.cam, aspect=self.W / self.H, **s.rules
            )
        if getattr(s, "cinematic", False):
            if not hasattr(self, "cinema"):
                from frameforge.core.cinematic import Cinematic

                self.cinema = Cinematic(self.ctx, self.W, self.H, None if not self.software or self.W < 720 else float(os.environ.get("FRAMEFORGE_QUALITY", 0.75)))
            return self.cinema.frame(s, target_buffer)
        c = self.ctx
        W, H = self.W, self.H
        eye, target, fov = s.cam[:3]
        focus = np.linalg.norm(eye - target) if len(s.cam) < 4 else s.cam[3]
        f = 1 / tan(fov * pi / 360)
        proj = np.array(
            [[f * H / W, 0, 0, 0], [0, f, 0, 0], [0, 0, -1.002, -0.1001], [0, 0, -1, 0]]
        )
        vp = proj @ view(eye, target)
        lvp = self.light_view
        dat = np.float32(s.data)
        fixed = getattr(s, "fixed", None)
        if fixed is None:
            self.buf.write(dat)
        c.enable_only(gl.DEPTH_TEST | gl.CULL_FACE)
        plane = getattr(s, "plane", -1.83)
        reflected = vp @ T(0, 2 * plane, 0) @ np.diag([1, -1, 1, 1])
        for p, vao, fb, m in [
            (self.depth, self.dv, self.sf, lvp),
            (self.paint, self.pv, self.mirror, reflected),
            (self.paint, self.pv, self.rf, vp),
        ]:
            if fb == self.mirror and not getattr(s, "ocean", False):
                continue
            c.front_face = "cw" if fb == self.mirror else "ccw"
            fb.use()
            fb.clear(0.018, 0.028, 0.07, 30)
            p["vp"].write(np.float32(m.T).tobytes())
            if p == self.paint:
                self.shadow.use(0)
                p["mirrorPass"].value = int(fb == self.mirror)
                p["plane"].value = plane
                p["haze"].value = getattr(s, "haze", (0, 0, 0, 0))
                p["tint"].value = getattr(s, "tint", (1, 1, 1))
                p["viewport"].value = (W, H)
                p["waterImage"].value = 1
                (self.ref if fb != self.mirror else self.raw).use(1)
                p["boat"].value = getattr(s, "boat", (500.0, 500.0, 0.0, 0.0))
                foam = np.zeros((12, 3), "f")
                foam[:, :2] = -1000
                for j, x in enumerate(getattr(s, "coast", [])[:12]):
                    foam[j] = x
                p["coast"].write(foam.tobytes())
                p["lv"].write(np.float32(lvp.T).tobytes())
                p["eye"].value = tuple(eye)
                p["film"].value = getattr(s, "film", 0.0)
                p["ambient"].value = s.amb
                p["clock"].value = getattr(s, "t", 0)
                p["dawn"].value = getattr(s, "day", 0)
                spots = np.full((5, 3), -90, dtype="f")
                for j, spot in enumerate(getattr(s, "spots", [])[:5]):
                    spots[j] = spot
                p["spots"].write(spots.tobytes())
                lights = np.zeros((4, 6), "f")
                if s.lights:
                    lights[: len(s.lights)] = s.lights
                for key, col in [("lp", lights[:, :3]), ("lc", lights[:, 3:])]:
                    p[key].write(col.tobytes())
            if fixed is not None:
                if fb == self.sf and isinstance(fixed, StaticSet):
                    # Fixed world geometry and the sun matrix are invariant.
                    # Copy depth only, then depth-test this frame's moving geometry.
                    if self.static_depth is None:
                        self.static_depth = c.framebuffer(
                            [c.renderbuffer(self.shadow.size, 1)],
                            depth_attachment=c.depth_texture(self.shadow.size),
                        )
                    if self.shadow_set is not fixed:
                        visible = fixed.visible(m)
                        self.static_depth.use()
                        self.static_depth.clear()
                        if len(visible):
                            self.buf.write(visible)
                            vao.render(instances=len(visible))
                        self.shadow_set = fixed
                    c.copy_framebuffer(self.sf, self.static_depth)
                    self.sf.use()
                    if len(dat):
                        self.buf.write(dat)
                        vao.render(instances=len(dat))
                    continue
                else:
                    visible = fixed.visible(m)
                instances = np.concatenate((dat.reshape(-1, 19), visible))
                self.buf.write(instances)
                vao.render(instances=len(instances))
            else:
                vao.render(instances=len(dat))
        self.out.use()
        c.disable(gl.DEPTH_TEST | gl.CULL_FACE)
        self.raw.use(0)
        self.post["focus"].value = focus
        self.post["exposure"].value = getattr(s, "exp", 1.0)
        self.post["film"].value = getattr(s, "film", 0.0)
        self.post["spark"].value = getattr(s, "spark", (0, 0, 0, 0))
        self.post["beam"].value = getattr(s, "beam", 100.0)
        self.post["eye"].value = tuple(eye)
        self.post["rays"].write(
            np.float32(
                (
                    np.linalg.inv(view(eye, target)[:3, :3])
                    @ np.diag([W / (H * f), 1 / f, -1])
                ).T
            ).tobytes()
        )
        self.quad.render(vertices=3)
        if target_buffer is not None:
            self.out.read_into(target_buffer, components=3, alignment=1)
            return
        return self.out.read(components=3)
