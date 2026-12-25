"""A film from its module to a checked MP4, in one command that may be stopped and started again at any time.

    cd films/<film>/code
    python -m stickman.cinema.produce film1 WORKDIR out.mp4 --size 1920x1080 --fps 30 --sound WORKDIR/sound.wav [--workers 4 --cards 2] [--only quarrel son] [--from 34 --to 44]

Three layers, each kept on its own: pictures (dear), captions with dissolves (cheap), sound. A new caption or voice does not draw a
picture again; a changed scene draws only its own pieces (keep.py). WORKDIR/manifest.json says at any moment what is done.
A worker overlaps four things: the people of the next frame, the card, the developing of the last frame, the encoder.
"""
import argparse, hashlib, importlib, json, os, queue, shutil, subprocess, sys, threading, time
from pathlib import Path
import numpy as np

def run(*a):
    try: return subprocess.run(a, capture_output=True, text=True).stdout.strip()
    except FileNotFoundError: return ""   # no such tool on this computer
PIECE = 60  # frames
seal = lambda f: hashlib.blake2b(Path(f).read_bytes(), digest_size=12).hexdigest()   # a piece that was cut short or damaged is drawn again


def load(name, W, H):
    sys.path.insert(0, os.getcwd()); F = importlib.import_module(name); F.W, F.H = W, H
    if hasattr(F, "OPN"): F.OPN.Q = .5 if W < 1000 else 1.1
    return F


def encoder(out, W, H, fps, crf="10", fine=False, extra=()):
    return subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", *extra, "-threads", "1" if not fine else "2", "-c:v", "libx264", "-crf", crf, "-preset", "fast" if fine else "veryfast", "-pix_fmt", "yuv420p" if fine else "yuv444p", str(out)], stdin=subprocess.PIPE)


def frames(path): return int((run("ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(path)) or "0").strip(",") or 0)
def write(p, x): t = p.with_suffix(f".{os.getpid()}"); t.write_text(json.dumps(x, indent=1, ensure_ascii=False)); os.replace(t, p)


def picture(F, f, fn, name, ids, fps, sink, note):
    """Draws the frames ids into sink, in order. People and places are made on one thread, the card is used on this one, light is developed on a third."""
    made, dev, bad = queue.Queue(2), queue.Queue(2), []
    def guard(g):
        def h():
            try: g()
            except BaseException as e: bad.append(e)
        t = threading.Thread(target=h, daemon=True); t.start(); return t
    def author():
        hold = False
        for i in ids:
            T = i / fps; same = hold and getattr(F, "still", lambda *a: False)(name, T); p = None
            if not same: F.SEEN.clear(); p = fn(T); hold = True
            while not bad:
                try: made.put((p, T), timeout=1); break
                except queue.Full: pass
            if bad: return
        made.put(None)
    def develop():
        last = None
        while True:
            q = dev.get()
            if q is None: return
            if q[0] is not None: last = f.quick_develop(*q)
            sink(last)
    def give(q, x):
        while True:
            if bad: raise bad[0]
            try: q.put(x, timeout=1); return
            except queue.Full: pass
    a, d = guard(author), guard(develop); wait = []
    while True:
        while True:
            if bad: raise bad[0]
            try: q = made.get(timeout=1); break
            except queue.Empty: pass
        if q is not None: wait.append(f.shot(q[0], q[1], later=True) if q[0] is not None else None)
        while wait and (q is None or len(wait) > 2): t = wait.pop(0); give(dev, f.fetch(t) if t is not None else (None, None)); note()
        if q is None: break
    give(dev, None); d.join(); a.join()
    if bad: raise bad[0]


def worker(a, k):
    import cv2; cv2.setNumThreads(1); from stickman.cinema import keep; W, H = a.size; F = load(a.film, W, H); d = Path(a.dir); f = F.film_(); card = f.c.info["GL_RENDERER"]; S = dict(card=os.environ.get("FF_GPU", "0"), renderer=card, frames=0, kept=0, busy=0.0, now="", pid=os.getpid())
    if "llvmpipe" in card and not a.slow: raise SystemExit(f"worker {k}: no graphics card, the processor would draw ({card}). --slow allows it.")
    fns = {s[0]: s[3] for s in F.F1}; last = None
    for n, x, y in json.loads((d / "plan.json").read_text())["pieces"]:
        id_ = f"{n}.{x:06d}-{y:06d}"; claim = d / "claims" / id_
        try: os.close(os.open(claim, os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        if F.PLACE[n] != last: f.kept.clear(); F.KEEP.clear(); last = F.PLACE[n]
        out, kf = d / "pictures" / f"{id_}.mp4", d / "pictures" / f"{id_}.key"; S["now"] = id_; write(d / "live" / f"{k}.json", S); key = keep.key(F, fns[n], range(x, y), a.fps, W, H, f.many, f.sh, f.steps, f.w, getattr(F, "OPN", None) and F.OPN.Q)
        if out.exists() and kf.exists() and kf.read_text() == key + " " + seal(out): S["kept"] += y - x; write(d / "live" / f"{k}.json", S); continue
        kf.unlink(missing_ok=True); F.PIC.clear(); e = encoder(part := out.with_suffix(".part.mp4"), W, H, a.fps); t0 = time.time()
        def note(): S["frames"] += 1; S["frames"] % 5 == 0 and write(d / "live" / f"{k}.json", {**S, "busy": S["busy"] + time.time() - t0})
        picture(F, f, fns[n], n, range(x, y), a.fps, lambda im: e.stdin.write(memoryview(np.ascontiguousarray(im)).cast("B")), note); e.stdin.close()
        if e.wait() or frames(part) != y - x: raise SystemExit(f"{id_}: the piece is not whole")
        os.replace(part, out); kf.write_text(key + " " + seal(out)); S["busy"] += time.time() - t0; F.PIC.clear(); write(d / "live" / f"{k}.json", S)
    S["now"] = "done"; write(d / "live" / f"{k}.json", S)


def layer(a, k):
    """Captions, titles and dissolves over the finished pictures: the second layer, one stretch of the film for each worker."""
    W, H = a.size; F = load(a.film, W, H); d = Path(a.dir); P = json.loads((d / "plan.json").read_text()); n = W * H * 3
    for j, (x, y) in enumerate(P["cuts"]):
        try: os.close(os.open(d / "claims" / f"cut{j}", os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        R = {}; e = encoder(d / "film" / f"_{j:04d}.mp4", W, H, a.fps, a.crf, True)
        def read(name, i):
            """Frame i of a shot, read from its pieces in order."""
            if name not in R:
                L = [q for q in P["pieces"] if q[0] == name and q[2] > i]; (d / "film" / f"{j}.{name}.txt").write_text("".join(f"file '{(d / 'pictures' / f'{m}.{s:06d}-{t:06d}.mp4').resolve()}'\n" for m, s, t in L))
                R[name] = subprocess.Popen(["ffmpeg", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(d / "film" / f"{j}.{name}.txt"), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); [R[name].stdout.read(n) for _ in range(i - L[0][1])]
            b = R[name].stdout.read(n)
            if len(b) != n: raise SystemExit(f"{name}: frame {i} is missing")
            return np.frombuffer(b, "u1").reshape(H, W, 3)
        for i in range(x, y): T = i / a.fps; e.stdin.write(np.ascontiguousarray(F.whole([(m, s, t, read(m, i)) for m, s, t, _ in F.F1 if round(s * a.fps) <= i < round(t * a.fps)], T)).tobytes())
        e.stdin.close(); [r.kill() for r in R.values()]
        if e.wait(): raise SystemExit("the encoder stopped")
        os.replace(d / "film" / f"_{j:04d}.mp4", d / "film" / f"{j:04d}.mp4")


def crew(a, what, n, tick):
    env = {**os.environ, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}; W = [subprocess.Popen([sys.executable, "-m", "stickman.cinema.produce", *sys.argv[1:], what, str(k)], env={**env, "FF_GPU": str(k % max(1, a.cards))}) for k in range(n)]; t = 0
    while any(p.poll() is None for p in W):
        if any(p.poll() for p in W): [p.kill() for p in W]; raise SystemExit("a worker failed; what is finished stays. Start the same command again after the repair.")
        time.sleep(.5)
        if time.time() - t > a.every: t = time.time(); tick()
    if any(p.returncode for p in W): raise SystemExit("a worker failed; what is finished stays.")


def valid(path, W, H, fps, n, sound):
    q = json.loads(run("ffprobe", "-v", "error", "-count_frames", "-show_entries", "stream=codec_type,width,height,r_frame_rate,nb_read_frames,duration", "-of", "json", str(path)) or "{}").get("streams", []); v = next((s for s in q if s["codec_type"] == "video"), {}); s = next((s for s in q if s["codec_type"] == "audio"), None); bad = []
    if (v.get("width"), v.get("height")) != (W, H): bad.append(f"size {v.get('width')}x{v.get('height')}")
    if v.get("r_frame_rate") != f"{fps}/1": bad.append(f"rate {v.get('r_frame_rate')}")
    if int(v.get("nb_read_frames", 0)) != n: bad.append(f"{v.get('nb_read_frames')} of {n} frames")
    if sound and (s is None or abs(float(s.get("duration", 0)) - n / fps) > .12): bad.append(f"sound {s and s.get('duration')} s for {n / fps:.2f} s")
    return bad


def main(a):
    t0 = time.time(); say = lambda *x: print(f"[{time.time() - t0:6.0f} s]", *x, flush=True); W, H = a.size; F = load(a.film, W, H)
    from stickman.cinema.director import gate
    if not gate(F): raise SystemExit("the plan has faults: nothing was drawn (FRAMEFORGE_ANYWAY=1 draws it all the same)")
    d = Path(a.dir); [(d / x).mkdir(parents=True, exist_ok=True) for x in ("pictures", "film", "claims", "live")]; [x.unlink() for q in ("claims", "live") for x in (d / q).iterdir()]
    i0, i1 = round(a.start * a.fps), round(min(a.to or F.END, F.END) * a.fps); P = []
    for n, s, t, _ in sorted(F.F1, key=lambda q: F.PLACE[q[0]]):
        x, y = round(s * a.fps), round(t * a.fps)  # pieces are cut from the start of the shot, so another stretch of the film finds them again
        P += [(n, q, min(q + PIECE, y)) for q in range(x, y, PIECE) if q < i1 and min(q + PIECE, y) > i0 and (not a.only or n in a.only)]
    m = max(1, round((i1 - i0) / (10 * a.fps))); cuts = [(i0 + (i1 - i0) * k // m, i0 + (i1 - i0) * (k + 1) // m) for k in range(m)]; write(d / "plan.json", dict(pieces=P, cuts=cuts)); total = sum(y - x for _, x, y in P)
    M = dict(film=a.film, commit=run("git", "rev-parse", "--short", "HEAD"), changed=bool(run("git", "status", "--porcelain", "-uno")), size=[W, H], fps=a.fps, frames=[i0, i1], output=a.out, sound=a.sound and hashlib.sha256(Path(a.sound).read_bytes()).hexdigest()[:16], stage="pictures", command="python -m stickman.cinema.produce " + " ".join(sys.argv[1:])); seen = [None]
    live = lambda: [json.loads(x.read_text()) for x in sorted((d / "live").glob("*.json"))]
    def tick():
        L = live(); done, kept = sum(x["frames"] for x in L), sum(x["kept"] for x in L); el = time.time() - t0; seen[0] = seen[0] or (time.time(), done) if done else None; rate = (done - seen[0][1]) / max(time.time() - seen[0][0], 1e-6) if seen[0] else 0
        use = run("nvidia-smi", "--query-gpu=index,utilization.gpu,memory.used", "--format=csv,noheader").replace("\n", " | "); eta = f", {(total - done - kept) / rate / 60:.1f} min left" if rate and done - seen[0][1] >= 30 else ""
        say(f"pictures {done + kept}/{total} ({kept} kept)" + (f", {1 / rate:.2f} s a frame together" if rate else ", loading") + eta + (f" | cards {use}" if use else "")); write(d / "manifest.json", {**M, "done": done, "kept": kept, "of": total, "workers": L})
    say(f"{total} frames in {len(P)} pieces, {a.workers} workers on {a.cards} card(s)"); crew(a, "--worker", a.workers, tick); tick(); L = live(); t1 = time.time()
    if a.only: say("pictures of", *a.only, "ready"); return 0
    M["stage"] = "captions"; say("captions and dissolves"); crew(a, "--layer", min(len(cuts), os.cpu_count() or 1), lambda: say(f"captions {len(list((d / 'claims').glob('cut*')))}/{len(cuts)}"))
    (d / "film" / "l.txt").write_text("".join(f"file '{j:04d}.mp4'\n" for j in range(len(cuts)))); tmp = d / "film" / "whole.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(d / "film" / "l.txt"), *(["-ss", str(i0 / a.fps), "-i", a.sound, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-af", "apad", "-t", str((i1 - i0) / a.fps)] if a.sound else []), "-c:v", "copy", "-movflags", "+faststart", str(tmp)], check=True)
    t2 = time.time(); bad = valid(tmp, W, H, a.fps, i1 - i0, a.sound); n = i1 - i0; drawn = sum(x["frames"] for x in L); M.update(stage="NOT VALID" if bad else "ready", faults=bad, seconds=dict(pictures=round(t1 - t0, 1), captions_and_sound=round(t2 - t1, 1), check=round(time.time() - t2, 1), all=round(time.time() - t0, 1)), drawn=drawn, kept=sum(x["kept"] for x in L), seconds_a_frame=round((time.time() - t0) / n, 3), workers=L); write(d / "manifest.json", M)
    if bad: say("NOT VALID:", "; ".join(bad)); return 1
    Path(a.out).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(tmp, a.out); say(f"RENDERED {a.out}: {n} frames, {M['seconds_a_frame']} s a frame with everything ({drawn} drawn, {M['kept']} kept)"); return 0


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("film"); p.add_argument("dir"); p.add_argument("out"); p.add_argument("--size", default="1920x1080"); p.add_argument("--fps", type=int, default=30); p.add_argument("--sound"); p.add_argument("--workers", type=int, default=4); p.add_argument("--cards", type=int, default=0)
    p.add_argument("--only", nargs="*"); p.add_argument("--from", dest="start", type=float, default=0.0); p.add_argument("--to", type=float); p.add_argument("--crf", default="16"); p.add_argument("--every", type=float, default=15); p.add_argument("--slow", action="store_true"); p.add_argument("--worker", type=int); p.add_argument("--layer", type=int); a = p.parse_args(); a.size = tuple(map(int, a.size.split("x")))
    a.cards = a.cards or max(1, len(run("nvidia-smi", "-L").splitlines()))
    if a.worker is not None: worker(a, a.worker)
    elif a.layer is not None: layer(a, a.layer)
    else: sys.exit(main(a))
