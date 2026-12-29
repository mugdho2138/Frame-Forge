"""The live engine: a clean camera plan passes, every plan broken on purpose is caught, bodies keep their weight, props stand where they should."""
import unittest
from dataclasses import replace
from pathlib import Path

import numpy as np

from stickman.live import act, people, props
from stickman.live.fly import Plan, Stop
from stickman.live.scene import Place

CAST = Path(__file__).parents[1] / "stickman/breakwit/videos/video-2/code"
FONT = str(CAST / "fonts/ArchivoBlack-Regular.ttf")
A = Stop((0, 1, 1), 3.6, at=(0, .15), leave=3.0)
B = Stop((3, 1, -2), 3.4, at=(0, .15), go=1.05, dive=.1)


def says(stops, end=7.0, **k):
    return " | ".join(Plan(stops, end).problems(fps=60, **k))


class Camera(unittest.TestCase):
    def test_clean_plan_has_no_problems(self):
        self.assertEqual(says([A, B], words=[(.4, "one"), (4.3, "two")]), "")

    def test_move_too_long(self):
        self.assertIn("a move of 2.50 s", says([A, replace(B, go=2.5)]))

    def test_stand_too_short(self):
        self.assertIn("stands only", says([replace(A, leave=.6), B]))

    def test_drift(self):
        self.assertIn("while it should stand", says([replace(A, push=.9), B]))

    def test_walking_along_with_somebody_is_not_drift(self):
        self.assertNotIn("should stand", says([replace(A, on=lambda t: (t, 1, 1), push=.012), replace(B, on=(6, 1, -2))]))

    def test_turning_back(self):
        self.assertIn("turns round", says([A, replace(B, over=(-9, 0, 0))]))

    def test_words_during_a_move(self):
        self.assertIn("still on its way", says([A, B], words=[(3.4, "too early")]))

    def test_subject_out_of_the_picture(self):
        self.assertIn("out of the picture", says([replace(A, at=(.4, 0)), B]))

    def test_subject_under_the_words(self):
        self.assertIn("lies under the words", says([replace(A, at=(0, -.30)), B]))

    def test_body_cut_off_and_words_over_legs(self):
        near = replace(A, on=(0, 1, 1.4), high=2.2, at=(0, .3))
        self.assertIn("cut off at the head", says([near, B], bodies=lambda t: [("Sable", (0, 1, .1), 1.75)]))
        self.assertIn("over the legs", says([A, B], words=[(.4, "one")], bodies=lambda t: [("Sable", (0, 1, -.35), 1.75)]))

    def test_wall_in_the_way(self):
        def room(wall):
            p = Place()
            p.mat("m", (.5, .5, .5))
            p.B(-5, 2, -5, 5, 2.2, 5, "m", 0)
            if wall:
                p.B(-1, -.5, -1, 1, -.4, 3, "m", 0)
            return p
        self.assertNotIn("hides", says([A, B], place=room(False)))
        self.assertIn("hides", says([A, B], place=room(True)))


class Body(unittest.TestCase):
    def setUp(self):
        try:
            people.library(str(CAST))
        except (ImportError, OSError) as e:
            self.skipTest(f"the character library is not here: {e}")
        from stickman.sable.poses import POSES
        idle = POSES["standing"]["idle"]
        self.a = replace(idle, lean=(0, 0), lf=(-.13, .04, 0))
        self.b = replace(idle, lean=(20, 0), lf=(-.33, .04, 0))
        self.P = act.Posed([(0, self.a), (1, self.b)], end=4, much=0)

    def test_winds_up_overshoots_and_settles(self):
        X = self.P.F["lean"][:, 0]
        self.assertLess(X.min(), -.3)
        self.assertGreater(X.max(), 20.3)
        self.assertAlmostEqual(X[-1], 20, delta=.2)

    def test_foot_stands_or_steps(self):
        F = self.P.F["lf"]
        moving = np.abs(np.diff(F[:, 0])) > 1e-5
        self.assertTrue((F[1:-1, 1][moving[1:] & moving[:-1]] > .04).all())
        self.assertTrue(np.allclose(F[self.P.T < 1], F[0]))


class Props(unittest.TestCase):
    def place(self):
        p = Place()
        return p, props.Atlas(p, FONT)

    def test_lockers_are_numbered_on_and_leave_room_for_the_door(self):
        p, a = self.place()
        self.assertEqual(props.deposit_boxes(p, a, 0, 0, 3, 4, 3.0, first=1), 13)
        q, b = self.place()
        self.assertLess(props.deposit_boxes(q, b, 0, 0, 3, 4, 3.0, skip=lambda x, z: x > .5), 13)
        self.assertTrue(any(k.startswith("12|") for k in a.at))

    def test_ingot_is_narrower_at_the_top_and_faces_out(self):
        p, a = self.place()
        p.mat("g", (1, .7, .2))
        n = len(p.charts)
        p.ingot((1, 2, 3), (.27, .10, .06), "g", taper=.012)
        C = p.charts[n:]
        self.assertEqual(len(C), 6)
        V = np.concatenate([np.asarray(c.P).reshape(-1, 3) for c in C])
        low, top = V[V[:, 2] < 3.001], V[V[:, 2] > 3.059]
        self.assertGreater(np.ptp(low[:, 0]), np.ptp(top[:, 0]) + .02)
        for c in C:
            self.assertGreater(float((np.asarray(c.P).reshape(-1, 3).mean(0) - (1, 2, 3.03)) @ np.asarray(c.N).reshape(-1, 3)[0]), 0)

    def test_full_sheet_is_refused(self):
        p = Place()
        a = props.Atlas(p, FONT, size=128)
        with self.assertRaises(ValueError):
            for k in range(40):
                a.text(str(k))


if __name__ == "__main__":
    unittest.main()
