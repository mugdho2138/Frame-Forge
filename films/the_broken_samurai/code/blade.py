"""Katana from real measurements: 72.5 cm blade, 26 cm handle, 1.8 cm curve, 3.15 to 2.3 cm wide, 7 to 4.5 mm thick, 3.7 cm point."""
from folk1 import *
L, S, H = .725, .018, .260; KIS = .037
RG = lambda c: np.array(rgb(c), float)
zb = lambda y: -.0150 - 4*S*(np.asarray(y)/L)**2*.92                      # the back curves away, so the edge is the outer side of the bend
def wid(y): y = np.asarray(y, float); t = np.clip((y - (L - KIS))/KIS, 0, 1); return (.0315 - .0085*np.clip(y/(L - KIS), 0, 1))*np.sqrt(np.maximum(1 - t**1.75, 1e-5))
def thk(y): y = np.asarray(y, float); t = np.clip((y - (L - KIS))/KIS, 0, 1); return (.0070 - .0025*np.clip(y/L, 0, 1))/2*np.sqrt(np.maximum(1 - t*.97, 1e-4))
jag = lambda v, k: .0085*np.sin(v*9 + k) + .0050*np.sin(v*23 + 2.1*k) + .0022*np.sin(v*51 + k)
def steel(b, y0=0., y1=L, k0=None, k1=None):
    """Blade between two heights. k0, k1: seeds of a fracture at that end, None for a clean end."""
    n = max(8, int(260*(y1 - y0)/L)); u = np.linspace(0, 1, n)
    def strip(v, x, kind, col, ro):
        Y = np.stack([(y0 + (jag(vv, k0) if k0 is not None else 0))*(1 - u) + (y1 + (jag(vv, k1) if k1 is not None else 0))*u for vv in v], 1); Y = np.clip(Y, 0, L)
        for q in (1, -1):
            Z = zb(Y) + wid(Y)*np.array(v)[None]; X_ = q*thk(Y)*np.array(x)[None]; c = col(Y, np.array(v)[None]*np.ones_like(Y)); b.grid(np.stack([X_, Y, Z], 2), c.reshape(-1, 3), inside=np.stack([0*u, Y[:, 0], zb(Y[:, 0]) + wid(Y[:, 0])*.45], 1), kind=kind, rough=ro)
    flat = lambda c: lambda Y, W: np.broadcast_to(RG(c), Y.shape + (3,)).copy()
    strip([-.030, .012], [.0, .74], METAL, flat('7f888e'), .22); strip(np.linspace(.012, .315, 4), np.linspace(.74, 1., 4), METAL, flat('8c959b'), .15)
    def ji(Y, W):
        hm = .690 + .040*np.sin(Y*88) + .022*np.sin(Y*41 + 1) + .014*np.sin(Y*207); d = W - hm; g = 1 + .05*np.sin(Y*900 + W*60)*np.sin(W*140 + Y*70); c = np.where((d < 0)[..., None], RG('a3acb2')*g[..., None], RG('d5dde1')); ln = np.exp(-(d/.028)**2)[..., None]; c = c*(1 - ln) + RG('ffffff')*1.05*ln; yk = np.exp(-((Y - (L - KIS))/.0011)**2)[..., None]; return c*(1 - .6*yk) + RG('ffffff')*.6*yk
    v = np.linspace(.315, 1, 26); strip(v, (1 - v)/(1 - .315)*1., METAL, ji, .20)
    for k, y, s in ((k0, y0, -1), (k1, y1, 1)):                                                        # bright grainy break
        if k is None: continue
        v = np.linspace(-.03, 1, 30); Y = y + jag(v, k); x = np.interp(v, [-.03, .012, .315, 1], [0, .74, 1, 0])*thk(Y); Z = zb(Y) + wid(Y)*v; g = np.random.default_rng(int(k*10)).uniform(.8, 1.15, (30, 2, 1))*RG('dfe5e8'); b.add(np.stack([np.stack([-x, Y, Z], 1), np.stack([x, Y, Z], 1)], 1).reshape(-1, 3), np.tile([0, s, 0], (60, 1)), np.concatenate([[[2*i, 2*i + 1, 2*i + 3], [2*i, 2*i + 3, 2*i + 2]] for i in range(29)]), g.reshape(-1, 3), kind=GEN, rough=.5)
def oval(b, ys, rx, rz, c, zc=0., n=48, **k):
    a = np.linspace(0, 2*pi, n, endpoint=False); e = lambda t: np.sign(t)*np.abs(t)**.80; ys, rx, rz = np.broadcast_arrays(np.asarray(ys, float), np.asarray(rx, float), np.asarray(rz, float)); zc = np.broadcast_to(zc, ys.shape); b.grid(np.stack([rx[:, None]*e(np.cos(a)), np.repeat(ys[:, None], n, 1), zc[:, None] + rz[:, None]*e(np.sin(a))], 2), c, closed=True, inside=np.stack([0*ys, ys, zc], 1), **k)
def hilt(b, ito='1d2432', gold='c79a4a', iron='2b2c30'):
    y = np.linspace(.001, .029, 6); oval(b, y, .0052 - .0008*(y/.029), .0172 - .0006*(y/.029), gold, zc=zb(y) + wid(y)*.5, kind=METAL, rough=.24); [oval(b, [.004 + .0052*i, .0052 + .0052*i], .0055, .0174, '9c7430', zc=float(zb(.01) + wid(.01)*.5), kind=METAL, rough=.4) for i in range(5)]
    for y0, rx, rz, c, h in ((-.0010, .0135, .0215, 'b98a44', .0016), (-.0092, .0135, .0215, 'b98a44', .0016)): oval(b, [y0 - h/2, y0 - h/2, y0 + h/2, y0 + h/2], [1e-4, rx, rx, 1e-4], [1e-4, rz, rz, 1e-4], c, kind=METAL, rough=.3)
    prof = [(1e-4, -.0086), (.0335, -.0086), (.0345, -.0094), (.0385, -.0094), (.0396, -.0080), (.0396, -.0024), (.0385, -.0010), (.0345, -.0010), (.0335, -.0018), (1e-4, -.0018)]; b.lathe(prof, iron, 56, kind=METAL, rough=.46)
    for i in range(8): a = i*pi/4 + .39; [b.box(V(0, 0, 0), V(.0052, .0008, .0052), gold, m=T(.0285*cos(a), y1, .0285*sin(a), 0, -a, 0), kind=METAL, rough=.25, bevel=0) for y1 in (-.0015, -.0089)]
    n, m = 420, 88; s = np.linspace(0, 1, n); a = np.linspace(0, 2*pi, m, endpoint=False); y = -.0240 - (H - .0400)*s; e = lambda t: np.sign(t)*np.abs(t)**.82; N = 11; f = (s*N)[:, None] % 1; ph = np.abs((a + pi/2) % pi - pi/2)[None]/(pi/2)       # 0 on the flat side, 1 on the edges
    d = np.abs(2*f - 1) + ph*1.75; gap = np.clip((.70 - d)/.10, 0, 1); side = np.where(np.cos(a)[None] > 0, 1, -1); up = np.where((a % pi)[None] < pi/2, 1, -1); strand = np.sin((f*5.5*np.sign(f - .5) + up*ph*7)*2*pi)
    lift = (1 - gap)*(.0026 + .0005*strand) + (1 - gap)*.0010*np.exp(-((ph - 1)/.35)**2)*np.abs(np.sin(2*pi*f)); w = 1 - .07*np.sin(pi*s)[:, None]; rx, rz = .0108*w + lift, .0166*w + lift; zc = -.0030*np.sin(pi*s)[:, None]
    r = np.random.default_rng(3); g1 = r.random((n//5 + 1, m//4 + 1)).repeat(5, 0).repeat(4, 1)[:n, :m]; ray = RG('e7dfca')[None, None]*(.80 + .28*g1)[..., None]; co = RG(ito)[None, None]*(1 + .38*strand)[..., None]*np.ones((n, m, 1)); col = co*(1 - gap[..., None]) + ray*gap[..., None]
    b.grid(np.stack([rx*e(np.cos(a))[None], np.repeat(y[:, None], m, 1), zc + rz*e(np.sin(a))[None]], 2), col.reshape(-1, 3), closed=True, inside=np.stack([0*y, y, zc[:, 0]], 1), kind=CLOTH, rough=.75)
    for q, k in ((1, 3), (-1, 7)): b.ball(V(q*.0122, -.0240 - (H - .04)*(k + .5)/N, 0), (.0022, .0095, .0040), gold, 14, kind=METAL, rough=.28)                           # small gold ornament under the wrap
    for ys, rx, rz in (([-.0102, -.0112, -.0230, -.0242], [.0136, .0146, .0142, .0128], [.0196, .0206, .0202, .0186]), ([-H + .0160, -H + .0140, -H - .0010, -H - .0050, -H - .0056], [.0130, .0144, .0142, .0110, 1e-4], [.0186, .0202, .0198, .0160, 1e-4])): oval(b, ys, rx, rz, iron, kind=METAL, rough=.36); oval(b, [ys[1] - .0008, ys[1] - .0024], [rx[1] + .0005]*2, [rz[1] + .0005]*2, gold, kind=METAL, rough=.26)
@lru_cache(None)
def sword(part='whole', cut=.42):
    b = Build()
    if part == 'whole': steel(b); hilt(b)
    elif part == 'hilt': steel(b, 0, L*cut, None, 1.7); hilt(b)
    elif part == 'tip': steel(b, L*cut, L, 1.7, None)
    else: a, c = part; steel(b, L*a, L*c, a*37 + .3, c*37 + .3 if c < 1 else None)
    return b.mesh()
if __name__ == '__main__':
    s = film(((0, .02, 1.35), (0, .0, 0), 26), '7c8794', 1.35, .0003, .8, 0.); f = T(0, 0, 0, 0, 0, -pi/2) ; ry = lambda a: T(0, 0, 0, 0, a, 0)
    s.draw(sword(), T(-.235, .165, 0) @ T(0, 0, 0, 0, 0, -pi/2) @ ry(pi/2)); s.draw(sword('hilt'), T(-.235, .02, 0) @ T(0, 0, 0, 0, 0, -pi/2) @ ry(pi/2)); s.draw(sword('tip'), T(-.205, .0, .0) @ T(0, 0, 0, 0, 0, -pi/2 + .05) @ ry(pi/2)); im = shot(s, 1600, 900)
    s2 = film(((0, .0, .52), (0, 0, 0), 26), '7c8794', .52, .0003, .5, 0.); s2.draw(sword(), T(.10, .055, 0) @ T(0, 0, 0, 0, 0, -pi/2) @ ry(pi/2)); s2.draw(sword(), T(-.60, -.055, 0) @ T(0, 0, 0, 0, 0, -pi/2) @ ry(pi/2)); im2 = shot(s2, 1600, 900); o = Image.new('RGB', (1600, 1800)); o.paste(im); o.paste(im2, (0, 900)); o.save('sheet/katana.png')
