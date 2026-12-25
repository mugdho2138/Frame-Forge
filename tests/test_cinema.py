"""The cinema people: the fast compositor against its reference, and the motion critic against examples that must fail."""
import unittest
from dataclasses import replace
import numpy as np
from stickman.cinema import gait, qa, rig, body as B, world, perform as pf, faces, suite
from stickman import stick

R, C = np.array([1., 0, 0]), np.array([0, 0, 1.])
rig.PEOPLE["tester"] = rig.Who(rig.Look(name="tester", skin="d79c6c", low="none", scarf=""), top="3e6b58", legs="4a4f5c", feet="shoe", hair="sajib", neck="knit")
kinds = lambda f: {k for _, k, _, _ in f}


class Draw(unittest.TestCase):
    def test_fast_compositor_is_the_old_picture(self):
        if not rig.fastc.lib(): self.skipTest("no C compiler")
        S = B.body(.3, R, C, face=60)[0]
        for px in (300, 1100):
            L = rig.skel_layers("tester", S, rig.Act(mouth="smile"), px); rig.FAST[0] = False
            try: a = rig.compose(L, px, rig.STUDIO)
            finally: rig.FAST[0] = True
            for _ in range(2): b = rig.compose(L, px, rig.STUDIO)  # twice: nothing of one person stays behind for the next
            self.assertLessEqual(int(np.abs(a.astype(int) - b).max()), 2)

    def test_card_memory_is_given_back(self):
        class T:
            n = 0
            def release(s): T.n += 1
        k = world.Kept(); k[1] = (None, T()); k["m"] = (None, T(), T(), 3, T()); k.rest(1, 1); k.rest(20); self.assertIn(1, k); k.rest(60); self.assertNotIn(1, k); self.assertEqual(T.n, 1); k.clear(); self.assertEqual(T.n, 4)


class Motion(unittest.TestCase):
    @classmethod
    def setUpClass(c): c.S, c.x = gait.go("walk", 3.0, 30)

    def test_good_walks_and_runs(self):
        for name in ("walk", "tired", "run_fast"):
            for fps in (30, 60): self.assertEqual(qa.check(*gait.go(name, 3.0, fps), fps), [], (name, fps))

    def broken(self, i, **k): S = list(self.S); S[i] = replace(S[i], **k); return kinds(qa.check(S, self.x))
    def test_long_bone(self): s = self.S[30]; self.assertIn("bone", self.broken(30, wrn=(s.wrn[0] + .1, s.wrn[1] - .1)))
    def test_backward_knee(self):
        S = [replace(s, kneen=(min(s.hipn[0], s.ankn[0]) - .12, s.kneen[1])) for s in self.S]; self.assertIn("knee", kinds(qa.check(S, self.x)))
    def test_pop(self): s = self.S[40]; self.assertIn("pop", self.broken(40, neck=(s.neck[0] + .06, s.neck[1])))
    def test_leg_pop(self): s = self.S[40]; self.assertIn("pop", self.broken(40, ankf=(s.ankf[0] + .08, s.ankf[1] + .03)))
    def test_sliding_feet(self): self.assertIn("slide", kinds(qa.check(self.S, self.x * 1.25)))
    def test_foot_in_the_ground(self):
        S = [replace(s, ankn=(s.ankn[0], s.ankn[1] - .03)) for s in self.S]; self.assertIn("sink", kinds(qa.check(S, self.x)))
    def test_old_walk_slides(self):
        q = [B.walk(i / 30, R, C, 10) for i in range(90)]; self.assertIn("slide", kinds(qa.check([a for a, _ in q], [b for _, b in q])))

    def test_hands_and_things(self):
        h = np.c_[np.linspace(0, .5, 30), np.zeros(30)]; held = np.arange(30) >= 15; cup = np.where(held[:, None], h, h[15]); self.assertEqual(qa.grip(h, cup, held), [])
        self.assertTrue(qa.grip(h, cup + held[:, None] * [.03, 0], held)); late = cup.copy(); h2 = held.copy(); h2[22:] = False; self.assertTrue(qa.grip(h, late, h2)); early = cup.copy(); early[:15, 0] += np.linspace(.1, 0, 15); self.assertTrue(qa.grip(h, early, held))

    def test_faces_and_captions(self):
        v = np.linspace(0, 1, 20)[:, None]; self.assertEqual(qa.face(v), []); v[10:] = 1; v[:10] = 0; self.assertTrue(qa.face(v))
        self.assertTrue(qa.captions([(2, 4, "the thief is the uncle")], {"uncle": 9})); self.assertEqual(qa.captions([(10, 12, "the uncle")], {"uncle": 9}), [])

    def test_caption_text(self):
        k = lambda *r: {x[1] for x in qa.caption_text(r)}; self.assertEqual(k((0, 2, "১৩ বছর পর")), set()); self.assertIn("Latin digits in Bangla", k((0, 2, "13 বছর পর"))); self.assertIn("too short to read", k((0, .2, "অনেক দিন আগের কথা"))); self.assertIn("over the caption before it", k((0, 3, "এক"), (2, 4, "দুই")))


class Acting(unittest.TestCase):
    def test_suite_is_clean(self): self.assertEqual(suite.check(), 0)

    def test_door_not_reached_is_found(self):
        P = pf.Performer(face=25); h = lambda t: np.array([1.6, .9, 0]); P.reach("R", .3, h, .9).hold("R", .9, 1.5); self.assertIn("grip", {k for _, k, *_ in pf.critic(P, 0, 1.4, 30, suite.EYE, [("R", h)])})

    def test_feet_that_turn_without_a_step(self):
        P = pf.Performer(face=30); P.yaw.to(.3, 150, .4); self.assertIn("body turned over standing feet", {k for _, k, *_ in pf.critic(P, 0, 1, 30, suite.EYE)})
        P = pf.Performer(face=30); real = P.ankle; P.ankle = lambda q, t: (lambda a: (a[0] + [t * .1, 0, 0], *a[1:]))(real(q, t)); self.assertIn("slide", {k for _, k, *_ in pf.critic(P, 0, 1, 30, suite.EYE)})

    def test_never_the_back_of_the_head(self):
        back = lambda a: (lambda P: (P.turn(.3, a), {k for _, k, *_ in pf.critic(P, 0, 3, 30, suite.EYE)})[1])(pf.Performer(face=25))
        self.assertNotIn("back of the head", back(-25)); self.assertIn("back of the head", back(-80))  # turned a little away he still looks to us; straight away is reported

    def test_handle_is_where_the_door_is_drawn(self):
        # the renderer's own sums for a turned thing
        m, yaw, at = np.array([-.46, .93, .02]), 37.0, (.9, 0, -.1); c, s = np.cos(np.radians(yaw)), np.sin(np.radians(yaw)); R3 = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]); self.assertLess(np.abs(R3 @ m + at - pf.turned(m, yaw, at)).max(), 1e-9)

    def test_named_mouths_have_numbers(self):
        for n in stick.SHAPES: self.assertEqual(len(stick.shape(n, .6)), 8)
        self.assertEqual(stick.mixed("flat", "o", 0), stick.shape("flat")); f = faces.Face("calm", 1).to(1, "surprise"); self.assertGreater(f.values(2)["eyes"], .9); self.assertLess(f.values(.9)["eyes"], .05)

    def test_two_people_do_not_blink_together(self):
        a, b = faces.Face(seed=1).blinks[:20], faces.Face(seed=2).blinks[:20]; self.assertGreater(np.abs(a[:, None] - b[None]).min(1).mean(), .3)


class Recorded(unittest.TestCase):
    def test_clips_have_no_jumps_and_feet_stand(self):
        from stickman.cinema import motion as M
        for name, a, b in (("walk_free", 0, -1), ("run_free", 0, -1), ("turn_back", 0, 40), ("walk_sit_stand", 0, 40)):
            P = M.clip(name); r = (P[b, 0] - P[a, 0]) * [1, 0, 1]; S, x = M.settle(*M.play(name, right=tuple(r / np.linalg.norm(r)), upright=.3)); U = M.swapped(S, M.sides(S, x))
            for z in "nf":
                for q in ("knee", "ank"):
                    p = qa.arr(U, q + z) + np.c_[x, 0 * x]; self.assertLess(np.hypot(*np.diff(p, 2, axis=0).T).max(), .075, (name, q + z))
                g, f = qa.ground(U, z), qa.ball(U, z) + x
                for i, j in qa.runs(g < .0045): self.assertTrue(j - i < 3 or np.ptp(f[i:j]) < .03, (name, z, i))

    def test_upright_and_no_flipping_head(self):
        from stickman.cinema import motion as M
        P = M.clip("walk_free"); r = (P[-1, 0] - P[0, 0]) * [1, 0, 1]; S, _ = M.play("walk_free", right=tuple(r / np.linalg.norm(r)), upright=.35); lean = lambda S: float(np.median([np.degrees(np.arctan2(s.neck[0] - s.pel[0], s.neck[1] - s.pel[1])) * np.sign(s.turn) for s in S]))
        self.assertLess(lean(S), 0); self.assertAlmostEqual(lean(M.posture(S)), 2, delta=1)
        B0 = B.body(.3, R, C, face=90, life=0)[0]
        def jump(g): a, b = (rig.draw_skel("tester", replace(B0, turn=t), rig.Act(glide=g), 300).astype(int) for t in (.02, -.02)); return int((np.abs(a - b).sum(-1) > 90).sum())
        self.assertGreater(jump(False), 2 * jump(True))


if __name__ == "__main__": unittest.main()
