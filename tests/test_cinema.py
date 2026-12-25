"""The cinema people: the fast compositor against its reference, and the motion critic against examples that must fail."""
import unittest
from dataclasses import replace
import numpy as np
from stickman.cinema import gait, qa, rig, body as B, world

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
    def test_sliding_feet(self): self.assertIn("slide", kinds(qa.check(self.S, self.x * 1.25)))
    def test_foot_in_the_ground(self):
        S = [replace(s, ankn=(s.ankn[0], s.ankn[1] - .03)) for s in self.S]; self.assertIn("sink", kinds(qa.check(S, self.x)))
    def test_old_walk_slides(self):
        q = [B.walk(i / 30, R, C, 10) for i in range(90)]; self.assertIn("slide", kinds(qa.check([a for a, _ in q], [b for _, b in q])))

    def test_hands_and_things(self):
        h = np.c_[np.linspace(0, .5, 30), np.zeros(30)]; held = np.arange(30) >= 15; cup = np.where(held[:, None], h, h[15]); self.assertEqual(qa.grip(h, cup, held), [])
        self.assertTrue(qa.grip(h, cup + held[:, None] * [.03, 0], held)); early = cup.copy(); early[:15, 0] += np.linspace(.1, 0, 15); self.assertTrue(qa.grip(h, early, held))

    def test_faces_and_captions(self):
        v = np.linspace(0, 1, 20)[:, None]; self.assertEqual(qa.face(v), []); v[10:] = 1; v[:10] = 0; self.assertTrue(qa.face(v))
        self.assertTrue(qa.captions([(2, 4, "the thief is the uncle")], {"uncle": 9})); self.assertEqual(qa.captions([(10, 12, "the uncle")], {"uncle": 9}), [])


if __name__ == "__main__": unittest.main()
