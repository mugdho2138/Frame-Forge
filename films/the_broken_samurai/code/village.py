"""What the army did to the village: burned houses, fire, block smoke, a broken shrine gate, wreckage on the road."""
from japan import *
CH_ = ('1c1816', '2a221e', '231c19', '15110f')
def burnt(seed=1, W=7, D=5):
    """A farmhouse after the fire: half the straw roof gone, black ribs, one wall fallen, embers still alive."""
    g, r = Build(), np.random.default_rng(seed); slab(g, (0, .20, 0), (W + 1.3, .40, D + 1.3), '6e6e6a', 'brick'); H = 2.5
    for q in (-1, 1):
        for i, x in enumerate(np.linspace(-W/2, W/2, 6)):
            h = H*(1 if x < .5 else r.uniform(.25, .95)); slab(g, (x, .4 + h/2, q*D/2), (.24, h, .24), CH_[i % 4], 'log')
        for i in range(int(W/.5)):
            for j in range(5):
                x = -W/2 + .25 + .5*i; k = 1 - (x + W/2)/W
                if r.random() < .25 + .75*k*(1 - j*.10): slab(g, (x, .65 + .5*j, q*D/2), (.50, .50, .14), ('d0c09c', '8a7b62', '4a4038', '2a2420')[min(3, int(r.uniform(0, 1.6) + 2.6*(1 - k)))], 'noise', bev=.01)
    for j in range(5):
        for i in range(10): slab(g, (-W/2, .65 + .5*j, -D/2 + .25 + .5*i), (.14, .50, .50), ('cdbd99', '7d6f58', '3a312b')[r.integers(3)], 'noise', bev=.01)
    for i in range(9):                                                                          # straw roof, eaten away toward +x in steps
        k = 1 - i/9; L_ = (W + 2.2)*(.58 + .42*k); cut = L_*r.uniform(.42, .56); slab(g, (-L_/2 + cut/2, .4 + H + .1 + .36*i, 0), (cut, .38, (D + 2.4)*k + .35), ('7d6a43', '8f7a4e', '6a5938')[i % 3], 'plank', bev=.03); [slab(g, (-L_/2 + cut + .12 + .22*j, .4 + H + .1 + .36*i, z), (.26, .34 - .06*j, r.uniform(.3, .9)), ('2a221c', '15110f')[j % 2], 'noise') for j in range(3) for z in np.linspace(-(D + 2)*k/2, (D + 2)*k/2, 5)]
    for i, x in enumerate(np.linspace(.6, W/2 + .4, 4)):                                         # bare black rafters
        for q in (-1, 1): m = T(x, .4 + H + 1.55, q*(D/4 + .30), q*.92, 0, r.uniform(-.1, .1)); g.box(V(0, 0, 0), V(.16, 4.0*r.uniform(.6, 1.), .16), CH_[i % 4], m=m, kind=WOOD)
    slab(g, (1.4, .4 + H + 3.1, 0), (3.6, .20, .20), '1c1816', 'log')
    for i in range(46): x, z = r.uniform(-.5, W/2 + 1.8), r.normal(0, D*.36); q = r.uniform(.18, .55); g.box(V(0, 0, 0), V(q*r.choice([1, 2.6]), q*.6, q), (*CH_, '6f5c3f')[r.integers(5)], m=T(x, .5 + q*.3, z, *r.uniform(-.5, .5, 3)), kind=GEN, rough=.95)
    for i in range(80): x, z = r.uniform(-1.5, W/2 + 1.2), r.normal(0, D*.36); g.box(V(x, r.uniform(.42, .95), z), V(.10, .07, .10)*r.uniform(.6, 1.7), ('ff7a22', 'ffb040', 'd8380c')[r.integers(3)], kind=GLOW, extra=r.uniform(.6, 1.5), bevel=0)
    return g.mesh()
def flame(seed=1):
    """Block fire: square tongues, white-yellow at the root, red at the tip."""
    g, r = Build(), np.random.default_rng(seed)
    for _ in range(11):
        x, z = r.normal(0, .42), r.normal(0, .34); h = r.uniform(.8, 2.1)*(1 - .45*min(1, abs(x)))
        for j in range(int(h/.16)): u = j*.16/h; w = .40*(1 - u)**.8 + .05; g.box(V(x + .09*sin(j*.9 + x*5), .08 + .16*j, z + .07*cos(j*1.1 + z*6)), V(w, .165, w), ('ffe08a', 'ffb63c', 'ff8420', 'e8480f', 'a82408')[min(4, int(u*5))], kind=GLOW, extra=1.9 - 1.3*u, bevel=0)
    return g.mesh()
SMKBLOCK = lru_cache(None)(lambda c: (lambda g: (slab(g, (0, 0, 0), (1, 1, 1), c, 'noise', bev=.04), g.mesh())[1])(Build()))
def smoke(s, t, x, z, y0=2.4, n=17, S=1., seed=0, H=17.):
    """Dark cubes that rise, turn, grow and lean with the wind, the way block games draw smoke."""
    r = np.random.default_rng(seed)
    for i in range(n):
        a, b, c, d = r.random(4); u = (i/n + t*.045*(.8 + .4*a)) % 1; q = S*(.35 + 1.5*u**.7)*(1 if u < .86 else (1 - u)/.14); s.draw(SMKBLOCK(('24211f', '302c2a', '1b1918', '3b3634')[i % 4]), T(x + (b - .5)*1.5*(.4 + u) + 4.2*u*u*S, y0 + H*u, z + (c - .5)*1.4*(.4 + u), t*.3*(a - .5) + a*3, b*3 + t*.2, c*3) @ X(max(.02, q)))
def broken_torii():
    """The village shrine gate, snapped: one post stands, the beam has come down."""
    g = Build(); H, W = 6.4, 8.2
    for j in range(6): slab(g, (-W/2, H*(j + .5)/6, 0), (.56, H/6 + .01, .56), ('9a3320', '7d2a1b', '3a1c15')[min(2, j//2)], 'log', bev=.05)
    for j in range(2): slab(g, (W/2, .5 + j, 0), (.56, 1.01, .56), ('8a2d1c', '2a1814')[j], 'log', bev=.05)
    m = T(.55, 3.05, .35, .06, .10, -.62)
    for i in range(13): u = (i - 6)/6; g.box(V(u*(W/2 + 1.1), .42*abs(u)**2.6, 0), V((W + 2.4)/12 + .04, .34, .50), ('9a3320', '7d2a1b')[i % 2], m=m, kind=WOOD); g.box(V(u*(W/2 + 1.1), .30 + .42*abs(u)**2.6, 0), V((W + 2.4)/12 + .04, .26, .74), '1d1f23', m=m, kind=GEN) if i not in (4, 5, 9) else None
    [slab(g, (q, .30, 0), (.8, .62, .8), DK, 'noise', bev=.04) for q in (-W/2, W/2)]; return g.mesh()
def cart():
    g = Build(); m = T(0, .55, 0, .05, 0, .42); g.box(V(0, 0, 0), V(2.2, .10, 1.2), '5d4029', m=m, kind=WOOD); [g.box(V(-1 + .5*i, .26, q*.58), V(.08, .5, .06), '4a3222', m=m, kind=WOOD) for i in range(5) for q in (-1, 1)]; [g.box(V(1.9, 0, q*.4), V(1.8, .08, .08), '4a3222', m=m, kind=WOOD) for q in (-1, 1)]
    for c, k in ((V(-.3, .62, .78), 1), (V(.4, .06, 1.7), 0)):
        for a in range(12): x, y = .52*cos(a*pi/6), .52*sin(a*pi/6); g.box(c + (V(x, y, 0) if k else V(x, 0, y)), V(.16, .16, .10) if k else V(.16, .08, .16), '3b2a1c', kind=WOOD)
        [g.box(c, (V(1.0, .06, .06) if i else V(.06, 1.0, .06)) if k else (V(1., .05, .06) if i else V(.06, .05, 1.)), '4a3222', kind=WOOD) for i in (0, 1)]
    return g.mesh()
def litter(seed=2):
    """Broken life on the road: tiles, pots, spears, arrows, planks, a child's sandal, scorch marks."""
    g, r = Build(), np.random.default_rng(seed)
    for i in range(170):
        z = r.uniform(-19, 5); x = 1.1*np.sin(z*.16) + r.choice([-1, 1])*r.uniform(1.5, 5.4); k = r.integers(6); yw = r.uniform(0, 6)
        if -.8 < x < 4.2 and -3.4 < z < 2.2: continue
        if k < 2: g.box(V(0, 0, 0), V(.30, .06, .22), TL[i % 2], m=T(x, .05, z, r.uniform(-.3, .3), yw, r.uniform(-.3, .3)), kind=GEN)
        elif k == 2: g.box(V(0, 0, 0), V(r.uniform(.7, 1.9), .09, .20), (*CH_, '5d4029')[r.integers(5)], m=T(x, .08, z, 0, yw, r.uniform(-.12, .12)), kind=WOOD)
        elif k == 3: [g.box(V(x + r.normal(0, .12), .05, z + r.normal(0, .12)), V(.10, .09, .07), 'a5583a', kind=GEN) for _ in range(5)]
        elif k == 4: m = T(x, .30, z, r.uniform(.3, .8), yw, 0); g.box(V(0, 0, 0), V(.022, .8, .022), '8a6a44', m=m, kind=WOOD); [g.box(V(0, .34, 0), V(.09 if a else .02, .16, .02 if a else .09), 'd8d2c4', m=m) for a in (0, 1)]
        else: [g.box(V(x + r.normal(0, .3), .006, z + r.normal(0, .3)), V(.25, .012, .25)*r.uniform(.6, 1.8), '2b2622', bevel=0) for _ in range(5)]
    return g.mesh()
WRECK = [(6, -12.5, -25.5, .5), (8, 9.5, -30, -.4), (11, -15.5, -9.5, 1.1), (12, -20, 3.5, 1.5), (13, 13.5, -19, -.9), (14, -10.5, -34, .2), (15, 17.5, -10, -1.3)]
FIRES = [(-10.2, .9, -24.2, 1.3, 1), (-9.0, 3.2, -26.4, 1.6, 2), (11.2, .9, -28.2, 1.5, 3), (8.2, 3.4, -30.6, 1.3, 1), (-13.6, .8, -8.2, 1.5, 2), (-16.4, 2.9, -10.6, 1.2, 3), (12.2, .8, -17.8, 1.4, 1), (-18.4, .8, 2.2, 1.3, 2), (6.6, .1, -20.5, .55, 3), (-6.0, .1, -12.8, .5, 1), (5.6, .1, -8.4, .4, 2), (15.6, 2.8, -11., 1.2, 1)]
def ruins(s, t):
    [s.draw(J(burnt, q), T(x, 0, z, 0, a)) for q, x, z, a in WRECK]; s.draw(J(broken_torii), T(.3, 0, -20.5)); s.draw(J(litter), T(0, 0, 0)); s.draw(J(cart), T(-4.9, 0, -7.4, 0, .7)); s.draw(J(cart), T(8.2, 0, -11.4, 0, 2.4))
    for i, (x, y, z, S, q) in enumerate(FIRES): s.draw(J(flame, 1 + (int(t*9) + i*2) % 5), T(x, y, z, 0, i*1.3 + .5*(int(t*9) % 3)) @ np.diag([S, S*(1 + .13*sin(t*13 + i*2)), S, 1.]))
    for i, (x, y, z, S, q) in enumerate(FIRES[:4] + FIRES[6:8] + FIRES[-1:]): smoke(s, t, x, z, y + 1.6, 15, .8 + .25*(i % 3), i)
    s.draw(J(minka, 9), T(-7.5, 0, -44.5, 0, .1)); [s.draw(J(toro), T(q, 0, z)) for q, z in ((5.0, -5.), (-5.2, -17.5))]; s.draw(J(bamboo, 5), T(-24, 0, -13)); s.draw(J(bamboo, 6), T(19.5, 0, -17)); s.draw(J(pagoda), T(-6.5, 11, -58, .05, .2, .10)); s.draw(J(isle_, 5), T(-6.5, 11, -58, .05, .2, .10))
def keep_hill():
    w, g = World(), Build()
    for x in range(-14, 15):
        for z in range(-12, 13):
            h = int(np.clip(7.4 - .055*(x*x*.8 + z*z), 0, 5))
            for y in range(max(0, h - 3), h): w.put(x, y, z, ('6c8a48', '628042')[(x*3 + z) % 2] if y == h - 1 else '857a62', 'grass' if y == h - 1 else 'brick')
    w.build(g); return g.mesh()
def lord_side(s):
    """His castle and Mount Fuji, seen over the burning houses, behind him when he turns."""
    s.draw(J(keep_hill), T(-37, 0, -39) @ X(1.25)); s.draw(J(castle), T(-37, 6.0, -39, 0, .75) @ X(1.25)); s.draw(J(fuji), T(-92, -6, -205, 0, pi*1.13) @ X(4.6))
    for i, (x, z) in enumerate(((-10.8, -8.2), (-12.4, -5.6), (-13.6, -2.8))): s.draw(J(nobori, i % 4), T(x, 0, z, 0, .75))
def rainplace():
    """Edge of a poor town at night: one mud road, a leaning wall, a heap of broken things, a lantern."""
    g, r = Build(), np.random.default_rng(4)
    for x in range(-16, 17):
        for z in range(-16, 9): slab(g, (x, -.25 + .03*r.integers(0, 3), z), (1.0, .5, 1.0), ('4b4238', '40382f', '564b3e')[r.integers(3)], 'noise', bev=.01)
    for i in range(22): x, z = r.uniform(-5, 5), r.uniform(-5, 4); [g.box(V(x + r.normal(0, .2), .066 + .001*j, z + r.normal(0, .15)), V(r.uniform(.15, .45), .006, r.uniform(.12, .35)), '14181d', bevel=0, kind=GLOSS, rough=.05) for j in range(3)]
    for i in range(12): slab(g, (-7 + 1.2*i, .85, -5.4), (1.18, 1.6 - .5*(i % 5 == 3), .5), ('8d8371', '7a7060', '6c6355')[i % 3], 'brick'); i % 5 != 3 and slab(g, (-7 + 1.2*i, 1.76, -5.4), (1.24, .20, 1.0), TL[i % 2], 'tile')
    for i in range(150):                                                                         # the heap: bowls, blades, wheels, planks, pots
        a, d = r.uniform(0, 6.28), abs(r.normal(0, .85)); x, z = 2.9 + d*cos(a), -2.6 + d*.7*sin(a); y = max(.1, 1.35 - d*.85)*r.uniform(.5, 1); k = r.integers(5); m = T(x, y, z, *r.uniform(-1.2, 1.2, 3)); q = r.uniform(.14, .34)
        if k == 0: g.box(V(0, 0, 0), V(.05, .85*r.uniform(.4, 1), .02), '9aa2aa', m=m, kind=METAL, rough=.4)
        elif k == 1: g.box(V(0, 0, 0), V(q*3.4, .07, .18), ('5d4029', '6b4a30', '3e2c1e')[i % 3], m=m, kind=WOOD)
        else: g.box(V(0, 0, 0), V(q, q*.8, q), ('a5583a', '6b7f86', 'c9b893', '4f5a50', '7a3a2c')[r.integers(5)], m=m, kind=GEN)
    return g.mesh()
