"""Tetsu, block style: square head, hair built from texel-sized blocks, painted cloth."""
import cast as C_; from cast import *; import sheet as S_; from sheet import *
from frameforge.core.modeling import PIXEL
PX = .0275                                                         # one skin texel: sixteen across the head
class K2(Kit):
    """Sharp edges and painted texels instead of soft bevels."""
    def box(self, bone, p, d, c, r=(0, 0, 0), bev=.008, m=None, **k):
        kd = k.get('kind', CLOTH)
        if tuple(np.round(d, 3)) in ((.10, .011, .007), (.10, .010, .006)): return            # stuck-on creases: the painted texels do this job
        if kd in (CLOTH, SKIN, GEN) and min(d) > .003: k.update(kind=PIXEL, extra={CLOTH: .34, SKIN: .15, GEN: .40}[kd], aux=1/PX, rough=.85 if kd != GEN else .55)
        super().box(bone, p, d, c, r, min(bev, .0045), m, **k)
C_.Kit = K2
SK = 'c9997a'
def head(k, s=SK, eyes='3a2415', brow='17100d', boy=0, age=0, stub=0, scar=True):
    B = lambda p, d, c, kind=SKIN, **q: k.box(HEAD, p, d, c, kind=kind, **q); W = 16*PX
    B((0, .2605, 0), (W, .419, .42), s); k.box(CHEST, (0, NECK + .005, -.005), (.205, .20, .19), shade(s, .86), kind=SKIN); k.box(HEAD, (0, .03, -.005), (.200, .08, .185), shade(s, .86), kind=SKIN)
    for q in (-1, 1):
        B((q*(W/2 + .010), .215, -.010), (.022, .105, .075), shade(s, .96)); B((q*(W/2 + .0215), .215, .0), (.003, .055, .035), shade(s, .70))
        x = q*.105; h = 2*PX + (.012 if boy else 0)
        B((x, .226, .2105), (4*PX + .010, h + .016, .004), shade(s, .90)); B((x, .226, .2125), (4*PX, h, .004), 'efeae2', kind=GLOSS, rough=.3)
        e = EYE[q]; k.box(e, (0, -.006, .000), (2.5*PX, h, .005), eyes, kind=GLOSS, rough=.15, bev=.001); k.box(e, (0, -.006 + h/4, .0014), (2.5*PX, h/2, .004), '0d0706', kind=GLOSS, rough=.12, bev=.001); k.box(e, (0, -.006 - h/2 + .0065, .0014), (2.5*PX, .013, .004), shade(eyes, 1.9), kind=GLOSS, rough=.15, bev=.001); k.on(e).box(V(-PX*.62, -.006 + h/2 - .0095, .0040), V(.0137, .0137, .002), 'ffffff', bevel=0, kind=GLOW, extra=.5)
        k.box(SHUT[q], (0, -.5, .0045), (4*PX + .004, 1., .008), shade(s, .92), kind=SKIN); k.box(LID[q], (0, .001, .0075), (4*PX + .004, .0055, .010), '140c0a', kind=GEN); k.box(LOLID[q], (0, -.018, .002), (4*PX, .010, .005), shade(s, .97), kind=SKIN)
        k.box(BROW[q], (-q*PX, -.005, .001), (2.05*PX, .024, .012), brow, kind=GEN); k.box(BROW[q], (q*PX, .004, .001), (2.05*PX, .024, .012), brow, kind=GEN)                                                          # stepped, straight, thick
        if age: B((q*3.4*PX, .115, .2115), (.006, .055, .004), shade(s, .80))
    B((0, .180, .2115), (1.*PX, 2.4*PX, .006), shade(s, 1.05)); B((0, .152, .2160), (1.5*PX, .8*PX, .015), shade(s, 1.07)); B((0, .1385, .2130), (1.5*PX, .005, .008), shade(s, .66))
    k.box(MOUTH, (0, 0, .003), (3.6*PX, .0095, .007), '7d4335', kind=GEN); k.box(JAW, (0, -.0125, .002), (2.4*PX, .011, .006), shade(s, .82), kind=SKIN); k.box(LIPS[1], (0, .003, .002), (.012, .0095, .007), '7d4335', kind=GEN)
    if scar: [B(((4.6 + .55*i)*PX, .125 + .0137*i, .2113), (.0137, .0137, .003), 'e0b096') for i in range(3)]
    if stub:
        r = np.random.default_rng(2); [B((x*PX, y*PX, .2113), (PX*.96, PX*.96, .003), shade(s, r.uniform(.70, .84))) for x in np.arange(-6.5, 7) for y in np.arange(.5, 4) if (abs(x) > 2.4 or y < 2.4) and r.random() < stub]

class Hair:
    """Blocks on the skin grid. Cell (0, 0, 0) is the front top corner row above the forehead."""
    def __init__(s, k, c='1c1411', hi='46352c', seed=1): s.k, s.c, s.hi, s.r, s.v = k, c, hi, np.random.default_rng(seed), {}
    def put(s, i, j, l, t=1.): s.v[i, j, l] = t                  # i across (-9..8), j up from y=.47, l back from the face plane
    def front(s, rows, lay=0, tone=1.):
        for n, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != '.': s.put(i - 9, 1 - n, -1 - lay, tone*(1.10 if ch == '+' else .82 if ch == '-' else 1.))
    def side(s, q, rows, lay=0):                                   # rows read from the face backwards
        for n, row in enumerate(rows):
            for l, ch in enumerate(row):
                if ch != '.': s.put((8 + lay) if q > 0 else (-9 - lay), 1 - n, l, 1.10 if ch == '+' else .82 if ch == '-' else 1.)
    def back(s, rows, lay=0):
        for n, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != '.': s.put(i - 9, 1 - n, 15 + lay, 1.10 if ch == '+' else .82 if ch == '-' else 1.)
    def top(s, f):
        for i in range(-9, 9):
            for l in range(-1, 16): [s.put(i, j, l, 1.) for j in range(0, 1 + f(i, l))]
    def bake(s):
        lock_ = {i: s.r.uniform(.80, 1.18) for i in range(-14, 14)}; a, b = np.array(list(bytes.fromhex(s.c))), np.array(list(bytes.fromhex(s.hi))); B = s.k.on(HEAD)
        for (i, j, l), t in s.v.items():
            if all((i + x, j + y, l + z) in s.v for x, y, z in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))): continue
            band = max(0, 1 - abs(j + 1.2)/1.3)*.42 if l < 14 else .1; col = (a + (b - a)*band)*t*lock_[i if l < 1 or l > 14 else (l % 14) - 7]*s.r.uniform(.90, 1.10); B.box(V((i + .5)*PX, .47 + (j - .5)*PX + PX/2, .21 - (l + .5)*PX), V(PX, PX, PX), '%02x%02x%02x' % tuple(np.clip(col, 0, 255).astype(int)), bevel=.0022, kind=GEN, rough=.50)
    def tuft(s, p, d, n, w=2):                                     # a chunk of blocks that steps away from the head
        x, y, z = p
        for m in range(n): [s.put(int(round(x + d[0]*m)) + a, int(round(y + d[1]*m)), int(round(z + d[2]*m)) + b, 1.05 - .03*m) for a in range(w if m < n - 1 else 1) for b in range(w if m < n - 2 else 1)]
SIDE = ['################']*6 + ['###############.', '##############..', '######.#######..', '#####...######..', '#.##.....#####..', '#.#......###.#..', '..........#.....']
BACK = ['##################']*8 + ['.################.', '.################.', '..##############..', '..#####.###.###...', '...###...#...#....']
FULL = ['##################']
F3 = ['....########......', '...#########.###..', '...####.###..###..', '...###..##....#...']
FRINGE = dict(
 # three heavy locks swept from a parting on his left, tips stopping just above the brows, one falling between them
 sweep=(FULL*5 + ['###########.######', '######..###.######', '###.....##.....###', '##.......#......##', '##..............##', '#................#'],
        ['..##############..'] + ['.################.']*2 + ['.######.###.#####.', '.#####..###..####.', '.####...###...###.', '..##.....##....#..', '.........#........'], F3),
 # training: same cut grown out, points broken up by sweat and work
 messy=(FULL*5 + ['######.########.##', '#####..######...##', '###.#...##.##..###', '##.......#..#...##', '##..............##', '#................#'],
        ['..##############..'] + ['.################.']*2 + ['.#####.#######.##.', '.#####..######.##.', '..####..###.##..#.', '...##....##.#...#.', '...#.....#........'], ['...####..#####....', '..#####.#######...', '..####..####.##...', '...##....##.......']),
 boy=(FULL*5 + ['##################', '####.####.###.####', '##.#..##...##..###', '##..............##', '#................#'],
      ['...############...'] + ['.################.']*2 + ['.####.#####.#####.', '.####.####...###..', '..##...##....##...'], ['....###...###.....', '...#####.#####....', '...###...###......']))
PAL = [np.array(list(bytes.fromhex(x)), float) for x in ('1d1c22', '2b272c', '43383a')]
def bake(h):
    """Flat texels, coloured lock by lock; no bevels, no gaps."""
    B = h.k.on(HEAD); lk = [0]*3 + [1]*4 + [2]*4 + [3]*3 + [4]*4; tone = (.96, 1.10, .98, 1.12, .94, 1.04)
    for (i, j, l), t in h.v.items():
        if all((i + x, j + y, l + z) in h.v for x, y, z in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))): continue
        u = i + 9 if l < 1 or l > 13 else l + 2; L = lk[min(max(u, 0), 17)] if l < 1 else (u//3) % 6; r = np.random.default_rng(abs(hash((u, j//3, L))) % 99991).random(); c = PAL[2] if -3 <= j <= -2 and u % 5 == 1 and l < 14 else PAL[1] if r < .40 else PAL[0]; c = c*tone[L]*t*(1 + .05*((i*7 + j*13 + l*5) % 3 - 1))
        x0, x1 = i*PX, (i + 1)*PX
        if i == 8 and l >= 0: x1 -= PX*.45
        if i == -9 and l >= 0: x0 += PX*.45
        if i == 9 and l >= 0: x0 -= PX*.45; x1 -= PX*.75
        if i == -10 and l >= 0: x1 += PX*.45; x0 += PX*.75
        B.box(V((x0 + x1)/2, .47 + j*PX, .21 - (l + .5)*PX), V(x1 - x0, PX, PX), '%02x%02x%02x' % tuple(np.clip(c, 0, 255).astype(int)), bevel=0, kind=GEN, rough=.52)
Hair.bake = bake
def hair_t(k, style='sweep', tail=6, tie='b3241e', seed=1, lift=1, long=0, **_):
    h = Hair(k, seed=seed); r = h.r; a, b, c = FRINGE[style]; h.front(a); h.front(b, 1); h.front(c, 2); [h.side(q, SIDE + (['.........####...', '..........#.#...'] if long else [])) for q in (-1, 1)]; [h.side(q, ['...####.........', '..#######.###...', '..#######.####..', '..###.###.####..', '...##..##..###..', '...#...##...#...', '........#.......'], 1) for q in (-1, 1)]; h.back(BACK + (['...####.####.##...', '....##...##.......'] if long else [])); h.back(['']*2 + ['..##############..']*4 + ['...############...', '....####.#####....'], 1)
    st = r.integers(-1, 2, 40)
    def top(i, l):                                                                                        # crown rises off centre in broad steps
        n = 0; n += -8 + (st[l + 2] > 0) <= i <= 7 and 0 <= l <= 14; n += -7 + st[l//2 + 4] <= i <= 4 + st[l//3 + 9] and 0 <= l <= 12; n += lift and -5 + st[l//3 + 14] <= i <= 1 + st[l//2 + 20] and 2 <= l <= 10; return int(n)
    h.top(top)
    if tail:
        for z, y0, y1, w in ((15, 0, 4, 3), (16, 1, 5, 2)): [h.put(x, y, z, .9) for x in range(-w, w) for y in range(y0, y1)]
        k.box(HEAD, (0, .47 + 2.6*PX, .21 - 17.6*PX), (4.6*PX, 3.8*PX, 1.2*PX), tie, bev=.002); k.box(HEAD, (0, .47 + 2.6*PX, .21 - 17.6*PX), (4.9*PX, .6*PX, 1.35*PX), shade(tie, .75), bev=.001); [k.box(HEAD, (q*2.8*PX, .47 + .2*PX, .21 - 18.*PX), (.8*PX, 4*PX, .5*PX), shade(tie, .92), r=(0, 0, q*.25), bev=.001) for q in (-1, 1)]
        for z, y0, y1, w in ((18, 1, 7, 2), (19, 1, 8, 3), (20, 0, 8, 3), (21, -2, 7, 4), (22, -tail, 6, 4), (23, -tail - 2, 3, 3), (24, -tail - 1, -1, 2)):
            for x in range(-w, w): cut = 0 if y0 > -3 else int(r.integers(0, 4)); [h.put(x, y, z, 1.06 if (x + z) % 3 == 0 else .95) for y in range(y0 + cut, y1 - (abs(x + .5) > w - 1))]
    h.bake()
def cord(k, bone, P, c, w=.018, d=.010):
    """Flat cord through points; segments overlap so it never breaks."""
    P = [V(*p) for p in P]
    for a, b in zip(P, P[1:]):
        y = unit(b - a); n = unit(V((a + b)[0]*.35, 0, (a + b)[2]) + 1e-6) if abs(y[1]) > .3 or abs(y[0]) > .5 else V(0, 1, 0) if (a + b)[1] > 1.1 else unit(V((a + b)[0], 0, 0)); n = unit(n - y*(n @ y)); m = np.eye(4); m[:3, :3] = np.array([np.cross(y, n), y, n]).T; m[:3, 3] = (a + b)/2; k.box(bone, (0, 0, 0), (w, np.linalg.norm(b - a) + w*.7, d), c, m=m, bev=.002)
def tasuki(k, c=RED):
    for q in (-1, 1): cord(k, CHEST, [(q*.226, .33, .02), (q*.216, .34, .124), (q*.192, .46, .126), (q*.192, .600, .124), (q*.192, .624, .05), (q*.192, .624, -.07), (q*.165, .590, -.126), (0, .43, -.130 - .006*q), (-q*.165, .31, -.126), (-q*.226, .33, -.08), (-q*.228, .33, .02)], c)
def hakama(k, c, sock, stripe=None, n=8):
    """One flared shape per leg: shin overlaps the thigh, pleats or stripes run all the way round, straps and stiff back board."""
    redo(k, HIP, *[b for q in (1, -1) for b in LEG[q]]); st_ = stripe or shade(c, 1.28); dk = shade(c, .74); k.box(HIP, (0, -.035, 0), (.466, .25, .306), c); N_ = 2*n if stripe else 10; [k.box(HIP, (-.231 + .462*(i + .5)/N_, -.035, z*.1540), (.0055 if stripe else .010, .25, .003), st_ if stripe or i % 2 else dk, bev=.0005) for i in range(N_) for z in (1, -1)]
    for q in (1, -1):
        t, l, f = LEG[q]
        for bone, y, H, w, d, x in ((t, -.185, .43, .226, .264, q*.010), (l, -.115, .41, .238, .284, q*.016)):
            k.box(bone, (x, y, 0), (w, H, d), c); m = n if stripe else 5
            for i in range(m):
                u = -w/2 + w*(i + .5)/m; col = st_ if stripe or i % 2 else dk
                for z in (1, -1): k.box(bone, (x + u, y, z*(d/2 + .001)), (.0055 if stripe else .010, H, .003), col, bev=.0005)
            for i in range(m): u = -d/2 + d*(i + .5)/m; k.box(bone, (x + q*(w/2 + .001), y, u), (.003, H, .0055 if stripe else .010), st_ if stripe or i % 2 else dk, bev=.0005)
        k.box(l, (q*.016, -.313, 0), (.244, .014, .290), dk); k.box(f, (0, -.022, .045), (.095, .085, .21), sock); k.box(f, (0, -.072, .05), (.110, .022, .240), 'b08f55', kind=WOOD); [k.box(f, (z*.024, .022, .095), (.016, .008, .10), '2a2018', r=(0, z*.30, 0)) for z in (-1, 1)]
    k.box(CHEST, (0, .015, 0), (.466, .055, .258), shade(c, 1.08)); k.box(CHEST, (0, .015, .131), (.075, .070, .014), shade(c, 1.2)); [k.box(CHEST, (q*.024, -.055, .134), (.026, .105, .008), shade(c, 1.12), r=(0, 0, q*.12)) for q in (-1, 1)]
    k.box(CHEST, (0, .115, -.134), (.27, .16, .014), c); k.box(CHEST, (0, .200, -.134), (.22, .020, .014), shade(c, 1.15))
def vest(k, c, m):
    """Winged vest tucked under the hakama straps."""
    for q in (-1, 1):
        k.box(CHEST, (q*.150, .325, .141), (.110, .56, .014), c, r=(0, 0, q*.13)); k.box(CHEST, (q*.222, .30, .06), (.020, .50, .15), c)
        for i, (x, w, y) in enumerate(((.205, .13, .628), (.295, .09, .612), (.365, .07, .590))): k.box(CHEST, (q*x, y, 0), (w, .016, .300 - .02*i), shade(c, 1.06 - .05*i)); [k.box(CHEST, (q*x, y - .030, z*(.146 - .010*i)), (w, .060, .010), shade(c, 1.0 - .04*i)) for z in (1, -1)]
        k.box(CHEST, (q*.402, .568, 0), (.008, .052, .250), shade(c, .85)); school_crest(k, CHEST, (q*.166, .47, .1505), .027, m)
    k.box(CHEST, (0, .32, -.131), (.42, .57, .014), c); school_crest(k, CHEST, (0, .47, -.1405), .044, m)
def two_swords(k, saya='17110f', gold='b98f3e', wrap='1e222b'):
    for L, x, y, h, z0 in ((.86, .268, .085, .27, .02), (.54, .250, .030, .17, .03)):
        m = T(x, y, z0, .42, .16, 0); k.box(HIP, (0, 0, -L*.5), (.034, .048, L), saya, m=m, kind=GLOSS, rough=.25); k.box(HIP, (0, 0, -L - .008), (.038, .052, .018), gold, m=m, kind=METAL, rough=.4); k.box(HIP, (0, 0, -.14), (.042, .056, .030), '7a1f1a', m=m); k.box(HIP, (0, 0, .008), (.080, .080, .010), '3a3632', m=m, kind=METAL, rough=.4); k.box(HIP, (0, 0, .015 + h/2), (.032, .040, h), 'd9d2c0', m=m); n = int(h/.030); [k.box(HIP, (0, 0, .015 + h*(i + .5)/n), (.036, .044, .015), wrap, m=m) for i in range(n)]; k.box(HIP, (0, 0, .020 + h), (.038, .046, .014), gold, m=m, kind=METAL, rough=.35)
def hands2(k, s=SK, fat=1.): hands(k, s, fat=fat)
def young():                                                       # 17, training
    k = K2(13); head(k); hair_t(k, 'messy', 5, seed=3); kimono(k, '4a5a70', inner='7d8ba0', edge='2c394e', hakama='2f343e', sash='191c22', skin=SK, sleeve=0, seed=7); hakama(k, '343a46', '4a5a70'); stitches(k, 'b4bfcc', 8, y0=.17); bare_forearm(k, SK, n=6); tasuki(k); shard(k); hands2(k)
    for q in (1, -1): k.box(ARM[q][0], (0, -.225, 0), (.156, .045, .170), '33425a')
    k.box(LEG[-1][0], (.02, -.24, .1345), (.11, .10, .006), '565f6e'); k.box(LEG[1][1], (.02, -.05, .1445), (.10, .09, .006), '565f6e'); return k.mesh()
def samurai():
    k = K2(14); head(k); hair_t(k, 'sweep', 7, tie='e6dfcf', seed=1); kimono(k, '1d2433', inner='efe9dc', edge='39435a', hakama='565c66', sash='0f1116', skin=SK, sleeve=1., seed=8); hakama(k, '5a606b', 'ece6da', 'a4abb5', 9); vest(k, '323a4a', 'e6dfcf'); k.box(CHEST, (0, .050, 0), (.474, .080, .308), '666c78'); k.box(CHEST, (0, .050, .156), (.080, .092, .014), '7a818d'); [k.box(CHEST, (q*.026, -.045, .150), (.028, .13, .008), '737985', r=(0, 0, q*.10)) for q in (-1, 1)]; k.box(CHEST, (0, .150, -.146), (.27, .14, .014), '5a606b'); shard(k); two_swords(k); hands2(k); return k.mesh()
SC2 = (1.02, 1.05, 1.02); P['h3'] = (young, SC2, {**P['t3'][2], 'a': grab(-1, (-.38, .95, .14)), 'blink': 0, 'brow': (0, .20)}, [(bokken, T(-.375, .92, .235, .60, 0, .30))]); P['h4'] = (samurai, SC2, {**P['t4'][2], 'a': {1: hold(1, (.30, 1.02, .16), (-.25, -.55, .8), (-1, 0, 0), (.9, -.4, -.3))}, 'blink': 0, 'brow': (.05, .18), 'mouth': (0, .25, 0), 'head': (-.03, .12, 0)}, [])
if __name__ == '__main__':
    C = '7c8794'; o = Image.new('RGB', (1920, 1560)); o.paste(bust('h4', 760, 780, C, .45, .98)); o.paste(bust('h4', 600, 780, C, 0, .98), (760, 0)); o.paste(bust('h3', 560, 780, C, -.40, .95), (1360, 0))
    for i, (n, y) in enumerate((('h3', .25), ('h3', pi*.60), ('h4', .25), ('h4', pi*.86))): o.paste(body(n, 480, 780, C, y, 2.45), (480*i, 780))
    o.save('sheet/h1.png')
