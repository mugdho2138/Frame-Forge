"""Find the fastest settings for this computer and keep them. Nothing is guessed: each choice is timed on real frames."""
import argparse, json, os, platform, time, traceback
from pathlib import Path
import numpy as np
from stickman import film
from stickman.render import ClipRenderer


def test(report=None):
    """The timing. A report file is written even if something fails, with the reason in it."""
    lines = []
    try:
        measure(lines)
    except BaseException:
        lines.append(traceback.format_exc())
        raise
    finally:
        if report:
            Path(report).write_text("\n".join(lines) + "\n", "utf-8")


def measure(lines):
    from stickman.films import dhaka_lane as mod

    def say(*x, **kw):
        print(*x, flush=True)
        lines.append(" ".join(map(str, x)))
    kit = film.Kits(mod)
    ts = np.linspace(0.4, 15.4, 12)

    def each(samples):
        R = ClipRenderer(1080, 1920, samples=samples)
        film.draw(mod, kit, R, 3.0); film.draw(mod, kit, R, 12.0)
        a = time.perf_counter()
        for t in ts:
            film.draw(mod, kit, R, float(t))
        d = (time.perf_counter() - a) / len(ts)
        name, soft = R.c.info["GL_RENDERER"], R.soft
        R.c.release()
        return d, name, soft
    d, name, soft = each(0)
    cores = os.cpu_count() or 1
    say(f"system: {platform.system()} {platform.release()}, {cores} processor threads, {platform.processor()}")
    say(f"drawn by: {name}" + (" (no graphics card: the processor draws)" if soft else ""))
    say(f"one frame alone, edge filter: {d:.3f} s")
    samples = 0
    if not soft:
        e = each(4)[0]
        say(f"one frame alone, hardware smoothing: {e:.3f} s")
        samples = 4 if e < d * 1.15 else 0
    tries = [max(1, cores // 2), cores] if soft else [2, 3, 4, 6, 8]
    best = None
    tmp = film.CACHE / "speed-test.mp4"
    film.CACHE.mkdir(parents=True, exist_ok=True)
    os.environ["FRAMEFORGE_FRESH"] = "1"
    for k in dict.fromkeys(x for x in tries if x <= max(cores, 2)):
        a = argparse.Namespace(module=mod.__name__, start=2.0, end=2.0 + max(48, 16 * k) / 30, fps=30, size=(1080, 1920), scale=None, samples=samples, workers=k, output=str(tmp), audio=None, test=False, language=None)
        a.end = min(a.end, mod.SECONDS)
        try:
            n = film.render(a, say=lambda *x, **kw: None)
        except SystemExit as err:
            say(f"{k} at a time: not possible here ({err})")
            break
        s = a.busy / n
        say(f"{k} at a time: {s:.3f} s a frame, 30 s Short in about {s * 900 / 60:.1f} min")
        if best and s > best[0] * 0.97:
            break
        best = (s, k)
    tmp.unlink(missing_ok=True)
    if best:
        (film.CACHE / "stickman-speed.json").write_text(json.dumps(dict(workers=best[1], samples=samples, renderer=name, seconds=round(best[0], 4))))
        say(f"kept: {best[1]} at a time, {'hardware smoothing' if samples else 'edge filter'}")
