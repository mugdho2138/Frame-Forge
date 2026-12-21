"""Package and legacy manifest compatibility."""
import unittest
from frameforge.paths import ROOT,dependency,load_scene
from frameforge.pipeline.workflow import sources
from frameforge.core.engine import Stage

class Layout(unittest.TestCase):
    def test_legacy_scene(self):
        self.assertIs(load_scene("cue_demo"),load_scene("frameforge.examples.cue_demo"))
        self.assertIsInstance(load_scene("cue_demo").scene(0),Stage)
        self.assertTrue(dependency("box.vert").is_file())
        self.assertIn("frameforge/characters/actor.py",sources("firefly.py"))

    def test_legacy_import(self):
        import importlib
        load_scene("cue_demo")
        self.assertIs(importlib.import_module("engine").Stage,Stage)
        self.assertEqual(dependency("engine.py"),ROOT/"frameforge/core/engine.py")
