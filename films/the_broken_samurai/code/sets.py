"""Two places for the first minute, all in one-metre blocks: the broken valley and the mountain gate."""
from folk1 import *
def btree(w, x, y, z, kind='cherry', h=5, R=3, seed=1, snow=False):
    """Block tree: log trunk with a side limb, rounded crown of leaf blocks, open gaps, hanging tufts."""
    r = np.random.default_rng(seed); C = dict(cherry=('e59ab0', 'efb6c6', 'd98aa3', 'f3c9d4'), oak=('5f8238', '6f9443', '52722f'), pine=('2f5238', '3a6143', '274830'))[kind]; wood = '4a372c' if kind != 'pine' else '3a2c22'
    for j in range(h): w.put(x, y + j, z, wood, 'log')
    if kind == 'pine':
        H = h + 5
        for j in range(2, H + 1):
            q = (H - j)*.42 + .3; q = q*(1. if j % 2 == 0 else .62)
            for a in range(-4, 5):
                for b in range(-4, 5):
                    if a*a + b*b <= q*q + .3 and (a or b or j >= h) and r.random() > .06:
                        w.put(x + a, y + j, z + b, C[r.integers(3)], 'leaf')
        return
    dx, dz = [(1, 0), (0, 1), (-1, 0), (0, -1)][seed % 4]
    for j in range(2): w.put(x + dx*(j + 1), y + h - 2 + j, z + dz*(j + 1), wood, 'log')
    for cx, cy, cz, q in ((0, h + .6, 0, R), (dx*2.6, h - .2, dz*2.6, R*.72), (-dx*1.6 + dz, h + .1, -dz*1.6 + dx, R*.66)):
        for a in range(-R - 1, R + 2):
            for b in range(-R - 1, R + 2):
                for c in range(-R, R + 1):
                    if a*a + b*b + (c*1.55)**2 < q*q*r.uniform(.72, 1.12):
                        p = (x + int(round(cx)) + a, y + int(round(cy)) + c, z + int(round(cz)) + b)
                        if w.d.get(p, (0, 0))[1] != 'log': w.put(*p, C[r.integers(len(C))], 'leaf')
    for _ in range(9):                                                                             # hanging tufts
        a = r.uniform(0, 6.28); p = (x + int(round(cos(a)*(R - .4))), y + h - 1, z + int(round(sin(a)*(R - .4)))); w.put(*p, C[r.integers(len(C))], 'leaf')
DIRT, STONE = '6e4c30', '7d8084'
def under(w, x0, x1, z0, z1, r, deep=4, top='6f8a45'):
    """Torn-out piece of ground: turf on top, dirt, then stone, narrowing downward."""
    cx, cz = (x0 + x1 - 1)/2, (z0 + z1 - 1)/2
    for x in range(x0, x1):
        for z in range(z0, z1):
            e = max(abs(x - cx)/((x1 - x0)/2), abs(z - cz)/((z1 - z0)/2)); n = int(1 + deep*(1.05 - e)*r.uniform(.55, 1.15))
            if e > .85 and r.random() < .28: continue
            w.put(x, -1, z, top, 'turf')
            for j in range(2, n + 1): w.put(x, -j, z, DIRT if j < 3 else STONE, 'noise' if j < 3 else 'brick')
def roof(g, W, D, y, c=('3a444d', '46535d'), n=6, snow=False):
    for i in range(n):
        a = W + 1.8 - .10*i; d = (D + 1.8)*(1 - i/n) + .3; slab(g, (0, y + .30*i, 0), (a, .31, d), c[i % 2], 'tile', bev=.02)
        if snow: [slab(g, (0, y + .30*i + .19, q*(d/2 - (D + 1.8)/n/4)), (a + .05, .13, (D + 1.8)/n/2 + .08), 'e6edf5', 'noise', bev=.03) for q in (-1, 1)]
    slab(g, (0, y + .30*n, 0), (W + 1.9, .34, .62), shade(c[0], .8), 'tile', bev=.03); [slab(g, (q*(W + 1.9)/2, y + .30*n + .12, 0), (.32, .62, .74), shade(c[0], .7), 'tile', bev=.03) for q in (-1, 1)]
def house(seed, W=5, D=4, broken=True, wall='d9cdb4', ground=True):
    w, g, r = World(), Build(), np.random.default_rng(seed); wood = '4a3222'
    if ground: under(w, -W//2 - 1, W//2 + 3, -D//2 - 1, D//2 + 2, r)
    w.build(g); H = 2.7
    for x in np.linspace(-W/2, W/2, W + 1):
        for z in (-D/2, D/2): slab(g, (x, H/2, z), (.20, H, .20), wood, 'log')
    for z in np.linspace(-D/2, D/2, D + 1):
        for x in (-W/2, W/2): slab(g, (x, H/2, z), (.20, H, .20), wood, 'log')
    for i in range(W):
        x = -W/2 + .5 + i
        for z in (-D/2, D/2):
            if broken and r.random() < .16: slab(g, (x, .4, z), (.98, .8, .12), wall, 'noise'); continue
            if i % 2: slab(g, (x, 1.35, z), (.96, 2.1, .06), 'f2dfb4', 'shoji', .9); slab(g, (x, .18, z), (.98, .36, .14), wood, 'plank')
            else: slab(g, (x, H/2, z), (.98, H, .12), wall, 'noise'); slab(g, (x, .35, z), (1., .7, .15), '5b3c28', 'plank')
    for i in range(D): [slab(g, (x, H/2, -D/2 + .5 + i), (.12, H, .98), wall, 'noise') for x in (-W/2, W/2)]; [slab(g, (x*1.004, .35, -D/2 + .5 + i), (.15, .7, 1.), '5b3c28', 'plank') for x in (-W/2, W/2)]
    slab(g, (0, H, 0), (W + .4, .22, D + .4), wood, 'plank'); slab(g, (0, .06, 0), (W, .12, D), '6e4a30', 'plank'); roof(g, W, D, H + .2)
    for i in range(10): slab(g, (r.uniform(-W/2 - 1.4, W/2 + 1.4), r.uniform(-.4, 1.4), D/2 + r.uniform(.8, 1.7)), (.2, .12, .5), wood, 'plank', m=T(0, 0, 0))
    return g.mesh()
def isle(seed, kind='cherry', n=3):
    w, g, r = World(), Build(), np.random.default_rng(seed); under(w, -n, n + 1, -n, n + 1, r, 5); btree(w, 0, 0, 0, kind, 4, 3, seed)
    for _ in range(4): x, z = r.integers(-n + 1, n, 2); (x or z) and w.put(int(x), 0, int(z), ('6f8a45', STONE)[int(r.random() < .4)], ('leaf', 'brick')[int(r.random() < .4)])
    w.build(g); return g.mesh()
def bridge(seed=4):
    g, r = Build(), np.random.default_rng(seed); red = '9c3324'
    for i in range(22):
        x = i*.5 - 9.5; y = 2.1 - .034*x*x
        for z in np.arange(-1.5, 1.6, .5):
            if i > 18 and r.random() < .30*(i - 17): continue
            slab(g, (x, y, z), (.50, .16, .49), ('7a4a30', '6a3f29', '86543a')[r.integers(3)], 'plank')
        for q in (-1, 1): slab(g, (x, y - .22, q*1.55), (.52, .34, .22), red, 'plank'); slab(g, (x, y + .98, q*1.6), (.54, .14, .16), red, 'plank'); slab(g, (x, y + .58, q*1.6), (.54, .08, .08), red, 'plank')
        if i % 4 == 0: [slab(g, (x, y + .55, q*1.6), (.22, 1.30, .22), red, 'plank') or slab(g, (x, y + 1.26, q*1.6), (.28, .14, .28), '2a2c30', 'tile') for q in (-1, 1)]; [slab(g, (x, y - 1.3, q*1.2), (.30, 2.2, .30), '5a3a28', 'log') for q in (-1, 1)] if i % 8 == 0 else 0
    w = World(); [w.put(x, y, z, '6f8a45' if y == -1 else DIRT if y > -4 else STONE, 'turf' if y == -1 else 'noise' if y > -4 else 'brick') for x in range(-14, -9) for z in range(-3, 3) for y in range(-6 + abs(x + 12), 0)]; w.build(g); return g.mesh()
def cube(c, k): w, g = World(), Build(); w.put(0, 0, 0, c, k); w.build(g); return g.mesh()
CUBES = lru_cache(None)(lambda: [cube('6f8a45', 'turf'), cube(DIRT, 'noise'), cube(STONE, 'brick'), cube('8a8478', 'pave'), cube('7a4a30', 'plank'), cube('3a444d', 'tile')])
@lru_cache(None)
def valley_ground():
    w, g = World(), Build(); r = np.random.default_rng(3); crack = lambda x, z: abs(x - 5.5 - 1.6*np.sin(z*.45) - .6*np.sin(z*1.3)) < .62 + .05*max(0, -z - 6) or abs(x + 7.2 + 1.4*np.sin(z*.38 + 2)) < .60 + .06*max(0, -z - 4)
    burn = lambda x, z: z < 3 and np.sin(x*.55 + 1.3*np.sin(z*.31)) + np.sin(z*.47 + x*.2) + .5*np.sin(x*1.7 + z*1.3) > .55
    holes = ((-15, -22, 4.2), (13, -20, 4.6), (-3, -36, 5.5), (18, -33, 5), (-22, -34, 5), (9, -42, 5))
    for x in range(-34, 35):
        for z in range(-52, 40):
            if crack(x + .5, z + .5) or any((x - a)**2 + (z - b)**2 < q*q*r.uniform(.8, 1.15) for a, b, q in holes): continue
            road = abs(x + .5 - 1.1*np.sin(z*.16)) < 3.1; e = crack(x + 1.5, z + .5) or crack(x - .5, z + .5)
            for y in range(-7 if (e or any((x - a)**2 + (z - b)**2 < (q + 2.2)**2 for a, b, q in holes)) else -1, 0): w.put(x, y, z, ('8f7c60', '9a8668')[int(r.random() < .4)] if road and y == -1 else (('3b342a', '2f2a22', '4a4031')[(x*5 + z*3) % 3] if burn(x, z) else ('6b7340', '737a45', '616a3a')[(x*7 + z*3) % 3]) if y == -1 else DIRT if y > -4 else STONE, ('noise' if road or burn(x, z) else 'turf') if y == -1 else 'noise' if y > -4 else 'brick')
            if not road and r.random() < .010 and z < -3: w.put(x, 0, z, '7c9a4c', 'leaf')
    for x in range(-60, 61):                                                                     # far hills
        for z in list(range(-86, -54)):
            h = int((-z - 54 if z < 0 else z - 32)*.50 + 5*np.sin(x*.10 + 1) + 3*np.sin(x*.23 + z*.2) + 1); h > 0 and [w.put(x, y, z, ('63804a', '587544', '6d8a50')[(x*3 + z*5) % 3], 'grass') for y in range(max(0, h - 4), h)]; h > 1 and r.random() < .035 and [w.put(x + a, h + 1 + b, z + c, ('5f8238', '4f7034', 'e59ab0', '52722f')[(x*7 + z) % 4], 'leaf') for a in (-1, 0, 1) for b in (0, 1) for c in (-1, 0, 1) if abs(a) + abs(c) + b < 3]
    for x, z, k, sd in ((13, -11, 'cherry', 34), (-8, 19, 'cherry', 37), (15, 15, 'cherry', 38), (-20, 17, 'cherry', 41), (22, 20, 'cherry', 42), (20, 9, 'cherry', 43), (-19, 6, 'cherry', 45)): btree(w, x, 0, z, k, 4, 3, sd)
    [w.d.pop(p) for p in list(w.d) if w.d[p][1] == 'leaf' and 0 <= p[1] < 3 and abs(p[0]) < 7 and -19 < p[2] < 4]; w.build(g)
    for i in range(900):                                                                         # grass blades, pebbles and chips on the road
        x, z = r.uniform(-9, 9), r.uniform(-20, 12); road = abs(x - 1.1*np.sin(z*.16)) < 3.0
        if crack(x, z) or crack(x + .3, z) or crack(x - .3, z): continue
        if road: q = r.choice([.03, .05, .08, .0625]); slab(g, (x, q/2, z), (q*1.3, q, q), ('8a7a62', '75706a', '5f5348')[i % 3], 'noise', bev=.004)
        else: [slab(g, (x + r.uniform(-.12, .12), .07, z + r.uniform(-.12, .12)), (.018, r.uniform(.10, .24), .018), ('6d8f3c', '86a84e', '57762f')[j % 3], 'noise', bev=.003) for j in range(8)]
    return g.mesh()
# mesh, x, y, z, tilt(x,y,z)
CH = lru_cache(None)(lambda: [(house(2, 6, 4), 13.5, 9.0, -25, (-.08, -.45, .14)), (house(5, 5, 4), -1.5, 15.5, -39, (.12, .15, .10)), (house(7, 4, 4), 25, 15., -40, (.05, -.9, -.12)),
 (isle(6), 7.2, 15.8, -31, (-.10, .4, -.10)), (isle(12), 22.5, 5.2, -23, (.04, .6, .10)), (isle(15, 'oak'), 16, 20, -46, (0, 0, .1)), (isle(18), -29, 20.5, -46, (0, .3, -.1)),
 (bridge(), 3.2, 6.9, -27, (0, .35, .20)), (house(27, 4, 4), 20.5, 13.5, -29, (-.12, -.7, -.16)), (isle(30, 'cherry', 2), 10.0, 5.6, -17.5, (-.06, 1.2, .16)), (house(9, 5, 4), -17, 21, -45, (-.1, -.3, .2))])
def valley(s, t=1.7, dust=True):
    s.draw(valley_ground()); r = np.random.default_rng(8)
    for m, x, y, z, a in CH(): s.draw(m, T(x, y, z, *a))
    for i in range(150):
        a, z = r.uniform(-30, 30), r.uniform(-48, -13); a = a if a > -5 - .2*(z + 13) or i % 4 == 0 else -a; y = 1.6 + abs(r.normal(0, 1))*7 + (-z - 9)*.12; q = r.choice([.35, .5, .7, 1.], p=[.35, .3, .2, .15])
        if abs(a) < 5 and y < 5.5 + (-z - 9)*.1: continue
        if -16 < a < -2 and z > -32: continue
        s.draw(CUBES()[r.choice(6, p=[.24, .26, .24, .08, .10, .08])], T(a, y, z, *r.uniform(-.7, .7, 3)) @ np.diag([q, q, q, 1.]))
    weather.flakes(s, t, (0, 0, -8), n=420, half=(14, 5, 12), size=.045, speed=.6, flat=True, color=('ee9cb4', 'f6c0ce'), light=0.)
    if dust: weather.flakes(s, .7, (0, 0, -3), n=260, half=(7, 2.2, 8), size=.008, speed=.12, color=('d8b07a',), light=.12, seed=9, clear=.5)
# ---------------------------------------------------------------- the gate
GZ = -3.0; SN = 'e4ebf4'
@lru_cache(None)
def gate_world(morning=False):
    w, g = World(), Build(); r = np.random.default_rng(5)
    for x in range(-22, 23):
        for z in range(-26, 46):
            w.put(x, -1, z, SN, 'noise')
    for q in (-1, 1):
        for x in range(4, 23): X_ = q*x - (q < 0); w.fill((X_, 0, -4), (X_ + 1, 2, -2), '6d7178', 'brick'); w.put(X_, 2, -3, 'cfc6b4', 'noise'); w.put(X_, 3, -3, 'cfc6b4', 'noise')
    for x, z, h, sd in ((-8, 1, 4, 3), (9, 0, 4, 4), (-13, 5, 5, 5), (14, 6, 5, 6), (-10, -10, 7, 7), (9, -11, 7, 8), (-17, -6, 7, 9), (17, -8, 7, 10), (-9, -15, 8, 13), (13, -17, 9, 14), (-8, 14, 5, 21), (7, 20, 7, 22), (-11, 22, 7, 23), (10, 12, 6, 24), (4, 31, 8, 25), (13, 26, 8, 26), (-17, 15, 7, 27), (19, 17, 7, 28), (-8, 33, 9, 29), (7, 35, 9, 30)): btree(w, x, 0, z, 'pine', h, 3, sd, True)
    for x in range(-40, 41):
        for z in range(-60, -26): h = int((-z - 26)*.75 + 6*np.sin(x*.13 + 2) + 3*np.sin(x*.31)); h > 0 and [w.put(x, y, z, SN if y == h - 1 else '555b66', 'noise' if y == h - 1 else 'brick') for y in range(max(0, h - 5), h)]
    w.build(g); [slab(g, (x + .5, y + 1.08 + .04*((x + z) % 3), z + .5), (1.03, .18 + .08*((x + z) % 3), 1.03), SN, 'noise', bev=.05) for (x, y, z), c in list(w.d.items()) if c[1] == 'leaf' and (x, y + 1, z) not in w.d and r.random() < .86]
    for q in (-1, 1):
        for x in range(4, 23): slab(g, (q*(x + .5), 4.12, -2.5), (1.02, .24, 1.7), '39434c', 'tile'); slab(g, (q*(x + .5), 4.33, -2.5), (1.03, .22 + .05*(x % 3), 1.8), SN, 'noise', bev=.05); slab(g, (q*(x + .5), 2.08, -1.6), (1.02, .16, .8), SN, 'noise', bev=.04)
        slab(g, (q*3.1, 2.7, GZ + .1), (.72, 5.4, .72), '4a3021', 'log', bev=.03); slab(g, (q*3.1, .20, GZ + .1), (.95, .40, .95), '6d7178', 'brick', bev=.03); slab(g, (q*3.1, .45, GZ + .15), (.99, .10, .99), SN, 'noise', bev=.03)
    slab(g, (0, 4.95, GZ + .1), (8.4, .52, .60), '4a3021', 'plank', bev=.03); slab(g, (0, 4.35, GZ + .1), (7.2, .30, .40), '3e281b', 'plank', bev=.02); [slab(g, (-3.2 + .8*i, 5.32, GZ + .1), (.26, .26, 1.7), '3e281b', 'plank') for i in range(9)]
    b = Build(); roof(b, 7.4, 2.4, 5.55, ('323b44', '3d4750'), 6, True); m = b.mesh(); return g.mesh(), m
@lru_cache(None)
def leaf(q, marks=0):
    """One gate door, hinge at the origin, closing toward -q. Planks, iron straps, studs, ring."""
    g = Build(); W = 2.70; r = np.random.default_rng(6 + q)
    for i in range(9): slab(g, (-q*(W/9*(i + .5)), 2.08, 0), (W/9 - .012, 4.10, .16), ('6b4a31', '5f412b', '745138')[r.integers(3)], 'log', bev=.010)
    slab(g, (-q*W/2, 2.08, -.06), (W, 4.10, .04), '3a281b', 'plank', bev=0)
    for y in (.55, 2.1, 3.6): slab(g, (-q*W/2, y, .095), (W - .06, .20, .05), '2a2d33', 'noise', bev=.008); [g.box(V(-q*(.18 + .29*i), y, .130), V(.07, .07, .05), '4b5058', kind=STEEL, rough=.45, bevel=.015) for i in range(9)]
    g.box(V(-q*(W - .22), 1.72, .13), V(.17, .17, .05), '3a3e46', kind=STEEL, rough=.4, bevel=.02); a = np.linspace(0, 2*pi, 25); g.tube([V(-q*(W - .22) + .10*sin(t), 1.63 - .10*cos(t) + .02, .175) for t in a], .014, '5a5f68', 8, kind=STEEL, rough=.35)
    n = 0
    for i in range(marks):                                                                       # child-high scratches, pale fresh wood in a dark groove
        row, col = divmod(i, 17); x = .16 + col*.137 + r.uniform(-.026, .026); y = .74 + row*.150 + r.uniform(-.020, .020); h = r.uniform(.090, .128); L_ = r.uniform(-.20, .20)
        if x > W - .1: continue
        for d, c, z in ((.024, '2c1a0f', .0815), (.014, 'd6ae7a', .0835)): g.box(V(0, 0, 0), V(d, h*(1. if d > .02 else .92), .004), c, m=T(-q*(W - x), y, z, 0, 0, L_), bevel=0, kind=GEN, rough=.9)
    return g.mesh()
@lru_cache(None)
def drifts(seed=1, holes=()):
    """Deep soft snow in small steps, kept as blocks, with wells pressed where somebody knelt or walked."""
    w, g, r = World(), Build(), np.random.default_rng(seed)
    from scipy.ndimage import gaussian_filter as gf
    e = 1/8; X_ = np.arange(-15, 15, e); Z_ = np.arange(-2.55, 15, e); H = gf(r.random((len(X_), len(Z_))), 9); H = (H - H.min())/(H.max() - H.min()); H = .17 + .30*H; H += .34*np.clip(1.6 - np.abs(Z_ + 2.4)[None], 0, 1)*np.clip((np.abs(X_) - 2.7)/1.2, 0, 1)[:, None]
    H -= .12*np.exp(-(X_[:, None]/1.4)**2); H = np.maximum(H, .05)
    k = 2; H = H[::k, ::k].repeat(k, 0).repeat(k, 1)[:len(X_), :len(Z_)]                                # quarter-metre snow cells
    for hx, hz, rx, rz, d in holes: m = (np.abs(X_[:, None] + e/2 - hx) < rx) & (np.abs(Z_[None] + e/2 - hz) < rz); H[m] = np.minimum(H[m], d)
    H = np.maximum(np.round(H*24)/24, 1/24); P_, N_, I_, C_c = [], [], [], []; n = 0
    def quad(a, b, c, d, nr, col):
        nonlocal n; P_.extend((a, b, c, d)); N_.extend([nr]*4); C_c.extend([col]*4); I_.extend(((n, n + 1, n + 2), (n, n + 2, n + 3))); n += 4
    col = np.array(rgb(SN))
    for i, x in enumerate(X_):
        for j, z in enumerate(Z_):
            h = H[i, j]; c = col*r.uniform(.93, 1.04); quad((x, h, z), (x, h, z + e), (x + e, h, z + e), (x + e, h, z), (0, 1, 0), c)
            for di, dj, a, b, nr in ((1, 0, (x + e, z + e), (x + e, z), (1, 0, 0)), (-1, 0, (x, z), (x, z + e), (-1, 0, 0)), (0, 1, (x, z + e), (x + e, z + e), (0, 0, 1)), (0, -1, (x + e, z), (x, z), (0, 0, -1))):
                u, v = i + di, j + dj; o = H[u, v] if 0 <= u < len(X_) and 0 <= v < len(Z_) else 0.
                if o < h - 1e-6: quad((a[0], o, a[1]), (b[0], o, b[1]), (b[0], h, b[1]), (a[0], h, a[1]), tuple(.55*np.array(nr) + V(0, .83, 0)), c)      # soft shade: loose snow has no hard edge
    g.add(np.array(P_), np.array(N_, float), np.array(I_), np.array(C_c), kind=GEN, rough=.85); return g.mesh()
lamp_m = lru_cache(None)(lambda: props.paper_lantern(light=1.9))
