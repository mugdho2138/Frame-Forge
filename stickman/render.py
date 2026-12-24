"""Fast renderer for ink characters in a lit 3D world.

Speed comes from work done once per set, not once per frame: sky light is baked into the vertices, the sun
shadow of everything that stands still is one cached map, reflections come from one probe and materials are
textures. A frame is one forward pass and one finishing pass, at full output resolution.
"""
import hashlib, os
from dataclasses import dataclass, field, replace
from math import tan, radians, pi
from pathlib import Path
import numpy as np, moderngl as gl
from stickman import surface, visible
from stickman.geom import Solid, norm, STRIDE

SH = Path(__file__).with_name("shaders")
FAR, NEAR = 900.0, 0.06
TILE = 40  # pixels
CACHE = Path(os.environ.get("FRAMEFORGE_CACHE", Path.home() / ".cache" / "frameforge"))


def save(f, write):
    """Write a cache file so that another worker never reads half of it."""
    try:
        f.parent.mkdir(parents=True, exist_ok=True)
        t = f.with_name(f"{os.getpid()}-{f.name}")
        write(t); os.replace(t, f)
    except OSError:
        pass
V = lambda *x: np.array(x, float)


@dataclass(frozen=True)
class Mood:
    """One time of day. Colours are linear light unless they start with card_, sky_ or grade_."""

    sun: tuple = (-0.27, 0.62, 0.74)
    sun_color: tuple = (4.3, 3.65, 2.75)
    sky_color: tuple = (0.86, 1.02, 1.45)
    bounce: tuple = (0.78, 0.62, 0.50)
    fog: tuple = (0.62, 0.75, 0.90)
    fog_density: float = 0.0016
    exposure: float = 0.92
    sky_horizon: tuple = (0.70, 0.84, 0.95)
    sky_zenith: tuple = (0.13, 0.39, 0.82)
    sky_glow: tuple = (0.35, 0.28, 0.16)
    cloud: float = 0.55
    cloud_lit: tuple = (1.0, 0.99, 0.96)
    cloud_shade: tuple = (0.66, 0.74, 0.88)
    card_sun: tuple = (1.03, 1.00, 0.95)
    card_shade: tuple = (0.87, 0.86, 0.94)
    glow: float = 0.0  # lamps, lit windows and signs
    grade_lo: tuple = (0.95, 0.96, 1.06)
    grade_hi: tuple = (1.03, 1.005, 0.965)
    contrast: float = 0.28
    saturation: float = 1.10
    bloom: float = 0.30


NOON = Mood()
GOLDEN = replace(NOON, sun=(-0.36, 0.36, 0.86), sun_color=(4.6, 2.75, 1.25), sky_color=(0.62, 0.62, 0.98), bounce=(0.56, 0.36, 0.26), fog=(0.98, 0.70, 0.45),
                 fog_density=0.0042, sky_horizon=(1.0, 0.76, 0.48), sky_zenith=(0.27, 0.42, 0.74), sky_glow=(0.8, 0.42, 0.10), cloud_lit=(1.0, 0.86, 0.66), cloud_shade=(0.70, 0.58, 0.68),
                 card_sun=(1.05, 0.96, 0.84), card_shade=(0.76, 0.72, 0.82), glow=0.35, bloom=0.42)
NIGHT = replace(NOON, sun=(0.45, 0.70, 0.40), sun_color=(0.24, 0.36, 0.72), sky_color=(0.085, 0.13, 0.34), bounce=(0.05, 0.055, 0.12), fog=(0.045, 0.07, 0.17), fog_density=0.006,
                exposure=1.25, sky_horizon=(0.16, 0.22, 0.42), sky_zenith=(0.025, 0.045, 0.15), sky_glow=(0.10, 0.14, 0.24), cloud=0.42, cloud_lit=(0.30, 0.36, 0.54), cloud_shade=(0.09, 0.12, 0.25),
                card_sun=(0.60, 0.66, 0.92), card_shade=(0.42, 0.46, 0.72), glow=1.0, bloom=0.9, grade_lo=(0.92, 0.95, 1.12), saturation=1.08)


@dataclass
class Card:
    """A flat drawing standing in the world. at is the point under its feet, size is (width, height) in metres."""

    pic: np.ndarray  # premultiplied rgba, top row first
    at: tuple
    size: tuple
    foot: float = 0.0  # empty height under the feet, in metres
    yaw: float = None  # None turns it to the camera
    shadow: bool = True
    tilt: float = 0.0
    contact: float = 0.42  # radius of the soft shade under it
    name: str = None  # finds the same drawing in the frame before, for motion blur


@dataclass
class Frame:
    cam: tuple  # eye, target, vertical lens in degrees
    items: list = field(default_factory=list)  # (Solid, matrix) or (Solid, matrix, tint)
    cards: list = field(default_factory=list)
    puffs: list = field(default_factory=list)  # (position, radius, rgb display, alpha)
    shades: list = field(default_factory=list)  # (position, half width, half length, yaw, strength)
    lamps: list = field(default_factory=list)  # (position, linear rgb, reach); four at most
    overlay: tuple = None  # (rgba premultiplied, centre y from top 0..1, width share)
    prev: tuple = None  # the previous frame's cam, for camera blur
    past: object = None  # the whole previous Frame, for the blur of what moves
    shutter: float = 0.0
    lens: float = 0.0  # background blur; 0.3 is gentle, 1 is a portrait lens
    focus: float = None
    roll: float = 0.0
    fade: float = 0.0
    ink: float = 0.0
    wave: tuple = None  # four rows (front, softness, size before, size after): how far each channel of growing things is
    leaf: tuple = (1, 1, 1)  # colour of the season on the leaves of channel 1
    dissolve: tuple = None  # (Frame, 0..1): picture that fades in over this one


@dataclass
class Set:
    """Everything that never moves, with the light it stands in."""

    solid: Solid
    mood: Mood = NOON
    atlas: np.ndarray = None
    centre: tuple = (0, 0, 0)
    radius: float = 70.0
    probe: tuple = (0, 2.2, 0)
    baked: bool = False


# The part of clip.vert that lets trees and flowers grow, shared with the shadow passes.
GROW = (SH / "clip.vert").read_text().split("in vec4 g;")[1].split("uniform vec3 leaf;")[0]
GROW = "in vec4 g;" + GROW


def look(eye, at, roll=0.0):
    f = norm(np.subtract(at, eye))
    r = norm(np.cross(f, (0, 1, 0)))
    u = np.cross(r, f)
    if roll:
        r, u = r * np.cos(roll) + u * np.sin(roll), u * np.cos(roll) - r * np.sin(roll)
    m = np.eye(4)
    m[0, :3], m[1, :3], m[2, :3] = r, u, -f
    m[:3, 3] = -m[:3, :3] @ np.asarray(eye, float)
    return m


def seen(cam, at, radius=1.6, aspect=9 / 16):
    """Is anything within radius of this point in the picture? Skip drawing people who are not."""
    d = look(cam[0], cam[1])
    p = d[:3, :3] @ np.asarray(at, float) + d[:3, 3]
    t = tan(radians(cam[2]) / 2)
    z = -p[2]
    return z > -radius and abs(p[0]) < z * t * aspect + radius * 1.3 and abs(p[1]) < z * t + radius * 1.3


def lens(fov, aspect):
    f = 1 / tan(radians(fov) / 2)
    return np.array([[f / aspect, 0, 0, 0], [0, f, 0, 0], [0, 0, -(FAR + NEAR) / (FAR - NEAR), -2 * FAR * NEAR / (FAR - NEAR)], [0, 0, -1, 0]])


def ortho(sun, centre, r, depth):
    up = V(0, 1, 0) if abs(sun[1]) < 0.98 else V(1, 0, 0)
    f = -norm(sun)
    x = norm(np.cross(f, up)); y = np.cross(x, f)
    m = np.eye(4)
    m[0, :3], m[1, :3], m[2, :3] = x / r, y / r, f / depth
    m[:3, 3] = -m[:3, :3] @ np.asarray(centre, float)
    return m


def context():
    """A drawing context without a window: the graphics card if there is a driver for one, else the processor."""
    try:
        return gl.create_standalone_context(require=330)
    except Exception:
        try:
            return gl.create_standalone_context(require=330, backend="egl")
        except Exception as e:
            raise SystemExit(f"OpenGL 3.3 is not available ({e}). On Windows install the graphics driver from Intel, AMD or NVIDIA; on Linux install Mesa.")


class ClipRenderer:
    def __init__(self, W=1080, H=1920, ctx=None, samples=None, scale=None, bake_rays=72):
        """samples: hardware edge smoothing, 4 on a graphics card. scale: inner picture size; 1.2 is a little finer.

        Multisampling costs a processor three times the frame, so there an edge filter smooths the lines instead.
        """
        if ctx is None:
            ctx = context()
        self.c, self.W, self.H, self.rays = ctx, W, H, bake_rays
        c = ctx
        self.vs, self.fs = (SH / "clip.vert").read_text(), (SH / "clip.frag").read_text()
        self.cv, self.cf = (SH / "card.vert").read_text(), (SH / "card.frag").read_text()
        self.progs = {}
        self.depth = c.program(vertex_shader="#version 330\nin vec3 v;" + GROW + "uniform mat4 vp,model;invariant gl_Position;void main(){vec4 p=model*vec4(grown(v),1.);gl_Position=vp*p;}", fragment_shader="#version 330\nvoid main(){}")
        self.cut = c.program(vertex_shader="#version 330\nin vec3 v;in vec2 uv;out vec2 U;" + GROW + "uniform mat4 vp,model;invariant gl_Position;void main(){U=uv;vec4 p=model*vec4(grown(v),1.);gl_Position=vp*p;}",
                             fragment_shader="#version 330\nin vec2 U;uniform sampler2DArray arr;void main(){if(texture(arr,vec3(U,14.)).a<.42)discard;}")
        full = "#version 330\nout vec2 uv;void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2-1,DEPTH,1);}"
        ps = (SH / "post.frag").read_text().replace("#version 330\n", "")
        self.post = [c.program(vertex_shader=full.replace("DEPTH", "0"), fragment_shader=f"#version 330\n#define PASS {i}\n{ps}") for i in range(2)]
        tile = "#version 330\nin vec2 at;out vec2 uv;void main(){uv=at;gl_Position=vec4(at*2-1,0,1);}"
        self.last = tile.replace("out vec2 uv;", "out vec2 uv;out vec3 ray;uniform mat3 rays;").replace("gl_Position", "ray=rays*vec3(uv*2-1,1);gl_Position"), ps, {}
        self.skyp = c.program(vertex_shader=full.replace("DEPTH", ".999999"), fragment_shader="""#version 330
in vec2 uv;out vec4 o;uniform mat3 rays;uniform sampler2D sky;
void main(){vec3 d=normalize(rays*vec3(uv*2.-1.,1.));vec2 q=vec2(atan(d.x,-d.z)*.1591549+.5,.5-asin(d.y)*.3183099);o=vec4(textureLod(sky,q,0.).rgb,1.);}""")
        self.puffp = c.program(vertex_shader="#version 330\nin vec3 v;in vec2 q;in vec4 c;uniform mat4 vp;out vec2 Q;out vec4 C;void main(){Q=q;C=c;gl_Position=vp*vec4(v,1.);}",
                               fragment_shader="#version 330\nin vec2 Q;in vec4 C;out vec4 o;void main(){float r=dot(Q,Q);if(r>1.)discard;float a=C.a*(1.-r)*(1.-r*.4);o=vec4(C.rgb*a,a);}")
        self.quad2 = c.program(vertex_shader="#version 330\nin vec2 v;in vec2 q;out vec2 Q;void main(){Q=q;gl_Position=vec4(v,0,1);}",
                               fragment_shader="#version 330\nin vec2 Q;out vec4 o;uniform sampler2D pic;uniform float k;void main(){o=texture(pic,Q)*k;}")
        # How far each moving thing went on the screen since the frame before, and its distance.
        vel = "#version 330\nin vec3 v;in vec2 uv;out vec4 A,B;out vec3 P;out vec2 U;uniform mat4 vp,pvp,model,pmodel;void main(){U=uv;vec4 p=model*vec4(v,1.);P=p.xyz;A=vp*p;B=pvp*(pmodel*vec4(WAS,1.));gl_Position=A;}"
        see = "#version 330\nin vec4 A,B;in vec3 P;in vec2 U;out vec4 o;uniform vec3 eye;uniform sampler2D pic;void main(){CUT o=vec4((A.xy/A.w-B.xy/max(B.w,.01))*.5,length(P-eye),1.);}"
        self.velp = c.program(vertex_shader=vel.replace("WAS", "v"), fragment_shader=see.replace("CUT", ""))
        self.velc = c.program(vertex_shader=vel.replace("in vec2 uv", "in vec2 uv;in vec3 w").replace("WAS", "w"), fragment_shader=see.replace("CUT", "if(texture(pic,U).a<.5)discard;"))
        self.tilep = c.program(vertex_shader=full.replace("DEPTH", "0"), fragment_shader="""#version 330
in vec2 uv;out vec4 o;uniform sampler2D vel;uniform vec2 r;
void main(){vec2 b=vec2(0);float m=0.,any=0.;for(int i=0;i<64;i++){vec4 t=texture(vel,uv+(vec2(i&7,i>>3)/3.5-1.)*r);float l=dot(t.xy,t.xy)*t.a;any=max(any,t.a);if(l>m){m=l;b=t.xy;}}o=vec4(b,any,1.);}""")
        self.tileva = c.vertex_array(self.tilep, [])
        self.empty = [c.vertex_array(p, []) for p in self.post] + [c.vertex_array(self.skyp, [])]  # two small passes, then the sky
        L = surface.layers()
        self.arr = c.texture_array((L.shape[2], L.shape[1], len(L)), 4, L.tobytes())
        self.arr.build_mipmaps(); self.arr.filter = (gl.LINEAR_MIPMAP_NEAREST if self.soft else gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR); self.arr.anisotropy = 1.0 if self.soft else 8.0
        self.sizes = 4096, 2048
        self.maps = []
        for n in self.sizes:
            t = c.depth_texture((n, n)); t.repeat_x = t.repeat_y = False
            self.maps.append((t, c.framebuffer([], t)))
        # The last pass is drawn in tiles, each with the effects it needs.
        self.grid = -(-W // TILE), -(-H // TILE)
        x, y = (np.minimum(np.arange(n + 1) * TILE / m, 1) for n, m in zip(self.grid, (W, H)))
        q = np.array([[[x[i + a], y[j + b]] for a, b in ((0, 0), (1, 0), (1, 1), (0, 0), (1, 1), (0, 1))] for j in range(self.grid[1]) for i in range(self.grid[0])], "f4")
        self.corners = q
        self.tiles = c.buffer(reserve=q.nbytes, dynamic=True)
        self.white = c.texture((1, 1), 4, b"\xff" * 4)
        samples = (0 if self.soft else 4) if samples is None else samples
        k = 1.0 if scale is None else scale
        self.w, self.h = w, h = round(W * k / 2) * 2, round(H * k / 2) * 2
        tex = lambda w, h: (lambda t: (setattr(t, "repeat_x", False), setattr(t, "repeat_y", False), (t, c.framebuffer([t])))[2])(c.texture((w, h), 4))
        self.flat, self.flatf = tex(w, h)
        self.zed = None  # depth that can be read back; on a graphics card reading costs more than it saves
        if samples:
            self.ms = c.framebuffer([c.renderbuffer((w, h), 4, samples=samples)], c.depth_renderbuffer((w, h), samples=samples))
        else:
            z = c.depth_texture((w, h)) if self.soft else c.depth_renderbuffer((w, h))
            self.zed = z if self.soft else None
            self.ms = self.flatf = c.framebuffer([self.flat], z)
        self.aa = 0.0 if samples else 1.0
        q = W // 4, H // 4
        self.small, self.b0, self.b1, self.b2, self.b3 = tex(*q), tex(*q), tex(*q), tex(W // 8, H // 8), tex(W // 8, H // 8)
        self.out, self.outf = tex(W, H)
        f = lambda w, h, d: (lambda t: (setattr(t, "filter", (gl.NEAREST, gl.NEAREST)), setattr(t, "repeat_x", False), setattr(t, "repeat_y", False), (t, c.framebuffer([t], c.depth_renderbuffer((w, h)) if d else None)))[3])(c.texture((w, h), 4, dtype="f2"))
        self.vel, self.velf = f(W // 2, H // 2, True)
        self.tile, self.tilef = f(max(1, W // 16), max(1, H // 16), False)
        self.gpu, self.pics, self.set, self.stats = {}, {}, None, {}
        self.wave = np.zeros((4, 4))

    @staticmethod
    def software(c):
        return any(x in c.info["GL_RENDERER"].lower() for x in ("llvmpipe", "softpipe", "swiftshader"))

    @property
    def soft(self):
        return self.software(self.c)

    @staticmethod
    def put(p, **kw):
        for k, x in kw.items():
            if k in p:
                if isinstance(x, (int, float)):
                    p[k].value = x
                else:
                    a = np.asarray(x, "f4")
                    p[k].write((a.T if a.ndim == 2 and a.shape[0] == a.shape[1] and k not in ("lampP", "wave") else a).tobytes())

    def finish(self, **on):
        """The last pass, built with only the effects this frame uses."""
        k = tuple((x, y) for x, y in on.items() if y)
        if k not in self.last[2]:
            p = self.c.program(vertex_shader=self.last[0], fragment_shader="#version 330\n#define PASS 2\n" + "".join(f"#define {x} {int(y)}\n" for x, y in k) + self.last[1])
            self.last[2][k] = p, self.c.vertex_array(p, [(self.tiles, "2f", "at")])
        return self.last[2][k]

    def prog(self, kind, lamps, live=True, near=True):
        if isinstance(kind, str) or kind in (1, 2, 3, 7):
            near = True
        k = kind, bool(lamps), live, near
        if k not in self.progs:
            d = f"#version 330\n{'#define GLOSS' if kind in (3, 5, 9) else ''}\n{'#define NEAR' if near else ''}\n{'#define LIVE' if live else ''}\n#define KIND {0 if kind in (4, 5) else kind}\n#define LAMPS {4 if lamps else 0}\n"
            v, f = (self.cv, self.cf) if isinstance(kind, str) else (self.vs, self.fs)
            if kind == "shadow":
                d = "#version 330\n#define SHADOW\n#define LAMPS 0\n"
            elif kind == "solid":
                d = f"#version 330\n#define SOLID\n#define LAMPS {4 if lamps else 0}\n"
            elif kind == "card":
                d = f"#version 330\n#define LAMPS {4 if lamps else 0}\n"
            self.progs[k] = self.c.program(vertex_shader=v, fragment_shader=f.replace("#version 330\n", d))
        return self.progs[k]

    def mesh(self, s):
        if id(s) not in self.gpu:
            large = len(s.f) > visible.LARGE
            cells = s.cells(visible.CELL) if large else s.cells()
            vb, ib = self.c.buffer(s.v.tobytes()), self.c.buffer(s.f.tobytes())
            self.gpu[id(s)] = dict(solid=s, cells=cells, vb=vb, ib=ib, gb=self.c.buffer(np.asarray(s.grow, "f4").tobytes()) if getattr(s, "grow", None) is not None else None, va={}, lo=np.array([x[3] for x in cells], float), hi=np.array([x[4] for x in cells], float))
            g = self.gpu[id(s)]
            if g["gb"]:
                g["lo"][:, 1] = np.minimum(g["lo"][:, 1], 0)  # what is still small stands on the ground
            g["c"], g["e"] = (g["lo"] + g["hi"]) / 2, (g["hi"] - g["lo"]) / 2
            g["r"] = np.linalg.norm(g["e"], axis=1)
            if large:
                k = np.array([x[:3] for x in cells], np.int64)
                g.update(kind=k[:, 0], first=k[:, 1], count=k[:, 2], order=np.array([visible.FIRST.get(x, 5) for x in range(10)])[k[:, 0]], shown=None)
        return self.gpu[id(s)]

    def va(self, g, p):
        if p not in g["va"]:
            g["va"][p] = self.c.vertex_array(p, [(g["vb"], "3f 3f 2f 3f 1f 3f", "v", "n", "uv", "c", "sky", "m")] + ([(g["gb"], "4f", "g")] if g.get("gb") else []), g["ib"], skip_errors=True)
        return g["va"][p]

    def flow(self, g, f):
        """Put these index rows where the next draws read them."""
        n = f.nbytes
        if g.get("room", 0) < n:
            for k in [k for k in g["va"] if isinstance(k, tuple)]:
                g["va"].pop(k).release()
            if g.get("sb"):
                g["sb"].release()
            g["room"] = int(n * 1.3) + 4096
            g["sb"] = self.c.buffer(reserve=g["room"], dynamic=True)
        g["sb"].orphan(); g["sb"].write(f)

    def flowing(self, g, p):
        k = "flow", p
        if k not in g["va"]:
            g["va"][k] = self.c.vertex_array(p, [(g["vb"], "3f 3f 2f 3f 1f 3f", "v", "n", "uv", "c", "sky", "m")] + ([(g["gb"], "4f", "g")] if g.get("gb") else []), g["sb"], skip_errors=True)
        return g["va"][k]

    def runs(self, g, rows, key):
        """Load the cells rows, sorted by key, as one list. Returns (key, first index, indices) of every key."""
        o = np.argsort(key, kind="stable")
        rows, key = rows[o], key[o]
        count = g["count"][rows]
        self.flow(g, visible.gather(g["solid"].f, g["first"][rows], count))
        cut = np.flatnonzero(np.r_[True, key[1:] != key[:-1], True])
        at = np.r_[0, np.cumsum(count)] * 3
        return [(int(key[a]), int(at[a]), int(at[b] - at[a])) for a, b in zip(cut, cut[1:]) if at[b] > at[a]]

    # ---- once per set -------------------------------------------------------------------------------------------
    def bake(self, solid, ground=True):
        """Share of the sky each vertex sees, from many depth pictures of the set. Cached on disk."""
        key = hashlib.sha256(solid.v[:, :8].tobytes() + solid.f.tobytes() + bytes([self.rays, ground])).hexdigest()[:20]
        f = CACHE / f"sky-{key}.npy"
        if f.exists():
            a = np.load(f)
        else:
            n, N = self.rays, 2048
            t = self.c.depth_texture((N, N)); fb = self.c.framebuffer([], t)
            tmp = Solid(solid.v.copy(), solid.f.copy())
            g = self.mesh(tmp)
            i = np.arange(n) + 0.5
            y = i / n
            a_ = i * pi * (3 - 5 ** 0.5)
            D = np.stack([np.sqrt(1 - y * y) * np.cos(a_), y, np.sqrt(1 - y * y) * np.sin(a_)], 1)
            P = solid.v[:, :3] + solid.v[:, 3:6] * 0.06
            H = np.c_[P, np.ones(len(P))]
            leaf = solid.v[:, 12] == 14
            acc = np.zeros(len(P))
            for d in D:
                L = ortho(d, solid.c, solid.r * 1.02, solid.r * 1.05)
                self.cast(fb, L, [(g, np.eye(4), None)])
                z = np.frombuffer(t.read(alignment=1), "f4").reshape(N, N)
                q = H @ L[:3].T * 0.5 + 0.5
                u = np.clip((q[:, :2] * N).astype(int), 0, N - 1)
                see = q[:, 2] < z[u[:, 1], u[:, 0]] + 0.05 / solid.r
                w = np.where(leaf, 0.5, np.maximum(solid.v[:, 3:6] @ d, 0))
                acc += see * w
            a = np.clip(acc * 2 / n, 0, 1).astype("f4")
            fb.release(); t.release()
            self.drop(tmp)
            save(f, lambda t: np.save(t, a))
        solid.v[:, 11] = a
        return solid

    def drop(self, s):
        g = self.gpu.pop(id(s), None)
        if g:
            for v in g["va"].values():
                v.release()
            for k in ("vb", "ib", "gb", "sb"):
                if g.get(k):
                    g[k].release()

    def cast(self, fb, L, items, cards=()):
        c = self.c
        fb.use(); fb.clear(depth=1.0)
        c.enable_only(gl.DEPTH_TEST)
        dark = self.wave.copy()
        dark[3] = (-9, 1, 0, 1)  # channel 3 is for lines of light; they cast no shadow
        for g, m, _ in items:
            k = np.linalg.norm(m[:3, :3], axis=0).max()
            q = (g["c"] @ m[:3, :3].T + m[:3, 3]) @ L[:3, :3].T + L[:3, 3]
            ok = np.all(np.abs(q) <= 1 + g["r"][:, None] * k * np.linalg.norm(L[:3, :3], axis=1), 1)
            if "first" in g:
                rows = np.flatnonzero(ok & (g["kind"] != 3))
                for leaf, a, n in self.runs(g, rows, g["kind"][rows] == 1) if len(rows) else ():
                    p = self.cut if leaf else self.depth
                    if leaf:
                        self.arr.use(0)
                    self.put(p, vp=L, model=m, wave=dark)
                    self.flowing(g, p).render(vertices=n, first=a)
                continue
            for (kind, a, n, _, _), y in zip(g["cells"], ok):
                if y and kind != 3:
                    p = self.cut if kind == 1 else self.depth
                    if kind == 1:
                        self.arr.use(0)
                    self.put(p, vp=L, model=m, wave=dark)
                    self.va(g, p).render(vertices=n * 3, first=a * 3)
        if cards:
            p = self.prog("shadow", 0)
            for card in cards:
                if card.shadow:
                    s = self.set.mood.sun
                    self.quad(p, card, norm((s[2], 0, -s[0])), V(0, 1, 0), vp=L)

    def use_set(self, s):
        if self.set is s:
            self.resky(s.mood)
            return
        c, m = self.c, s.mood
        if not s.baked:
            self.bake(s.solid); s.baked = True
        self.set = s
        self.sun = norm(m.sun)
        self.lvS = ortho(self.sun, s.centre, s.radius, s.radius * 2.2)
        self.skies = {}
        sk = self.resky(m)
        a = s.atlas if s.atlas is not None else np.full((2, 2, 4), 255, "u1")
        self.atl = c.texture((a.shape[1], a.shape[0]), 4, np.ascontiguousarray(a).tobytes())
        self.atl.build_mipmaps(); self.atl.filter = (gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR); self.atl.anisotropy = 1.0 if self.soft else 8.0
        self.world = self.mesh(s.solid)
        self.cast(self.maps[0][1], self.lvS, [(self.world, np.eye(4), None)])
        # Reflections: sky first, then six looks from the probe point.
        lin = lambda x: ((x / 255.0) ** 2.2 * 1.15).astype("f4")
        e = lin(sk[::4, ::4])
        self.env = self.envmap(e)
        n = 256
        fb = c.framebuffer([c.renderbuffer((n, n), 4)], c.depth_renderbuffer((n, n)))
        H, W = e.shape[:2]
        y, x = np.mgrid[:H, :W]
        el, az = (0.5 - (y + 0.5) / H) * pi, (x + 0.5) / W * 2 * pi - pi
        d = np.stack([np.cos(el) * np.sin(az), np.sin(el), -np.cos(el) * np.cos(az)], -1)
        out = e.copy()
        for f in (V(1, 0, 0), V(-1, 0, 0), V(0, 0, 1), V(0, 0, -1), V(0, 1, 1e-4), V(0, -1, 1e-4)):
            vw = look(s.probe, np.asarray(s.probe) + f)
            fb.use(); fb.clear(0, 0, 0, 0, depth=1.0)
            self.forward(Frame((V(*s.probe), V(*s.probe) + f, 90)), lens(90, 1) @ vw, V(*s.probe), sky=False)
            im = np.frombuffer(fb.read(components=4), "u1").reshape(n, n, 4)
            q = d @ vw[:3, :3].T
            ok = (-q[..., 2] >= np.abs(q[..., 0])) & (-q[..., 2] >= np.abs(q[..., 1]))
            u = np.clip(((q[ok][:, :2] / -q[ok][:, 2:] * 0.5 + 0.5) * n).astype(int), 0, n - 1)
            px = im[u[:, 1], u[:, 0]]
            hit = px[:, 3] > 0
            tgt = out[ok]; tgt[hit] = lin(px[hit][:, :3]); out[ok] = tgt
        fb.release()
        self.env.release()
        self.env = self.envmap(out)

    def envmap(self, e):
        t = self.c.texture((e.shape[1], e.shape[0]), 3, e.astype("f2").tobytes(), dtype="f2", alignment=1)
        t.repeat_y = False; t.build_mipmaps(); t.filter = (gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR)
        return t

    # ---- every frame --------------------------------------------------------------------------------------------
    def pic(self, a):
        """Drawings are uploaded once and reused while the same array is on screen."""
        k = id(a)
        if k not in self.pics:
            if len(self.pics) > 48:
                for old in list(self.pics)[:24]:
                    self.pics.pop(old)[0].release()
            h, w = a.shape[:2]
            # Only the painted part goes to the renderer: most of a character picture is empty air.
            y = np.flatnonzero(a[:, :, 3].max(1)); x = np.flatnonzero(a[:, :, 3].max(0))
            x0, x1, y0, y1 = (max(0, x[0] - 4), min(w, x[-1] + 5), max(0, y[0] - 4), min(h, y[-1] + 5)) if len(y) else (0, w, 0, h)
            t = self.c.texture((int(x1 - x0), int(y1 - y0)), 4, a[y0:y1, x0:x1].tobytes())
            t.repeat_x = t.repeat_y = False
            t.build_mipmaps(); t.filter = (gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR); t.anisotropy = 4.0
            self.pics[k] = t, a, (x0 / w, x1 / w, y0 / h, y1 / h)
        return self.pics[k][0]

    def quad(self, p, card, right, up, vp, **kw):
        w, h = card.size
        o = np.asarray(card.at, float) - up * card.foot
        if card.tilt:
            right, up = right * np.cos(card.tilt) + up * np.sin(card.tilt), up * np.cos(card.tilt) - right * np.sin(card.tilt)
        self.pic(card.pic).use(0)
        l, r, t, d = self.pics[id(card.pic)][2]
        q = [(o + right * w * (x - 0.5) + up * h * (1 - y), (u, v)) for x, y, u, v in ((l, d, 0, 1), (r, d, 1, 1), (l, t, 0, 0), (r, t, 1, 0))]
        b = self.c.buffer(np.array([[*a, *t] for a, t in q], "f4").tobytes())
        self.put(p, vp=vp, **kw)
        va = self.c.vertex_array(p, [(b, "3f 2f", "v", "uv")], skip_errors=True)
        va.render(gl.TRIANGLE_STRIP)
        va.release(); b.release()

    def resky(self, m):
        """The sky picture of a mood. A film may change the sky colours of its mood while it runs (evening into night)."""
        key = (m.sky_horizon, m.sky_zenith, m.sky_glow, m.cloud, m.cloud_lit, m.cloud_shade)
        if key not in self.skies:
            sk = (surface.sky(self.sun, *key) * 255).astype("u1")
            t = self.c.texture((sk.shape[1], sk.shape[0]), 3, sk.tobytes(), alignment=1); t.repeat_y = False
            self.skies[key] = t, sk
        self.sky, sk = self.skies[key]
        return sk

    def shared(self, eye, F):
        m = self.set.mood
        lp, lc = np.zeros((4, 4)), np.zeros((4, 3))
        for i, (p, col, reach) in enumerate(F.lamps[:4]):
            lp[i], lc[i] = [*p, 1 / reach ** 2], col
        return dict(eye=eye, sun=self.sun, sunCol=m.sun_color, skyCol=m.sky_color, gndCol=m.bounce, expo=m.exposure, fogK=m.fog_density,
                    lvS=self.lvS, lvL=self.lvL if F.items or F.cards else np.eye(4), lit=m.glow, arr=1, still=2, live=3, env=4, atlas=5, lampP=lp, lampC=lc, wave=self.wave, leaf=F.leaf)

    def ground(self, g, ok, far, live, c, e, vp, F, base, hide):
        """Draw a large set, without what stands behind something. Returns the glass that is hidden, by its first triangle."""
        ctx, one = self.c, np.eye(4)
        band = np.searchsorted(visible.BANDS, far)
        key = (band * 16 + g["order"]) * 2 + live
        kinds = {v: k for k, v in visible.FIRST.items()}
        ready = set()

        def paint(rows):
            if not len(rows):
                return
            rows = rows[np.argsort(far[rows], kind="stable")]
            for k, a, n in self.runs(g, rows, key[rows]):
                kind = kinds[k // 2 % 16]
                p = self.prog(5 if kind == 4 else kind, F.lamps, bool(k & 1), k // 32 < (5 if kind in (8, 9) else 2))
                if p not in ready:
                    self.put(p, vp=vp, fogCol=np.asarray(self.set.mood.fog), model=one, turn=one[:3, :3], tint=(1, 1, 1), **base)
                    ready.add(p)
                (ctx.enable if kind not in (1, 2, 4) else ctx.disable)(gl.CULL_FACE)
                self.flowing(g, p).render(vertices=n, first=a)
            ctx.disable(gl.CULL_FACE)

        solid = ok & (g["kind"] != 3)
        z = self.zed
        if not hide or z is None:
            paint(np.flatnonzero(solid))
            return ()
        all_ = np.flatnonzero(ok)
        if g["shown"] is None:  # nothing known yet: begin with the nearest quarter
            g["shown"] = far <= (np.quantile(far[all_], 0.25) if len(all_) else 0)
        early = solid & g["shown"]
        paint(np.flatnonzero(early))
        deep = visible.Depth(np.frombuffer(z.read(alignment=1), "f4").reshape(z.height, z.width))
        lo, hi = visible.boxes(vp, c[all_], e[all_] * (1.25 if g["gb"] else 1.0) + 0.01)
        see = np.zeros(len(ok), bool)
        see[all_] = deep.shows(lo, hi)
        g["shown"] = see
        paint(np.flatnonzero(solid & see & ~early))
        return set(g["first"][ok & ~see & (g["kind"] == 3)].tolist())

    def forward(self, F, vp, eye, sky=True):
        c, m = self.c, self.set.mood
        base = self.shared(eye, F)
        self.arr.use(1); self.maps[0][0].use(2); self.maps[1][0].use(3); self.env.use(4); self.atl.use(5)
        for t, _ in self.maps:
            t.compare_func = "<="
        planes = np.array([vp[3] + k * vp[i] for i in (0, 1) for k in (1, -1)] + [vp[3] + vp[2]])
        planes /= np.linalg.norm(planes[:, :3], axis=1)[:, None]
        todo, big = [], None
        world = np.eye(4)
        for it in [(self.set.solid, world), *F.items]:
            g, M = self.mesh(it[0]), it[1]
            q = g["c"] @ M[:3, :3].T + M[:3, 3]
            e = g["e"] @ np.abs(M[:3, :3]).T
            ok = np.all(q @ planes[:, :3].T + planes[:, 3] > -e @ np.abs(planes[:, :3]).T, 1)
            far = np.linalg.norm(np.maximum(np.abs(eye - q) - e, 0), axis=1)
            turn = np.linalg.inv(M[:3, :3]).T
            # Only cells inside the live shadow window need to look at it.
            live = np.zeros(len(q), bool)
            if F.items or F.cards:
                u, r = q @ self.lvL[:3, :3].T + self.lvL[:3, 3], e @ np.abs(self.lvL[:3, :3]).T
                live = np.all(np.abs(u) <= 1.002 + r, 1)
            if "first" in g and it[0] is self.set.solid:
                big = g, ok, far, live, q, e
                ok = ok & (g["kind"] == 3)
            todo += [(cell[0], far[i], g, M, turn, it[2] if len(it) > 2 else (1, 1, 1), cell[1], cell[2], bool(live[i])) for i in np.flatnonzero(ok) for cell in (g["cells"][i],)]
        c.enable_only(gl.DEPTH_TEST)
        ready = set()

        def run(rows):
            last = None
            for kind, _, g, M, turn, tint, a, n, live in rows:
                p = self.prog(5 if kind == 4 else kind, F.lamps, live)
                if p not in ready:
                    self.put(p, vp=vp, fogCol=np.asarray(m.fog), **base)
                    ready.add(p)
                # Closed walls and boxes never show their back; skip those triangles early.
                (c.enable if kind in (0, 5, 6, 7, 8, 9) and M is world else c.disable)(gl.CULL_FACE)
                if (p, id(M)) != last:
                    self.put(p, model=M, turn=turn, tint=tint)
                    last = p, id(M)
                self.va(g, p).render(vertices=n * 3, first=a * 3)
            c.disable(gl.CULL_FACE)

        cards = sorted(((np.linalg.norm(np.asarray(x.at) - eye), i, x) for i, x in enumerate(F.cards)), key=lambda x: x[0])
        fg = np.clip(np.asarray(m.fog) * m.exposure, 0, 1) ** (1 / 2.2)
        inks = dict(fogCol=fg, **{k: base[k] for k in ("eye", "lvS", "fogK", "still", "lampP", "lampC")}, inSun=m.card_sun, inShade=m.card_shade, pic=0)

        def turned(x):
            r = norm((self.right if x.yaw is None else V(np.cos(x.yaw), 0, -np.sin(x.yaw))) * (1, 0, 1))
            k = V(self.sun @ r, self.sun[1])
            return r, k / max(1e-6, np.linalg.norm(k))
        if cards:  # The solid inside of every drawing first: the set behind it is then never shaded.
            p = self.prog("solid", F.lamps)
            self.put(p, **inks)
            for _, _, x in cards:
                r, k = turned(x)
                self.quad(p, x, r, V(0, 1, 0), vp, key=k)
        # Near to far: hidden pixels are rejected before they are shaded.
        run(sorted((x for x in todo if x[0] != 3), key=lambda x: x[1] + (4 if x[0] == 1 else 0)))
        if big:
            hidden = self.ground(*big, vp, F, base, sky)
            todo = [x for x in todo if x[0] != 3 or x[2] is not big[0] or x[6] not in hidden]
        if sky:
            self.sky.use(0)
            self.skyp["sky"].value = 0
            self.put(self.skyp, rays=self.R)
            c.depth_func = "<="
            self.empty[2].render(gl.TRIANGLES, vertices=3)
            c.depth_func = "<"
        c.enable(gl.BLEND)
        # Colour blends; the distance kept in alpha does not.
        c.blend_func = gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE
        self.ms.depth_mask = False
        self.ms.use()
        soft = [(np.add(p, (0, 0.012, 0)), a, b, y, k) for p, a, b, y, k in F.shades]
        soft += [((x.at[0], x.at[1] + 0.012, x.at[2]), x.contact, x.contact * 0.45, None, 0.62) for x in F.cards if x.contact]
        if soft:
            v = []
            for p, a, b, y, k in soft:
                r = self.right if y is None else V(np.cos(y), 0, -np.sin(y))
                u = np.cross(V(0, 1, 0), r)
                v += [[*(np.asarray(p) + r * a * i + u * b * j), i, j, 0, 0, 0, k] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, -1), (1, 1), (-1, 1))]
            self.points(v, vp)
        run(sorted((x for x in todo if x[0] == 3), key=lambda x: -x[1]))
        flat = [(d, 0, x) for d, _, x in cards] + [(np.linalg.norm(np.asarray(x[0]) - eye), 1, x) for x in F.puffs]
        flat.sort(key=lambda x: -x[0])
        p = self.prog("card", F.lamps)
        batch = []
        self.put(p, **inks)
        for _, k, x in flat:
            if k:
                q, rad, col, al = x
                batch += [[*(np.asarray(q) + (self.right * i + self.up * j) * rad), i, j, *col, al] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, -1), (1, 1), (-1, 1))]
                continue
            if batch:
                self.points(batch, vp); batch = []
            r, k = turned(x)
            self.quad(p, x, r, V(0, 1, 0), vp, key=k)
        if batch:
            self.points(batch, vp)
        self.ms.depth_mask = True
        self.ms.use()
        c.disable(gl.BLEND)

    def points(self, rows, vp):
        b = self.c.buffer(np.asarray(rows, "f4").tobytes())
        self.put(self.puffp, vp=vp)
        va = self.c.vertex_array(self.puffp, [(b, "3f 2f 4f", "v", "q", "c")])
        va.render(gl.TRIANGLES)
        va.release(); b.release()

    def view(self, cam, roll=0.0):
        return lens(cam[2], self.W / self.H) @ look(cam[0], cam[1], roll)

    def shoot(self, F):
        c, m = self.c, self.set.mood
        if F.wave is not None and not np.allclose(F.wave, self.wave, atol=1e-3):
            grew = not np.allclose(np.asarray(F.wave)[:3], self.wave[:3], atol=1e-3)
            self.wave = np.array(F.wave, float)
            if grew:
                self.cast(self.maps[0][1], self.lvS, [(self.world, np.eye(4), None)])
        F.cards = [x for x in F.cards if seen(F.cam, np.add(x.at, (0, x.size[1] / 2, 0)), max(x.size) * 0.75, self.W / self.H)]
        eye, at, fov = np.asarray(F.cam[0], float), np.asarray(F.cam[1], float), F.cam[2]
        vw = look(eye, at, F.roll)
        self.right, self.up = vw[0, :3], vw[1, :3]
        t = tan(radians(fov) / 2)
        self.R = np.linalg.inv(vw[:3, :3]) @ np.diag([t * self.W / self.H, t, -1])
        vp = self.view(F.cam, F.roll)
        if F.items or F.cards:
            # The live shadow window follows the picture and holds only what moves.
            solid = [x for x in F.items if not getattr(x[0], "shy", False)]
            pts = [np.asarray(x.at, float) for x in F.cards] + [x[1][:3, 3] for x in solid] or [eye]
            near = [p for p in pts if np.linalg.norm(p - eye) < 45] or pts
            lo, hi = np.min(near, 0), np.max(near, 0)
            mid, r = (lo + hi) / 2, min(26.0, np.linalg.norm(hi - lo) / 2 + 5)
            tx = 2 * r / self.sizes[1]
            L = ortho(self.sun, mid, r, 60)
            L[:2, 3] = np.round(L[:2, 3] * r / tx) * tx / r
            self.lvL = L
            self.cast(self.maps[1][1], L, [(self.mesh(x[0]), x[1], None) for x in solid if np.linalg.norm(x[1][:3, 3] - mid) < r + 6 and np.linalg.norm(x[1][:3, 3] - eye) < 60], F.cards)
        self.ms.use(); self.ms.clear(0, 0, 0, 1, depth=1.0)
        self.forward(F, vp, eye)
        if self.ms is not self.flatf:
            c.copy_framebuffer(self.flatf, self.ms)

        def go(i, tex, fb, **kw):
            fb.use(); tex.use(0)
            self.put(self.post[i], pic=0, **kw)
            self.empty[i].render(gl.TRIANGLES, vertices=3)

        c.disable(gl.DEPTH_TEST)
        q = 1 / self.small[0].width, 1 / self.small[0].height
        go(0, self.flat, self.small[1], px=(1 / self.w, 1 / self.h))
        if F.lens:
            k = 0.55 + 0.9 * F.lens
            go(1, self.small[0], self.b0[1], dir=(q[0] * k, 0), bright=0.0); go(1, self.b0[0], self.b1[1], dir=(0, q[1] * k), bright=0.0)
        go(1, self.small[0], self.b3[1], dir=(q[0] * 3.2, 0), bright=1.0); go(1, self.b3[0], self.b2[1], dir=(0, q[1] * 3.2), bright=0.0)
        self.b1[0].use(6); self.b2[0].use(7)
        focus = float(F.focus or np.linalg.norm(at - eye))
        blur = F.shutter if F.prev is not None else 0.0
        most = self.moved(F, vp) if blur else 0.0
        far = self.motion(F, vp, eye) if blur and F.past is not None else 0.0
        if max(most, far) * blur <= 1.2:
            blur = 0.0
        rows = self.shares(F, eye, blur, far > 0) if blur else [(0, False, slice(None))]
        c.disable(gl.DEPTH_TEST)
        self.outf.use(); self.flat.use(0)
        if blur and far > 0:
            self.vel.use(8); self.tile.use(9)
        for n, things, part in rows:
            q = self.corners[part]
            if not len(q):
                continue
            self.tiles.orphan(); self.tiles.write(q.tobytes())
            p, va = self.finish(AA=self.aa, EXACT=(self.w, self.h) == (self.W, self.H), SHUT=n, THINGS=things, LENS=F.lens, INK=F.ink)
            self.put(p, pic=0, soft=6, glow=7, vel=8, tile=9, px=(1 / self.w, 1 / self.h), focus=focus, lens=float(F.lens), bloom=m.bloom, ink=float(F.ink), vig=0.26,
                     shut=float(blur), was=self.view(F.prev, F.roll) if blur else np.eye(4), rays=self.R, eye=eye, lo=m.grade_lo, hi=m.grade_hi, con=m.contrast, sat=m.saturation)
            va.render(gl.TRIANGLES, vertices=len(q) * 6)

    def shares(self, F, eye, blur, things):
        """How many blur steps each tile needs: [(steps, does something move by itself there, tiles), ...]."""
        i, j = self.grid
        need = np.full((j, i), 1e9)
        own = np.full((j, i), things)
        if self.zed is not None:
            z = np.frombuffer(self.zed.read(alignment=1), "f4").reshape(self.h, self.w)
            ys, xs = (np.minimum(np.arange(n) * TILE * k // K, k - 1) for n, k, K in ((j, self.h, self.H), (i, self.w, self.W)))
            near, deep = (f.reduceat(f.reduceat(z, ys, 0), xs, 1) for f in (np.minimum, np.maximum))
            away = lambda z: 2 * FAR * NEAR / (FAR + NEAR - (2 * np.minimum(z, 0.9999999) - 1) * (FAR - NEAR))
            was = self.view(F.prev, F.roll)
            need[:] = 0
            q = self.corners.reshape(j, i, 6, 2)[:, :, [0, 1, 2, 5]]
            ray = np.concatenate([q * 2 - 1, np.ones((j, i, 4, 1))], 3) @ self.R.T
            for k in (near, deep):
                p = np.concatenate([eye + ray * away(k)[:, :, None, None], np.ones((j, i, 4, 1))], 3) @ was.T
                d = (p[..., :2] / np.maximum(p[..., 3:], 0.01) * 0.5 + 0.5 - q) * (self.w, self.h)
                need = np.maximum(need, np.linalg.norm(d, axis=3).max(2) * 1.05)
            if things:
                t = np.frombuffer(self.tile.read(alignment=1), "f2").reshape(self.tile.height, self.tile.width, 4).astype("f4")
                go = np.hypot(t[..., 0] * self.w, t[..., 1] * self.h)
                y0, x0 = (np.clip(np.floor(np.arange(n) * TILE * k / K).astype(int) - 1, 0, k - 1) for n, k, K in ((j, self.tile.height, self.H), (i, self.tile.width, self.W)))
                y1, x1 = (np.clip(np.ceil((np.arange(n) + 1) * TILE * k / K).astype(int) + 1, 1, k) for n, k, K in ((j, self.tile.height, self.H), (i, self.tile.width, self.W)))
                for y in range(j):
                    for x in range(i):
                        cut = slice(y0[y], y1[y]), slice(x0[x], x1[x])
                        own[y, x] = t[..., 2][cut].any()
                        need[y, x] = max(need[y, x], go[cut].max()) if own[y, x] else need[y, x]
        need = need.ravel() * blur
        n = np.select([need <= 1.2, need < 18, need < 30], [0, 6, 10], 16)
        own = own.ravel() & (n > 0)
        return [(int(k), w, np.flatnonzero((n == k) & (own == w))) for k in (0, 6, 10, 16) for w in (False, True)]

    def motion(self, F, vp, eye):
        """Draw what moved by itself into the motion picture. Returns the longest way on the screen in pixels."""
        c, pvp = self.c, self.view(F.prev, F.roll)
        old, count = {}, {}
        for x in F.past.items:
            k = id(x[0]); old.setdefault(k, []).append(x[1])
        todo, most = [], 0.0

        def way(p, q):
            a, b = vp @ [*p, 1.0], pvp @ [*q, 1.0]
            return 0.0 if min(a[3], b[3]) < 0.1 else float(np.hypot((a[0] / a[3] - b[0] / b[3]) * self.W / 2, (a[1] / a[3] - b[1] / b[3]) * self.H / 2))
        for x in F.items:
            k = id(x[0]); n = count.get(k, 0); count[k] = n + 1
            M = x[1]
            if n < len(old.get(k, ())) and not np.allclose(M, old[k][n], atol=1e-6) and np.abs(M[:3, 3] - old[k][n][:3, 3]).max() < 3 and seen(F.cam, M[:3, 3], x[0].r + 1, self.W / self.H):
                o = x[0].c + x[0].r * 0.5
                most = max(most, way(M[:3, :3] @ o + M[:3, 3], old[k][n][:3, :3] @ o + old[k][n][:3, 3]))
                todo.append((x[0], M, old[k][n]))
        was = {x.name: x for x in F.past.cards if x.name}
        pairs = [(x, was[x.name]) for x in F.cards if x.name in was and not np.allclose(x.at, was[x.name].at, atol=1e-6) and np.abs(np.subtract(x.at, was[x.name].at)).max() < 3]
        if not todo and not pairs:
            return 0.0
        self.velf.use(); self.velf.clear(0, 0, 0, 0, depth=1.0)
        c.enable_only(gl.DEPTH_TEST)
        for s, M, N in todo:
            g = self.mesh(s)
            self.put(self.velp, vp=vp, pvp=pvp, model=M, pmodel=N, eye=eye)
            self.va(g, self.velp).render()
        d = norm(np.cross(np.subtract(F.prev[1], F.prev[0]), (0, 1, 0)))
        for x, y in pairs:
            r = norm(self.right * (1, 0, 1)) if x.yaw is None else V(np.cos(x.yaw), 0, -np.sin(x.yaw))
            q = d if y.yaw is None else V(np.cos(y.yaw), 0, -np.sin(y.yaw))
            self.pic(x.pic).use(0)
            u0, u1, v0, v1 = self.pics[id(x.pic)][2]
            rows = []
            for i, j, u, v in ((u0, v1, 0, 1), (u1, v1, 1, 1), (u0, v0, 0, 0), (u1, v0, 1, 0)):
                rows.append([*(np.asarray(x.at, float) + r * x.size[0] * (i - 0.5) + V(0, x.size[1] * (1 - j) - x.foot, 0)), u, v, *(np.asarray(y.at, float) + q * y.size[0] * (i - 0.5) + V(0, y.size[1] * (1 - j) - y.foot, 0))])
            most = max(most, way(rows[2][:3], rows[2][5:]))
            b = c.buffer(np.array(rows, "f4").tobytes())
            self.put(self.velc, vp=vp, pvp=pvp, model=np.eye(4), pmodel=np.eye(4), eye=eye, pic=0)
            va = c.vertex_array(self.velc, [(b, "3f 2f 3f", "v", "uv", "w")]); va.render(gl.TRIANGLE_STRIP); va.release(); b.release()
        c.disable(gl.DEPTH_TEST)
        self.tilef.use(); self.vel.use(8)
        k = min(48.0, max(16.0, most * F.shutter / 2 + 8))
        self.put(self.tilep, vel=8, r=(k / self.W, k / self.H))
        self.tileva.render(gl.TRIANGLES, vertices=3)
        return most

    def moved(self, F, vp):
        """How far the picture travels since the previous frame, in pixels, at the point that travels most."""
        x, y = (k.ravel() for k in np.meshgrid(np.linspace(-1, 1, 5), np.linspace(-1, 1, 7)))
        d = np.stack([x, y, np.ones(len(x))], 1) @ self.R.T
        d /= np.linalg.norm(d, axis=1)[:, None]
        w = self.view(F.prev, F.roll)
        most = 0.0
        for z in (0.8, 1.6, 3, 6, 12, 30, 900):
            q = np.c_[np.asarray(F.cam[0], float) + d * z, np.ones(len(d))] @ w.T
            ok = q[:, 3] > 0.01
            if ok.any():
                s = (q[ok, :2] / q[ok, 3:] - np.stack([x, y], 1)[ok]) * (self.w / 2, self.h / 2)
                most = max(most, np.linalg.norm(s, axis=1).max())
        return most

    def frame(self, F, world=None):
        """rgb bytes, top row first."""
        if world is not None:
            self.use_set(world)
        self.shoot(F)
        c = self.c
        if F.overlay or F.fade or F.dissolve:
            c.enable(gl.BLEND); c.blend_func = gl.ONE, gl.ONE_MINUS_SRC_ALPHA
            if F.overlay:
                a, y, w = F.overlay
                h = w * self.W / self.H * a.shape[0] / a.shape[1]
                t = self.pic(a)
                l, r, u, d = self.pics[id(a)][2]
                self.screen(t, w * (2 * l - 1), 1 - 2 * y + h * (1 - 2 * d), w * (2 * r - 1), 1 - 2 * y + h * (1 - 2 * u), 1.0)
            if F.fade:
                c.enable(gl.BLEND)
                self.black = getattr(self, "black", None) or c.texture((1, 1), 4, b"\0\0\0\xff")
                self.screen(self.black, -1, -1, 1, 1, F.fade)
            c.disable(gl.BLEND)
        a = np.frombuffer(self.outf.read(components=3, alignment=1), "u1").reshape(self.H, self.W, 3)[::-1]
        if F.dissolve:
            other, k = F.dissolve
            b = np.frombuffer(self.frame(other), "u1").reshape(a.shape)
            a = (a * (1 - k) + b * k + 0.5).astype("u1")
        return a.tobytes()

    def screen(self, tex, x0, y0, x1, y1, k):
        tex.use(0)
        self.quad2["k"].value = float(k)
        b = self.c.buffer(np.array([[x0, y0, 0, 1], [x1, y0, 1, 1], [x0, y1, 0, 0], [x1, y1, 1, 0]], "f4").tobytes())
        va = self.c.vertex_array(self.quad2, [(b, "2f 2f", "v", "q")])
        va.render(gl.TRIANGLE_STRIP); va.release(); b.release()
