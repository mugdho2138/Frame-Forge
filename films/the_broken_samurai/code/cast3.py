"""Everyone else, in the same block language as hero.py."""
from hero import *; import hero as H_
GREY = [np.array(list(bytes.fromhex(x)), float) for x in ('8f8d88', 'a9a69f', 'c9c6be')]; STREAK = [np.array(list(bytes.fromhex(x)), float) for x in ('1c1a1d', '2a2729', '6e6a68')]; WARM = [np.array(list(bytes.fromhex(x)), float) for x in ('1f1815', '2c221d', '463529')]
kim0 = kimono
def kimono(k, c, hakama=None, inner='e6dfcf', **q):
    kim0(k, c, inner=inner, hakama=hakama, **q)
    if hakama: H_.hakama(k, hakama, 'e8e0d0')
def scar(k): [k.box(HEAD, ((4.6 + .55*i)*PX, .125 + .0137*i, .2113), (.0137, .0137, .003), 'e0b096', kind=SKIN) for i in range(3)]
def jp_face(k, s, eyes='2a1a12', brow='17100d', jaw=1., long=0., soft=0., eye=1., nose=1., thick=1., age=0., stubble=0., lip=None, gaunt=0., lash=0., **_):
    B = lambda p, d, c, kind=SKIN, **q: k.box(HEAD, p, d, c, kind=kind, **q); W = 16*PX; lo = .051 - .5*PX*max(0, long)*1.6; f = soft > .6
    B((0, (.47 + lo)/2, 0), (W, .47 - lo, .42), s); k.box(CHEST, (0, NECK + .005, -.005), (.205 - .04*f, .20, .19 - .03*f), shade(s, .86), kind=SKIN); B((0, .03, -.005), (.200 - .04*f, .08, .185 - .03*f), shade(s, .86))
    if jaw > 1.1: B((0, lo + 2*PX, .002), (W + PX*(jaw - 1)*5, 4*PX, .420), shade(s, .985))                                        # heavy jaw
    eh = (2*PX + (.012 if soft > .3 else 0))*(.62 + .38*eye) if eye < 1 else 2*PX + .012*(soft > .3) + PX*.45*(eye - 1)*4
    for q in (-1, 1):
        B((q*(W/2 + .010), .215, -.010), (.022, .105, .075), shade(s, .96)); B((q*(W/2 + .0215), .215, 0), (.003, .055, .035), shade(s, .70)); x = q*.105
        B((x, .226, .2105), (4*PX + .010, eh + .014, .004), shade(s, .88)); B((x, .226, .2125), (4*PX, eh, .004), 'efeae2', kind=GLOSS, rough=.3); e = EYE[q]; w = 2.5*PX if eye >= .75 else 2.1*PX
        k.box(e, (0, -.006, 0), (w, eh, .005), eyes, kind=GLOSS, rough=.15, bev=.001); k.box(e, (0, -.006 + eh/4, .0014), (w, eh/2, .004), '0d0706', kind=GLOSS, rough=.12, bev=.001); k.box(e, (0, -.006 - eh/2 + .0065, .0014), (w, .013, .004), shade(eyes, 1.9), kind=GLOSS, rough=.15, bev=.001); k.on(e).box(V(-PX*.55, -.006 + eh/2 - .009, .0040), V(.0125, .0125, .002), 'ffffff', bevel=0, kind=GLOW, extra=.5)
        k.box(SHUT[q], (0, -.5, .0045), (4*PX + .004, 1., .008), shade(s, .92), kind=SKIN); k.box(LID[q], (0, .001, .0075), (4*PX + .004, .0055 + .005*lash, .010), '140c0a', kind=GEN); k.box(LOLID[q], (0, -.018, .002), (4*PX, .010, .005), shade(s, .97), kind=SKIN)
        if lash > .8: k.box(LID[q], (q*(2*PX + .006), -.008, .006), (.010, .020, .008), '140c0a', kind=GEN)
        t = .024*thick; k.box(BROW[q], (-q*PX, -.005, .001), (2.05*PX, t, .012), brow, kind=GEN); k.box(BROW[q], (q*PX, .004, .001), (2.05*PX, t, .012), brow, kind=GEN)
        if age > .3: B((q*3.5*PX, .118, .2112), (PX*.35, 2.6*PX, .003), shade(s, .82)); B((q*3.8*PX, .188, .2112), (3.4*PX, PX*.3, .003), shade(s, .80))
        if gaunt > .3: [B((q*(7.5 - i)*PX, .120 - i*PX*.5, .2111), (PX, (3 - i)*PX, .003), shade(s, 1 - (.16 - .05*i)*gaunt)) for i in range(3)]
        if soft > .6 and not gaunt: B((q*5.6*PX, .148, .2111), (2*PX, PX, .003), shade(s, .97).replace(shade(s, .97)[2:4], '%02x' % int(int(shade(s, .97)[2:4], 16)*.88)))
    if age > .6: [B((0, .330 + .024*i, .2112), ((8 - 2*i)*PX, .005, .003), shade(s, .82)) for i in range(2)]
    n = nose*(1 - .15*f); B((0, .180, .2115), (1.*PX*n, 2.4*PX, .006), shade(s, 1.05)); B((0, .152, .2150 + .004*(n - 1)*4), (1.6*PX*n, .85*PX*n, .015*n), shade(s, 1.07)); B((0, .1385 - .006*(n - 1), .2130), (1.6*PX*n, .005, .008), shade(s, .66))
    L = lip or shade(s, .60); mw = (3.6 - .8*f)*PX; k.box(MOUTH, (0, 0, .003), (mw, .0095, .007), L if lip else shade(s, .55), kind=GEN); k.box(JAW, (0, -.0125, .002), (mw*.66, .011, .006), shade(L, 1.25) if lip else shade(s, .84), kind=SKIN)
    if stubble:
        r = np.random.default_rng(3)
        for i in range(-7, 8):
            for j in range(4):
                if (abs(i) < 3 and j > 1) or r.random() > .70 + .3*stubble: continue
                B((i*PX, lo + (j + .5)*PX, .2112), (PX, PX, .003), shade(s, r.uniform(.83, .92)))
F = FULL; S0 = SIDE
FR = dict(H_.FRINGE)
FR['boy2'] = (F*5 + ['##################', '##.######.#####.##', '##..##.##...##..##', '##...........#..##', '##..............##', '#................#'], ['...############...'] + ['.################.']*2 + ['.###.####.#######.', '.##...###...####..', '......#......#....'], ['...####..####.....', '..#####..#####....', '...##.....##......'])
FR['battle'] = FR['sweep']
FR['mature'] = (F*5 + ['########.#########', '#######..#########', '#####.....########', '####........######', '###..........#####', '###...........####', '##............####', '##.............###', '#...............##'], ['..##############..'] + ['.################.']*2 + ['.######...#######.', '.#####.....######.', '.####.......#####.', '..##.........####.', '..............###.', '..............##..'], ['...####....#####..', '..#####....######.', '...###......####..', '............###...'])
FR['old'] = (F*3 + ['##################', '######......######', '####..........####', '###............###', '##..............##', '##..............##', '#................#'], ['..##############..', '.################.', '.#####.####.#####.'], [])
FR['slick'] = (F*4 + ['########..########', '#####........#####', '###............###', '##..............##', '##..............##', '##..............##', '#................#'], ['..##############..'] + ['.################.']*2 + ['.######....######.', '..###........##...'], ['...####....####...', '...###......###...'])
FR['spiky'] = (F*4 + ['##################', '####.####.####.###', '##.#..##...##..###', '##.............###', '##..............##', '#................#'], ['.################.', '.################.', '.###.####.####.##.', '..##..##...##..#..'], ['..##..###..##..#..', '...#...#....#.....'])
FR['spiky2'] = (F*4 + ['######.#####.#####', '##.##...###...####', '##.#.....#.....###', '##..............##', '##..............##', '#................#'], ['.################.', '.################.', '..###..####..###..', '...#....##....#...'], ['..###..###..###...', '...#....#....#....'])
FR['short'] = (F*4 + ['##################', '#####.######.#####', '###....###....####', '##..............##', '##..............##', '##..............##', '#................#'], ['..##############..', '.################.', '.######.#####.###.', '..###....###......'], [])
FR['neat'] = (F*5 + ['####.#############', '###...############', '##.....#######.###', '##.......####...##', '##..............##', '#................#'], ['..##############..'] + ['.################.']*2 + ['.###..###########.', '.##....#########..', '........######....'], ['.......######.....', '......########....', '.......######.....'])
FR['mother'] = (F*4 + ['########..########', '######......######', '####..........####', '###............###', '###............###', '##..............##', '##..............##', '##..............##', '##..............##', '##..............##', '#................#'], ['..##############..'] + ['.################.']*2 + ['.######....######.', '.####........####.', '.###..........###.', '.##............##.'], [])
FR['bob'] = (F*7 + ['###.####.###.#####', '###............###', '###............###', '###............###', '###............###', '###............###', '###............###', '##..............##'], ['..##############..'] + ['.################.']*4 + ['.#####.####.#####.'], ['....##########....', '...############...', '....###.###.###...'])
FR['kuro'] = (F*5 + ['##################', '####.#############', '###...############', '##....#####.######', '##.....####..#####', '##......##....####', '##............####', '##.............###', '#..............##.', '...............#..'], ['..##############..'] + ['.################.']*2 + ['.####.###########.', '.###...##########.', '.##.....#########.', '........####.####.', '.........##...##..'], ['.....#########....', '....###########...', '.....####.####....', '......##...##.....'])
FR['wild'] = (F*5 + ['######...#########', '#####.....########', '####.......#######', '####........###.##', '###.........##..##', '###..........#..##', '###.............##', '###.............##', '##..............##', '##..............##', '##..............##', '#................#'], ['..##############..'] + ['.################.']*2 + ['.######..########.', '.####......######.', '.###........####..', '.###.........##...', '..##..............', '..#...............'], ['...####...#####...', '..####.....#####..', '...##.......###...'])
FR['under'] = (['..................']*5 + ['##################', '####.######.######', '##..............##', '##..............##', '#................#'], [], [])
LONGS = ['################']*12 + ['##############..', '.############...', '.####.######....', '..##...###......']
def style(k, name, tail=0, tie=RED, knot=None, tuft=None, long=0, low=None, pal=None, hug=False):
    old = H_.PAL; H_.PAL = pal or (WARM if name in ('mother', 'bob', 'under', 'spiky', 'spiky2') else PAL); h = Hair(k, seed=len(name)); r = h.r; a, b, c = FR[name]; h.front(a); h.front(b, 1); h.front(c, 2)
    girl_ = name in ('mother', 'bob'); wide = name in ('bob', 'wild', 'mother') or long
    if name == 'under':
        for q in (-1, 1): h.side(q, ['.'*16]*5 + ['################', '#######.#######.', '#.###...######..', '..#.....#####...'])
        h.back(['.'*18]*5 + ['##################']*3 + ['..####.###.####...'])
    elif name in ('old', 'slick', 'spiky', 'spiky2', 'short'):
        [h.side(q, ['################']*5 + ['#######.######..', '####....######..', '##......#####...', '#.......####....', '#.......##......']) for q in (-1, 1)]; h.back(BACK[:10] + ['....##########....'])
    elif name in ('mother', 'bob', 'wild'):
        L_ = LONGS if name != 'bob' else ['################']*15; [h.side(q, L_) for q in (-1, 1)]; h.back(['##################']*(15 if name == 'bob' else 13) + ([] if name == 'bob' else ['.################.', '..#############...', '...###.####.###...']))
        if name == 'wild': [h.side(q, ['..####..#####...', '.#####.#######..', '.####..######...', '..###..#####....', '..##...####.....', '.......###......', '........##......'], 1) for q in (-1, 1)]; h.back(['']*4 + ['..##############..']*8 + ['...####.####.##...', '....##...##.......'], 1)
    else: [h.side(q, SIDE + (['.........####...', '..........#.#...'] if long else [])) for q in (-1, 1)]; [h.side(q, ['...####.........', '..#######.###...', '..#######.####..', '..###.###.####..', '...##..##..###..', '...#...##...#...'], 1) for q in (-1, 1)]; h.back(BACK + (['...####.####.##...', '....##...##.......'] if long else []))
    st = r.integers(-1, 2, 60); sp = name in ('spiky', 'spiky2', 'boy', 'boy2', 'wild')
    def top(i, l):
        if name == 'under': return -1
        n = int(-8 <= i <= 7 and 0 <= l <= 14)
        if name in ('old', 'slick', 'mother', 'bob', 'short'): return n + int(-6 <= i <= 5 and 1 <= l <= 12)
        n += -7 + st[l//2 + 4] <= i <= 5 + st[l//3 + 9] and 0 <= l <= 12
        if sp: n += int(((i + 9)//2*7 + (l + 2)//3*5) % 4 in (0, 1) and -7 <= i <= 6) + int(((i + 9)//2*7 + (l + 2)//3*5) % 4 == 0 and -6 <= i <= 5)*(2 if name.startswith('spiky') else 1)
        else: n += -5 + st[l//3 + 14] <= i <= 1 + st[l//2 + 20] and 2 <= l <= 10
        return int(n)
    if name != 'under': h.top(top)
    if tail:
        for z, y0, y1, w in ((15, 0, 4, 3), (16, 1, 5, 2)): [h.put(x, y, z, .9) for x in range(-w, w) for y in range(y0, y1)]
        k.box(HEAD, (0, .47 + 2.6*PX, .21 - 17.6*PX), (4.6*PX, 3.8*PX, 1.2*PX), tie); [k.box(HEAD, (q*2.8*PX, .47 + .2*PX, .21 - 18.*PX), (.8*PX, 4*PX, .5*PX), shade(tie, .92), r=(0, 0, q*.25)) for q in (-1, 1)]
        for z, y0, y1, w in ((18, 1, 7, 2), (19, 1, 8, 3), (20, 0, 8, 3), (21, -2, 7, 4), (22, -tail, 6, 4), (23, -tail - 2, 3, 3), (24, -tail - 1, -1, 2)):
            for x in range(-w, w): t_ = 0 if y0 > -3 else int(r.integers(0, 4)); [h.put(x, y, z, 1.06 if (x + z) % 3 == 0 else .95) for y in range(y0 + t_, y1 - (abs(x + .5) > w - 1))]
    if knot == 'bun': k.box(HEAD, (0, .47 + 2.3*PX, .21 - 11.*PX), (3.6*PX, 1.2*PX, 3.6*PX), tie); [h.put(x, y, z, 1.) for x in range(-2, 2) for y in range(3, 6 + (abs(x + .5) < 1)) for z in range(9, 13)]
    if knot == 'fold': k.box(HEAD, (0, .47 + 2.6*PX, .21 - 12.4*PX), (3*PX, 1.6*PX, 1.5*PX), 'e6dfcf'); [h.put(x, y, z, 1.) for x in range(-1, 1) for y in (2, 3) for z in range(4, 15) if not (y == 2 and z < 11)]
    if tuft: k.box(HEAD, (0, .47 + 3.2*PX, .21 - 9.*PX), (2.4*PX, 1.1*PX, 2.4*PX), tuft); [h.put(x, y, z, 1.) for x, z in ((-1, 8), (0, 8), (-1, 9), (0, 9)) for y in range(4, 6)]; [h.put(x, 6, z, 1.05) for x, z in ((-2, 8), (1, 9), (0, 7))]
    if low: k.box(HEAD, (0, .47 - 13.*PX, .21 - 16.6*PX), (3.4*PX, 1.5*PX, 2*PX), low); [h.put(x, y, 16 + (y < -16), 1.) for x in range(-2, 2) for y in range(-24 + abs(x)*1, -13)]
    if hug: [h.v.pop(q) for q in list(h.v) if -6 <= q[1] <= -3 and (q[2] <= -2 or q[2] >= 16 or q[0] in (9, -10)) and q[1] in ((-4, -3) if q[2] <= -2 else (-6, -5, -4, -3))]
    h.bake(); H_.PAL = old
def band(k, c, knot=1, w=1.35):
    y = .47 - 3.6*PX; y = .47 - 3*PX; k.box(HEAD, (0, y, -.2*PX), (17.7*PX, 1.7*PX, .42 + 2.7*PX), c); k.box(HEAD, (0, y - .75*PX, -.2*PX), (17.8*PX, .2*PX, .42 + 2.8*PX), shade(c, .82))
    if knot: k.box(HEAD, (0, y, -.21 - 1.9*PX), (2.6*PX, 2.4*PX, 1.*PX), c); [k.box(HEAD, (q*1.4*PX, y - 5*PX, -.21 - 2.2*PX), (1.1*PX, 9*PX, .4*PX), shade(c, .95), r=(.12, 0, q*.16)) for q in (-1, 1)]
def moustache(k, c='2a1c16'):
    for q in (-1, 1): [k.box(HEAD, (q*(.6 + 1.*i)*PX, .1205 + (0, -.15, -.1, .35, 1.1)[i]*PX, .2165), (1.05*PX, (1.1, 1.2, 1.05, .9, .8)[i]*PX, .014), shade(c, (1., 1.15, .95, 1.1, 1.)[i]), kind=GEN) for i in range(5)]
def pot(k):
    """Iron cooking pot built from square rings: rim, belly, stepped base, two lugs, dents."""
    o = dict(kind=STEEL, rough=.45)
    for y, w, c in ((.385, 20.5, '4c4f55'), (.415, 19, '34363b'), (.452, 19.6, '37393e'), (.489, 19.6, '34363b'), (.526, 19, '37393e'), (.563, 17.4, '33353a'), (.596, 14.4, '37393e'), (.622, 10, '33353a')): k.box(HEAD, (0, y, 0), (w*PX, .038 if y > .4 else .026, w*PX), c, **o)
    for q in (-1, 1): k.box(HEAD, (q*10.4*PX, .470, 0), (1.6*PX, 1.*PX, 5*PX), '55585e', **o); [k.box(HEAD, (q*11.2*PX, .470, z*2.4*PX), (1.4*PX, 1.*PX, .9*PX), '55585e', **o) for z in (-1, 1)]
    for x, y, w, h_ in ((4, .489, 3, 1.4), (-5, .440, 2, 1.1), (-1.5, .526, 2, 1.)): k.box(HEAD, (x*PX, y, 9.75*PX), (w*PX, h_*PX, .012), '202226', kind=STEEL, rough=.8)
def jingasa(k):
    for i, (w, c) in enumerate(((29, '1f2126'), (27, '26282e'), (23.5, '1d1f24'), (20, '26282e'), (16, '1d1f24'), (12, '26282e'), (8, '1d1f24'), (4, '26282e'))): k.box(HEAD, (0, .392 + .0265*i, 0), (w*PX, .0275, w*PX), c, kind=GLOSS, rough=.42)
    k.box(HEAD, (0, .379, 0), (26*PX, .010, 26*PX), '5a2a25')
def cape(k):
    r = np.random.default_rng(3)
    for y, ax, az, L in ((.640, .27, .165, .16), (.555, .435, .205, .24), (.40, .450, .222, .26), (.22, .455, .236, .26)):
        n = 56
        for i in range(n):
            a = 2*pi*i/n; c_, s_ = cos(a), sin(a); p = 4.; e = (abs(c_)**p + abs(s_)**p)**(-1/p); x, z = ax*e*c_, az*e*s_
            if s_ > .7 and abs(x) < .085 and y < .6: continue
            l_ = L*r.uniform(.80, 1.18); k.box(CHEST, (x, y - l_/2, z), (.052 if abs(z) > az*.95 else .018, l_, .018 if abs(z) > az*.95 else .034), shade('94804f', r.uniform(.66, 1.14)), bev=.001)
    for q in (-1, 1): [k.box(CHEST, (q*(.09 + .068*i), .632 - .006*i, 0), (.070, .022, .39), shade('94804f', .85 + .07*(i % 3))) for i in range(6)]
def grime(k, *P): [k.box(HEAD, (round(p[0]/PX)*PX, round(p[1]/PX)*PX, .2113), (max(1, round(d[0]/PX))*PX, PX, .003), '9a7658', kind=SKIN) for p, d, a in P]
sr0 = short_robe
def short_robe(k, c, s, hem=.20, wrap=None, under=None): sr0(k, c, s, hem, wrap, under); H = .10 + hem*.95; k.box(HIP, (0, -.12 - H/2, 0), (.455, H, .272), c); k.box(HIP, (0, -.12 - H, 0), (.459, .014, .276), shade(c, .70)); k.box(HIP, (.06, -.12 - H/2, .1375), (.012, H, .004), shade(c, .72))
TS = SK
def tface(k, young=0., scar=True, **q): head(k, TS, boy=young > .5, scar=scar)
def shard(k):
    for q in (-1, 1): k.box(CHEST, (q*.048, .505, .147), (.006, .17, .005), RED, r=(0, 0, -q*.36), bev=.002)
    k.box(CHEST, (0, .418, .153), (.040, .036, .010), 'e6e0d2', r=(0, 0, .5), kind=GLOSS, rough=.25, bev=.005); k.box(CHEST, (.004, .420, .159), (.004, .032, .002), '4a6f96', r=(0, 0, .2), bev=.001)
def t1():                                                                                       # village boy
    k = K2(11); tface(k, 1., False); style(k, 'boy', tuft='6a5a48'); kimono(k, '9c8f78', inner='857a66', edge='6e6452', sash='4c4032', skin=TS, sleeve=0, seed=5); short_robe(k, '9c8f78', TS, .16); redo(k, *[LEG[q][2] for q in (1, -1)]); feet(k, TS); bare_forearm(k, TS, n=0, mus=.86); hands(k, TS)
    for x, y, w, h, c in ((-.13, .22, .13, .12, '3f4f66'), (.15, .40, .09, .10, '5a5f66')): k.box(CHEST, (x, y, .1205), (w, h, .006), c, r=(0, 0, .06), bev=.002); [k.box(CHEST, (x - w/2 + w*(i + .5)/5, y + j*h*.32, .1245), (.012, .0035, .002), 'd8cfba', bev=.0005) for i in range(5) for j in (-1, 0, 1)]
    k.box(HIP, (.12, -.10, .1365), (.12, .11, .006), '3f4f66', r=(0, 0, -.08), bev=.002); grime(k, ((-.140, .140, .2030), (.048, .020, .003), .3), ((.150, .120, .2030), (.034, .016, .003), -.4), ((.03, .330, .2035), (.05, .016, .003), .1)); return k.mesh()
def t2():                                                                                       # new pupil in a borrowed, too-big uniform
    k = K2(12); tface(k, .95, False); style(k, 'boy2', tuft='8a8068'); kimono(k, 'cfc6b0', inner='b9b09a', edge='a69c86', hakama='6d7480', sash='5b5446', skin=TS, sleeve=.25, seed=6); stitches(k, 'e9e2d0', 8); hands(k, TS)
    for q in (1, -1): k.box(ARM[q][1], (0, -.175, 0), (.150, .040, .168), 'b9b09a', bev=.012); k.box(LEG[q][1], (q*.018, -.255, 0), (.252, .040, .300), '5d646f', bev=.012)                  # sleeves and hems rolled up
    k.box(HEAD, (-.150, .150, .2030), (.050, .036, .003), '9a7a86', r=(0, 0, .3), kind=SKIN, bev=.001); return k.mesh()
t3 = young
t4 = samurai

def t5():                                                                                       # winter road: straw rain cape and leg wraps
    k = K2(15); tface(k); style(k, 'messy', tail=6, tie='4a4238', long=1); kimono(k, '2a3140', inner='7d7568', edge='1a202c', sash='14161c', skin=TS, sleeve=0, seed=9); short_robe(k, '2a3140', TS, .12, wrap='6b6252', under='262a32'); redo(k, *[LEG[q][2] for q in (1, -1)]); feet(k, TS, sock='4a463e'); 
    cape(k)
    k.box(CHEST, (0, .605, .150), (.12, .020, .020), '7a1f1a', bev=.006); [k.box(CHEST, (q*.025, .545, .188), (.014, .10, .010), '7a1f1a', r=(0, 0, q*.25), bev=.003) for q in (-1, 1)]; two_swords(k); hands(k, TS); return k.mesh()
def t6():                                                                                       # last battle: sleeves tied, light arm and shin guards, headband, the mended child's sword on his back
    k = K2(16); tface(k); style(k, 'battle', tail=7, long=1, hug=True); kimono(k, 'e9e2d2', inner='26324a', edge='26324a', hakama='1f2838', sash='7a1f1a', skin=TS, sleeve=0, seed=10); bare_forearm(k, TS, n=0); tasuki(k); shard(k); hands(k, TS)
    band(k, 'f2ede2')
    for q in (1, -1):
        b = ARM[q][1]; k.box(b, (0, -.135, 0), (.116, .19, .126), '222a38', bev=.02); [k.box(b, (q*.058, -.135, -.042 + .021*i), (.012, .18, .014), '6b7078', kind=METAL, rough=.35, bev=.003) for i in range(5)]; [k.box(b, (0, -.06 - .15*i, 0), (.122, .012, .132), RED, bev=.003) for i in range(2)]; k.box(ARM[q][2], (q*.026, -.03, 0), (.010, .075, .080), '6b7078', kind=METAL, rough=.35, bev=.004)
        l = LEG[q][1]; redo(k, l); k.box(l, (0, -.02, 0), (.215, .13, .250), '1f2838', bev=.03); k.box(l, (0, -.19, 0), (.150, .27, .165), '222a38', bev=.02); [k.box(l, (-.050 + .025*i, -.18, .084), (.016, .23, .010), '6b7078', kind=METAL, rough=.35, bev=.003) for i in range(5)]; [k.box(l, (0, -.09 - .17*i, 0), (.156, .012, .172), RED, bev=.003) for i in range(2)]
    m = T(0, .30, -.175, 0, 0, .75); k.box(CHEST, (0, 0, 0), (.055, .62, .045), 'cfc3a6', m=m, bev=.014); [k.box(CHEST, (0, -.24 + .08*i, 0), (.060, .010, .050), RED, m=m, bev=.003) for i in range(7)]; k.box(CHEST, (0, .36, 0), (.034, .14, .034), '2a2622', m=m, bev=.008)
    k.box(CHEST, (.12, .20, .1205), (.012, .16, .004), 'b8a98c', r=(0, 0, -.6), bev=.001); return k.mesh()
def t7():                                                                                       # grown master
    k = K2(17); jp_face(k, TS, jaw=1.05, long=.5, eye=.92, tilt=.06, thick=1.2, nose=1., age=.35); scar(k); style(k, 'mature', tail=9, tie='7a1f1a', long=1); kimono(k, '6b6a60', inner='efe9dc', edge='45443c', hakama='2e3036', sash='1b1a18', skin=TS, seed=11); haori(k, '1f3d3f', cord='d9cfba'); hands(k, TS); shard(k)
    for P in (((-.185, .58), (-.165, .47), (-.200, .36), (-.170, .22), (-.195, .06), (-.175, -.10)), ((.190, .50), (.165, .38), (.200, .24), (.180, .10), (.200, -.08))): seams(k, P, 'c9973a', .1455, .006)
    seams(k, ((-.165, .47), (-.145, .42)), 'c9973a', .1455, .005); seams(k, ((.0, .58), (.05, .45), (-.03, .30), (.06, .16), (.0, 0.), (.05, -.14)), 'c9973a', -.142, .008); seams(k, ((-.03, .30), (-.13, .22), (-.16, .10)), 'c9973a', -.142, .006); return k.mesh()

def beard(k, w='cfccc4'):
    r = np.random.default_rng(2); B = k.on(HEAD); W = {-13: [(-4, -1), (1, 4)], -14: [(-7, -4), (4, 7)], -15: [(-7, 7)], -16: [(-6, 6)], -17: [(-6, 6)], -18: [(-5, 5)], -19: [(-4, 4)], -20: [(-3, 3)], -21: [(-2, 2)], -22: [(-1, 1)]}
    for lay in (0, 1):
        for j, spans in W.items():
            if lay and not -20 <= j <= -15: continue
            for i0, i1 in spans:
                for i in range(i0 + lay, i1 - lay):
                    if j < -17 and r.random() < .12: continue
                    B.box(V((i + .5)*PX, .47 + (j + .5)*PX, .212 + PX*(.45 + lay*.8)), V(PX, PX, PX*.9), shade(w, (.86, 1.04, .95)[(i + 9) % 3]*r.uniform(.94, 1.06)), bevel=0, kind=GEN, rough=.7)
    for q in (-1, 1): [B.box(V(q*(6.5 + n % 2*.5)*PX, .47 - (10.5 + n)*PX, .212), V(PX, PX, PX*.7), shade(w, .92), bevel=0, kind=GEN) for n in range(4)]
def genzo():
    k = K2(21); s = 'c4946c'; jp_face(k, s, jaw=.95, long=.45, eye=.74, tilt=-.03, brow='b9b6ae', thick=.8, nose=1.08, age=1., gaunt=.5); style(k, 'old', knot='bun', tie='5a3420', pal=GREY); beard(k); kimono(k, '66684f', inner='ddd5c2', edge='3d4030', hakama='4a453c', sash='4c3424', skin=s, seed=8); haori(k, '54402f', cord='b7a988'); two_swords(k, '2a1a12'); hands(k, s)
    for x, y, w, h, c in ((-.19, -.02, .075, .08, '6e5642'), (.19, .10, .07, .06, '66684f')): k.box(CHEST, (x, y, .1455), (w, h, .004), c, r=(0, 0, .06), bev=.001); [k.box(CHEST, (x + a*w/2, y + b_*h*.3, .149), (.010, .003, .002), 'cfc3a6', bev=.0005) for a in (-1, 1) for b_ in (-1, 0, 1)]
    return k.mesh()
def genzo_young():
    k = K2(22); s = 'c99a72'; jp_face(k, s, jaw=1., long=.4, eye=.80, tilt=.10, thick=1.1, nose=1.05, age=.35, gaunt=.35); hair_shaven(k); kimono(k, '3a2f3a', inner='efe9dc', edge='1c161c', hakama='5a4a5c', sash='151116', skin=s, seed=9); vest(k, '5a4a5c', 'e0d6c2'); two_swords(k); hands(k, s); return k.mesh()
def hair_shaven(k, c='14100e'): style(k, 'slick', knot='fold')
def daiki_boy():
    k = K2(31); s = 'b88058'; jp_face(k, s, soft=.35, jaw=1.10, eye=.95, tilt=.10, thick=1.25, nose=1.12); style(k, 'spiky'); kimono(k, '9c4a24', inner='efe6cf', edge='4a1c0e', hakama='4e3a30', sash='6a2a1a', skin=s, seed=10); hands(k, s, fat=1.1); [school_crest(k, CHEST, (q*.155, .40, .1215), .024, 'efe6cf') for q in (-1, 1)]; return k.mesh()
def daiki():
    k = K2(32); s = 'b57d55'; jp_face(k, s, jaw=1.13, long=.2, eye=.86, tilt=.05, thick=1.45, nose=1.18, stubble=.55); style(k, 'spiky2', knot='bun', tie='6a2a1a', hug=True); band(k, 'ece4d2'); kimono(k, '7a3b22', inner='1d1815', edge='431d10', hakama='2f2a28', sash='c9b88e', skin=s, sleeve=0, seed=9); tasuki(k, 'c9b88e')
    for q in (-1, 1): a = ARM[q][0]; k.box(a, (0, -.20, 0), (.160, .22, .176), s, kind=SKIN, bev=.04); k.box(a, (0, -.088, 0), (.164, .022, .180), '431d10', bev=.006)
    bare_forearm(k, s, n=6, mus=1.22); hands(k, s, fat=1.2); return k.mesh()
def daiki_hurt():
    k = K2(33); s = 'b57d55'; jp_face(k, s, jaw=1.13, long=.2, eye=.86, thick=1.45, nose=1.18, stubble=.7); style(k, 'spiky2'); kimono(k, '8b8a84', inner='d9d2c0', edge='6a6962', hakama='6f6e68', sash='55544e', skin=s, sleeve=0, seed=9); w = 'e9e3d4'; r = np.random.default_rng(5)
    for i in range(7): k.box(HEAD, (0, .345 + .030*i, -.01), (.502 + .006*(i % 2), .032, .505), shade(w, r.uniform(.9, 1.04)), r=(0, 0, .03*(-1)**i))
    for i in range(4): k.box(HEAD, (0, .062 + .024*(i % 1), 0), (.452, .030, .432), shade(w, 1.), r=(0, 0, 0))
    for i in range(13): k.box(CHEST, (0, .13 + .036*i, 0), (.462, .034, .254), shade(w, r.uniform(.9, 1.04)), r=(0, 0, .07*(-1)**i), bev=.010)
    for q in (-1, 1): [k.box(ARM[q][j], (0, -.02 - .034*i, 0), (.158 - .01*j, .032, .172 - .01*j), shade(w, r.uniform(.9, 1.04)), r=(0, 0, .09*(-1)**i), bev=.010) for j in (0, 1) for i in range(7)]
    hands(k, s, fat=1.2); return k.mesh()
def bunta():
    k = K2(41); s = 'd3a07a'; jp_face(k, s, jaw=1.18, long=-.2, soft=.1, eye=.95, tilt=-.04, thick=1., nose=1.25, age=.4); style(k, 'under'); kimono(k, '7f9a86', inner='efe8d8', edge='4c6654', sash='4c6654', skin=s, sleeve=0, seed=12); short_robe(k, '7f9a86', s, .16, wrap='5d5548', under='6d6252'); redo(k, *[LEG[q][2] for q in (1, -1)]); feet(k, s, sock='cfc6b2'); bare_forearm(k, s, n=0, mus=1.15); o = dict(kind=STEEL, rough=.4)
    pot(k); moustache(k); [k.box(HEAD, (q*.150, .150, .2115), (2*PX, PX, .003), 'c98a74', kind=SKIN) for q in (-1, 1)]
    k.box(CHEST, (0, .12, .134), (.34, .40, .016), 'ece4d0', bev=.006); k.box(HIP, (0, -.10, .146), (.36, .30, .016), 'ece4d0', bev=.006); k.box(CHEST, (0, .325, .140), (.36, .03, .016), '4c6654', bev=.006); [k.box(CHEST, (x, y, .144), (w, h, .002), 'a8824f', bev=.001) for x, y, w, h in ((-.08, .10, .06, .04), (.06, .02, .04, .05), (.10, .16, .03, .03))]; k.box(CHEST, (0, .615, .06), (.25, .045, .16), 'e8e0cc', bev=.02); hands(k, s, fat=1.15); return k.mesh()
def mother():
    k = K2(51); s = 'ddb08a'; jp_face(k, s, soft=1., jaw=.98, eye=1.0, tilt=.04, thick=.62, nose=.95, lip='b4685a', lash=1.); style(k, 'mother', low='e8e0cc'); kimono(k, 'a8707a', inner='f0e6d2', edge='6a3a48', sash='5a2f42', skin=s, sleeve=.8, seed=14); long_robe(k, 'a8707a', s, '6a3a48'); redo(k, *[LEG[q][2] for q in (1, -1)]); feet(k, s, sock='efe8d8'); r = np.random.default_rng(3)
    for bone, z, n, y0, y1 in ((CHEST, .1205, 22, .10, .56), (LEG[1][0], .1295, 9, -.38, 0.), (LEG[-1][0], .1295, 9, -.38, 0.), (LEG[1][1], .1265, 7, -.28, 0.), (LEG[-1][1], .1265, 7, -.28, 0.)):
        for i in range(n): x, y = r.uniform(-.09, .09)*(2.1 if bone == CHEST else 1), r.uniform(y0, y1); [k.box(bone, (x + .010*cos(a), y + .010*sin(a), z), (.009, .006, .002), 'ecd2b4', r=(0, 0, a), bev=.0005) for a in np.arange(5)*2*pi/5] if bone != CHEST or abs(x) > .11 or y < .3 else 0
    k.box(HEAD, (-.12, .47 + 2.2*PX, .10), (4*PX, 1.6*PX, 1.2*PX), 'a8352c'); k.box(HEAD, (-.12, .47 + 3.1*PX, .10), (4.4*PX, .5*PX, 1.4*PX), 'd9a441'); k.box(HIP, (0, -.13, .158), (.34, .36, .014), '3f5068', bev=.006); [k.box(HIP, (0, -.02 - .05*i, .166), (.33, .006, .002), '7f90a6', bev=.001) for i in range(6)]; k.box(HIP, (0, .055, .158), (.40, .028, .016), '2e3b4e', bev=.004); hands(k, s, fat=.88); return k.mesh()
def father():
    k = K2(61); s = 'b98359'; jp_face(k, s, jaw=1.06, long=.3, eye=.84, tilt=.03, thick=1.3, nose=1.08, age=.4, stubble=.9); style(k, 'short', hug=True); kimono(k, '33475a', inner='cfc6b2', edge='1f2d3a', sash='241f1b', skin=s, sleeve=0, seed=15); stitches(k, 'b9c4cf', 9); short_robe(k, '33475a', s, .10, wrap='4a4440', under='2b3038'); redo(k, *[LEG[q][2] for q in (1, -1)]); feet(k, s, sock='3a3632'); bare_forearm(k, s, n=0, mus=1.2)
    for q in (-1, 1): k.box(ARM[q][1], (0, -.185, 0), (.124, .060, .134), '4a2e1c', bev=.010)
    k.box(CHEST, (0, .18, .136), (.34, .46, .018), '5e3c24', bev=.008); k.box(HIP, (0, -.14, .148), (.37, .36, .018), '5e3c24', bev=.008); [k.box(CHEST, (q*.13, .50, .130), (.040, .24, .012), '43291a', r=(0, 0, -q*.25), bev=.004) for q in (-1, 1)]; r = np.random.default_rng(6); [k.box(HIP, (r.uniform(-.15, .15), r.uniform(-.28, .02), .158), (r.uniform(.01, .03), .010, .002), '2a180e', r=(0, 0, r.uniform(-1, 1)), bev=.001) for _ in range(14)]
    band(k, '35506c', knot=0); [k.box(HEAD, (0, .47 - 3*PX + (i - .5)*.8*PX, .21 + 1.18*PX), (17.7*PX, .16*PX, .003), 'c9d2da') for i in range(2)]; grime(k, ((-.14, .13, .2035), (.05, .025, .003), .3), ((.12, .10, .2035), (.04, .02, .003), -.2)); hands(k, s, fat=1.2); return k.mesh()
def girl():
    k = K2(71); s = 'd8a981'; jp_face(k, s, soft=1., jaw=1.02, eye=1.22, tilt=.0, thick=.6, nose=.9, lip='b9776a', lash=.6); r = np.random.default_rng(6); 
    style(k, 'bob')
    kimono(k, 'a08348', inner='8f4636', edge='6f4f1c', sash='8c3a4c', skin=s, sleeve=.5, seed=17); short_robe(k, 'a08348', s, .22); redo(k, *[LEG[q][2] for q in (1, -1)]); feet(k, s); k.box(CHEST, (.13, .22, .1205), (.10, .10, .006), '7a5f3a', r=(0, 0, .1), bev=.002); k.box(HIP, (-.12, -.10, .1365), (.12, .10, .006), '4f5a6a', r=(0, 0, -.1), bev=.002); [k.box(CHEST, (q*.07, .09, -.145), (.12, .09, .030), '8c3a4c', r=(0, 0, q*.35), bev=.02) for q in (-1, 1)]; grime(k, ((-.14, .13, .2035), (.05, .020, .003), .3)); hands(k, s, fat=.9); return k.mesh()
def kuro():
    k = K2(81); s = 'd3a583'; jp_face(k, s, soft=.75, jaw=.94, eye=1.05, tilt=.02, thick=.85, nose=.9, gaunt=.4, eyes='20181a'); style(k, 'kuro', tail=4, tie='6f6d72', long=1); kimono(k, '34343c', inner='5b5960', edge='202026', sash='141418', skin=s, sleeve=0, seed=18); short_robe(k, '34343c', s, .14, wrap='4b4a4f', under=None); redo(k, *[LEG[q][2] for q in (1, -1)]); feet(k, s); k.box(CHEST, (-.13, .20, .1205), (.10, .09, .006), '4a4a54', r=(0, 0, .1), bev=.002); scarf(k, '8a888c', y0=.675, hem=5); hands(k, s, fat=.9); return k.mesh()
def kuro_arm(helmet=True):
    k = K2(91)
    if helmet:
        armour(k, '1c1e23', '4a1518', 'a58a4a', cloth='101114'); W = 16*PX; k.box(HEAD, (0, .24, 0), (W, .40, .42), '0b0b0d')
        k.box(HEAD, (0, .125, .010), (W + .012, .15, .434), '3a1518', kind=GLOSS, rough=.42); k.box(HEAD, (0, .197, .2225), (W + .012, .012, .014), 'a58a4a', kind=METAL, rough=.4)                 # iron half mask
        for q in (-1, 1):
            k.box(HEAD, (q*.105, .238, .213), (3.6*PX, .018, .006), 'ffd9a8', kind=GLOW, extra=2.6); k.box(HEAD, (q*.100, .272, .216), (4.6*PX, .024, .020), '26282d', r=(0, 0, q*.22), kind=GLOSS, rough=.4); k.box(HEAD, (q*5.2*PX, .150, .2285), (1.*PX, .070, .006), '571f22', r=(0, 0, q*.35), kind=GLOSS, rough=.42)
            k.box(HEAD, (q*2.6*PX, .112, .2320), (.9*PX, .052, .010), 'd8cfb8')
        k.box(HEAD, (0, .100, .2280), (7*PX, .034, .006), '0b0b0d'); [k.box(HEAD, ((n - 2.5)*1.12*PX, .100 + .006*(-1)**n, .2315), (.62*PX, .020, .005), 'd8cfb8') for n in range(6)]; k.box(HEAD, (0, .165, .2310), (1.1*PX, .042, .012), '571f22', kind=GLOSS, rough=.42)
    else:
        a = K2(92); armour(a, '1c1e23', '4a1518', 'a58a4a', cloth='101114'); a.b.pop(HEAD); k.b.update(a.b); s = 'b48b6e'; jp_face(k, s, jaw=1.02, long=.6, eye=.78, tilt=.02, brow='3a3532', thick=1.2, nose=1.1, age=1., gaunt=1., stubble=.6); style(k, 'wild', long=2, pal=STREAK)
        for P, w in ((((.05, .56), (-.02, .46), (.05, .36), (-.04, .22), (.03, .08)), .010), (((-.02, .46), (-.12, .40)), .007), (((.05, .36), (.15, .29)), .007)): seams(k, P, 'e0a24a', .152, w)
    k.box(HIP, (0, .02, 0), (.42, .20, .26), '101114'); k.box(CHEST, (0, .0, 0), (.42, .14, .26), '101114')
    for q in (-1, 1):                                                                              # thigh guards that hang from the waist
        for i in range(4): k.box(LEG[q][0], (0, -.10 - .060*i, .112), (.21, .056, .016), '191b1f', kind=GLOSS, rough=.34, bev=.005); [k.box(LEG[q][0], (-.085 + .034*j, -.095 - .060*i, .121), (.018, .034, .005), '3c1416', bev=.001) for j in range(6)]
        [k.box(LEG[q][1], (-.050 + .025*i, -.18, .084), (.016, .30, .012), '4a4d52', kind=METAL, rough=.35, bev=.003) for i in range(5)]
    scarf(k, '8a888c'); two_swords(k, '0d0d0f', '6a6458'); hands(k, '15161a', kind=CLOTH, fat=1.25); return k.mesh()
def soldier(who='soldier'):
    big, sm = who == 'kuma', who == 'nezu'; k = K2(100 + len(who)); s = dict(kuma='b98359', nezu='d3a37c', soldier='c08d64')[who]
    jp_face(k, s, **(dict(jaw=1.20, eye=.66, tilt=-.05, thick=1.5, nose=1.35, stubble=.8, long=.1) if big else dict(jaw=.84, long=.5, eye=1.20, tilt=-.08, thick=.8, nose=1.1, gaunt=.6, soft=.1) if sm else dict(jaw=1.03, eye=.78, tilt=.10, thick=1.2, stubble=.4))); hair_shaven(k); kimono(k, '3a3d44', inner='8a8578', edge='1c1e22', sash='6a1d19', skin=s, sleeve=0, seed=20); short_robe(k, '3a3d44', s, .06, wrap='23252a', under='2c2f35'); redo(k, *[LEG[q][2] for q in (1, -1)]); feet(k, s, sock='23252a')
    jingasa(k)
    for q in (-1, 1): k.box(HEAD, (q*.2315, .215, .090), (.008, .34, .012), '8a241e')
    for z in (1, -1):
        for i in range(6): k.box(CHEST, (0, .505 - .068*i, z*.142), (.40 + .012*(i > 2), .066, .030), '1b1d21', kind=GLOSS, rough=.30, bev=.008); [k.box(CHEST, (x, .505 - .068*i, z*.158), (.007, .007, .004), '5a5d63', kind=METAL, rough=.4, bev=.002) for x in (-.18, .18)]
        for j in range(3): [k.box(HIP, (-.145 + .145*j, .0 - .062*i, z*.150), (.132, .058, .014), '1b1d21', kind=GLOSS, rough=.32, bev=.005) for i in range(3)]; [k.box(HIP, (-.145 + .145*j + a, .035 - .062*i, z*.153), (.010, .030, .010), '6a1d19', bev=.002) for i in range(3) for a in (-.04, .04)]
    [k.box(CHEST, (q*.14, .590, 0), (.075, .024, .30), '1b1d21', kind=GLOSS, rough=.32, bev=.008) for q in (-1, 1)]; [k.box(CHEST, (q*.222, .33, 0), (.026, .38, .24), '1b1d21', kind=GLOSS, rough=.32, bev=.008) for q in (-1, 1)]; crest(k, CHEST, (0, .335, .160), .098, 'd8d2c4', 'hand')
    for q in (1, -1): b = ARM[q][1]; [k.box(b, (q*.066, -.115, -.045 + .0225*i), (.012, .16, .014), '5a5d63', kind=METAL, rough=.4, bev=.003) for i in range(5)]
    hands(k, s, fat=1.18 if big else .92 if sm else 1.); return k.mesh()
def student():
    k = K2(120); s = 'cd9c76'; jp_face(k, s, soft=.35, eye=.95, tilt=.03); style(k, 'neat', knot='bun', tie='46566c'); kimono(k, 'ddd5c2', inner='c9c0aa', edge='46566c', hakama='46566c', sash='34425a', skin=s, sleeve=.3, seed=21); [school_crest(k, CHEST, (q*.155, .40, .1215), .022, '46566c') for q in (-1, 1)]; hands(k, s); return k.mesh()

one = dict(blink=0); 
for n, f in dict(t1=t1, t2=t2, t3=young, t4=samurai, t5=t5, t6=t6, t7=t7, genzo=genzo, genzo_young=genzo_young, daiki_boy=daiki_boy, daiki=daiki, daiki_hurt=daiki_hurt, bunta=bunta, mother=mother, father=father, girl=girl, kuro=kuro, kurogane=kuro_arm, unmasked=lambda: kuro_arm(False), kuma=lambda: soldier('kuma'), nezu=lambda: soldier('nezu'), soldier=soldier, student=student).items(): P[n] = (f,) + tuple(P[n][1:])
P['t3'] = P['h3']; P['t4'] = P['h4']
def pz(n, **q): P[n] = (P[n][0], P[n][1], {**P[n][2], **q}, P[n][3])
def lift(n, y=.13):                                               # umbrella held clear of the taller block hair
    f, sc, kw, pr = P[n]; kw = {**kw, 'a': {**kw['a'], -1: hold(-1, (-.42, 1.62, .20), (.1, .35, 1), (1, 0, 0), (-.8, -1, .1))}}; P[n] = (f, sc, kw, [(um, T(-.412, 1.63, .295, .03, .3, -.10) @ X(F_*1.12) @ T(0, .70, 0))] + pr[1:])
pz('t1', blink=0, brow=(.5, -.1)); pz('t2', blink=0, brow=(0, .25), a=grab(-1, (-.38, .95, .14))); P['t2'] = P['t2'][:3] + ([(bokken, T(-.375, .92, .235, .60, 0, .30))],); pz('t5', blink=.05, brow=(0, .3)); pz('t6', blink=0, brow=(0, .35)); pz('t7', blink=.05, brow=(.05, .15)); lift('t7'); lift('genzo')
pz('genzo', blink=.05, brow=(.2, .1)); pz('genzo_young', blink=.10, brow=(0, .5)); pz('daiki', blink=0, brow=(0, .25)); pz('daiki_boy', blink=0, brow=(0, .55)); pz('daiki_hurt', blink=0); pz('kuma', blink=.25); pz('soldier', blink=0, brow=(0, .5)); pz('student', blink=0, brow=(.1, .2)); pz('unmasked', blink=.15); pz('mother', blink=0); pz('father', blink=0, brow=(.1, .2))
INFO = dict(t1=('Village boy', 'age 10'), t2=('New student', 'uniform too big'), t3=('Training', 'age 17'), t4=('Full samurai', 'two swords'), t5=('Winter road', 'straw cape'), t6=('Last battle', 'headband, guards'), t7=('Grown master', 'gold-line coat'),
 genzo=('Genzo', 'the old master'), genzo_young=('Young Genzo', 'proud, long ago'), daiki_boy=('Daiki', 'the school bully'), daiki=('Daiki', 'best friend'), daiki_hurt=('Daiki', '"a dumpling"'), bunta=('Bunta', 'the cook'), student=('Student', 'school uniform'),
 mother=('Mother', "Tetsu's mother"), father=('Father', 'the blacksmith'), girl=('The girl', 'tells the story'), kuro=('Kuro', 'boy at the gate'), kurogane=('Kurogane', 'the villain'), unmasked=('Kurogane', 'without his helmet'), kuma=('Kuma', 'big and slow'), nezu=('Nezu', 'small and nervous'), soldier=('Soldier', 'army uniform'))
SHEETS = dict(tetsu=('TETSU  -  his seven outfits', '46566c', ('t1', 't2', 't3', 't4', 't5', 't6', 't7')), school=('THE SCHOOL', '5f6b52', ('genzo', 'genzo_young', 'daiki_boy', 'daiki', 'daiki_hurt', 'bunta', 'student')), family=('FAMILY AND THE GIRL', '7a5a60', ('father', 'mother', 'girl')), enemy=('THE ENEMY', '5a3a3a', ('kuro', 'kurogane', 'unmasked', 'kuma', 'nezu', 'soldier')))
if __name__ == '__main__':
    import sys; C = '7c8794'; pick = sys.argv[1:] or list(SHEETS); N = [n for k in pick for n in SHEETS[k][2]]; TOP = dict(kurogane=3.35, unmasked=3.35, t7=2.95, genzo=2.95)
    A_ = {n: bust(n, 440, 440, C, .25, .84) for n in N}; B_ = {n: body(n, 440, 1000, C, .25, TOP.get(n, 2.75)) for n in N}; ft = lambda z, b=0: ImageFont.truetype(str(__import__('pathlib').Path(__file__).resolve().parents[3]) + '/fonts/' + FONT, z)
    import glob, os; FONT = os.path.basename(sorted(glob.glob(str(__import__('pathlib').Path(__file__).resolve().parents[3]) + '/fonts/*.[to]tf'))[0])
    for key in pick:
        title, col, names = SHEETS[key]; n = len(names); cw = 440; pad = 14; W = n*cw + (n + 1)*pad; H = 110 + 440 + 1000 + 130 + 2*pad; o = Image.new('RGB', (W, H), '#1c1f24'); d = ImageDraw.Draw(o); d.rectangle((0, 0, W, 96), fill='#' + col); d.text((28, 22), title, font=ft(48), fill='white')
        for i, m in enumerate(names): x = pad + i*(cw + pad); o.paste(A_[m], (x, 110)); o.paste(B_[m], (x, 550)); a, b = INFO[m]; d.text((x + cw/2, 1572), a, font=ft(44), fill='white', anchor='ma'); d.text((x + cw/2, 1626), b, font=ft(30), fill='#b9c0c9', anchor='ma')
        o.save(f'sheet/{key}.png')
