import os
from pathlib import Path
import tempfile
import unittest

from living_pen import workforce_dec6_apl as apl
from living_pen import workforce_proof as proof


class GNUAPLTest(unittest.TestCase):
    def test_oracle_rejects_wrong_sample(self):
        x = [1024 + 160*i + 2*i*i for i in range(33)]
        y = [6500 - 220*i + 7*i*i for i in range(33)]
        valid = " ".join(map(str,x+y)).encode()
        self.assertEqual(len(apl.verify(valid)),33)
        x[18] += 1
        with self.assertRaisesRegex(ValueError,"sample 18"):
            apl.verify(" ".join(map(str,x+y)).encode())
        with self.assertRaises(ValueError):
            apl.verify(b"missing")

    def test_missing_profile_does_not_fallback(self):
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(FileNotFoundError):
                apl.geometry("APL",Path(root),root)

    @unittest.skipUnless(os.environ.get("LIVING_PEN_DEC6_PROFILES"),"optional GNU APL runtime")
    def test_native_through_pen(self):
        with tempfile.TemporaryDirectory() as root:
            p=Path(root)
            points,meta=apl.geometry("APL",p,os.environ["LIVING_PEN_DEC6_PROFILES"])
            result=proof.write_png(proof.plan_points(points),p/"apl.png")
            self.assertFalse(meta["fallback"])
            self.assertEqual(meta["version"],"GNU APL 2.0")
            self.assertEqual((result["width"],result["height"]),(256,256))


if __name__ == "__main__":
    unittest.main()
