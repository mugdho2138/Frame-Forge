"""The same 120 hard frames at final settings, old against new, from launch to a checked MP4.
python bench120.py run DIR [workers] [cards] | stages     (FRAMEFORGE_COMPOSE=old draws the people the old way)
run prints one line of JSON; stages prints the time of every pass, measured by the graphics card itself."""
import sys, os, time, json, subprocess
from pathlib import Path
W, H, FPS = 1920, 1080, 30
SHOTS = [("night", 9.0), ("son", 31.5), ("table", 48.3), ("quarrel", 70.2)]  # boat at night with water and three lamps; walk in the grass; rising with the jug; the quarrel
N = 30


def film():
    import film1 as F
    F.W, F.H = W, H; F.OPN.Q = 1.1
    return F, F.film_(), {s[0]: s[3] for s in F.F1}


def part(d, todo):
    t0 = time.time(); F, f, S = film(); name = f.c.info["GL_RENDERER"]
    if "llvmpipe" in name and not os.environ.get("ANY"): raise SystemExit("no graphics card: " + name)
    R = dict(card=os.environ.get("FF_GPU"), renderer=name, load=round(time.time() - t0, 2), first=0, author=[], draw=[], write=0)
    for q in todo:
        n, a, b = q.split(":"); a, b = int(a), int(b); f.kept.clear(); F.KEEP.clear(); F.PIC.clear()
        e = F.enc(f"{d}/{n}.{a:02d}.mp4", W, H, FPS, "10")
        for i in range(a, b):
            T = dict(SHOTS)[n] + i / FPS; F.SEEN.clear(); t = time.perf_counter(); p = S[n](T); u = time.perf_counter(); im = f.shot(p, T); v = time.perf_counter()
            if i == a: R["first"] += v - t
            else: R["author"].append(u - t); R["draw"].append(v - u)
            e.stdin.write(im.tobytes()); R["write"] += time.perf_counter() - v
        e.stdin.close(); e.wait()
        import numpy as np; f.forget([v for v in F.PIC.values() if isinstance(v, np.ndarray)])
    Path(f"{d}/w{os.getpid()}.json").write_text(json.dumps(R))


def run(d, workers=4, cards=2):
    import numpy as np
    d = Path(d); d.mkdir(parents=True)  # never an old folder: no finished pieces can slip in
    t0 = time.time(); cut = sorted({N * k // max(1, workers // 4) for k in range(max(1, workers // 4))} | {N})
    jobs = [f"{n}:{a}:{b}" for n, _ in SHOTS for a, b in zip(cut, cut[1:])]; use = {}
    P = [subprocess.Popen([sys.executable, __file__, "part", str(d), *jobs[k::workers]], env={**os.environ, "FF_GPU": str(k % cards)}) for k in range(workers)]
    while any(p.poll() is None for p in P):
        time.sleep(1); r = subprocess.run("nvidia-smi --query-gpu=index,utilization.gpu,memory.used --format=csv,noheader,nounits", shell=True, capture_output=True, text=True).stdout
        for l in r.strip().split("\n"):
            if l.count(",") == 2: i, u, m = map(int, l.split(",")); use.setdefault(i, []).append((u, m))
    if any(p.returncode for p in P): raise SystemExit("a worker failed")
    t1 = time.time(); l = [x for n, _ in SHOTS for x in sorted(d.glob(f"{n}.*.mp4"))]; (d / "l.txt").write_text("".join(f"file '{x.resolve()}'\n" for x in l)); out = d / "bench.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(d / "l.txt"), "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest", "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "aac", str(out)], check=True)
    q = json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_entries", "stream=codec_type,width,height,r_frame_rate,nb_read_frames", "-of", "json", str(out)], capture_output=True, text=True).stdout)["streams"]
    v = [s for s in q if s["codec_type"] == "video"][0]; ok = (v["width"], v["height"], v["r_frame_rate"], int(v["nb_read_frames"])) == (W, H, f"{FPS}/1", N * len(SHOTS)) and any(s["codec_type"] == "audio" for s in q)
    t2 = time.time(); R = [json.loads(x.read_text()) for x in d.glob("w*.json")]; g = lambda k: [x for r in R for x in r[k]]; z = np.add(g("author"), g("draw"))
    print(json.dumps(dict(way=os.environ.get("FRAMEFORGE_COMPOSE", "new"), workers=workers, cards=cards, valid=ok, wall=round(t2 - t0, 1), per_frame=round((t2 - t0) / N / len(SHOTS), 3), encode_mux_check=round(t2 - t1, 1), load=[r["load"] for r in R], first=[round(r["first"], 1) for r in R], author=round(float(np.mean(g("author"))), 3), draw=round(float(np.mean(g("draw"))), 3),
        median=round(float(np.median(z)), 3), p95=round(float(np.percentile(z, 95)), 3), renderers=sorted((r["card"], r["renderer"]) for r in R), use={i: (round(float(np.mean([a for a, _ in x]))), max(b for _, b in x)) for i, x in use.items()})), flush=True)
    if not ok: raise SystemExit("NOT VALID")


def stages():
    F, f, S = film(); C = {}; Q = []
    class VA:
        def __init__(s, va, k): s.va, s.k = va, k
        def render(s, *a, **q):
            z = f.c.query(time=True)
            with z: s.va.render(*a, **q)
            Q.append((s.k, z))
    f.va = {k: VA(v, k) for k, v in f.va.items()}; f.cq = VA(f.cq, "cards"); o = f.load
    f.load = lambda m: (lambda r: (r[0], VA(r[1], "scene"), VA(r[2], "shadow"), *r[3:]))(o(m)); dev = f.quick_develop; box = [0]
    def dv(*a): t = time.perf_counter(); r = dev(*a); box[0] = time.perf_counter() - t; return r
    f.quick_develop = dv; print(f.c.info["GL_RENDERER"])
    for n, T in SHOTS:
        f.kept.clear(); F.KEEP.clear(); F.PIC.clear()
        for i in range(4):
            Q.clear(); F.SEEN.clear(); t = time.perf_counter(); p = S[n](T + i / 30); u = time.perf_counter(); f.shot(p, T); v = time.perf_counter()
        C = {}
        for k, z in Q: C[k] = C.get(k, 0) + z.elapsed / 1e9
        print(n, f"author {u - t:.3f} draw {v - u:.3f} develop {box[0]:.3f} | card:", " ".join(f"{k} {x:.3f}" for k, x in C.items()), f"sum {sum(C.values()):.3f}", flush=True)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "part": part(a[2], a[3:])
    elif a[1] == "stages": stages()
    else: run(a[2], *map(int, a[3:]))
