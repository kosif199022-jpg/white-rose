import unittest

from living_pen import workforce_dec7_seexpr as seexpr


class SeExprProofTests(unittest.TestCase):
    @staticmethod
    def fixture():
        return "".join(f"{.12 + .76*i/32:.12f} {.51 + (2*k-1)*.71*(i/32)*(1-i/32):.12f}\n"
                       for k in range(2) for i in range(33)).encode()

    def test_two_curves(self):
        strokes = seexpr.verify(self.fixture())
        self.assertEqual([len(s) for s in strokes], [33, 33])
        self.assertEqual(strokes[0][0], strokes[1][0])
        self.assertNotEqual(strokes[0][16], strokes[1][16])

    def test_modified_point(self):
        with self.assertRaisesRegex(ValueError, "mismatch"):
            seexpr.verify(self.fixture().replace(b"0.120000000000", b"0.220000000000", 1))

    def test_reject_non_numeric_and_partial(self):
        for raw in (b"nan 0\n", self.fixture().split(b"\n",1)[1]):
            with self.subTest(raw=raw[:10]), self.assertRaises(ValueError):
                seexpr.verify(raw)
