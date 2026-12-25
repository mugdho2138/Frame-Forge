import unittest
import numpy as np
from blockstory import kit, lantern_town as film


class BlockStory(unittest.TestCase):
    def test_every_shot_builds_with_known_drawings(self):
        for a, b in zip(film.CUTS, film.CUTS[1:]):
            for t in (a, (a + b) / 2, b - .01):
                s = kit.at(film, t)
                self.assertGreater(len(s.P), 50)
                self.assertTrue(np.isfinite(np.concatenate([p[0].ravel() for p in s.P])).all())
        self.assertLessEqual(len(kit.FACES), 64)

    def test_words_are_in_order_and_inside_the_film(self):
        t = [a for a, _ in film.WORDS]
        self.assertEqual(t, sorted(t))
        self.assertLess(t[-1], film.DUR)
        self.assertEqual(len(film.SHOTS), len(film.CUTS) - 1)
        self.assertEqual(len(film.PLACES), len(film.SHOTS))

    def test_flame_goes_out(self):
        light = lambda t: len(kit.at(film, t).flames)
        self.assertEqual((light(3.1), light(4.0)), (1, 0))
