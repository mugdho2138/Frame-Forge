import sys; from cast import *; from functools import lru_cache
from frameforge.core.cinematic import Film; from frameforge.core.engine import Renderer, Image; from frameforge.environment.blocks import look
from PIL import ImageDraw, ImageFont
F_ = 1.17; X = lambda s: np.diag([s, s, s, 1.]) if np.isscalar(s) else np.diag([*s, 1.]); M_ = lru_cache(None)(lambda f, *a: f(*a))
REST = {1: dict(rot=(.02, 0, .10), elbow=.18), -1: dict(rot=(.02, 0, -.10), elbow=.18)}
def st(a={}, **k): return pose(arms={**REST, **a}, **{'hip': (0, .004, 0), 'feet': {1: (V(.135, FOOT, .05), 0, .24), -1: (V(-.135, FOOT, -.03), 0, -.26)}, **k})
def cup(y=1.10, z=.34, x=.105): return {1: hold(1, (x, y, z), (-.85, .1, .5), (0, 1, .1)), -1: hold(-1, (-x, y, z), (.85, .1, .5), (0, 1, .1))}
grab = lambda q, p: {q: hold(q, p, (0, -.10, 1), (-q, 0, 0))}
fold = {1: hold(1, (-.07, 1.20, .27), (-.95, .12, .1), (0, -.2, -1), (.8, -.6, 0)), -1: hold(-1, (.07, 1.13, .25), (.95, .12, .1), (0, -.2, -1), (-.8, -.6, 0))}
back = {q: dict(rot=(.55, 0, q*.30), elbow=.55) for q in (1, -1)}
um = lambda: props.umbrella(1., 'b9a06c', None, True)
# name: mesh, scale, pose, [(prop, matrix)]
bk = grab(-1, (-.33, .95, .12)); G1 = dict(curl={-1: 1.4, 1: .6}, thumb={-1: (.9, .5)}); up_ = {-1: hold(-1, (-.27, 1.58, .22), (.1, .35, 1), (1, 0, 0), (-.8, -1, .1))}
hilt = {1: hold(1, (.21, 1.00, .20), (-.35, -.55, .8), (-1, 0, 0), (.9, -.4, -.3))}; SC = (1.02, 1.05, 1.02)
P = dict(
 t1=(t1, .70, dict(a=cup(), curl={1: .5, -1: .5}, brow=(.55, -.30), mouth=(0, -.15, 0), head=(-.03, 0, .03), blink=.05), [(lambda: props.tea_bowl(glaze='d8d4ca', tea=None), T(0, 1.115, .375) @ X(1.75))]),
 t2=(t2, .74, dict(a=bk, **G1, blink=.08, brow=(.05, .55), mouth=(0, -.10, .3), head=(-.04, 0, 0)), [(bokken, T(-.32, .92, .21, .62, 0, .10) @ X(1.15))]),
 t3=(t3, SC, dict(a=bk, **G1, blink=.12, brow=(0, .55), mouth=(0, .0, .2), head=(.02, .06, 0)), [(bokken, T(-.32, .92, .21, .62, 0, .10))]),
 t4=(t4, SC, dict(a=hilt, curl={1: 1.2, -1: .5}, blink=.12, brow=(.05, .35), mouth=(0, .18, .1), head=(-.03, .05, 0)), []),
 t5=(t5, SC, dict(a={}, blink=.18, brow=(0, .8), mouth=(0, -.25, .3), head=(.06, 0, 0)), []),
 t6=(t6, SC, dict(a={-1: hold(-1, (-.36, .98, .24), (-.1, -.2, 1), (1, 0, 0), (-1, -.5, -.3)), 1: dict(rot=(.0, 0, .30), elbow=.35)}, curl={-1: 1.4, 1: .12}, thumb={-1: (.9, .5), 1: (.3, .8)}, blink=.08, brow=(0, .75), mouth=(0, 0, .3), head=(.02, 0, 0)), [(props.katana, T(-.36, 1.0, .34, .95, 0, .35) @ X(F_))]),
 t7=(t7, (1.05, 1.08, 1.05), dict(a=up_, curl={-1: 1.38, 1: .6}, thumb={-1: (.9, .5)}, blink=.15, brow=(.15, .05), mouth=(0, .55, 0)), [(um, T(-.262, 1.59, .315, .03, .3, -.05) @ X(F_) @ T(0, .68, 0))]),
 genzo=(genzo, .99, dict(a={**up_, 1: hold(1, (.17, 1.10, .33), (-.75, .1, .65), (0, 1, .1))}, curl={-1: 1.38, 1: .45}, thumb={-1: (.9, .5), 1: (.3, .4)}, blink=.14, brow=(.25, 0), mouth=(0, .5, 0)), [(um, T(-.262, 1.59, .315, .03, .3, -.05) @ X(F_) @ T(0, .68, 0)), (lambda: props.tea_bowl(glaze='4f6258'), T(.10, 1.125, .40) @ X(1.3))]),
 genzo_young=(genzo_young, 1.01, dict(a=fold, curl={1: .4, -1: .4}, head=(-.07, 0, 0), blink=.20, brow=(-.05, .85), mouth=(0, -.45, .4)), []),
 daiki_boy=(daiki_boy, (.88, .80, .87), dict(a={q: hold(q, (q*.26, .97, .10), (-q*.7, -.4, .4), (-q*.6, 0, -.6), (q, .1, -.5)) for q in (1, -1)}, curl={1: 1.1, -1: 1.1}, brow=(-.1, .9), mouth=(0, .55, .3), head=(-.06, 0, 0)), []),
 daiki=(daiki, (1.17, 1.08, 1.15), dict(a=fold, curl={1: .4, -1: .4}, brow=(.05, .40), mouth=(0, .45, 0), blink=.10), []),
 daiki_hurt=(daiki_hurt, (1.17, 1.08, 1.15), dict(brow=(.6, -.2), mouth=(0, .6, 0), blink=.12, head=(0, .1, .08)), []),
 bunta=(bunta, (1.22, .97, 1.24), dict(a={-1: hold(-1, (-.42, 1.62, .22), (0, .6, .5), (.9, 0, 0), (-1, -.4, .1)), 1: hold(1, (.29, 1.02, .10), (-.7, -.4, .4), (-.6, 0, -.6), (1, .1, -.5))}, curl={-1: 1.35, 1: .9}, thumb={-1: (.9, .5)}, brow=(1., -.2), mouth=(.75, .7, 0), head=(-.04, .06, -.05)), [(ladle, T(-.42, 1.58, .30, .15, 0, .25))]),
 mother=(mother, (.90, .94, .92), dict(a=cup(1.08, .33), curl={1: .5, -1: .5}, brow=(.45, 0), mouth=(0, .65, 0), head=(.04, 0, .06), blink=.08), [(lambda: props.tea_bowl(glaze='d8d4ca', tea='c9bfa6'), T(0, 1.095, .37) @ X(1.3))]),
 father=(father, (1.10, 1.03, 1.08), dict(a=grab(-1, (-.34, .98, .16)), curl={-1: 1.4, 1: .8}, thumb={-1: (.9, .5)}, brow=(.2, .1), mouth=(.1, .6, 0), blink=.1), [(hammer, T(-.33, .95, .25, .75, 0, .05) @ X(F_))]),
 girl=(girl, .56, dict(a=back, curl={1: .8, -1: .8}, brow=(.8, -.5), mouth=(0, -.2, .1), head=(.06, 0, .06), look=(0, .5)), []),
 kuro=(kuro, .72, dict(a=cup(1.06, .33, .13), curl={1: .8, -1: .8}, brow=(.55, -.35), mouth=(0, -.35, 0), head=(.05, 0, 0), look=(0, .2)), [(lambda: props.katana(broken=.42), T(-.20, 1.13, .40, 0, 0, -1.35) @ X(1.25))]),
 kurogane=(kuro_arm, 1.30, dict(a={-1: hold(-1, (-.23, 1.17, .42), (.10, .45, .95), (.95, 0, 0), (-1, -.5, -.1))}, curl={-1: (.05, 1.5, 1.5, 1.5), 1: .9}, thumb={-1: (.9, .7)}, head=(.06, 0, 0)), []),
 unmasked=(lambda: kuro_arm(False), 1.30, dict(head=(.06, .05, 0), blink=.28, brow=(.55, -.2), mouth=(0, -.25, 0)), []),
 kuma=(lambda: soldier('kuma'), (1.26, 1.06, 1.24), dict(a=grab(-1, (-.36, 1.10, .20)), curl={-1: 1.4, 1: .5}, thumb={-1: (.9, .5)}, blink=.36, brow=(-.1, 0), mouth=(0, 0, .3)), [(spear, T(-.36, 1.05, .275))]),
 nezu=(lambda: soldier('nezu'), .90, dict(a=grab(1, (.36, 1.10, .20)), curl={1: 1.4, -1: .5}, thumb={1: (.9, .5)}, brow=(1., -.4), mouth=(.25, -.4, 0), look=(-.8, .1)), [(spear, T(.36, 1.05, .275))]),
 soldier=(soldier, 1.02, dict(a=grab(-1, (-.36, 1.10, .20)), curl={-1: 1.4, 1: .8}, thumb={-1: (.9, .5)}, brow=(-.1, .7), mouth=(0, -.2, .3), blink=.12), [(spear, T(-.36, 1.05, .275))]),
 student=(student, .97, dict(brow=(.1, 0), mouth=(0, .3, 0), blink=.1), []),
)
@lru_cache(None)
def floor(c):
    b = Build(); r = 5.; pts = [(8., 0.)] + [(-3. - 2.*sin(a), 2. - 2.*cos(a)) for a in np.linspace(0, pi/2, 40)] + [(-5., 14.)]; b.grid(np.array([[V(-14, y, z), V(14, y, z)] for z, y in pts]), c, inside=np.array([V(0, 6, 3)]*len(pts)), rough=.95); b.v[-1][:, 3:6] = [unit(V(0, 6, 3) - p) for p in b.v[-1][:, :3]]; return b.mesh()
def put(s, n, x=0, yaw=0, z=0, prop=True):
    f, sc, kw, pr = P[n]; pr = pr if prop else []; M = T(x, 0, z, 0, yaw) @ X(sc); s.draw(M_(f), M, bones=st(**kw)); [s.draw(M_(p), M @ m) for p, m in pr]
def film(cam, c, foc, ap=.0025, sr=2.2, sy=1.2):
    s = Film(); s.t = 1.; s.cam = (V(*cam[0]), V(*cam[1]), cam[2], foc); s.aperture = ap; look(s, 'noon', (0, sy, 0), sr, sun=(-.68, .66, .62), sun_color=(2.7, 2.45, 2.1), fog=0., exp=.66); s.lamps = [(V(.3, 1.5, 3.2), (.34, .33, .32), 2.6), (V(1.9, 2.0, 2.4), (.24, .30, .42), 2.2), (V(-1.2, 2.5, -1.4), (1.3, 1.05, .75), 1.7), (V(1.4, 2.4, -1.4), (.7, .85, 1.2), 1.7)]; s.draw(floor(c)); return s
R = {}
def shot(s, W, H, ss=2):
    R[W, H] = R.get((W, H)) or Renderer(W*ss, H*ss); return Image.frombytes('RGB', (W*ss, H*ss), R[W, H].frame(s)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).resize((W, H), Image.LANCZOS)
def body(n, W, H, c, yaw=.0, top=2.5, z=0):
    d = 9.; s = film(((0, 1.25, d), (0, top/2 - .10, 0), np.degrees(2*np.arctan(top/2*1.08/d))), c, d, .0004); put(s, n, 0, yaw); return shot(s, W, H)
def bust(n, W, H, c, yaw=.0, zoom=1.):
    sc = P[n][1]; sy = sc if np.isscalar(sc) else sc[1]; y = 1.72*sy; d = 4.2; s = film(((-.05, y + .02, d), (0, y - .01*sy, 0), np.degrees(2*np.arctan(.46*sy/zoom/d))), c, d - .2, .003, .95, y - .1); put(s, n, 0, yaw, 0, False); return shot(s, W, H)
