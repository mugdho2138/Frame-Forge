import unittest
from math import pi
import numpy as np
from frameforge.core.engine import T
from frameforge.physics.realism import (
    overhead,
    supported,
    size,
    fall,
    check_markers,
    bounds_y,
    balloon_net_lift,
)
from frameforge.quality.preflight import check_stage
from types import SimpleNamespace


class Reality(unittest.TestCase):
    def test_balcony(self):
        overhead(0, 6, 3.4, 0.5)
        with self.assertRaisesRegex(ValueError, "overhead clearance"):
            overhead(0, 3.5, 3.4, 0.5)
        with self.assertRaises(ValueError):
            overhead(0, 5, 4.9, 0.5)

    def test_scale_contact(self):
        supported(0.02, 0, 0.5)
        with self.assertRaises(ValueError):
            supported(0.2, 0, 0.5)
        size([0.1, 0.05, 0.01], [0.04, 0.02, 0.004], [0.12, 0.08, 0.015], 1)
        with self.assertRaises(ValueError):
            size([1, 1, 1], [0.04, 0.02, 0.004], [0.12, 0.08, 0.015], 1)

    def test_drop(self):
        np.testing.assert_allclose(
            fall([0, 2, 0], [0, 0, 0], 0.1), [0, 2 - 9.80665 * 0.005, 0]
        )
        self.assertAlmostEqual(fall([0, 2, 0], [0, 0, 0], 10)[1], 0)
        self.assertAlmostEqual(
            fall([0, 4, 0], [0, 0, 0], 0.1, 0.5)[1],
            2 * fall([0, 2, 0], [0, 0, 0], 0.1)[1],
        )

    def test_balloon_and_geometry(self):
        self.assertGreater(balloon_net_lift(0.02, 0.01), 0)
        self.assertLess(balloon_net_lift(0.02, 0.03), 0)
        np.testing.assert_allclose(
            bounds_y(T(0, 2, 0, 0, 0, pi / 2), [1, 2, 3]), [1.5, 2.5]
        )

    def test_scene_contract(self):
        contract = {
            "meters_per_unit": 0.5,
            "checks": [{"name": "awning", "kind": "overhead"}],
        }
        with self.assertRaisesRegex(ValueError, "missing physical marker"):
            check_stage(SimpleNamespace(), {"realism": contract})
        with self.assertRaisesRegex(ValueError, "awning"):
            check_stage(
                SimpleNamespace(physical={"awning": [0, 3.5, 3.4]}),
                {"realism": contract},
            )
        check_stage(
            SimpleNamespace(physical={"awning": [0, 6, 3.4]}), {"realism": contract}
        )
