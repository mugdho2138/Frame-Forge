"""Run with python -m unittest test_direction."""

import unittest
from math import pi
from frameforge.cinema.direction import Beat, Direction, hinge, rewind, separate
from frameforge.core.engine import I, T, V, Stage
from frameforge.environment.streets import city, truck
import numpy as np


class Blocking(unittest.TestCase):
    def test_swept_lid(self):
        # The prop is clear at both endpoints but intersects halfway.
        head = (T(0, 0.69, 0.69), (0.22, 0.23, 0.2))

        def lid(a):
            return hinge(I, a, 1)[0], (0.8, 1, 0.08)

        self.assertTrue(separate(head, lid(0)))
        self.assertTrue(separate(head, lid(pi / 2)))
        with self.assertRaisesRegex(ValueError, "collision"):
            Direction().check(
                "open", 0.5, self.cam(), clear=[("head/lid", head, lid(pi / 4))]
            )
        for a in np.linspace(0, pi / 2, 121):
            m, grip = hinge(T(1, 0, 0), a, 1)
            self.assertTrue(separate(head, (m, (0.8, 1, 0.08))))
            self.assertAlmostEqual(np.linalg.norm(grip - V(1, 0, 0)), 0.92)

    def test_clock(self):
        times = np.linspace(0, 3.25, 196)
        sim = np.array([rewind(t, 0, 3.25, 4, 1) for t in times])
        self.assertAlmostEqual(sim[0], 4)
        self.assertAlmostEqual(sim[-1], 1)
        self.assertTrue(np.all(np.diff(sim) <= 0))
        self.assertLess(max(abs(np.diff(sim))) * 60, 1.75)
        with self.assertRaises(ValueError):
            rewind(0, 0, 0.8, 8, 1)

    def cam(self):
        return V(0, 0, 4), V(0, 0, 0), 45

    def test_camera(self):
        for error, cam in [
            ("pan", (V(0, 0, 4), V(2, 0, 0), 45)),
            ("zoom", (*self.cam()[:2], 55)),
            ("dolly", (V(0, 0, 1), V(0, 0, 0), 45)),
        ]:
            d = Direction()
            d.check("room", 0, self.cam())
            with self.assertRaisesRegex(ValueError, error):
                d.check("room", 1 / 60, cam)
            d.check("insert", 1 / 60, cam)

    def test_marks(self):
        with self.assertRaisesRegex(ValueError, "off screen"):
            Direction().check(
                "hand", 0, self.cam(), subjects=[("prop", V(1.5, 0.1, 0.2), 0.1)]
            )
        with self.assertRaisesRegex(ValueError, "lost contact"):
            Direction().check(
                "hand",
                0,
                self.cam(),
                contacts=[("grasp", V(0, 0, 0), V(0, 0.3, 0), 0.04)],
            )
        with self.assertRaises(ValueError):
            Beat("missing", 1, 0.1, 2, 4).validate()
        Beat("catch", 0, 0.5, 1, 2).validate()

    def test_street(self):
        s = Stage()
        truck(s, I, 1, 0, 0.31)
        self.assertGreater(len(s.data), 100)
        self.assertTrue(np.isfinite(city().rows).all())

    def test_return_to_mark(self):
        from frameforge.cinema.direction import Continuity

        marks = Continuity()
        p = V(1, 2, 3)
        marks.match("start", positions={"wheel": p}, states={"grip": "left"})
        marks.match("start", positions={"wheel": p + 0.001}, states={"grip": "left"})
        with self.assertRaisesRegex(ValueError, "grip"):
            marks.match("start", positions={"wheel": p}, states={"grip": "right"})
        p[0] = 5
        with self.assertRaisesRegex(ValueError, "wheel"):
            marks.match("start", positions={"wheel": p}, states={"grip": "left"})
