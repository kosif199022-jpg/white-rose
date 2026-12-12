import unittest
from white_rose.splash_sheet import crown, project_spray


class SprayTests(unittest.TestCase):
    def test_repeatable(self):
        self.assertEqual(crown(91, 3), crown(91, 3))
        self.assertNotEqual(crown(91, 3), crown(92, 3))

    def test_waterline(self):
        for drop in crown(27, 3, 60):
            self.assertIsNone(drop.position(drop.delay-.01))
            self.assertEqual(drop.position(drop.delay), (0, 0, 0))
            apex = drop.delay + drop.vy/9.81
            self.assertAlmostEqual(drop.position(apex)[1], drop.vy**2/19.62)
            self.assertIsNone(drop.position(apex+drop.vy/9.81+.001))

    def test_time_and_projection(self):
        drops = crown(99, 4)
        sample = lambda t: project_spray(drops, t, (250, 240), 88, wind=-.6)
        self.assertEqual(sample(6/24), sample(12/48))
        self.assertTrue(sample(.25))
        self.assertFalse(sample(-1))
        self.assertFalse(sample(5))
        self.assertTrue(all(s[-1] > 0 for s in sample(.25)))

    def test_limits(self):
        for args in [(True, 2), (0, -1), (1, float('nan')), (0, 3, 5001)]:
            with self.assertRaises(ValueError):
                crown(*args)
        with self.assertRaises(ValueError):
            project_spray([], 0, (0, 0), 0)
