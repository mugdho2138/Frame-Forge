"""The whole film in minutes: the same timeline, cameras, people, lips and captions as the final render, drawn without its light.

    cd films/<film>/code
    python -m stickman.cinema.preview film1 out.mp4 [--from 0] [--to 121] [--fps 15] [--height 360] [--workers N] [--sound DIR/sound.wav]
    python -m stickman.cinema.preview film1 view [--port 8765]      # play, pause and drag through the film in a browser

Only the picture is cheaper: no shadow maps, no haze in space, no reflections, one drawing a frame, thinner grass, ground of
larger pieces. Nothing here moves anything: every place comes from the film's own functions. Finished parts play while the
rest is still drawn (out.parts/). A film module gives F1 [(name, from, to, function)], PLACE, END, whole(pictures, T), KEEP, PIC, SEEN.
"""
import argparse, importlib, json, os, subprocess, sys, time
from pathlib import Path
import numpy as np, moderngl as gl
from stickman.cinema import world as wo

VS = """#version 330
in vec3 p,n;in vec3 col;in float mat,tr;in vec4 i0;in vec4 i1;in vec2 i2;
uniform mat4 VP;uniform vec3 off,eye,SH[4];uniform vec4 LP[4];uniform vec3 LD[4],LC[4];uniform vec4 LQ[4];uniform int NL;uniform float amb;out vec3 C;out float D,Y;
void main(){float c=cos(i0.w),s=sin(i0.w);mat3 R=mat3(c,0,-s,0,1,0,s,0,c);vec3 q=R*(p*i1.w);q.xz+=i2*q.y*(.6+.4*q.y/max(i1.w,.01));vec3 P=q+i0.xyz+off,m=normalize(R*n);
gl_Position=VP*vec4(P,1);vec3 v=eye-P;D=length(v);Y=P.y;if(mat>.5&&dot(m,v)<0.)m=-m;vec3 a=col*i1.rgb;
if(mat<.5){a=mix(vec3(.115,.085,.055),vec3(.085,.095,.040),smoothstep(.35,.65,a.r))*mix(1.,.45,a.g);}
else if(mat>6.5&&mat<7.5){C=a*tr;return;}else if(mat>9.5)a=vec3(.09);else if(mat>2.5&&mat<5.5)a*=.75;
vec3 l=max(vec3(0),SH[0]+SH[1]*m.y+SH[2]*m.z+SH[3]*m.x)*amb;
for(int i=0;i<NL;i++){vec3 L;float k=1.;if(LP[i].w<.5)L=LP[i].xyz;else{vec3 d=LP[i].xyz-P;float r=length(d);L=d/r;k=smoothstep(LQ[i].x,LQ[i].y,dot(-L,LD[i]))/(r*r+.05);}l+=LC[i]*k*(max(dot(m,L),0.)*.75+.12);}
C=a*l;}"""
DONE = """uniform float ex,sat,con;uniform vec3 sh,li;vec3 done(vec3 c){c*=ex*.62;c=clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.);c=pow(c,vec3(1/2.2));float l=dot(c,vec3(.299,.587,.114));c=l+(c-l)*sat+sh*(1.-l)*(1.-l)+li*l*l;return (c-.42)*con+.42;}"""
FS = "#version 330\nin vec3 C;in float D,Y;out vec4 O;uniform vec3 fogc;uniform float dens,top,flr;" + DONE + "void main(){float f=1.-exp(-dens*.8*D*exp(-max(Y-flr,0.)/top));O=vec4(done(mix(C,fogc,f)),1);}"
CF = "#version 330\nin vec2 u;in vec3 P;out vec4 O;uniform sampler2D pic;uniform vec3 eye,mul,fogc;uniform float cut,dens;" + DONE + "void main(){vec4 c=texture(pic,u);if(c.a<cut)discard;vec3 k=pow(c.rgb/max(c.a,1e-3),vec3(2.2))*mul;k=mix(k,fogc,1.-exp(-dens*.8*length(eye-P)));O=vec4(done(k)*c.a,c.a);}"
SKY = "#version 330\nin vec2 u;out vec4 O;uniform mat4 IV;uniform sampler2D tV;uniform float skyg,skyt;uniform vec3 eye;" + DONE + "void main(){vec4 h=IV*vec4(u*2.-1.,1,1);vec3 d=normalize(h.xyz/h.w-eye);float a=atan(d.x,-d.z)/6.28318+.5+skyt;O=vec4(done(textureLod(tV,vec2(a,.5-asin(clamp(d.y,-1.,1.))/3.14159),0).rgb*skyg),1);}"


def lighter(v, i, r):
    """Fewer grass blades, each a little larger; big ground meshes of larger pieces. Returns new arrays."""
    if len(r) > 300:
        k = 6; r = r[::k].copy(); r[:, 7] *= 1.35
    if len(r) == 1 and len(i) > 150000:
        c = np.where(v[:, 11] < .5, .16, .035)[:, None]  # ground may be coarse, things keep their shape
        key = np.floor(v[:, :3] / c).astype(np.int64); key = (key[:, 0] * 73856093) ^ (key[:, 1] * 19349663) ^ (key[:, 2] * 83492791) ^ (v[:, 11].astype(np.int64) * 7919)
        _, first, back = np.unique(key, return_index=True, return_inverse=True)
        t = back.reshape(-1)[np.asarray(i).reshape(-1, 3)]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
        v, i = v[first], np.unique(t, axis=0).ravel()
    return v, i, r


class Quick:
    """Takes the place of world.Film."""
    set, bind, cards, forget = wo.Film.set, wo.Film.bind, wo.Film.cards, wo.Film.forget

    def __init__(s, W, H, ctx=None):
        if ctx is None:
            from stickman.render import context
            ctx = context()
        c = s.c = ctx; s.W, s.H = W, H; s.kept = wo.Kept(); s.n = 0
        s.P = c.program(vertex_shader=VS, fragment_shader=FS); s.Cd = c.program(vertex_shader=wo.CV, fragment_shader=CF); s.Sk = c.program(vertex_shader=wo.QV, fragment_shader=SKY)
        q = c.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4").tobytes()); z = c.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], "f4").tobytes())
        s.sk = c.vertex_array(s.Sk, [(q, "2f", "q")]); s.cq = c.vertex_array(s.Cd, [(z, "2f", "q")]); s.o = c.texture((W, H), 3); s.f = c.framebuffer([s.o], c.depth_renderbuffer((W, H)))

    def load(s, m):
        k = id(m[0]), id(m[2])
        if k not in s.kept:
            v, i, r = lighter(*m[:3]); a = s.c.buffer(np.asarray(v, "f4").tobytes()); b = s.c.buffer(np.asarray(i, "u4").tobytes()); q = s.c.buffer(np.asarray(r).tobytes())
            s.kept[k] = m, s.c.vertex_array(s.P, [(a, "3f 3f 8x 3f 1f 4x 1f", "p", "n", "col", "mat", "tr"), (q, "4f 4f 2f/i", "i0", "i1", "i2")], b), len(r), a, b, q
        if len(m[2]) == 1: s.kept.rest(s.n, k)
        return (*s.kept[k][1:3], m[3] if len(m) > 3 else (0, 0, 0))

    def shot(s, L, time=0.0):
        s.n += 1; s.kept.rest(s.n); c = s.c; M = [s.load(m) for m in L.meshes]; eye = np.array(L.eye, float); V = wo.look(eye, L.at); VP = wo.persp(L.fov, s.W / s.H) @ V
        k = id(L.sky)
        if k not in s.kept:
            e = L.sky.astype("f4"); t = c.texture(e.shape[1::-1], 3, e.tobytes(), dtype="f4"); t.repeat_y = False
            s.kept[k] = L.sky, t, wo.sh(np.roll(e, -int(round(L.sky_turn * e.shape[1])), 1))
        _, tv, S = s.kept[k]; lp, ld, lc, lq = [np.zeros(x, "f4") for x in ((4, 4), (4, 3), (4, 3), (4, 4))]
        for i, l in enumerate(L.lamps):
            if l.kind == "sun": lp[i, :3] = np.array(l.pos, float) / np.linalg.norm(l.pos)
            else:
                a = np.array(l.aim, float) - l.pos; co = np.cos(np.radians(l.cone)); lp[i] = (*l.pos, 1); ld[i] = a / np.linalg.norm(a); lq[i, :2] = co, co + (1 - co) * l.soft + 1e-4
            lc[i] = l.color
        g = L.grade; look = dict(ex=float(L.exposure), sat=float(g.get("sat", 1.05)), con=float(g.get("contrast", 1.0)), sh=tuple(g.get("shadow", (0, 0, 0))), li=tuple(g.get("light", (0, 0, 0))), eye=tuple(eye), fogc=tuple(np.array(L.fog_color) * L.fog_sky), dens=float(L.fog), top=float(L.fog_top), flr=float(L.fog_floor))
        s.f.use(); s.f.clear(); c.disable(gl.DEPTH_TEST | gl.BLEND | gl.CULL_FACE); tv.use(0); s.set(s.Sk, IV=np.linalg.inv(VP).T, tV=0, skyg=float(L.sky_gain), skyt=float(L.sky_turn), **look); s.sk.render(); c.enable(gl.DEPTH_TEST)
        s.set(s.P, VP=VP.T, SH=(S[:4] * L.sky_gain), LP=lp, LD=ld, LC=lc, LQ=lq, NL=len(L.lamps), amb=float(L.ambient), **look)
        for va, n, o in M: s.P["off"].value = tuple(o); va.render(instances=n)
        c.enable(gl.BLEND); c.blend_func = gl.ONE, gl.ONE_MINUS_SRC_ALPHA; s.f.depth_mask = False; s.set(s.Cd, **look); s.cards(L, VP, eye, (V[0, 0], 0, V[0, 2]), .004); s.f.depth_mask = True; c.disable(gl.BLEND)
        return np.frombuffer(s.f.read(components=3, alignment=1), "u1").reshape(s.H, s.W, 3)[::-1]


class Player:
    """Any moment of a film, in any order."""
    def __init__(s, module, h):
        sys.path.insert(0, os.getcwd()); F = s.F = importlib.import_module(module); F.H = h; F.W = round(h * getattr(F, "ASPECT", 16 / 9) / 2) * 2; F.OPN.Q = .4; s.f = Quick(F.W, F.H); s.place = None; s.t = dict(people=0.0, draw=0.0, finish=0.0)

    def frame(s, T):
        F, q = s.F, []
        for n, a, b, fn in F.F1:
            if a <= T < b:
                if F.PLACE[n] != s.place and not q:
                    s.f.kept.clear(); F.KEEP.clear(); F.PIC.clear(); s.place = F.PLACE[n]
                if len(F.PIC) > 60: [F.PIC.pop(k) for k in list(F.PIC)[:30] if isinstance(F.PIC[k], np.ndarray)]
                x = time.perf_counter(); F.SEEN.clear(); p = fn(T); y = time.perf_counter(); q.append((n, a, b, s.f.shot(p, T).copy())); s.t["people"] += y - x; s.t["draw"] += time.perf_counter() - y
        x = time.perf_counter(); im = F.whole(q, T); s.t["finish"] += time.perf_counter() - x; return im


def part(a, k):
    """Every worker takes the next free stretch of the film."""
    import cv2; cv2.setNumThreads(1); P = Player(a.film, a.height); d = Path(a.out).with_suffix(".parts"); J = json.loads((d / "cut.json").read_text()); n = 0; t0 = time.time()
    for j, (x, y) in enumerate(J):
        try: os.close(os.open(d / f"{j}.claim", os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        e = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{P.F.W}x{P.F.H}", "-r", str(a.fps), "-i", "-", "-threads", "1", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "22", "-pix_fmt", "yuv420p", str(d / f"_{j:03d}.mp4")], stdin=subprocess.PIPE)
        for i in range(x, y): e.stdin.write(np.ascontiguousarray(P.frame(i / a.fps)).tobytes()); n += 1
        e.stdin.close(); e.wait(); os.replace(d / f"_{j:03d}.mp4", d / f"{j:03d}.mp4"); done = len(list(d.glob("[0-9]*.mp4"))); print(f"part {done}/{len(J)} {time.time() - t0:.0f}s", flush=True)
    print(f"worker {k}: {n} frames, " + ", ".join(f"{q} {v / max(n, 1):.3f}" for q, v in P.t.items()) + " s a frame", flush=True)


def make(a):
    sys.path.insert(0, os.getcwd()); t0 = time.time(); F = importlib.import_module(a.film)
    from stickman.cinema.director import gate
    if not gate(F): raise SystemExit("the plan has faults: nothing was drawn (FRAMEFORGE_ANYWAY=1 draws it all the same)")
    end = min(a.to or F.END, F.END); i0, i1 = round(a.start * a.fps), round(end * a.fps); out = Path(a.out); d = out.with_suffix(".parts")
    if d.exists(): [x.unlink() for x in d.iterdir()]
    d.mkdir(parents=True, exist_ok=True); edge = sorted({i0, i1, *(round(s[1] * a.fps) for s in F.F1 if i0 < round(s[1] * a.fps) < i1)}); J = []
    for x, y in zip(edge, edge[1:]):
        m = max(1, round((y - x) / (8 * a.fps))); J += [((x + (y - x) * q // m), (x + (y - x) * (q + 1) // m)) for q in range(m)]
    (d / "cut.json").write_text(json.dumps(J)); W = [subprocess.Popen([sys.executable, "-m", "stickman.cinema.preview", a.film, str(out.resolve()), "--part", str(k), "--fps", str(a.fps), "--height", str(a.height)]) for k in range(a.workers)]
    if any([p.wait() for p in W]): raise SystemExit("a worker failed")
    (d / "l.txt").write_text("".join(f"file '{j:03d}.mp4'\n" for j in range(len(J)))); snd = ["-ss", str(i0 / a.fps), "-i", a.sound] if a.sound else []
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(d / "l.txt"), *snd, "-c:v", "copy", *(["-c:a", "aac", "-t", str((i1 - i0) / a.fps)] if snd else []), "-movflags", "+faststart", str(out)], check=True)
    n = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(out)], capture_output=True, text=True).stdout.strip().strip(","))
    s = time.time() - t0; print(f"{'PREVIEW' if n == i1 - i0 else 'NOT VALID'} {out} {n} of {i1 - i0} frames, {(i1 - i0) / a.fps:.0f} s of film in {s:.0f} s ({s / max((i1 - i0) / a.fps, 1e-6) * 60:.0f} s a minute)"); return n == i1 - i0


PAGE = """<!doctype html><meta charset=utf-8><title>FrameForge</title><body style="background:#111;color:#ddd;font:14px sans-serif;margin:12px"><img id=i style="width:100%;max-height:80vh;object-fit:contain"><br><button id=b>Play</button> <input id=r type=range min=0 max=END step=.0333 value=0 style="width:80%"> <span id=s></span><audio id=a src=/sound></audio><script>
let on=0,t=0,busy=0,last=0,a=document.getElementById('a'),snd=1;a.onerror=()=>snd=0;const I=document.getElementById('i'),R=document.getElementById('r'),S=document.getElementById('s'),B=document.getElementById('b');
function get(){if(busy)return;busy=1;let q=performance.now();I.onload=I.onerror=()=>{busy=0;S.textContent=t.toFixed(2)+' s, '+Math.round(performance.now()-q)+' ms';if(Math.abs(shown-t)>.01)get()};let shown=t;I.src='/f?t='+t.toFixed(3)}
B.onclick=()=>{on=!on;B.textContent=on?'Pause':'Play';last=performance.now();if(snd){a.currentTime=t;on?a.play().catch(()=>snd=0):a.pause()}};R.oninput=()=>{t=+R.value;if(snd)a.currentTime=t;get()};
setInterval(()=>{let n=performance.now();if(on){t=snd?a.currentTime:Math.min(END,t+(n-last)/1000);R.value=t;get()}last=n},30);get()</script>"""


def view(a):
    from http.server import BaseHTTPRequestHandler, HTTPServer
    import cv2; P = Player(a.film, a.height)
    class Q(BaseHTTPRequestHandler):
        def log_message(s, *x): pass
        def do_GET(s):
            if s.path.startswith("/f?t="): k, b = "image/jpeg", cv2.imencode(".jpg", P.frame(min(max(0.0, float(s.path[5:])), P.F.END - .001))[..., ::-1], [1, 85])[1].tobytes()
            elif s.path == "/sound" and a.sound: k, b = "audio/wav", Path(a.sound).read_bytes()
            elif s.path == "/": k, b = "text/html", PAGE.replace("END", str(P.F.END)).encode()
            else: s.send_error(404); return
            s.send_response(200); s.send_header("Content-Type", k); s.send_header("Content-Length", str(len(b))); s.end_headers(); s.wfile.write(b)
    print(f"http://127.0.0.1:{a.port}  (Ctrl+C ends it)", flush=True); HTTPServer(("127.0.0.1", a.port), Q).serve_forever()


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("film"); p.add_argument("out"); p.add_argument("--from", dest="start", type=float, default=0.0); p.add_argument("--to", type=float); p.add_argument("--fps", type=int, default=15); p.add_argument("--height", type=int, default=360)
    p.add_argument("--workers", type=int, default=max(1, min(6, (os.cpu_count() or 2) // 2 if (os.cpu_count() or 2) > 4 else (os.cpu_count() or 2)))); p.add_argument("--sound"); p.add_argument("--port", type=int, default=8765); p.add_argument("--part", type=int); a = p.parse_args()
    if a.part is not None: part(a, a.part)
    elif a.out == "view": view(a)
    else: sys.exit(not make(a))
