"""Lights and stacks the ink layers of one person: the sums of rig.relight and rig.compose in C, only where there is ink.

The old way blurred the whole canvas for every layer although a person fills a tenth of it. FRAMEFORGE_COMPOSE=old brings it back;
it is also used when there is no C compiler.
"""
import ctypes, hashlib, os, subprocess, tempfile
from pathlib import Path
import numpy as np, cv2

SRC = Path(__file__).with_name("compose.c")
_lib, _sum = None, {}


def lib():
    """The compiled sums, built once for each version of the source and each computer; False without a compiler."""
    global _lib
    if _lib is None:
        import platform
        tag = hashlib.sha256(SRC.read_bytes() + platform.platform().encode() + platform.processor().encode()).hexdigest()[:12]
        d = Path(os.environ.get("FRAMEFORGE_CACHE", Path.home() / ".cache" / "frameforge")) / "c"
        so = d / f"compose-{tag}{'.dll' if os.name == 'nt' else '.so'}"
        try:
            if not so.exists():
                d.mkdir(parents=True, exist_ok=True)
                t = Path(tempfile.mkdtemp(dir=d)) / so.name
                subprocess.run([os.environ.get("CC", "gcc"), "-O3", "-march=native", "-ffast-math", "-shared", "-fPIC", str(SRC), "-o", str(t), "-lm"], check=True, capture_output=True)
                os.replace(t, so); t.parent.rmdir()
            _lib = ctypes.CDLL(str(so))
        except (OSError, subprocess.CalledProcessError):
            _lib = False
    return _lib


F = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
U = ctypes.POINTER(ctypes.c_uint8)


def compose(layers, px, light, tall):
    C = lib()
    H, W = layers[0][0].H, layers[0][0].W
    m = px / tall
    out = _sum.pop((H, W), None)
    if out is None:
        out = np.zeros((H, W, 4), np.float32)
    K = np.array(light.key, float); K /= np.linalg.norm(K)
    rd = np.array(light.rim, float); rd /= np.linalg.norm(rd)
    L = np.array([*K, *(np.array(light.key_c, float) * .78), *light.amb, rd[0], rd[1], *light.rim_c, light.rim_k * 1.9], "f4")
    sig, dy, dx = .022 * m, int(.024 * m), int(-.014 * m * np.sign(light.key[0] or 1))
    f = max(1, int(sig / 5)); pad = int(4 * sig) + 2 * f
    b = (ctypes.c_int * 4)()
    A = [H, 0, W, 0]  # what is painted so far
    at = lambda y, x: ctypes.cast(out.ctypes.data + (y * W + x) * 16, ctypes.POINTER(ctypes.c_float))
    for p, r, _ in layers:
        p.s.flush()
        a = np.frombuffer(p.s.get_data(), "u1"); st = p.s.get_stride(); base = a.ctypes.data
        if not C.box(ctypes.cast(base, U), st, W, H, 8, b):
            continue
        y0, y1, x0, x1 = max(b[0] - 3, 0), min(b[1] + 3, H), max(b[2] - 3, 0), min(b[3] + 3, W); h, w = y1 - y0, x1 - x0
        q = ctypes.cast(base + y0 * st + x0 * 4, U)
        mask, al, d = np.zeros((h + 2, w + 2), "u1"), np.empty((h, w), "f4"), None
        C.alphas(q, st, w, h, mask.ctypes.data_as(U), F(al))
        d = np.ascontiguousarray(cv2.distanceTransform(mask, cv2.DIST_L2, 5)[1:-1, 1:-1]); R = max(4.0, r * px / tall)
        C.dome(F(d), h * w, ctypes.c_float(R), F(d))
        e = cv2.copyMakeBorder(cv2.GaussianBlur(d, (0, 0), max(1.2, R * .085)), 1, 1, 1, 1, cv2.BORDER_REFLECT_101)
        # the soft shade a layer throws on what lies behind it; it is smooth, so it is made small
        Y0, Y1, X0, X1 = max(y0 - pad + dy, A[0]), min(y1 + pad + dy, A[1]), max(x0 - pad + dx, A[2]), min(x1 + pad + dx, A[3])
        if Y1 > Y0 and X1 > X0:
            hh, ww = -(-(h + 2 * pad) // f), -(-(w + 2 * pad) // f)
            s = cv2.copyMakeBorder(al, pad, hh * f - h - pad, pad, ww * f - w - pad, cv2.BORDER_CONSTANT, value=0)
            if f > 1:
                s = cv2.resize(cv2.GaussianBlur(cv2.resize(s, (ww, hh), interpolation=cv2.INTER_AREA), (0, 0), sig / f), (ww * f, hh * f), interpolation=cv2.INTER_LINEAR)
            else:
                s = cv2.GaussianBlur(s, (0, 0), sig)
            oy, ox = y0 - pad + dy, x0 - pad + dx
            s = np.ascontiguousarray(s[Y0 - oy:Y1 - oy, X0 - ox:X1 - ox])
            C.dim(at(Y0, X0), W * 4, F(s), X1 - X0, Y1 - Y0)
        C.lit(q, st, w, h, F(e), F(L), at(y0, x0), W * 4)
        A = [min(A[0], y0), max(A[1], y1), min(A[2], x0), max(A[3], x1)]
    pic = np.zeros((H, W, 4), "u1")
    if A[1] > A[0]:
        C.done(at(A[0], A[2]), W * 4, A[3] - A[2], A[1] - A[0], ctypes.cast(pic.ctypes.data + (A[0] * W + A[2]) * 4, U), W * 4)
    _sum[H, W] = out
    return pic
