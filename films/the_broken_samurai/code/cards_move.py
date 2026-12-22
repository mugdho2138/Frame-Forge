"""Name intros that move: red brush stroke sweeps in, Japanese letter stamps down, name opens along the stroke, then all of it leaves."""
from card3 import *; import cv2
G = lambda u: (lambda x: x*x*x*(10 + x*(6*x - 15)))(min(1., max(0., u)))
LST = [(5.6, 9.0, CARDS[7.5]), (30.0, 32.6, CARDS[31.0]), (38.3, 42.2, CARDS[40.0]), (46.7, 50.0, CARDS[48.2]), (55.4, 58.4, CARDS[56.4])]
_c = {}
def parts(W, H, c):
    if c not in _c:
        name, label, line, kan, side, y0 = c[:6]; z = c[6] if len(c) > 6 else 1.; k = H/1080*z; fk = F(int(150*k)); fn = F(int(92*k)); fl = F(max(8, int(28*k))); fr = F(max(8, int(27*k))); wn = width(name, fn, 14*k); kw = int(150*k*len(kan)*.62 + 30*k) if len(kan) > 1 else int(165*k); w = kw + 30*k + max(wn, width(label, fl, 7*k), width(line, fr, 1.5*k)); x = (28*k if name == 'THE BOY' else 80*k) if side == 'l' else W - 80*k - w; y = y0*k/z; S = 2
        def lay(f): i = Image.new('RGBA', (W*S, H*S), (0, 0, 0, 0)); f(i, ImageDraw.Draw(i), k*S, x*S, y*S, kw*S); return np.asarray(i.resize((W, H), Image.LANCZOS)).astype(np.float32)
        F2 = lambda a: F(max(8, int(a*k*S)))
        def shade_(i, d, k, x, y, kw): d.rectangle((x - 40*k, y + 10*k, x + w*S + 40*k, y + 205*k), fill=(5, 6, 9, 200))
        def ink_(i, d, k, x, y, kw): s = ink(int((w*S - kw)*1.02 + 60*k), int(74*k), len(name)); i.paste(Image.new('RGBA', s.size, (150, 22, 18, 235)), (int(x + kw - 6*k), int(y + 72*k)), s)
        def kan_(i, d, k, x, y, kw): [d.text((x + kw/2 - 10*k, y + 118*k + (n - (len(kan) - 1)/2)*100*k), c_, font=F2(150 if len(kan) == 1 else 104), fill=(206, 38, 30, 255), anchor='mm') for n, c_ in enumerate(kan)]
        def nm(i, d, k, x, y, kw): track(d, (x + kw + 22*k, y + 34*k), name, F2(92), (255, 252, 245, 255), 14*k)
        def lb(i, d, k, x, y, kw): track(d, (x + kw + 25*k, y + 6*k), label, F2(28), (226, 178, 84, 255), 7*k)
        def ln(i, d, k, x, y, kw): track(d, (x + kw + 25*k, y + 166*k), line, F2(27), (236, 231, 220, 255), 1.5*k)
        sh = lay(shade_); sh = cv2.GaussianBlur(sh, (0, 0), H*.045); sh[..., :3] = (5, 6, 9); _c[c] = dict(x=x, w=w, kw=kw, cx=x + kw/2, cy=y + 118*k, sh=sh, ink=lay(ink_), kan=lay(kan_), nm=lay(nm), lb=lay(lb), ln=lay(ln))
    return _c[c]
def over(im, L, a): al = L[..., 3:4]/255.*a; im *= 1 - al; im += L[..., :3]*al
def sweep(W, x0, w, u, soft): X_ = np.arange(W, dtype=np.float32); return np.clip((x0 + (w + soft)*u - X_)/soft, 0, 1)[None, :, None]
def draw(im, t):
    H, W = im.shape[:2]
    for a, b, c in LST:
        if not a < t < b: continue
        p = parts(W, H, c); u = t - a; out = 1 - G((t - b + .55)/.55); x0 = p['x'] + p['kw']; w = p['w'] - p['kw']; over(im, p['sh'], G(u/.5)*out*.85); over(im, p['ink'], sweep(W, x0 - 8, w + 30, G((u - .15)/.55), W*.05)*out)
        kf = G((u - .05)/.28); sc = 1 + .55*(1 - kf)
        if kf > .02: over(im, cv2.warpAffine(p['kan'], np.float32([[sc, 0, p['cx']*(1 - sc)], [0, sc, p['cy']*(1 - sc)]]), (W, H)) if sc > 1.001 else p['kan'], kf*out)
        over(im, p['nm'], sweep(W, x0, w, G((u - .35)/.6), W*.06)*out); over(im, p['lb'], G((u - .75)/.45)*out); over(im, p['ln'], G((u - 1.05)/.5)*out)
_t = {}
def title(im, t):
    if t < 69.4: return
    H, W = im.shape[:2]
    if not _t: b = Image.new('RGB', (W, H), (0, 0, 0)); w_ = Image.new('RGB', (W, H), (255, 255, 255)); B = np.asarray(name_title(b)).astype(np.float32); C = np.asarray(name_title(w_)).astype(np.float32); al = 1 - (C - B).mean(2, keepdims=True)/255.; _t.update(B=B, a=al)
    u = G((t - 69.4)/.5); m = sweep(W, W*.18, W*.64, G((t - 69.5)/1.4), W*.12)*u; im *= 1 - _t['a']*m; im += _t['B']*m
