"""Watch a film before it is rendered, find what viewers dislike, and rate it.

    python -m stickman check stickman.films.my_film --output check.jpg

It measures the camera at every frame and looks at small pictures of the film. Each fault comes with its second and the way to
repair it. It cannot tell whether a story is good or a drawing beautiful: for that, look at the pictures and use DIRECTING.md.

A film may say what must be in the picture while it is spoken about, and then it is checked:

    SHOW = [(3.8, 5.0, "maya"),                      # a person on a Card
            (6.0, 8.0, (0, 0, -1.5), 26)]            # a place and its radius in metres

Where a place changes with "match" round a thing instead of a person, the film names it, and its spot and size are compared:

    SAME = [(20.0, (0, 1, 0), (3, 1, 2), 0.5)]       # second, where it is in the old place, where in the new one, height
"""
from dataclasses import dataclass
import inspect
from math import degrees, radians, tan
import numpy as np
from stickman.camera import CALM_TRAVEL, CALM_TURN

HOOK = 10.0  # the first seconds decide whether people stay
PASS = 9.0


@dataclass
class Fault:
    at: float
    until: float
    what: str
    repair: str
    cost: float
    must: bool = True  # the full film is not rendered while one of these is left

    def __str__(self):
        a = f"{self.at:.1f}" if self.until - self.at < 0.15 else f"{self.at:.1f} to {self.until:.1f}"
        return f"{'REPAIR' if self.must else 'better'}  {a} s: {self.what}. {self.repair}"


def spans(t, bad, gap=0.35):
    """Runs of seconds where bad holds, with short gaps closed."""
    out = []
    for x in np.asarray(t)[np.asarray(bad, bool)]:
        if out and x - out[-1][1] <= gap:
            out[-1][1] = float(x)
        else:
            out.append([float(x), float(x)])
    return out


def movement(cams, fps, stops=()):
    """Turn (degrees a second), travel (shares of the distance to the subject a second) and jumps of the camera."""
    e = np.array([c[0] for c in cams], float)
    a = np.array([c[1] for c in cams], float)
    f = np.array([c[2] for c in cams], float)
    d = np.linalg.norm(a - e, axis=1)
    v = (a - e) / d[:, None]
    turn = np.degrees(np.arccos(np.clip((v[1:] * v[:-1]).sum(1), -1, 1))) * fps
    step = np.linalg.norm(np.diff(e, axis=0), axis=1) * fps
    jump = (turn > 9 * fps) | (step / np.minimum(d[1:], d[:-1]) > 0.45 * fps)
    n = int(0.6 * fps)  # coming to a near subject or leaving it is judged by the wider of the two views
    wide = np.lib.stride_tricks.sliding_window_view(np.pad(np.minimum(d[1:], d[:-1]), n, mode="edge"), 2 * n + 1).max(1)
    go = step / wide
    zoom = np.abs(np.diff(f)) * fps
    for i in stops:  # a change of place is hidden by what passes the camera
        for x in (turn, go, zoom):
            x[i - 1] = x[i - 2] if i > 1 else 0
        jump[i - 1] = False
    return turn, go, zoom, jump


def even(x, n):
    """Middle value of n neighbours, so that one odd frame does not count."""
    n |= 1
    p = np.pad(x, n // 2, mode="edge")
    return np.median(np.lib.stride_tricks.sliding_window_view(p, n), axis=1)


def camera(cams, fps, start=0.0, stops=()):
    """Faults of the camera alone. cams is one (eye, aim, lens) for each frame; stops are frames where a hidden change of place is."""
    turn, go, zoom, jump = movement(cams, fps, stops)
    t = start + (np.arange(len(turn)) + 1) / fps
    out = [Fault(x, y, "the picture jumps like a cut", "Join the two views with camera.Take, or change the place with LEGS", 1.5) for x, y in spans(t, jump, 0.1)]
    w, g = even(np.where(jump, 0, turn), int(fps * 0.3)), even(np.where(jump, 0, go), int(fps * 0.3))
    for x, y in spans(t, w > CALM_TURN):
        k = (t >= x) & (t <= y)
        out.append(Fault(x, y, f"the view turns {w[k].max():.0f} degrees a second and makes people dizzy ({CALM_TURN:.0f} is calm)",
                         f"Give this turn {w[k].max() / CALM_TURN:.1f} times as long, or start it earlier with camera.Orbit", min(0.7, 0.3 + 0.4 * (w[k].max() / CALM_TURN - 1))))
    for x, y in spans(t, g > CALM_TRAVEL):
        k = (t >= x) & (t <= y)
        if y - x > 0.25:
            out.append(Fault(x, y, f"the camera rushes, {g[k].max():.1f} times the distance to its subject in a second ({CALM_TRAVEL:g} is calm)",
                             "Start the move earlier, bring the two subjects closer together, or use a wider lens", min(0.5, 0.2 + 0.3 * (g[k].max() / CALM_TRAVEL - 1))))
    for x, y in spans(t, (w < 0.8) & (g < 0.012) & (zoom < 0.25), 0.1):
        if y - x > 1.6:
            out.append(Fault(x, y, "the camera stands still", "Let it push in or circle very slowly", 0.2, False))
    e, a = (np.array([c[i] for c in cams], float) for i in (0, 1))
    v = (a - e) / np.linalg.norm(a - e, axis=1)[:, None]
    for x, y in spans(start + np.arange(len(v)) / fps, np.degrees(np.arcsin(v[:, 1])) > 22):
        if y - x > 0.4:
            out.append(Fault(x, y, "the camera looks up into empty sky", "Keep the subject or the ground in the picture", 0.6))
    return out


def views(cams, fps, start=0.0, stops=()):
    """[(from, to), ...]: how long the picture stays the same view of the same thing."""
    out, i = [], 0
    p = lambda c: (np.asarray(c[1], float), float(np.linalg.norm(np.subtract(c[1], c[0]))), np.subtract(c[1], c[0]))
    for j in range(1, len(cams) + 1):
        if j < len(cams) and j not in stops:
            (a, d, v), (b, k, w) = p(cams[i]), p(cams[j])
            size = d * tan(radians(cams[i][2]) / 2) / (k * tan(radians(cams[j][2]) / 2))
            turn = degrees(np.arccos(np.clip(v @ w / np.linalg.norm(v) / np.linalg.norm(w), -1, 1)))
            if np.linalg.norm(a - b) < 0.35 * d and 0.72 < size < 1.4 and turn < 25:
                continue
        out.append((start + i / fps, start + (j - 1) / fps))
        i = j
    return out


def share(cam, at, tall, aspect=9 / 16):
    """(share of the picture height, is its middle inside the picture) of a thing of this height standing around this point."""
    from stickman.render import look

    m = look(cam[0], cam[1])
    x, y, z = m[:3, :3] @ np.asarray(at, float) + m[:3, 3]
    if z > -0.1:
        return 0.0, False
    h = -z * tan(radians(cam[2]) / 2)
    return tall / (2 * h), abs(x) < h * aspect * 1.02 and abs(y) < h * 1.02


def persons(F):
    """{name: share of the picture height} of everyone whose middle is in the picture."""
    out = {}
    for c in F.cards:
        s, ok = share(F.cam, np.add(c.at, (0, c.size[1] * 0.45, 0)), c.size[1] * 0.8)
        if ok:
            out[c.name] = max(s, out.get(c.name, 0))
    return out


def told(mod, t, F):
    """Faults of what is spoken about but not shown, for one second."""
    P = persons(F)
    for a, b, what, *r in getattr(mod, "SHOW", ()):
        if a + 0.25 <= t < b:
            if isinstance(what, str):
                if P.get(what, 0) < 0.10:
                    yield (a, b, what), "is not in the picture" if what not in P else "is too small to notice"
            else:
                s, ok = share(F.cam, what(t) if callable(what) else what, 2 * r[0] if r else 2)
                if not ok or s < 0.12:
                    yield (a, b, "the place"), "is not in the picture" if not ok else "is too small to notice"


def matched(mod, kits, legs):
    """Faults of places that change by a match: the same person must stand in the same spot of both pictures."""
    from stickman.render import look

    def spots(kit, t):
        F, out = mod.frame(kit, t), {}
        for c in F.cards:
            s, ok = share(F.cam, np.add(c.at, (0, c.size[1] * 0.45, 0)), c.size[1] * 0.8)
            if ok and s > 0.15:
                m, h = look(F.cam[0], F.cam[1]), c.size[1] * 0.45  # someone in bed leans: his middle lies beside his feet
                p = m @ [*(np.asarray(c.at, float) + (0, h * np.cos(c.tilt), 0) - m[0, :3] * h * np.sin(c.tilt)), 1]
                h = -p[2] * tan(radians(F.cam[2]) / 2)
                out[c.name] = np.array((p[0] / h, p[1] / h, s * 2))
        return out
    for (_, old, *_), (at, new, kind, _) in zip(legs, legs[1:]):
        if kind != "match":
            yield Fault(at, at, "a dark panel passes the camera to change the place, which the owner does not like",
                        "Fly there with camera.Take, or match the same person in both pictures", 0.4)
        else:
            a, b = spots(kits.at(at, old)[0], at), spots(kits.at(at, new)[0], at)
            for k, (_, p, q, tall) in enumerate(x for x in getattr(mod, "SAME", ()) if abs(x[0] - at) < 0.02):  # a thing, such as a flame
                for out, kit, c in ((a, kits.at(at, old)[0], p), (b, kits.at(at, new)[0], q)):
                    cam = mod.frame(kit, at).cam
                    z = look(cam[0], cam[1]) @ [*c, 1]
                    h = -z[2] * tan(radians(cam[2]) / 2)
                    if h > 0:
                        out["thing", k] = np.array((z[0] / h, z[1] / h, tall / h))
            if not any(np.abs(a[k] - b[k]).max() < 0.16 for k in a.keys() & b.keys()):
                yield Fault(at, at, "one place fades into another and nothing in the two pictures matches, which people feel as a cut",
                            "Put the same person in the same spot and size in both pictures with camera.twin, or fly there", 0.6)


def empty(im):
    """Share of the picture without any detail: plain sky, plain wall, plain field."""
    g = np.asarray(im, float).mean(2)
    h, w = (x // 12 * 12 for x in g.shape)
    b = g[:h, :w].reshape(h // 12, 12, w // 12, 12)
    return float((b.std((1, 3)) < 3.0).mean())


def film(mod, start=0.0, end=None, fps=30, size=(144, 256)):
    """(faults, small pictures with their seconds)."""
    from stickman import film as f
    from stickman.render import ClipRenderer

    end = min(end or mod.SECONDS, mod.SECONDS)
    kits, legs = f.Kits(mod), f.legs(mod)
    ts = start + np.arange(int(round((end - start) * fps))) / fps
    stops = {int(np.ceil((at - start) * fps - 1e-6)) for at, *_ in legs[1:] if start < at < end}
    path = getattr(mod, "camera", None)
    if path and len(inspect.signature(path).parameters) == 1:
        path = lambda kit, t, one=path: one(t)
    R, cams, pics, faults, missing, fades, first = ClipRenderer(*size), [], [], [], {}, [], None
    for i, t in enumerate(ts):
        kit, _ = kits.at(t)
        look = i % (fps // 5) == 0
        F = f.scene(mod, kit, t) if look or path is None else None
        cams.append(tuple(F.cam if F else path(kit, t)[:3]))
        if not look:
            continue
        if F.fade > 0.02 and 0.5 < t < end - 1.2 or F.dissolve:
            fades.append(t)
        P = persons(F)
        if first is None and P and max(P.values()) > 0.10:
            first = t
        for k, why in told(mod, t, F):
            missing.setdefault((k, why), []).append(t)
        if i % (fps // 5 * 3) == 0:
            pics.append((t, np.frombuffer(R.frame(F, mod.world(kit, t)), "u1").reshape(size[1], size[0], 3)))
    faults += camera(cams, fps, start, stops)
    faults += matched(mod, kits, [x for x in legs if x[0] < end])
    faults += [Fault(x, y, "one picture fades into another, which people feel as a cut", "Fly there with camera.Take, or change the place with LEGS", 0.4) for x, y in spans(fades, [True] * len(fades), 0.3)]
    for ((a, b, who), why), x in missing.items():
        if len(x) * 0.2 > 0.35 * (b - a):
            faults.append(Fault(a, b, f"{who} is spoken about and {why}", "Aim the camera there when the word is spoken", 0.8))
    if start < 1:
        if first is None or first > 1.6:
            faults.append(Fault(0, first or min(end, 5), "nobody is seen in the opening", "Show a person at least a tenth of the picture tall in the first second", 0.8))
    faults += held(views(cams, fps, start, stops))
    dull = [empty(p) > 0.60 for _, p in pics]
    for x, y in spans([t for t, _ in pics], dull, 0.7):
        if y - x > 0.5:
            faults.append(Fault(x, y, "the picture is almost empty", "Lower the camera, or put the subject or something detailed into it", 0.4, False))
    if not getattr(mod, "SHOW", None):
        faults.append(Fault(start, end, "the film has no SHOW list, so nobody checked that things are seen when they are named", "Add one, see DIRECTING.md", 0.3, False))
    return sorted(faults, key=lambda x: x.at), pics


def held(v):
    """Views that stay too long."""
    for a, b in v:
        most = 3.5 if a < HOOK else 6.0
        if b - a > most:
            yield Fault(a, b, f"the same view stays for {b - a:.1f} s", f"Move on after {most:g} s: come closer, go round, or go to the next thing", 0.5 if a < HOOK else 0.2, a < HOOK and b - a > 5)


def rating(faults):
    """Out of ten, by what can be measured. The same kind of fault costs less each time it comes back."""
    seen, r = {}, 10.0
    for f in sorted(faults, key=lambda x: -x.cost):
        k = f.what.split(",")[0][:22]
        r -= f.cost * 0.5 ** seen.get(k, 0)
        seen[k] = seen.get(k, 0) + 1
    return max(0.0, round(r, 1))


def ready(faults):
    return rating(faults) >= PASS and not any(f.must for f in faults)


def report(faults, say=print):
    for f in faults:
        say(str(f))
    say(f"rating {rating(faults):.1f} of 10" + (": ready to render" if ready(faults) else f": repair it first; {PASS:g} and no line with REPAIR are needed"))


def sheet(pics, path, across=12):
    """All small pictures with their seconds, to judge the film by eye."""
    from PIL import Image, ImageDraw

    h, w = pics[0][1].shape[:2]
    s = Image.new("RGB", (w * across, (h + 14) * -(-len(pics) // across)), "white")
    d = ImageDraw.Draw(s)
    for i, (t, p) in enumerate(pics):
        x, y = w * (i % across), (h + 14) * (i // across)
        s.paste(Image.fromarray(p), (x, y + 14)); d.text((x + 4, y + 1), f"{t:.1f}", fill="black")
    s.save(path, quality=90)
