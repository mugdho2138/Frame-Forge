"""FrameForge studio: one door for every film, for people and for AI assistants.

    python studio.py doctor                      is this computer ready? says how to repair what is missing
    python studio.py new  my_film                a working film to change   (--style cinema | ink | block, --shape 9:16 | 16:9)
    python studio.py plan my_film                makes and corrects the shot plan, no picture is drawn
    python studio.py check my_film               finds faults in the plan and in the finished scenes, no picture is drawn
    python studio.py look my_film [1.5 4 9.2]    stills side by side, to look at before anything moves
    python studio.py preview my_film             the whole film, small, quick and with sound
    python studio.py approve my_film             only after the person who ordered the film has seen the preview and said yes
    python studio.py render my_film              the final film (--slow to allow a computer without a graphics card)
    python studio.py status my_film              what is done and what comes next

Films live in my_films/ and never go into the repository. Every command ends with NEXT: do that.
"""
import argparse, hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent; HOME = Path(os.environ.get("FRAMEFORGE_FILMS", ROOT / "my_films")); PY = sys.executable
BASH = os.environ.get("FF_CMD", "python studio.py")


def home():
    """Packages may live in .venv: then go on with that Python, whichever one was called."""
    v = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not v.exists() or Path(sys.prefix).resolve() == (ROOT / ".venv").resolve(): return
    try: import numpy, moderngl, cv2  # noqa: F401
    except ImportError: sys.exit(subprocess.run([str(v), str(ROOT / "studio.py"), *sys.argv[1:]]).returncode)


def env(): return {**os.environ, "PYTHONPATH": os.pathsep.join([str(ROOT), os.environ.get("PYTHONPATH", "")]).rstrip(os.pathsep), "PYTHONUTF8": "1"}
def run(*a, cwd=ROOT, **k): return subprocess.run([str(x) for x in a], cwd=cwd, env=env(), **k).returncode
def next_(x): print("\nNEXT: " + x, flush=True)
def stop(x, then=""): print("STOPPED: " + x, flush=True); then and next_(then); sys.exit(1)


def doctor(a=None, quiet=False):
    bad, slow = [], []; say = lambda ok, x, fix="": (quiet or print(("  ok   " if ok else "  MISSING ") + x + ("" if ok else f"\n          repair: {fix}"))) or ok or bad.append(x)
    say(sys.version_info >= (3, 11), f"Python {sys.version.split()[0]}", "install Python 3.12")
    for m, p in dict(numpy="numpy", cv2="opencv-python-headless", moderngl="moderngl", PIL="pillow", scipy="scipy", uharfbuzz="uharfbuzz").items():
        try: __import__(m); ok = True
        except Exception: ok = False
        say(ok, p, f"{PY} -m pip install -r requirements.txt")
    try:
        try: import cairo
        except ImportError: import cairocffi
        ok = True
    except Exception: ok = False
    say(ok, "cairo", f"{PY} -m pip install -r requirements.txt" + ("" if os.name == "nt" else "   and   apt-get install -y libcairo2"))
    for f in ("ffmpeg", "ffprobe"): say(bool(shutil.which(f)), f, "winget install Gyan.FFmpeg, then open a new terminal" if os.name == "nt" else "brew install ffmpeg" if sys.platform == "darwin" else "apt-get install -y ffmpeg")
    if shutil.which("ffmpeg"): say("libx264" in subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True).stdout, "ffmpeg with libx264", "install a full build of FFmpeg")
    card = ""
    if not bad:
        r = subprocess.run([PY, "-c", "from stickman.render import context; print(context().info['GL_RENDERER'])"], cwd=ROOT, env=env(), capture_output=True, text=True); card = (r.stdout.strip().splitlines() or [""])[-1]
        say(r.returncode == 0, "OpenGL 3.3" + (f": {card}" if card else ""), "update the graphics driver" if os.name == "nt" else "apt-get install -y libegl1 libgl1 libgles2 libgl1-mesa-dri")
    if card and re.search("llvmpipe|softpipe|swiftshader|basic render", card, re.I): slow.append("No graphics card here: plan, check, look and preview are fine; the final render of a cinema film belongs on a computer with one, such as Kaggle (docs/RENDER.md).")
    if not shutil.which("gcc"): slow.append("No gcc: everything works, people are drawn more slowly.")
    if not quiet: [print("  note " + x) for x in slow]; print("READY" if not bad else f"NOT READY: {len(bad)} missing"); next_(f"{BASH} new my_film" if not bad else "do the repairs above, then run doctor again")
    return not bad


def find(name):
    n = name.strip("/\\").replace("\\", "/").split("/")[-1]; d = HOME / n
    if not (d / "studio.json").exists(): stop(f"there is no film “{n}” in {HOME}", f"{BASH} new {n}")
    return d, json.loads((d / "studio.json").read_text(encoding="utf-8"))
def keep(d, S): (d / "studio.json").write_text(json.dumps(S, indent=1, ensure_ascii=False), encoding="utf-8")
def seal(d):
    """What the person approved: the plan and the film code. A change of either asks for a new yes."""
    h = hashlib.sha256(); [h.update(f.name.encode() + f.read_bytes()) for f in sorted(d.iterdir()) if f.suffix in (".py", ".json") and f.name not in ("studio.json",)]; return h.hexdigest()[:16]


def new(a):
    n = a.film
    if not re.fullmatch(r"[a-z][a-z0-9_]{1,40}", n): stop("a film name has small letters, digits and _ only, such as my_film")
    d = HOME / n
    if d.exists(): stop(f"{d} is there already", f"{BASH} status {n}")
    d.mkdir(parents=True)
    if a.style == "cinema":
        for f in ("film.py", "plan.py"): shutil.copy(ROOT / "stickman/cinema/template" / f, d / f)
        p = d / "plan.py"; p.write_text(p.read_text(encoding="utf-8").replace('aspect="9:16"', f'aspect="{a.shape}"'), encoding="utf-8"); (d / "sounds").mkdir()
    elif a.style == "ink": shutil.copy(ROOT / "stickman/films/hello.py", d / "film.py")
    else: shutil.copy(ROOT / "lightkeeper.json", d / "film.json")
    keep(d, dict(style=a.style, shape=a.shape)); print(f"made {d}")
    if a.style == "cinema": print("  film.py  how the places, things and people look\n  plan.py  what happens, when, and from where we see it\n  sounds/  recordings named as in the plan; voice.wav goes beside film.py\nIt is a whole small film already: run the next step once, then make it yours. Words of the plan: stickman/cinema/DIRECTOR.md"); next_(f"{BASH} plan {n}")
    elif a.style == "ink": print("Read stickman/DIRECTING.md, then change film.py."); next_(f"{BASH} look {n}")
    else: print("Read docs/BLOCK_CINEMA.md and docs/PRODUCTION.md, then change film.json and point it to your scene modules."); next_(f"{BASH} check {n}")


def cinema_only(S, n, what):
    if S["style"] != "cinema": stop(f"“{what}” is for cinema films", f"{BASH} check {n}")


def plan(a):
    d, S = find(a.film); n = d.name; cinema_only(S, n, "plan")
    if (d / "plan.py").exists():
        if run(PY, "plan.py", cwd=d): stop("plan.py has a mistake in its Python, see above", f"repair it, then {BASH} plan {n}")
    else: run(PY, "-m", "stickman.cinema.director", "fix", d / "plan.json", d / "plan.json")
    r = subprocess.run([PY, "-m", "stickman.cinema.director", "check", d / "plan.json"], cwd=ROOT, env=env(), capture_output=True, text=True); good = r.returncode == 0
    if not good: print(r.stdout or r.stderr); next_(f"do what stands after “Do:” in {d / ('plan.py' if (d / 'plan.py').exists() else 'plan.json')}, then {BASH} plan {n}"); sys.exit(1)
    q = json.loads((d / "plan.json").read_text(encoding="utf-8"))["shots"]; print(f"PLAN good: {len(q)} shots, {q[-1]['to']:g} s\nThe critic finds broken craft, not a dull story. Ask yourself: would I go on watching after three seconds?"); next_(f"{BASH} check {n}")


def check(a, quiet=False):
    d, S = find(a.film); n = d.name
    if S["style"] == "ink": r = run(PY, "-m", "stickman", "check", d / "film.py", "--output", d / "check.jpg")
    elif S["style"] == "block": r = run(PY, "-m", "frameforge", d / "film.json", "--preflight")
    else:
        if not (d / "plan.json").exists(): stop("there is no plan yet", f"{BASH} plan {n}")
        r = run(PY, "-m", "stickman.cinema.director", "check", d / "plan.json") or run(PY, "-m", "stickman.cinema.director", "film", "film", "plan.json", cwd=d)
    if r: next_(f"repair what is named above, then {BASH} check {n}"); sys.exit(1)
    if not quiet: next_(f"{BASH} look {n}")


def look(a):
    d, S = find(a.film); n = d.name; out = d / "look.jpg"
    if S["style"] == "ink": r = run(PY, "-m", "stickman", "strip", d / "film.py", "--output", out)
    elif S["style"] == "block": r = run(PY, "-m", "frameforge", d / "film.json", "--draft", "--review", "--output", d / "preview.mp4")
    else: r = run(PY, "-c", LOOK, *a.at, cwd=d)
    if r: stop("no picture came out, see above", f"repair it, then {BASH} look {n}")
    print(f"made {out}" if out.exists() else f"made {d}"); print("Open the picture and look at it: is everybody whole, is the thing that matters easy to see, do hands touch what they hold, is the place believable, is no face under a caption?"); next_(f"repair what looks wrong, or {BASH} preview {n}")


LOOK = """
import sys, os, json, cv2, numpy as np
sys.path.insert(0, os.getcwd())
from stickman.cinema.preview import Player
P = Player('film', 640 if json.load(open('plan.json', encoding='utf-8')).get('aspect') == '9:16' else 360); S = P.F.PLAN['shots']
T = [float(x) for x in sys.argv[1:]] or sorted(t for q in S for t in ({q['from'] + .3 * (q['to'] - q['from']), q['from'] + .85 * (q['to'] - q['from'])} if len(S) <= 8 else {(q['from'] + q['to']) / 2}))
I = []
for t in T: im = P.frame(min(t, P.F.END - .05)).copy(); cv2.putText(im, f'{t:.1f} s', (8, 22), 0, .6, (0, 0, 0), 4, cv2.LINE_AA); cv2.putText(im, f'{t:.1f} s', (8, 22), 0, .6, (255, 255, 120), 1, cv2.LINE_AA); I.append(im)
n = 5 if I[0].shape[0] > I[0].shape[1] else 3
while len(I) % n: I.append(I[0] * 0)
cv2.imwrite('look.jpg', np.vstack([np.hstack(I[i:i + n]) for i in range(0, len(I), n)])[..., ::-1], [1, 90])
"""


def preview(a):
    d, S = find(a.film); n = d.name; out = d / "preview.mp4"; at = seal(d)
    if S["style"] == "ink": r = run(PY, "-m", "stickman", "test", d / "film.py", "--output", out)
    elif S["style"] == "block": r = run(PY, "-m", "frameforge", d / "film.json", "--draft", "--review", "--output", out)
    else: at, r = seal(d), mix(d) or run(PY, "-m", "stickman.cinema.preview", "film", out, "--fps", a.fps or 15, "--height", 640 if S["shape"] == "9:16" else 360, "--sound", "sound.wav", cwd=d)
    if r: stop("no preview, see above", f"repair it, then {BASH} preview {n}")
    S["previewed"] = at; keep(d, S); print(f"made {out}"); next_(f"show {out} to the person who ordered the film and ask for a yes or for changes. Yes: {BASH} approve {n}. Changes: make them, then {BASH} plan {n}")


def mix(d):
    r = subprocess.run([PY, "-c", "from stickman.cinema.kit import sound; import json; m, v = sound('.'); print('SOUND ' + json.dumps([m, v]))"], cwd=d, env=env(), capture_output=True, text=True); L = [x for x in r.stdout.splitlines() if x.startswith("SOUND ")]
    if not L: print(r.stderr[-1500:]); return 1
    m, v = json.loads(L[0][6:])
    if m: print(f"note: no recording yet for: {', '.join(m)}. Put files with these names into {d / 'sounds'} (free ones: pixabay.com/sound-effects, freesound.org with licence CC0)")
    if not v: print(f"note: no voice.wav or voice.mp3 in {d}; lips move by the text until there is one")
    return 0


def approve(a):
    d, S = find(a.film); n = d.name
    if S.get("previewed") != seal(d): stop("this version has no preview yet, so nobody can have seen it", f"{BASH} preview {n}")
    S["approved"] = seal(d); keep(d, S); print("approved"); next_(f"{BASH} render {n}")


def render(a):
    d, S = find(a.film); n = d.name; out = d / f"{n}.mp4"
    if S.get("approved") != seal(d): stop("this version is not approved. Only the person who ordered the film can say yes to its preview", f"{BASH} {'preview' if S.get('previewed') != seal(d) else 'approve'} {n}")
    if S["style"] == "ink": v = next((d / x for x in ("voice.mp3", "voice.wav") if (d / x).exists()), None); r = run(PY, "-m", "stickman", "film", d / "film.py", "--output", out, *(["--audio", v] if v else []))
    elif S["style"] == "block": r = run(PY, "-m", "frameforge", d / "film.json", "--review", "--output", out)
    else: r = mix(d) or run(PY, "-m", "stickman.cinema.produce", "film", "work", out, "--size", a.size or ("1080x1920" if S["shape"] == "9:16" else "1920x1080"), "--fps", a.fps or 30, "--sound", "sound.wav", *(["--workers", a.workers] if a.workers else []), *(["--slow"] if a.slow else []), cwd=d)
    if r: stop("not rendered, see above. What is finished stays: the same command goes on from there", "without a graphics card: docs/RENDER.md, or --slow and much patience")
    S["rendered"] = seal(d); keep(d, S); print(f"RENDERED {out}"); next_("watch it once from beginning to end with sound before you hand it over")


def status(a):
    if not a.film:
        L = sorted(p.parent.name for p in HOME.glob("*/studio.json")); print("\n".join(L) or "no film yet"); next_(f"{BASH} status {L[0]}" if L else f"{BASH} new my_film"); return
    d, S = find(a.film); n = d.name; s = seal(d); ok = lambda k: S.get(k) == s; print(f"{n}: {S['style']}, {S['shape']}"); [print(f"  {'yes' if ok(k) else 'no, changed since' if S.get(k) else 'no':18s}{k}") for k in ("previewed", "approved", "rendered")]
    next_("finished" if ok("rendered") else f"{BASH} " + (f"render {n}" if ok("approved") else f"approve {n} (after a yes)" if ok("previewed") else f"plan {n}" if S["style"] == "cinema" else f"check {n}"))


if __name__ == "__main__":
    home()
    for q in (sys.stdout, sys.stderr): hasattr(q, "reconfigure") and q.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("do", choices="doctor new plan check look preview approve render status".split()); p.add_argument("film", nargs="?"); p.add_argument("at", nargs="*", help="look: seconds")
    p.add_argument("--style", choices=("cinema", "ink", "block"), default="cinema"); p.add_argument("--shape", choices=("9:16", "16:9"), default="9:16"); p.add_argument("--fps", type=int); p.add_argument("--size"); p.add_argument("--workers", type=int); p.add_argument("--slow", action="store_true"); a = p.parse_args()
    if a.do not in ("doctor", "status") and not a.film: p.error("which film? " + f"{BASH} {a.do} my_film")
    r = globals()[a.do](a); sys.exit(1 if a.do == "doctor" and not r else 0)
