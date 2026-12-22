import unittest
import numpy as np
from frameforge.cinema.flow import Move


class FollowTests(unittest.TestCase):
    def move(self, subject, **kwargs):
        return Move((0, (0, 0, 4), None, 45), (1, (0, 0, 4), None, 45),
                    subject=subject, breath=0, **kwargs)

    def test_no_out_of_shot_samples(self):
        times = []
        def subject(t):
            times.append(t)
            return (t, 0, 0)
        self.move(subject)
        self.assertEqual((min(times), max(times)), (0, 1))

    def test_small_lag_and_zero(self):
        for lag in (0, .001, .01, .18):
            for fps in (30, 60, 120):
                move = self.move(lambda t: (t, 0, 0), lag=lag, fps=fps)
                actual = move.camera(.5)[1][0]
                expected = .5 if not lag else .5 - lag + (.5 + lag) * np.exp(-1 / lag)
                self.assertAlmostEqual(actual, expected, places=7)

    def test_invalid_settings(self):
        for args in (dict(fps=0), dict(lag=-1)):
            with self.assertRaises(ValueError):
                self.move(lambda t: (t, 0, 0), **args)
