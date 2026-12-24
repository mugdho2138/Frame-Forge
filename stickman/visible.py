"""Draw only what the picture shows.

A set has millions of triangles and a picture shows a small share of them: the rest is outside, behind a hill or
smaller than a pixel. Here a large set is cut into small cells. Cells that were seen in the frame before are drawn
first; their depth then tells which of the others could show at all. A cell is left out only when everything in its
box is behind something, so the picture is the same as if all of it had been drawn.
"""
import numpy as np

CELL = 5  # metres
LARGE = 60_000  # triangles from which a mesh is worth cutting
BLOCK = 8
BANDS = (6, 16, 32, 70, 170)  # metres; relief ends at 16 and on cliffs at 170. near things first, in steps of distance: hidden pixels are then never shaded
FIRST = {7: 0, 0: 1, 5: 2, 9: 3, 4: 4, 2: 5, 8: 6, 10: 7, 6: 8, 1: 9}  # order of the kinds inside a step


def boxes(vp, c, e):
    """Picture box and nearest depth of many boxes. Boxes that reach behind the camera get depth -2."""
    s = np.array([[i, j, k] for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)], "f4")
    m = vp.astype("f4")
    q = (c @ m[:, :3].T + m[:, 3])[:, None] + (e[:, None] * s) @ m[:, :3].T
    w = np.maximum(q[..., 3], 1e-4)
    p = q[..., :3] / w[..., None]
    lo, hi = p.min(1), p.max(1)
    lo[q[..., 3].min(1) < 0.07] = -2
    hi[lo[:, 2] == -2, :2] = 2
    return lo, hi


class Depth:
    """The farthest depth in every block of the picture, and in blocks of 2, 4, 8 ... of those."""

    def __init__(self, z):
        h, w = z.shape
        H, W = -(-h // BLOCK), -(-w // BLOCK)
        self.scale = w / BLOCK, h / BLOCK
        if (H * BLOCK, W * BLOCK) != (h, w):
            z = np.pad(z, ((0, H * BLOCK - h), (0, W * BLOCK - w)), mode="edge")
        for _ in range(3):
            z = np.maximum(z[::2], z[1::2])
            z = np.maximum(z[:, ::2], z[:, 1::2])
        self.levels = [z]
        while max(z.shape) > 1:
            z = np.pad(z, ((0, z.shape[0] % 2), (0, z.shape[1] % 2)), mode="edge")
            z = np.maximum(z[::2], z[1::2])
            z = np.maximum(z[:, ::2], z[:, 1::2])
            self.levels.append(z)
        self.start = np.cumsum([0] + [x.size for x in self.levels])[:-1]
        self.wide = np.array([x.shape[1] for x in self.levels])
        self.all = np.concatenate([x.ravel() for x in self.levels])

    def shows(self, lo, hi):
        """False where a box is surely behind the picture drawn so far."""
        H, W = self.levels[0].shape
        cut = lambda x, k, n, d: np.clip(np.floor((x * 0.5 + 0.5) * self.scale[k] + d), 0, n - 1).astype(np.int32)
        x0, x1, y0, y1 = cut(lo[:, 0], 0, W, -0.2), cut(hi[:, 0], 0, W, 0.2), cut(lo[:, 1], 1, H, -0.2), cut(hi[:, 1], 1, H, 0.2)
        n = np.maximum(x1 - x0, y1 - y0)
        k = np.minimum(np.ceil(np.log2(np.maximum(n, 1))).astype(np.int32), len(self.levels) - 1)
        far = np.zeros(len(lo), "f4")
        for y in (y0 >> k, y1 >> k):
            for x in (x0 >> k, x1 >> k):
                far = np.maximum(far, self.all[self.start[k] + y * self.wide[k] + x])
        return (lo[:, 2] * 0.5 + 0.5 <= far + 1e-6) | (lo[:, 2] <= -1)


def gather(f, a, n):
    """The index rows a..a+n of many runs, one after the other."""
    if not len(a):
        return f[:0]
    # Runs that touch are copied as one.
    new = np.flatnonzero(np.r_[True, a[1:] != a[:-1] + n[:-1]])
    end = np.r_[new[1:], len(a)] - 1
    return np.concatenate([f[x:y] for x, y in zip(a[new].tolist(), (a[end] + n[end]).tolist())])

