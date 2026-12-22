import unittest
import numpy as np
from frameforge.core.cinematic import Mesh, split, _shadow_hits


def surface(n=2000):
    rng = np.random.default_rng(27)
    rows = np.zeros((3*n, 13), dtype="f4")
    rows[:, :3] = rng.random((3*n, 3)) + rng.integers(-7, 7, (n, 3)).repeat(3, axis=0)
    rows[:, 10] = rng.integers(0, 3, 3*n)
    return Mesh(rows, np.arange(3*n).reshape(-1, 3))


class RenderBounds(unittest.TestCase):
    def test_coverage_switching(self):
        mesh = surface()
        for kind, thin in mesh.thin.items():
            for keep in (0.995, 0.93, 0, 1, 0.995):
                for width in (0, 0.2, -thin[5], 10):
                    floor = min(len(thin), np.searchsorted(mesh.cover[kind], keep) + 1)
                    expected = max(floor, np.searchsorted(thin, -width, side="right"))
                    self.assertEqual(expected, mesh.upto(kind, width, keep))

    def test_partition(self):
        mesh = surface()
        pieces = split(mesh)
        source = mesh.rows[mesh.tris]
        keys = np.floor(source[:, :, :3].mean(1) / 2.5).astype(int)
        unique = np.unique(keys, axis=0)
        self.assertEqual(len(unique), len(pieces))
        for key, part in zip(unique, pieces):
            np.testing.assert_array_equal(part.rows[part.tris], source[(keys == key).all(1)])

    def test_shadow_depth_and_edges(self):
        light = np.diag([1/4, 1/4, 1/90, 1])
        light[0, 3] = -0.5
        centers = np.array([[2, 0, 30], [7, 0, 0], [7.1, 0, 0], [2, 0, -92], [2, -5, 0]])
        np.testing.assert_array_equal(_shadow_hits(centers, np.ones(5), light),
                                      [True, True, False, False, True])
