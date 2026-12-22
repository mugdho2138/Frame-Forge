"""The first minute as one unbroken camera move. film(t) gives the finished scene at second t."""
from shots import *; from japan import *; from village import *; from feel import *; from blade import sword
from frameforge.cinema.flow import glide
from scipy.interpolate import CubicSpline, PchipInterpolator
# --------------------------------------------------------------- posture tools
def grip(q, p, axis, v=None, pole=None):
    """Hand q closed around a bar through point p. The bar runs along axis."""
    a = unit(V(*axis)); v = V(*(v or (-q, 0, .15))); f = unit(v - a*(v @ a)); g = np.cross(a, f); g = g if g[2] > 0 else -g; w = V(*p) - g*.082 - f*.030; return hold(q, w, g, f, pole)
FIST = dict(curl={1: 1.42, -1: 1.42}, thumb={1: (.9, .55), -1: (.9, .55)})
def bar(p, axis, off=0.): return aim(V(*p) - unit(V(*axis))*off, axis, (0, 0, 1) if abs(unit(V(*axis))[2]) < .8 else (0, 1, 0))
def legs(B, spec):
    """spec[q] = (ankle, knee side, toe pitch, toe yaw): knees may open sideways, which lying and wide stances need."""
    H_ = B[HIP]
    for q, (an, pole, fp, fy) in spec.items():
        L = H_ @ T(q*FK.HX, -.05, 0); kn, a2 = FK.reach(L[:3, 3], V(*an), FK.TH, FK.SH, V(*pole)); i, j, h = FK.LEG[q]; fw = unit(V(*pole)*.6 + H_[:3, 2]*.5); B[i], B[j] = FK._limb(L[:3, 3], kn, fw + V(0, .2, 0)), FK._limb(kn, a2, fw + V(0, .1, 0)); B[h] = T(*a2, fp, fy)
    return B
from math import atan2
CLK = [0.]
IDLE = dict(fear=(.55, 1.6, .005), terror=(.6, 1.5, .006), cry=(.7, 1.1, .004), anger=(.4, 2.2, .003), brave=(.35, 2.6, .002), plead=(.9, 1.5, .006), pain=(.8, 2.4, .003), weak=(.7, 2.8, .003), cold=(.25, 3.6, 0), calm=(.3, 3.4, 0))
def idle(M, mood):
    """Breath, small weight shifts, trembling when afraid, a blink now and then. Different timing for everybody."""
    t = CLK[0]; ph = (M[0, 3]*3.7 + M[2, 3]*2.3) % 6.28; a, per, sh = IDLE[mood]; br = sin(2*pi*t/per + ph); sway = sin(t*.55 + ph*2); j = sh*(sin(t*31 + ph) + .6*sin(t*47 + 2*ph)); bl = 2 if mood in ('calm', 'cold', 'brave', 'weak', 'plead', 'anger') and (t + ph*1.3) % (3.1 + ph*.2) < .14 else 0
    return (-.030*a*br + .010*sway + j*.5, .018*sway, .010*sway), (.020*a*br + j, .035*sin(t*.41 + ph) + j, j), bl
def act(s, n, M, mood='calm', prop=(), fx={}, leg=None, tint=(1, 1, 1), mesh=None, **k):
    f, sc, kw, _ = P[n]; q_ = dict(a={}, look=(0, 0)); q_.update(k); q_.setdefault('blink', 0); i_s, i_h, bl = idle(M, mood); q_['spine'] = tuple(np.add(q_.get('spine', (0, 0, 0)), i_s)); q_['head'] = tuple(np.add(q_.get('head', (0, 0, 0)), i_h)); fx = {**fx, 'shut': fx.get('shut', bl)}; B = np.array(st(**q_)); B = legs(B, leg) if leg else B; B = pose_face(B, mood); W = M @ X(sc); s.draw(mesh or M_(f), W, bones=B, tint=tint); s.draw(feel(n, mood, look=q_['look'], **fx), W @ B[HEAD], tint=tint)
    for m, x in prop: s.draw(m, W @ x)
    return W, B
STAND = lambda w=.17, d=.10, b=.05: dict(hip=(0, -b, 0), feet={1: (V(w, FOOT, d), 0, .30), -1: (V(-w, FOOT, -d), 0, -.34)})
# --------------------------------------------------------------- blood, dust, steel on the ground
@lru_cache(None)
def pool(seed=3, n=70, spread=.13, thin=0.):
    b, r = Build(), np.random.default_rng(seed); u = 1/32; done = set()
    for _ in range(n):
        a, d = r.uniform(0, 6.28), abs(r.normal(0, spread)); c = (round(d*1.5*cos(a)/u), round(d*.8*sin(a)/u))
        for e in ((0, 0), (1, 0), (0, 1)):
            p = (c[0] + e[0], c[1] + e[1])
            if p not in done: done.add(p); b.box(V(p[0]*u, .004, p[1]*u), V(u, .008, u), ('6a0c0c', '560808', '780f0e')[(p[0]*3 + p[1]) % 3], bevel=0, kind=GLOSS, rough=.16)
    for _ in range(26): a, d = r.uniform(0, 6.28), r.uniform(1.4, 3.6)*spread; b.box(V(round(d*1.4*cos(a)/u)*u, .003, round(d*sin(a)/u)*u), V(u*r.choice([.5, .5, 1]), .006, u*.5), '6a0c0c', bevel=0, kind=GLOSS, rough=.2)
    return b.mesh()
@lru_cache(None)
def stains():
    """Blood and dirt on Tetsu's white cloth, in cloth pixels."""
    b = Build(); r = np.random.default_rng(9)
    for i in range(46): x, y = round(r.normal(-.10, .055)/.02)*.02, round(r.normal(.44, .085)/.02)*.02; b.box(V(np.clip(x, -.20, .19), np.clip(y, .12, .56), .1235), V(.02, .02, .004), ('741110', '8d1a16', '5d0b0b')[i % 3], bevel=0, kind=PIXEL, extra=.2, aux=1/PX, rough=.7)
    for i in range(40): b.box(V(round(r.uniform(-.20, .20)/.02)*.02, round(r.uniform(.12, .56)/.02)*.02, .1222), V(.02*r.choice([1, 2]), .02, .003), shade('b9a888', r.uniform(.8, 1.05)), bevel=0, kind=PIXEL, extra=.2, aux=1/PX)
    return b.mesh()
@lru_cache(None)
def redband():
    b = Build(); [b.box(V((i - 13)*PX/2, .47 - 3*PX + (j - 1)*PX/2, .2335), V(PX/2, PX/2, .004), ('7c1412', '64100e')[(i + j) % 2], bevel=0, kind=PIXEL, extra=.2, aux=1/PX) for i in range(7) for j in range(3) if (i, j) not in ((0, 2), (6, 0), (5, 0))]; return b.mesh()
@lru_cache(None)
def shards_(): return [(sword((a, a + w)), a) for a, w in ((.44, .10), (.55, .07), (.63, .12), (.76, .08), (.85, .15))]
@lru_cache(None)
def cord():
    g = Build(); g.tube([V(.02*sin(i*1.3), .010 + .006*(i % 2), .045*i - .02*cos(i)) for i in range(15)], .0075, RED, 7); return g.mesh()
HURT = dict(blood=((-12, 6, 3), (-12, 3, 4, -1), (-11, 5, 2), (0, -4, 3), (0, -6, 16, -1), (-1, -9, 9, -1)), dirt=8, bruise=1)
LIE2 = T(0, .150, .2) @ T(0, 0, 0, 0, pi/2 - .16) @ T(0, 0, 0, pi/2, 0, 0)
HAND0 = V(2.0033, 0.025, -0.0238)
def tetsu(s, t):
    """Chest down, cheek on the ground. One arm still reaches for the sword, one knee is drawn up, the other leg trails."""
    rc = .10*glide((t - 8.6)/1.3) + .035*glide((t - 10.4)/.9) - .05*glide((t - 11.8)/.8); A = {1: hold(1, (.52 + rc*.25, 1.56 + rc, .115 + .02*abs(sin(t*3.1))*(8.6 < t < 11.4)), (.05, 1, .04), (0, 0, 1), (1, -.2, -.1)), -1: hold(-1, (-.36, 1.12, .105), (.55, .9, .0), (0, 0, 1), (-1, -.3, -.35))}; up = .06*glide((t - 28)/4)
    W, B = act(s, 't6', LIE2, 'pain', a=A, curl={1: .55, -1: .35}, thumb={1: (.4, .4), -1: (.3, .5)}, spine=(-.20 - up, .10, .05), head=(-.10 - up, 1.16, .02), look=(.5, .1), fx={**HURT, 'shut': 2 if t < .9 or 5.0 < t < 5.15 or 12.2 < t < 12.4 else 0}, hip=(0, .0, 0), leg={1: (V(.40, .42, .055), (1, .1, .12), 1.45, .75), -1: (V(-.17, .10, .055), (-.35, .2, .4), 1.45, -.35)})
    s.draw(redband(), W @ B[HEAD]); s.draw(stains(), W @ B[CHEST]); H_ = W @ B[HEAD]; hd = (H_ @ np.array([0, .16, .1, 1.]))[:3]; s.draw(pool(), T(hd[0] + .05, 0, hd[2] - .30, 0, .3)); s.draw(pool(5, 14, .06), T(hd[0] - .85, 0, hd[2] - .42)); s.draw(pool(8, 9, .05), T(hd[0] - .1, 0, hd[2] - .95))
    hh = HAND0; s.draw(sword('hilt'), T(hh[0] + .30, .046, hh[2] + .02, 0, 0, 0) @ T(0, 0, 0, 0, .35) @ T(0, 0, 0, pi/2, 0, 0) @ T(0, 0, 0, 0, pi/2, 0) @ X(F_)); s.draw(cord(), T(hh[0] - .02, 0, hh[2] - .28, 0, 1.0))
    for i, (m, a) in enumerate(shards_()): r = np.random.default_rng(i + 4); s.draw(m, T(hh[0] + r.uniform(-1.0, .35), .012, hh[2] - .22 - r.uniform(0, .55), 0, r.uniform(0, 6)) @ T(0, 0, 0, pi/2, 0, 0) @ T(0, 0, 0, 0, pi/2, 0) @ X(F_) @ T(0, -.725*(a + .05), .055*a))
    return W, B
_s = Film(); TW, TB = tetsu(_s, 0); HD = TW @ TB[HEAD]; HN = HD[:3, 2]/np.linalg.norm(HD[:3, 2]); HN = unit(V(HN[0], 0, HN[2])); FC = (HD @ np.array([0, .20, .21, 1.]))[:3]; EY = max(((HD @ np.array([q*.105, .232, .212, 1.]))[:3] for q in (1, -1)), key=lambda p: p[1])
# --------------------------------------------------------------- Kurogane
def kuro_human():
    b0 = K2.box
    def box(self, bone, p, d, c, r=(0, 0, 0), bev=.008, m=None, **k):
        if bone == HEAD and (k.get('kind') == GLOW or (c == '26282d' and abs(p[1] - .272) < .01)): return
        b0(self, bone, p, d, c, r, bev, m, **k)
    K2.box = box
    try: return C3.kuro_arm()
    finally: K2.box = b0
@lru_cache(None)
def slit(wide=1., side=0.):
    """What the helmet leaves open: a tired human face. Wide white eyes, small shaking irises, sweat."""
    b = Build(); h = PX/2; s = 'a07a60'; px = lambda x, y, w, t, c, z, **k: b.box(V(x*h, .238 + y*h, z), V(w*h, t*h, .004), c, bevel=0, **{**dict(kind=PIXEL, extra=.18, aux=1/PX, rough=.8), **k})
    px(0, .6, 29, 6.6, s, .2125); px(0, 3.4, 29, 1.6, '241a16', .2130); px(0, .4, 3.2, 6, shade(s, 1.08), .2150); [px(x, -1.9, 7, .5, shade(s, .70), .2132) for x in (-8, 8)]
    for q in (-1, 1):
        x = q*7.6; top = 1.6 + 1.0*wide; px(x, (top - 1.7)/2, 8, top + 1.7, 'f0ebe2', .2142, kind=GLOSS, rough=.3); px(x + side, .15, 3 - .5*wide, 3 - .5*wide, '2a1c14', .2155, kind=GEN, rough=1.); px(x + side, .15, 1.3, 1.3, '010101', .2165, kind=GEN, rough=1.); px(x + side + .75, .95, .8, .8, 'ffffff', .2175, kind=GLOW, extra=.6); px(x, top + .15, 8.4, .5, '120c0a', .2160)
        for m, dy in enumerate((2, 1, 0, 0)): px(x - q*3 + q*2*m, 2.7 + dy*.55*wide, 2, 1.1, '15110f', .2180)
    for x, y in ((-3.2, 1.6), (3.6, -1.2), (13, .8), (-13.2, -.6)): px(x, y, .9, 1.5, 'd8ebf4', .2160, kind=GLOSS, rough=.08)
    return b.mesh()
@lru_cache(None)
def cutmark():
    """The one cut Tetsu landed: split iron above the eye, blood over the mask."""
    b = Build(); h = PX/2
    for i in range(9): b.box(V((-15 + i*.95)*h, .412 - i*.012, .232 + .001*i), V(.95*h, .010, .012), 'cfd6da' if i % 3 else '1a1b1e', bevel=0, kind=METAL, rough=.25)
    for x, y0, n in ((-12.5, .315, 16), (-11.5, .315, 4), (-13.5, .200, 6)):
        for k in range(n): b.box(V((x + (k % 5 == 3))*h, y0 - k*h, .2375 if y0 - k*h > .21 else .2340), V(h, h, .004), ('74100e', '5a0a0a', '861412')[k % 3], bevel=0, kind=GLOSS, rough=.18)
    return b.mesh()
win = lambda t, a, b, c, d: glide((t - a)/(b - a))*(1 - glide((t - c)/(d - c)))
KP = V(-1.6, 0, -8.2)
K0, K1, RAMP = 9.2, 21.6, 1.3; KA = V(-1.75, 0, 1.15); FINAL = .45
def kgo(t, k0=None, k1=None):
    a, b = k0 or K0, k1 or K1; T_ = b - a; x = float(np.clip(t - a, 0, T_)); vm = 1/(T_ - RAMP); u = vm*(x*x/(2*RAMP) if x < RAMP else x - RAMP/2 if x < T_ - RAMP else T_ - RAMP - (T_ - x)**2/(2*RAMP)); return u, max(0., min(1, x/RAMP, (T_ - x)/RAMP))
STRIDE = .36; KLEN = float(np.linalg.norm(KP - KA))/1.30; LEG_ = FK.TH + FK.SH
def kstep(t): return kgo(t)[0]*KLEN/(4*STRIDE)
def gait(ph, wk, S=STRIDE, lift=.075):
    """Block walk: straight legs swing from the hip like pendulums. The foot on the ground stays put, the body rides up and over it."""
    ft, low = {}, 0.
    for q in (1, -1):
        c = (ph + (0 if q == 1 else .5)) % 1; w = (c - .5)*2
        z, y, p = (S*(1 - 4*c), 0, -.30*max(0, 1 - 8*c) + .45*max(0, 8*c - 3)) if c < .5 else (S*(2*glide(w) - 1), lift*sin(pi*w)**.8, .45*(1 - w)**2 - .30*w*w)
        if c < .5: low = LEG_ - np.sqrt(LEG_**2 - z*z)
        ft[q] = (V(q*.165, FOOT + (y + .05*max(0, p))*wk, z*wk + q*.06*(1 - wk)), p*wk, q*.12)
    return ft, -low*wk, cos(2*pi*ph)*wk
def kurogane(s, t):
    u, v = kgo(t); wk = glide(v*1.4); point = win(t, 22.4, 23.5, 26.6, 28.0); turn = glide((t - 27.0)/2.6); fear = glide((t - 29.4)/1.4); back = glide((t - 30.4)/1.0); br = sin(t*1.7)
    ph = kstep(t) + .9*turn + .25*back; act_ = max(wk, .45*sin(pi*turn), .5*sin(pi*back)); ft, low, sw = gait(ph, act_)
    rest = dict(rot=(-.62*sw + .06, 0, -.14), elbow=.22)
    A = {1: dict(rot=(.62*sw + .06, 0, .14), elbow=.22), -1: rest}
    if point > .01 or fear > .01: h = max(point, fear); far = V(-.26, 1.36, .62)*point + V(-.30, 1.16, .40)*fear; A[-1] = hold(-1, tuple(V(-.33, .78, .08)*(1 - min(1, h)) + far/(max(1e-6, point + fear))*min(1, h)), (.12, .15 + .5*fear, 1), (.75, 0, .55), (-1, -.5, -.1))
    B = np.array(st(a=A, curl={1: 1.2, -1: (1.2 - .95*point - .5*fear, 1.35 - .5*fear, 1.35 - .3*fear, 1.35 - .2*fear)}, thumb={-1: (.5, .6), 1: (.8, .5)}, spine=(.07*wk + .02 - .08*fear + .014*br, -.13*sw - .15*sin(pi*turn), .035*sw), head=(.18*(1 - glide((t - 8.2)/1.6)) - .03*wk + .03 - .02*br, .11*sw - .55*sin(pi*min(1, turn*1.3))*(turn < .77), -.03*sw), hip=(.018*sw, -.03 + low, 0), feet=ft))
    p_ = KA + (KP - KA)*u - V(sin(FINAL), 0, cos(FINAL))*.30*back; on = glide((t - 8.4)/1.8); wy = atan2(*(KP - KA)[[0, 2]]) % (2*pi); yw = (pi*.60*(1 - on) + wy*on)*(1 - turn) + FINAL*turn
    W = T(*p_, 0, yw) @ X(P['kurogane'][1]); s.draw(M_(kuro_human), W, bones=B); s.draw(slit(round(.25 + .75*fear, 1), 0.), W @ B[HEAD]); s.draw(cutmark(), W @ B[HEAD]); return W, B
def escort(s, t):
    """Four soldiers march behind their lord. When he stops and turns, they look back too."""
    import army as AR
    for n, (dx, dz, v_) in enumerate(((-1.5, .3, 1), (-2.7, 1.5, 3), (-1.7, -2.3, 0), (-3.1, -1.1, 2))):
        d = .25 + .17*n; u, v = kgo(t - d); wk = glide(v*1.4); ph = kgo(t - d)[0]*float(np.linalg.norm(KP - KA))/1.02/(4*.36) + .13*n; ft, low, sw = gait(ph, wk, .36, .07); look_ = glide((t - 28.0 - d)/1.0); q = -1 if n % 2 else 1; ax = (0, 1, .02 + .05*sw); pp = (q*.40, 1.12, .20)
        W0 = V(-1.75, 0, .9)*(1 - u) + KP*u + V(dx, 0, dz + .6*(1 - u)); act(s, f'sol{v_}', T(*W0, 0, pi - .55*look_), 'cold', mesh=M_(AR.trooper, v_), a={q: grip(q, pp, ax), -q: dict(rot=(-q*.5*sw + .05, 0, -q*.14), elbow=.25)}, curl={q: 1.42, -q: 1.1}, thumb={q: (.9, .5), -q: (.8, .4)}, prop=[(M_(AR.torch) if n in (0, 3) else M_(AR.yari), bar(pp, ax, .25 if n in (0, 3) else 0))], spine=(.05*wk, -.10*sw - .45*look_, .02*sw), head=(0, .08*sw - .95*look_, 0), hip=(0, -.02 + low, 0), feet=ft)
# --------------------------------------------------------------- the people
def people(s, t):
    near = glide((t - 12)/8)
    def two(p, ax, lo=-.20, hi=.22, v=None): a = unit(V(*ax)); c = V(*p); return {-1: grip(-1, c + a*lo, ax), 1: grip(1, c + a*hi, ax)}
    # Daiki: wide low stance, both fists up, nobody gets past him
    act(s, 'daiki', at(-.75, -15.0, .04), 'brave', a={1: hold(1, (.20, 1.30, .36), (-.15, .95, .25), (-.5, 0, -1), (1, -.7, .1)), -1: hold(-1, (-.16, 1.16, .44), (.15, .95, .25), (.5, 0, -1), (-1, -.7, .1))}, **FIST, spine=(.12, -.28, 0), head=(-.08, .26, 0), hip=(0, -.16, 0), leg={1: (V(.30, FOOT, .22), (.45, .1, 1), 0, .35), -1: (V(-.32, FOOT, -.18), (-.7, .1, 1), 0, -.75)}, fx=dict(sweat=2))
    # Bunta: arms spread wide in front of the children, ladle shaking
    act(s, 'bunta', at(.95, -14.6, -.06), 'terror', a={1: grip(1, (.58, 1.22, .30), (.25, 1, .15), None, (1, -.7, -.2)), -1: hold(-1, (-.60, 1.05, .18), (-.8, .25, .5), (0, 0, 1), (-.4, -1, -.3))}, curl={1: 1.42, -1: .12}, thumb={1: (.9, .5), -1: (.2, .9)}, prop=[(M_(ladle), bar((.58, 1.22, .30), (.25, 1, .15)))], spine=(-.06, 0, 0), head=(.04, 0, .04), **STAND(.22, .04, .08), fx=dict(sweat=6))
    # Kuma and Nezu: they just left the army and hold their spears the wrong way round for soldiers, toward their own lord
    ax = (-.30, .92, .42); act(s, 'kuma', at(2.45, -15.1, -.12), 'brave', a=two((-.04, 1.02, .36), ax, -.17, .22), **FIST, prop=[(M_(spear), bar((-.04, 1.02, .36), ax))], spine=(.10, .15, 0), head=(-.06, -.12, 0), **STAND(.20, .16, .08))
    ax = (.22, .95, .30); act(s, 'nezu', at(3.55, -14.8, -.18), 'fear', a=two((.03, 1.10, .30), ax, -.10, .12), **FIST, prop=[(M_(spear), bar((.03, 1.10, .30), ax))], spine=(.16, 0, .05), head=(-.10, .10, -.05), hip=(0, -.10, 0), feet={1: (V(.11, FOOT, .05), 0, -.10), -1: (V(-.11, FOOT, -.03), 0, .10)}, fx=dict(sweat=4))
    # children: one hides behind Daiki and holds his sleeve, one cries into her fists, one has sunk down
    act(s, 'kid1', at(-.14, -15.5, -.25), 'fear', a={-1: hold(-1, (-.34, 1.32, .30), (-.2, .4, 1), (.9, 0, 0), (-1, -.6, 0)), 1: hold(1, (.06, 1.14, .24), (-.7, .6, .2), (0, 0, -1), (1, -.6, 0))}, curl={-1: 1.2, 1: .9}, spine=(.08, .10, -.06), head=(-.08, .10, .04), **STAND(.10, .02, .05))
    act(s, 'kid2', at(-1.50, -15.35, .14), 'cry', a={1: hold(1, (.17, 1.30, .28), (-.25, .95, .1), (-.2, 0, -1), (1, -.8, .1)), -1: hold(-1, (-.17, 1.30, .28), (.25, .95, .1), (.2, 0, -1), (-1, -.8, .1))}, curl={1: 1.3, -1: 1.3}, spine=(.14, 0, 0), head=(-.06, 0, .06), hip=(0, -.03, 0), feet={1: (V(.10, FOOT, .02), 0, -.22), -1: (V(-.10, FOOT, 0), 0, .22)}, fx=dict(tears=7))
    act(s, 'kid3', at(1.72, -15.3, -.12), 'cry', a={1: hold(1, (.16, .74, .33), (-.8, .1, .5), (0, -.3, -1), (1, -.4, .1)), -1: hold(-1, (-.16, .74, .33), (.8, .1, .5), (0, -.3, -1), (-1, -.4, .1))}, curl={1: .5, -1: .5}, spine=(.34, 0, 0), head=(-.24, .10, .05), hip=(0, -.47, -.10), leg={1: (V(.13, FOOT, .06), (.25, .4, 1), 0, .15), -1: (V(-.13, FOOT, .06), (-.25, .4, 1), 0, -.15)}, fx=dict(tears=5))
    # old woman bent over her rake like a spear, farmer's hoe raised, weaver's hand on her mouth, carpenter's hammer back
    ax = (.10, .84, .50); act(s, 'oldwoman', at(-2.15, -14.95, .16), 'fear', a=two((.20, 1.00, .30), ax, -.18, .18), **FIST, prop=[(M_(rk), bar((.20, 1.00, .30), ax))], spine=(.30, .10, 0), head=(-.26, -.06, 0), **STAND(.15, .14, .09))
    ax = (.45, .85, .10); act(s, 'farmer', at(-4.30, -15.7, .24), 'anger', a=two((.04, 1.24, .32), ax, -.20, .20), **FIST, prop=[(M_(ho), bar((.04, 1.24, .32), ax))], spine=(.05, -.18, 0), head=(-.04, .18, 0), hip=(0, -.12, 0), leg={1: (V(.25, FOOT, .20), (.4, .1, 1), 0, .3), -1: (V(-.27, FOOT, -.16), (-.6, .1, 1), 0, -.65)}, fx=dict(sweat=3))
    act(s, 'weaver', at(-3.30, -15.6, .18), 'fear', a={1: grip(1, (.36, 1.02, .24), (0, 1, .02)), -1: hold(-1, (-.10, 1.36, .30), (.75, .55, .1), (.1, .1, -1), (-1, -.8, 0))}, curl={1: 1.42, -1: .30}, thumb={1: (.9, .5), -1: (.3, .3)}, prop=[(M_(fo), bar((.36, 1.02, .24), (0, 1, .02)))], spine=(.02, .12, 0), head=(0, -.10, .06), **STAND(.10, .05, .02), fx=dict(tears=3))
    act(s, 'carpenter', at(4.75, -15.4, -.25), 'anger', a={-1: grip(-1, (-.42, 1.46, .02), (.15, .75, -.62), None, (-1, -.3, -.2)), 1: hold(1, (.26, 1.16, .40), (-.1, .7, .7), (-.5, 0, .8), (1, -.7, .1))}, curl={-1: 1.42, 1: .45}, thumb={-1: (.9, .5)}, prop=[(M_(hammer), bar((-.42, 1.46, .02), (.15, .75, -.62), .10) @ X(F_))], spine=(.08, .30, 0), head=(-.04, -.26, 0), hip=(0, -.12, 0), leg={1: (V(.24, FOOT, .24), (.3, .1, 1), 0, .2), -1: (V(-.26, FOOT, -.20), (-.6, .1, 1), 0, -.7)})
    act(s, 'student', at(.10, -17.3, 0), 'fear', a=back, spine=(.05, 0, 0), **STAND()); act(s, 'student', at(5.7, -16.3, -.3), 'fear', a={}, **STAND())
def army2(s):
    """Two rows. Same uniform, four different men, spears straight, two torches."""
    import army as AR
    for i in range(6): AR.man(s, act, grip, FIST, bar, STAND, (0, 3, 1, 2, 3, 1)[i], -4.1 + 1.64*i, 6.3 + .12*(i % 2), pi + (.10, .05, 0, 0, -.05, -.10)[i], fire=i in (1, 4))
    for i in range(7): AR.man(s, act, grip, FIST, bar, STAND, (2, 1, 3, 0, 2, 0, 1)[i], -4.0 + 1.34*i, 8.7 + .15*(i % 2), pi)
# --------------------------------------------------------------- the boy, the master
STROKES = ((62.7, 63.4, -.163), (63.8, 64.4, -.300), (64.8, 65.5, -.435))
def stroke(t):
    """Where the broken tip is: down along one line, away from the wood, over to the next."""
    K_ = [(58., -.163, .52, .34), (61.9, -.163, .52, .34)]
    for a, b, x in STROKES: K_ += [(a - .15, x, .83, .05), (a, x, .83, 0.), (b, x, .705, 0.), (b + .15, x, .72, .05)]
    K_ += [(80., -.435, .77, .02)]; n = max(i for i in range(len(K_) - 1) if t >= K_[i][0]); p, q = np.array(K_[n]), np.array(K_[n + 1]); return tuple((p + (q - p)*glide((t - p[0])/min(q[0] - p[0], 1.)))[1:])
def cuts(t): return sum(t > (a + b)/2 for a, b, _ in STROKES)
def child(s, t):
    beg = t < 59.6
    if beg:
        hope = glide((t - 49.5)/2.5); z = BZ; M = T(0, .02, z, 0, pi - .50); A = {1: hold(1, (.24, .64, .38), (-.35, .06, .95), (0, 1, .1), (1, -.6, -.1)), -1: hold(-1, (-.27, .70, .36), (.10, .08, 1.), (0, 1, -.1), (-1, -.6, -.1))}
        W, B = act(s, 'kuro', M, 'plead', a=A, curl={1: .60, -1: 1.32}, thumb={-1: (.9, .5), 1: (.4, .5)}, spine=(.16, 0, 0), head=(-.22 - .05*hope + .30*glide((t - 57.0)/1.2), 0, .05), look=(0, .4 + .1*round(3*hope)), fx=dict(tears=6, cold=1), hip=(0, -.52, -.05), leg={1: (V(.10, .075, -.24), (.30, -.25, 1), 1.45, -.15), -1: (V(-.10, .075, -.24), (-.30, -.25, 1), 1.45, .15)})
        for h, part, d, bk in ((-1, 'hilt', V(.80, .60, .06), .115), (1, 'tip', V(.96, -.10, .26), .0)):
            p = (B[FK.ARM[h][2]] @ np.array([-h*.030, -.078, 0, 1.]))[:3]; u = unit(d); s.draw(sword(part), W @ aim(p + u*bk, d, (0, -1, .35)) @ X(1.12) if h < 0 else W @ aim(p - u*(.725*.50*1.12), d, (0, -1, .35)) @ X(1.12))
    else:
        z = GZ + .84; qx, qy, qz = stroke(t); x = qx - .185; Q = V(qx, qy, GZ + .185 + qz); M = T(x, .02, z, 0, pi); inv = np.linalg.inv(M @ X(.72)); d = unit(V(.55, .10, -1.)); g = Q - d*(.725*.42*.95 + .055*.95); loc = (inv @ np.array([*g, 1.]))[:3]; dl = inv[:3, :3] @ d
        W, B = act(s, 'kuro', M, 'weak', a={1: grip(1, loc, dl, None, (1, -.6, -.2)), -1: hold(-1, (-.14, .60, .24), (.2, -.3, .9), (0, -1, 0), (-1, -.5, -.2))}, curl={1: 1.42, -1: .3}, thumb={1: (.9, .5)}, spine=(.16, -.30, 0), head=(-.02, -.48, 0), look=(-.2, -.1), fx=dict(tears=4, cold=1), hip=(0, -.47, -.05), leg={1: (V(.10, .075, -.20), (.30, -.25, 1), 1.45, -.15), -1: (V(-.10, .075, -.20), (-.30, -.25, 1), 1.45, .15)})
        s.draw(sword('hilt'), aim(Q - d*.725*.42*.95, d, (0, 1, 0)) @ X(.95))
    snowy(s, W, B); return W, B
OPEN = -1.0
def door(t):
    """Angle of the moving leaf. Heavy wood: slow to start, it gathers speed, hits the post, jumps back a little and settles."""
    if t < 58.8: x = min(1, max(0, (t - 50.0)/2.9)); return OPEN*(x*x*(3 - 2*x) if x < 1 else 1.)
    x = (t - 58.8)/2.1; return OPEN*(1 - x*x*(1.5 - .5*x)) if x < 1 else -.045*np.exp(-4.5*(t - 60.9))*abs(sin(11*(t - 60.9)))
def edge(r_, th): return V(2.703 - r_*cos(th), 0, GZ + .1 + r_*sin(th))
def master(s, t):
    """He opens the door himself and never lets go of it. Closing, he walks with it until only a thin gap of his face is left."""
    th = door(t); c = 1 - th/OPEN; e = edge(2.62, th); out_ = V(-cos(th), 0, sin(th)); n = V(-sin(th), 0, -cos(th)); p = e + out_*(.78 - .42*c) + n*(.02 + .50*c); yw = atan2(0 - p[0], -1.05 - p[2])*(1 - .4*c); sc = P['genzo_young'][1]; W = T(*p, 0, yw) @ X(sc); h = (np.linalg.inv(W) @ np.array([*(e + V(0, 1.32, 0) + n*.10 + out_*.03), 1.]))[:3]; f = (W[:3, :3].T @ (-out_*.8 - n*.3)); pl = W[:3, :3].T @ -n
    mv = 1. if 58.8 < t < 60.9 or 50. < t < 52.9 else 0.; ft, low, sw = gait((abs(th)*2.7)/(4*.16), .8*mv*sin(pi*np.clip((t - 58.8)/2.1 if t > 55 else (t - 50)/2.9, 0, 1)), .16, .05)
    act(s, 'genzo_young', W @ np.linalg.inv(X(sc)), 'cold', a={1: hold(1, tuple(h), tuple(f), tuple(pl), (1, -.8, -.1)), -1: hold(-1, (-.23, 1.02, .16), (.7, -.3, .6), (0, -.4, -1), (-1, -.5, -.3))}, curl={1: .35, -1: .8}, thumb={1: (.2, .6), -1: (.5, .5)}, tint=(.88, .88, .92), look=(0, -.45), spine=(-.03 + .10*c, 0, 0), head=(.08, 0, 0), hip=(0, low, 0), feet=ft)
def roofsnow(s, t):
    """The bang shakes snow off the gate roof."""
    if 60.9 < t < 63.2:
        r_ = np.random.default_rng(3)
        for i in range(110):
            a, b, c_, d = r_.random(4); u = t - 60.9 - .35*a; y = 4.5 - 4.4*max(0, u)**2
            if u > 0 and y > .05: s.draw(SMKBLOCK('eef3fa'), T(-2.4 + 4.8*b, y, GZ + .55 + .5*c_, u*3*a, u*2, 0) @ X(.012 + .034*d))
# --------------------------------------------------------------- the camera
yp = lambda e, a: (lambda d: (np.arctan2(d[0], d[2]), np.arcsin(d[1])))(unit(V(*a) - V(*e)))
KW, KB = kurogane(Film(), 34.9); HK = (KW @ KB[HEAD] @ np.array([7.6*PX/2, .238 + .15*PX/2, .22, 1.]))[:3]
KD = V(sin(FINAL), 0, cos(FINAL))
KEYS = [(0, EY + HN*.60 + V(-.02, .04, 0), EY*.9 + FC*.1, 21), (3.5, FC + HN*1.02 + V(-.05, .09, 0), FC + V(-.05, .0, 0), 31), (7.5, FC + HN*1.75 + V(.05, .22, 0), FC + V(-.65, .16, .2), 44), (11, V(2.75, .78, -1.35), V(-1.4, 1.15, .1), 48), (14.5, V(2.65, 1.15, -1.55), V(-1.6, 1.35, -4.4), 48), (18, V(2.5, 1.45, -1.95), V(-1.0, 1.75, -11), 50), (21.5, V(2.35, 1.5, -2.7), V(-1.0, 1.45, -15), 40), (24, V(2.3, 1.45, -3.4), V(-2.0, 1.12, -15.2), 17), (26.6, V(2.25, 1.45, -4.0), V(1.25, 1.12, -14.8), 17), (30.6, V(1.9, 1.62, -4.5), V(-1.75, 1.98, -8.4), 42), (33, HK + KD*1.55 + V(.10, -.04, 0), HK + V(-.05, 0, 0), 28), (35, HK + KD*.13, HK, 15),
 (35.6, V(.9, 1.35, 15), V(.9, 2.5, -2), 30), (40, V(1.5, 1.15, 8), V(.2, 2.1, -2.9), 42), (44.5, V(2.25, 1.0, 1.3), V(0, .95, -1.5), 40), (48.2, V(1.62, .86, -2.05), V(.02, .82, -1.05), 38), (52, V(1.60, .86, -2.02), V(.02, .84, -1.05), 34), (56.4, V(1.62, 1.08, -1.35), V(.92, 1.30, -5.2), 40), (60.9, V(1.55, 1.10, -1.20), V(.80, 1.28, -4.9), 38), (63.4, V(1.05, .95, -1.75), V(-.45, .80, -2.42), 42), (65.6, V(.05, .87, -2.28), V(-.42, .78, -2.86), 38), (68, V(-.45, .92, -2.05), V(-.70, .88, -2.8), 46), (71.5, V(-.35, 1.95, GZ + 5.1), V(-.15, 1.42, GZ), 52)]
def _spl(K):
    t = [k[0] for k in K]; Y = np.unwrap([yp(k[1], k[2])[0] for k in K]); return CubicSpline(t, [k[1] for k in K], bc_type='clamped'), PchipInterpolator(t, Y), PchipInterpolator(t, [yp(k[1], k[2])[1] for k in K]), PchipInterpolator(t, [k[3] for k in K])
PA, PB = _spl(KEYS[:12]), _spl(KEYS[12:])
def cam(t): E, Y, Pt, Fo = PA if t <= 35 else PB; e, y, p = E(t), float(Y(t)), float(Pt(t)); return V(*e), V(*(e + V(sin(y)*cos(p), sin(p), cos(y)*cos(p)))), float(Fo(t))
FOC = PchipInterpolator([0, 3.5, 7.5, 11, 14.5, 18, 21.5, 24, 26.6, 30.6, 33, 35], [.6, .95, 1.9, 4.2, 5.0, 9, 12.3, 11.8, 10.7, 4.9, 1.5, .135]); FOB = PchipInterpolator([35.6, 40, 44.5, 48.2, 52, 56.4, 60.9, 63.4, 65.6, 68, 71.5], [17, 10, 3.2, 1.85, 1.75, 3.9, 2.3, 1.5, .78, .82, 5.4])
SMOKY = dict(sun=(-.60, .30, -.55), fog=.0065, shafts=.045, sun_color=(4.0, 2.05, .92), sky=((.66, .40, .29), (.15, .17, .27), (1.35, .55, .20), (.50, .33, .28), (.30, .30, .38), (.24, .18, .14)))
lin = PchipInterpolator
ap1 = lin([0, 1.8, 3.5, 11, 14, 20, 23, 28, 29.5, 32.2, 33.5, 35], [.0026, .0026, .0036, .0036, .0030, .0030, .0036, .0036, .0026, .0026, .0036, .0036]); ex1 = lin([0, 3.2, 19.5, 22, 27.5, 30, 35], [.20, .80, .80, .90, .90, .86, .86])
sc1 = lin([0, 8, 10.4, 13, 19, 22, 27.6, 30, 35], [(.8, .4, -.2), (.8, .4, -.2), (.5, .8, -.6), (0, 2.5, -9), (0, 2.5, -9), (0, 1.4, -14.5), (0, 1.4, -14.5), (.9, 1.8, -8.6), (.9, 1.8, -8.6)]); sr1 = lin([0, 8, 10.4, 13, 19, 22, 27.6, 30, 35], [3, 3, 5, 17, 17, 6.5, 6.5, 3.6, 3.6])
sc2 = lin([35, 40.5, 44, 58, 62, 72], [(0, 3, 1), (0, 3, 1), (0, 1.3, -1.6), (.8, 1.3, -3.2), (0, 1.3, -1.8), (0, 1.3, -1.8)]); sr2_ = lin([35, 40.5, 44, 72], [14, 14, 4.4, 4.4])
def lam(L): return [(p, tuple(np.multiply(c, w)), r_) for p, c, r_, w in L if w > .01][:8]
def film_at(t, morning=None, clock=None):
    """The finished scene at second t. Every light, lens and shadow setting glides; nothing switches on screen."""
    CLK[0] = t if clock is None else clock
    if t < 0: return prologue(t)
    t = min(t, 71.5); e, a, fo = cam(min(t, 35.) if t <= 35.3 else t)
    if t <= 35.3:
        fo *= 1 - .70*glide((t - 34.2)/1.0)
        t_ = min(t, 35.); dark = glide(t/3.2); s = base((e, a, fo), float(FOC(t_)), float(ap1(t_)), 'golden', tuple(sc1(t_)), float(sr1(t_)), **{**GOLD_, **SMOKY, 'exp': float(ex1(t_))}); s.shadow_far = ((0, 2., 0), 30.); s.t = CLK[0]; valley(s, 1.7 + t*.35); tetsu(s, t); kurogane(s, t); ruins(s, CLK[0]); lord_side(s); t > 7 and escort(s, t)
        if t < 13: army2(s); enemy_side(s)
        if t > 10: people(s, t)
        s.lamps = lam([(V(*(EY + HN*.42 + V(.1, .22, 0))), (1.5*(1 - dark) + .30, .95*(1 - dark) + .24, .52*(1 - dark) + .18), .35 + 1.2*dark, 1 - glide((t - 9)/3)), (V(-.5, 1.6, 3.), (.42, .32, .24), 3., glide((t - 9)/3)), (V(-1.8, 2.4, -11.6), (1.0, .72, .50), 4.5, win(t, 19, 21.5, 28.5, 30.5)), (V(3., 2., -12.), (.50, .42, .42), 4., win(t, 19, 21.5, 28.5, 30.5)), (V(.3, 2.5, -5.4), (.95, .62, .42), 2.4, glide((t - 26.5)/2)), (V(-2.9, 2.8, -5.8), (.30, .38, .58), 2.2, glide((t - 26.5)/2)), (V(-6., 1.4, -12.6), (1.6, .62, .18), 3.0, glide((t - 9)/3))]); return s
    op = door(t); w = glide((t - 50.2)/2.4)*(1 - glide((t - 58.9)/2.0)); near = glide((t - 40.5)/3.5); lone = glide((t - 60.2)/1.8); day = t > 67 if morning is None else morning
    if not day: k = dict(NIGHT_, exp=.10 + .85*glide((t - 35.6)/3.6)); mood = 'moon'
    else: k = dict(sun=(-.50, .42, .75), sun_color=(3.3, 1.95, 1.2), exp=.90, fog=.008, shafts=.12, sky=((.86, .62, .60), (.26, .36, .60), (1.3, .75, .5), (.80, .66, .68), (.36, .42, .58), (.30, .30, .36))); mood = 'snow'
    s = base((e, a, fo), float(FOB(t)), .0055, mood, tuple(sc2(t)) if not day else (0, 1.3, -1.6), float(sr2_(t)) if not day else 7., **k); s.t = CLK[0]
    steps = tuple((.35 + .22*i + .12*(-1)**i, BZ - .35 + .42*i, .11, .17, .04) for i in range(14)); ho = KN if t < 59.6 else ((-.72, GZ + .94, .26, .34, .02),) + KN if not day else ((-.72, GZ + .94, .26, .34, .03),) + KN[-3:] + steps
    gate(s, op, cuts(t) if not day else min(99, 3 + 6*int(16*glide((t - 66.1)/2.0))), ho, n=1500 if not day else 260); snow_side(s, t < 61.3); roofsnow(s, t)
    if not day: child(s, t)
    else: s.draw(sword('hilt'), T(-1.02, .33, BZ - .55, pi/2 - .10, .9, .0) @ X(.95))
    if op < -.003: master(s, t); s.draw(M_(dimlamp), T(.02, 2.12, GZ - 2.75) @ X(1.25)); s.draw(M_(post), T(.02, 0, GZ - 3.0))
    L_ = [(*LMP(1.5 - .95*near), 1.), (V(.7, 1.1, BZ - .7), (.55, .34, .20), .9, 1 - near), (V(1.35, 1.75, GZ + .75), (1.5*(1 - w) + 1.0, .80*(1 - w) + .5, .36*(1 - w) + .2), 1.5, near*(1 - lone)), (V(-1.5, 1.6, BZ - 1.0), (.11, .18, .33), 1.8, near*(1 - lone)), (V(.25, 1.75, GZ - 2.2), (2.9, 1.45, .55), 1.6, w), (V(1.3, 1.6, GZ - .7), (1.0, .60, .34), 1.6, w)]
    if not day: L_ += [(V(.55, 1.75, GZ + .55), (1.5, .80, .36), 1.3, lone), (V(.5, .9, BZ), (.16, .26, .46), 1.6, lone)]
    else: L_ = L_[:1]
    s.lamps = lam(L_); return s

# --------------------------------------------------------------- before the story: the master, the girl, the rain
SEAT = lambda: dict(hip=(0, -.52, -.05), leg={1: (V(.10, .075, -.24), (.30, -.25, 1), 1.45, -.15), -1: (V(-.10, .075, -.24), (-.30, -.25, 1), 1.45, .15)})
PK = [(-20, V(.75, 1.05, 5.4), V(.05, 1.0, 0), 42), (-15, V(.55, .95, 3.6), V(.08, .74, 0), 40), (-11, V(.16, .84, 1.95), V(.30, .56, .1), 36), (-6, V(-.06, .80, 1.35), V(.38, .62, .08), 30), (-2, V(-.18, .62, 1.02), V(.02, .16, .62), 34), (0, V(.02, .20, .70), V(.02, .06, .62), 24)]
PP = None
def broken_bowl():
    b = Build(); g = props.tea_bowl(glaze='8fa3a8', tea=None, gold=0); return g
def chip():
    b = Build(); [b.box(V(.010*i, .012*i, 0), V(.030 - .004*i, .014, .010), ('8fa3a8', '7a8d92')[i % 2]) for i in range(5)]; return b.mesh()
def cracks():
    b = Build(); [b.box(V(x, y, z), V(.008, .020, .008), '15110f', bevel=0) for x, y, z in ((0, .070, .0585), (.006, .056, .0575), (-.002, .042, .0545), (.010, .034, .0525), (-.012, .060, .0580), (-.020, .050, .0550))]; [b.box(V(.012*(i - 1.5), .068, .052), V(.013, .022, .018), '15110f', bevel=0) for i in range(4)]; return b.mesh()
def prologue(t):
    global PP
    PP = PP or _spl(PK); E, Y, Pt, Fo = PP; e, y, p = E(t), float(Y(t)), float(Pt(t)); a = e + V(sin(y)*cos(p), sin(p), cos(y)*cos(p)); fo = float(np.interp(t, [-20, -15, -11, -6, -2, 0], [5.3, 3.6, 1.8, 1.25, .75, .16]))
    s = base((e, a, float(Fo(t))), fo, .0040, 'moon', (0, .8, 0), 3.4, **dict(NIGHT_, exp=.95, fog=.02)); s.t = CLK[0]; s.draw(J(rainplace)); show = glide((t + 14.4)/1.6)
    M = T(-.46, .02, 0, 0, .55); W, B = act(s, 't7', M, 'calm', a={1: hold(1, (.36, 1.02, .24), (.1, .35, 1), (-1, 0, 0), (.8, -1, .1)), -1: hold(-1, (-.16, .64, .30), (.5, 0, .8), (0, 1, .1), (-1, -.5, 0))}, curl={1: 1.38, -1: .3}, thumb={1: (.9, .5)}, spine=(.05, .10, 0), head=(.16, .22, 0), look=(0, -.3), **SEAT()); hp = (W @ np.array([.36, 1.02, .24, 1.]))[:3]
    s.draw(M_(um), T(hp[0] - .02, hp[1] - .02, hp[2] + .04, .50, .2, .10) @ X(F_*1.30) @ T(0, .50, 0))
    G_ = T(.44, .02, .06, 0, -.75); k = show; A = {1: hold(1, tuple(V(.10, .66, -.05)*(1 - k) + V(.10, .74, .36)*k), (-.7, .1, .6), (0, 1, .1), (1, -.5, -.3)), -1: hold(-1, tuple(V(-.10, .66, -.05)*(1 - k) + V(-.12, .74, .36)*k), (.7, .1, .6), (0, 1, .1), (-1, -.5, -.3))}
    Wg, Bg = act(s, 'girl', G_, 'plead' if t < -6.5 else 'calm', a=A, curl={1: .6, -1: .7}, spine=(.10, 0, 0), head=(.12*k - .20*glide((t + 9)/1.2), .1, .04), look=(0, .4 if t > -8.4 else -.3), fx=dict(tears=0, dirt=6), **SEAT())
    if k > .3: Q = Wg @ T(.02, .775, .42) @ X(2.0); s.draw(M_(broken_bowl), Q); s.draw(M_(cracks), Q); s.draw(M_(chip), Wg @ T(-.16, .80, .40, .3, .4, .6) @ X(1.7))
    for n, (x, z, c, gd) in enumerate(((-.20, .62, 'd8d4ca', 3), (.02, .62, '4f6258', 4), (.24, .60, '7a5f52', 2))): s.draw(bw(c, gd), T(x, .03, z, 0, .4*n) @ X(1.7))
    s.draw(M_(dimlamp), T(-1.25, .62, .75) @ X(1.1)); [s.draw(J(minka, q), T(x, 0, z, 0, a_)) for q, x, z, a_ in ((21, -7.5, -10.5, .25), (22, 3.2, -12.5, -.1), (23, 12.5, -10, -.5))]; s.draw(J(pagoda), T(-1.5, 0, -30) @ X(1.1)); s.draw(J(toro), T(-3.4, 0, -4.3)); s.draw(J(bamboo, 31), T(8.4, 0, -6.6)); s.draw(J(forest, 0, 0, 32, 12, 8, ('oak', 'oak')), T(-14, 0, -18)); s.draw(J(cart), T(5.4, 0, -2.2, 0, -.5)); weather.rain(s, CLK[0] + 60, (0, 0, 0), n=1700, half=(4.5, 3.2, 4.5), mm=2.2, wind=(.5, 0, 0), light=.42)
    s.lamps = [(V(-1.05, .55, 1.0), (1.3, .72, .32), .9), (V(1.5, 1.7, 2.4), (.62, .44, .30), 1.9), (V(1.6, 2.2, -2.2), (.16, .24, .42), 3.)]; return s
bw = lru_cache(None)(lambda c, gd: props.tea_bowl(glaze=c, tea='0e0805', gold=gd))
