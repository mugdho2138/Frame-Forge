from sets import *; import sys, time
from frameforge.characters import folk as FK
SZ = dict(p=(640, 360), h=(1920, 1080)); GOLD_ = dict(sun=(-.60, .36, -.55), fog=.0045, shafts=.035, exp=.80, sun_color=(4.2, 2.5, 1.25), sky=((.80, .52, .38), (.10, .20, .44), (1.5, .72, .32), (.62, .42, .34), (.34, .38, .52), (.30, .23, .17)))
NIGHT_ = dict(fog=.012, exp=1.02, shafts=.03)
def who(s, n, M, prop=True, tint=(1, 1, 1), **over):
    f, sc, kw, pr = P[n]; kw = {**kw, **over}; B_ = kw.pop('B', None) if 'B' in kw else st(**kw); s.draw(M_(f), M @ X(sc), bones=B_, tint=tint)
    for p, m in (pr if prop is True else prop or []): s.draw(M_(p), M @ X(sc) @ m)
    return M @ X(sc), B_
def at(x, z, yaw=0., y=0.): return T(x, y, z, 0, yaw)
def face(M, B_, d=1., side=0., up=0.):
    H = M @ B_[HEAD]; p = lambda *a: (H @ np.array([*a, 1.]))[:3]; return p(side, .23 + up, .21 + d), p(0, .23, .21)
def base(cam, foc, ap, mood, c, r, **k):
    s = Film(); s.t = 1.; s.cam = (V(*cam[0]), V(*cam[1]), cam[2], foc); s.aperture = ap; look(s, mood, c, r, **k); s.sun_range = 90.; return s
dist = lambda a, b: float(np.linalg.norm(np.subtract(a, b)))
# --------------------------------------------------------- the young man in the dust
LIE = T(0, .165, .2) @ T(0, 0, 0, 0, pi/2 - .16) @ T(0, 0, 0, pi/2, 0, 0)
def lying(s, blink=.0, look_=(0, 0), **q):
    A = {1: hold(1, (.46, 1.52, .10), (-.25, 1, .02), (0, .0, 1), (1, -.5, -.2)), -1: hold(-1, (-.40, .98, .10), (-.2, 1, .0), (0, 0, 1), (-1, -.2, -.5))}
    return who(s, 't6', LIE, False, a=A, curl={1: .30, -1: .5}, thumb={1: (.3, .5), -1: (.4, .4)}, spine=(-.24, .0, 0), head=(-.10, 1.22, .0), blink=blink, brow=(-.1, .55), mouth=(.12, -.2, 0), look=look_, feet={1: (V(.17, .02, .02), 1.25, .3), -1: (V(-.15, .06, .02), 1.25, -.3)}, **q)
@lru_cache(None)
def debris():
    """The broken sword: splinters of steel, loose red string, chips."""
    g, r = Build(), np.random.default_rng(12)
    for i in range(16): x, z = .95 + r.normal(0, .34), -.42 + r.normal(0, .16); g.box(V(0, 0, 0), V(.030, .006, r.uniform(.05, .13)), 'dfe5ea', m=T(x, .022, z, r.uniform(-.2, .2), r.uniform(0, 6), r.uniform(-.3, .3)), kind=METAL, rough=.18, bevel=.002)
    P_ = [V(.55 + .05*i + .02*sin(i*2.1), .014 + .006*(i % 2), -.52 + .055*sin(i*.9)) for i in range(16)]; g.tube(P_, .008, RED, 6)
    return g.mesh()
def crowd(s):
    """Between the giant and the children: friends first, then the village."""
    for n, x, z, yw in (('daiki', -.75, -15.0, .04), ('bunta', .95, -14.6, -.06), ('kuma', 2.35, -15.1, -.12), ('nezu', 3.45, -14.7, -.18), ('kid1', -.05, -15.9, .02), ('kid2', -1.38, -15.8, .10), ('kid3', 1.66, -15.5, -.10), ('oldwoman', -2.0, -15.1, .12), ('farmer', -4.05, -15.7, .2), ('weaver', -3.15, -15.5, .16), ('carpenter', 4.75, -15.3, -.25), ('father2', .55, -17.3, 0), ('student', -.75, -17.4, 0), ('student', 5.6, -16.2, -.3)):
        if n == 'father2': continue
        kw = {}
        if n == 'daiki': kw = dict(a={1: hold(1, (.40, 1.12, .26), (.4, -.3, .8), (0, 0, -1)), -1: hold(-1, (-.40, 1.12, .26), (-.4, -.3, .8), (0, 0, -1))}, curl={1: 1.2, -1: 1.2}, brow=(-.1, .9), mouth=(0, -.3, .4))
        if n in ('kuma', 'nezu'): kw = dict(brow=(.1, .5), look=(0, 0))
        who(s, n, at(x, z, yw), P[n][3], **kw)
def army(s, z=10.5):
    for i in range(9): x = -7.2 + 1.8*i; who(s, 'soldier', at(x + .15*(i % 3), z + .5*(i % 2), pi), True); who(s, 'soldier', at(x + .9, z + 2.4 + .4*(i % 2), pi), True)
KUR = (.75, -8.2)
def one_eye(B, q, kw):
    B = np.array(B); C = st(**kw); [B.__setitem__(D[q], C[D[q]]) for D in (FK.SHUT, FK.LID, FK.LOLID, FK.EYE)]; return B
@lru_cache(None)
def dust_on():
    b, r = Build(), np.random.default_rng(4)
    for i in range(22): b.box(V((round(r.uniform(-7, 7)) + .5)*PX, .06 + round(r.uniform(0, 7))*PX + .014, .2125), V(PX, PX, .002), shade('c08f68', r.uniform(.93, 1.05)), bevel=0, kind=SKIN) if r.random() < .55 else None
    return b.mesh()
def s1():
    s = base(((0, 1, 5), (0, 0, 0), 40), 1, 0, 'golden', (.9, .3, -.4), 2.2, **{**GOLD_, 'exp': .17}); valley(s); s.draw(debris()); it = len(s.items); M, B_ = lying(s, .05, (0, -.1)); H = M @ B_[HEAD]
    e = {q: (H @ np.array([q*.105, .232, .212, 1.]))[:3] for q in (1, -1)}; up = 1 if e[1][1] > e[-1][1] else -1; hi = e[up]; shut = FK.SHUT[-up], FK.LID[-up]; mesh, m, b, *rest = s.items[it]
    b = np.array(b); b[shut[0]] = b[HEAD] @ T(-up*.105, .266, .2105) @ np.diag([1, .074, 1, 1]); b[shut[1]] = b[HEAD] @ T(-up*.105, .196, .2125); s.items[it] = (mesh, m, b, *rest); s.draw(dust_on(), H)
    n = H[:3, 2]; C = hi + n*1.15 + V(-.05, .05, 0); f = hi*.80 + e[-up]*.20 + H[:3, 1]*(-.045); s.cam = (V(*C), V(*f), 21, dist(C, hi)); s.aperture = .004; s.lamps = [(V(*(hi + n*.20 + V(-.02, .10, 0))), (9.0, 5.6, 3.0), .085), (V(*(hi + n*.5 + V(.3, .3, 0))), (.5, .5, .75), .5)]; return s, None
def s2():
    s = base(((0, 1, 5), (0, 0, 0), 40), 1, 0, 'golden', (.6, .5, 1.), 5., **{**GOLD_, 'exp': .74}); valley(s); s.draw(debris()); M, B_ = lying(s, .22, (.2, 0)); c, f = face(M, B_); army(s)
    s.draw(dust_on(), M @ B_[HEAD]); C = (f[0] + .30, .36, f[2] - 1.95); s.cam = (V(*C), V(f[0] - .50, .47, f[2] + .3), 40, dist(C, f)); s.aperture = .007; s.lamps = [(V(f[0] + .5, .9, f[2] - 1.6), (.34, .26, .18), 1.6)]
    return s, ('TETSU', 'The one they threw away', '鉄', 'l')
def s3():
    C = (-1.7, 1.05, 5.6); s = base((C, (.5, 5.3, -18), 60), 9., .004, 'golden', (0, 3, -9), 17., **GOLD_); valley(s); s.draw(debris()); lying(s, .3); crowd(s)
    who(s, 'kurogane', at(*KUR, pi + .05), True, a={}, head=(.05, 0, 0), feet={1: (V(.14, FOOT, .24), 0, .1), -1: (V(-.14, FOOT + .04, -.24), .35, -.1)}); s.lamps = [(V(-.5, 1.6, 3.), (.42, .32, .24), 3.), (V(.5, 2.2, -13.), (.7, .5, .35), 4.)]; return s, None
def s4():
    C = (.0, 1.25, -8.9); s = base((C, (.42, 1.42, -15), 50), 6.1, .009, 'golden', (0, 1.5, -15.5), 6.5, **{**GOLD_, 'exp': .92}); valley(s, 4.9); crowd(s); s.lamps = [(V(-1.8, 2.4, -11.6), (1.0, .72, .50), 4.5), (V(3., 2., -12.), (.50, .42, .42), 4.)]; return s, None
def s5():
    C = (-.45, 1.05, -5.0); s = base((C, (.62, 2.18, -8.2), 40), 3.2, .009, 'golden', (.6, 1.6, -9.5), 5., **{**GOLD_, 'exp': .84}); valley(s); crowd(s)
    who(s, 'kurogane', at(KUR[0] + .05, KUR[1], 1.05), True, a={-1: dict(rot=(-.25, 0, -.20), elbow=.55), 1: dict(rot=(.30, 0, .20), elbow=.45)}, curl={-1: .5, 1: .7}, spine=(.02, -.42, 0), head=(.05, -.72, .04), feet={1: (V(.16, FOOT, .10), 0, .24), -1: (V(-.16, FOOT, -.16), 0, -.26)})
    s.lamps = [(V(-1.9, 2.5, -5.6), (1.2, .80, .50), 3.2), (V(1.9, 2.6, -6.3), (.45, .55, .85), 2.4)]; return s, ('KUROGANE', 'Lord of the black army', '黒鉄', 'r')
# --------------------------------------------------------- the boy at the gate
BZ = GZ + 1.95; SEIZA = dict(hip=(0, -.50, -.04), feet={1: (V(.10, .075, -.20), 1.25, -.12), -1: (V(-.10, .075, -.20), 1.25, .12)})
def gate(s, open_=0., marks=0, holes=((0, 0, 0, 0, 0),), lamp=1., n=1500, seed=1):
    G, Rf = gate_world(); s.draw(G); s.draw(Rf, T(0, 0, GZ + .1)); s.draw(leaf(1), T(2.703, 0, GZ + .1, 0, open_)); s.draw(leaf(-1, marks), T(-2.703, 0, GZ + .1)); s.draw(drifts(seed, holes))
    s.draw(lamp_m(), T(3.12, 3.55, GZ + .95) @ X(1.5)); [s.draw(M_(hook), T(3.12, 3.62, GZ + .5))]
    if n: weather.flakes(s, 2., (0, 0, 3), n=n, half=(10, 4.5, 9), size=.024, speed=1., clear=1.1); weather.flakes(s, 3.3, tuple(s.cam[0]*[1, 0, 1]), n=500, half=(3, 2.2, 3), size=.014, speed=.9, clear=.6, seed=17)
def hook(): b = Build(); b.box(V(0, 0, 0), V(.05, .05, .95), '2a2d33', kind=STEEL, rough=.5, bevel=.008); b.box(V(0, -.03, .45), V(.025, .10, .025), '2a2d33', kind=STEEL, bevel=.004); return b.mesh()
TRAIL = tuple((.11*(-1)**i + .10*sin(i*.7), BZ + .75 + .50*i, .10, .16, .05) for i in range(20))
KN = (*TRAIL, (-.115, BZ - .16, .14, .30, .02), (.115, BZ - .16, .14, .30, .02), (0, BZ + .10, .22, .22, .04))
HAND1 = FK.ARM[1][2]
LMP = lambda k=1.: (V(3.12, 3.0, GZ + 1.15), (3.4*k, 1.65*k, .62*k), 1.25)
two_ = lambda: {1: hold(1, (.17, .66, .36), (-.45, .05, .90), (0, 1, .1)), -1: hold(-1, (-.20, .64, .34), (.10, .10, 1.), (0, 1, -.1))}
broken = lambda: props.katana(broken=.42)
def tip():
    """The snapped-off end of the blade."""
    b = Build(); n = 16; y = np.linspace(0, .36, n); w = .030*np.sqrt(np.clip(1 - ((y - .30)/.062).clip(0, 1)**2, .001, 1))
    for q in (1, -1): b.grid(np.stack([np.stack([q*.003 + 0*y, y, -.015 + 0*y], 1), np.stack([q*.0005 + 0*y, y, -.015 + w], 1)], 1), 'd8dee3', inside=np.stack([0*y, y, 0*y], 1), kind=METAL, rough=.22)
    return b.mesh()
def boy(s, x=0., z=BZ, yaw=pi, sword=True, y=.02, **q):
    pr = sword if sword is not True else []
    kw = dict(a=two_(), curl={1: .75, -1: 1.30}, thumb={-1: (.9, .5), 1: (.5, .5)}, head=(.02, 0, 0), brow=(.6, -.35), mouth=(.08, -.35, 0), spine=(.05, 0, 0), look=(0, .3), blink=0.); kw.update(SEIZA); kw.update(q); M = T(x, y, z, 0, yaw); M, B_ = who(s, 'kuro', M, pr, **kw)
    if sword is True:
        for h, f, d, back in ((-1, broken, V(.96, .20, .10), .135), (1, tip, V(.97, .10, .20), .05)): p = (B_[FK.ARM[h][2]] @ np.array([-h*.030, -.078, .0, 1.]))[:3]; s.draw(M_(f), M @ aim(p + unit(d)*back*(1 if h < 0 else -1), d) @ X(1.25))
    return M, B_
@lru_cache(None)
def flecks(seed=1):
    """Snow resting on hair and shoulders: he has been here for hours."""
    b, r = Build(), np.random.default_rng(seed)
    for i in range(70): b.box(V(round(r.uniform(-8, 8))*PX, .47 + r.uniform(1.4, 2.6)*PX, round(r.uniform(-14, 0))*PX + .19), V(PX*r.choice([1, 2]), PX*.9, PX*r.choice([1, 2])), 'e9f0f8', bevel=.003)
    return b.mesh()
def snowy(s, M, B_): s.draw(flecks(), M @ B_[HEAD])
def s6():
    C = (-3.3, 1.15, 10.6); s = base((C, (.25, 2.55, GZ), 41), dist(C, (0, 1, BZ)), .010, 'moon', (0, 3, 1), 14., **{**NIGHT_, 'exp': .80}); gate(s, 0, 0, KN, n=2300); M, B_ = boy(s); snowy(s, M, B_); s.lamps = [LMP(1.5), (V(.7, 1.1, BZ - .7), (.55, .34, .20), .9)]; return s, None
def s7():
    s = base(((0, 1, 0), (0, .8, BZ), 40), 1, .010, 'moon', (0, .9, BZ), 3.4, **{**NIGHT_, 'exp': 1.}); gate(s, 0, 0, KN, n=1700); M, B_ = boy(s, head=(-.10, .10, 0)); snowy(s, M, B_)
    _, f = face(M, B_); C = (.50, .86, GZ + .62); s.cam = (V(*C), V(.10, .80, BZ), 47, dist(C, f)); s.lamps = [(V(1.55, 1.75, GZ + .75), (1.9, 1.0, .46), 1.5), (V(-1.3, 1.3, BZ - .6), (.20, .34, .62), 1.8)]; return s, ('THE BOY', 'Nobody knows his name', '童', 'l')
def s8():
    C = (-1.14, 1.12, BZ + 1.80); s = base((C, (.36, 1.30, GZ), 43), dist(C, (.35, 1.4, GZ - .7)), .009, 'moon', (0, 1.4, -1.), 5., **{**NIGHT_, 'exp': .92}); gate(s, -1.22, 0, KN, n=1300); M, B_ = boy(s, .0, head=(-.16, 0, 0)); snowy(s, M, B_)
    who(s, 'genzo_young', at(.33, GZ - .70, -.30), True, (.10, .10, .13), head=(.10, 0, 0)); s.draw(M_(dimlamp), T(1.29, 2.12, GZ - 2.3) @ X(1.25)); s.draw(M_(post), T(1.29, 0, GZ - 2.55))
    s.lamps = [(V(1.30, 1.70, GZ - 1.95), (4.8, 2.4, .9), 1.5), LMP(.35)]; return s, ('THE MASTER', 'Keeper of the closed gate', '師', 'r')
def dimlamp(): return props.paper_lantern(light=1.1)
def post(): b = Build(); slab(b, (0, 1.15, 0), (.14, 2.3, .14), '3e281b', 'log'); slab(b, (0, 2.24, .16), (.08, .08, .50), '3e281b', 'log'); return b.mesh()
def aim(o, d, edge=(0, -1, 0)): y = unit(np.array(d, float)); x = unit(np.cross(y, edge)); z = np.cross(x, y); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, z, o; return m
def s9():
    z = GZ + .84; x = -.62; MM = T(x, .02, z, 0, pi) @ X(.72); Q = V(-.435, .77, GZ + .185); C = (.66, .93, GZ + .42); s = base((C, (-.50, .82, GZ + .60), 50), 1, .007, 'moon', (-.3, .7, GZ + .5), 2.6, **{**NIGHT_, 'exp': 1.}); gate(s, 0, 3, ((x - .1, z + .1, .24, .34, .02),) + KN, n=700)
    Hw = V(-.52, .74, GZ + .50); inv = np.linalg.inv(MM); loc = (inv @ np.array([*Hw, 1.]))[:3]
    M, B_ = boy(s, x, z, sword=[], a={1: hold(1, loc, (-.95, -.1, .25), (.1, -1, 0), (1, -.5, -.2)), -1: hold(-1, (-.16, .62, .20), (.5, -.3, .8), (0, -1, 0))}, curl={1: 1.35, -1: .5}, thumb={1: (.9, .5)}, head=(.04, -.50, 0), look=(0, -.1), brow=(.5, .1), mouth=(0, -.35, .2), spine=(.08, -.30, 0)); snowy(s, M, B_)
    p = (M @ B_[HAND1] @ np.array([-.02, -.085, 0, 1.]))[:3]; d = Q - p; L_ = np.linalg.norm(d); d = d/L_; s.draw(M_(broken), aim(Q - d*(.298*1.1*.72*1.25/1.1 + .0), d) @ X(.72*1.25))
    _, f = face(M, B_); s.cam = (*s.cam[:3], dist(C, f)); s.lamps = [(V(.55, 1.75, GZ + .55), (1.5, .80, .36), 1.3), (V(.5, .9, BZ), (.16, .26, .46), 1.6)]; return s, None
def s10():
    steps = tuple((.35 + .22*i + .12*(-1)**i, BZ - .35 + .42*i, .11, .17, .04) for i in range(14)); C = (-.35, 2.05, GZ + 5.6); s = base((C, (-.10, 1.45, GZ), 50), 5.0, .006, 'snow', (0, 1.5, -1), 7., sun=(-.50, .42, .75), sun_color=(3.3, 1.95, 1.2), exp=.90, fog=.008, shafts=.12, sky=((.86, .62, .60), (.26, .36, .60), (1.3, .75, .5), (.80, .66, .68), (.36, .42, .58), (.30, .30, .36)))
    gate(s, 0, 99, ((-.30, BZ - .9, .14, .30, .02), (-.07, BZ - .9, .14, .30, .02), (-.18, BZ - .62, .22, .22, .04)) + steps, n=260); s.draw(M_(broken), T(-1.02, .33, BZ - .55, pi/2 - .10, .9, .0) @ X(1.25)); return s, 'TITLE'
