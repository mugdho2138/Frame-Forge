"""The black army: one uniform, four different men, armour built like real foot-soldier armour, in blocks."""
from japan import *; from feel import *
import cast3 as C3
RD, IR, IR2, ST2 = '9a2620', '1c1e23', '2b2e35', '6d727a'
FACES = [dict(s='c08d64', jaw=1.06, eye=.78, thick=1.3, stubble=.5), dict(s='b07a52', jaw=1.12, eye=.72, thick=1.6, nose=1.2, age=.7), dict(s='d0a077', jaw=.94, long=.3, eye=.9, thick=.9, gaunt=.5), dict(s='c8966c', jaw=1.0, eye=.8, thick=1.1, soft=.2)]
def trooper(v=0):
    k = K2(140 + v); f = dict(FACES[v]); s = f.pop('s'); g = lambda b, p, d, c, **q: k.box(b, p, d, c, **{**dict(kind=GLOSS, rough=.34, bev=.005), **q}); m = lambda b, p, d, c='8b9098', **q: k.box(b, p, d, c, **{**dict(kind=METAL, rough=.34, bev=.002), **q})
    jp_face(k, s, **f); C3.hair_shaven(k); kimono(k, '33363e', inner='8a8578', edge='17181c', sash='6a1d19', skin=s, sleeve=0, seed=20 + v); C3.short_robe(k, '33363e', s, .06, wrap='23252b', under='2a2c33')
    C3.feet(k, s, sock='1d1f25')
    if v == 1: [k.box(HEAD, (q*(1.2 + i)*PX, (.108 if i < 3 else .094 if i == 3 else .072), .2125), (PX, .020 if i < 3 else .030, .008), '17110e', kind=PIXEL, extra=.2, aux=1/PX, bev=0) for q in (-1, 1) for i in range(5)]; [k.box(HEAD, (x*PX, .045 - .012*abs(x), .2125), (PX, .05, .008), '17110e', kind=PIXEL, extra=.2, aux=1/PX, bev=0) for x in (-1, 0, 1)]
    if v == 2: [k.box(HEAD, ((-5.2 + .5*i)*PX, .30 - .5*PX*i, .2125), (.5*PX, .5*PX, .004), 'e6b9a0', kind=PIXEL, extra=.1, aux=1/PX, bev=0) for i in range(9)]
    if v == 3:                                                                                   # iron half mask with red cords
        k.box(HEAD, (0, .110, .008), (16*PX + .014, .150, .434), '26282e', kind=GLOSS, rough=.4); m(HEAD, (0, .188, .2275), (16*PX + .014, .012, .012), '8a7340'); g(HEAD, (0, .170, .236), (2.2*PX, .05, .024), '30333a'); [g(HEAD, (x*PX, .085, .2275), (.8*PX, .045, .006), '0c0d10') for x in (-3, -1.5, 0, 1.5, 3)]
    # ---- helmet: stepped iron plates, rim, rivets, gold hand, neck cloth, tied cord
    for i, (w, c) in enumerate(((29, IR), (28, IR2), (25, IR), (21.5, IR2), (18, IR), (14, IR2), (10, IR), (6, IR2), (3, '8a7340'))): g(HEAD, (0, .392 + .0265*i, 0), (w*PX, .0275, w*PX), c, rough=.36)
    g(HEAD, (0, .379, 0), (26*PX, .010, 26*PX), '6a241f')
    for a in (-1, 1):
        for j in range(9): [m(HEAD, p, (.013, .013, .013), '9aa0a8') for p in ((-.36 + .09*j, .394, a*.402), (a*.402, .394, -.36 + .09*j))]
        for i in range(6): w = (28, 25, 21.5, 18, 14, 10)[i]; m(HEAD, (0, .4185 + .0265*i, a*w*PX/2), (.020, .026, .012), '565b64'); m(HEAD, (a*w*PX/2, .4185 + .0265*i, 0), (.012, .026, .020), '565b64')
    crest(k, HEAD, (0, .440, 14.2*PX), .058, 'd9a441', 'hand')
    for i in range(7):
        for j in range(4): k.box(HEAD, (-.195 + .065*i, .350 - .058*j, -.232 - .012*j), (.060, .062, .014), ('24262c', '2e3038')[(i + j) % 2], bev=.002)
    for q in (-1, 1): [k.box(HEAD, (q*.2315, .375 - .036*j, .085 - .004*j), (.012, .034, .018), (RD, 'b8372f')[j % 2], bev=.002) for j in range(10)]
    if v != 3: k.box(HEAD, (0, .006, .195), (.07, .035, .035), RD, bev=.006); [k.box(HEAD, (q*.022, -.035, .215), (.014, .065, .012), RD, r=(0, 0, q*.25), bev=.002) for q in (-1, 1)]
    # ---- breastplate: overlapping lames, red lacing, rivets, crest
    for z in (1, -1):
        for i in range(8):
            w = .405 + .012*(i > 3); g(CHEST, (0, .535 - .054*i, z*(.142 + .002*i)), (w, .050, .034), (IR, '23252b')[i % 2]); m(CHEST, (0, .512 - .054*i, z*(.161 + .002*i)), (w, .004, .004), '4a4e57'); [k.box(CHEST, (-.17 + .034*j, .513 - .054*i, z*(.163 + .002*i)), (.012, .020, .006), RD, bev=.001) for j in range(11) if z < 0 or i > 4 or abs(-.17 + .034*j) > .115]
        for j in range(5): [g(HIP, (-.168 + .084*j, .005 - .052*i, z*(.152 + .006*i)), (.078, .048, .016), (IR, '23252b')[(i + j) % 2]) for i in range(5)]; [k.box(HIP, (-.168 + .084*j + a, .030 - .052*i, z*(.162 + .006*i)), (.009, .026, .006), RD, bev=.001) for i in range(5) for a in (-.022, .022)]
    for q in (-1, 1): [g(CHEST, (q*.222, .50 - .054*i, 0), (.030, .050, .25), (IR, '23252b')[i % 2]) for i in range(7)]; g(CHEST, (q*.135, .592, 0), (.085, .030, .31), IR2); m(CHEST, (q*.135, .585, .160), (.035, .035, .014), '8a7340'); g(CHEST, (q*.10, .632, 0), (.13, .030, .24), '3a2622')
    crest(k, CHEST, (0, .400, .176), .105, 'e2dbc9', 'hand')
    # ---- shoulder plates, mail sleeves, forearm splints
    for q in (1, -1):
        u, l, h = ARM[q]
        for i in range(6): o = .018*i; g(u, (q*(.058 + o*.42), .045 - .047*i, 0), (.036 + .10*(i == 0), .044, .235 + .006*i), (IR, '262930')[i % 2]); [k.box(u, (q*(.079 + o*.42 + .05*(i == 0)), .030 - .047*i, -.095 + .038*j), (.006, .024, .010), RD, bev=.001) for j in range(6)]
        for i in range(5):
            for j in range(6): [m(a_, p, (.012, .012, .004), ('4a4e57', '363a42')[(i + j) % 2]) for a_, p in ((u, (-.050 + .020*j, -.10 - .024*i, .073)), (u, (-.050 + .020*j, -.10 - .024*i, -.073)))]
        [m(l, (q*.068, -.115, -.048 + .024*i), (.012, .17, .015), ('767c86', '5a5f69')[i % 2]) for i in range(5)]; [m(l, (-.045 + .0225*i, -.115, .072), (.015, .17, .010), ('767c86', '5a5f69')[i % 2]) for i in range(5)]; [k.box(l, (0, y, 0), (.146, .016, .158), RD, bev=.003) for y in (-.045, -.185)]
        t, c, ft_ = LEG[q]
        for i in range(4): [g(t, (-.072 + .048*j, -.16 - .052*i, .105), (.044, .048, .012), (IR, '262930')[(i + j) % 2]) for j in range(4)]
        [m(c, (-.052 + .026*i, -.18, .084), (.017, .28, .014), ('767c86', '5a5f69')[i % 2]) for i in range(5)]; g(c, (0, -.022, .088), (.13, .06, .020), IR2); [k.box(c, (0, y, 0), (.156, .016, .172), RD, bev=.003) for y in (-.075, -.27)]
    # ---- belt, short sword, rice-ball rope across the chest, water gourd, flag on the back
    k.box(HIP, (0, .062, 0), (.468, .040, .330), '6a1d19', bev=.006); k.box(HIP, (-.05, .062, .172), (.07, .06, .03), RD, bev=.006); C3.two_swords(k, '141216', '8a7340')
    for i in range(9): u_ = i/8; k.box(CHEST, (-.20 + .39*u_, .50 - .42*u_, .188 - .010*abs(u_ - .5)), (.062, .048, .040), ('b9a274', 'a58e62')[i % 2], r=(0, 0, -.82), bev=.010) if v in (1, 2) else None
    k.box(HIP, (-.245, -.05, .04), (.075, .10, .075), '8a5e34', kind=WOOD, bev=.018); k.box(HIP, (-.245, .022, .04), (.04, .05, .04), '6b4526', kind=WOOD, bev=.008)
    k.box(CHEST, (0, .88, -.215), (.024, 1.70, .024), '3a2a1e', kind=WOOD); k.box(CHEST, (.15, 1.73, -.215), (.32, .020, .020), '3a2a1e', kind=WOOD); m(CHEST, (0, 1.75, -.215), (.04, .05, .04), 'd9a441')
    for j in range(13):
        for i in range(5): k.box(CHEST, (.035 + .056*i, 1.695 - .056*j, -.215 + .012*sin(j*.7 + v)), (.057, .057, .010), 'a02a22' if j in (0, 12) or i == 4 else '15161a', bev=0, kind=PIXEL, extra=.25, aux=16)
    for z in (1, -1): crest(k, CHEST, (.140, 1.40, -.215 + z*.020), .10, 'e2dbc9', 'hand')
    hands(k, s, fat=1.05); return k.mesh()
def yari():
    b = Build(); b.box(V(0, .15, 0), V(.032, 2.3, .032), '4a1a16', kind=GLOSS, rough=.3, bevel=.006); [b.box(V(0, y, 0), V(.038, .05, .038), '17181c', kind=GLOSS) for y in (-.95, -.4, .1, .6, 1.0)]; [b.box(V(0, 1.12 - .012*i, 0), V(.042, .008, .042), RD) for i in range(8)]
    [b.box(V(.034*cos(a), 1.10, .034*sin(a)), V(.014, .13, .014), ('b8372f', '8a241e')[i % 2], bevel=.002) for i, a in enumerate(np.arange(8)*pi/4)]; b.box(V(0, 1.20, 0), V(.050, .03, .050), 'a58a4a', kind=METAL, rough=.3); [b.box(V(0, 1.235 + .04*i, 0), V(.060 - .008*max(0, i - 3)*1.6, .041, .014), 'c9d0d6', kind=METAL, rough=.18, bevel=.001) for i in range(8)]; b.box(V(0, 1.36, 0), V(.010, .27, .020), 'eef2f5', kind=METAL, rough=.12, bevel=.001); return b.mesh()
def torch():
    b = Build(); b.box(V(0, .1, 0), V(.045, 1.5, .045), '4a3222', kind=WOOD); [b.box(V(0, .86 + .035*i, 0), V(.10, .03, .10), ('2a1c14', '3a281c')[i % 2]) for i in range(5)]; r = np.random.default_rng(1)
    for i in range(34): u = r.random(); w = .10*(1 - u)*r.uniform(.5, 1.); b.box(V(r.normal(0, .035*(1 - u*.6)), 1.04 + .34*u, r.normal(0, .035*(1 - u*.6))), V(w + .015, w + .02, w + .015), ('ffd070', 'ff9a34', 'ff6a1c')[min(2, int(u*3))], kind=GLOW, extra=1.7 - .7*u, bevel=0)
    return b.mesh()
for v in range(4): P[f'sol{v}'] = (M_(trooper, v) and (lambda v=v: trooper(v)), (1.02, .98, 1.06, 1.0)[v], dict(), [])
def man(s, act, grip, FIST, bar, STAND, v, x, z, yaw, y=0., q=-1, fire=False, mood='cold'):
    ax = (0, 1, .02); p = (q*.40, 1.12, .20); return act(s, f'sol{v}', T(x, y, z, 0, yaw), mood, mesh=M_(trooper, v), a={q: grip(q, p, ax), -q: hold(-q, (-q*.29, .95, .13), (0, -1, .15), (q, 0, 0))}, curl={q: 1.42, -q: 1.1}, thumb={q: (.9, .5), -q: (.8, .4)}, prop=[(M_(torch) if fire else M_(yari), bar(p, ax, .25 if fire else 0))], **STAND(.16, .05, .02))
