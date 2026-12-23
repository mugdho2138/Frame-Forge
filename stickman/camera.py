"""One camera that never cuts: calm moves, circles round a subject, and ways from one place into the next.

Three rules are built in. The camera moves all the time, but slowly. It circles what it looks at, so the subject stays still in
the picture while the world turns behind it. And it never cuts or fades: it goes to the next place through something that passes
close in front of it.
"""
from math import cos, radians, sin, tan
import numpy as np
from scipy.interpolate import PchipInterpolator

# What a viewer on a phone follows with ease. check.py measures every film against these.
CALM_TURN = 45.0  # degrees a second the view may turn
CALM_TRAVEL = 1.1  # share of the distance to the subject the camera may travel in a second

G = np.exp(-0.5 * np.linspace(-2, 2, 11) ** 2)
G /= G.sum()


def even(t, a, b, soft=0.3):
    """0 to 1 from second a to b at an even speed with soft ends. Its top speed is lower than any other ease of the same length."""
    u = float(np.clip((t - a) / (b - a), 0, 1))
    v = 1 / (1 - soft)
    if u < soft:
        return v * u * u / (2 * soft)
    return v * (u - soft / 2) if u < 1 - soft else 1 - v * (1 - u) ** 2 / (2 * soft)


def life(t, seed=0.0):
    """The small movement of a hand-held camera, so that no picture ever stands still."""
    return np.array([sin(0.9 * t + seed), 0.7 * sin(1.3 * t + 1 + seed), 0.4 * sin(0.7 * t + 2 + seed)])


class Path:
    """Fly through (second, eye, aim, lens). An aim may be a function of the second, such as a walking person."""

    def __init__(self, *keys, smooth=0.44, breath=1.0):
        self.keys, self.breath = sorted(keys, key=lambda k: k[0]), breath
        self.t = [float(k[0]) for k in self.keys]
        if len(self.t) < 2 or min(np.diff(self.t)) <= 0:
            raise ValueError("a camera needs two keys or more, each at its own second")
        self.off = np.linspace(-smooth / 2, smooth / 2, 11)
        self.tracks()

    def tracks(self):
        self.eye = PchipInterpolator(self.t, np.array([k[1] for k in self.keys], float))
        self.lens = PchipInterpolator(self.t, [float(k[3]) for k in self.keys])

    def aim(self, t):
        """Between two aims the weight glides, also when one of them moves."""
        i = int(np.clip(np.searchsorted(self.t, t, "right") - 1, 0, len(self.t) - 2))
        a, b = (k(t) if callable(k) else k for k in (self.keys[i][self.AIM], self.keys[i + 1][self.AIM]))
        k = float(np.clip((t - self.t[i]) / (self.t[i + 1] - self.t[i]), 0, 1))
        return np.asarray(a, float) + (np.asarray(b, float) - a) * (k * k * (3 - 2 * k))

    AIM = 2

    def one(self, t):
        return self.eye(t), self.aim(t), float(self.lens(t))

    def __call__(self, t):
        """(eye, aim, lens), averaged over a short moment, so that no key can be felt."""
        q = [self.one(float(np.clip(x, self.t[0], self.t[-1]))) for x in t + self.off]
        e, a, f = (sum(g * x[i] for g, x in zip(G, q)) for i in range(3))
        b = life(t) * 0.0016 * np.linalg.norm(a - e) * self.breath
        return tuple(e + b), tuple(a + 0.4 * b), float(f)


class Orbit(Path):
    """Circle what matters: (second, aim, distance, heading, height, lens), both angles in degrees.

    heading 0 looks along -Z and grows to the right hand of the subject; height 0 is level with it, 90 straight above. Give the
    first and the last heading of a long turn and None between them, and the turn keeps one even speed.
    """

    AIM = 1

    def tracks(self):
        ks, self.turns = self.keys, []
        named = [i for i, k in enumerate(ks) if k[3] is not None]
        if not named or named[0] != 0 or named[-1] != len(ks) - 1:
            raise ValueError("the first and the last key need a heading")
        self.turns = [(self.t[i], self.t[j], ks[i][3], ks[j][3]) for i, j in zip(named, named[1:])]
        self.far = PchipInterpolator(self.t, np.log([k[2] for k in ks]))  # nearing and leaving feel even in shares, not metres
        self.up = PchipInterpolator(self.t, [float(k[4]) for k in ks])
        self.lens = PchipInterpolator(self.t, [float(k[5]) for k in ks])

    def heading(self, t):
        for a, b, x, y in self.turns:
            if t <= b:
                return x + (y - x) * even(t, a, b)
        return self.turns[-1][3]

    def one(self, t):
        a, d, h, u = self.aim(t), float(np.exp(self.far(t))), radians(self.heading(t)), radians(float(self.up(t)))
        return a + d * np.array((sin(h) * cos(u), sin(u), cos(h) * cos(u))), a, float(self.lens(t))


class Take:
    """Several moves one after another as one camera: Take(first, second, ...). Each starts where the one before it is.

    They must overlap by 0.8 s or more; inside the overlap one becomes the other.
    """

    def __init__(self, *moves):
        self.moves = moves
        for a, b in zip(moves, moves[1:]):
            if a.t[-1] - b.t[0] < 0.8:
                raise ValueError(f"the moves around second {b.t[0]:g} overlap by less than 0.8 s")
        self.t = [moves[0].t[0], moves[-1].t[-1]]

    def __call__(self, t):
        out = self.moves[0](t)
        for a, b in zip(self.moves, self.moves[1:]):
            if t > b.t[0]:
                k = even(t, b.t[0], a.t[-1], 0.5)
                out = tuple(tuple(np.asarray(x) * (1 - k) + np.asarray(y) * k) if i < 2 else x * (1 - k) + y * k for i, (x, y) in enumerate(zip(out, b(t))))
        return out


def twin(view, here, there, turn=180.0):
    """A view of something standing at here, moved to the same thing standing at there: it keeps its spot and size in the picture.

    turn is how far the direction of the camera is turned, for a better background.
    """
    e, a, f = view
    c, s = cos(radians(turn)), sin(radians(turn))
    g = lambda p: tuple(np.asarray(there, float) + (lambda d: np.array((d[0] * c + d[2] * s, d[1], d[2] * c - d[0] * s)))(np.subtract(p, here)))
    return g(e), g(a), f


# ---- from one place into the next -------------------------------------------------------------------------------
PASS = 0.8  # seconds the thing needs to cross the picture; it fills the whole picture in the middle


def _skin(p, c):
    """A closed form through p[i, j] with a colour for each point. A glow below zero makes it look the same by day and by night."""
    from stickman.geom import Shape

    s, (n, m, _) = Shape(), p.shape
    i, j = (x.ravel() for x in np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij"))
    q = i * m + j
    f = np.concatenate([np.stack([q, q + m, q + m + 1], 1), np.stack([q, q + m + 1, q + 1], 1)])
    f = np.concatenate([f, f[:, ::-1]])
    s.add(p, np.tile((0.0, 0.0, 1.0), (n * m, 1)), np.zeros((n * m, 2)), f, np.full(3, 0.02), glow=-1.0)
    v = s.v[-1]
    v[:, 8:11] = c.reshape(-1, 3)
    return s.done()


def _trunk():
    """Bark: long uneven ridges, lighter where they stand out."""
    r = np.random.default_rng(5)
    a, y = np.linspace(-np.pi / 2, np.pi / 2, 90), np.linspace(-1.6, 1.6, 60)
    A, Y = np.meshgrid(a, y)
    w = sum(np.sin(k * A * 2 + 1.7 * np.sin(Y * h + s) + s) / n for n, (k, h, s) in enumerate(zip((7, 13, 23, 37), (1.1, 2.3, 3.1, 5.3), r.uniform(0, 6, 4)), 1)) / 2
    R = 0.34 * (1 + 0.05 * w)
    tone = 0.050 * (0.55 + 0.45 * w) * (0.35 + 0.65 * np.cos(A)) + 0.012
    return _skin(np.stack([R * np.sin(A), Y, R * np.cos(A)], -1), tone[..., None] * (1.0, 0.72, 0.50))


def _wall():
    """The plastered end of a wall, darker to its edges and uneven like real plaster."""
    X, Y = np.meshgrid(np.linspace(-0.36, 0.36, 60), np.linspace(-1.6, 1.6, 200))
    w = sum(np.sin(X * a + s) * np.sin(Y * b + 2 * s) for a, b, s in ((9, 4, 1), (23, 11, 2), (41, 29, 4))) / 3
    edge = np.clip((0.36 - np.abs(X)) / 0.05, 0.25, 1)
    return _skin(np.stack([X, Y, 0 * X], -1), (0.075 * edge * (0.85 + 0.30 * w))[..., None] * (1.0, 0.84, 0.66))


MADE = {}


def passing(cam, t, at, kind="trunk", way=1):
    """A near, dark thing that crosses the picture around second at: an item for Frame.items, or None.

    The engine adds it by itself where a film changes its place (LEGS). Both places show the same thing in the same spot while it
    fills the picture, so the change of place cannot be seen. way 1 lets it pass from right to left, as if the camera moved right.
    """
    u = (t - at) / PASS
    if abs(u) > 0.5:
        return None
    if kind not in MADE:
        MADE[kind] = dict(trunk=_trunk, wall=_wall)[kind]()
        MADE[kind].shy = True  # it throws no shadow into the place
    from stickman.render import look

    m = np.linalg.inv(look(cam[0], cam[1]))
    z = 1.0
    half = z * tan(radians(cam[2]) / 2)  # half the height of the picture where the thing passes
    size = half / 0.38
    place = np.eye(4)
    place[:3, :3] *= size
    place[:3, 3] = (-way * u * 2 * (0.5625 * half + 0.50 * size), 0, -z - 0.34 * size)
    return MADE[kind], m @ place, (1, 1, 1)
