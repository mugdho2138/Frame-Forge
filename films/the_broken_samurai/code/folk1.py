"""Ordinary people of the valley. Every one has own clothes and a broken tool tied with red string."""
from cast3 import *
from frameforge.environment.blocks import *
from frameforge.physics import weather
def straw(k, c='a8905e'):
    for i, w in enumerate((30, 27.5, 24.5, 21.5, 18.8, 15, 10, 5)): k.box(HEAD, (0, .392 + .034*i, 0), (w*PX, .035, w*PX), shade(c, (1., .84)[i % 2]))
    k.box(HEAD, (0, .379, 0), (26*PX, .010, 26*PX), shade(c, .6)); [k.box(HEAD, (q*.2315, .215, .06), (.008, .34, .012), '8a241e') for q in (-1, 1)]
def scarfhead(k, c):
    for y, w, d in ((.545, 14, 14), (.520, 18, 18), (.485, 20.2, 20.2), (.450, 20.6, 20.6)): k.box(HEAD, (0, y, -.01), (w*PX, .037, d*PX), shade(c, 1.04 if w < 20 else .96))
    k.box(HEAD, (0, .30, -.262), (20.2*PX, .28, 1.4*PX), shade(c, .92)); [k.box(HEAD, (q*9.9*PX, .33, -.10), (1.*PX, .22, 11.5*PX), shade(c, .95)) for q in (-1, 1)]; k.box(HEAD, (0, .14, -.27), (5*PX, 3*PX, 2*PX), shade(c, .8))
    [k.box(HEAD, ((-8 + 4*i)*PX, .452, .2755), (1.*PX, 1.*PX, .003), 'efe6d2') for i in range(5)]
def oldwoman():
    k = K2(201); s = 'c9a07c'; jp_face(k, s, soft=.5, jaw=.95, eye=.78, tilt=-.05, brow='a9a59c', thick=.7, nose=1.1, age=1., gaunt=.6); style(k, 'mother', low='6a3a48', pal=GREY); kimono(k, '57535f', inner='d8d0c0', edge='37334a', sash='8a7a4a', skin=s, sleeve=.7, seed=31); long_robe(k, '57535f', s, '37334a'); redo(k, *[LEG[q][2] for q in (1, -1)]); feet(k, s, sock='d8d0c0')
    k.box(CHEST, (0, .50, 0), (.50, .16, .32), '6e4840'); k.box(CHEST, (0, .40, .150), (.20, .16, .03), '6e4840'); [k.box(CHEST, (-.2 + .08*i, .425, .162), (.02, .02, .004), 'c9a46a') for i in range(6)]; k.box(HIP, (.10, -.12, .158), (.12, .11, .006), '7d6a4a'); hands(k, s, fat=.9); return k.mesh()
def farmer():
    k = K2(202); s = 'a8744c'; jp_face(k, s, jaw=1.08, long=.2, eye=.82, thick=1.4, nose=1.15, age=.5, stubble=.7); style(k, 'short', hug=True); kimono(k, '7d7054', inner='cfc3a2', edge='5a4a2c', sash='3e4a34', skin=s, sleeve=0, seed=32); stitches(k, 'd8c890', 9); short_robe(k, '7d7054', s, .10, wrap='5d5140', under='4a4432'); redo(k, *[LEG[q][2] for q in (1, -1)]); feet(k, s); bare_forearm(k, s, n=0, mus=1.15)
    k.box(CHEST, (.13, .20, .1205), (.12, .12, .006), '4f5f45'); k.box(CHEST, (0, .60, .10), (.30, .05, .14), 'e0d6bc'); straw(k); hands(k, s, fat=1.15); return k.mesh()
def weaver():
    k = K2(203); s = 'd6a680'; jp_face(k, s, soft=.9, eye=.98, thick=.65, nose=.95, lip='a8604e', lash=.8); style(k, 'mother'); scarfhead(k, '3f6470'); kimono(k, '966a50', inner='efe4cc', edge='6e3a1e', sash='2f4a52', skin=s, sleeve=.4, seed=33); long_robe(k, '966a50', s, '6e3a1e'); redo(k, *[LEG[q][2] for q in (1, -1)]); feet(k, s, sock='cdbf9f')
    k.box(HIP, (0, -.13, .158), (.34, .36, .014), 'd9cfb2'); [k.box(HIP, (-.12 + .08*i, -.13, .166), (.012, .35, .002), '8a4a2c') for i in range(4)]; hands(k, s, fat=.9); return k.mesh()
def carpenter():
    k = K2(204); s = 'bd8a62'; jp_face(k, s, jaw=1.12, eye=.86, thick=1.2, nose=1.2, age=.6); style(k, 'old', knot='bun', tie='7a1f1a'); moustache(k, '4a4038'); band(k, 'c9bfa4'); kimono(k, '4c5a4c', inner='d8d0b8', edge='28382c', sash='7a5a2a', skin=s, sleeve=0, seed=34); short_robe(k, '4c5a4c', s, .08, wrap='2c332c', under='2c332c'); redo(k, *[LEG[q][2] for q in (1, -1)]); feet(k, s, sock='2c332c'); bare_forearm(k, s, n=3, mus=1.2); k.box(HIP, (.17, -.06, .12), (.10, .16, .05), '6b4426'); hands(k, s, fat=1.2); return k.mesh()
def kid(c, e, sash, hair, seed, girl_=False):
    def f():
        k = K2(seed); s = 'd3a27c'; jp_face(k, s, soft=.8, eye=1.15, thick=.8, nose=.9, lash=.5*girl_); style(k, hair, tuft=None if girl_ else '6a5a48'); kimono(k, c, inner='e6dcc4', edge=e, sash=sash, skin=s, sleeve=.2, seed=seed); short_robe(k, c, s, .18); redo(k, *[LEG[q][2] for q in (1, -1)]); feet(k, s); hands(k, s, fat=.9); return k.mesh()
    f.__name__ = 'kid%d' % seed; return f
def tool(kind):
    def f():
        b = Build(); w = '7d5834'; o = dict(kind=WOOD, bevel=.004)
        b.box(V(0, -.18, 0), V(.036, 1.00, .036), w, **o); b.box(V(.016, .68, 0), V(.036, .84, .036), shade(w, 1.12), m=T(0, 0, 0, 0, 0, .05), **o)          # snapped handle, two halves
        for i in range(9): b.box(V(.006, .22 + .022*i, 0), V(.056, .016, .056), shade(RED, (1.05, .85)[i % 2]), m=T(0, 0, 0, 0, 0, .02*(-1)**i), bevel=.002)
        [b.box(V(q*.05, .20 - .03*q, .02), V(.012, .15, .010), RED, m=T(0, 0, 0, 0, 0, q*.2), bevel=.002) for q in (-1, 1)]
        if kind == 'rake':
            b.box(V(-.03, 1.10, 0), V(.52, .045, .05), w, **o); [b.box(V(-.26 + .075*i, 1.10 + .075, .03), V(.022, .16, .022), shade('a98a58', 1.), **o) for i in range(7) if i not in (2, 5)]
        elif kind == 'hoe': b.box(V(-.03, 1.10, .10), V(.17, .045, .30), '4a4d52', kind=STEEL, rough=.5, bevel=.006); b.box(V(.04, 1.10, .25), V(.05, .05, .05), '6b7078', kind=STEEL, rough=.4, bevel=.004)
        elif kind == 'fork': b.box(V(-.03, 1.02, 0), V(.26, .04, .04), w, **o); [b.box(V(-.14 + .11*i, 1.18, 0), V(.024, .30, .024), '8a6a42', **o) for i in range(3)]
        return b.mesh()
    f.__name__ = kind; return f
rk, ho, fo = tool('rake'), tool('hoe'), tool('fork'); two = lambda y=1.05: {1: hold(1, (.14, y + .22, .27), (-.95, 0, .2), (0, 0, -1)), -1: hold(-1, (-.06, y - .10, .30), (.95, 0, .2), (0, 0, -1))}
TL = T(.03, 1.06, .335, 0, 0, -.55); cu = dict(curl={1: 1.4, -1: 1.4}, thumb={1: (.9, .5), -1: (.9, .5)})
GRIP_ = grab(1, (.37, 1.06, .22)); gk = dict(a=GRIP_, curl={1: 1.4, -1: .7}, thumb={1: (.9, .5)}); gt = T(.37, 1.02, .295, 0, 0, -.04)
P.update(oldwoman=(oldwoman, (.86, .84, .88), dict(**gk, brow=(.1, .5), mouth=(0, -.2, .3), head=(-.02, 0, .03), spine=(.10, 0, 0)), [(rk, T(.37, 1.00, .37, 0, 0, -.04))]),
 farmer=(farmer, 1.02, dict(**gk, brow=(.0, .7), mouth=(0, -.2, .3)), [(ho, gt)]), weaver=(weaver, .92, dict(**gk, brow=(.6, -.1), mouth=(.1, -.3, 0)), [(fo, gt)]),
 carpenter=(carpenter, (1.10, .97, 1.08), dict(a=grab(-1, (-.34, .98, .16)), curl={-1: 1.4, 1: 1.2}, thumb={-1: (.9, .5)}, brow=(0, .8), mouth=(0, -.3, .3)), [(hammer, T(-.33, .95, .25, .75, 0, .05) @ X(F_))]),
 kid1=(kid('667a7d', '34494e', '9c6a2a', 'boy2', 205), .60, dict(brow=(1.5, -1.1), mouth=(.8, -.5, 0), a={1: hold(1, (.08, 1.12, .24), (-.8, .5, .1), (0, 0, -1)), -1: hold(-1, (-.08, 1.10, .24), (.8, .5, .1), (0, 0, -1))}), []),
 kid2=(kid('8d5e62', '5e2c34', 'd8c48a', 'bob', 206, True), .56, dict(brow=(1.4, -1.0), mouth=(.4, -.6, 0), look=(.4, .1)), []), kid3=(kid('757a58', '454f26', '5a3a2a', 'boy', 207), .64, dict(brow=(1.2, -.8), mouth=(.5, -.5, 0)), []))
if __name__ == '__main__':
    N = ('oldwoman', 'farmer', 'weaver', 'carpenter', 'kid1', 'kid2', 'kid3'); C = '7c8794'; o = Image.new('RGB', (300*7, 900))
    for i, n in enumerate(N): o.paste(body(n, 300, 620, C, .25, 2.85), (300*i, 280))
    B_ = [bust(n, 300, 280, C, .25, .8) for n in N]; [o.paste(b, (300*i, 0)) for i, b in enumerate(B_)]
    o.save('sheet/folk.png')
