import unittest
import numpy as np
from frameforge.core.cinematic import Film
from frameforge.core.engine import V, T
from frameforge.core.modeling import Build
from frameforge.environment import props
from frameforge.environment.blocks import World, LOOKS, look, tree
from frameforge.examples import rain_lane
from frameforge.physics import weather
from frameforge.physics.carry import Carried
from frameforge.physics.reference import real
from frameforge.cinema.flow import Move, Side, bumps, cut, glide


class RealThings(unittest.TestCase):
    def test_unknown_or_wrong_objects_are_refused(self):
        with self.assertRaises(KeyError):
            real("teleporter", size=1)
        with self.assertRaises(ValueError):
            real("tea_bowl", diameter=0.30, height=0.08)
        with self.assertRaises(ValueError):
            real("tea_bowl", diameter=0.12)

    def test_umbrella_linkage_keeps_its_bamboo_length(self):
        last = -9
        for o in np.linspace(0, 1, 21):
            f = props.umbrella_frame(o)
            stay = np.hypot(f.joint[0] - props.HUB, f.joint[1] - f.slide)
            self.assertAlmostEqual(stay, props.STAY, places=6)
            self.assertGreater(f.slide, last)  # pushing the hub up opens it
            last = f.slide
        self.assertLess(props.umbrella_frame(0).radius, 0.06)

    def test_umbrella_matches_the_real_width(self):
        v = props.umbrella(1.0).rows[:, :3]
        self.assertTrue(1.05 <= 2 * np.hypot(v[:, 0], v[:, 2]).max() <= 1.32)

    def test_umbrella_stays_in_the_hand_and_off_the_hair(self):
        for t in np.arange(0, rain_lane.SECONDS, 0.1):
            m, _ = rain_lane.umbrella_at(t)
            self.assertLess(np.linalg.norm((m @ V(0, props.GRIP, 0, 1))[:3] - rain_lane.grip(t)), 1e-6)
            self.assertGreater(rain_lane.clearance(t), 0.0)

    def test_other_props_build(self):
        for mesh in (props.katana(), props.katana(broken=0.4), props.tea_bowl(gold=2), props.paper_lantern()):
            self.assertTrue(np.isfinite(mesh.rows).all())


class Weather(unittest.TestCase):
    def test_fall_speed(self):
        self.assertAlmostEqual(weather.terminal(2), 6.5, delta=0.2)
        self.assertAlmostEqual(weather.terminal(3), 8.0, delta=0.2)

    def test_it_is_dry_under_the_umbrella(self):
        cover = [((0.0, 2.0, 0.0), 0.6, 0.25)]
        s = Film(); s.cam = V(0, 1.5, 6), V(0, 1, 0), 40
        weather.rain(s, 1.3, (0, 0, 0), n=20000, half=(2, 3, 2), wind=(0, 0, 0), covers=cover)
        p = np.array(s.data)[:, [3, 7, 11]]
        d = np.hypot(p[:, 0], p[:, 2])
        self.assertGreater(((d < 0.55) & (p[:, 1] > 2.3)).sum(), 5)
        self.assertEqual(((d < 0.55) & (p[:, 1] < 1.6) & (p[:, 1] > 0.3)).sum(), 0)

    def test_drops_fall_from_where_they_left(self):
        def heights(t):
            s = Film(); s.cam = V(0, 1, 5), V(0, 1, 0), 40
            weather.drips(s, t, lambda q: np.array([[q, 2.0, 0.0]]), every=1.0)
            return np.array(s.data)
        rows = np.concatenate([heights(t) for t in np.arange(1, 3, 0.02)])
        fallen = rows[rows[:, 7] < 1.5]
        self.assertGreater(len(fallen), 5)

    def test_weather_is_repeatable(self):
        def run():
            s = Film(); s.cam = V(0, 1, 5), V(0, 1, 0), 40
            weather.rain(s, 0.7, (0, 0, 0), n=300); weather.flakes(s, 0.7, (0, 0, 0), n=100)
            return np.array(s.data)
        np.testing.assert_array_equal(run(), run())


class Carrying(unittest.TestCase):
    def test_object_lags_then_settles(self):
        hand = lambda t: V(0, 1, 1.2 * glide(t / 0.6))
        c = Carried(hand, 4)
        a = np.array([c.tilt(t)[0] for t in np.arange(0, 4, 0.02)])
        self.assertGreater(np.abs(a[:50]).max(), 0.005)
        self.assertLess(np.abs(a[-20:]).max(), 0.002)


class Flow(unittest.TestCase):
    def test_move_has_no_bumps_and_a_linear_chain_does(self):
        m = Move((0, (0, 1, 5), (0, 1, 0), 40), (2, (2, 1.4, 4), (0.5, 1, 0), 40), (4, (3, 1.4, 1), (0.5, 1, 0), 36))
        self.assertEqual(bumps(m.camera, 0, 4), [])
        jerky = lambda t: (V(min(t, 1) * 3, 1, 5), V(0, 1, 0), 40)
        self.assertTrue(bumps(jerky, 0, 2))
        self.assertEqual(bumps(rain_lane.camera().camera, 0, rain_lane.SECONDS), [])

    def test_cuts(self):
        run = (3.0, 0, 0)
        a = Side((V(0, 1.5, 8), V(0, 1.2, 0), 40), (0, 1.2, 0), run)
        good = Side((V(1.8, 1.5, 3.6), V(0, 1.2, 0), 40), (0, 1.2, 0), (2.0, 0, 0))
        self.assertEqual(cut("chase", a, good), [])
        crossed = Side((V(0, 1.5, -8), V(0, 1.2, 0), 40), (0, 1.2, 0), run)
        self.assertIn("flips", " ".join(cut("chase", a, crossed)))
        same = Side((V(0.4, 1.5, 7.8), V(0, 1.2, 0), 40), (0, 1.2, 0), run)
        self.assertIn("skip", " ".join(cut("chase", a, same)))


class Blocks(unittest.TestCase):
    def test_hidden_faces_are_dropped(self):
        w = World(); w.fill((0, 0, 0), (2, 2, 2), "808080")
        self.assertEqual(len(w.build(Build()).mesh().tris), 24 * 2)

    def test_looks_are_complete(self):
        for name in LOOKS:
            s = look(Film(), name)
            self.assertEqual(np.shape(s.sky), (6, 3))
            self.assertAlmostEqual(float(np.linalg.norm(s.sun)), 1, places=6)

    def test_tree_is_repeatable_and_rooted(self):
        def grow():
            b, l = Build(), Build(); tree(b, l, (0, 0, 0), density=0.05); return b.mesh().rows, l.mesh().rows
        (a, l), (b, _) = grow(), grow()
        np.testing.assert_array_equal(a, b)
        self.assertLess(abs(float(a[:, 1].min())), 0.12)
        self.assertGreater(float(l[:, 1].max()), 3.0)


class Pictures(unittest.TestCase):
    def test_open_shutter_blurs_only_what_moves(self):
        from frameforge.core.engine import Renderer
        from frameforge.cinema.flow import shutter
        box = Build().box(V(0, 0, 0), V(0.2, 0.2, 0.2), "1a1210").mesh()
        def scene(t):
            s = Film(); look(s, "noon", radius=3); s.aperture = 0.0
            s.cam = V(0, 0, 3), V(0, 0, 0), 40
            s.draw(box, T(8 * t, 0.4, 0)); s.draw(box, T(0, -0.4, 0)); return s
        r = Renderer(192, 108)
        img = lambda s: np.frombuffer(r.frame(s), "u1").reshape(108, 192, 3).astype(int)
        d = np.abs(img(scene(0)) - img(shutter(scene, 0, 24, 180, 6))).max(2)
        self.assertGreater(d[54:].max(), 40)
        self.assertLess(np.percentile(d[:50], 99), 12)


if __name__ == "__main__":
    unittest.main()
