import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import numpy as np
from frameforge.editor.cutroom import Edit, bake
from frameforge.physics.crystal import fracture
from frameforge.core.engine import Stage, I


class Production(unittest.TestCase):
    def test_glass_stays_put(self):
        a, b = Stage(), Stage()
        fracture(a, I, 1, 1)
        fracture(b, I, 1, 4)
        self.assertTrue(0 < len(a.data) < len(b.data))
        np.testing.assert_array_equal(a.data, b.data[:len(a.data)])

    def test_reverse(self):
        e = Edit("shot", 2, 12, 16, True)
        x = e.indices()
        self.assertEqual((x[0], x[-1]), (11, 2))
        self.assertTrue(np.all(np.diff(x) < 0))
        samples = e.audio(np.arange(120), 600, 60)
        self.assertEqual(len(samples), 160)
        self.assertTrue(np.all(np.diff(samples) <= 0))
        self.assertGreater(samples[0], samples[-1])

    def test_bad_edits(self):
        for stop, size in [(1, 10), (500, 60), (5, 1)]:
            with self.assertRaises(ValueError):
                Edit("shot", 0, stop, size, True).indices()

    @patch("frameforge.editor.cutroom.inspect_clip", return_value=(30, 270, 480, 30))
    def test_reuse(self, probe):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "scene.py"
            renders = []
            def recheck(value):
                path.write_text(value)
                return bake(tmp, "test", [path], dict(frames=30, width=270,
                            height=480, fps=30), renders.append)
            original = recheck("a")
            self.assertEqual(original, recheck("a"))
            self.assertNotEqual(original, recheck("b"))
            self.assertEqual(len(renders), 2)
