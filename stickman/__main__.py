"""Stickman films.

    python -m stickman speed                                             find the fastest settings for this computer
    python -m stickman sheet --output cast.png                           every character side by side
    python -m stickman new my_film                                       a film file to start from
    python -m stickman still stickman.films.hello 4.5 --output a.png     one frame
    python -m stickman strip stickman.films.hello --output a.jpg         eight frames side by side
    python -m stickman test stickman.films.hello --output a.mp4          small and quick, to judge movement
    python -m stickman check stickman.films.hello --output a.jpg         finds faults of camera and story and rates the film
    python -m stickman film stickman.films.hello --output a.mp4 --audio voice.mp3

film runs check first and renders only what it rates 9 or better. --anyway renders all the same.
"""
import argparse, importlib, os, shutil, sys, time
from pathlib import Path


def picture(a, ts, across=6):
    from PIL import Image
    from stickman import film
    from stickman.render import ClipRenderer

    mod = importlib.import_module(a.module)
    kit, R = film.Kits(mod), ClipRenderer(*a.size, scale=a.scale or 1.6)
    ims = [Image.frombytes("RGB", a.size, film.draw(mod, kit, R, t, a.fps)) for t in ts]
    s = Image.new("RGB", (a.size[0] * min(len(ims), across), a.size[1] * ((len(ims) + across - 1) // across)))
    for i, im in enumerate(ims):
        s.paste(im, (a.size[0] * (i % across), a.size[1] * (i // across)))
    s.save(a.output, quality=93)


def sheet(a):
    """Every character in a calm and a lively pose, with the name to use in a film."""
    from PIL import Image
    from stickman import stick, extras  # noqa: F401
    from stickman.lettering import caption

    who = a.only.split(",") if a.only else list(stick.CAST)
    across, W, H = min(6, len(who)), 520, 330
    out = Image.new("RGB", (W * across, H * ((len(who) + across - 1) // across)), (236, 226, 205))
    calm, lively = stick.Pose(turn=0.2, mouth="smile"), stick.Pose(turn=-0.4, mouth="grin", eyes="happy", hr=(0.40, 0.25))
    for i, n in enumerate(who):
        x, y = W * (i % across), H * (i // across)
        for j, p in enumerate((calm, lively)):
            im, at = Image.fromarray(stick.draw(stick.CAST[n], p, 290)), (x + 230 * j - 10, y)
            out.paste(flat(im, out, at), at)
        t = Image.fromarray(caption(n, size=26))
        at = x + 250 - t.width // 2, y + 292
        out.paste(flat(t, out, at), at)
    out.save(a.output)


def flat(im, on, at):
    """Premultiplied picture over what is already there."""
    import numpy as np
    from PIL import Image

    q = np.asarray(im).astype(int)
    b = np.asarray(on.crop((*at, at[0] + im.width, at[1] + im.height))).astype(int)
    return Image.fromarray(np.clip(q[:, :, :3] + b * (255 - q[:, :, 3:]) // 255, 0, 255).astype("u1"))


def main():
    p = argparse.ArgumentParser(prog="python -m stickman", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", choices="speed sheet new still strip test check film worker".split())
    p.add_argument("module", nargs="?", help="film module, such as stickman.films.hello, or a .py file")
    p.add_argument("second", nargs="?", type=float, help="for still")
    p.add_argument("--output")
    p.add_argument("--audio", help="voice or finished sound")
    p.add_argument("--language", help="bn, en or hi; read by films that support it")
    p.add_argument("--start", type=float, default=0.0)
    p.add_argument("--end", type=float)
    p.add_argument("--fps", type=int, help="30; 24 is a fifth faster and looks more like cinema")
    p.add_argument("--size", help="1080x1920")
    p.add_argument("--scale", type=float, help="inner picture size; 1.2 gives slightly finer lines for a quarter more time")
    p.add_argument("--samples", type=int, help="hardware smoothing: 0 or 4")
    p.add_argument("--workers", type=int)
    p.add_argument("--count", type=int, default=8, help="for strip")
    p.add_argument("--only", help="for sheet: names with commas")
    p.add_argument("--anyway", action="store_true", help="for film: render even when check finds faults")
    p.add_argument("--test", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("--report", help="for speed: also write the result here")
    a = p.parse_args()
    if a.what == "speed":
        from stickman.speed import test

        return test(a.report)
    if a.what == "sheet":
        a.output = a.output or "cast.png"
        sheet(a)
        return print(a.output)
    if not a.module:
        p.error("name the film")
    if a.what == "new":
        name = Path(a.module).stem
        f = Path(__file__).parent / "films" / f"{name}.py"
        if not name.isidentifier():
            p.error("use letters, digits and _ for the name")
        if f.exists():
            p.error(f"{f} exists already")
        shutil.copy(f.with_name("hello.py"), f)
        text = f.read_text("utf-8").replace("stickman.films.hello", f"stickman.films.{name}").replace('f"hello-', f'f"{name}-')
        f.write_text(text, "utf-8")
        return print(f"{f}\nNow: python -m stickman strip stickman.films.{name} --output strip.jpg")
    if a.module.endswith(".py"):
        sys.path.insert(0, str(Path(a.module).resolve().parent))
        os.environ["PYTHONPATH"] = os.pathsep.join([str(Path(a.module).resolve().parent), os.environ.get("PYTHONPATH", "")])
        a.module = Path(a.module).stem
    if a.language:
        os.environ["STICKMAN_LANGUAGE"] = a.language
    if not a.output:
        p.error("add --output")
    a.test = a.test or a.what == "test"
    a.fps = a.fps or (12 if a.test else 30)
    a.size = tuple(int(x) // 2 * 2 for x in (a.size or ("360x640" if a.what in ("test", "strip") else "1080x1920")).lower().split("x"))
    from stickman import film

    if a.samples is None:
        a.samples = film.tuned().get("samples")
    if a.what == "worker":
        return film.worker(a)
    mod = importlib.import_module(a.module)
    a.end = min(a.end or mod.SECONDS, mod.SECONDS)
    t0 = time.time()
    if a.what == "check" or a.what == "film" and not a.anyway:
        from stickman import check

        faults, pics = check.film(mod, a.start, a.end)
        check.report(faults)
        if a.what == "check":
            check.sheet(pics, a.output)
        if not check.ready(faults):
            sys.exit(1 if a.what == "check" else "Not rendered. Repair the lines above, or add --anyway.")
        if a.what == "check":
            return
        t0 = time.time()
    if a.what == "still":
        picture(a, [a.second or 0.0])
    elif a.what == "strip":
        picture(a, [a.start + (a.end - a.start) * (i + 0.5) / a.count for i in range(a.count)])
    else:
        n = film.render(a)
        d = time.time() - t0
        return print(f"{a.output}: {n} frames in {d:.1f} s, {d / n:.3f} s a frame")
    print(f"{a.output}: {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
