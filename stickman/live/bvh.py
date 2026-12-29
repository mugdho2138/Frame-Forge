"""A box tree over triangles, built a whole level at a time so numpy stays quick."""
import numpy as np

BINS = 16


def build(lo, hi, leaf=3):
    """lo, hi: (n,3) bounds. Returns nodes (m,8: min, first/left, max, count) and the triangle order. Children sit side by side."""
    n = len(lo)
    lo, hi = lo.astype("f8"), hi.astype("f8")
    mid = (lo + hi) / 2
    order = np.arange(n)
    nodes_lo, nodes_hi, first, count = [lo.min(0)[None]], [hi.max(0)[None]], [np.array([0])], [np.array([n])]
    open_ = np.array([0])                       # node ids at this level
    start, size = np.array([0]), np.array([n])
    total, left = 1, {}
    while len(open_):
        k = len(open_)
        seg = np.repeat(np.arange(k), size)     # node of each item
        idx = np.concatenate([np.arange(a, a + s) for a, s in zip(start, size)]) if k > 1 else np.arange(start[0], start[0] + size[0])
        it = order[idx]
        cut = np.r_[0, np.cumsum(size)[:-1]]
        L, H, C = lo[it], hi[it], mid[it]
        clo, chi = np.minimum.reduceat(C, cut), np.maximum.reduceat(C, cut)
        best, axis, plane = np.full(k, np.inf), np.zeros(k, int), np.zeros(k, int)
        allbin = np.zeros((len(it), 3), "i4")
        for ax in range(3):
            w = np.maximum(chi[:, ax] - clo[:, ax], 1e-12)
            b = np.minimum(((C[:, ax] - clo[seg, ax]) / w[seg] * BINS).astype("i4"), BINS - 1)
            allbin[:, ax] = b
            key = seg * BINS + b
            o = np.argsort(key, kind="stable")
            ks = key[o]
            at = np.r_[0, np.flatnonzero(np.diff(ks)) + 1]
            bl, bh = np.full((k * BINS, 3), np.inf), np.full((k * BINS, 3), -np.inf)
            bl[ks[at]], bh[ks[at]] = np.minimum.reduceat(L[o], at), np.maximum.reduceat(H[o], at)
            cn = np.bincount(key, minlength=k * BINS).reshape(k, BINS)
            bl, bh = bl.reshape(k, BINS, 3), bh.reshape(k, BINS, 3)

            def area(l, h):
                e = np.maximum(h - l, 0)
                e[~np.isfinite(e)] = 0
                return e[..., 0] * e[..., 1] + e[..., 1] * e[..., 2] + e[..., 2] * e[..., 0]
            la = area(np.minimum.accumulate(bl, 1), np.maximum.accumulate(bh, 1))[:, :-1]
            ra = area(np.minimum.accumulate(bl[:, ::-1], 1), np.maximum.accumulate(bh[:, ::-1], 1))[:, ::-1][:, 1:]
            ln = np.cumsum(cn, 1)[:, :-1]
            rn = size[:, None] - ln
            cost = np.where((ln > 0) & (rn > 0), la * ln + ra * rn, np.inf)
            p = cost.argmin(1)
            c = cost[np.arange(k), p]
            w_ = c < best
            best[w_], axis[w_], plane[w_] = c[w_], ax, p[w_]
        side = allbin[np.arange(len(it)), axis[seg]] > plane[seg]
        flat = ~np.isfinite(best)               # every centre in one spot: halve by order
        if flat.any():
            rank = np.arange(len(it)) - cut[seg]
            side = np.where(flat[seg], rank >= (size[seg] + 1) // 2, side)
        o = np.lexsort((side, seg))
        order[idx] = it[o]
        rn = np.bincount(seg, side, minlength=k).astype(int)
        ln = size - rn
        ns, nz = np.stack([start, start + ln], 1).ravel(), np.stack([ln, rn], 1).ravel()
        c2 = np.stack([cut, cut + ln], 1).ravel()
        s2 = order[idx]
        nl, nh = np.minimum.reduceat(lo[s2], c2), np.maximum.reduceat(hi[s2], c2)
        ids = total + np.arange(2 * k)
        for a, node in enumerate(open_):
            left[node] = total + 2 * a
        nodes_lo.append(nl), nodes_hi.append(nh), first.append(ns.copy()), count.append(nz.copy())
        total += 2 * k
        go = nz > leaf
        open_, start, size = ids[go], ns[go], nz[go]
    A = np.empty((total, 8), "f4")
    pad = 1e-5
    A[:, :3], A[:, 4:7] = np.concatenate(nodes_lo) - pad, np.concatenate(nodes_hi) + pad
    f, c = np.concatenate(first).astype("i4"), np.concatenate(count).astype("i4")
    if left:
        k = np.fromiter(left.keys(), "i8")
        f[k], c[k] = np.fromiter(left.values(), "i8"), 0
    A[:, 3], A[:, 7] = f.view("f4"), c.view("f4")
    return A, order
