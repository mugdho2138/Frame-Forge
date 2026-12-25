"""A film from its plan. The film file holds only what no plan can know: how the places and things look, and who the people are.

    from stickman.cinema.kit import *
    M = Movie(__file__, globals())                      # reads plan.json beside this file

    M.cast(omar=Who(Look(name="omar", skin="d79c6c", low="none", scarf=""), top="b5483c", legs="35425f", feet="shoe", hair="sajib", neck="shirt"))

    @M.set("room", inside=True)
    def room(s): s.box((0, 1.4, -1.5), (6, 2.8, .1), hexc("93a59b"), CLAY)         # s: Soup, metres, the places of the plan; room(s, hour) if it looks different at night

    @M.thing("cup")
    def cup(s): s.tube([(0, 0, 0), (0, .10, 0)], .04, hexc("e9e2d2"), PLAIN, 24)   # built round its own middle

    M.ready()

Everything else comes from the plan: who walks, sits, looks, reaches, takes, carries, puts down, speaks and feels what; camera, light
of the hour, captions, black between scenes. See TEMPLATE in stickman/cinema/template and the words of the plan in DIRECTOR.md.
"""
import json, sys
from dataclasses import replace
from functools import lru_cache
from math import radians, degrees, atan2, sin, cos, pi, tan
from pathlib import Path
import cv2, numpy as np
from stickman import stick
from stickman.lettering import letters as cap_letters
from stickman.cinema import rig, body as B, motion as MO, contact as CO, nature
from stickman.cinema.director import Plan, palm, view, ss
from stickman.cinema.faces import Face, MOODS
from stickman.cinema.nature import Soup, hexc
from stickman.cinema.perform import Curve
from stickman.cinema.rig import Light, Look, Who, TALL, FOOT, draw_skel
from stickman.cinema.world import Film, Lamp, Place, Sheet, ONE, inst, GROUND, PLAIN, PLANT, BARK, WOOD, CLAY, TIN, GLOW, WATER, STRAW, TAR

A = lambda *v: np.array(v, float); near = lambda a, b: a + (b - a + 180) % 360 - 180
stick.PROPS.setdefault("grip", lambda p, x, y, P: None)      # a closed hand; the thing itself stands in the place
# where a carried thing is held, metres on the figure: to the side he looks, above or below the neck
HOLD = dict(low=(.24, -.50), chest=(.24, -.26), out=(.42, -.14), mouth=(.13, .04), eyes=(.30, .08), ear=(.29, .20))
LADDER = (300, 420, 580, 800, 1100, 1500, 1900, 2500)
FEEL = dict(gasp="surprise", smile="smile", laugh="joy", cry="sad", think="think")


# ---- light: what an hour looks like, inside and outside
def grey(top, low): y = np.clip(np.cos((np.arange(128) + .5) / 128 * pi), 0, 1)[:, None, None]; return ((np.array(low) * (1 - y) ** 1.5 + np.array(top) * (1 - (1 - y) ** 1.5)) * np.ones((1, 256, 1))).astype("f4")
@lru_cache(8)
def skies(k): return dict(day=grey((.36, .50, .74), (.86, .87, .88)), warm=grey((.32, .38, .58), (1.0, .74, .48)), night=grey((.014, .024, .050), (.045, .068, .115)), room=grey((.42, .46, .50), (.66, .66, .64)))[k]


def when(hour): h = hour % 24; return "night" if h < 5.5 or h >= 19 else "warm" if h < 8 or h >= 16.5 else "day"


def light(hour, inside, lamps=()):
    """(lamps, settings of the place, light on the people). lamps: extra Lamp, such as a bulb, one inside or two outside."""
    k = when(hour); W = dict(day=(2.3, 2.1, 1.85), warm=(2.9, 1.75, .85), night=(.16, .22, .38))[k]
    if inside:
        L = [Lamp("spot", (-1.7, 2.9, 3.0), (.3, .6, -.8), dict(day=(19, 18, 16.5), warm=(22, 15, 8.5), night=(2.6, 3.4, 5.6))[k], cone=48, soft=1, haze=.02, blur=5, reach=12), Lamp("spot", (.6, 2.9, 4.4), (.1, 0, 1.4), dict(day=(17, 16.5, 15.5), warm=(15, 11, 7), night=(1.6, 2.0, 3.2))[k], cone=66, soft=1, haze=0, blur=5, reach=12)]
        if k == "night": L.append(Lamp("spot", (1.0, 2.35, .7), (.2, .5, -.5), (6.4, 4.3, 2.1), cone=74, soft=1, haze=.04, blur=5, reach=9))
        s = dict(sky=skies("night" if k == "night" else "room"), ambient=dict(day=1.25, warm=1.0, night=1.1)[k], fog=.008, fog_sky=.4, exposure=dict(day=1.0, warm=.98, night=1.6)[k])
    else:
        L = [Lamp("sun", dict(day=(-.55, .85, .60), warm=(-.85, .34, .45), night=(-.5, .7, .4))[k], (0, 0, -.5), W, size=14, haze=.25, blur=4)]
        s = dict(sky=skies(k), ambient=dict(day=.85, warm=.8, night=1.0)[k], fog=dict(day=.010, warm=.022, night=.05)[k], fog_sky=dict(day=.5, warm=.45, night=.06)[k], fog_color=dict(day=(.80, .84, .88), warm=(.95, .80, .62), night=(.42, .56, .85))[k], exposure=dict(day=.92, warm=1.0, night=2.1)[k])
    P = dict(day=Light(key=(-.5, .55, .5), key_c=(.94, .90, .82), amb=(.48, .50, .53), rim=(.8, .4), rim_c=(.92, .94, 1.0), rim_k=.6), warm=Light(key=(-.6, .30, .45), key_c=(1.05, .78, .50), amb=(.40, .38, .42), rim=(.8, .4), rim_c=(.60, .68, .95), rim_k=.7), night=Light(key=(.55, .45, .45), key_c=(.86, .64, .40) if inside else (.42, .50, .70), amb=(.20, .23, .33), rim=(-.8, .4), rim_c=(.45, .60, .95), rim_k=1.0))[k]
    s["grade"] = dict(shadow=(0, .002, .010), light=(.010, .004, -.008), sat=.98, contrast=1.08, bloom=.35, edge=.30, grain=0.0); return L + list(lamps), s, P


@lru_cache(4)
def shade(n=300):
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]; return (np.dstack([0 * x] * 3 + [np.clip(1 - np.hypot(x, y), 0, 1) ** 1.1 * .55]) * 255).astype("u1")


def mirror(S):
    """The same body looking the other way."""
    d = {f: (-v[0], v[1]) if isinstance(v := getattr(S, f), tuple) else -v if f in ("sn", "sf", "turn", "roll", "sway", "swing") else v for f in S.__dataclass_fields__}; return type(S)(**d)


class Movie:
    def __init__(s, file, G, plan="plan.json"):
        s.dir = Path(file).resolve().parent; s.G = G; s.path = s.dir / plan; s.P = Plan(json.loads(s.path.read_text(encoding="utf-8"))); s.sets, s.things, s.lampsof, s.handle, s.F, s.grips, s.voice = {}, {}, {}, {}, {}, {}, None
        class OPN: Q = 1.0
        a = s.P.asp; G.update(M=s, PLAN=s.P.d, ASPECT=a, W=1080 if a < 1 else 1920, H=round((1080 if a < 1 else 1920) / a), END=s.P.end, KEEP={}, PIC={}, SEEN=[], OPN=OPN, CH=[(c["from"], c["to"], c["text"]) for c in s.P.captions])
    # ---- what the film file gives
    def cast(s, **who):
        for n, w in who.items():
            if n not in s.P.people: raise SystemExit(f"cast: {n} is not in the people of plan.json")
            rig.PEOPLE[f"{s.dir.name}.{n}"] = replace(w, look=replace(w.look, name=n, size=s.P.tall(n) / 1.80))
    def set(s, name, inside=False, lamps=()): return lambda f: s.sets.__setitem__(name, (f, inside, lamps)) or f
    def thing(s, name): return lambda f: s.things.__setitem__(name, f) or f
    def grip_at(s, name): return lambda f: s.handle.__setitem__(name, f) or f      # f(T): where a hand holds a thing that turns or slides, such as a door handle

    def ready(s):
        P = s.P; bad = [f"nobody draws the place “{p}”: write @M.set(\"{p}\")" for p in {q["place"] for q in P.shots} if p not in s.sets] + [f"nobody dressed “{w}”: add {w}=Who(...) to M.cast" for w in P.people if f"{s.dir.name}.{w}" not in rig.PEOPLE] + [f"nobody built “{x}”: write @M.thing(\"{x}\"), or give it \"drawn\": false in the plan when a place already holds it" for x, q in P.props.items() if x not in s.things and q.get("drawn", True)]
        bad += [f"{e['t']} s: “{e['mood']}” is no mood; there are {', '.join(MOODS)}" for e in P.events if e.get("mood") and e["mood"] not in MOODS] + [f"{e['t']} s: nobody can lie down yet; show him seated or already asleep under a cover that belongs to the place" for e in P.events if e["do"] == "lie"]
        if bad: raise SystemExit("film.py is not ready:\n- " + "\n- ".join(bad))
        for w in P.people: s.F[w] = s.mind(w); s.grips[w] = s.holds(w)
        L = [e for e in P.events if e["do"] == "say" and e.get("text")]; f = next((s.dir / n for n in ("voice.wav", "voice.mp3") if (s.dir / n).exists()), None)
        if f and L:
            from stickman.voice import Voice
            s.voice = Voice(str(f), [e["text"] for e in L])
        s.lines = L; shots = [(q["id"], q["from"] - (.45 if q.get("join") == "dissolve" else 0), q["to"], s.scene(q)) for q in P.shots]; places = sorted({q["place"] for q in P.shots}); s.G.update(F1=shots, PLACE={q["id"]: places.index(q["place"]) for q in P.shots}, SIZE={w: P.tall(w) / 1.80 for w in P.people}, whole=s.whole, film_=s.film, HANDS=s.hands)

    # ---- people
    def rel(s, w, target, t):
        """A look at somebody or something, as a direction of the eyes on the picture and degrees of the head."""
        S = s.P.state(t); p = S["people"][w]; c = s.P.camera(t); r, u, f = view(*c[:2]); h = A(*p["at"]) + (0, s.P.tall(w) * .82 * p["low"], 0)
        if isinstance(target, (list, tuple)): q = A(*target)
        elif target in S["people"]: o = S["people"][target]; q = A(*o["at"]) + (0, s.P.tall(target) * .82 * o["low"], 0)
        elif target in S["props"]: q = A(*S["props"][target]["at"])
        elif target in ("down", "up", "left", "right"): return dict(down=(.2, -.8), up=(.1, .8), left=(-.9, 0), right=(.9, 0))[target], dict(left=-1, right=1).get(target, 0)
        else: return (0.0, 0.0), 0
        d = q - h; n = max(np.linalg.norm(d), .2); x, y = float(d @ r) / n, float(d[1]) / n; return (float(np.clip(x * 1.1, -1, 1)), float(np.clip(y * 1.2, -.85, .85))), float(np.clip(x * 1.3, -1, 1))

    def mind(s, w):
        """His face and his head for the whole film, from what the plan says he feels and looks at."""
        p = s.P.people[w]; F = Face(p.get("mood", "calm"), seed=1 + sum(map(ord, w)) % 97); H = Curve(0.0); others = [o for o in s.P.people if o != w]
        for e in s.P.events:
            if e.get("who") != w: continue
            m = e.get("mood") or FEEL.get(e["do"])
            if m: F.to(e["t"], m, e.get("strength", .9))
            to = e.get("at_what") or (e.get("what") if e["do"] in ("look", "reach", "grasp", "open", "turn") else None)
            if e["do"] in ("look", "say") and to is None: S = s.P.state(e["t"])["people"]; to = next((o for o in others if S[o]["place"] == S[w]["place"]), None)
            if to is not None: g, h = s.rel(w, to, e["t"] + .01); F.look(e["t"], *g); H.to(e["t"] + .06, h, .42, .40)
        return F, H

    def holds(s, w):
        """Every time a hand is needed: when it reaches, takes, moves, lets go."""
        E = [e for e in s.P.events if e.get("who") == w and e.get("what") in s.P.props]; o = []
        for i, e in enumerate(E):
            if e["do"] != "reach": continue
            x = e["what"]; later = [q for q in E[i + 1:] if q["what"] == x]; g = next((q for q in later if q["do"] in ("grasp", "take")), None); t1 = g["t"] if g else e["t"] + e.get("dur", .6)
            end = next((q for q in later if q["do"] in ("release", "put", "give") and q["t"] >= t1), None); o.append(dict(x=x, a=e["t"], b=t1, c=end["t"] if end else (1e9 if g else t1 + .5), end=end, takes=bool(g), moves=s.P.props[x].get("moves", True) and bool(g), side=e.get("hand"), ways=[(q["t"], q.get("to", "chest")) for q in later if q["do"] in ("raise", "lift") and (end is None or q["t"] < end["t"])]))
        for x, p in s.P.props.items():
            if p.get("by") == w and p.get("drawn", True): end = next((q for q in E if q["what"] == x and q["do"] in ("release", "put", "give")), None); o.append(dict(x=x, a=-2, b=-1, c=end["t"] if end else 1e9, end=end, takes=True, moves=True, side=p.get("hand"), ways=[(-1, p.get("held", "chest"))] + [(q["t"], q.get("to", "chest")) for q in E if q["do"] in ("raise", "lift") and q["what"] == x]))
        return o

    def lips(s, w, T):
        for i, e in enumerate(s.lines):
            if e["who"] == w and e["t"] - .05 < T < e["t"] + e.get("dur", 1.5):
                if s.voice: q = s.voice.lips(T); return tuple(q) if isinstance(q, (tuple, list)) else (q, .8) if q else ("m", 1.0)
                v = [c for c in e["text"].lower() if c.isalpha() or "\u0980" <= c <= "\u09ff"] or ["a"]; c = v[int((T - e["t"]) * 11) % len(v)]; return ("m", 1.0) if c in "mbpমবপভফ" else ("o", .6) if c in "ouwওউুোূ" else ("e", .5) if c in "eiyইিীেঈ" else ("a", .35 + .4 * (ord(c) % 3) / 2)
        return None

    def pose(s, w, T, cam):
        """(Skel, place on the ground, running, facing): the body of one moment."""
        P = s.P; S = P.state(T); p = S["people"][w]; at = A(*p["at"]); size = P.tall(w) / 1.80; r, _, f = view(*cam[:2]); r = r * (1, 0, 1); r /= np.linalg.norm(r); d = -A(f[0], 0, f[2]); d /= np.linalg.norm(d); w0 = degrees(atan2(r[2], r[0]))
        phi = lambda a, lo=12: float(np.clip(near(90, a - w0), lo, 180 - lo)); face = phi(p["face"], 24)   # 0: to the right of the picture, 90: to us; never the back of a head
        go = next((e for e in reversed(P.events) if e.get("who") == w and e["do"] in ("walk", "run") and e["t"] - 1e-6 <= T < e["t"] + e.get("dur", 0) + .30), None); sit = p["does"] == "sit" or p["low"] < .9; head = float(s.F[w][1](T)); q = round(face / 3) * 3; run = False; e_ = next((e for e in reversed(P.events) if e.get("who") == w and e["do"] in ("sit", "stand") and e["t"] <= T < e["t"] + e.get("dur", 1.1)), None)
        k = 1.0 if sit else 0.0
        if e_: u = float(ss((T - e_["t"]) / e_.get("dur", 1.1))); k = u if e_["do"] == "sit" else 1 - u
        at = at + d * .24 * k   # who sits is a picture before his chair, not cut by the front half of it
        look_ = float(np.clip(face - head * 38, 20, 160)); hd = round((look_ - face) / 3) * 3
        Z = B.body(.3, r, d, face=q + w0, head=hd, sit=round(k * 24) / 24, lean=round(.30 * sin(pi * k) * 24) / 24, life=.35, front="R" if q < 90 else "L")[0]
        if go and P.state(go["t"] + .02)["people"][w]["place"] == p["place"]:
            a0 = A(*P.state(go["t"] - 1e-3, before=P.events.index(go))["people"][w]["at"]); b0 = A(*go["to"]); way = (b0 - a0) * (1, 0, 1); full = np.linalg.norm(way); dist = np.linalg.norm((at - a0) * (1, 0, 1)) / size; run = go["do"] == "run"; u = min(1.0, (T - go["t"]) / .22) * float(1 - ss((T - go["t"] - go["dur"] + .12) / .40))
            if full > .08:
                a = degrees(atan2(way[2], way[0])); g = phi(a, 14)
                if run: x = np.abs(MO.play("run_fast", upright=.6, view=14)[1]); x = np.maximum.accumulate(x - x[0]); n = int(dist // x[22]); Q = float(np.interp(dist - n * x[22], x[:23], np.arange(23))) + n * 22; N = B.jog(round(Q * 2) / 60, view=float(np.clip(90 - abs(90 - g), 14, 40)))[0]; N = mirror(N) if g > 90 else N
                else: i, j, x = B._loop("walk"); x = np.maximum.accumulate(x); L = x[j] - x[i]; n = max(0, int(np.ceil((dist - x[j]) / L))); Q = float(np.interp(dist - n * L, x, np.arange(len(x)))) + n * (j - i); N = replace(B.walk(round(Q * 2) / 60, r, d, g + w0, "walk", .9)[0], nod=0.0, roll=0.0)
                Z = B.mix(Z, N, round(u * 16) / 16)
        return Z, at, run, (1 if Z.turn >= 0 else -1), r, d, size

    def hand(s, w, T, cam, Z, at, face, size):
        """The arms, for whatever the plan has him hold. Returns the Skel, a closed hand or not, and the places of the things in his hands."""
        out, closed = {}, False
        for g in s.grips[w]:
            if not g["a"] <= T < g["c"] + .7: continue
            x = g["x"]; lies = lambda t: s.handle[x](t) if x in s.handle else A(*s.P.state(t)["props"][x]["at"])
            if g["side"] in ("near", "far"): z = g["side"][0]
            else:
                if "z" not in g: q = CO.onfigure(lies(min(g["a"] + .01, T)) if g["b"] > 0 else at + (0, 1, 0), at, cam, size); g["z"] = "n" if abs(q[0] - Z.shn[0]) <= abs(q[0] - Z.shf[0]) + .06 or g["b"] < 0 else "f"
                z = g["z"]
            rest = palm(Z, z); there = lambda t, p=None: CO.onfigure(lies(t) if p is None else p, at, cam, size)
            def held(t):
                if not g["moves"]: return there(t)
                v = there(g["b"] - .02) if g["b"] > 0 else None; W = g["ways"] or [(g["b"] + .05, "chest")]
                for t0, k in W: q = A(*(HOLD[k] if isinstance(k, str) else k)); q = A(q[0] * face, q[1] + Z.neck[1]); v = q if v is None else v + (q - v) * ss((t - t0) / .75)
                if g["end"] and g["end"].get("at"): v = v + (there(t, A(*g["end"]["at"])) - v) * ss((t - g["c"] + .75) / .70)
                return v
            if T < g["b"]: u = ss((T - g["a"]) / max(g["b"] - g["a"], .2)); q = rest + (there(g["b"] - .02) - rest) * u + A(0, .05 * sin(pi * u))
            elif T <= g["c"]: q = held(T)
            else: u = ss((T - g["c"]) / .7); q = held(g["c"]) * (1 - u) + rest * u
            Z = CO.put(Z, z, np.round(q, 3))
            if g["b"] - .05 <= T <= g["c"] and g["takes"]:
                closed = closed or z == "n"
                if g["moves"]: out[x] = palm(Z, z)
        return Z, closed, out

    def person(s, w, T, cam, L):
        """The picture of one person, and where the things in his hands are."""
        G = s.G; Z, at, run, face, r, d, size = s.pose(w, T, cam); Z, closed, H = s.hand(w, T, cam, Z, at, face, size); Z = replace(Z, **{k: tuple(round(float(q), 3) for q in v) if isinstance(v := getattr(Z, k), tuple) else round(float(v), 3) if isinstance(v, float) else v for k in Z.__dataclass_fields__}); act = s.F[w][0].act(round(T * 15) / 15, lips=s.lips(w, T), prop="grip" if closed else "")
        dist = max(.5, np.linalg.norm(A(*cam[0]) - at - (0, 1, 0))); need = 1.12 * G["H"] * TALL / (2 * dist * tan(radians(cam[2]) / 2)); px = next((q for q in LADDER if q >= need), LADDER[-1]); name = f"{s.dir.name}.{w}"; key = name, px, run, repr(Z), repr(act), id(L)
        if key not in G["PIC"]:
            rig.FIST[0] = run
            try: G["PIC"][key] = draw_skel(name, Z, act, px, L)
            finally: rig.FIST[0] = False
        G["SEEN"].append((w, Z, tuple(at))); high = TALL * (1 + .0016 * sin(T * 1.75 + len(w))); k = np.linalg.norm((A(*cam[0]) - at) * (1, 0, 1)); return Sheet(G["PIC"][key], tuple(at), high, FOOT, 1.0), {x: at + r * q[0] * size + (0, q[1] * size, 0) + d * .07 for x, q in H.items()}

    # ---- one shot
    def scene(s, q):
        def fn(T):
            P, G = s.P, s.G; t = min(max(T, q["from"]), P.end); cam = P.camera(max(T, q["from"]), q); S = P.state(t); hour = S["hour"][q["place"]]; build, inside, lamps = s.sets[q["place"]]; key = q["place"], when(hour)
            if key not in G["KEEP"]:
                o = Soup(); more = (build(o, hour) if build.__code__.co_argcount > 1 else build(o)) or []; L, k, li = light(hour, inside, lamps); G["KEEP"][key] = [*([o.done()] if o.v else []), *more], L, k, li
            mesh, L, k, li = G["KEEP"][key]; who = [w for w, p in S["people"].items() if p["place"] == q["place"]]; sheets, H = [], {}
            for w in who: a, h = s.person(w, t, cam, li); sheets += [Sheet(shade(), (a.at[0], a.at[1] - .045, a.at[2] - .012), .125, 0, 1), a]; H.update(h)
            things = []
            for x, p in S["props"].items():
                if p["place"] != q["place"] and x not in H or not P.props[x].get("drawn", True): continue
                if x not in s.things: continue
                m = G["KEEP"].setdefault(("thing", x, p["is"]), s.mesh(x, p["is"])); at = H.get(x, p["at"]); turn = p.get("turn", P.props[x].get("turn", 0)); things.append((m[0], m[1], inst([[*at, radians(turn(T) if callable(turn) else turn), 1, 1, 1, 1, 0, 0]])))
            sub = q["sees"][0]; pt = A(*(S["people"].get(sub) or S["props"].get(sub))["at"]); foc = max(.4, float(np.linalg.norm(A(*cam[0]) - pt - (0, 1.1 if sub in S["people"] else 0, 0))))
            return Place(mesh + things, L, sheets, eye=tuple(cam[0]), at=tuple(cam[1]), fov=float(cam[2]), focus=foc, blur=.35, **k)
        return fn
    def mesh(s, x, how):
        o = Soup(); f = s.things[x]
        f(o, how) if f.__code__.co_argcount > 1 else f(o); return o.done()
    def hands(s, T):
        """For the critic: every hand that holds something fixed, with the place it should be at."""
        q = s.P.shot(T); cam = s.P.camera(T, q); S = s.P.state(T)["people"]; o = []
        for w in S:
            if S[w]["place"] != q["place"]: continue
            for g in s.grips[w]:
                if g["b"] + .05 < T < g["c"] - .05 and not g["moves"] and g["takes"] and "z" in g: o.append((w, g["z"], s.handle[g["x"]](T) if g["x"] in s.handle else A(*s.P.state(T)["props"][g["x"]]["at"])))
        return o

    # ---- over the pictures
    def whole(s, pics, T):
        W, H = s.G["W"], s.G["H"]; P = s.P
        if not pics: im = np.zeros((H, W, 3), "u1")
        else:
            im = pics[0][3]
            for n, a, b, q in pics[1:]: u = ss((T - a) / .45); im = cv2.addWeighted(im, 1 - u, q, u, 0)
        k = min(1.0, (P.end - T) / .5 + .02) if not P.d.get("loop") else 1.0
        for i, q in enumerate(P.shots):
            if q.get("join") == "dip" and i: k = min(k, float(ss(abs(T - q["from"]) / .45)))
        im = cv2.convertScaleAbs(im, alpha=max(0.0, k)) if k < 1 else im.copy()
        for c in P.captions:
            if c["from"] <= T < c["to"]: s.write(im, c["text"], W, H, min(1.0, (T - c["from"]) / .10, (c["to"] - T) / .10))
        for c in P.d.get("titles", []):
            if c["from"] <= T < c["to"]: s.write(im, c["text"], W, H, min(1.0, (T - c["from"]) / .5, (c["to"] - T) / .5), c.get("y", .16), c.get("size", 1.5))
        return im
    def write(s, im, text, W, H, k, y=None, size=1.0):
        """White letters with a dark edge, two lines at most, inside the part of the picture no app covers."""
        tall = W < H; px = int((W * .062 if tall else H * .053) * size); y = y or (.80 if tall else .925); words = text.split(); lines = [[]]; most = W * (.84 if tall else .80); wide = lambda q: np.asarray(cap_letters(" ".join(q), px, True)).shape[1]
        for w in words:
            if lines[-1] and wide(lines[-1] + [w]) > most: lines.append([])
            lines[-1].append(w)
        for i, l in enumerate(lines):
            m = np.pad(np.asarray(cap_letters(" ".join(l), px, True), "f4") / 255, int(px * .35)); h, w = m.shape; X, Y = int(W / 2 - w / 2), int(H * y + (i - (len(lines) - 1) / 2) * px * 1.32 - h / 2); x0, y0 = max(0, -X), max(0, -Y); m = m[y0:H - Y, x0:W - X]; X, Y = X + x0, Y + y0; h, w = m.shape
            r = im[Y:Y + h, X:X + w].astype("f4"); e = np.clip(cv2.GaussianBlur(cv2.dilate(m, np.ones((max(3, px // 9),) * 2)), (0, 0), max(.8, px * .035)) * 1.15, 0, 1)[..., None] * .82 * k; im[Y:Y + h, X:X + w] = ((r * (1 - e)) * (1 - k * m[..., None]) + 252 * k * m[..., None]).clip(0, 255).astype("u1")

    def film(s):
        W, H = s.G["W"], s.G["H"]; big = max(W, H) >= 1200; f = Film(W, H, (1.35 if max(W, H) < 2400 else 1.0) if big else 1.0, shadow=3072 if big else 1024, steps=14 if big else 30); f.quick = True; f.many, f.grass_shadow = (12, True) if big else (1, False); return f


def sound(folder, rate=48000):
    """Mixes voice.wav or voice.mp3 with the sounds of the plan (sounds/NAME.wav, .mp3 or .ogg) into sound.wav. Returns the names that have no file."""
    import subprocess, wave
    d = Path(folder); P = json.loads((d / "plan.json").read_text(encoding="utf-8")); n = int(P["shots"][-1]["to"] * rate); out = np.zeros(n, "f4"); missing = []
    def read(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "f32le", "-ac", "1", "-ar", str(rate), "-"], capture_output=True, check=True).stdout, "f4")
    v = next((d / x for x in ("voice.wav", "voice.mp3") if (d / x).exists()), None); duck = np.ones(n, "f4")
    if v: x = read(v)[:n]; e = np.convolve(np.abs(x), np.ones(rate // 5) / (rate // 5), "same"); duck[:len(x)] = 1 - .6 * np.clip(e / max(e.max() * .25, 1e-6), 0, 1)
    for q in P.get("sounds", []):
        f = next((g for g in sorted((d / "sounds").glob("*")) if g.stem.lower() == q["what"].lower().replace(" ", "_") or g.stem.lower() == q["what"].lower()), None) if (d / "sounds").exists() else None
        if f is None: missing.append(q["what"]); continue
        a = int(q["t"] * rate); y = read(f) * q.get("loud", .5); y = np.tile(y, int(np.ceil((q["to"] - q["t"]) * rate / len(y)))) [:int((q["to"] - q["t"]) * rate)] if "to" in q else y; y = y[:max(0, n - a)].copy(); k = min(len(y), rate // 50)
        if k: y[-k:] *= np.linspace(1, 0, k); out[a:a + len(y)] += y * duck[a:a + len(y)]
    if v: out[:len(x)] += x
    m = np.abs(out).max(); out = out / m * .89 if m > .89 else out
    with wave.open(str(d / "sound.wav"), "wb") as w: w.setparams((1, 2, rate, 0, "NONE", "")); w.writeframes((out * 32767).astype("<i2").tobytes())
    return sorted(set(missing)), bool(v)
