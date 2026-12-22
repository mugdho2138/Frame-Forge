"""Expressions on the approved engine faces. Same head, skin, eyes and nose; only square skin pixels change.
Whole pixels (16 across the head) and half pixels, like the approved brows. Nothing smooth, nothing rotated."""
from folk1 import *
import cast3 as C3, hero as HR
TR = {}
@lru_cache(None)
def traits(n):
    f = P[n][0] if n != 'bunta' else TB; g = f.__globals__; got = {}; j0, h0 = C3.jp_face, HR.head
    def j(k, s, **q): got.update(dict(s=s, brow='17100d', thick=1., eye=1., soft=0.), **q); return j0(k, s, **q)
    def h(k, s=SK, **q): got.update(dict(s=s, brow='17100d', thick=1.05, eye=1., soft=.4*bool(q.get('boy'))), **{a: b for a, b in q.items() if a in ('brow',)}); return h0(k, s, **q)
    old = {a: g[a] for a in ('jp_face', 'head') if a in g}; [g.__setitem__(a, dict(jp_face=j, head=h)[a]) for a in old]; C3.jp_face, C3.head = (j, h); f(); [g.__setitem__(a, b) for a, b in old.items()]; C3.jp_face, C3.head = j0, h0; return got
# brow steps from the inner end to the outer end, in half pixels; eyes: extra white above / below, lid down from the top, lid up from below; mouth rows
E_ = dict(
 calm=dict(brow=(0, 0, 0, 0), mouth='line'),
 fear=dict(brow=(2, 1, 0, -1), up=.6, dn=1, small=1, mouth='shake'),
 terror=dict(brow=(2, 1, 0, -1), up=.6, dn=1.5, small=1, mouth='scream'),
 pain=dict(brow=(-2, -1, 0, 1), top=1, low=1, mouth='hurt'),
 anger=dict(brow=(-3, -2, -1, 1), top=1, mouth='grit'),
 cold=dict(brow=(-2, -1, 0, 0), top=1, mouth='flat'),
 brave=dict(brow=(-2, -1, 0, 1), mouth='flat'),
 plead=dict(brow=(2, 1, 0, -1), up=.5, mouth='part'),
 cry=dict(brow=(2, 1, 0, -1), low=1, mouth='wail'),
 weak=dict(brow=(1, 0, -1, -1), top=1, mouth='part'))
MO = dict(line=['nnnnnn'], flat=['nnnnnn'], part=['dddd'], shake=['.dddd.', '.dddd.'], grit=['.nnnnnn.', 'n......n'], hurt=['..nnnnn', 'nn.....'], scream=['.dddd.', '.dddd.'], wail=['.nnnn.', 'n....n'])
def feel(n, mood, look=(0, 0), blood=(), tears=0, sweat=0, dirt=0, cold=0, shut=0, bruise=0):
    # Pose and breathing change each frame. Reuse only identical face geometry.
    return _face_mesh(n, mood, tuple(look), tuple(map(tuple, blood)), tears, sweat, dirt, cold, shut, bruise)


@lru_cache(maxsize=128)
def _face_mesh(n, mood, look, blood, tears, sweat, dirt, cold, shut, bruise):
    """Square pixels that sit on the engine face. blood: list of (column, row, length) in half pixels, column from the middle."""
    tr, e = traits(n), {**dict(up=0, dn=0, top=0, low=0, small=0), **E_[mood]}; b = Build(); h = PX/2; s = tr['s']; K_ = dict(bevel=0); rows = 2*PX + (.012 if tr['soft'] > .3 else 0); z0 = .2135
    def px(i, j, c, w=1, t=1, z=z0, kind=PIXEL, **k): b.box(V((i + w/2)*h, .2255 + (j + t/2)*h, z), V(w*h, t*h, .0045), c, kind=kind, **{**(dict(extra=.16, aux=1/PX, rough=.8) if kind == PIXEL else {}), **K_, **k})
    for q in (-1, 1):
        cx = q*.105/h; L_ = lambda i, w=1: cx + (i if q > 0 else -i - w)                                                # i counts half pixels from the eye's middle toward the outside
        for m, st_ in enumerate(e['brow']): px(L_(-4 + 2*m, 2), 3.6 + st_ + (1 if e['brow'][0] < 1 and tr['thick'] < 1.3 else 0), tr['brow'], 2, .9 + .75*tr['thick']*(m < 3), z=.2175, extra=.40)
        if e['up'] or e['dn'] or e['small']:                                                                             # wide open: more white, small iris
            t0, t1 = -2 - e['dn']*.8, 2 + .4 + e['up']*.7; px(L_(-4, 8), t0, 'f1ece3', 8, t1 - t0, kind=GLOSS, rough=.35); w = 3 if e['small'] else 4; ix = cx + look[0]*2 - w/2; iy = -1.5 + look[1]
            px(ix, iy, shade(tr.get('eyes', '3a2415'), 1.25), w, 3, z=.2155, kind=GLOSS, rough=.2); px(ix + (w - 1.6)/2, iy + .7, '0b0605', 1.6, 1.6, z=.2170, kind=GLOSS, rough=.15); px(ix + w - 1.05, iy + 2, 'ffffff', .9, .9, z=.2185, kind=GLOW, extra=.55); px(L_(-4, 8), t1, '1a0f0b', 8, .45, z=.2150)
        if e['top'] or shut: px(L_(-4, 8), 2.4 - (4.2 if shut == q or shut == 2 else 1.2*e['top']), shade(s, .90), 8, (4.4 if shut == q or shut == 2 else 1.3*e['top']), z=.2195); px(L_(-4, 8), 2.4 - (4.2 if shut == q or shut == 2 else 1.2*e['top']) - .4, '1a0f0b', 8, .45, z=.2200)
        if e['low'] and shut not in (q, 2): px(L_(-4, 8), -2.5, shade(s, .92), 8, 1.1, z=.2195)
        if tears: [px(L_(-3 + 4*a, 1), -3 - k*1.05, ('cfe6f5', 'a9cfe8')[k % 2], 1, 1, z=.2145, kind=GLOSS, rough=.12) for a in (0, 1) for k in range(tears - a*2)]; px(L_(-4, 8), -2.4, 'd9ecf7', 8, .5, z=.2165, kind=GLOSS, rough=.1)
        if cold: [px(L_(-1 + 2*a, 2), -5 - (a % 2)*1, 'c8685c', 2, 1, extra=.3) for a in range(3)]
    if n == 'bunta': rows_shift = -1.2
    else: rows_shift = 0
    if cold: px(-1.5, -4.4, 'c46a5c', 3, 1.4, z=.2235)
    if e['brow'][0] < -1: [px(q - .5 - .35, 4, shade(s, .72), .7, 3) for q in (-.9, 1.3)]
    if max(e['brow']) > 2: [px(-5, 8.5 + 1.8*i, shade(s, .82), 10, .6) for i in range(1)]
    rows_ = MO[e['mouth']]; col = dict(n=shade(s, .50), d='43201c', w='f0ebdf', r='7d3a36')
    for j, r_ in enumerate(rows_):
        for i, c in enumerate(r_):
            if c != '.': px(i - len(r_)/2, -9.3 + rows_shift - j + len(rows_)*.35, col[c], 1, 1, z=.2150, kind=PIXEL, extra=.05)
    for i, j, ln, *w_ in blood:
      if w_: [px(i + k*w_[0], j - (1 if (k*5 + 2) % 7 in (3, 4, 5) else 0) - (k > ln*.6), ('74100e', '580a0a', '861412')[k % 3], 1, 1, z=.2205 if abs(i + k*w_[0]) < 4 else .2195, kind=GLOSS, rough=.18) for k in range(ln)]
      else: [px(i + (1 if (k*7 + int(i)) % 5 == 4 else 0), j - k, ('74100e', '580a0a', '861412')[k % 3], 1 + (k == 0), 1, z=.2205, kind=GLOSS, rough=.22) for k in range(ln)]
    r = np.random.default_rng(5)
    for _ in range(sweat): px(int(r.choice([-1, 1])*r.integers(4, 14)), int(r.choice([r.integers(7, 10), r.integers(-9, -4)])), 'd5ebf6', 1, 1.6, z=.2150, kind=GLOSS, rough=.1)
    for _ in range(dirt): px(int(r.integers(-14, 13)), int(r.integers(-12, 0)), shade(s, r.uniform(.74, .86)), r.integers(1, 3), 1, z=.2125)
    if bruise: [px(8 + a, -5 - b_, '8a4f55', 1, 1, extra=.4) for a, b_ in ((0, 0), (1, 0), (2, 0), (1, 1), (2, 1), (3, 1), (3, 0))]
    return b.mesh()
def droop(k, c='2a1c16'):
    for q in (-1, 1): [k.box(HEAD, (q*(.6 + 1.*i)*PX, .1290 + (0, 0, -.25, -.9, -1.7)[i]*PX, .2165), (1.02*PX, (.9, .9, .9, .9, .8)[i]*PX, .014), shade(c, (1., 1.15, .95, 1.1, 1.)[i]), kind=GEN) for i in range(5)]
def bunta_afraid():
    g = C3.__dict__; o = g['moustache']; g['moustache'] = droop; m = C3.bunta(); g['moustache'] = o; return m
P['bunta'] = (bunta_afraid,) + tuple(P['bunta'][1:]); TB = C3.bunta
HIDE = [MOUTH, JAW, *LIPS.values(), *BROW.values()]
def pose_face(B_, mood=None):
    B_ = np.array(B_); wide = mood and (E_[mood].get('up') or E_[mood].get('small')); [B_.__setitem__(i, B_[HEAD] @ T(0, .2, 0) @ np.diag([1e-4, 1e-4, 1e-4, 1.])) for i in HIDE + (list(EYE.values()) if wide else [])]; return B_
if __name__ == '__main__':
    BL = ((-13, 5, 13), (-12, 6, 2), (1, -4, 7)); T_ = [('t6', 'Tetsu', 'hurt', 'pain', dict(blood=BL, dirt=8, bruise=1)), ('kuro', 'The boy', 'begging', 'plead', dict(tears=6, cold=1, look=(0, .4))), ('genzo_young', 'Genzo', 'cold', 'cold', dict(look=(0, -.4))), ('kid2', 'Village girl', 'crying', 'cry', dict(tears=7)), ('oldwoman', 'Old woman', 'afraid', 'fear', {}), ('farmer', 'Farmer', 'angry', 'anger', dict(sweat=3)), ('daiki', 'Daiki', 'ready to fight', 'brave', {}), ('bunta', 'Bunta', 'terrified', 'terror', dict(sweat=6))]
    W = 560; o = Image.new('RGB', (W*4 + 100, 2*(W + 96) + 60), '#15161b'); d = ImageDraw.Draw(o); ft = lambda z: ImageFont.truetype(str(__import__('pathlib').Path(__file__).resolve().parents[3]) + '/fonts/Montserrat_700Bold.ttf', z)
    for i, (n, nm, wd, mood, kw) in enumerate(T_):
        sc = P[n][1]; sy = sc if np.isscalar(sc) else sc[1]; yy = 1.72*sy; D = 4.2; s = film(((-.75*sy, yy + .02, D), (0, yy + .03*sy, 0), np.degrees(2*np.arctan(.40*sy/D))), '8a93a0', D - .2, .001, .95, yy - .1); B_ = pose_face(st(**{**P[n][2], 'blink': 0, 'head': (0, 0, 0), 'look': kw.get('look', (0, 0))}), mood); s.draw(M_(P[n][0]), X(sc), bones=B_); s.draw(feel(n, mood, **kw), X(sc) @ B_[HEAD]); x, y = 20 + (i % 4)*(W + 20), 20 + (i//4)*(W + 106); o.paste(shot(s, W, W), (x, y)); d.text((x + 6, y + W + 10), nm, font=ft(30), fill='white'); d.text((x + 6, y + W + 48), wd, font=ft(23), fill='#c9a25a')
    o.save('sheet/Expressions_Test.png')
