import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from frameforge.cinema.story import validate, check_file
from frameforge.cinema.editorial import subtitles


class EditorialTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "plan.json"
        source = Path(__file__).resolve().parents[1] / "docs/examples/story-plan.json"
        self.p = json.loads(source.read_text(encoding="utf8"))
        self.p["format"] = "longform"
        self.p["require_approval"] = True
        self.p["beats"] = [dict(id="landing", cause="event3", action="event4", reaction="event5")]

    def save(self):
        self.path.write_text(json.dumps(self.p), encoding="utf8")

    def test_no_silent_rewrite(self):
        self.save()
        with self.assertRaisesRegex(ValueError, "Missing approved"):
            check_file(self.path)
        check_file(self.path, freeze=True)
        with self.assertRaisesRegex(ValueError, "already exists"):
            check_file(self.path, freeze=True)
        self.p["script"] = self.p["script"].replace("street", "road")
        for cue in self.p["cues"]:
            cue["text"] = cue["text"].replace("street", "road")
        self.save()
        with self.assertRaisesRegex(ValueError, "Approved plan changed"):
            check_file(self.path)

    def test_visual_repair_and_caption_export(self):
        self.save()
        check_file(self.path, freeze=True)
        self.p["shots"][2]["camera"] = "insert on the water"
        self.p["cues"][0]["captions"] = [
            dict(start=0, stop=32, text="The street vanished"),
            dict(start=32, stop=60, text="under water.")]
        self.save()
        target = self.path.with_suffix(".srt")
        check_file(self.path, srt=target)
        self.assertIn("00:00:01,067", target.read_text(encoding="utf8"))
        with self.assertRaisesRegex(ValueError, "new .srt"):
            check_file(self.path, srt=target)

    def test_timing_drift(self):
        self.save()
        check_file(self.path, freeze=True)
        self.p["cues"][0]["stop"] -= 1
        self.save()
        with self.assertRaisesRegex(ValueError, "dialogue"):
            check_file(self.path)

    def test_reaction_before_action(self):
        self.p["beats"][0]["reaction"] = "event2"
        with self.assertRaisesRegex(ValueError, "order"):
            validate(self.p)

    def test_invalid_subtitles(self):
        cue = self.p["cues"][0]
        cue["captions"] = [dict(start=0, stop=61, text=cue["text"])]
        with self.assertRaisesRegex(ValueError, "timing"):
            subtitles(self.p)
        cue["captions"][0].update(stop=60, text="A rewritten line.")
        with self.assertRaisesRegex(ValueError, "differs"):
            subtitles(self.p)
        del cue["captions"]
        cue["text"] = "word " * 20
        with self.assertRaisesRegex(ValueError, "split"):
            subtitles(self.p)
