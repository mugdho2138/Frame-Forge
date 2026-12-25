import unittest
from unittest.mock import patch
from dataclasses import replace
from math import pi
import numpy as np
from frameforge.cinema.flow import bumps
from stickman import camera, check, extras, stick, vehicles, voice, words  # noqa: F401
from stickman.geom import Shape, mat
from stickman.lettering import Atlas, letters, shape
from stickman.render import Card, ClipRenderer, Frame, NIGHT, Set, V
from stickman.films import dhaka_lane as film, two_places


class Ink(unittest.TestCase):
    def test_every_person_and_mouth_draws(self):
        for look in stick.CAST.values():
            for m in ("flat", "smile", "sad", "o", "a", "e", "m", "grin", "teeth", "shout"):
                a = stick.draw(look, stick.Pose(mouth=m), 220)
                self.assertGreater((a[:, :, 3] > 200).mean(), 0.05)
                self.assertEqual(int(a[0, :, 3].max()), 0)

    def test_limb_keeps_its_length(self):
        for end in ((0.1, 0.1), (0.5, -0.2), (3, 3)):
            j, e = stick.limb((0, 0), end, 0.6, 1)
            self.assertAlmostEqual(np.hypot(*j), 0.3, 3)
            self.assertAlmostEqual(np.hypot(e[0] - j[0], e[1] - j[1]), 0.3, 3)

    def test_pose_change_settles(self):
        a, b = stick.Pose(), stick.Pose(hr=(0.4, 0.4), mouth="o")
        self.assertEqual(stick.act(0.0, (0, a), (1, b)), a)
        self.assertEqual(stick.act(3.0, (0, a), (1, b)), b)

    def test_walk_feet_do_not_slide(self):
        rate, stride = 1.9, 0.30
        t = np.arange(0, 1 / rate, 0.01)
        f = np.array([stick.walk(x, rate=rate, stride=stride).fl for x in t])
        down = f[:, 1] < 1e-9
        self.assertTrue(down.any())


class Letters(unittest.TestCase):
    def test_conjuncts_are_joined(self):
        self.assertLess(len(shape("ক্ষ", 80)[0]), 3)
        self.assertGreater(letters("রিকশা!", 80).width, 120)

    def test_no_missing_glyphs(self):
        for w in [w for _, w in film.WORDS]:
            self.assertTrue(all(g for _, g, *_ in shape(w, 60)[0]), w)


    def test_street_words_can_be_written_in_every_language(self):
        for w in words.LANGUAGES.values():
            for text in [x for b in w["signs"] for x in b[:2]] + w["packets"] + [*w["stall"], *w["bus"], w["plate"]]:
                for plain in (False, True):
                    self.assertTrue(all(g for _, g, *_ in shape(text, 60, plain)[0]), text)

    def test_unknown_script_is_named(self):
        with self.assertRaisesRegex(ValueError, "no font"):
            shape("\u4f60", 60)


class Speech(unittest.TestCase):
    def test_lips_close_on_labials_and_open_on_vowels(self):
        for w in ("মামা", "mama", "मामा"):
            self.assertEqual([m for m, _ in voice.sounds(w)][:4], ["m", "a", "m", "a"], w)

    def test_words_follow_the_pauses(self):
        rate, r = voice.RATE, np.random.default_rng(1)
        x = np.zeros(int(rate * 4.0), "f4")
        for a, b in ((0.5, 1.3), (1.9, 3.4)):
            x[int(a * rate):int(b * rate)] = r.normal(0, 0.2, int(b * rate) - int(a * rate))
        with patch.object(voice, "load", return_value=x):
            v = voice.Voice("x", ["One two.", "Three four five six."])
        self.assertTrue(np.allclose(v.lines, [(0.5, 1.3), (1.9, 3.4)], atol=0.06), v.lines)
        self.assertIsNone(v.lips(1.6))
        self.assertIsNotNone(v.lips(0.9))


class Characters(unittest.TestCase):
    def test_json_character(self):
        a = stick.look("ria", dict(like="apa", top="#1F8F7A"))
        self.assertEqual((a.name, a.top, a.wear), ("ria", "1f8f7a", "saree"))

    def test_mistakes_are_named(self):
        for row in (dict(hat="sombrero"), dict(tpo="ffffff"), dict(top="red"), dict(like="nobody")):
            with self.assertRaises(ValueError):
                stick.look("x", row)

    def test_every_extra_exists(self):
        for who in stick.CAST.values():
            for e in who.extra:
                self.assertIn(e, stick.EXTRAS)


class Speed(unittest.TestCase):
    def test_cells_keep_every_triangle(self):
        s = Shape()
        s.quad((-30, 0, 30), (60, 0, 0), (0, 0, -60), "8a8580", "asphalt"); s.box((9, 1, 9), (1, 2, 1), "2f9f95", "paint", gloss=0.5)
        m = s.done()
        rows = m.cells()
        self.assertGreater(len(rows), 20)
        self.assertEqual(sum(n for _, _, n, _, _ in rows), len(m.f))
        for _, a, n, lo, hi in rows:
            q = m.v[m.f[a:a + n]][:, :, :3]
            self.assertTrue((q >= lo - 1e-4).all() and (q <= hi + 1e-4).all())

    def test_mixed_materials_get_the_full_shader(self):
        """Snow that turns into rock inside one triangle once got a hard edge from a shader for one of the two."""
        s = Shape()
        s.quad((0, 0, 0), (1, 0, 0), (0, 0, -1), "ffffff", "rock"); s.quad((20, 0, 0), (1, 0, 0), (0, 0, -1), "ffffff", "rock")
        m = s.done()
        m.v[m.v[:, 0] > 20.5, 12] = 0
        self.assertEqual(sorted(x[0] for x in m.cells()), [8, 10])

    def test_large_sets_draw_the_same_picture(self):
        """Leaving out what stands behind something must not change the picture, and must leave something out."""
        from stickman import visible

        s = Shape()
        s.quad((-40, 0, 6), (80, 0, 0), (0, 0, -80), "8a8580", "grass", step=2)
        s.box((0, 1.5, 0), (8, 3, 0.4), "2f9f95", "plaster", step=0.7)
        for i in range(60):
            s.box((-30 + i % 12 * 5, 1, -10 - i // 12 * 8), (1.5, 2, 1.5), "c4823f", "foliage", step=0.5)
        world = Set(s.done(), radius=50)
        cam = (V(0, 1.4, 7), V(0, 1, 0), 45)
        out, tris = [], []
        for least in (10 ** 9, 100):
            with patch.object(visible, "LARGE", least):
                r = ClipRenderer(180, 320, bake_rays=16)
                r.frame(Frame(cam), world)
                n, runs = [0], r.runs
                r.runs = lambda g, rows, key: (n.__setitem__(0, n[0] + int(g["count"][rows].sum())), runs(g, rows, key))[1]
                out.append(np.frombuffer(r.frame(Frame(cam), world), "u1").astype(int))
                tris.append(n[0])
        self.assertLess((np.abs(out[0] - out[1]) > 3).mean(), 0.002)
        self.assertTrue(0 < tris[1] < len(world.solid.f) * 0.6, tris)


class Picture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        s = Shape()
        s.quad((-6, 0, 6), (12, 0, 0), (0, 0, -12), "8a8580", "asphalt"); s.box((2, 1.5, -2), (1.5, 3, 1.5), "2f9f95", "plaster", step=0.7)
        a = Atlas(512); a.sign("চা", w=200, h=80)
        cls.set = Set(s.done(), atlas=a.array(), radius=10)
        cls.r = ClipRenderer(180, 320, bake_rays=16)
        cls.cam = V(0, 1.4, 5), V(0, 1, 0), 45

    def shot(self, **kw):
        return np.frombuffer(self.r.frame(Frame(self.cam, **kw), self.set), "u1").reshape(320, 180, 3).astype(int)

    def test_frames_repeat_exactly(self):
        self.assertTrue((self.shot() == self.shot()).all())

    def test_character_is_seen_and_throws_a_shadow(self):
        c = Card(stick.draw(stick.CAST["mama"], stick.Pose(), 400), (-0.4, 0, 0), (stick.WIDE, stick.TALL), stick.FOOT)
        d = np.abs(self.shot(cards=[c]) - self.shot()).max(2)
        self.assertGreater((d > 30).mean(), 0.03)

    def test_skipping_hidden_parts_changes_nothing(self):
        a = self.shot()
        g = self.r.mesh(self.set.solid)
        e = g["e"]
        g["e"] = e + 1e4  # nothing is skipped now
        b = self.shot()
        g["e"] = e
        self.assertLess(np.abs(a - b).max(), 3)

    def test_followed_person_stays_sharp_and_a_passing_one_blurs(self):
        pic = stick.draw(stick.CAST["mama"], stick.Pose(), 400)
        card = lambda x: Card(pic, (x, 0, 0), (stick.WIDE, stick.TALL), stick.FOOT, name="mama", shadow=False)
        still = self.shot(cards=[card(0)])
        same = self.shot(cards=[card(0)], prev=self.cam, shutter=0.5, past=Frame(self.cam, cards=[card(0)]))
        gone = self.shot(cards=[card(0)], prev=self.cam, shutter=0.5, past=Frame(self.cam, cards=[card(-0.4)]))
        self.assertTrue((same == still).all())
        self.assertGreater((np.abs(gone - still).max(2) > 30).mean(), 0.02)

    def test_still_camera_has_no_blur(self):
        self.assertTrue((self.shot(prev=self.cam, shutter=0.45) == self.shot()).all())

    def test_mood_changes_the_light(self):
        day = self.shot().mean()
        night = np.frombuffer(self.r.frame(Frame(self.cam), replace(self.set, mood=NIGHT)), "u1").mean()
        self.assertLess(night, day * 0.7)

    def test_light_of_one_frame_leaves_the_set_alone(self):
        day = self.shot()
        self.assertLess(self.shot(mood=replace(NIGHT, sun=self.set.mood.sun)).mean(), day.mean() * 0.7)
        self.assertTrue((self.shot() == day).all())

    def test_wheels_turn_by_distance(self):
        v = vehicles.car(Atlas(256))
        a, b = v.items((0, 0, 0))[1][1], v.items((0, 0, 0), travel=2 * pi * 0.31)[1][1]
        self.assertTrue(np.allclose(a, b, atol=1e-6))


class Take(unittest.TestCase):
    def test_camera_flows(self):
        self.assertEqual(bumps(film.MOVE.camera, 0, film.SECONDS, fps=30, limit=9.0), [])

    def test_camera_never_whips(self):
        t = np.arange(0, film.SECONDS, 1 / 30)
        c = [film.camera(None, x) for x in t]
        d = np.array([(b - a) / np.linalg.norm(b - a) for a, b, _ in c])
        turn = np.degrees(np.arccos(np.clip((d[1:] * d[:-1]).sum(1), -1, 1))) * 30
        self.assertLess(turn.max(), 60)


class OneCamera(unittest.TestCase):
    """Moves that never cut, and the check that rates a film."""

    ring = staticmethod(lambda end, turn: camera.Orbit((0, (0, 1, 0), 6.0, 0, 8, 45), (end / 2, (0, 1, 0), 4.0, None, 6, 44), (end, (0, 1, 0), 5.0, turn, 8, 45)))
    path = staticmethod(lambda move, end, fps=30: [move(i / fps) for i in range(int(end * fps))])

    def faults(self, move, end):
        return check.camera(self.path(move, end), 30)

    def test_orbit_keeps_the_subject_in_the_middle(self):
        for e, a, f in self.path(self.ring(6, 180), 6):
            self.assertLess(np.linalg.norm(np.subtract(a, (0, 1, 0))), 0.05)

    def test_calm_turn_passes_and_fast_turn_does_not(self):
        self.assertEqual(self.faults(self.ring(8, 180), 8), [])
        self.assertTrue(any("dizzy" in f.what for f in self.faults(self.ring(2.5, 180), 2.5)))

    def test_cut_sky_and_standstill_are_found(self):
        a, b = self.path(self.ring(4, 60), 4), self.path(self.ring(4, 60), 4)
        b = [((e[0] + 30, e[1], e[2]), (x[0] + 30, x[1], x[2]), f) for e, x, f in b]
        self.assertTrue(any("cut" in f.what for f in check.camera(a + b, 30)))
        self.assertFalse(any("cut" in f.what for f in check.camera(a + b, 30, stops=(120,))))
        self.assertTrue(any("sky" in f.what for f in check.camera([((0, 1, 5), (0, 6, 0), 45)] * 60, 30)))
        self.assertTrue(any("still" in f.what for f in check.camera([((0, 1, 5), (0, 1, 0), 45)] * 90, 30)))

    def test_take_is_one_movement(self):
        a = camera.Path((0, (0, 2, 9), (0, 1, 0), 45), (3, (2, 2, 7), (0, 1, 0), 45))
        b = camera.Path((2, (2, 2, 7), (0, 1, 0), 45), (6, (5, 3, 5), (1, 1, 0), 45))
        self.assertFalse(any(f.must for f in self.faults(camera.Take(a, b), 6)))
        with self.assertRaises(ValueError):
            camera.Take(a, camera.Path((2.9, (0, 2, 9), (0, 1, 0), 45), (6, (5, 3, 5), (1, 1, 0), 45)))

    def test_rating(self):
        self.assertEqual(check.rating([]), 10)
        bad = [check.Fault(1, 2, "one picture fades into another", "", 0.4)]
        self.assertFalse(check.ready(bad))
        self.assertLess(check.rating(bad * 3), check.rating(bad))

    def test_change_of_place_is_hidden(self):
        """At the change the picture is filled, and it looks the same by day and by night."""
        from stickman.film import Kits, draw

        two_places.LEGS, was = [(0.0, "day"), (4.6, "night", "wall", 1)], two_places.LEGS
        self.addCleanup(setattr, two_places, "LEGS", was)
        R, K = ClipRenderer(108, 192), Kits(two_places)
        at = two_places.LEGS[1][0]
        a, b = (np.frombuffer(draw(two_places, K, R, t), "u1").reshape(192, 108, 3).astype(float) for t in (at - 1 / 30, at))
        low = slice(10, 120)  # above the caption
        self.assertLess(np.abs(a[low] - b[low]).mean(), 8)
        self.assertLess(a[low].std(), 14)
        far = np.frombuffer(draw(two_places, K, R, at + 1), "u1").reshape(192, 108, 3).astype(float)
        self.assertGreater(far[low].std(), 25)

    def test_twin_keeps_spot_and_size(self):
        from stickman.check import share

        v = ((1, 2, 5), (0.4, 1.2, 0), 45)
        w = camera.twin(v, (0, 0, 0), (30, 1, -8), 130)
        self.assertAlmostEqual(share(v, (0, 1, 0), 1.7)[0], share(w, (30, 2, -8), 1.7)[0], 6)

    def test_only_what_changed_has_a_new_fingerprint(self):
        from stickman.film import Print, scene, share

        kit = two_places.load("day")
        name = lambda t: Print().of([scene(two_places, kit, t)], [two_places.world(kit, t)])
        a, b = name(1.4), name(3.0)
        self.assertEqual(a, name(1.4))
        with patch.object(two_places, "WORDS", [(0.4, "ALL DAY"), (1.2, "HE STOOD"), (2.2, "FOR HER.")]):
            self.assertNotEqual(a, name(1.4))
            self.assertEqual(b, name(3.0))
        self.assertIsNone(Print().of([object()], []))
        self.assertEqual(share(10, 60, 24), [[10, 24], [24, 48], [48, 60]])

    def test_dark_panels_are_reported(self):
        class Kit:
            def at(self, *_):
                return None, False
        self.assertEqual(len(list(check.matched(two_places, Kit(), [(0.0, "a", "match", 1), (2.0, "b", "wall", 1)]))), 1)

    def test_pieces_end_where_the_place_changes(self):
        from stickman.film import legs

        self.assertEqual([x[0] for x in legs(two_places)], [0.0, 4.6])
        self.assertEqual(legs(film), [(0.0, None, "trunk", 1)])


if __name__ == "__main__":
    unittest.main()
