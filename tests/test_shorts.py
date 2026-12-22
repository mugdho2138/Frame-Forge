import unittest
from math import sin
from frameforge.physics.span import fall_angle
from frameforge.cinema.causality import check_rules

class Shorts(unittest.TestCase):
    def test_gravity(self):
        for clearance in (.2, .8, 1.02):
            angles = [fall_angle(i/60, 2.65, clearance) for i in range(-2, 121)]
            self.assertEqual(angles[:3], [0]*3)
            self.assertEqual(angles, sorted(angles))
            self.assertAlmostEqual(2.65*sin(angles[-1]), clearance)

    def test_geometry(self):
        with self.assertRaises(ValueError):
            fall_angle(1, 1, 2)

    def test_magic(self):
        rule = dict(kind="mythical", principle="A mirror freezes time",
                    limit="Only while intact", trigger="touch", effect="freeze",
                    consequence="escape")
        p = dict(rules=[rule], shots=[dict(evidence=[
            dict(event=k, start=i) for i,k in enumerate(("touch","freeze","escape"))])])
        check_rules(p)
        rule["limit"] = ""
        with self.assertRaises(ValueError):
            check_rules(p)
        rule.update(limit="once", effect="escape", consequence="freeze")
        with self.assertRaises(ValueError):
            check_rules(p)

    def test_iris_mesh(self):
        from frameforge.cinema.kit import film, actor, acting
        from frameforge.core.engine import V
        import numpy as np
        for yaw in (-1, 0, 1):
            s = film(0, V(0,1,4), V(0,1,0), 40)
            actor(s,V(2,0,0),yaw,0,acting(0,(0,"Concerned"),who="iris"))
            self.assertTrue(all(row[12] >= 0 for row in s.data))
            self.assertEqual(len(s.items),1)
            self.assertTrue(np.allclose(s.head,s.items[0][1]))
            self.assertEqual(len(s.items[0][0].tris),76)
