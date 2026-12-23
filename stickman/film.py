"""Films on every processor core or on the graphics card, whichever this computer has.

A film module has SECONDS, load() -> anything, world(kit, t) -> Set and frame(kit, t) -> Frame . The film is cut into short pieces. Workers take the next free piece until none is left, so a heavy
shot never keeps the other cores waiting, and a render that was stopped goes on where it was.
"""
import gc, hashlib, importlib, inspect, json, os, pickle, shutil, subprocess, sys, time
from pathlib import Path
import numpy as np
from stickman.camera import passing

HERE = Path(__file__).parent
CACHE = Path(os.environ.get("FRAMEFORGE_CACHE", Path.home() / ".cache" / "frameforge"))
# Films are tagged BT.709, as video sites expect at this size; otherwise the colours shift a little.
COLOUR = ["-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]


def stamp(*more):
    """Changes when the engine, a character or one of the given files changes."""
    h = hashlib.sha256()
    for f in sorted([*HERE.glob("*.py"), *HERE.glob("shaders/*"), *HERE.glob("characters/*.json"), *HERE.glob("fonts/*.ttf"), *HERE.glob("fonts/*.otf")]):
        h.update(f.name.encode() + (f.read_bytes() if f.suffix not in (".ttf", ".otf") else b""))
    for m in more:
        h.update(Path(getattr(m, "__file__", m)).read_bytes())
    return h.hexdigest()[:16]


def keep(name, build, *sources):
    """Result of build(), kept on disk until build itself, the set modules or a given source file changes.

    Changing a pose or the camera does not rebuild the street.
    """
    h = hashlib.sha256(inspect.getsource(build).encode())
    for f in [*(HERE / f"{x}.py" for x in ("geom", "lettering", "surface", "dhaka", "vehicles", "words", "render")), *sources]:
        h.update(Path(getattr(f, "__file__", f)).read_bytes())
    f = CACHE / f"{name}-{h.hexdigest()[:16]}.pkl"
    if f.exists():
        return pickle.loads(f.read_bytes())
    r = build()
    try:
        f.parent.mkdir(parents=True, exist_ok=True)
        t = f.with_suffix(f".{os.getpid()}"); t.write_bytes(pickle.dumps(r, 4)); os.replace(t, f)
    except OSError:
        pass
    return r


def tuned():
    """What the speed test found for this computer, or nothing."""
    try:
        return json.loads((CACHE / "stickman-speed.json").read_text())
    except (OSError, ValueError):
        return {}


def legs(mod):
    """[(first second, name, what passes the camera on the way in, its direction), ...] of a film that visits several places."""
    return [(*x, *(None, None, "trunk", 1)[len(x):]) for x in getattr(mod, "LEGS", [(0.0, None)])]


MATCH = 0.5  # seconds in which one person or thing becomes the same one in another place


class Kits:
    """What a film has loaded. A film with LEGS holds one place at a time, so many large places need the memory of one."""

    def __init__(self, mod):
        self.mod, self.legs, self.name, self.kit = mod, legs(mod), "", None

    def at(self, t, name=None):
        """The kit of second t, or of the place called name, and True when it was loaded just now."""
        name = name or [x for x in self.legs if x[0] <= t + 1e-6 or x is self.legs[0]][-1][1]
        if name == self.name:
            return self.kit, False
        self.kit = None
        gc.collect()
        self.name, self.kit = name, self.mod.load() if name is None else self.mod.load(name)
        return self.kit, True


def scene(mod, kit, t):
    """The frame of the film, with the thing that hides a change of place."""
    F = mod.frame(kit, t)
    for at, _, kind, way in legs(mod)[1:]:
        x = passing(F.cam, t, at, kind, way) if kind != "match" and abs(t - at) < 1 else None
        if x:
            F.items = [*F.items, x]
    return F


def draw(mod, kits, R, t, fps=30, shutter=0.5, place=None):
    """One picture. The frame before it says how everything moved, which gives the blur of an open shutter."""
    kit, new = kits.at(t, place)
    if new:
        R.taken = None
    F = scene(mod, kit, t)
    if shutter and t > 0 and F.past is None:
        last = getattr(R, "taken", None)
        F.past = last[1] if last and abs(last[0] + 1 / fps - t) < 1e-6 else scene(mod, kit, max(0, t - 1 / fps))
        F.past.past = None
        F.prev, F.shutter = F.past.cam, shutter
    R.taken = t, F
    return R.frame(F, mod.world(kit, t))


def worker(a):
    from stickman.render import ClipRenderer

    mod = importlib.import_module(a.module)
    kit, R = Kits(mod), ClipRenderer(*a.size, scale=a.scale, samples=a.samples)
    d = Path(a.output)
    first = None
    for i, (x, y, *place) in enumerate(json.loads((d / "cut.json").read_text())):
        done = d / f"{i:04d}.mp4"
        if done.exists():
            continue
        try:
            os.close(os.open(d / f"{i}.claim", os.O_CREAT | os.O_EXCL))
        except FileExistsError:
            continue
        part = d / f"{i:04d}.part.mp4"
        enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{a.size[0]}x{a.size[1]}", "-r", str(a.fps), "-i", "-", *COLOUR,
                                "-threads", "1", "-c:v", "libx264", "-preset", "superfast", "-crf", "24" if a.test else "17", "-pix_fmt", "yuv420p", "-bf", "0", str(part)], stdin=subprocess.PIPE)
        for j in range(x, y):
            enc.stdin.write(draw(mod, kit, R, a.start + j / a.fps, a.fps, 0.5, *place))
            if first is None:
                first = time.time()
                (d / f"{os.getpid()}.ready").write_text(str(first))
        enc.stdin.close()
        if enc.wait():
            raise SystemExit("ffmpeg could not encode a piece")
        os.replace(part, done)


def plan(a):
    """How many workers. A software renderer uses every core; a graphics card is shared by a few."""
    if a.workers:
        return a.workers
    k = tuned().get("workers")
    if k:
        return k
    from stickman.render import ClipRenderer, context

    c = context()
    soft = ClipRenderer.software(c)
    c.release()
    cores = os.cpu_count() or 1
    return cores if soft else max(1, min(4, cores // 2))


def share(x, y, size):
    """Frames x to y in pieces of about this size."""
    m = max(1, round((y - x) / size))
    return [[x + (y - x) * i // m, x + (y - x) * (i + 1) // m] for i in range(m)] if y > x else []


def render(a, say=print):
    if not shutil.which("ffmpeg"):
        raise SystemExit("FFmpeg is missing. On Windows run: winget install Gyan.FFmpeg   then open a new window.")
    n = max(1, round((a.end - a.start) * a.fps))
    k = min(plan(a), n)
    mod = importlib.import_module(a.module)
    for at, name, *_ in legs(mod):  # build the shared cache once
        if at < a.end:
            mod.load() if name is None else mod.load(name)
            gc.collect()
    size = max(12, min(48, -(-n // (k * 4))))
    # A piece never spans two places, so a worker loads one place for each piece it takes.
    frame = lambda t: min(n, max(0, int(np.ceil((t - a.start) * a.fps - 1e-6))))
    cut, mixed, x = [], [], 0
    rows = legs(mod)
    for (_, old, *_), (at, new, kind, _) in zip(rows, rows[1:]):
        w = MATCH / 2 if kind == "match" else 0
        y, z = frame(at - w), frame(at + w)
        cut += share(x, y, size)
        if z > y:  # both places are drawn here, and one becomes the other afterwards
            mixed.append(len(cut))
            cut += [[y, z, old], [y, z, new]]
        x = z
    cut += share(x, n, size)
    m = len(cut)
    out = Path(a.output)
    env = dict(os.environ)
    if k > 1:
        env.update(LP_NUM_THREADS="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    key = hashlib.sha256(repr((stamp(mod), a.module, a.start, a.fps, a.size, a.scale, a.samples, a.test, a.language, cut)).encode()).hexdigest()[:10]
    d = out.with_name(f"{out.stem}.{key}.parts")
    d.mkdir(parents=True, exist_ok=True)
    for f in [*d.glob("*.claim"), *d.glob("*.part.mp4"), *d.glob("*.ready")]:
        f.unlink()
    (d / "cut.json").write_text(json.dumps(cut))
    old = sum((d / f"{i:04d}.mp4").exists() for i in range(m))
    if old:
        say(f"going on: {old} of {m} pieces were ready")
    cmd = [sys.executable, "-m", "stickman", "worker", a.module, "--start", str(a.start), "--fps", str(a.fps), "--size", "x".join(map(str, a.size)), "--output", str(d)]
    cmd += [x for q, v in (("--scale", a.scale), ("--samples", a.samples)) if v is not None for x in (q, str(v))] + (["--test"] if a.test else [])
    t0 = time.time()
    jobs = [subprocess.Popen(cmd, env=env) for _ in range(min(k, m))]
    seen = -1
    try:
        while any(j.poll() is None for j in jobs):
            time.sleep(0.2)
            bad = [j for j in jobs if j.poll()]
            if bad:
                raise SystemExit("a render worker failed; its message is above. Run the same command again to go on.")
            done = sum((d / f"{i:04d}.mp4").exists() for i in range(m))
            if done != seen and done > old:
                seen, past = done, time.time() - t0
                say(f"{done * 100 // m:3d}%   about {past / (done - old) * (m - done):.0f} s left", flush=True)
    finally:
        for j in jobs:
            if j.poll() is None:
                j.terminate()
        for j in jobs:
            j.wait()
    if any(j.returncode for j in jobs):
        raise SystemExit("a render worker failed; its message is above. Run the same command again to go on.")
    a.busy = time.time() - min(float(f.read_text()) for f in d.glob("*.ready")) if list(d.glob("*.ready")) else 0
    for i in mixed:
        k = f"((N+1)/{cut[i][1] - cut[i][0] + 1})"
        mix = d / f"{i:04d}.mix.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(d / f"{i:04d}.mp4"), "-i", str(d / f"{i + 1:04d}.mp4"), "-filter_complex", f"blend=all_expr='A+(B-A)*{k}*{k}*(3-2*{k})'",
                        *COLOUR[2:], "-c:v", "libx264", "-preset", "superfast", "-crf", "17", "-pix_fmt", "yuv420p", "-bf", "0", str(mix)], check=True)
    (d / "all.txt").write_text("".join(f"file '{i:04d}{'.mix' * (i in mixed)}.mp4'\n" for i in range(m) if i - 1 not in mixed))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(d / "all.txt")]
    if a.audio:
        cmd += ["-ss", str(a.start), "-i", a.audio, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-af", f"apad,atrim=duration={n / a.fps}"]
    subprocess.run([*cmd, "-c:v", "copy", "-movflags", "+faststart", str(out)], check=True)
    shutil.rmtree(d, ignore_errors=True)
    return n
