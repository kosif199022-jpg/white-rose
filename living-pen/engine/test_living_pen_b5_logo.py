import math
import unittest

from living_pen import workforce_b5_logo as logo


class LogoReceiptTests(unittest.TestCase):
    def test_radial_geometry_rejects_fake_results(self):
        complete = [(50+(32+6*math.cos(math.radians(3*j*15)))*math.cos(math.radians(j*15)),
                     50+(32+6*math.cos(math.radians(3*j*15)))*math.sin(math.radians(j*15)))
                    for j in range(25)]
        raw = ("".join(f"PEN_POINT {x} {y}\n" for x,y in complete)).encode()
        points = logo.validate(raw)
        self.assertEqual(len(points), 25)
        self.assertAlmostEqual(points[0][0], .88)
        self.assertAlmostEqual(points[0][1], .5)
        with self.assertRaises(ValueError):
            logo.validate(raw.replace(b"88.0", b"99.0", 1))
        with self.assertRaises(ValueError):
            logo.validate(raw+b"I don't know how to FORWARD\n")
