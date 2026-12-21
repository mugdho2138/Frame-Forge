"""The hero model builds, and the logo scene and night palette render."""

import unittest

import numpy as np

from frameforge.core.cinematic import DAY, NIGHT, Film
from frameforge.core.engine import Renderer
from frameforge.examples import voxfinch_logo


class Voxfinch(unittest.TestCase):
    def test_logo_and_sky(self):
        self.assertEqual(Film().sky, DAY)
        r = Renderer(96, 96)
        scene = voxfinch_logo.scene()
        day = np.frombuffer(r.frame(scene), np.uint8).astype(int)
        self.assertGreater(day.std(), 20)
        scene.sky = NIGHT
        night = np.frombuffer(r.frame(scene), np.uint8).astype(int)
        self.assertLess(night.mean(), day.mean())


if __name__ == "__main__":
    unittest.main()
