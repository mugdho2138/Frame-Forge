import copy
import json
import unittest
from pathlib import Path

from frameforge.cinema.story import validate, report


class StoryTest(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads((Path(__file__).resolve().parents[1] /
                               "docs/examples/story-plan.json").read_text())
        self.manifest = dict(fps=30,
            shots=[dict(id=s["take"], frames=60) for s in self.plan["shots"]],
            edit=[dict(id=s["take"]) for s in self.plan["shots"]])

    def reject(self, message):
        with self.assertRaisesRegex(ValueError, message):
            validate(self.plan, self.manifest)

    def test_valid(self):
        self.assertEqual(validate(self.plan, self.manifest), [])
        self.assertIn("12.00s", report(self.plan))

    def test_missing_line(self):
        self.plan["script"] += " Another event."
        self.reject("complete locked script")

    def test_missing_visual(self):
        self.plan["shots"][2]["evidence"] = []
        self.reject("missing visual evidence")

    def test_visual_outside_cut(self):
        self.plan["shots"][2]["evidence"][0]["stop"] += 1
        self.reject("outside cut")

    def test_evidence_wrong_time(self):
        self.plan["cues"][2]["start"] = 180
        self.plan["cues"][2]["stop"] = 181
        self.reject("evidence misses narration")

    def test_continuity(self):
        self.plan["shots"][1]["enter"]["costume"] = "red coat"
        self.reject("unexplained continuity change")

    def test_same_hook(self):
        self.plan["shots"][1]["scene"] = self.plan["shots"][0]["scene"]
        self.reject("distinct staging")

    def test_missing_reality(self):
        self.plan["shots"][2]["research"] = []
        self.reject("document realism")

    def test_edit_reorder(self):
        self.manifest["edit"].reverse()
        self.reject("planned cuts differ")

    def test_speedup(self):
        self.manifest["edit"][3]["frames"] = 30
        self.reject("planned cuts differ")

    def test_reverse(self):
        self.manifest["edit"][3]["reverse"] = True
        self.reject("planned cuts differ")

    def test_trim(self):
        self.manifest["edit"][3].update(start=1, frames=60)
        self.reject("planned cuts differ")


if __name__ == "__main__":
    unittest.main()
