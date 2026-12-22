"""Japanese world in blocks: castle, pagoda, torii, stone lanterns, banners, bamboo, minka houses, fences, Mount Fuji."""
from sets import *
RED_, DK, WD, PL, ST = 'a8321f', '26292e', '4a3222', 'ece5d6', '8b8d8c'; TL = ('3a454f', '465460')
def hip(g, W, D, y, n=4, ov=1.0, rise=.30, c=TL, snow=False, keep=.42):
    """Hipped tile roof in steps, corners lifted like real temple eaves."""
    for i in range(n):
        k = 1 - (1 - keep)*i/max(1, n - 1); w, d = (W + 2*ov)*k, (D + 2*ov)*k; slab(g, (0, y + rise*i, 0), (w, rise + .02, d), c[i % 2], 'tile', bev=.02)
        if i == 0: slab(g, (0, y - rise*.42, 0), (w - .25, .14, d - .25), 'c9b48c', 'plank', bev=.01)
        if i < 2:
            for a in (-1, 1):
                for b in (-1, 1): [slab(g, (a*(w/2 - .10 - .30*(1 - j)), y + rise*i + rise*.55*(j + 1)*.8, b*(d/2 - .10 - .30*(1 - j))), (.62 - .22*j, .16, .62 - .22*j), c[(i + 1) % 2], 'tile', bev=.02) for j in range(2)]
        if snow: slab(g, (0, y + rise*i + rise*.62, 0), (w - .10, .14, d - .10), SN, 'noise', bev=.04)
    return y + rise*n
def castle():
    """Keep on a curved stone base: four white storeys, dark boards, gold fish on the ridge."""
    g = Build(); r = np.random.default_rng(3); y = 0
    for i in range(9): e = 1.9*(1 - i/9)**1.8; slab(g, (0, y + .25, 0), (13.4 + 2*e, .52, 11.4 + 2*e), ('8a8c8c', '7a7d80', '959694')[i % 3], 'brick', bev=.03); y += .5
    for k, (W, D, h) in enumerate(((11.6, 9.6, 2.5), (9.2, 7.6, 2.1), (6.8, 5.6, 1.9), (4.6, 3.8, 1.9))):
        slab(g, (0, y + h/2, 0), (W, h, D), PL, 'noise'); slab(g, (0, y + h*.20, 0), (W + .10, h*.40, D + .10), '2f2a28', 'plank'); slab(g, (0, y + h - .10, 0), (W + .18, .20, D + .18), '3a2c22', 'plank')
        for q in (-1, 1):
            n = int(W/1.5)
            for i in range(n): x = (i - (n - 1)/2)*1.5; slab(g, (x, y + h*.66, q*(D/2 + .03)), (.62, h*.32, .10), '1a1614', 'noise'); [slab(g, (x + (j - 1)*.19, y + h*.66, q*(D/2 + .08)), (.07, h*.32, .06), PL, 'noise') for j in range(3)]
            for i in range(int(D/1.6)): z = (i - (int(D/1.6) - 1)/2)*1.6; slab(g, (q*(W/2 + .03), y + h*.66, z), (.10, h*.32, .62), '1a1614', 'noise')
        y += h; y = hip(g, W, D, y + .12, 4 if k < 3 else 5, 1.0, .26, ('4b5a63', '3c4951'), keep=.72 if k < 3 else .30) - .30
        if k in (0, 2):                                                              # pointed gable set into the roof
            for q in (-1, 1): [slab(g, (0, y - .62 + .26*j, q*(D/2 + .55)), (3.2 - .62*j, .27, 1.3), ('3c4951', '4b5a63')[j % 2], 'tile') for j in range(5)]; slab(g, (0, y - .35, q*(D/2 + 1.16)), (1.5, .62, .10), PL, 'noise')
    slab(g, (0, y + .35, 0), (2.7, .34, .55), '333f47', 'tile')
    for q in (-1, 1): [slab(g, (q*(1.15 + .10*j), y + .62 + .22*j, 0), (.26 - .05*j, .26, .22), 'd8a43c', 'noise') for j in range(3)]
    return g.mesh()
def pagoda(snow=False, tiers=5):
    g = Build(); y = 0; slab(g, (0, .35, 0), (7.2, .7, 7.2), ST, 'brick'); slab(g, (0, .85, 0), (6.2, .3, 6.2), '9a9b98', 'brick'); y = 1.0
    for k in range(tiers):
        W = 4.7 - .52*k; h = 1.75 - .10*k; slab(g, (0, y + h/2, 0), (W, h, W), PL if k % 1 == 0 else PL, 'noise')
        for q in (-1, 1):
            for i in range(4): x = -W/2 + W*i/3; slab(g, (x, y + h/2, q*W/2), (.24, h, .24), RED_, 'log'); slab(g, (q*W/2, y + h/2, x), (.24, h, .24), RED_, 'log')
            slab(g, (0, y + h/2 - .1, q*(W/2 + .03)), (W/3 - .3, h*.78, .10), 'f2d79a', 'shoji', .8); slab(g, (q*(W/2 + .03), y + h/2 - .1, 0), (.10, h*.78, W/3 - .3), 'f2d79a', 'shoji', .8)
            slab(g, (0, y + .22, q*(W/2 + .42)), (W + 1.0, .10, .10), RED_, 'plank'); slab(g, (q*(W/2 + .42), y + .22, 0), (.10, .10, W + 1.0), RED_, 'plank')
        slab(g, (0, y + h - .05, 0), (W + .7, .22, W + .7), RED_, 'plank'); y = hip(g, W, W, y + h + .12, 4, 1.25, .24, snow=snow, keep=.60) - .22
    slab(g, (0, y + .3, 0), (.5, .5, .5), 'b98f3e', 'noise'); slab(g, (0, y + 1.6, 0), (.12, 2.6, .12), 'b98f3e', 'noise'); [slab(g, (0, y + .9 + .28*i, 0), (.62 - .05*i, .08, .62 - .05*i), 'd0a548', 'noise') for i in range(6)]
    return g.mesh()
def torii(H=5.6, W=5.4, snow=False, rope=True, sag=0):
    g = Build()
    for q in (-1, 1): [slab(g, (q*(W/2 + .16*(1 - (j + .5)/6)), H*(j + .5)/6, 0), (.52, H/6 + .01, .52), ('b23a24', 'a8321f')[j % 2], 'log', bev=.05) for j in range(6)]; slab(g, (q*(W/2 + .17), .30, 0), (.74, .62, .74), DK, 'noise', bev=.04)
    slab(g, (0, H*.80, 0), (W + 1.5, .36, .30), RED_, 'plank'); slab(g, (0, H*.90, 0), (.42, .72, .26), '2c2a2a', 'plank'); slab(g, (0, H*.90, .15), (.24, .46, .03), 'd8a43c', 'noise')
    n = 13
    for i in range(n): u = (i - (n - 1)/2)/((n - 1)/2); x = u*(W/2 + 1.25); up = .42*abs(u)**2.6; slab(g, (x, H + .12 + up, 0), ((W + 2.5)/(n - 1) + .04, .34, .50), RED_, 'plank', bev=.01); slab(g, (x, H + .42 + up, 0), ((W + 2.5)/(n - 1) + .04, .28, .74), DK, 'tile', bev=.01); snow and slab(g, (x, H + .66 + up, 0), ((W + 2.5)/(n - 1) + .04, .22, .80), SN, 'noise', bev=.04)
    if rope:
        P_ = [V(-W/2 + .2 + (W - .4)*t, H*.735 - .46*sin(pi*t), .22) for t in np.linspace(0, 1, 27)]; g.tube(P_, [.07 + .07*sin(pi*t) for t in np.linspace(0, 1, 27)], 'cbb07a', 9, kind=CLOTH)
        for t in (.22, .40, .60, .78): x, y = -W/2 + .2 + (W - .4)*t, H*.735 - .46*sin(pi*t) - .12; [slab(g, (x + .07*(-1)**j, y - .17*j - .06, .23), (.17, .18, .02), 'f6f2ea', 'noise', bev=.002) for j in range(4)]
    return g.mesh()
def toro(lit=1.2, snow=False):
    """Stone garden lantern, about as tall as a person."""
    g = Build(); [slab(g, (0, y, 0), (w, h, w), c, 'noise', bev=.03) for y, w, h, c in ((.10, .86, .20, '7f8280'), (.27, .62, .16, '8c8f8c'), (.72, .30, .80, '868986'), (1.18, .66, .16, '7f8280'), (1.86, .98, .14, '7a7d7b'), (2.00, .72, .16, '868986'), (2.14, .42, .14, '7a7d7b'), (2.28, .18, .18, '8c8f8c'))]
    slab(g, (0, 1.53, 0), (.40, .50, .40), 'ffd48a', 'light', lit); [slab(g, (a*.24, 1.53, b*.24), (.13, .52, .13), '868986', 'noise') for a in (-1, 1) for b in (-1, 1)]; slab(g, (0, 1.53, 0), (.50, .06, .50), '868986', 'noise')
    [slab(g, (round(x*8)/8, y, .33 if y < 1.1 else .5), (.12, .06, .03), '5d7440', 'noise') for x, y in ((-.2, .2), (.1, .14), (.25, .24))]
    if snow: slab(g, (0, 1.98, 0), (1.02, .14, 1.02), SN, 'noise', bev=.05); slab(g, (0, 2.24, 0), (.5, .12, .5), SN, 'noise', bev=.05)
    return g.mesh()
def nobori(seed=1, c='17181c', H=5.2):
    """Tall army banner on a pole: black cloth, white hand, red edge, moving in the wind."""
    g, r = Build(), np.random.default_rng(seed); g.box(V(0, H/2, 0), V(.07, H, .07), '3a2a1e', kind=WOOD); g.box(V(.38, H - .10, 0), V(.84, .05, .05), '3a2a1e', kind=WOOD); g.box(V(0, H + .07, 0), V(.13, .15, .13), 'd8a43c', kind=METAL, rough=.3); n, m = 26, 7; u = .11
    HAND = ['.#.#.#.', '.#.#.#.', '.#.#.#.', '.#####.', '.######', '.#####.', '..###..']
    for j in range(n):
        for i in range(m):
            z = .10*sin(j*.38 + seed)*(j/n) + .05*sin(i*.9 + j*.25 + seed); q = HAND[j - 5][i] if 5 <= j < 12 else '.'; col = 'e9e3d4' if q == '#' else '8a1d17' if j in (1, n - 2) or i == m - 1 else c; g.box(V(.09 + u*(i + .5), H - .16 - .155*(j + .5), z), V(u + .004, .158, .018), shade(col, r.uniform(.90, 1.08)), kind=PIXEL, extra=.3, aux=16, bevel=0)
    return g.mesh()
def bamboo(seed=1, n=34, R=2.6, H=8.5):
    g, r = Build(), np.random.default_rng(seed)
    for _ in range(n):
        x, z = r.uniform(-R, R), r.uniform(-R*.7, R*.7); h = H*r.uniform(.7, 1.1); lx, lz = r.normal(0, .5), r.normal(0, .4); k = int(h/.62)
        for j in range(k): t = j/k; slab(g, (x + lx*t*t, .62*(j + .5), z + lz*t*t), (.15 - .05*t, .60, .15 - .05*t), ('7f9d45', '8dab50', '6f8c3c')[(j + int(x*9)) % 3], 'noise', bev=.02); slab(g, (x + lx*t*t, .62*(j + 1), z + lz*t*t), (.175 - .05*t, .05, .175 - .05*t), 'b9c37c', 'noise', bev=.01)
        for _ in range(14): t = r.uniform(.45, 1.02); slab(g, (x + lx*t*t + r.normal(0, .42), h*t, z + lz*t*t + r.normal(0, .42)), (r.uniform(.22, .5), .05, r.uniform(.10, .16)), ('6d9a3a', '83b048', '587f30')[r.integers(3)], 'noise', bev=.004)
    return g.mesh()
def minka(seed=1, W=7, D=5):
    """Farmhouse: thick straw roof, wood frame, paper doors, porch, drying radishes."""
    g, r = Build(), np.random.default_rng(seed); slab(g, (0, .20, 0), (W + 1.3, .40, D + 1.3), '8a8a84', 'brick'); H = 2.5
    slab(g, (0, .4 + H/2, 0), (W, H, D), 'd8caa8', 'noise'); [slab(g, (x, .4 + H/2, q*D/2), (.22, H, .22), WD, 'log') for x in np.linspace(-W/2, W/2, 6) for q in (-1, 1)]; [slab(g, (q*W/2, .4 + H/2, z), (.22, H, .22), WD, 'log') for z in np.linspace(-D/2, D/2, 4) for q in (-1, 1)]
    for q in (-1, 1):
        [slab(g, (x, 1.55, q*(D/2 + .02)), (1.24, 2.0, .10), 'f4e0b0', 'shoji', .9) for x in (-1.4, 0, 1.4)]; slab(g, (0, .52, q*(D/2 + .5)), (W, .14, .95), '6f4c32', 'plank'); slab(g, (0, 1.0, q*(D/2 + .03)), (W, .10, .16), WD, 'plank'); [slab(g, (x, .9, q*(D/2 + .02)), (1.05, 1., .12), '5d4029', 'plank') for x in (-W/2 + .7, W/2 - .7)]
    for i in range(9): k = 1 - i/9; slab(g, (0, .4 + H + .1 + .36*i, 0), ((W + 2.2)*(.58 + .42*k), .38, (D + 2.4)*k + .35), ('8f7a4e', 'a08a5a', '7f6c44')[i % 3], 'plank', bev=.03)
    y = .4 + H + 3.36; slab(g, (0, y, 0), (W*.62 + 1.2, .30, .85), '5a4a30', 'log'); [slab(g, (x, y + .22, 0), (.18, .22, 1.25), '4a3222', 'plank') for x in np.linspace(-W*.3, W*.3, 5)]
    [slab(g, (-W/2 + .4 + .22*i, 2.35 - .05*(i % 2), D/2 + 1.0), (.09, .42, .09), 'ece4d2', 'noise') for i in range(9)]; slab(g, (-W/2 + 1.3, 2.62, D/2 + 1.0), (2.2, .05, .05), WD, 'plank'); return g.mesh()
def fence(n=6):
    g = Build(); [slab(g, (0, .55, 1.5*i), (.16, 1.1, .16), WD, 'log') for i in range(n + 1)]; [slab(g, (0, y, .75*n), (.08, .10, 1.5*n + .2), '6a4a30', 'plank') for y in (.45, .85)]; return g.mesh()
def fuji():
    w, g = World(), Build(); r = np.random.default_rng(2); R = 44
    for x in range(-R, R + 1):
        for z in range(-R, 6):
            d = np.hypot(x, z)/R
            if d >= 1: continue
            h = 21*np.exp(-d*2.15)*1.06 - 2.4 - (1.2 if d < .06 else 0) + .7*np.sin(np.arctan2(z, x)*9)*d; h = int(round(h)); sl = 9 + 1.8*np.sin(np.arctan2(z, x)*7) + r.uniform(-.8, .8)
            for y in range(max(0, h - 5), h): w.put(x, y, z, 'eef2f8' if y > sl else '5b6a86' if y > 5 else '55707a', 'noise')
    w.build(g); return g.mesh()
def forest(cx, cz, seed, n=22, R=9, kinds=('cherry', 'oak', 'pine')):
    w, g, r = World(), Build(), np.random.default_rng(seed)
    for _ in range(n): btree(w, int(r.uniform(-R, R)), 0, int(r.uniform(-R*.6, R*.6)), kinds[int(r.choice(len(kinds), p=[.45, .30, .25] if len(kinds) == 3 else None))], int(r.integers(3, 6)), 2, int(r.integers(1, 999)))
    w.build(g); return g.mesh()
def wall(n=8):
    g = Build(); slab(g, (0, .5, 0), (n, 1., .9), ST, 'brick'); slab(g, (0, 1.55, 0), (n, 1.1, .6), PL, 'noise'); slab(g, (0, 2.2, 0), (n + .2, .22, 1.3), TL[0], 'tile'); slab(g, (0, 2.4, 0), (n + .2, .2, .7), TL[1], 'tile'); return g.mesh()
J = lru_cache(None)(lambda f, *a: f(*a))
def enemy_side(s):
    """Everything behind Kurogane and behind the army."""
    s.draw(J(fuji), T(-4, -3, 230) @ X(4.)); s.draw(J(castle), T(17.5, 5.5, 62, 0, .22) @ X(1.2)); g_ = J(hill_); s.draw(g_)
    s.draw(J(pagoda), T(-16, 2.5, 48, 0, .3) @ X(.95)); s.draw(J(torii, 6.0, 7.2), T(.2, 0, 19.5)); s.draw(J(torii, 5.0, 6.0), T(-.6, 0, 27.5))
    for x, z, a, q in ((10.5, 22, -.5, 1), (-11.5, 25, .6, 2), (17, 30, -.7, 3), (-19, 35, .4, 4), (8.5, 34, -.2, 5)): s.draw(J(minka, q), T(x, 0, z, 0, a + pi))
    for q, z in ((1, 4.2), (-1, 4.2), (1, 13.5), (-1, 16.5), (1, 23), (-1, 23)): s.draw(J(toro), T(q*4.6, 0, z))
    for i in range(9): s.draw(J(nobori, i % 4), T(-7.6 + 1.9*i, 0, 11.2 + .5*(i % 2), 0, pi + .06*(i % 3)))
    s.draw(J(bamboo, 1), T(12.5, 0, 9.5)); s.draw(J(bamboo, 2), T(-12.0, 0, 13.0)); s.draw(J(bamboo, 3), T(-14.5, 0, 6.5)); s.draw(J(forest, 0, 0, 5), T(27, 0, 26)); s.draw(J(forest, 0, 0, 6), T(-28, 0, 24)); s.draw(J(forest, 0, 0, 7, 16, 7, ('cherry', 'cherry')), T(4, 0, 43)); s.draw(J(forest, 0, 0, 8, 14, 6, ('cherry', 'cherry')), T(-7, 0, 41))
    s.draw(J(fence, 8), T(5.7, 0, 1)); s.draw(J(fence, 8), T(-5.9, 0, 3)); s.draw(J(wall, 14), T(16, 0, 38)); s.draw(J(wall, 14), T(-13, 0, 39))
def hill_():
    """Stone-faced hill for the castle, gentle green slopes, rice terraces with low walls."""
    w, g = World(), Build()
    for x in range(-44, 46):
        for z in range(37, 76):
            h = int(np.clip(5.6 - .040*((x - 15.5)**2 + (z - 62)**2)**.92*.35, 0, 6)); h = max(h, int(np.clip(2.6 - .02*((x + 16)**2 + (z - 48)**2), 0, 3)), int(np.clip((z - 60)*.35 + 1.5*np.sin(x*.21), 0, 6)))
            for y in range(max(0, h - 3), h): w.put(x, y, z, ('6c8a48', '628042')[(x*3 + z) % 2] if y == h - 1 else '857a62', 'grass' if y == h - 1 else 'brick')
    w.build(g); return g.mesh()
def ridge():
    w, g = World(), Build()
    for x in range(-14, 1):
        for z in range(-34, 35):
            h = int(np.clip((-x)*.62 + 1.8*np.sin(z*.17) + 1.2*np.sin(z*.41 + x*.3), 0, 11))
            for y in range(max(0, h - 3), h): w.put(x, y, z, ('63804a', '587544', '6d8a50')[(x*3 + z*5) % 3] if y == h - 1 else '7d6a50', 'grass' if y == h - 1 else 'brick')
    w.build(g); return g.mesh()
def west(s):
    """The side of the valley seen past Tetsu: farmhouses, a shrine gate, a pagoda on a wooded ridge."""
    s.draw(J(ridge), T(-34, 0, 4) @ X(1.3)); s.draw(J(minka, 11), T(-17, 0, 3.5, 0, 1.35)); s.draw(J(minka, 12), T(-20, 0, -6.5, 0, 1.8)); s.draw(J(torii, 5.2, 6.0), T(-13.5, 0, -1.8, 0, 1.45)); s.draw(J(pagoda), T(-31, 1.5, 9, 0, .5)); s.draw(J(toro), T(-10.5, 0, .8)); s.draw(J(toro), T(-10.5, 0, -4.4)); s.draw(J(bamboo, 9), T(-15.5, 0, 9.5)); s.draw(J(forest, 0, 0, 15), T(-27, 0, -2, 0, 1.5)); s.draw(J(forest, 0, 0, 16, 14, 7, ('cherry', 'cherry')), T(-24, 0, 14, 0, 1.5)); s.draw(J(fence, 6), T(-9.3, 0, 2))
def people_side(s):
    s.draw(J(torii, 6.4, 8.2), T(.3, 0, -20.5)); [s.draw(J(toro), T(q*4.9 + .2, 0, z)) for q, z in ((1, -5.), (-1, -11.), (1, -17.5), (-1, -18.))]
    s.draw(J(minka, 6), T(-12.5, 0, -25.5, 0, .5)); s.draw(J(pagoda), T(-6.5, 11, -58, .05, .2, .10)); s.draw(J(isle_, 5), T(-6.5, 11, -58, .05, .2, .10)); s.draw(J(minka, 8), T(9.5, 0, -30, 0, -.4)); s.draw(J(fence, 4), T(5.6, 0, -13)); s.draw(J(bamboo, 5), T(-15, 0, -13)); s.draw(J(bamboo, 6), T(16.5, 0, -15))
def isle_(seed): w, g, r = World(), Build(), np.random.default_rng(seed); under(w, -5, 6, -5, 6, r, 8); w.build(g); return g.mesh()
def hall(snow=True):
    """Training hall inside the gate: long roof, lit paper doors, porch."""
    g = Build(); slab(g, (0, .35, 0), (15, .7, 8), '74777a', 'brick'); slab(g, (0, 2.3, 0), (13, 3.2, 6), PL, 'noise'); [slab(g, (x, 2.3, 3.02), (.30, 3.2, .30), WD, 'log') for x in np.linspace(-6.5, 6.5, 8)]; [slab(g, (x, 2.0, 3.04), (1.46, 2.4, .10), 'f6d692', 'shoji', 1.5) for x in np.linspace(-5.57, 5.57, 7)]
    slab(g, (0, .85, 3.7), (13.4, .16, 1.5), '6a4a30', 'plank'); slab(g, (0, 3.98, 0), (14, .26, 7.2), WD, 'plank'); y = hip(g, 13.4, 6.6, 4.25, 7, 1.5, .34, snow=snow, keep=.30); slab(g, (0, y, 0), (6., .42, .8), DK, 'tile'); snow and slab(g, (0, y + .28, 0), (6., .16, .9), SN, 'noise', bev=.04); slab(g, (0, 4.6, 4.2), (2.4, .8, .12), '2c2a2a', 'plank'); slab(g, (0, 4.6, 4.28), (1.9, .46, .04), 'd8a43c', 'noise'); return g.mesh()
def steps_():
    g = Build(); [slab(g, (0, .02 + .015*(i % 2), 0 + 1.02*i), (2.5 + .25*(i % 3), .16, .90), ('7c8086', '6f737a', '878b90')[i % 3], 'brick', bev=.03) for i in range(24)]; return g.mesh()
def rope_():
    g = Build(); W = 5.6; P_ = [V(-W/2 + W*t, -.50*sin(pi*t), 0) for t in np.linspace(0, 1, 31)]; g.tube(P_, [.08 + .10*sin(pi*t) for t in np.linspace(0, 1, 31)], 'b89e6c', 10, kind=CLOTH); [slab(g, (-W/2 + W*t + .08*(-1)**j, -.50*sin(pi*t) - .22 - .19*j, .02), (.19, .20, .02), 'f2eee6', 'noise', bev=.002) for t in (.2, .4, .6, .8) for j in range(4)]; return g.mesh()
def snow_side(s, inside=True):
    s.draw(J(torii, 3.4, 3.4, True), T(-7.6, 0, 1.5, 0, 1.25)); s.draw(J(toro, 1.5, True), T(-4.7, 0, -.15)); s.draw(J(toro, 1.5, True), T(-6.9, 0, 3.6)); s.draw(J(toro, 1.5, True), T(-8.6, 0, -.6))
    s.draw(J(torii, 5.8, 6.6, True), T(-.3, 0, 13.5)); [s.draw(J(toro, 1.5, True), T(q*3.7 - .2, 0, z)) for q, z in ((1, 3.2), (-1, 3.2), (1, 8.4), (-1, 8.4), (1, 16.5), (-1, 16.5))]; inside and s.draw(J(rope_), T(0, 4.35, GZ + .42)); s.draw(J(torii, 5.2, 6.0, True), T(-1.2, 0, 25.)); s.draw(J(pagoda, True), T(-13.5, 0, -20, 0, .2) @ X(.95)); s.draw(J(pagoda, True, 3), T(12, 0, 24, 0, .4)); s.draw(J(fuji), T(70, -3, 250) @ X(4.))
    if inside: s.draw(J(hall), T(2.6, 0, -16.5)); [s.draw(J(toro, 1.5, True), T(x, 0, z)) for x, z in ((-1.7, -8.2), (4.6, -9.5))]; s.draw(J(steps_), T(1.0, 0, -13.2) @ np.diag([1, 1, .42, 1]))
