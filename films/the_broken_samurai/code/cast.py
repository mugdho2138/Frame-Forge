"""Private cast of The Samurai of Broken Things. Nothing here belongs in the public engine."""
import numpy as np
from math import sin, cos, pi
from frameforge.core.engine import V, T, unit
from frameforge.core.modeling import *
from frameforge.characters.folk import *
from frameforge.characters.wardrobe import kimono, haori, straw_hat, armour
from frameforge.environment import props
Build.fine = True
RED, GOLD, INK = 'b3241e', 'e0aa3a', '17120f'

def bez(P, n=9):
    P = [V(*p) for p in P]; out = []
    for t in np.linspace(0, 1, n):
        Q = P
        while len(Q) > 1: Q = [q + (r - q)*t for q, r in zip(Q, Q[1:])]
        out.append(Q[0])
    return np.array(out)
def lock(k, P, w0, w1, c, out=(0, 0, 1), d=.030, n=9, tone=1., belly=.0, bone=HEAD):
    """One smooth tapered lock: flattened section, broad root, fine tip. P is a curve."""
    p = bez(P, n); g = np.gradient(p, axis=0); R = []; a = np.arange(8)*pi/4 + pi/8
    for i in range(n):
        t = i/(n - 1); y = unit(g[i]); o = np.asarray(out(t) if callable(out) else out, float); z = unit(o - y*(o @ y)); x = np.cross(y, z); g0 = min(1, .45 + 4*t); w = (w0 + (w1 - w0)*t**1.6 + belly*sin(pi*t))/2*g0; e = d*(1 - .55*t)/2*min(1, .30 + 5*t)
        R.append(p[i] + w*np.cos(a)[:, None]*x + e*np.sin(a)[:, None]*z)
    b = k.on(bone); b.grid(np.array(R), shade(c, tone), closed=True, inside=p, kind=GEN, rough=.40)
    for i in (0, -1): b.fan(R[i], g[i]*(1 if i else -1), shade(c, tone*.9), kind=GEN, rough=.5)

def section(hx, z0, z1, n=44, p=5.):
    a = np.arange(n)*2*pi/n; c, s_ = np.cos(a), np.sin(a); r = (np.abs(c)**p + np.abs(s_)**p)**(-1/p); return np.stack([hx*r*c, (z0 + z1)/2 + (z1 - z0)/2*r*s_], 1)
def jp_face(k, s='d2a079', eyes='2a1a12', brow='14100e', jaw=1., long=0., soft=0., eye=1., tilt=.05, nose=1., thick=1., age=0., stubble=0., lip=None, fold=1., gaunt=0., lash=0.):
    """Japanese face from references. soft=0 is an adult man: long lower face, strong jaw angle, brow ridge, fuller nose.
    soft=1 is a woman or child: shorter lower face, narrow chin, smooth forehead, small nose."""
    B = lambda p, d, c, **q: k.box(HEAD, p, d, c, kind=q.pop('kind', SKIN), **q); lo = -.006 - .022*long + .024*soft; j = jaw*(1 - .10*soft)
    Y = [lo, lo + .008, lo + .028, .072, .112, .160, .215, .262, .330, .405, .448]; H = [.066*j, .092*j, (.132 - .03*soft)*j, (.163 - .010*soft)*j, .188*j**.8, .2015 - .006*gaunt, .2075, .2060, .2045, .2030, .196]
    F = [.170, .186, .197, .2015, .2015, .2015, .2020, .2030 + .004*(1 - soft), .2025, .198, .188]; K = [.02, -.03, -.09, -.140, -.170, -.185, -.195, -.198, -.200, -.196, -.186]
    R = np.array([[V(x, y, z) for x, z in section(h, z0, z1)] for y, h, z1, z0 in zip(Y, H, F, K)]); b = k.on(HEAD); b.grid(R, s, closed=True, kind=SKIN, rough=.55); b.fan(R[0], V(0, -1, .1), shade(s, .9), kind=SKIN); b.fan(R[-1], V(0, 1, 0), s, kind=SKIN)
    k.box(CHEST, (0, NECK - .02, -.005), (.185 - .03*soft, .17, .18 - .02*soft), shade(s, .90), bev=.035, kind=SKIN)
    if soft < .5: [k.box(CHEST, (q*.045, NECK - .055, .085), (.014, .10, .014), shade(s, .84), r=(0, 0, -q*.3), kind=SKIN, bev=.005) for q in (-1, 1)]
    eh = .044*eye + .010*soft
    for q in (-1, 1):
        B((q*.213, .218, -.012), (.034, .108, .074), shade(s, .97), bev=.013); B((q*.229, .218, .002), (.010, .066, .040), shade(s, .76), bev=.004)
        B((q*.102, .226, .2005), (.106, eh + .020, .008), shade(s, .84), r=(0, 0, q*tilt), bev=.006); B((q*.102, .226, .2040), (.092, eh, .008), 'ece6dc', r=(0, 0, q*tilt), kind=GLOSS, rough=.22, bev=.004)
        e = EYE[q]; k.box(e, (-q*.003, -.006, -.002), (.040, .046, .006), shade(eyes, 1.), kind=GLOSS, rough=.12, bev=.004); k.box(e, (-q*.003, -.013, -.0002), (.034, .026, .005), shade(eyes, 1.9), kind=GLOSS, rough=.12, bev=.003); k.box(e, (-q*.003, -.006, .0014), (.020, .024, .005), '060404', kind=GLOSS, rough=.08, bev=.002); k.on(e).box(V(-.010, .004, .0052), V(.007, .007, .002), 'ffffff', bevel=.001, kind=GLOW, extra=.35)
        k.box(SHUT[q], (0, -.5, .004), (.100, 1., .012), shade(s, .95), kind=SKIN, bev=0.); l = LID[q]
        k.box(l, (0, .0005, .0085), (.100, .0055 + .003*lash, .011), '1a100c', r=(0, 0, q*tilt), kind=GEN, bev=.002); k.box(l, (0, .011, .0065), (.104, .017*fold, .012), shade(s, .955), r=(0, 0, q*tilt), kind=SKIN, bev=.006); k.box(l, (0, .0215, .0055), (.096, .003, .009), shade(s, .80), r=(0, 0, q*tilt*1.6), kind=SKIN, bev=.001)
        k.box(LOLID[q], (0, -.013, .003), (.098, .014, .010), shade(s, .955), r=(0, 0, q*tilt), kind=SKIN, bev=.004)
        t = .021*thick; k.box(BROW[q], (-q*.020, -.001, 0), (.062, t, .013), brow, r=(0, 0, q*.05), kind=GEN, rough=.8, bev=.004); k.box(BROW[q], (q*.030, .002, -.001), (.056, t*.86, .012), brow, r=(0, 0, q*.03), kind=GEN, rough=.8, bev=.004); k.box(BROW[q], (q*.060, -.001, -.002), (.024, t*.55, .010), brow, r=(0, 0, -q*.28), kind=GEN, rough=.8, bev=.003)
        if soft < .5: B((q*.100, .270, .2015), (.112, .016, .011), shade(s, .985), bev=.006)                                    # brow ridge
        if gaunt: B((q*.140, .110, .2005), (.075, .060, .004), shade(s, 1 - .12*gaunt), r=(0, 0, q*.3), bev=.002)
        if age > .3: B((q*.078, .118, .2025), (.005, .066, .004), shade(s, .76), r=(0, 0, q*.32), bev=.001); B((q*.102, .186, .2035), (.080, .004, .003), shade(s, .76), bev=.001); [B((q*.186, .226 + (i - 1)*.013, .1965), (.022, .0035, .005), shade(s, .76), r=(0, 0, q*(i - 1)*-.35), bev=.001) for i in range(3)]
    if age > .6: [B((0, .330 + i*.024, .2045), (.21 - .03*i, .004, .003), shade(s, .80), bev=.001) for i in range(3)]
    w = nose*(1 - .22*soft)                                                                                                    # low bridge, rounded tip, real wings
    ny, nh, nz = (.232, .208, .184, .164, .151, .142, .1365), (.013, .015, .018, .0235, .0275, .0265, .018), (.2035, .2085, .2160, .2265, .2310, .2260, .2120)
    th = np.linspace(-pi/2, pi/2, 15); N = np.array([[V(h*w*np.sign(sin(a))*abs(sin(a))**.8, y - .003*cos(a), .1995 + (z - .1995)*(1 - .25*soft)*cos(a)**.8) for a in th] for y, h, z in zip(ny, nh, nz)]); bb = k.on(HEAD); bb.grid(N, shade(s, 1.03), inside=np.array([V(0, y, .19) for y in ny]), kind=SKIN, rough=.5); bb.fan(N[-1], V(0, -1, .2), shade(s, .86), kind=SKIN)
    [B((q*.0115*w, .1375, .2145), (.010, .004, .010), shade(s, .42), bev=.001) for q in (-1, 1)]
    B((0, .124, .2030), (.014, .018, .003), shade(s, .92), bev=.001); L = lip or shade(s, .80); W = .094 - .016*soft
    k.box(MOUTH, (0, 0, -.003), (W, .007, .010), '3a1a16', kind=GEN, bev=.002); k.box(MOUTH, (0, .0075, -.002), (W*.96, .010, .011), L, kind=SKIN, bev=.004); k.box(JAW, (0, -.0105, -.002), (W*.78, .013, .013), shade(L, 1.10), kind=SKIN, bev=.005)
    for q in (-1, 1): k.box(LIPS[q], (-q*.006, 0, -.003), (.014, .007, .009), shade(L, .82), kind=SKIN, bev=.002)
    B((0, .070, .1995), (.056, .006, .005), shade(s, .87), bev=.002)
    if stubble:
        for i in range(int(900*stubble)):
            x, y = k.r.uniform(-.165, .165), k.r.uniform(.012, .130)
            if abs(x) < .055 and .078 < y < .118 or abs(x) > .10 + y*.6: continue
            B((x, y, .2020), (.0020, .0030, .0012), shade(s, k.r.uniform(.55, .72)), bev=.0002, kind=GEN)

def cap(k, c, y=.452): k.box(HEAD, (0, y, -.020), (.414, .080, .384), shade(c, .62), kind=GEN, rough=.6, bev=.034); k.box(HEAD, (0, .335, -.092), (.412, .26, .200), shade(c, .62), kind=GEN, rough=.6, bev=.045); k.box(HEAD, (0, .447, .10), (.404, .046, .200), shade(c, .62), kind=GEN, rough=.6, bev=.018)
def swept(k, c='16110f', knot='tail', loose=3, line=.0, wild=0., tie=RED, grey=0., seed=7, L=1.):
    """Sohatsu: unshaven, everything combed back off the forehead and tied. knot: tail, whisk (chasen) or fold (topknot)."""
    r = np.random.default_rng(seed); cap(k, c); C = lambda: shade('a9a59c', r.uniform(.85, 1.1)) if r.random() < grey else c; T0 = V(0, .505, -.170); up = lambda t: (0, 1 - .3*t, .9*(1 - t)**2 - .8*t)
    for i in range(13):
        x = -.186 + .031*i; h = .398 + line + .030*(abs(x)/.19)**2 - .010*cos(x*30); j = r.normal(0, .004 + .010*wild)
        lock(k, [(x, h, .196 - .03*(abs(x)/.19)**4), (x*1.02 + j, .505 + .03*(1 - abs(x)/.2) + abs(j), .175), (x*.85 + j, .570, .0), (x*.25, T0[1], T0[2])], .043, .020, C(), up, .034, 10, r.uniform(.82, 1.22), belly=.006)
    for q in (-1, 1):
        for i in range(6): y = .395 - .038*i; lock(k, [(q*.203, y, .158 - .022*i), (q*(.236 + .01*wild*r.random()), y + .02, .02), (q*.215, .40 - .012*i, -.16), (q*.03, T0[1] - .01, T0[2] - .03)], .046, .020, C(), lambda t: (q*(1 - t) + .001, .15, -1.2*t), .028, 9, r.uniform(.82, 1.18), belly=.006)
        lock(k, [(q*.204, .345, .118), (q*.213, .270, .122), (q*.208, .178, .116)], .044, .008, c, (q, 0, 0), .016, 7)                 # sideburn
    for i in range(9): x = -.17 + .0425*i; lock(k, [(x, .085 + .02*abs(x)/.17, -.188), (x*1.02, .24, -.236), (x*.7, .42, -.245), (x*.15, T0[1] - .015, T0[2] - .04)], .050, .020, C(), (0, .1, -1), .030, 9, r.uniform(.82, 1.18), belly=.006)
    for i in range(3): k.box(HEAD, tuple(T0 + V(0, .012 + .013*i, -.030 - .010*i)), (.062, .015, .062), shade(tie, 1.1 if i % 2 else .85), r=(-.65, 0, 0), bev=.006)
    n = 15
    for i in range(n):
        a = r.uniform(-1, 1); b_ = r.uniform(-1, 1); q0 = T0 + V(.018*a, .035, -.050 + .015*b_)
        if knot == 'tail': P = [q0, q0 + V(.03*a, .075, -.055), q0 + V(.055*a, -.02, -.130), q0 + V((.075 + .05*wild)*a, -.23*L*r.uniform(.75, 1.05), -.115 + .03*b_)]
        elif knot == 'whisk': P = [q0, q0 + V(.01*a, .060, -.012), q0 + V(.045*a, .125, -.010 + .03*b_), q0 + V(.085*a, .150 + .03*r.random(), -.020 + .07*b_)]
        else: P = [q0, q0 + V(.012*a, .080, -.020), q0 + V(.020*a, .085, .10), q0 + V(.026*a, .045 + .01*b_, .215)]
        lock(k, P, .030, .009 if knot != 'fold' else .020, C(), (0, .5, -1) if knot == 'tail' else (0, 1, .4), .026, 9, r.uniform(.8, 1.2))
    for i in range(loose):                                                                          # a few strands escape at the hairline
        x = (.052, -.090, .118, -.040, .150, -.140)[i]; g = np.sign(x); lock(k, [(x*.8, .430, .186), (x*.95, .462, .226), (x*1.15 + .012*g, .390, .230), (x*1.28 + .020*g, .322 - .010*(i % 3), .212)], .030, .005, c, (0, .2, 1), .012, 9)
def cropped(k, c='17110f', seed=3, front=.352, tuft=True, tie='6a5a48'):
    """Village boy: hair hacked short with a knife, ears and forehead showing, a tuft tied on top."""
    r = np.random.default_rng(seed); cap(k, c)
    for j in range(5):
        for i in range(7): x = -.180 + .060*i + r.normal(0, .008); z = .170 - .085*j; lock(k, [(x*.8, .485, z + .02), (x, .535 + r.uniform(0, .02), z + .01), (x*1.10, .500 + r.uniform(0, .03), z - .05 + .03*r.normal())], .070, .012, c, (0, 1, .1), .034, 6, r.uniform(.8, 1.2))
    for i in range(8): x = -.175 + .050*i; lock(k, [(x*.9, .490, .175), (x + .006, .468, .222), (x + r.normal(0, .010), front + r.uniform(-.004, .034), .214)], .056, .016, c, (0, .2, 1), .024, 6, r.uniform(.82, 1.2))
    for q in (-1, 1): [lock(k, [(q*.200, .470, .135 - .062*i), (q*.226, .40, .135 - .062*i), (q*.214, (.300 if i < 3 else .22) + r.uniform(-.02, .02), .130 - .064*i)], .068, .020, c, (q, 0, 0), .026, 6, r.uniform(.8, 1.2)) for i in range(5)]
    for i in range(7): x = -.18 + .06*i; lock(k, [(x, .470, -.190), (x, .34, -.232), (x*.95, .135 + r.uniform(-.02, .02), -.200)], .070, .022, c, (0, 0, -1), .034, 7, r.uniform(.8, 1.2))
    if tuft: k.box(HEAD, (0, .545, -.09), (.050, .024, .050), tie, bev=.008); [lock(k, [(0, .54, -.09), (.02*a, .60, -.10), (.055*a, .625, -.12 - .03*r.random())], .030, .006, c, (0, .3, 1), .022, 6, r.uniform(.8, 1.2)) for a in np.linspace(-1, 1, 6)]
def tied_long(k, c='1a1210', seed=5, cloth=None):
    """Woman of the village: centre part, long hair drawn low and tied at the nape."""
    r = np.random.default_rng(seed); cap(k, c)
    for q in (-1, 1):
        for i in range(6): x = q*(.012 + .034*i); lock(k, [(x*.6, .455, .194), (x*1.1 + q*.02, .465, .222), (q*(.150 + .012*i), .400, .195 - .012*i), (q*(.222 + .004*i), .275 - .012*i, .110 - .040*i)], .046, .030, c, (q*.3, .5, 1), .026, 9, r.uniform(.85, 1.15))
        for i in range(6): lock(k, [(q*.20, .450 - .02*i, .110 - .05*i), (q*.238, .34 - .02*i, .02 - .05*i), (q*.18, .19, -.17), (q*.03, .115, -.225)], .060, .024, c, (q, 0, -.3), .030, 8, r.uniform(.85, 1.15))
        for j in range(5): lock(k, [(q*.004, .478, .165 - .08*j), (q*.10, .520, .160 - .08*j), (q*.205, .455, .140 - .08*j)], .088, .070, c, (q*.3, 1, 0), .026, 6, r.uniform(.85, 1.15))
    for i in range(7): x = -.17 + .057*i; lock(k, [(x, .470, -.185), (x*1.05, .33, -.238), (x*.25, .115, -.225)], .068, .026, c, (0, 0, -1), .030, 7, r.uniform(.85, 1.15))
    k.box(HEAD, (0, .105, -.230), (.060, .040, .050), 'e8e0cc', bev=.012); [lock(k, [(.01*a, .10, -.235), (.03*a, -.02, -.265), (.045*a, -.20 + .02*r.random(), -.245)], .040, .012, c, (0, 0, -1), .030, 8, r.uniform(.85, 1.15)) for a in np.linspace(-1, 1, 6)]
    if cloth: k.box(HEAD, (0, .470, .02), (.440, .115, .30), cloth, bev=.035); k.box(HEAD, (0, .425, .165), (.445, .050, .10), shade(cloth, .9), bev=.016)

# ------------------------------------------------------------------ clothes by role
def redo(k, *bones): [k.b.pop(b, None) for b in bones]
def feet(k, s, sock=None, straw='c0a064'):
    for q in (1, -1):
        f = LEG[q][2]; k.box(f, (0, -.030, .05), (.090, .058, .205), sock or s, kind=CLOTH if sock else SKIN, bev=.02); k.box(f, (0, -.072, .05), (.106, .022, .232), straw, kind=WOOD, bev=.006); [k.box(f, (0, -.012 - .004*i, .02 + .055*i), (.098, .012, .014), shade(straw, .85), bev=.004) for i in range(2)]; [k.box(f, (z*.020, -.006, .115), (.012, .014, .09), shade(straw, .8), r=(0, z*.3, 0), bev=.004) for z in (-1, 1)]
        if not sock: [k.box(f, (-.034 + .017*i, -.046, .158), (.015, .020, .018), shade(s, 1.03), kind=SKIN, bev=.006) for i in range(5)]
def short_robe(k, c, s, hem=.20, wrap=None, under=None):
    """Knee-length working robe over bare or trousered legs."""
    redo(k, HIP, *LEG[1], *LEG[-1]); k.box(HIP, (0, -.05, 0), (.452, .28, .268), c, bev=.03)
    for q in (1, -1):
        t, l, f = LEG[q]; k.box(t, (q*.004, -.08 - hem*.25, 0), (.222, hem + .10, .262), c, bev=.03); k.box(t, (q*.004, -.13 - hem*.72, 0), (.226, .014, .266), shade(c, .70), bev=.004)
        k.box(t, (0, -.20, 0), (.150, .36, .165), under or s, kind=CLOTH if under else SKIN, bev=.035); k.box(l, (0, -.02, .012), (.138, .09, .148), under or s, kind=CLOTH if under else SKIN, bev=.035); k.box(l, (0, -.17, -.004), (.122, .32, .138), under or s, kind=CLOTH if under else SKIN, bev=.03)
        if wrap: k.box(l, (0, -.19, -.002), (.136, .25, .152), wrap, bev=.02); [k.box(l, (0, -.09 - .035*i, 0), (.140, .006, .156), shade(wrap, .72), r=(.06*(-1)**i, 0, 0), bev=.002) for i in range(6)]
    k.box(HIP, (.055, -.12, .137), (.012, .26, .006), shade(c, .7), r=(0, 0, .05), bev=.002)
def long_robe(k, c, s, edge=None):
    redo(k, HIP, *LEG[1], *LEG[-1]); e = edge or shade(c, .7); k.box(HIP, (0, -.05, 0), (.440, .28, .262), c, bev=.03)
    for q in (1, -1):
        t, l, f = LEG[q]; k.box(t, (-q*.010, -.18, 0), (.232, .44, .256), c, bev=.03); k.box(l, (-q*.012, -.140, 0), (.226, .34, .250), c, bev=.03); k.box(l, (-q*.012, -.300, 0), (.230, .018, .254), e, bev=.004); k.box(l, (0, -.31, 0), (.095, .08, .105), 'efe8d8', bev=.02)
        for bone, y, H in ((t, -.18, .42), (l, -.14, .33)): k.box(bone, (q*.02 if q > 0 else .11, y, .129), (.012, H, .005), e, bev=.002) if q > 0 else None
def stitches(k, c, rows, bone=CHEST, z=.1205, w=.40, y0=.14): [k.box(bone, (-w/2 + w*(i + .5*(j % 2) + .25)/12, y0 + .045*j, z), (.016, .0035, .002), c, bev=.0005) for j in range(rows) for i in range(12)]
def tasuki(k, c=RED):
    """Cord that ties the sleeves back for work or a fight: loops at both shoulders, a cross on the back."""
    for q in (-1, 1):
        k.box(CHEST, (0, .36, -.128), (.018, .60, .010), c, r=(0, 0, q*.72), bev=.003); [k.box(CHEST, (q*(.205 - .012*i), .585 - .052*i, .110 + .012*min(i, 1)), (.018, .062, .012), c, r=(.5 if i == 0 else 0, 0, -q*.22), bev=.003) for i in range(4)]; k.box(CHEST, (q*.212, .612, -.005), (.018, .012, .235), c, bev=.003); k.box(CHEST, (q*.232, .30, .0), (.012, .016, .20), c, bev=.003); k.box(CHEST, (q*.198, .345, .120), (.016, .11, .010), c, r=(0, 0, q*.45), bev=.003)
    [k.box(CHEST, (.02 + q*.022, .325, -.140), (.014, .10, .008), c, r=(0, 0, q*.5), bev=.003) for q in (-1, 1)]
def bare_forearm(k, s, wrap='d9cfba', n=5, mus=1.):
    for q in (-1, 1): b = ARM[q][1]; redo(k, b); k.box(b, (0, -.045, 0), (.128, .10, .142), s, kind=SKIN, bev=.03); k.box(b, (0, -.13, 0), (.104*mus, .18, .112*mus), s, kind=SKIN, bev=.03); k.box(b, (0, -.235, 0), (.066, .09, .070), s, kind=SKIN, bev=.018); [k.box(b, (0, -.150 - .024*i, 0), (.112 - .006*i, .021, .118 - .006*i), wrap, r=(.05*(-1)**i, 0, .05*(-1)**i), bev=.005) for i in range(n)]
def two_swords(k, saya='17110f', gold='b98f3e', wrap='1e222b'):
    """Long and short sword through the belt on the left hip, edge up."""
    for L, x, y, h in ((.86, .245, .075, .26), (.52, .215, .045, .16)):
        m = T(x, y, -.04, .30, .10, 0); k.box(HIP, (0, 0, -L*.42), (.036, .046, L), saya, m=m, kind=GLOSS, rough=.22, bev=.014); k.box(HIP, (0, 0, L*.09), (.078, .078, .010), '3a3632', m=m, kind=METAL, rough=.4, bev=.004); k.box(HIP, (0, 0, L*.09 + h/2), (.032, .038, h), 'd9d2c0', m=m, bev=.008); n = int(h/.026); [k.box(HIP, (0, 0, L*.09 + h*(i + .5)/n), (.036, .042, .013), wrap, r=(.35*(-1)**i, 0, 0), m=m, bev=.003) for i in range(n)]; k.box(HIP, (0, 0, L*.09 + h), (.038, .044, .014), gold, m=m, kind=METAL, rough=.35, bev=.004)
    k.box(HIP, (.262, .06, -.10), (.014, .10, .05), '7a1f1a', r=(.3, 0, 0), bev=.005)
def school_crest(k, bone, p, s, c): crest(k, bone, p, s, c); [k.box(bone, (p[0] + q*s*.32, p[1] - s*.05, p[2]), (s*.20, s*.95, .004), c, bev=.001) for q in (-1, 1)]; k.box(bone, (p[0], p[1] + s*.42, p[2]), (s*1.05, s*.18, .004), c, bev=.001)

def crest(k, bone, p, s, c, kind='ring'):
    if kind == 'ring': [k.box(bone, (p[0] + s*cos(a*pi/4), p[1] + s*sin(a*pi/4), p[2]), (s*.62, s*.22, .004), c, r=(0, 0, a*pi/4 + pi/2), bev=.001) for a in range(8)]
    if kind == 'hand': k.box(bone, p, (s, s, .004), c, bev=.002); [k.box(bone, (p[0] - s*.38 + s*.25*i, p[1] + s*.82, p[2]), (s*.17, s*(.78 - .12*abs(i - 1.4)), .004), c, bev=.002) for i in range(4)]; k.box(bone, (p[0] + s*.68, p[1] + s*.15, p[2]), (s*.17, s*.55, .004), c, r=(0, 0, -.7), bev=.002)
def string(k, bone, y, n=5, w=.082): [k.box(bone, (0, y - .013*i, 0), (w, .008, w + .006), shade(RED, 1.1 if i % 2 else .85), r=(.10*(-1)**i, 0, .06*(-1)**i), bev=.002) for i in range(n)]
def seams(k, pts, c=GOLD, z=.123, w=.006, bone=CHEST):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]): L = np.hypot(x1 - x0, y1 - y0); k.box(bone, ((x0 + x1)/2, (y0 + y1)/2, z), (w, L + .004, .004), c, r=(0, 0, np.arctan2(-(x1 - x0), y1 - y0)), kind=METAL, rough=.3, bev=.001)
def scarf(k, c='7b7a7e', torn=1, y0=.70, hem=7):
    r = np.random.default_rng(4)
    for i, (y, w, z) in enumerate(((y0, .40, 0), (y0 - .045, .47, .01), (y0 - .09, .52, .015))): k.box(CHEST, (0, y - .06, z), (w, .062, w*.86), shade(c, (1.05, .92, 1.)[i]), r=(.05*(-1)**i, .06*(-1)**i, .05*(-1)**i), bev=.020)
    for j in range(hem): k.box(CHEST, (.17 + .012*j + r.uniform(-.01, .01), .50 - .085*j, -.19 - .035*j), (.15 - .008*j, .10, .022), shade(c, r.uniform(.85, 1.1)), r=(.35, 0, .12 + r.uniform(-.1, .1)), bev=.005)
    [k.box(CHEST, (.16 + .012*hem + .022*i, .46 - .085*hem, -.19 - .036*hem), (.012, .06 + .03*(i % 2), .010), shade(c, .8), r=(.35, 0, .2), bev=.002) for i in range(4)]
def grime(k, *P): [k.box(HEAD, p, d, '8a6a4e', r=(0, 0, a), kind=SKIN, bev=.001) for p, d, a in P]

# ------------------------------------------------------------------ cast
TS = 'd0a07a'
def tface(k, young=0., scar=True, **q):
    jp_face(k, TS, **{**dict(jaw=1.0 - .02*young, soft=.62*young, eye=1.02 + .20*young, tilt=.07, thick=1.12 - .2*young, nose=.92, long=.25*(1 - young)), **q})
    if scar: k.box(HEAD, (.150, .158, .2045), (.006, .052, .004), 'b98468', r=(0, 0, -.5), kind=SKIN, bev=.001)
def shard(k):
    for q in (-1, 1): k.box(CHEST, (q*.048, .505, .147), (.006, .17, .005), RED, r=(0, 0, -q*.36), bev=.002)
    k.box(CHEST, (0, .418, .153), (.040, .036, .010), 'e6e0d2', r=(0, 0, .5), kind=GLOSS, rough=.25, bev=.005); k.box(CHEST, (.004, .420, .159), (.004, .032, .002), '4a6f96', r=(0, 0, .2), bev=.001)
def t1():                                                                                       # village boy
    k = Kit(11); tface(k, 1., False); cropped(k); kimono(k, '9c8f78', inner='857a66', edge='6e6452', sash='4c4032', skin=TS, sleeve=0, seed=5); short_robe(k, '9c8f78', TS, .16); redo(k, *[LEG[q][2] for q in (1, -1)]); feet(k, TS); bare_forearm(k, TS, n=0, mus=.86); hands(k, TS)
    for x, y, w, h, c in ((-.13, .22, .13, .12, '3f4f66'), (.15, .40, .09, .10, '5a5f66')): k.box(CHEST, (x, y, .1205), (w, h, .006), c, r=(0, 0, .06), bev=.002); [k.box(CHEST, (x - w/2 + w*(i + .5)/5, y + j*h*.32, .1245), (.012, .0035, .002), 'd8cfba', bev=.0005) for i in range(5) for j in (-1, 0, 1)]
    k.box(HIP, (.12, -.10, .1365), (.12, .11, .006), '3f4f66', r=(0, 0, -.08), bev=.002); grime(k, ((-.140, .140, .2030), (.048, .020, .003), .3), ((.150, .120, .2030), (.034, .016, .003), -.4), ((.03, .330, .2035), (.05, .016, .003), .1)); return k.mesh()
def t2():                                                                                       # new pupil in a borrowed, too-big uniform
    k = Kit(12); tface(k, .95, False); cropped(k, seed=4); kimono(k, 'cfc6b0', inner='b9b09a', edge='a69c86', hakama='6d7480', sash='5b5446', skin=TS, sleeve=.25, seed=6); stitches(k, 'e9e2d0', 8); hands(k, TS)
    for q in (1, -1): k.box(ARM[q][1], (0, -.175, 0), (.150, .040, .168), 'b9b09a', bev=.012); k.box(LEG[q][1], (q*.018, -.255, 0), (.252, .040, .300), '5d646f', bev=.012)                  # sleeves and hems rolled up
    k.box(HEAD, (-.150, .150, .2030), (.050, .036, .003), '9a7a86', r=(0, 0, .3), kind=SKIN, bev=.001); return k.mesh()
def t3():                                                                                       # seventeen, years at the post
    k = Kit(13); tface(k, .10); swept(k, wild=1., loose=4); kimono(k, '46566c', inner='5c6b80', edge='34425a', hakama='343a45', sash='1d2129', skin=TS, sleeve=0, seed=7); stitches(k, 'a9b4c2', 9); bare_forearm(k, TS, n=6); tasuki(k); shard(k); hands(k, TS)
    for q in (1, -1): a = ARM[q][0]; k.box(a, (0, -.215, 0), (.154, .040, .168), '34425a', r=(0, 0, .06*q), bev=.012); [k.box(ARM[q][2], (0, -.035 - .020*i, 0), (.052, .016, .096), 'd9cfba', bev=.004) for i in range(3)]
    k.box(LEG[-1][0], (.02, -.26, .135), (.11, .10, .006), '4c5462', r=(0, 0, -.06), bev=.002); k.box(LEG[1][1], (.02, -.05, .148), (.10, .09, .006), '4c5462', r=(0, 0, .08), bev=.002); return k.mesh()
def t4():                                                                                       # full samurai: crested kimono, winged vest, striped hakama, two swords
    k = Kit(14); tface(k); swept(k, knot='whisk', loose=1, tie='e6dfcf'); kimono(k, '1d2536', inner='efe9dc', edge='131927', hakama='59606b', sash='10131a', skin=TS, sleeve=1., seed=8); vest(k, '343c4a', 'e6dfcf'); shard(k); two_swords(k); hands(k, TS)
    for q in (1, -1):
        for i in range(9): k.box(LEG[q][0], (q*.014 - .10 + .025*i, -.18, .1315), (.004, .40, .004), 'a4abb5', bev=.001); k.box(LEG[q][1], (q*.018 - .108 + .027*i, -.125, .1440), (.004, .31, .004), 'a4abb5', bev=.001)
    return k.mesh()
def vest(k, c, m, w=.33):
    for q in (-1, 1):
        k.box(CHEST, (q*.155, .26, .132), (.115, .62, .018), c, r=(0, 0, q*.10), bev=.004); k.box(CHEST, (q*.320, .580, 0), (.34, .022, .29), c, r=(0, 0, q*.12), bev=.006); k.box(CHEST, (q*.325, .555, .140), (.32, .055, .012), c, r=(0, 0, q*.12), bev=.004); k.box(CHEST, (q*.325, .555, -.140), (.32, .055, .012), c, r=(0, 0, q*.12), bev=.004)
        school_crest(k, CHEST, (q*.165, .45, .146), .026, m)
    k.box(CHEST, (0, .26, -.130), (.40, .62, .018), c, bev=.004); school_crest(k, CHEST, (0, .45, -.142), .042, m)
def t5():                                                                                       # winter road: straw rain cape and leg wraps
    k = Kit(15); tface(k); swept(k, wild=.8, loose=4, tie='4a4238'); kimono(k, '2a3140', inner='7d7568', edge='1a202c', sash='14161c', skin=TS, sleeve=0, seed=9); short_robe(k, '2a3140', TS, .12, wrap='6b6252', under='262a32'); redo(k, *[LEG[q][2] for q in (1, -1)]); feet(k, TS, sock='4a463e'); r = np.random.default_rng(3)
    for y, n, A, Z, L in ((.655, 46, .30, .170, .26), (.50, 54, .425, .215, .28), (.30, 58, .455, .240, .30)):
        for i in range(n):
            a = 2*pi*i/n + r.normal(0, .03); x, z = cos(a), sin(a); fr = max(0, z - .86)*6
            if fr > .55 and y < .6: continue
            u = .52 if y > .6 else .90; lock(k, [(x*A*u, y + .03, z*Z*u), (x*A*1.0, y + .01 - (.10 if y > .6 else .04)*abs(x), z*Z), (x*A*1.06, y - L*r.uniform(.86, 1.12), z*Z*1.10)], .070, .020, 'b0955c', (x, .4, z), .014, 6, r.uniform(.66, 1.18), bone=CHEST)
    k.box(CHEST, (0, .605, .150), (.12, .020, .020), '7a1f1a', bev=.006); [k.box(CHEST, (q*.025, .545, .188), (.014, .10, .010), '7a1f1a', r=(0, 0, q*.25), bev=.003) for q in (-1, 1)]; two_swords(k); hands(k, TS); return k.mesh()
def t6():                                                                                       # last battle: sleeves tied, light arm and shin guards, headband, the mended child's sword on his back
    k = Kit(16); tface(k); swept(k, wild=.9, loose=4); kimono(k, 'e9e2d2', inner='26324a', edge='26324a', hakama='1f2838', sash='7a1f1a', skin=TS, sleeve=0, seed=10); bare_forearm(k, TS, n=0); tasuki(k); shard(k); hands(k, TS)
    k.box(HEAD, (0, .362, 0), (.424, .036, .412), 'f2ede2', bev=.008); [k.box(HEAD, (.05 + .03*q, .27, -.268), (.030, .20, .010), 'e6e0d2', r=(.15, 0, .2*q), bev=.004) for q in (-1, 1)]
    for q in (1, -1):
        b = ARM[q][1]; k.box(b, (0, -.135, 0), (.116, .19, .126), '222a38', bev=.02); [k.box(b, (q*.058, -.135, -.042 + .021*i), (.012, .18, .014), '6b7078', kind=METAL, rough=.35, bev=.003) for i in range(5)]; [k.box(b, (0, -.06 - .15*i, 0), (.122, .012, .132), RED, bev=.003) for i in range(2)]; k.box(ARM[q][2], (q*.026, -.03, 0), (.010, .075, .080), '6b7078', kind=METAL, rough=.35, bev=.004)
        l = LEG[q][1]; redo(k, l); k.box(l, (0, -.02, 0), (.215, .13, .250), '1f2838', bev=.03); k.box(l, (0, -.19, 0), (.150, .27, .165), '222a38', bev=.02); [k.box(l, (-.050 + .025*i, -.18, .084), (.016, .23, .010), '6b7078', kind=METAL, rough=.35, bev=.003) for i in range(5)]; [k.box(l, (0, -.09 - .17*i, 0), (.156, .012, .172), RED, bev=.003) for i in range(2)]
    m = T(0, .30, -.175, 0, 0, .75); k.box(CHEST, (0, 0, 0), (.055, .62, .045), 'cfc3a6', m=m, bev=.014); [k.box(CHEST, (0, -.24 + .08*i, 0), (.060, .010, .050), RED, m=m, bev=.003) for i in range(7)]; k.box(CHEST, (0, .36, 0), (.034, .14, .034), '2a2622', m=m, bev=.008)
    k.box(HEAD, (-.135, .235, .2045), (.006, .055, .003), '8e2a20', r=(0, 0, .5), kind=SKIN, bev=.001); k.box(CHEST, (.12, .20, .1205), (.012, .16, .004), 'b8a98c', r=(0, 0, -.6), bev=.001); return k.mesh()
def t7():                                                                                       # grown master
    k = Kit(17); jp_face(k, TS, jaw=1.05, long=.5, eye=.92, tilt=.06, thick=1.2, nose=1., age=.35, stubble=.25); k.box(HEAD, (.150, .158, .2045), (.006, .052, .004), 'b98468', r=(0, 0, -.5), kind=SKIN, bev=.001); swept(k, loose=2, tie='7a1f1a', grey=.06, L=1.15); kimono(k, '6b6a60', inner='efe9dc', edge='45443c', hakama='2e3036', sash='1b1a18', skin=TS, seed=11); haori(k, '1f3d3f', cord='d9cfba'); hands(k, TS); shard(k)
    for P in (((-.185, .58), (-.165, .47), (-.200, .36), (-.170, .22), (-.195, .06), (-.175, -.10)), ((.190, .50), (.165, .38), (.200, .24), (.180, .10), (.200, -.08))): seams(k, P, 'c9973a', .1455, .006)
    seams(k, ((-.165, .47), (-.145, .42)), 'c9973a', .1455, .005); seams(k, ((.0, .58), (.05, .45), (-.03, .30), (.06, .16), (.0, 0.), (.05, -.14)), 'c9973a', -.142, .008); seams(k, ((-.03, .30), (-.13, .22), (-.16, .10)), 'c9973a', -.142, .006); return k.mesh()

def beard(k, w='cfccc4', L0=.24, n=13):
    r = np.random.default_rng(2)
    for lay in range(2):
        for i in range(n): x = -.140 + .280*i/(n - 1); e = abs(x)/.14; lock(k, [(x, .062 + .055*e**2, .198 - .03*e**3), (x*1.02, .0 + .03*e, .222 - .03*e - .012*lay), (x*(.62 - .15*lay), .06 - L0*(1 - .45*e) + .03*lay, .205 - .03*e)], .040, .008, w, (0, .1, 1), .024, 8, r.uniform(.80, 1.08))
    for q in (-1, 1): lock(k, [(q*.006, .128, .214), (q*.055, .124, .226), (q*.100, .080, .212), (q*.108, .030, .206)], .026, .006, w, (0, .2, 1), .014, 8, 1.05); lock(k, [(q*.04, .296, .212), (q*.10, .312, .222), (q*.165, .280, .212)], .026, .008, 'd6d3cb', (0, .1, 1), .016, 7)
def genzo():
    k = Kit(21); s = 'c4946c'; jp_face(k, s, jaw=.95, long=.45, eye=.74, tilt=-.03, brow='b9b6ae', thick=.8, nose=1.08, age=1., gaunt=.5); swept(k, 'a8a59d', knot='fold', loose=0, line=.040, tie='5a3420', grey=.5); beard(k); kimono(k, '66684f', inner='ddd5c2', edge='3d4030', hakama='4a453c', sash='4c3424', skin=s, seed=8); haori(k, '54402f', cord='b7a988'); two_swords(k, '2a1a12'); hands(k, s)
    for x, y, w, h, c in ((-.19, -.02, .075, .08, '6e5642'), (.19, .10, .07, .06, '66684f')): k.box(CHEST, (x, y, .1455), (w, h, .004), c, r=(0, 0, .06), bev=.001); [k.box(CHEST, (x + a*w/2, y + b_*h*.3, .149), (.010, .003, .002), 'cfc3a6', bev=.0005) for a in (-1, 1) for b_ in (-1, 0, 1)]
    return k.mesh()
def genzo_young():
    k = Kit(22); s = 'c99a72'; jp_face(k, s, jaw=1., long=.4, eye=.80, tilt=.10, thick=1.1, nose=1.05, age=.35, gaunt=.35); hair_shaven(k); kimono(k, '3a2f3a', inner='efe9dc', edge='1c161c', hakama='5a4a5c', sash='151116', skin=s, seed=9); vest(k, '5a4a5c', 'e0d6c2'); two_swords(k); hands(k, s); return k.mesh()
def hair_shaven(k, c='14100e'):
    """Shaven crown with the folded topknot, the formal style of a serving samurai."""
    r = np.random.default_rng(4); k.box(HEAD, (0, .335, -.105), (.424, .24, .205), shade(c, .62), kind=GEN, bev=.03); k.box(HEAD, (0, .4725, .02), (.30, .008, .30), 'a89a90', kind=SKIN, bev=.003)
    for q in (-1, 1):
        for i in range(7): y = .455 - .034*i; lock(k, [(q*.196, y, .150 - .016*i), (q*.240, y + .01, .02), (q*.225, .40 - .02*i, -.15), (q*.03, .475, -.215)], .044, .022, c, lambda t: (q*(1 - t) + .001, .15, -1.2*t), .032, 9, r.uniform(.85, 1.15), belly=.008)
        lock(k, [(q*.206, .270, .130), (q*.209, .190, .132)], .030, .010, c, (q, 0, 0), .012, 4)
    for i in range(9): x = -.17 + .0425*i; lock(k, [(x, .085, -.188), (x*1.02, .24, -.240), (x*.7, .40, -.245), (x*.15, .475, -.215)], .050, .022, c, (0, .1, -1), .032, 9, r.uniform(.85, 1.15))
    k.box(HEAD, (0, .500, -.215), (.052, .040, .052), 'e6dfcf', bev=.010); [lock(k, [(.010*a, .500, -.21), (.012*a, .585, -.20), (.016*a, .570, -.06), (.020*a, .492, .075)], .024, .022, c, (0, 1, 0), .034, 9, r.uniform(.85, 1.15)) for a in np.linspace(-1.4, 1.4, 5)]
def daiki_boy():
    k = Kit(31); s = 'b88058'; jp_face(k, s, soft=.35, jaw=1.10, eye=.95, tilt=.10, thick=1.25, nose=1.12); cropped(k, '1a1210', seed=8, front=.385, tie='7a2a18'); kimono(k, 'b0862f', inner='efe6cf', edge='6e4c16', hakama='4e4334', sash='6a2a1a', skin=s, seed=10); hands(k, s, fat=1.1); [school_crest(k, CHEST, (q*.155, .40, .1215), .024, 'efe6cf') for q in (-1, 1)]; return k.mesh()
def daiki():
    k = Kit(32); s = 'b57d55'; jp_face(k, s, jaw=1.13, long=.2, eye=.86, tilt=.05, thick=1.45, nose=1.18, stubble=.55); swept(k, '1a1210', knot='whisk', loose=0, wild=.5, tie='6a2a1a', line=.006); kimono(k, '7a3b22', inner='1d1815', edge='431d10', hakama='2f2a28', sash='c9b88e', skin=s, sleeve=0, seed=9); tasuki(k, 'c9b88e')
    for q in (-1, 1): a = ARM[q][0]; k.box(a, (0, -.20, 0), (.160, .22, .176), s, kind=SKIN, bev=.04); k.box(a, (0, -.088, 0), (.164, .022, .180), '431d10', bev=.006)
    bare_forearm(k, s, n=6, mus=1.22); hands(k, s, fat=1.2); return k.mesh()
def daiki_hurt():
    k = Kit(33); s = 'b57d55'; jp_face(k, s, jaw=1.13, long=.2, eye=.86, thick=1.45, nose=1.18, stubble=.7); swept(k, '1a1210', knot='whisk', loose=0, wild=1., line=.006); kimono(k, '8b8a84', inner='d9d2c0', edge='6a6962', hakama='6f6e68', sash='55544e', skin=s, sleeve=0, seed=9); w = 'e9e3d4'; r = np.random.default_rng(5)
    for i in range(7): k.box(HEAD, (0, .300 + .026*i, 0), (.438 + .006*(i % 2), .028, .424), shade(w, r.uniform(.9, 1.04)), r=(0, 0, .05*(-1)**i), bev=.010)
    for i in range(4): k.box(HEAD, (0, .030 + .024*i, .0), (.395 + .008*i, .024, .418), shade(w, r.uniform(.9, 1.04)), r=(0, 0, .04*(-1)**i), bev=.010)
    for i in range(13): k.box(CHEST, (0, .13 + .036*i, 0), (.462, .034, .254), shade(w, r.uniform(.9, 1.04)), r=(0, 0, .07*(-1)**i), bev=.010)
    for q in (-1, 1): [k.box(ARM[q][j], (0, -.02 - .034*i, 0), (.158 - .01*j, .032, .172 - .01*j), shade(w, r.uniform(.9, 1.04)), r=(0, 0, .09*(-1)**i), bev=.010) for j in (0, 1) for i in range(7)]
    hands(k, s, fat=1.2); return k.mesh()
def bunta():
    k = Kit(41); s = 'd3a07a'; jp_face(k, s, jaw=1.18, long=-.2, soft=.1, eye=.95, tilt=-.04, thick=1., nose=1.25, age=.4); cropped(k, '2a1c16', tuft=False, front=.36); kimono(k, '7f9a86', inner='efe8d8', edge='4c6654', sash='4c6654', skin=s, sleeve=0, seed=12); short_robe(k, '7f9a86', s, .16, wrap='5d5548', under='6d6252'); redo(k, *[LEG[q][2] for q in (1, -1)]); feet(k, s, sock='cfc6b2'); bare_forearm(k, s, n=0, mus=1.15); o = dict(kind=STEEL, rough=.4)
    for q in (-1, 1): lock(k, [(q*.006, .130, .214), (q*.060, .118, .232), (q*.120, .130, .222), (q*.140, .165, .212)], .034, .006, '2a1c16', (0, -.2, 1), .018, 8); k.box(HEAD, (q*.150, .150, .2020), (.056, .030, .003), 'c98672', kind=SKIN, bev=.001)
    k.on(HEAD).lathe([(.292, .372), (.300, .378), (.300, .388), (.280, .392), (.286, .44), (.280, .51), (.255, .575), (.205, .622), (.12, .648), (.0001, .655)], '33353a', 40, **o); k.on(HEAD).lathe([(.292, .372), (.270, .372), (.268, .44)], '26282c', 40, **o)
    for q in (-1, 1): t = np.linspace(0, pi, 10); k.on(HEAD).tube(np.stack([q*(.285 + .055*np.sin(t)), .46 + 0*t, .05*np.cos(t)], 1), .010, '55585e', 8, **o)
    [k.box(HEAD, (.27*sin(a), y, .27*cos(a)), (.07, .05, .020), '1f2124', r=(0, a, 0), kind=STEEL, bev=.008) for a, y in ((.45, .50), (-.6, .44), (.1, .56))]
    k.box(CHEST, (0, .12, .134), (.34, .40, .016), 'ece4d0', bev=.006); k.box(HIP, (0, -.10, .146), (.36, .30, .016), 'ece4d0', bev=.006); k.box(CHEST, (0, .325, .140), (.36, .03, .016), '4c6654', bev=.006); [k.box(CHEST, (x, y, .144), (w, h, .002), 'a8824f', bev=.001) for x, y, w, h in ((-.08, .10, .06, .04), (.06, .02, .04, .05), (.10, .16, .03, .03))]; k.box(CHEST, (0, .615, .06), (.25, .045, .16), 'e8e0cc', bev=.02); hands(k, s, fat=1.15); return k.mesh()
def mother():
    k = Kit(51); s = 'ddb08a'; jp_face(k, s, soft=1., jaw=.98, eye=1.0, tilt=.04, thick=.62, nose=.95, lip='b4685a', lash=1.); tied_long(k); kimono(k, 'b9785c', inner='f0e6d2', edge='7c4636', sash='5a2f42', skin=s, sleeve=.8, seed=14); long_robe(k, 'b9785c', s, '7c4636'); redo(k, *[LEG[q][2] for q in (1, -1)]); feet(k, s, sock='efe8d8'); r = np.random.default_rng(3)
    for bone, z, n, y0, y1 in ((CHEST, .1205, 22, .10, .56), (LEG[1][0], .1295, 9, -.38, 0.), (LEG[-1][0], .1295, 9, -.38, 0.), (LEG[1][1], .1265, 7, -.28, 0.), (LEG[-1][1], .1265, 7, -.28, 0.)):
        for i in range(n): x, y = r.uniform(-.09, .09)*(2.1 if bone == CHEST else 1), r.uniform(y0, y1); [k.box(bone, (x + .010*cos(a), y + .010*sin(a), z), (.009, .006, .002), 'ecd2b4', r=(0, 0, a), bev=.0005) for a in np.arange(5)*2*pi/5] if bone != CHEST or abs(x) > .11 or y < .3 else 0
    k.box(HIP, (0, -.13, .142), (.34, .36, .014), '3f5068', bev=.006); [k.box(HIP, (0, -.02 - .05*i, .150), (.33, .006, .002), '7f90a6', bev=.001) for i in range(6)]; k.box(HIP, (0, .055, .146), (.40, .028, .014), '2e3b4e', bev=.004); hands(k, s, fat=.88); return k.mesh()
def father():
    k = Kit(61); s = 'b98359'; jp_face(k, s, jaw=1.06, long=.3, eye=.84, tilt=.03, thick=1.3, nose=1.08, age=.4, stubble=.9); swept(k, '1a1210', knot='whisk', loose=2, wild=.6, tie='cfc6b2', line=.004); kimono(k, '33475a', inner='cfc6b2', edge='1f2d3a', sash='241f1b', skin=s, sleeve=0, seed=15); stitches(k, 'b9c4cf', 9); short_robe(k, '33475a', s, .10, wrap='4a4440', under='2b3038'); redo(k, *[LEG[q][2] for q in (1, -1)]); feet(k, s, sock='3a3632'); bare_forearm(k, s, n=0, mus=1.2)
    for q in (-1, 1): k.box(ARM[q][1], (0, -.185, 0), (.124, .060, .134), '4a2e1c', bev=.010)
    k.box(CHEST, (0, .18, .136), (.34, .46, .018), '5e3c24', bev=.008); k.box(HIP, (0, -.14, .148), (.37, .36, .018), '5e3c24', bev=.008); [k.box(CHEST, (q*.13, .50, .130), (.040, .24, .012), '43291a', r=(0, 0, -q*.25), bev=.004) for q in (-1, 1)]; r = np.random.default_rng(6); [k.box(HIP, (r.uniform(-.15, .15), r.uniform(-.28, .02), .158), (r.uniform(.01, .03), .010, .002), '2a180e', r=(0, 0, r.uniform(-1, 1)), bev=.001) for _ in range(14)]
    k.box(HEAD, (0, .372, 0), (.428, .042, .416), 'ddd6c4', bev=.012); [k.box(HEAD, (0, .358 + .012*i, .2095), (.40, .003, .003), '3f5a78', bev=.0005) for i in range(3)]; grime(k, ((-.14, .13, .2035), (.05, .025, .003), .3), ((.12, .10, .2035), (.04, .02, .003), -.2)); hands(k, s, fat=1.2); return k.mesh()
def girl():
    k = Kit(71); s = 'd8a981'; jp_face(k, s, soft=1., jaw=1.02, eye=1.22, tilt=.0, thick=.6, nose=.9, lip='b9776a', lash=.6); r = np.random.default_rng(6); c = '1f1511'; cap(k, c)
    for i in range(9): x = -.185 + .046*i; lock(k, [(x*.8, .490, .16), (x, .478, .224), (x, .300 + r.uniform(-.006, .008), .214)], .056, .044, c, (0, .2, 1), .024, 7, r.uniform(.85, 1.15))
    for q in (-1, 1): [lock(k, [(q*.20, .475, .15 - .06*i), (q*.238, .32, .15 - .06*i), (q*.228, .090 + r.uniform(-.01, .01), .145 - .062*i)], .068, .050, c, (q, 0, 0), .030, 8, r.uniform(.85, 1.15)) for i in range(6)]
    for i in range(7): x = -.18 + .06*i; lock(k, [(x, .480, -.185), (x, .30, -.240), (x*.98, .085 + r.uniform(-.01, .01), -.222)], .072, .056, c, (0, 0, -1), .034, 8, r.uniform(.85, 1.15))
    for j in range(4): [lock(k, [(q*.004, .480, .14 - .09*j), (q*.10, .528, .14 - .09*j), (q*.205, .465, .12 - .09*j)], .098, .080, c, (q*.3, 1, 0), .026, 6, r.uniform(.85, 1.15)) for q in (-1, 1)]
    kimono(k, 'b98a2e', inner='8f4636', edge='6f4f1c', sash='8c3a4c', skin=s, sleeve=.5, seed=17); short_robe(k, 'b98a2e', s, .22); redo(k, *[LEG[q][2] for q in (1, -1)]); feet(k, s); k.box(CHEST, (.13, .22, .1205), (.10, .10, .006), '7a5f3a', r=(0, 0, .1), bev=.002); k.box(HIP, (-.12, -.10, .1365), (.12, .10, .006), '4f5a6a', r=(0, 0, -.1), bev=.002); [k.box(CHEST, (q*.07, .09, -.145), (.12, .09, .030), '8c3a4c', r=(0, 0, q*.35), bev=.02) for q in (-1, 1)]; grime(k, ((-.14, .13, .2035), (.05, .020, .003), .3)); hands(k, s, fat=.9); return k.mesh()
def kuro():
    k = Kit(81); s = 'd3a583'; jp_face(k, s, soft=.75, jaw=.94, eye=1.05, tilt=.02, thick=.85, nose=.9, gaunt=.4, eyes='20181a'); swept(k, '100d0d', loose=6, wild=1.2, tie='6f6d72', L=.8); kimono(k, '34343c', inner='5b5960', edge='202026', sash='141418', skin=s, sleeve=0, seed=18); short_robe(k, '34343c', s, .14, wrap='4b4a4f', under=None); redo(k, *[LEG[q][2] for q in (1, -1)]); feet(k, s); k.box(CHEST, (-.13, .20, .1205), (.10, .09, .006), '4a4a54', r=(0, 0, .1), bev=.002); scarf(k, '8a888c', y0=.675, hem=5); hands(k, s, fat=.9); return k.mesh()
def kuro_arm(helmet=True):
    k = Kit(91)
    if helmet: armour(k, '191b1f', '3c1416', '6a6458', cloth='101114'); [k.box(HEAD, (q*.095, .232, .188), (.075, .020, .01), 'e9d8c0', kind=GLOW, extra=1.4, bev=.002) for q in (-1, 1)]
    else:
        a = Kit(92); armour(a, '191b1f', '3c1416', '6a6458', cloth='101114'); a.b.pop(HEAD); k.b.update(a.b); s = 'b48b6e'; jp_face(k, s, jaw=1.02, long=.6, eye=.78, tilt=.02, brow='3a3532', thick=1.2, nose=1.1, age=1., gaunt=1., stubble=.6); swept(k, '1c1817', loose=6, wild=1.6, tie='6f6d72', grey=.35, L=1.4)
        for P, w in ((((.05, .56), (-.02, .46), (.05, .36), (-.04, .22), (.03, .08)), .010), (((-.02, .46), (-.12, .40)), .007), (((.05, .36), (.15, .29)), .007)): seams(k, P, 'e0a24a', .152, w)
    for q in (-1, 1):                                                                              # thigh guards that hang from the waist
        for i in range(4): k.box(LEG[q][0], (0, -.10 - .060*i, .112), (.21, .056, .016), '191b1f', kind=GLOSS, rough=.34, bev=.005); [k.box(LEG[q][0], (-.085 + .034*j, -.095 - .060*i, .121), (.018, .034, .005), '3c1416', bev=.001) for j in range(6)]
        [k.box(LEG[q][1], (-.050 + .025*i, -.18, .084), (.016, .30, .012), '4a4d52', kind=METAL, rough=.35, bev=.003) for i in range(5)]
    scarf(k, '8a888c'); two_swords(k, '0d0d0f', '6a6458'); hands(k, '15161a', kind=CLOTH, fat=1.25); return k.mesh()
def soldier(who='soldier'):
    big, sm = who == 'kuma', who == 'nezu'; k = Kit(100 + len(who)); s = dict(kuma='b98359', nezu='d3a37c', soldier='c08d64')[who]
    jp_face(k, s, **(dict(jaw=1.20, eye=.66, tilt=-.05, thick=1.5, nose=1.35, stubble=.8, long=.1) if big else dict(jaw=.84, long=.5, eye=1.20, tilt=-.08, thick=.8, nose=1.1, gaunt=.6, soft=.1) if sm else dict(jaw=1.03, eye=.78, tilt=.10, thick=1.2, stubble=.4))); hair_shaven(k); kimono(k, '3a3d44', inner='8a8578', edge='1c1e22', sash='6a1d19', skin=s, sleeve=0, seed=20); short_robe(k, '3a3d44', s, .06, wrap='23252a', under='2c2f35'); redo(k, *[LEG[q][2] for q in (1, -1)]); feet(k, s, sock='23252a')
    k.on(HEAD).lathe([(.400, .392), (.410, .397), (.405, .408), (.30, .468), (.16, .545), (.05, .592), (.0001, .600)], '1d1f23', 44, kind=GLOSS, rough=.32); k.on(HEAD).lathe([(.400, .392), (.29, .455), (.15, .530)], '4a2622', 44, rough=.7); crest(k, HEAD, (0, 0, 0), .07, 'cfc8b8', 'hand') if 0 else None
    for q in (-1, 1): k.box(HEAD, (q*.205, .20, .085), (.010, .40, .010), '6a1d19', r=(0, 0, q*.10), bev=.003)
    for z in (1, -1):
        for i in range(6): k.box(CHEST, (0, .505 - .068*i, z*.142), (.40 + .012*(i > 2), .066, .030), '1b1d21', kind=GLOSS, rough=.30, bev=.008); [k.box(CHEST, (x, .505 - .068*i, z*.158), (.007, .007, .004), '5a5d63', kind=METAL, rough=.4, bev=.002) for x in (-.18, .18)]
        for j in range(3): [k.box(HIP, (-.145 + .145*j, .0 - .062*i, z*.150), (.132, .058, .014), '1b1d21', kind=GLOSS, rough=.32, bev=.005) for i in range(3)]; [k.box(HIP, (-.145 + .145*j + a, .035 - .062*i, z*.153), (.010, .030, .010), '6a1d19', bev=.002) for i in range(3) for a in (-.04, .04)]
    [k.box(CHEST, (q*.14, .590, 0), (.075, .024, .30), '1b1d21', kind=GLOSS, rough=.32, bev=.008) for q in (-1, 1)]; [k.box(CHEST, (q*.222, .33, 0), (.026, .38, .24), '1b1d21', kind=GLOSS, rough=.32, bev=.008) for q in (-1, 1)]; crest(k, CHEST, (0, .335, .160), .098, 'd8d2c4', 'hand')
    for q in (1, -1): b = ARM[q][1]; [k.box(b, (q*.066, -.115, -.045 + .0225*i), (.012, .16, .014), '5a5d63', kind=METAL, rough=.4, bev=.003) for i in range(5)]
    hands(k, s, fat=1.18 if big else .92 if sm else 1.); return k.mesh()
def student():
    k = Kit(120); s = 'cd9c76'; jp_face(k, s, soft=.35, eye=.95, tilt=.03); swept(k, loose=2, knot='whisk', tie='46566c'); kimono(k, 'ddd5c2', inner='c9c0aa', edge='46566c', hakama='46566c', sash='34425a', skin=s, sleeve=.3, seed=21); [school_crest(k, CHEST, (q*.155, .40, .1215), .022, '46566c') for q in (-1, 1)]; hands(k, s); return k.mesh()
# ------------------------------------------------------------------ props that belong to one person
def bokken():
    b = Build(); W = 'b98a54'; b.box(V(0, .02, 0), V(.036, .30, .046), '8a5e34', kind=WOOD, bevel=.012); b.box(V(0, .40, 0), V(.030, .46, .044), W, kind=WOOD, bevel=.010); b.box(V(0, .19, 0), V(.030, .44, .044), W, m=T(.010, .63, 0, 0, 0, -.045), kind=WOOD, bevel=.010)
    for i in range(9): b.box(V(.004, .575 + .013*i, 0), V(.046, .009, .058), shade(RED, 1.15 if i % 2 else .85), bevel=.002)
    b.tube([V(.02, .60, .03), V(.05, .53, .05), V(.045, .44, .055), V(.07, .37, .05)], .005, RED, 6); return b.mesh()
def ladle(): b = Build(); b.box(V(0, .18, 0), V(.022, .50, .022), '8a5e34', kind=WOOD, bevel=.006); b.lathe([(.0001, .425), (.050, .43), (.062, .455), (.062, .485), (.055, .485), (.050, .445), (.0001, .440)], '7a5230', 20, kind=WOOD); return b.mesh()
def spear(): b = Build(); b.box(V(0, .15, 0), V(.032, 2.3, .032), '2a201a', kind=WOOD, bevel=.008); b.box(V(0, 1.38, 0), V(.055, .28, .018), 'b8bcc0', kind=METAL, rough=.25, bevel=.006); b.box(V(0, 1.22, 0), V(.06, .05, .05), RED, bevel=.01); return b.mesh()
def hammer(): b = Build(); b.box(V(0, .12, 0), V(.032, .42, .040), '7a5230', kind=WOOD, bevel=.008); b.box(V(0, .34, 0), V(.085, .085, .19), '4a4d52', kind=STEEL, rough=.4, bevel=.010); return b.mesh()
