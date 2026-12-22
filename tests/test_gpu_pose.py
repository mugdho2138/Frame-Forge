"""Hardware path checks. Run with a GL 3.3 context available."""
import gc
import unittest
import numpy as np
from frameforge.core.engine import Renderer, T, V
from frameforge.core.cinematic import Film, Mesh


def actor():
    rows = np.zeros((6, 21), "f4")
    rows[:, :3] = [[-.5, 0, 0], [0, 0, 0], [-.25, .5, 0],
                   [0, 0, 0], [.5, 0, 0], [.25, .5, 0]]
    rows[:, 5] = 1
    rows[:, 6:10] = .5
    rows[3:, 10] = 2
    rows[3:, 13] = 1
    rows[:, 17] = 1
    return Mesh(rows, [[0, 1, 2], [3, 4, 5]], skin=True)


class PoseTest(unittest.TestCase):
    def test_pose_buffers(self):
        r = Renderer(160, 90)
        s = Film()
        s.cam = V(0, .2, 3), V(0, .2, 0), 45
        m = actor()
        mid = m.id
        for sign in (-1, 1):
            s.draw(m, T(sign * .55), bones=[T(), T(0, sign * .2, rz=sign * .2)])
        r.frame(s)
        c = r.cinema
        c._gpu_pose = False
        cpu = r.frame(s)
        def pose(i):
            return np.frombuffer(c.gpu[mid, i].read(), "f4")
        poses = [pose(0), pose(1)]
        self.assertFalse(np.array_equal(*poses))
        c._gpu_pose = True
        gpu = r.frame(s)
        self.assertIn((mid, "pose"), c.gpu)
        for i in range(2):
            np.testing.assert_allclose(poses[i], pose(i), atol=1e-6)
        np.testing.assert_allclose(np.frombuffer(cpu, "u1"), np.frombuffer(gpu, "u1"), atol=1)
        s.items.clear()
        del m
        gc.collect()
        r.frame(s)
        self.assertNotIn(mid, c.gpu)
        self.assertNotIn((mid, "pose"), c.gpu)
        self.assertNotIn((mid, 1), c.gpu)
