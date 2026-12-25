"""The critic must be silent on a sound plan and must catch every fault that is put into it on purpose."""
import sys, types, unittest
from copy import deepcopy
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent / "data"))
from plan_clock import plan
from stickman.cinema import director as D

shot = lambda p, i: next(q for q in p["shots"] if q["id"] == i)
ev = lambda p, do, who=None, n=0: [e for e in p["events"] if e["do"] == do and who in (None, e.get("who"))][n]
def cam(i, *k): return lambda p: shot(p, i).update(camera=list(k))
K = lambda t, eye, at, fov=40: dict(t=t, eye=eye, at=at, fov=fov)
def put(i, **k): return lambda p: shot(p, i).update(k)
def rm(*x):
    def f(p): e = ev(p, *x); p["events"].remove(e)
    return f
def both(*f): return lambda p: [g(p) for g in f]
IN = [K(0, [.17, 1.3, 3.4], [-.19, 1.1, -1.2]), K(3.8, [.17, 1.3, 1.6], [-.19, 1.1, -1.2])]

BROKEN = {   # fault it must name: how the plan is spoilt
    "no cause": lambda p: p["beats"][2].pop("because"),
    "beat not shown": lambda p: p["beats"].append(dict(id="x", because="late", see="a", feel="b", **{"from": 20, "to": 21})),
    "beat unclear": lambda p: p["beats"][1].pop("feel"),
    "only told": both(rm("look", "boy"), rm("look", "dadu")),
    "late hook": lambda p: [e.update(t=e["t"] + 2) for e in p["events"][:4]],
    "no question": lambda p: p.pop("question"),
    "answer too early": lambda p: p["question"].update(answered=5),
    "told too early": lambda p: p["captions"][1].update(text="ঘড়িটা রোজ পিছিয়ে পড়ে"),
    "reveal not visible": cam("S5", K(16.6, [1.0, 1.2, 1.8], [.7, 1.1, 0])),
    "no reaction": both(rm("react"), rm("look", "boy", 1)),
    "gap": lambda p: shot(p, "S3").update({"from": 8.4}),
    "no reason": put("S2", why="nice cinematic dynamic movement"),
    "too short": lambda p: (shot(p, "S1").update(to=.9), shot(p, "S2").update({"from": .9})),
    "too long": lambda p: (shot(p, "S1").update(to=.5), shot(p, "S2").update({"from": .5})),
    "effect": put("S2", join="whip"),
    "same join again": lambda p: [shot(p, i).update(join="dip") for i in ("S2", "S3", "S4")],
    "even rhythm": lambda p: [q.update({"from": a, "to": a + 4.2}) for q, a in zip(p["shots"], (0, 4.2, 8.4, 12.6, 16.8))],
    "jump in place or time": lambda p: shot(p, "S4").pop("cue"),
    "ghosts": put("S3", join="dissolve"),
    "cut in one take": lambda p: p.update(style=dict(one_take=True)),
    "camera in a wall": cam("S1", K(0, [.2, 1.3, -1.45], [-.4, 1.2, 1])),
    "camera too near": cam("S1", K(0, [.2, 1.3, -1.2], [-.6, 1.2, -1.0])),
    "camera in a person": cam("S1", K(0, [-.3, 1.3, -.9], [0, 1.4, -1.3])),
    "hidden": lambda p: p["places"]["room"]["solids"].update(cupboard=[-.6, .3, 0, 2, 0, .3]),
    "out of the picture": cam("S1", K(0, [.17, 1.3, 1.5], [2.5, 1.1, -1.0])),
    "cut by the edge": cam("S1", K(0, [.17, 1.3, 1.5], [-.05, 1.1, -1.0])),
    "head cut off": cam("S1", K(0, [-.3, 1.1, .75], [-.3, .98, -1.2])),
    "empty over the head": lambda p: (put("S1", sees=["dadu"])(p), cam("S1", K(0, [-.4, 1.5, 1.6], [-.5, 2.3, -1.0]))(p)),
    "caption on a face": cam("S1", K(0, [0, 1.5, 2.6], [-.3, 2.45, -1.0])),
    "too small": cam("S1", K(0, [.2, 1.3, 40], [-.4, 1.2, -1.0])),
    "dizzy": cam("S1", K(1, [.17, 1.3, 1.6], [-.19, 1.1, -1.2]), K(1.8, [.17, 1.3, 1.6], [2.5, 1.1, -.2])),
    "camera too fast": cam("S2", K(5, [.05, .78, 3.7], [-.35, .49, 0]), K(6, [.05, .78, 7.7], [-.35, .49, 0])),
    "camera jolts": cam("S2", K(5, [.05, .78, 3.7], [-.35, .49, 0]), K(5.5, [.05, .78, 4.05], [-.35, .49, 0])),
    "in and out": cam("S2", K(4.2, [.05, .78, 3.7], [-.35, .6, 0]), K(5.6, [.05, .78, 4.6], [-.35, .6, 0]), K(6.6, [.05, .78, 4.1], [-.35, .6, 0])),
    "too many moves in": both(lambda p: p.update(style=dict(zooms=0)), cam("S1", *IN)),
    "drifts": both(put("S1", moves="still"), cam("S1", *IN)),
    "broken flow": put("S2", join="flow"),
    "jump cut": lambda p: (put("S2", sees=["dadu"])(p), cam("S2", dict(t=4.2, on=["dadu", "clock"], size="ms", angle=14))(p)),
    "crosses the line": lambda p: (put("S1", sees=["dadu", "boy"])(p), cam("S1", K(0, [2.6, 1.3, .2], [-.3, .9, -.1]))(p), cam("S2", K(4.2, [-2.6, 1.3, .2], [-.3, .9, -.1]))(p)),
    "unknown": put("S1", sees=["dadu", "clock", "cat"]),
    "not there": put("S1", sees=["dadu", "bus"]),
    "teleport": lambda p: ev(p, "run").update(dur=.3),
    "comes from nowhere": lambda p: p["events"].append(dict(t=5.5, do="appear", who="dadu", place="room", at=[.6, 0, 0])),
    "clothes change": lambda p: ev(p, "wear").update(t=6),
    "no reach": rm("reach", "dadu"),
    "two owners": rm("release", "dadu"),
    "too far to touch": lambda p: p["people"]["dadu"].update(at=[-1.9, 0, 0]),
    "moves by itself": rm("grasp", "dadu"),
    "impossible": lambda p: p["props"]["clock"].update(place="road"),
    "action not seen": cam("S1", K(0, [-1.2, 1.1, 1.0], [-1.0, .9, -1.0])),
    "frozen listener": lambda p: p["events"].append(dict(t=12.0, do="say", who="dadu")) or shot(p, "S3")["sees"].append("dadu") or ev(p, "appear", "dadu").update(at=[-.9, 0, -.6]) or [p["events"].remove(e) for e in list(p["events"]) if e.get("who") == "boy" and 9.5 < e["t"] < 14.6],
    "caption": lambda p: p["captions"][2].update(text="সকালে 10 মিনিট"),
    "silent action": lambda p: p["sounds"].pop(0),
    "loop does not close": lambda p: p.update(loop=True),
}


class Critic(unittest.TestCase):
    def test_a_sound_plan_has_no_fault(s): s.assertEqual(D.report(D.check(plan())), "no fault found")

    def test_every_planted_fault_is_named(s):
        for kind, spoil in BROKEN.items():
            with s.subTest(kind):
                p = plan(); spoil(p); F = D.check(p); s.assertIn(kind, {f["kind"] for f in F}); f = next(f for f in F if f["kind"] == kind); s.assertTrue(f["cause"] and f["fix"] and 0 <= f["t"] <= 21.1)

    def test_check_leaves_the_plan_alone(s): p = plan(); q = deepcopy(p); D.check(p); s.assertEqual(p, q)

    def test_corrects_by_itself_only_what_was_wrong(s):
        for kind in ("told too early", "no reach", "caption", "silent action", "dizzy", "hidden", "broken flow"):
            with s.subTest(kind):
                p = plan(); (p["captions"][4].update({"from": 16.8}) if kind == "told too early" else BROKEN[kind](p)); before = D.check(p); q, log, left = D.fix(p); s.assertNotIn(kind, {f["kind"] for f in left}); s.assertLess(len(left), len(before)); s.assertTrue(log)
                bad = {f["shot"] for f in before}; s.assertEqual([x["id"] for x, y in zip(p["shots"], q["shots"]) if x != y and x["id"] not in bad], [])

    def test_state_is_carried_from_scene_to_scene(s):
        P = D.Plan(plan()); a, b, c = P.state(1.5), P.state(3.5), P.state(20); s.assertEqual(a["props"]["clock"]["by"], "dadu"); s.assertIsNone(b["props"]["clock"]["by"]); s.assertEqual(c["props"]["clock"]["is"], "6:20"); s.assertEqual(c["people"]["boy"]["place"], "road"); s.assertEqual(c["people"]["boy"]["wears"], "school"); s.assertAlmostEqual(c["people"]["boy"]["at"][0], .7)

    def test_draft_gives_a_whole_plan(s):
        p = plan(); p.pop("shots"); on = [["dadu", "clock"], ["dadu", "boy"], ["boy", "clock"], ["boy"], ["boy", "stopclock"]]
        for b, o, k, l, c in zip(p["beats"], on, "act place act wait act".split(), "room room room road road".split(), ("", "", "sunlight, rooster", "horn", "")): b.update({"on": o, "for": k, "place": l, "cue": c})
        q, log, left = D.fix(D.draft(p)); s.assertEqual(len(q["shots"]), 5); s.assertLessEqual(len(left), 3, D.report(left)); s.assertTrue(all(x["why"] and x["camera"] for x in q["shots"]))


class Hands(unittest.TestCase):
    def test_the_drawn_palm_lies_on_the_thing(s):
        from stickman.cinema import body as B, contact as C
        c = ((.4, 1.4, 3.), (0, 1.1, 0), 40.); S = B.body(.3, np.array([1., 0, 0]), np.array([0, 0, 1.]), face=60)[0]
        for h in ((.45, 1.2, .2), (.4, .9, .3), (.3, 1.5, -.2)): s.assertLess(C.miss(C.touch(S, "n", (0, 0, 0), h, c), "n", (0, 0, 0), h, c), .002)
        T = C.both(S, (0, 0, 0), (.30, .95, .2), (.12, .95, .25), c); s.assertLess(max(C.miss(T, "n", (0, 0, 0), (.30, .95, .2), c), C.miss(T, "f", (0, 0, 0), (.12, .95, .25), c)), .002); s.assertGreater(C.miss(S, "n", (0, 0, 0), (.45, 1.2, .2), c), .02)

    def test_a_thing_moves_only_while_it_is_held(s):
        from stickman.cinema import contact as C, qa
        g = C.Grip(1.0, 1.6, 4.0); lies = (.4, .7, .2); way = lambda T: np.array(lies) + (.25 * C.ss((T - 1.6) / 1.4), .35 * C.ss((T - 1.6) / .9), 0); t = np.arange(0, 6, 1 / 30); thing = np.array([g.thing(x, lies, way) for x in t]); hand = np.array([g.follow(x, lambda q: (.2, .55, .1), lambda q: g.thing(q, lies, way)) for x in t]); held = [g.take <= x <= g.let for x in t]
        s.assertEqual(qa.grip(hand, thing, held), []); s.assertLess(np.linalg.norm(np.diff(hand, axis=0), axis=1).max(), .07)


class Gate(unittest.TestCase):
    def test_a_film_with_a_faulty_plan_is_not_drawn(s):
        import contextlib, io, os
        with contextlib.redirect_stdout(io.StringIO()):
            bad = plan(); bad["shots"][1]["join"] = "whip"; N = types.SimpleNamespace; s.assertTrue(D.gate(N())); s.assertTrue(D.gate(N(PLAN=plan()))); s.assertFalse(D.gate(N(PLAN=bad)))

    def test_final_render_and_preview_refuse_it(s):
        import os, subprocess, tempfile
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as d:
            Path(d, "toy.py").write_text(f"import sys; sys.path.insert(0, {str(root / 'tests/data')!r})\nfrom plan_clock import plan\nPLAN = plan(); PLAN['shots'][1]['join'] = 'whip'\nW, H, END, KEEP, PIC, SEEN, CH, F1, PLACE = 960, 540, 1, {{}}, {{}}, [], [], [], {{}}\nclass OPN: Q = 1.0\n")
            for c in (["produce", "toy", "w", "o.mp4"], ["preview", "toy", "o.mp4"]):
                r = subprocess.run([sys.executable, "-m", "stickman.cinema." + c[0], *c[1:]], cwd=d, env={**os.environ, "PYTHONPATH": str(root)}, capture_output=True, text=True); s.assertNotEqual(r.returncode, 0); s.assertIn("nothing was drawn", r.stderr); s.assertIn("whip", r.stdout)

    def test_the_plan_of_the_second_film_is_sound_and_its_sheet_was_not(s):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "films/kanabhula/code")); import film2_plan as F
        s.assertEqual(D.report(D.check(F.plan())), "no fault found"); s.assertTrue({"teleport", "camera too fast", "late question"} <= {f["kind"] for f in D.check(F.plan(True))})


class Finished(unittest.TestCase):
    """The same eye on a film module, without drawing."""
    def module(s, at=lambda T: (0, 0, 0), eye=lambda T: (0, 1.2, 4), hand=None):
        from stickman.cinema import body as B; F = types.SimpleNamespace(W=960, H=540, SEEN=[], CH=[(0, 2, "এক")]); S = B.body(.3, np.array([1., 0, 0]), np.array([0, 0, 1.]), face=60)[0]
        def fn(T): F.SEEN.append(("a", S, at(T))); return types.SimpleNamespace(eye=eye(T), at=(0, 1.0, 0), fov=40, sheets=[])
        F.F1 = [("one", 0, 2, fn)]
        if hand: F.HANDS = lambda T: [("a", "n", hand)]
        return {f["kind"] for f in D.film(F)}
    def test_good(s): s.assertEqual(s.module(), set())
    def test_teleport(s): s.assertIn("teleport", s.module(at=lambda T: (0 if T < 1 else 1.1, 0, 0)))
    def test_dizzy(s): s.assertIn("dizzy", s.module(eye=lambda T: (4 * np.sin(T * 1.5), 1.2, 4 * np.cos(T * 1.5))))
    def test_loose_grip(s): s.assertIn("loose grip", s.module(hand=(.5, 1.3, .1)))


if __name__ == "__main__": unittest.main()
