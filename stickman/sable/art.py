"""Sable as a finished picture: his exact drawing, inflated into smooth forms and lit like the 3D place he stands in."""
import numpy as np, cv2
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import cg


def inflate(mask, n=360):
    """Smooth pillow height inside a shape (a soap film with pressure under it): no ridges and no dents."""
    H, W = mask.shape; k = n / max(H, W); m = cv2.resize(mask.astype(np.float32), None, fx=k, fy=k, interpolation=cv2.INTER_AREA) > .5
    idx = -np.ones(m.shape, int); idx[m] = np.arange(m.sum()); N = int(m.sum())
    if N < 20: return np.zeros((H, W), np.float32)
    ys, xs = np.where(m); r, c, v = [np.arange(N)], [np.arange(N)], [np.full(N, 4.0)]
    for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        y, x = ys + dy, xs + dx; ok = (y >= 0) & (y < m.shape[0]) & (x >= 0) & (x < m.shape[1])
        j = np.full(N, -1); j[ok] = idx[y[ok], x[ok]]; g = j >= 0
        r.append(np.arange(N)[g]); c.append(j[g]); v.append(np.full(g.sum(), -1.0))
    A = coo_matrix((np.concatenate(v), (np.concatenate(r), np.concatenate(c))), (N, N)).tocsr()
    u, _ = cg(A, np.full(N, 1.0), rtol=1e-4, maxiter=3000)
    h = np.zeros(m.shape, np.float32); h[m] = np.sqrt(np.maximum(u, 0)) * 1.42
    return cv2.GaussianBlur(cv2.resize(h, (W, H), interpolation=cv2.INTER_CUBIC) / k, (0, 0), 1.6 / k)


def light(ch, key=(-.5, -.6, .62), key_c=(1.0, .995, .98), shade=(.44, .49, .63), rim=(.45, .68, 1.0), rim_dir=(.9, -.35), rim_k=.75, folds=True):
    """ch: RGBA float drawing. Returns it lit; its lines and shapes do not move."""
    rgb, a = ch[..., :3].copy(), ch[..., 3]; H, W = a.shape
    red = (rgb[..., 0] - rgb[..., 1] > .22) & (a > .5)
    pale = (rgb.min(-1) > .45) & (a > .5)
    out = rgb.copy(); L = np.array(key, np.float32); L /= np.linalg.norm(L)
    n_, lab, st, _ = cv2.connectedComponentsWithStats((pale | red).astype(np.uint8), connectivity=4)
    big = [c for c in range(1, n_) if st[c, 4] > H * W * 2e-5]
    for c in sorted(big, key=lambda c: -st[c, 4]):
        x, y, w, h, _ = st[c]; p = 6; sl = np.s_[max(0, y - p):y + h + p, max(0, x - p):x + w + p]
        m = (lab[sl] == c).astype(np.uint8); is_red = red[sl][m > 0].mean() > .5
        full = m.copy(); cnt, hier = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
        for q, hh in zip(cnt, hier[0]):                           # brows and eyes must leave no dents
            if hh[3] >= 0 and cv2.contourArea(q) < .12 * w * h: cv2.drawContours(full, [q], -1, 1, -1)
        z = inflate(full)
        if is_red and folds:                                      # cloth: soft folds along the scarf
            yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]].astype(np.float32) / max(w, h)
            z = z * .55 + max(w, h) * .012 * (np.sin(yy * 26 + np.sin(xx * 5) * 1.6) + .5 * np.sin(yy * 47 - xx * 9))
        z = z.astype(np.float32); gx = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=5) / 128; gy = cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=5) / 128
        nn = np.dstack((-gx, -gy, np.full_like(z, .85))); nn /= np.linalg.norm(nn, axis=2, keepdims=True)
        d = np.clip((nn @ L) * .62 + .40, 0, 1)[..., None]; d = d * d * (3 - 2 * d)
        lit = np.array(shade, np.float32) * (1 - d) + np.array(key_c, np.float32) * d
        if is_red: lit = np.repeat(.45 + .60 * d, 3, 2)           # the scarf keeps its own red
        spec = np.clip(nn @ L, 0, 1)[..., None] ** 26 * (.05 if is_red else .10)
        r2 = np.clip(nn[..., 0] * rim_dir[0] + nn[..., 1] * rim_dir[1] - .42, 0, 1)[..., None] * rim_k
        col = rgb[sl] * lit + spec + r2 * np.array(rim, np.float32) * (.12 if is_red else .8)
        mm = cv2.GaussianBlur(m.astype(np.float32), (0, 0), .7)[..., None] * (m[..., None] > 0)
        out[sl] = out[sl] * (1 - mm) + col * mm
    out = np.clip(out, 0, 1)
    ink = (rgb.max(-1) < .3) & (a > .5)
    # moonlight running along the outside of his outline on the lit side
    e = np.clip(a - cv2.warpAffine(a, np.float32([[1, 0, -rim_dir[0] * H * .0022], [0, 1, -rim_dir[1] * H * .0022]]), (W, H)), 0, 1)
    out += (cv2.GaussianBlur(e, (0, 0), H * .0006) * ink)[..., None] * np.array(rim, np.float32) * .55
    return np.dstack((np.clip(out, 0, 1), a))


def calm_edges(ch, sigma):
    """The same shape with small steps in its outline rounded away."""
    from stickman.sable import sable
    snap = lambda q: np.clip((cv2.GaussianBlur(q.astype(np.float32), (0, 0), sigma) - .5) * sigma * 1.3 + .5, 0, 1)
    s, q = snap(ch[..., 3]), snap((ch[..., :3].min(-1) > .5) * ch[..., 3])[..., None]
    P, K = (np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255 for c in (sable.PAPER, sable.INK))
    return np.dstack((K * (1 - q) + P * q, s)).astype(np.float32)


def smooth_d(pts, close=True, sharp=38):
    """The same outline as sable._d, as curves; only true corners stay corners."""
    p = np.asarray(pts, float); keep = np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > .4]; p = p[keep]; n = len(p)
    if n < 4: return "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in p) + ("Z" if close else "")
    a, b = np.roll(p, 1, 0), np.roll(p, -1, 0); u, v = p - a, b - p
    lu, lv = np.linalg.norm(u, axis=1) + 1e-9, np.linalg.norm(v, axis=1) + 1e-9
    turn = np.degrees(np.arccos(np.clip((u * v).sum(1) / lu / lv, -1, 1))); t = u / lu[:, None] + v / lv[:, None]
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; t[turn > sharp] = 0
    if not close: t[0] = t[-1] = 0
    d = f"M{p[0][0]:.2f} {p[0][1]:.2f}"
    for i in range(n if close else n - 1):
        q, r = p[i], p[(i + 1) % n]; L = np.linalg.norm(r - q) / 3
        c1, c2 = q + t[i] * L, r - t[(i + 1) % n] * L
        d += f"C{c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {r[0]:.2f} {r[1]:.2f}"
    return d + ("Z" if close else "")


def smooth_svg(P):
    from stickman.sable import sable
    old = sable._d; sable._d = smooth_d
    try: return sable.svg(P)
    finally: sable._d = old


from stickman.sable.bones import Pose
# the boss on the B: knees wide, rifle leg planted, the other hanging, leaning in, forearm over his knee
BOSS = Pose(hips=(0, .64, 0), ground=False, view=-10, lean=(16, 6), slump=8, head=(1, -8, -2), face="confident", scarf=-4,
            lf=(-.32, .04, .24), lk=(-.8, .55, .8), rf=(.25, .17, .36), rk=(.8, .55, .9),
            lw=(-.31, .86, .32), le=(-1, -.5, -.3), lh="grip", ld=(1, .15, .3),
            rw=(.31, .72, .44), re=(1, .5, -.2), rh="flat", rd=(.15, -1, .3))


def boss(px=2.6, P=BOSS):
    """Sable on the B: (lit RGBA, seat pixel, pixels per drawing unit)."""
    import re
    from stickman.sable import sable, banner as B
    from stickman.sable.bones import solve
    J = B._yaw(solve(P)[0], P.view); at = lambda v: np.array((v[0] * sable.UNITS, -v[1] * sable.UNITS))
    svg = smooth_svg(P); inner = svg[svg.index(">") + 1:-6]
    inner = re.sub(r'stroke-width="([\d.]+)"', lambda g: f'stroke-width="{float(g[1]) * .78:.2f}"', inner)
    fist = at(J["lwr"]) + at(J["lhand"]) / np.linalg.norm(at(J["lhand"])) * 17
    butt = at(J["lhip"] * .25 + J["lknee"] * .75) + (0, -13)
    hip = at(J["hips"]); x0, y0, w, h = hip[0] - 210, hip[1] - 320, 420, 540
    doc = lambda b: f'<svg xmlns="http://www.w3.org/2000/svg" width="{w * px:.0f}" height="{h * px:.0f}" viewBox="{x0:.1f} {y0:.1f} {w} {h}">{b}</svg>'
    body = sable.raster(doc(inner)).copy()
    # specks where outlines meet inside the hips: paint them out
    ink = ((body[..., :3].max(-1) < .5) & (body[..., 3] > .5)).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(ink)
    for c in range(1, n):
        x, y, bw, bh, ar = st[c]
        if ar < 60 * px * px and max(bw, bh) < 14 * px and abs(y + bh / 2 - (hip[1] - y0) * px) < 40 * px:
            m = cv2.dilate((lab == c).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0; body[m, :3] = (.914, .894, .855)
    gun = sable.raster(doc(B.rifle(butt, fist) + B.fingers(fist))).copy()
    out = light(body); g = light(gun, folds=False); a = g[..., 3:4]
    out = np.dstack((out[..., :3] * (1 - a) + g[..., :3] * a, np.maximum(out[..., 3], g[..., 3])))
    return out.astype(np.float32), (hip - (x0, y0) + (0, 13)) * px, px


if __name__ == "__main__":
    import sys
    from PIL import Image
    im, _, _ = boss()
    bg = np.array((.16, .2, .3), np.float32); a = im[..., 3:]
    Image.fromarray(((bg * (1 - a) + im[..., :3] * a) * 255).astype(np.uint8)).save(sys.argv[1])
