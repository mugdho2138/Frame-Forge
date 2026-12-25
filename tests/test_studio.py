"""The way every assistant goes, from an empty folder to a finished film, with two different films."""
import json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Way(unittest.TestCase):
    def setUp(s): s.t = tempfile.TemporaryDirectory(); s.d = Path(s.t.name)
    def tearDown(s): s.t.cleanup()
    def go(s, *a, good=True):
        r = subprocess.run([sys.executable, "studio.py", *a], cwd=ROOT, env={**os.environ, "FRAMEFORGE_FILMS": str(s.d)}, capture_output=True, text=True, encoding="utf-8"); s.assertEqual(r.returncode == 0, good, r.stdout + r.stderr[-1500:]); s.assertIn("NEXT:", r.stdout); return r.stdout

    def test_a_new_film_goes_all_the_way(s):
        s.go("new", "one"); s.assertIn("PLAN good", s.go("plan", "one")); s.go("check", "one"); s.go("look", "one", "1", "5"); s.assertTrue((s.d / "one/look.jpg").exists())
        s.go("approve", "one", good=False); s.go("render", "one", good=False)            # nobody has seen it
        s.go("preview", "one"); s.go("render", "one", good=False); s.go("approve", "one"); out = s.go("render", "one", "--slow", "--size", "90x160", "--fps", "4", "--workers", "2"); s.assertIn("RENDERED", out); s.assertTrue((s.d / "one/one.mp4").exists()); s.assertIn("NEXT: finished", s.go("status", "one"))
        f = s.d / "one/film.py"; f.write_text(f.read_text(encoding="utf-8") + "\n# changed\n", encoding="utf-8"); s.go("render", "one", good=False)   # a change asks for a new yes

    def test_another_film_sitting_a_phone_a_run(s):
        s.go("new", "late", "--shape", "16:9"); [shutil.copy(ROOT / "tests/data/late" / f, s.d / "late" / f) for f in ("film.py", "plan.py")]; s.go("plan", "late"); s.go("check", "late"); s.go("look", "late", "1.7", "8.8")

    def test_mistakes_are_said_in_plain_words(s):
        s.go("new", "two"); p = s.d / "two/film.py"; t = p.read_text(encoding="utf-8"); p.write_text(t.replace('@M.thing("coin")', '@M.thing("money")'), encoding="utf-8"); s.go("plan", "two")
        r = subprocess.run([sys.executable, "studio.py", "check", "two"], cwd=ROOT, env={**os.environ, "FRAMEFORGE_FILMS": str(s.d)}, capture_output=True, text=True, encoding="utf-8"); s.assertNotEqual(r.returncode, 0); s.assertIn("nobody built “coin”", r.stdout + r.stderr)
        s.assertIn("there is no film", s.go("check", "nothing", good=False))

    def test_the_other_styles_begin_as_well(s):
        for k in ("ink", "block"): s.assertIn("NEXT:", s.go("new", k + "_film", "--style", k))


class Pages(unittest.TestCase):
    def test_every_link_of_the_guides_leads_somewhere(s):
        import re
        for f in ("README.md", "AGENTS.md", "docs/README.md", "docs/RENDER.md", "docs/HOUSE_RULES.md", "stickman/cinema/DIRECTOR.md", "stickman/cinema/KIT.md", ".github/copilot-instructions.md", ".github/prompts/make-film.prompt.md", ".cursor/rules/frameforge.mdc"):
            for l in re.findall(r"\]\(([^)#?\s]+)", (ROOT / f).read_text(encoding="utf-8")):
                if "://" not in l and not l.startswith("docs/media") and not l.startswith("films") and not l.startswith("../../films"): s.assertTrue(((ROOT / f).parent / l).exists(), (f, l))


if __name__ == "__main__": unittest.main()
