"""The movement tests: one steady camera each, whole bodies, 3 to 5 seconds. Always looked at before a film is made.

    python -m stickman.cinema.suite check                 # every joint of every frame at 30 and 60 a second
    python -m stickman.cinema.preview stickman.cinema.suite out.mp4 --fps 30 --height 480
"""
import sys
import numpy as np
from stickman.cinema import rig, gait, qa, perform as pf
from stickman.cinema.faces import Face
from stickman.cinema.nature import Soup, hexc
from stickman.cinema.world import Lamp, Place, Sheet, CLAY, WOOD, PLAIN
from stickman.cinema.rig import TALL, FOOT, Light, Look, Who
from stickman import stick

stick.PROPS.setdefault("grip", lambda p, x, y, P: None)   # a closed hand; the thing itself stands in the place
rig.PEOPLE.setdefault("tester", Who(Look(name="tester", skin="d79c6c", low="none", scarf=""), top="3e6b58", legs="4a4f5c", feet="shoe", hair="sajib", neck="knit"))
H, W = 540, 960; WHO = "tester"
class OPN: Q = 1.0
KEEP, PIC, SEEN = {}, {}, []
EYE = np.array([.2, 1.15, 4.3]); LAMP = [Lamp("sun", (-.5, .8, .7), (0, 0, 0), (2.0, 1.9, 1.7), size=9)]; SKY = np.full((32, 64, 3), (.52, .56, .62), "f4"); LI = Light(key=(-.5, .55, .6), key_c=(1, .95, .86), amb=(.55, .56, .60), rim_k=.3)
ONE = lambda x=0., y=0., z=0., yaw=0.: np.array([[x, y, z, np.radians(yaw), 1, 1, 1, 1, 0, 0]], "f4")


def mesh(build):
    s = Soup(); build(s); return s.done()[:2]


def base(s):
    s.box((0, -.05, 0), (9, .1, 5), hexc("8a7c68"), WOOD); s.box((0, 1.4, -1.3), (9, 2.9, .05), hexc("93a59b"), CLAY)
    for x in np.arange(-3, 3.1, .5): s.box((x, .002, .9), (.012, .006, 1.2), hexc("5b5145"), PLAIN)


def room(name, extra=None):
    if name not in KEEP: v, i = mesh(lambda s: (base(s), extra and extra(s))); KEEP[name] = v, i, ONE()
    return KEEP[name]


def show(meshes, who, at=(.0, .78, 0), fov=26): return Place(meshes, LAMP, who, tuple(EYE), at, fov, SKY, 1.0, 0, .9, 0.0, focus=4.3, exposure=1.0)
def person(S, at, act, prop="", front=0.0):
    px = min(2500, max(300, int(1.15 * F_H() * TALL / (2 * 4.3 * np.tan(np.radians(13)))))); from dataclasses import replace
    q = Sheet(rig.draw_skel(WHO, S, replace(act, prop=prop), px, LI), tuple(at), TALL, FOOT, 1.0); return pf.nearer(q, EYE, front) if front else q
def F_H(): return H


CLIPS = {}
def clip(name, fps, make):
    if (name, fps) not in CLIPS: CLIPS[name, fps] = make()
    return CLIPS[name, fps]


# ---- the performances (time from 0)
def P_turn():
    P = pf.Performer(face=25); e = P.turn(.5, 150); P.turn(e + .7, 40); return P, Face("calm", 2).look(.45, .8).look(1.0, 0).to(e + .5, "wonder", .7).look(e + .6, -.8).look(e + 1.2, 0), []
def P_seat():
    P = pf.Performer(at=(-.05, 0, 0), face=52); P.sit(.5, .40); P.stand(2.9); return P, Face("tired", 5).to(1.6, "content").to(2.8, "calm"), []
def P_stairs():
    P = pf.Performer(at=(-1.05, 0, 0), face=8); P.walk_to(.3, [(-.68, .16, 0), (-.40, .32, 0), (-.12, .48, 0), (.16, .64, 0), (.52, .64, 0)]); return P, Face("calm", 9).look(.2, .2, -.8).look(3.0, .3, 0), []
OPEN = pf.Curve(0.0).to(1.30, 66, 1.05, .56).to(3.3, 0, .9, .45)
FR = (.92, 0, -.10); HANDLE = lambda t: pf.turned((-.46, .93, .020), float(OPEN(t)), FR)   # taken from the door that is drawn
def P_fridge():
    P = pf.Performer(at=(.05, 0, .02), face=22); P.front = "R"; P.reach("R", .5, HANDLE, 1.18).hold("R", 1.18, 2.55).free("R", 2.55); P.glance(.25, -6).glance(2.4, -8); return P, Face("calm", 4).look(.3, .9, .05).to(1.9, "surprise").look(1.8, .9, -.1).to(2.7, "worry", .9).look(2.8, .7, -.25), [("R", HANDLE)]
PH = pf.Curve((.36, .74, .10)).to(1.25, (.17, 1.02, .24), .75, .42); PHONE = lambda t: PH(t)
def P_phone():
    P = pf.Performer(at=(-.02, 0, 0), face=58); P.front = "R"; P.reach("R", .4, PHONE, 1.05).hold("R", 1.05, 4.2); return P, Face("calm", 6).look(.3, .5, -.6).look(1.6, .25, -.45).to(2.0, "doubt").to(2.9, "smile"), [("R", PHONE)]
def P_moods():
    P = pf.Performer(face=72); P.bow(1.0, -.07, .25).bow(1.7, .06, 1.1); return P, Face("content", 3).look(.8, .7, .1).to(.95, "surprise").to(2.1, "worry", .9).look(2.3, -.5, -.2).to(3.2, "relief" if "relief" in () else "content").look(3.3, 0, 0), []
def play(name, make, t):
    P, f, h = clip(name, 0, make); S, at, I = P.pose(t, EYE); return P, S, at, f.act(t), I
simple = lambda name, make: lambda t: (lambda q: show([room("plain")], [person(q[1], (q[2][0], 0, q[2][2]), q[3])]))(play(name, make, t))


def stairs(t):
    def st(s): [s.box((-.70 + .28 * i + (1.5 if i == 3 else 0) / 2 - (.0 if i < 3 else .0), .08 + .08 * i, 0), (.28 + (1.5 if i == 3 else 0), .16 + .16 * i, .9), hexc("b59b78"), WOOD) for i in range(4)]
    _, S, at, a, _ = play("stairs", P_stairs, t); return show([room("stairs", st)], [person(S, (at[0], 0, at[2]), a, front=.50)], (-.1, 1.12, 0), 34)
def seat(t):
    def ch(s): f = pf.flat(52); c = np.array([-.05, 0, 0]) - f * .36; s.box(c + [0, .37, 0], (.34, .04, .34), hexc("8c5a34"), WOOD, np.radians(-52)); [s.box(c + [x * .14, .175, z * .14], (.035, .35, .035), hexc("6d4426"), WOOD) for x in (-1, 1) for z in (-1, 1)]
    _, S, at, a, _ = play("seat", P_seat, t); return show([room("seat", ch)], [person(S, (at[0], 0, at[2]), a, front=.36)])
def fridge(t):
    def body(s): x, z = FR[0] - .27, FR[2] - .27; s.box((x, .06, z), (.54, .12, .48), hexc("b9c0c2"), PLAIN); s.box((x, .80, z - .235), (.54, 1.40, .03), hexc("dfe6e8"), PLAIN); [s.box((x + q * .255, .80, z), (.03, 1.40, .48), hexc("c9d0d2"), PLAIN) for q in (-1, 1)]; s.box((x, 1.50, z), (.54, .04, .48), hexc("c9d0d2"), PLAIN); [s.box((x, y, z), (.48, .012, .42), hexc("aeb9bd"), PLAIN) for y in (.45, .80, 1.12)]; s.box((x - .1, .53, z + .05), (.10, .15, .10), hexc("b0452e"), PLAIN); s.box((x + .1, .87, z + .05), (.13, .12, .12), hexc("d9b24a"), PLAIN)
    def leaf(s): s.box((-.27, .84, -.022), (.54, 1.36, .044), hexc("d3dadc"), PLAIN); s.box((-.46, .93, .020), (.018, .26, .018), hexc("5c6468"), PLAIN); [s.box((-.46, y, .010), (.018, .02, .03), hexc("5c6468"), PLAIN) for y in (.82, 1.04)]
    if "leaf" not in KEEP: KEEP["leaf"] = mesh(leaf)
    P, S, at, a, _ = play("fridge", P_fridge, t); v, i = KEEP["leaf"]; door = (v, i, ONE(*FR, yaw=float(OPEN(t)))); return show([room("fridge", body), door], [person(S, (at[0], 0, at[2]), a, "grip" if P.held("R", t) else "", front=.62)], (.25, .82, 0), 28)
def phone(t):
    P, S, at, a, I = play("phone", P_phone, t); c = PHONE(t)
    if "phone" not in KEEP: KEEP["phone"] = mesh(lambda s: (s.box((0, .035, 0), (.075, .15, .012), hexc("20242a"), PLAIN), s.box((0, .035, .007), (.064, .132, .002), hexc("7fb4d8"), PLAIN)))
    if "stand" not in KEEP: KEEP["stand"] = (*mesh(lambda s: s.box((.36, .35, .06), (.22, .70, .22), hexc("8c5a34"), WOOD)), ONE())
    v, i = KEEP["phone"]; return show([room("plain"), KEEP["stand"], (v, i, ONE(*(c + [0, 0, .02]), yaw=150))], [person(S, (at[0], 0, at[2]), a, "grip" if P.held("R", t) else "")])
def moods(t): P, S, at, a, _ = play("moods", P_moods, t); return show([room("plain")], [person(S, (at[0], 0, at[2]), a)], (0, 1.12, 0), 15)
def going(name, sec, **k):
    def f(t):
        S, x = clip(name, 60, lambda: gait.go(name, sec, 60, **k)); i = min(len(S) - 1, round(t * 60)); return show([room("plain")], [person(S[i], (x[i] - (x[-1]) / 2, 0, 0), clip(name + "f", 0, lambda: Face("calm", 7)).act(t))], (.0, .78, 0), 30 if name == "walk" else 50)
    return f


T0, F1 = 0.0, []
for _n, _d, _f in (("walk", 4.2, going("walk", 4.2, start=.7, stop=.9)), ("run", 3.4, going("run_fast", 3.4, start=.7, stop=.9)), ("turn", 4.6, simple("turn", P_turn)), ("seat", 4.6, seat), ("stairs", 4.0, stairs), ("fridge", 4.4, fridge), ("phone", 4.2, phone), ("moods", 4.4, moods)):
    F1.append((_n, T0, T0 + _d, (lambda fn, a: lambda T: fn(T - a))(_f, T0))); T0 += _d
END, PLACE = T0, {n: i for i, (n, *_) in enumerate(F1)}


def whole(q, T): return q[0][3] if q else np.zeros((H, W, 3), "u1")


def check():
    bad = 0
    for fps in (30, 60):
        for name, sec, k in (("walk", 4.2, dict(start=.7, stop=.9)), ("run_fast", 3.4, dict(start=.7, stop=.9))): f = qa.check(*gait.go(name, sec, fps, **k), fps); bad += len(f); print(f"{name} {fps}:", f or "good")
        for name, make, d in (("turn", P_turn, 4.6), ("seat", P_seat, 4.6), ("stairs", P_stairs, 4.0), ("fridge", P_fridge, 4.4), ("phone", P_phone, 4.2), ("moods", P_moods, 4.4)):
            P, face, held = make(); f = pf.critic(P, 0, d, fps, EYE, held); f += [(i / fps, *x) for i, *x in qa.face(face.controls(np.arange(0, d, 1 / fps)))]
            for side, h in held:
                ts = np.arange(0, d, 1 / fps); hand = [P.pose(t, EYE)[2]["J"][side]["palm"] for t in ts]; f += qa.grip(hand, [h(t) for t in ts], [P.held(side, t) for t in ts])
            bad += len(f); print(f"{name} {fps}:", f[:4] if f else "good")
    return bad


if __name__ == "__main__": sys.exit(bool(check()))
