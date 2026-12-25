"""The director: a film is planned, and the plan is judged, before a single picture is drawn.

    python -m stickman.cinema.director draft beats.json plan.json     # chooses shots, cameras and joins for a script told in beats
    python -m stickman.cinema.director check plan.json                # faults with time, cause and correction; exit 1 if any is left
    python -m stickman.cinema.director fix   plan.json plan2.json     # corrects what can be calculated, lists the rest
    python -m stickman.cinema.director film  film1 [plan.json]        # the same eye on the finished film module: real cameras, bodies and hands

A plan is plain JSON (see DIRECTOR.md). Metres, y up, seconds. Everything here is arithmetic: no picture, no graphics card, no language model.
In a film module: cam = Plan(json).camera(T) -> (eye, at, fov), and state = Plan(json).state(T).
"""
import json, re, sys
from copy import deepcopy
from math import radians, degrees, tan, sin, cos, hypot, atan2
import numpy as np

A = lambda v: np.array(v, float)
TALL_ = 1.80                                # a grown person of the rig from sole to hair; a child has "tall": 1.4
# how much of the frame's height a size shows, in heights of the person
SPAN = dict(ecu=.45, cu=.68, mcu=.85, ms=1.05, mls=1.25, fs=1.45, ws=2.3, ews=4.5)
ORDER = list(SPAN)
JOINS = dict(start="the film begins", flow="one camera goes on without a cut", cut="on an action, a look or a line", match="same shape or movement on both sides", sound="the next place is heard first", dip="through black: time passes", dissolve="time passes; nobody stands still in both pictures")
SMALL_TALK = {"cinematic", "dynamic", "nice", "cool", "interesting", "variety", "energy", "epic", "dramatic", "beautiful", "movement", "smooth"}
LIMIT = dict(pan=28.0, go=1.3, jerk=2.2, clear=.25, person=.45, head=.02, room=.38, low=.76, short=1.2, long=6.5, react=2.5, hook=1.0, walk=2.2, run=6.0, arm=.75, zooms=2, axis=8.0)
def ramp(u, d, soft=.35):
    """How far somebody is on his way: he gathers speed, goes evenly, and slows down. d: seconds of the whole way."""
    a = min(.4, soft / max(d, 1e-6)); v = 1 / (1 - a); return v * u * u / (2 * a) if u < a else 1 - v * (1 - u) ** 2 / (2 * a) if u > 1 - a else v * (u - a / 2)


ss = lambda u: (lambda u: u * u * u * (u * (6 * u - 15) + 10))(min(1.0, max(0.0, u)))
near = lambda a, b: a + (b - a + 180) % 360 - 180


# ==== looking through a camera
def view(eye, at):
    f = A(at) - A(eye); f /= max(np.linalg.norm(f), 1e-9); r = np.cross(f, (0, 1, 0)); r /= max(np.linalg.norm(r), 1e-9); return r, np.cross(r, f), f


def see(cam, p, asp):
    """Where a point is on the picture: x and y from 0 to 1 (y downwards), and how far away. Behind the camera the distance is negative."""
    eye, at, fov = cam; r, u, f = view(eye, at); d = A(p) - A(eye); z = float(d @ f); t = tan(radians(fov) / 2) * max(z, 1e-6); return .5 + float(d @ r) / (2 * t * asp), .5 - float(d @ u) / (2 * t), z


def crosses(a, b, box):
    """Does the line from a to b go through the box [x0, x1, y0, y1, z0, z1]?"""
    a, b = A(a), A(b); lo, hi = 0.0, 1.0
    for k in range(3):
        d = b[k] - a[k]; x0, x1 = box[2 * k], box[2 * k + 1]
        if abs(d) < 1e-9:
            if not x0 <= a[k] <= x1: return False
            continue
        p, q = sorted(((x0 - a[k]) / d, (x1 - a[k]) / d)); lo, hi = max(lo, p), min(hi, q)
        if lo > hi: return False
    return True


def gap(p, box): return float(np.linalg.norm([max(box[2 * k] - p[k], 0, p[k] - box[2 * k + 1]) for k in range(3)]))
def fault(t, shot, kind, problem, cause, fix, auto="", to=None): return dict(t=round(float(t), 2), to=round(float(to if to is not None else t), 2), shot=shot, kind=kind, problem=problem, cause=cause, fix=fix, auto=auto)


class Plan:
    def __init__(s, d):
        s.d = d if isinstance(d, dict) else json.loads(open(d, encoding="utf-8").read()); m = s.d
        s.asp = {"9:16": 9 / 16, "16:9": 16 / 9, "1:1": 1.0}[m.get("aspect", "16:9")]; s.shots = m["shots"]; s.beats = m["beats"]; s.end = s.shots[-1]["to"]; s.places = m["places"]; s.people = m["people"]; s.props = m.get("props", {})
        s.events = sorted(m.get("events", []), key=lambda e: e["t"]); s.captions = m.get("captions", []); s.sounds = m.get("sounds", []); s.C = {}; s.moved = []

    # ---- who and what is where: everything follows from the events, nothing is remembered elsewhere
    def tall(s, w): return s.people[w].get("tall", TALL_)
    def state(s, t, before=None):
        """The world at one moment: {who: {place, at, face, wears, holds, does, low}}, {what: {place, at, by, is}}, hour by place. before: only the events ahead of that one."""
        P = {w: dict(place=p.get("place"), at=list(p.get("at", (0, 0, 0))), face=p.get("face", 90), wears=p.get("wears", "same"), holds=[], does="stand", low=p.get("low", 1.0), speed=0.0) for w, p in s.people.items()}
        Q = {w: dict(place=p.get("place"), at=list(p.get("at", (0, 0, 0))), by=p.get("by"), **{"is": p.get("is")}) for w, p in s.props.items()}; H = {k: v.get("hour", 12) for k, v in s.places.items()}
        for w, q in Q.items():
            if q["by"]: P[q["by"]]["holds"].append(w)
        for n, e in enumerate(s.events):
            if e["t"] > t + 1e-9 or n == before: break
            w, k, x = e.get("who"), e["do"], e.get("what"); u = min(1.0, (t - e["t"]) / max(e.get("dur", 0), 1e-6))
            if k == "time": H[e["place"]] = e["hour"]
            elif w in P:
                p = P[w]; p["does"] = k if u < 1 else {"sit": "sit", "lie": "lie"}.get(k, "sit" if p["does"] == "sit" and k not in ("stand", "walk", "run") else "stand" if k in ("stand", "walk", "run", "enter", "appear") else p["does"])
                if k in ("walk", "run"):
                    a, b = A(p["at"]), A(e["to"]); p["at"] = list(a + (b - a) * ramp(u, e.get("dur", 0))); p["speed"] = float(np.linalg.norm(b - a)) / max(e.get("dur", 0), 1e-6) if u < 1 else 0.0; p["face"] = degrees(atan2(b[2] - a[2], b[0] - a[0])) if np.linalg.norm(b - a) > .05 else p["face"]
                elif k in ("enter", "appear"): p["place"] = e["place"]; p["at"] = list(e.get("at", p["at"])); p["low"] = e.get("low", 1.0)
                elif k == "exit": p["place"] = None
                elif k in ("sit", "lie", "stand"): p["low"] = e.get("low", dict(sit=.80, lie=.35, stand=1.0)[k])
                elif k == "wear": p["wears"] = e["wears"]
                if "face" in e: p["face"] = e["face"]
                if x in Q and k in ("grasp", "take"): Q[x]["by"] = w; x in p["holds"] or p["holds"].append(x)
                if x in Q and k in ("release", "put", "give"):
                    if x in p["holds"]: p["holds"].remove(x)
                    Q[x]["by"] = e.get("to_who"); e.get("to_who") and P[e["to_who"]]["holds"].append(x)
                    if "at" in e: Q[x]["at"] = list(e["at"])
                if x in Q and k in ("operate", "open", "close", "turn") and "is" in e: Q[x]["is"] = e["is"]
            if k == "set" and x in Q: Q[x].update({q: e[q] for q in ("place", "at", "is", "by") if q in e})
        for x, q in Q.items():
            if q["by"] and s.props[x].get("moves", True): q["place"] = P[q["by"]]["place"]; q["at"] = list(A(P[q["by"]]["at"]) + (0, .55 * s.tall(q["by"]), 0))
        return dict(people=P, props=Q, hour=H)

    def shot(s, t): return next((q for q in s.shots if q["from"] <= t < q["to"]), s.shots[-1])
    def body(s, w, p): h = s.tall(w) * p["low"]; a = A(p["at"]); return a + (0, h, 0), a + (0, h - .36 * s.tall(w), 0), a    # hair, chin, soles
    def marks(s, on, t, size):
        """The points that must be in the picture for this size: heads always, hands and feet when the size shows them."""
        S = s.state(t); o = []
        for w in on:
            if w in S["people"]: p = S["people"][w]; top, chin, foot = s.body(w, p); h = s.tall(w) * p["low"]; low = max(0.0, h - SPAN[size] * s.tall(w) * .92); cheek = A((.20 * s.tall(w), 0, 0)); o += [top, chin, foot + (0, low, 0), (top + chin) / 2 + cheek, (top + chin) / 2 - cheek]
            else: q, r = S["props"][w], s.props[w].get("size", .3) / 2; o += [A(q["at"]) + v for v in ((0, r, 0), (0, -r, 0), (r, 0, 0), (-r, 0, 0))]
        return o

    # ---- the camera is spoken of as on a set; where it stands is calculated
    def stand(s, k, sh):
        """k: {t, on: [who or what], size, angle: degrees from the front (+z), + to the right, up: metres above the eyes, x: where they are in the frame, fov} or {eye, at, fov}, or
        {beside: who, off: [x, y, z], aim: [x, y, z], fov}: it goes along with him, softly, and never stops at a key."""
        if "eye" in k: return A(k["eye"]), A(k["at"]), float(k.get("fov", 40))
        t, size, fov = k["t"], k.get("size", "ms"), float(k.get("fov", 40)); M = np.array(s.marks(k["on"], t, size)); a = radians(k.get("angle", 0)); who = [w for w in k["on"] if w in s.people]; ref = max([s.tall(w) for w in who] or [s.props[k["on"][0]].get("size", .3) * 1.6]); T = tan(radians(fov) / 2)
        span = SPAN[size] * ref; span = max(span, (.40 * ref if who else ref * .7) * 1.25 / s.asp if ref else span); c = (M.max(0) + M.min(0)) / 2; d = span / (2 * T); lo = LIMIT["low"] - .02; tilt = k.get("up", 0.0)
        S = s.state(t)["people"]; level = np.mean([s.body(w, S[w])[1][1] + .10 * s.tall(w) for w in who]) if who else c[1]; level = level if size != "ews" else level + .6   # the camera stands at the height of the eyes
        for _ in range(60):
            eye = A((c[0] + sin(a) * d, level + tilt, c[2] + cos(a) * d)); at = c.copy()
            for _ in range(7):   # heads near the upper third, everything above the captions, the subject where x says
                r, u, f = view(eye, at); q = np.array([see((eye, at, fov), p, s.asp) for p in M]); wide, high = np.ptp(q[:, 0]), np.ptp(q[:, 1]); top = max(.09, min(.20 if len(who) < 2 else .32, (lo - high) * .5)); dx, dy = (q[:, 0].max() + q[:, 0].min()) / 2 - k.get("x", .5), q[:, 1].min() - top; dy = dy if who else (q[:, 1].max() + q[:, 1].min()) / 2 - .45; m = r * dx * 2 * T * d * s.asp; eye = eye + m; at = at + m - u * dy * 2 * T * d
            q = np.array([see((eye, at, fov), p, s.asp) for p in M]); 
            if q[:, 0].min() > .06 and q[:, 0].max() < .94 and (size in ("ecu", "cu", "mcu", "ms") and len(who) == 1 or q[:, 1].max() < lo): break
            d *= 1.05
        return eye, at, fov

    def keys(s, sh):
        i = id(sh)
        if i not in s.C:
            fixed = lambda c: lambda t: c
            s.C[i] = [(k["t"], s.along(k) if "beside" in k else fixed(s.stand(k, sh))) for k in sorted(sh["camera"], key=lambda k: k["t"])]
        return s.C[i]
    def along(s, k):
        """The place of somebody, averaged over about a second, so the camera feels his steps less than he does."""
        o, m, fov = A(k["off"]), A(k["aim"]), float(k.get("fov", 40)); memo = {}; w = np.hanning(15)[1:-1]; w /= w.sum()
        def at(q):
            if q not in memo: memo[q] = A(s.state(q)["people"][k["beside"]]["at"])
            return memo[q]
        def f(t):
            i = s.shots.index(s.shot(t)); j = i; pl = s.shots[i]["place"]
            while i and s.shots[i - 1]["place"] == pl: i -= 1
            while j + 1 < len(s.shots) and s.shots[j + 1]["place"] == pl: j += 1
            lo, hi = s.shots[i]["from"], s.shots[j]["to"] - .01; Q = [at(round(min(hi, max(lo, t + d)), 2)) for d in np.linspace(-.8, .8, 13)]   # only as long as he is in this place
            b = (np.array(Q) * w[:, None]).sum(0); return b + o, b + m, fov
        return f
    def camera(s, t, sh=None):
        sh = sh or s.shot(t); K = s.keys(sh)
        if t <= K[0][0]: return K[0][1](t)
        for a, b in zip(K, K[1:]):
            if t < b[0]: u = ss((t - a[0]) / (b[0] - a[0])); p, q = a[1](t), b[1](t); return p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u, p[2] + (q[2] - p[2]) * u
        return K[-1][1](t)
    def seen(s, t, w, cam=None):
        """(share of the picture's height, in frame, what hides it) of a person's head or a thing."""
        cam = cam or s.camera(t); S = s.state(t); pl = s.shot(t)["place"]
        if w in S["people"]: p = S["people"][w]; ok = p["place"] == pl; a, b, _ = s.body(w, p)
        elif w in S["props"]: q = S["props"][w]; ok = q["place"] == pl; r = s.props[w].get("size", .3) / 2; a, b = A(q["at"]) + (0, r, 0), A(q["at"]) - (0, r, 0)
        else: return 0.0, False, "nobody planned it"
        if not ok: return 0.0, False, "it is not in this place"
        p, q = see(cam, a, s.asp), see(cam, b, s.asp); inside = min(p[2], q[2]) > .05 and -.02 < (p[0] + q[0]) / 2 < 1.02 and -.02 < (p[1] + q[1]) / 2 < 1.02
        hid = next((n for n, x in s.places[pl].get("solids", {}).items() if crosses(cam[0], (a + b) / 2, [x[0] + .02, x[1] - .02, x[2] + .02, x[3] - .02, x[4] + .02, x[5] - .02]) and n != w and gap((a + b) / 2, x) > .02), "")
        return abs(q[1] - p[1]), inside, hid


# ==== the critic
def check(plan):
    s = plan if isinstance(plan, Plan) else Plan(plan); out = []; add = lambda *a, **k: out.append(fault(*a, **k)); m = s.d; st = m.get("style", {}); L = {**LIMIT, **st.get("limits", {})}; beats = {b["id"]: b for b in s.beats}
    # ---- the story
    order = [b["id"] for b in s.beats]; told = {b for q in s.shots for b in q.get("beats", [])}
    for i, b in enumerate(s.beats):
        w = b.get("because")
        if i and not w: add(b["from"], "", "no cause", f"beat {b['id']} follows from nothing", "the story says 'and then' instead of 'therefore' or 'but'", "name the earlier beat that brings it about, or drop it")
        elif w and (w not in order or order.index(w) >= i): add(b["from"], "", "no cause", f"beat {b['id']} is caused by {w}, which comes later or is missing", "order of beats", f"move {w} before {b['id']}")
        if b["id"] not in told: add(b["from"], "", "beat not shown", f"no shot tells beat {b['id']}", "the plan forgot it", "give it a shot")
        for k in ("see", "feel"):
            if not b.get(k): add(b["from"], "", "beat unclear", f"beat {b['id']} does not say what the audience should {k}", "missing in the plan", f"write '{k}'")
        # a viewer without sound: at least one thing of this beat happens in sight
        E = [e for e in s.events if b["from"] - .3 <= e["t"] < b["to"] and e.get("who") and e["do"] not in ("appear", "wear")]
        if not any(s.seen(e["t"] + min(.5, e.get("dur", .5)) * .6, e["who"])[1] or e.get("what") and s.seen(e["t"] + .1, e["what"])[1] for e in E) and not any(r.get("thing") and b["from"] - .05 <= r["shown"] < b["to"] and s.seen(r["shown"] + .1, r["thing"])[1] for r in m.get("secrets", [])): add(b["from"], s.shot(b["from"])["id"], "only told", f"with the sound off beat {b['id']} cannot be understood", "nothing that belongs to it happens in the picture", "show the action, the thing or the face the words speak of", to=b["to"])
    first = next((e for e in s.events if e.get("who") and e["do"] not in ("appear", "wear", "lie", "sit") and s.seen(e["t"] + .15, e["who"], None)[1] | (bool(e.get("what")) and s.seen(e["t"] + .15, e["what"])[1])), None)
    if first is None or first["t"] > L["hook"]: add(0, s.shots[0]["id"], "late hook", f"nothing happens before {first['t'] if first else s.end:.1f} s", "the film opens on a place, not on an action", "begin inside the opening action", to=first["t"] if first else 3)
    q = m.get("question")
    if not q: add(0, "", "no question", "the opening asks nothing", "no reason to go on watching", "write question: {ask, asked, answered}: what does the viewer want to know, and when is it answered?")
    else:
        if q["asked"] > 4: add(q["asked"], "", "late question", f"the question comes at {q['asked']:.1f} s", "the viewer decides in the first seconds", "ask it, by picture or word, within 4 s")
        if q["answered"] < s.end * .5: add(q["answered"], "", "answer too early", "the film is over before its middle", "order of reveals", "hold the answer back, or open a second question")
    for r in m.get("secrets", []):
        shown = r["shown"]
        for c in s.captions:
            if any(w in c["text"] for w in r["words"]) and c["from"] < shown - .05: add(c["from"], s.shot(c["from"])["id"], "told too early", f"the caption gives away “{r['what']}” {shown - c['from']:.1f} s before the picture shows it", "caption starts before the reveal", f"start the caption at {shown + .1:.1f} s or show it sooner", "caption", to=c["to"])
        k = [w for w in (r.get("by"), r.get("thing")) if w]
        for w in k:
            v = s.seen(shown + .3, w)
            if not v[1] or v[2] or v[0] < .04: add(shown, s.shot(shown)["id"], "reveal not visible", f"{w} should reveal “{r['what']}” but is {'hidden by ' + v[2] if v[2] else 'too small' if v[1] else 'outside the picture'}", "camera of this shot", f"put {w} in the frame", "camera")
        if not any(shown - .2 <= e["t"] <= shown + L["react"] and e["do"] in ("react", "look", "gasp", "smile", "cry") and s.seen(e["t"] + .3, e["who"])[1] for e in s.events): add(shown, s.shot(shown)["id"], "no reaction", f"nobody reacts to “{r['what']}”", "the viewer learns from a face what it means", f"within {L['react']} s show somebody's reaction", to=shown + L["react"])
    # ---- shots, rhythm and joins
    H, joins, zoom, last = [], [], 0, None
    for i, q in enumerate(s.shots):
        a, b, n = q["from"], q["to"], q["id"]; prev = s.shots[i - 1] if i else None; why = q.get("why", ""); d = b - a; flow = q.get("join", "cut") == "flow"
        if prev and abs(prev["to"] - a) > .02: add(a, n, "gap", f"{a - prev['to']:+.2f} s between {prev['id']} and {n}", "times do not meet", "let one end where the next begins", "time")
        words = set(re.findall(r"[a-z]+", why.lower()))
        if len(why.split()) < 4 or any(ord(c) > 2000 for c in why) is False and len(words - SMALL_TALK) < 4: add(a, n, "no reason", f"why: “{why}” is no reason", "a camera moves or a cut comes because of the story", "say what the viewer learns or feels by it")
        if not q.get("beats"): add(a, n, "no reason", "the shot tells no beat", "it is decoration", "drop it or give it a beat")
        if d < L["short"]: add(a, n, "too short", f"{d:.1f} s", "nobody can read it", "at least 1.2 s", to=b)
        if d > st.get("long", L["long"]) and not q.get("hold") and not st.get("one_take"): add(a, n, "too long", f"{d:.1f} s without a new reason to look", "Shorts viewers leave", "divide it, or write hold: why it must last", to=b)
        j = q.get("join", "cut" if i else "start"); joins.append(j)
        if j not in JOINS or j == "start" and i: add(a, n, "effect", f"join “{j}” is an effect, not a join", "flash, whip, zoom, shake and crossfade say nothing", "use " + ", ".join(k for k in JOINS if k != "start"))
        if i and j != "flow" and len(q.get("join_why", "").split()) < 3: add(a, n, "no reason", f"the {j} to {n} has no reason", "a cut needs an action, a look, a line or time that passes", "write join_why")
        if st.get("one_take") and i and j not in ("flow",): add(a, n, "cut in one take", f"{j} at {a:.1f} s", "the chosen style has no cuts", "join by a camera move")
        if i > 2 and j != "flow" and joins[-3:] == [j] * 3 and j != "cut": add(a, n, "same join again", f"three times {j} in a row", "a habit, not a decision", "join by what happens in the story")
        if d > 0 and len(H) > 2 and all(abs(x - d) < .2 for x in H[-3:]): add(a, n, "even rhythm", "four shots of the same length", "metronome cutting", "hold the strong moment longer, shorten the others")
        H.append(d); S0, S1 = s.state(a - 1e-3) if i else None, s.state(a)
        if prev:
            other = prev["place"] != q["place"]; jump = abs(S1["hour"][q["place"]] - S0["hour"][prev["place"]]) > .4
            if (other or jump) and not q.get("cue"): add(a, n, "jump in place or time", f"{prev['place']} {S0['hour'][prev['place']]:g}h → {q['place']} {S1['hour'][q['place']]:g}h without a sign", "the viewer does not know where or when he is", "write cue: light, sound, title or a thing that tells it")
            if (other or jump) and j == "flow": add(a, n, "jump in place or time", "a camera cannot flow into another place or hour", "join", "use match, sound or dip", "join")
            if j == "dissolve" and set(prev["sees"]) & set(q["sees"]) & set(s.people): add(a, n, "ghosts", "a dissolve lays the same people over themselves", "two pictures of one person", "use match, dip or cut", "join")
        # ---- the camera, ten times a second
        T = np.arange(a, b - .02, .1); C = [s.camera(t, q) for t in T]; E, At = np.array([c[0] for c in C]), np.array([c[1] for c in C]); F = np.array([view(*c[:2])[2] for c in C]); solids = s.places[q["place"]].get("solids", {}); used = set()
        def once(k, t, *x, **y):
            if k not in used: used.add(k); add(t, n, k, *x, **y)
        for t, c in zip(T, C):
            for k, x in solids.items():
                g = gap(c[0], x)
                if g == 0: once("camera in a wall", t, f"the camera is inside {k}", "calculated or typed position", "stand on the free side", "camera")
                elif g < L["clear"]: once("camera too near", t, f"{g:.2f} m from {k}", "no room for a camera", "keep .25 m", "camera")
            S = s.state(t)
            for w, p in S["people"].items():
                if p["place"] != q["place"]: continue
                top, chin, foot = s.body(w, p); dist = hypot(c[0][0] - foot[0], c[0][2] - foot[2])
                if dist < L["person"] and c[0][1] < top[1] + .15: once("camera in a person", t, f"{dist:.2f} m from {w}", "the path goes through them", "pass beside or above", "camera")
            for w in q["sees"]:
                size, inside, hid = s.seen(t, w, c); leaves = any(e.get("who") == w and e["do"] in ("exit", "walk", "run", "enter", "appear") and e["t"] - .3 <= t <= e["t"] + e.get("dur", 0) + .3 for e in s.events); late = q.get("later", {}).get(w, a)
                if t < late or t > q.get("until", {}).get(w, b): continue
                if (w in s.people or w in s.props) and (S["people"].get(w) or S["props"].get(w))["place"] != q["place"]: once("not there", t, f"{w} should be seen but is in {(S['people'].get(w) or S['props'].get(w))['place']}", "no event brings it here", f"let {w} enter in sight, or leave it out", to=b); continue
                if hid: once("hidden", t, f"{hid} stands before {w}", "camera angle", "move the camera or the thing", "camera")
                elif not inside and not leaves: once("out of the picture", t, f"{w} is not in the frame", "framing", "wider, or follow", "camera")
                elif w in s.people and not leaves:
                    top, chin, _ = s.body(w, S["people"][w]); y, z = see(c, top, s.asp), see(c, chin, s.asp)
                    side = view(*c[:2])[0] * .17 * s.tall(w); mid_ = (top + chin) / 2; xs = [see(c, mid_ + k * side, s.asp)[0] for k in (-1, 1)]
                    if min(xs) < -.01 or max(xs) > 1.01: once("cut by the edge", t, f"the head of {w} is cut at the side of the picture", "framing", "wider, or leave this person out of sees", "camera")
                    if w == q["sees"][0]:
                        if y[1] < -L["head"] and q.get("size") not in ("ecu", "insert"): once("head cut off", t, f"{w} reaches {-y[1]:.2f} above the picture", "framing", "leave a little room over the hair", "camera")
                        if y[1] > L["room"] and len(q["sees"]) == 1 and S["people"][w]["low"] > .5 and q.get("size") in ("cu", "mcu", "ms"): once("empty over the head", t, f"{y[1]:.0%} of the picture is above {w}", "framing", "come lower or nearer", "camera")
                    if any(k["from"] <= t < k["to"] for k in s.captions) and z[1] > L["low"] and y[1] < .92 and 0 < y[0] < 1: once("caption on a face", t, f"the caption lies on {w}", "the face is low in the picture", "raise the face or the caption", "camera")
                if w == q["sees"][0] and inside and size < (.04 if w in s.props else .06): once("too small", t, f"{w} fills {size:.0%} of the height", "the shot is wider than its purpose", "come nearer", "camera")
        if len(T) > 3:
            pan = np.degrees(np.arccos(np.clip((F[1:] * F[:-1]).sum(1), -1, 1))) / .1; go = np.linalg.norm(np.diff(E, axis=0), axis=1) / .1; follow = max((s.state(t)["people"][w]["speed"] for t in T for w in q["sees"] if w in s.people), default=0); jerk = np.abs(np.diff(go)).max() / .1 if len(go) > 1 else 0; k = int(pan.argmax())
            if pan.max() > L["pan"]: add(T[k], n, "dizzy", f"the camera turns {pan.max():.0f}° a second", "too far in too little time", f"at most {L['pan']:.0f}°: longer or shorter move", "slower")
            if go.max() > L["go"] + follow: add(T[int(go.argmax())], n, "camera too fast", f"{go.max():.1f} m a second", "too far in too little time", "longer or shorter move", "slower")
            elif jerk > L["jerk"] + follow * 2: add(T[int(np.abs(np.diff(go)).argmax())], n, "camera jolts", f"speed changes by {jerk:.1f} m/s²", "keys too close", "fewer keys, soft starts", "slower")
            known = q["sees"][0] in s.people or q["sees"][0] in s.props; sub = np.array([np.mean(s.marks(q["sees"][:1], t, "ms"), 0) if known else At[0] for t in T]); to = sub - E; to /= np.maximum(np.linalg.norm(to, axis=1, keepdims=True), 1e-6); r = -np.r_[0, np.cumsum((np.diff(E, axis=0) * to[:-1]).sum(1))]; z = np.sign(np.diff(r)[np.abs(np.diff(r)) > .012]); moves = abs(r[-1] - r[0]) > .25
            if len(z) and (np.diff(z) != 0).any() and moves: add(a, n, "in and out", "the camera comes and goes in one shot", "it cannot decide", "one direction for one thought")
            kind = "in" if r[-1] < r[0] - .25 else "out" if r[-1] > r[0] + .25 else "side" if go.max() > .12 else "still"; q["_move"] = kind; zoom += kind == "in"
            if kind == "in" and zoom > st.get("zooms", max(L["zooms"], round(s.end / 25))): add(a, n, "too many moves in", f"push-in number {zoom}", "a push is an exclamation mark", "hold still, or go beside the action")
            if prev and not flow and prev.get("_move") == kind != "still" and i > 1 and s.shots[i - 2].get("_move") == kind: add(a, n, "same move again", f"three times “{kind}”", "a habit", "a camera that stands still is a choice too")
            if q.get("moves") == "still" and kind != "still": add(a, n, "drifts", "planned to stand still, but moves", "camera keys", "one key")
        c0 = C[0]
        if last and prev["place"] == q["place"] and i:
            c1 = s.camera(a - 1e-3, prev); common = [w for w in q["sees"] if w in prev["sees"] and w in s.people]; S = s.state(a)
            if flow and (np.linalg.norm(c0[0] - c1[0]) > .12 or abs(c0[2] - c1[2]) > 1.5 or degrees(np.arccos(np.clip(view(*c0[:2])[2] @ view(*c1[:2])[2], -1, 1))) > 3): add(a, n, "broken flow", f"the camera leaps {np.linalg.norm(c0[0] - c1[0]):.2f} m", "a flowing join must begin where the last shot ends", "begin with the last camera", "flow")
            if not flow and common:
                w = common[0]; x = A(S["people"][w]["at"]); a0, a1 = (degrees(atan2(c[0][0] - x[0], c[0][2] - x[2])) for c in (c1, c0)); r0, r1 = (np.linalg.norm(c[0] - x) * tan(radians(c[2]) / 2) for c in (c1, c0))
                if abs(near(a0, a1) - a0) < 25 and max(r0, r1) / min(r0, r1) < 1.45 and j == "cut": add(a, n, "jump cut", f"nearly the same picture of {w} twice ({abs(near(a0, a1) - a0):.0f}°, size x{max(r0, r1) / min(r0, r1):.2f})", "too little changes at the cut", "change the angle by 30° or the size by a step", "camera")
            pair = [w for w in S["people"] if w in q["sees"] and w in prev["sees"] and S["people"][w]["place"] == q["place"]]
            if len(pair) >= 2 and not flow:
                p0, p1 = (A(S["people"][w]["at"])[[0, 2]] for w in pair[:2]); side = lambda c: float(np.cross(np.r_[p1 - p0, 0], np.r_[c[0][[0, 2]] - p0, 0])[2]) / max(np.linalg.norm(p1 - p0), 1e-6)
                if np.linalg.norm(p1 - p0) > .3 and side(c0) * side(c1) < 0 and min(abs(side(c0)), abs(side(c1))) > .15 and q.get("join") != "match": add(a, n, "crosses the line", f"{pair[0]} and {pair[1]} change sides", "the camera went to the other side of the line between them", "stay on one side, or cross it in a visible move", "side")
        last = (C[-1], q["sees"]) if len(C) else last
        for w in q["sees"]:
            if w not in s.people and w not in s.props: add(a, n, "unknown", f"{w} is in no list", "typing or a thing that was never planned", "add it to people or props")
    # ---- what people and things do
    for i, e in enumerate(s.events):
        t, k, w, x = e["t"], e["do"], e.get("who"), e.get("what"); S = s.state(t, before=i); n = s.shot(t)["id"]; P, Q = S["people"], S["props"]; pl = s.shot(t)["place"]
        if w and w not in P or x and x not in Q and x not in P: add(t, n, "unknown", f"{w or ''} {k} {x or ''}: not planned", "missing in people or props", "add it"); continue
        if k in ("walk", "run"):
            v = np.linalg.norm(A(e["to"]) - A(P[w]["at"])) / max(e.get("dur", 0), 1e-3)
            if v > L["run" if k == "run" else "walk"]: add(t, n, "teleport", f"{w} would {k} {v:.1f} m a second", "too far for the time", f"give it {np.linalg.norm(A(e['to']) - A(P[w]['at'])) / (1.3 if k == 'walk' else 3.5):.1f} s, or start nearer", to=t + e.get("dur", 0))
        if k == "appear" and t > .05:
            cut = [q for q in s.shots if abs(q["from"] - t) < .06 and q.get("join") != "flow" and s.shots.index(q)]; there = P[w]["place"]
            if e["place"] == pl and not cut: add(t, n, "comes from nowhere", f"{w} is suddenly there", "no way in is shown", "let them enter through a door or from the edge of the picture")
            elif cut and there == e["place"] and np.linalg.norm(A(e.get("at", P[w]["at"])) - A(P[w]["at"])) > .3 and not cut[0].get("cue"): add(t, n, "teleport", f"{w} stands somewhere else after the cut", "position not kept", "keep the place, show the way, or let time pass with a cue")
        if k == "wear" and not any(abs(q["from"] - t) < .06 and q.get("cue") for q in s.shots): add(t, n, "clothes change", f"{w} wears something else without time passing", "wardrobe", "change clothes only where time passes")
        if x in Q:
            f = next((z for z in reversed(s.events[:i]) if z.get("who") == w and z.get("what") == x and z["do"] == "reach"), None)
            if k in ("grasp", "take"):
                if Q[x]["by"] not in (None, w): add(t, n, "two owners", f"{w} takes {x}, but {Q[x]['by']} holds it", "ownership", "let it be given first")
                if not f or not 0 < t - f["t"] < 2.5: add(t, n, "no reach", f"{w} has {x} without reaching for it", "the hand is not shown on its way", "reach .4 to .8 s before", "reach")
                if Q[x]["place"] != P[w]["place"]: add(t, n, "impossible", f"{x} is in {Q[x]['place']}, {w} in {P[w]['place']}", "scene state", "bring it there first")
                elif s.props[x].get("at") or Q[x].get("at"):
                    d = A(Q[x]["at"]) - (A(P[w]["at"]) + (0, .64 * s.tall(w) * P[w]["low"], 0)); far = np.linalg.norm(d) - e.get("lean", .12); most = L["arm"] * s.tall(w) / TALL_
                    if far > most: add(t, n, "too far to touch", f"{x} is {far:.2f} m from the shoulder of {w}, the arm has {most:.2f}", "positions", "step nearer or put the thing lower")
            if k in ("operate", "open", "close", "turn", "lift", "pour") and Q[x]["by"] != w: add(t, n, "moves by itself", f"{x} moves and {w} does not hold it", "no grasp before it", "reach, grasp, then move", "reach")
            if k in ("grasp", "operate", "open", "turn", "give") and not (lambda v: v[1] and not v[2])(s.seen(t + min(.3, e.get("dur", .3)), x)) and pl == P[w]["place"] and not e.get("offscreen"): add(t, n, "action not seen", f"{w} {k} {x} outside the picture", "camera", "show hand and thing together", "camera")
        if k == "set" and x in Q and t > .05:
            v = s.seen(t, x)
            if v[1] and not any(abs(q["from"] - t) < .06 and q.get("join") != "flow" for q in s.shots): add(t, n, "comes from nowhere", f"{x} changes in sight with no hand on it", "scene state", "let somebody do it, or do it at a cut where time passes")
        if k in ("say", "react", "gasp") and w in P:
            for o in s.shot(t)["sees"]:
                if o in P and o != w and P[o]["place"] == pl and P[o]["does"] != "lie" and not any(z.get("who") == o and abs(z["t"] - t) < 2.5 for z in s.events): add(t, n, "frozen listener", f"{o} does nothing while {w} {k}s", "two people live in one moment", f"give {o} a look, a breath or a turn, .3 to .8 s later")
    # ---- captions and sound
    if s.captions:
        from stickman.cinema import qa
        for t, k, x in qa.caption_text([(c["from"], c["to"], c["text"]) for c in s.captions]): add(t, s.shot(t)["id"], "caption", f"{k}: {x}", "text or time", "correct it", "digits" if "digits" in k else "read" if "short" in k else "")
        for c in s.captions:
            if c.get("said") and abs(c["said"] - c["from"]) > .35: add(c["from"], s.shot(c["from"])["id"], "caption", f"starts {c['from'] - c['said']:+.2f} s from the voice: {c['text']}", "timing", "start with the voice", "said")
    loud = {"open", "close", "knock", "put", "pour", "run", "gasp"}
    for e in s.events:
        if (e.get("sound") or e["do"] in loud) and not e.get("silent") and not any(abs(q["t"] - e["t"]) < .20 for q in s.sounds) and e["t"] < s.end: add(e["t"], s.shot(e["t"])["id"], "silent action", f"{e.get('who', '')} {e['do']} {e.get('what', '')} makes no sound", "sound list", f"add a sound at {e['t']:.2f} s", "sound")
    if m.get("loop"):
        c0, c1 = s.camera(0, s.shots[0]), s.camera(s.end - .05, s.shots[-1])
        if s.shots[0]["place"] != s.shots[-1]["place"] or np.linalg.norm(c0[0] - c1[0]) > .6: add(s.end, s.shots[-1]["id"], "loop does not close", "the last picture does not lead into the first", "planned as a loop", "end on the camera of the opening")
    for q in s.shots: q.pop("_move", None)
    return sorted(out, key=lambda f: (f["t"], f["kind"]))


# ==== corrections that can be calculated
def fix(d, rounds=6):
    """Corrects what arithmetic can correct, looks again, and keeps a change only when the film has fewer faults. Returns the plan, what changed, and what is left."""
    d = deepcopy(d); log = []; F = check(d); BN = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯"); tried = set()
    for _ in range(rounds):
        todo = [f for f in F if f["auto"] and (f["shot"], f["kind"], f["t"]) not in tried]
        if not todo: break
        for f in todo:
            tried.add((f["shot"], f["kind"], f["t"])); best = None
            for e, how in options(d, f, BN):
                G = check(e); same = lambda X: sum(g["shot"] == f["shot"] and g["kind"] == f["kind"] and abs(g["t"] - f["t"]) < 1.2 for g in X)
                if same(G) < same(F) and len(G) < len(F) and (best is None or len(G) < best[0]): best = len(G), e, how, G
                if best and best[0] == len(F) - 1 and f["auto"] != "camera": break
            if best: d, F = best[1], best[3]; q = next((q for q in d["shots"] if q["id"] == f["shot"]), {}); log.append(dict(shot=f["shot"], kind=f["kind"], t=f["t"], did=best[2], redraw=[q.get("from", 0), q.get("to", 0)] if f["auto"] not in ("caption", "digits", "read", "said", "sound") else [])); break
    return d, log, F


def options(d, f, BN):
    """Ways to correct one fault, the smallest change first."""
    k = f["auto"]; i = next((i for i, q in enumerate(d["shots"]) if q["id"] == f["shot"]), 0)
    def new(): e = deepcopy(d); return e, e["shots"][i]
    if k in ("camera", "side"):
        for da in ((0, 12, -12, 24, -24, 38, -38) if k == "camera" else (90, -90, 140, -140, 180)):
            for size in (0, 1, -1):
                for up in (0, .25, .5):
                    if not (da or size or up): continue
                    e, q = new(); ok = False
                    for c in q["camera"]:
                        if "on" in c: c["angle"] = c.get("angle", 0) + da; c["size"] = ORDER[min(len(ORDER) - 1, max(0, ORDER.index(c.get("size", "ms")) + size))]; c["up"] = c.get("up", 0) + up; ok = True
                    if ok: yield e, f"camera {da:+d}°" + (f", {'wider' if size > 0 else 'nearer'}" if size else "") + (f", {up} m higher" if up else "")
        for w in () if k == "side" else ("wide",):
            e, q = new(); on = [w for w in q["sees"]]
            for c in q["camera"]:
                if "on" in c: c["on"] = on; c["size"] = ORDER[min(len(ORDER) - 1, ORDER.index(c.get("size", "ms")) + 1)]
            yield e, "everybody of the shot in the frame"
    elif k == "slower":
        for part in (.75, .5, .25, 0):
            e, q = new(); p = Plan(d); K = [(k[0], *k[1](k[0])) for k in p.keys(p.shots[i])]
            q["camera"] = [dict(t=K[0][0], eye=[round(float(x), 3) for x in K[0][1]], at=[round(float(x), 3) for x in K[0][2]], fov=K[0][3]), dict(t=max(K[-1][0], q["to"] - .3), eye=[round(float(x), 3) for x in K[0][1] + (K[-1][1] - K[0][1]) * part], at=[round(float(x), 3) for x in K[0][2] + (K[-1][2] - K[0][2]) * part], fov=K[0][3] + (K[-1][3] - K[0][3]) * part)]; yield e, f"one soft move over the whole shot, {part:.0%} of the way"
    elif k == "flow": e, q = new(); p = Plan(d); c = p.camera(d["shots"][i - 1]["to"] - .02, p.shots[i - 1]); q["camera"].insert(0, dict(t=q["from"], eye=[round(float(x), 3) for x in c[0]], at=[round(float(x), 3) for x in c[1]], fov=float(c[2]))); q["camera"][1]["t"] = max(q["camera"][1]["t"], q["to"] - .05); old = d["shots"][i - 1]["sees"]; q["later"] = {w: round(q["from"] + .85 * (q["to"] - q["from"]), 2) for w in q["sees"] if w not in old}; yield e, "begins with the last camera"
    elif k == "join":
        for j in ("match", "dip", "cut"): e, q = new(); q["join"] = j; q.setdefault("join_why", "time or place changes here"); yield e, "join: " + j
    elif k == "time": e, q = new(); q["from"] = d["shots"][i - 1]["to"]; yield e, "begins where the last one ends"
    elif k == "sound": e, _ = new(); e.setdefault("sounds", []).append(dict(t=f["t"], what=f["problem"].split(" makes")[0].strip())); yield e, "sound added"
    elif k == "reach":
        e, _ = new(); g = next((z for z in e["events"] if abs(z["t"] - f["t"]) < .02 and z["do"] in ("grasp", "take", "operate", "open", "close", "turn", "lift", "pour")), None)
        if g:
            T = g["t"]; e["events"].append(dict(t=round(T - (.6 if g["do"] in ("grasp", "take") else .7), 2), do="reach", who=g["who"], what=g["what"], dur=.6)); g["do"] in ("grasp", "take") or e["events"].append(dict(t=round(T - .08, 2), do="grasp", who=g["who"], what=g["what"])); yield e, "the hand reaches and takes it first"
    else:
        e, _ = new(); C = e["captions"]; j = min(range(len(C)), key=lambda j: abs(C[j]["from"] - f["t"])); c = C[j]; free = C[j + 1]["from"] if j + 1 < len(C) else d["shots"][-1]["to"]
        if k == "digits": c["text"] = c["text"].translate(BN); yield e, "Bengali digits"
        elif k == "said": n = c["to"] - c["from"]; c["from"] = c["said"]; c["to"] = min(free, c["said"] + n); yield e, "starts with the voice"
        elif k == "read": c["to"] = min(free, c["from"] + max(.7, .35 + len(c["text"]) / 12)); yield e, "stands longer"
        elif k == "caption": t = max(r["shown"] for r in e["secrets"] if any(w in c["text"] for w in r["words"])) + .1; n = c["to"] - c["from"]; c["from"] = round(t, 2); c["to"] = round(min(max(free, t + .8), t + n), 2); yield e, "waits for the picture"


# ==== the first draft of a script
RULES = dict(  # what a beat is for: size, angle, whether the camera moves, why
    act=("ms", 18, "still", "the hand and the thing are read best when nothing else moves"), thing=("insert", 0, "still", "the thing itself is the news"), place=("ws", 12, "still", "the viewer must know where everybody stands before it matters"),
    go=("fs", 10, "with", "the camera goes with them, so the way is felt"), talk=("ms", 24, "still", "both faces, so that a line and its answer are one picture"), learn=("mcu", 14, "in", "the camera comes nearer as the thought does"),
    feel=("cu", 16, "still", "only the face counts now, and it needs time"), wait=("ws", 8, "still", "nothing happens, and that is what is felt"))


def draft(d):
    """d: places, people, props, events, and beats {id, from, to, says, for: one of RULES, on: [...], see, feel, because}. Returns a whole plan.
    It is a first draft of a careful assistant: every shot has a reason and a calculated camera. The director then changes what the story needs."""
    d = deepcopy(d); shots = []; side = 1
    for i, b in enumerate(d["beats"]):
        kind = b.get("for", "act"); size, ang, move, why = RULES[kind]; on = b["on"]; T0, T1 = b["from"], b["to"]; pl = b["place"]; q = dict(id=f"S{i + 1}", beats=[b["id"]], place=pl, sees=on, size=size, why=f"{b.get('see', '')}: {why}", moves={"with": "with", "in": "in"}.get(move, "still")); q["from"], q["to"] = T0, T1
        last = shots[-1] if shots else None; key = lambda t, z, a: dict(t=round(t, 2), on=on, size="ms" if z == "insert" else z, angle=a, up=.10)
        if last and last["place"] == pl and last["size"] == size and last["sees"][0] == on[0]: ang += 32; side = 1
        q["camera"] = [key(T0, size, ang * side)]
        if move == "with" and on[0] in d["people"]:   # beside him, from the place that frames him well
            P = Plan(dict(d, shots=[*shots, q])); c = P.stand(key(T0 + .02, size, ang * side), q); p = A(P.state(T0 + .02)["people"][on[0]]["at"]); q["camera"] = [dict(t=T0, beside=on[0], off=[round(float(x), 3) for x in c[0] - p], aim=[round(float(x), 3) for x in c[1] - p], fov=c[2])]
        if move == "in": q["camera"] = [key(T0 + .2, "mls", ang * side), key(T1 - .4, size, ang * side)]
        if not last: q["join"] = "start"
        elif last["place"] != pl or b.get("cue"): q.update(join="sound", join_why=f"{b.get('cue') or 'the next place'} is heard before it is seen", cue=b.get("cue", ""))
        else: q.update(join="cut", join_why=b.get("cut", "on what they look at or do"))
        if T1 - T0 > LIMIT["long"]: q["hold"] = b.get("hold", "")
        shots.append(q)
    return dict(d, shots=shots)


# ==== the finished film module, looked at with the same eye
def film(F, plan=None, fps=10, rows=None):
    """Asks the module for every moment (cameras, places of people, drawn skeletons, hands) without drawing light. F: module in the manner of film1.py.
    F.HANDS(T), if there is one: [(who, "n" or "f", point of the thing in space)] of what is held now."""
    out = []; add = lambda *a, **k: out.append(fault(*a, **k)); asp = F.W / F.H; plan = Plan(plan) if plan else None; solids = getattr(F, "SOLIDS", {})
    q0, h0 = F.OPN.Q if hasattr(F, "OPN") else None, F.H
    for n, a, b, fn in F.F1:
        prev = None; V = []; bad = set()
        for i in range(int(np.ceil(a * fps)), int(b * fps)):
            T = i / fps; F.SEEN.clear(); p = fn(T); S = [(w, sk, tuple(map(float, at))) for w, sk, at in F.SEEN]
            if p is None: prev = None; continue
            c = (A(p.eye), A(p.at), float(p.fov)); r, u, f = view(*c[:2])
            for w, sk, at in S:   # head: from the drawn skeleton, the place where it really is
                z = getattr(F, "SIZE", {}).get(w, 1.0); y = sk.neck[1] * z + at[1]; m = A(at) + r * sk.neck[0] * z; m[1] = y; top, chin = see(c, m + (0, .54 * z, 0), asp), see(c, m + (0, .02, 0), asp)
                if top[2] > .1 and -.1 < top[0] < 1.1 and any(k[0] <= T < k[1] for k in F.CH) and chin[1] > .86 and top[1] < .9 and ("cap", w) not in bad: bad.add(("cap", w)); add(T, n, "caption on a face", f"the caption lies on {w}", "camera", "raise the face")
                if top[2] > .1 and .1 < top[0] < .9 and top[1] < -.04 and chin[1] > .15 and ("top", w) not in bad: bad.add(("top", w)); add(T, n, "head cut off", f"{w}: {-top[1]:.0%} above the picture", "camera", "leave room over the hair")
            if prev:
                T0, S0, c0, old_ = prev; g = degrees(np.arccos(np.clip(f @ view(*c0[:2])[2], -1, 1))) * fps; v = np.linalg.norm(c[0] - c0[0]) * fps; old = {w: at for w, _, at in S0}; V.append((T, g, v - max([np.linalg.norm(A(at) - A(old[w])) * fps for w, _, at in S if w in old] or [0])))
                for w, _, at in S:
                    if w in old:
                        d = np.linalg.norm(A(at) - A(old[w])) * fps
                        if d > LIMIT["run"] and ("tp", w) not in bad: bad.add(("tp", w)); add(T, n, "teleport", f"{w} moves {d / fps:.2f} m in {1 / fps:.2f} s", "place of the figure", "let them walk")
                    elif ("new", w) not in bad:
                        m = see(c, A(at) + (0, 1.2, 0), asp)
                        if .02 < m[0] < .98 and m[2] > .1 and not any(hypot(at[0] - q[0], at[2] - q[2]) < .3 for q in old_): bad.add(("new", w)); add(T, n, "comes from nowhere", f"{w} is suddenly in the picture", "figure list", "enter from the edge or a door")
                for w in set(old) - {w for w, _, _ in S}:
                    m = see(c, A(old[w]) + (0, 1.2, 0), asp)
                    if .02 < m[0] < .98 and m[2] > .1 and ("gone", w) not in bad and not any(hypot(old[w][0] - q.at[0], old[w][2] - q.at[2]) < .3 for q in p.sheets if q.high > 1): bad.add(("gone", w)); add(T, n, "vanishes", f"{w} is suddenly gone", "figure list", "leave by the edge or a door")
            if hasattr(F, "HANDS"):
                for w, z, X in F.HANDS(T):
                    for o, sk, at in S:
                        if o == w: P = palm(sk, z) * getattr(F, "SIZE", {}).get(w, 1.0); q = A(at) + r * P[0] + (0, P[1], 0); s_, t_ = see(c, q, asp), see(c, X, asp); off = hypot((s_[0] - t_[0]) * asp, s_[1] - t_[1]) * 2 * tan(radians(c[2]) / 2) * t_[2]; off > .03 and ("hand", w, z) not in bad and (bad.add(("hand", w, z)), add(T, n, "loose grip", f"the hand of {w} is {off * 100:.0f} cm from what it holds", "drawn hand and thing", "use contact.touch()"))
            if plan:
                e = plan.camera(T)
                if np.linalg.norm(e[0] - c[0]) > .3 and "plan" not in bad: bad.add("plan"); add(T, n, "not as planned", f"the camera is {np.linalg.norm(e[0] - c[0]):.1f} m from the plan", "film module", "take plan.camera(T)")
            prev = T, S, c, [q.at for q in p.sheets if q.high > 1]
        if V:
            g, v = max(V, key=lambda q: q[1]), max(V, key=lambda q: q[2])
            if g[1] > LIMIT["pan"]: add(g[0], n, "dizzy", f"the camera turns {g[1]:.0f}° a second", "camera keys", "slower")
            if v[2] > 2 * LIMIT["go"]: add(v[0], n, "camera too fast", f"{v[2]:.1f} m a second", "camera keys", "slower")
    for t, k, x in __import__("stickman.cinema.qa", fromlist=["qa"]).caption_text(sorted(F.CH)): add(t, "", "caption", f"{k}: {x}", "caption times", "correct it")
    return sorted(out, key=lambda f: f["t"])


def palm(S, z):
    """The middle of the drawn hand of a skeleton, from its middle above the ground: the same sums as rig.hand()."""
    e, d = A(getattr(S, "wr" + z)), A(getattr(S, "hd" + z)); g = e - A(getattr(S, "el" + z)); g /= max(hypot(*g), 1e-6); from stickman.cinema.rig import WRIST
    b = (atan2(d[1], d[0]) - atan2(g[1], g[0]) + np.pi) % (2 * np.pi) - np.pi; b = max(-radians(WRIST), min(radians(WRIST), b)); a = atan2(g[1], g[0]) + b; return e + g * .012 + A((cos(a), sin(a))) * .0366


def gate(F):
    """Called by preview and produce. A film module with PLAN (a dict, or the path of a plan) is only drawn when its plan has no fault;
    FRAMEFORGE_ANYWAY=1 draws it all the same. Modules without a plan, such as the older films, are not held up."""
    import os
    p = getattr(F, "PLAN", None)
    if p is None: return True
    bad = check(p if isinstance(p, dict) else json.loads(open(p, encoding="utf-8").read())); print(f"PLAN {'good' if not bad else str(len(bad)) + ' faults'}" + ("\n" + report(bad) if bad else ""), flush=True)
    return not bad or os.environ.get("FRAMEFORGE_ANYWAY") == "1"


def report(F): return "\n".join(f"{f['t']:7.2f}-{f['to']:<7.2f}{f['shot']:9s}{f['kind']}: {f['problem']}. Cause: {f['cause']}. Do: {f['fix']}{' [auto]' if f['auto'] else ''}" for f in F) or "no fault found"


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "film":
        import importlib, os; sys.path.insert(0, os.getcwd()); F = film(importlib.import_module(a[1]), a[2] if len(a) > 2 else None); print(report(F)); sys.exit(bool(F))
    d = json.loads(open(a[1], encoding="utf-8").read())
    if a[0] == "check": F = check(d); print(report(F)); sys.exit(bool(F))
    d, log, F = (draft(d), [], []) if a[0] == "draft" else fix(d)
    open(a[2], "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1)); [print(f"{q['t']:7.2f} {q['shot']} {q['kind']} -> {q['did']}" + (f"; draw again {q['redraw']}" if q["redraw"] else "; nothing to draw again")) for q in log]; F = F or check(d); print(report(F)); sys.exit(bool(F))
