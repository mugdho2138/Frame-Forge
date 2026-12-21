import unittest
import numpy as np
from frameforge.core.engine import V
from frameforge.characters import dog
from frameforge.environment import aircraft
from frameforge.physics.tether import Tether


class CinematicTests(unittest.TestCase):
    def test_planted_paws_do_not_slide(self):
        for gait, stride, key in ((dog.trot, 0.82, ("f", -1)), (dog.gallop, 2.35, ("h", 1))):
            world = []
            for u in (0.02, 0.05, 0.08):
                *_, tip = dog.pose(**gait(u * stride)[0])
                world.append(tip[key][2] + u * stride)
            self.assertLess(np.ptp(world), 0.012)

    def test_bank_matches_turn(self):
        r, v = 500.0, 50.0
        path = lambda t: V(r * (1 - np.cos(v * t / r)), 100, r * np.sin(v * t / r))
        _, bank, speed = aircraft.coordinated(path, 1.0)
        self.assertAlmostEqual(np.tan(bank), v * v / r / 9.80665, delta=0.01)
        self.assertAlmostEqual(speed, v, delta=0.1)

    def test_string_stays_in_hand_then_balloon_rises(self):
        hand = V(0, 1, 0)
        s = Tether(lambda t: hand if t < 0.5 else None, lambda t, c: V(0.2, 0, 0), lambda t: 0.5, 1.5)
        self.assertLess(np.linalg.norm(s.point(0.3, 0.5) - hand), 0.02)
        self.assertGreater(s.at(1.4)[0][1, 3], s.at(0.5)[0][1, 3] + 0.5)

    def test_coat_mesh_is_grounded(self):
        rows = dog.model().rows
        self.assertAlmostEqual(float(rows[:, 1].min()), 0, delta=0.006)
        self.assertTrue(np.allclose(rows[:, 17:21].sum(1), 1, atol=1e-4))


if __name__ == "__main__":
    unittest.main()
