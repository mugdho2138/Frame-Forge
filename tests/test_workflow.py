"""Regression checks for the assistant workflow."""

import json
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
from unittest import TestCase
from frameforge.pipeline.workflow import deliver, validate, sources


class Workflow(TestCase):
    def test_project(self):
        self.assertEqual(
            validate(json.loads(Path("lightkeeper.json").read_text()), 48), 480
        )
        p = json.loads(Path("example.json").read_text())
        p["edit"][0]["stop"] = 400
        with self.assertRaises(ValueError):
            validate(p, 30)
        self.assertIn("frameforge/characters/actor.py", sources("firefly.py"))

    @patch("frameforge.pipeline.workflow.inspect_clip", return_value=(70, 1080, 1920, 30))
    def test_export(self, probe):
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            output = base / "v.mp4"
            p = json.loads(Path("example.json").read_text())
            calls = []

            def build(file):
                calls.append(1)
                file.write_bytes(b"export")

            def run():
                deliver(p, output, base, 540, 30, False, build)

            run()
            run()
            self.assertEqual(len(calls), 1)
            output.write_bytes(b"bad")
            run()
            self.assertEqual(len(calls), 2)
            p["edit"][1]["reverse"] = False
            probe.return_value = (3, 1080, 1920, 30)
            with self.assertRaises(ValueError):
                run()
            self.assertEqual(output.read_bytes(), b"export")
