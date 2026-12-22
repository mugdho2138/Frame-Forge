"""Film kit: camera, acting and character helpers shared by cinematic films."""
from functools import lru_cache
import numpy as np
from math import sin
from frameforge.core.engine import V, T, E, Stage, unit
from frameforge.core.cinematic import Film
from frameforge.characters import cast
from frameforge.characters.profiles import CAST

K = 0.37  # voxel units to metres: Milo stands 1.20 m


def mix(a, b, u):
    return {k: a[k] + (b[k] - a[k]) * u for k in a}


FACES = {n: cast.preset(n) for n in ("Curious", "Concerned", "Surprised", "Amused", "Delighted", "Proud", "Afraid", "Relieved")}
FACES["Beam"] = dict(FACES["Proud"], roll=0, yaw=0, gx=0, gy=0, smile=.072, gap=.09)
FACES["Gasp"] = dict(FACES["Surprised"], gap=.17, eyes=1.38, brow=.075)
FACES["Oof"] = dict(FACES["Concerned"], eyes=.95, roll=.05, gx=0, gy=0, smile=-.05, gap=.03)
FACES["Laugh"] = dict(FACES["Delighted"], roll=0, gap=.15)


def acting(t, *rows, who="milo", **kw):
    """rows of (time, face); quick, eased changes with small overshoot in the brows."""
    a = FACES[rows[0][1]]
    for (t0, _), (t1, n) in zip(rows, rows[1:]):
        a = mix(a, FACES[n], E(t, t1, t1 + .20))
    a = dict(a)
    a.update(kw)
    a["blinks"] = kw.get("blinks", (.7, 2.9, 5.1))
    a["look"] = CAST[who]
    return a


@lru_cache(maxsize=32)
def _iris_mesh(look):
    """Convert the legacy triangle packet to a reusable head-local mesh."""
    from frameforge.characters.iris_face import sculpt
    from frameforge.core.modeling import Build, VOX
    stage = Stage()
    sculpt(stage, np.eye(4), look)
    points = np.array(stage.data)[:, :12].reshape(-1, 3, 4)[:, :, :3]
    normals = np.cross(points[:, 1] - points[:, 0], points[:, 2] - points[:, 0])
    return Build().add(points, np.repeat(normals, 3, axis=0),
                       np.arange(points.size // 3).reshape(-1, 3),
                       look.skin, kind=VOX).mesh()


def actor(s, p, yaw, t, face, hands=None, **kw):
    """Draw a voxel character in metres; face comes from acting(). hands maps side to a world grip point. Returns the root matrix."""
    M = T(*p, 0, yaw) @ np.diag([K, K, K, 1.0])
    inv = np.linalg.inv(M @ np.diag([face["look"].height] * 3 + [1]))
    if hands:
        kw["reach"] = {k: (inv @ np.append(h, 1))[:3] for k, h in hands.items()}
    q = Stage()
    q.heads = []
    cast.person(q, t, (0, 0, 0), 0, mood=face, **kw)
    d = np.array(q.data)
    if face["look"].face_model == "iris" and getattr(s, "cinematic", False):
        # Legacy triangles store three positions, not a box transform.
        d = d[d[:, 12] >= 0]
        s.draw(_iris_mesh(face["look"]), M @ q.heads[0])
    A = np.tile(np.eye(4), (len(d), 1, 1))
    A[:, :3] = d[:, :12].reshape(-1, 3, 4)
    d[:, :12] = (M @ A)[:, :3].reshape(-1, 12)
    s.data += list(d)
    s.head = M @ q.heads[0]
    return M


def film(t, eye, tgt, fov, focus=None, ap=.006, sh=None, shake=1.0, **kw):
    s = Film()
    s.t = t + kw.pop("clock", 0.0)
    e, g = np.array(eye, float), np.array(tgt, float)
    d = np.linalg.norm(g - e)
    k = .0022 * d * shake
    n = lambda a: sin(a * 1.31 + .4) * .6 + sin(a * 2.17 + 1.9) * .4
    g = g + V(n(t), n(t + 9), 0) * k
    s.cam = (e, g, fov, d if focus is None else focus)
    s.aperture = ap
    s.shadow = sh or (V(*tgt), 4.0)
    for a, b in kw.items():
        setattr(s, a, b)
    return s


breeze = lambda k=1.0: (lambda t, c: V(.55 + .3 * sin(t * 1.3) + .18 * sin(t * 2.9 + 1), .05 * sin(t * 2.1), .22 * sin(t * .9 + .5)) * k)

