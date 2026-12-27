"""Sable moved by recordings of real people (the CMU motion capture clips in cinema/moves).

    J = real.joints("walk", frame, travelled=False)     # joints in metres, ready for sable.svg(pose, J)
"""
from functools import lru_cache
import numpy as np
from stickman.cinema.motion import clip, smooth, I
from stickman.sable.bones import Pose, THIGH, SHIN, ANKLE


@lru_cache(32)
def _take(name):
    P = clip(name)
    lat = P[:, I["LeftUpLeg"]] - P[:, I["RightUpLeg"]]                       # towards his left: our right when he faces us
    fw = np.cross(lat, [0, 1, 0]); fw[:, 1] = 0
    go = P[-1, 0] - P[0, 0]; go[1] = 0
    h = go / np.linalg.norm(go) if np.linalg.norm(go) > .8 else fw.mean(0) / np.linalg.norm(fw.mean(0))
    x = np.cross([0, 1, 0], h)                                               # one fixed camera for the whole clip
    leg = np.median(np.linalg.norm(P[:, I["LeftUpLeg"]] - P[:, I["LeftLeg"]], axis=1) + np.linalg.norm(P[:, I["LeftLeg"]] - P[:, I["LeftFoot"]], axis=1))
    k = (THIGH + SHIN) / leg
    floor = np.percentile(np.r_[P[:, I["LeftFoot"], 1], P[:, I["RightFoot"], 1]], 8)
    Q = np.stack([P @ x * k, (P[..., 1] - floor) * k + ANKLE, P @ h * k], -1)
    return Q, len(Q)


def frames(name): return _take(name)[1]


def joints(name, i, travelled=False):
    Q, n = _take(name); i = i % n
    q = Q[i].copy()
    if not travelled:
        c = smooth(Q[:, I["Hips"]][:, [0, 2]], 6)[i]; q[:, 0] -= c[0]; q[:, 2] -= c[1]
    g = lambda k: q[I[k]]
    J = dict(hips=(g("LeftUpLeg") + g("RightUpLeg")) / 2, mid=g("Spine1"), neck=g("Neck1"), face=(0, 0, 0))
    J["head"] = J["neck"] + (g("HeadEnd") - J["neck"]) / max(np.linalg.norm(g("HeadEnd") - J["neck"]), 1e-6) * .19
    for s, m in (("l", "Right"), ("r", "Left")):                              # "l" is the limb on the left of the picture
        J[s + "sh"], J[s + "el"], J[s + "wr"] = g(m + "Arm"), g(m + "ForeArm"), g(m + "Hand")
        d = g(m + "FingerBase") - g(m + "Hand"); J[s + "hand"] = d / max(np.linalg.norm(d), 1e-6)
        J[s + "hip"], J[s + "knee"], J[s + "ankle"] = g(m + "UpLeg"), g(m + "Leg"), g(m + "Foot")
    return J
