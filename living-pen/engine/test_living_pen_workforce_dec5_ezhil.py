import os
from pathlib import Path
import tempfile
import unittest

from living_pen import workforce_proof as proof
from living_pen import workforce_dec5_ezhil as ezhil


class EzhilLinux(unittest.TestCase):
    def test_missing_profile(self):
        with self.assertRaises(FileNotFoundError):
            ezhil.geometry("Ezhil", None, None)

    @unittest.skipUnless(os.environ.get("LIVING_PEN_TEST_EZHIL_LINUX"), "isolated Ezhil Linux archives required")
    def test_tamil_program_reaches_living_pen(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            strokes, meta = ezhil.geometry("Ezhil", root, os.environ["LIVING_PEN_TEST_EZHIL_LINUX"])
            self.assertEqual([len(s) for s in strokes], [33, 33])
            self.assertEqual(strokes[0][16], [0.5, 0.325])
            self.assertEqual(strokes[1][16], [0.5, 0.895])
            self.assertEqual(meta["executed"], "Ezhil")
            self.assertTrue(meta["native"])
            self.assertFalse(meta["fallback"])
            proof.write_png(proof.plan_strokes(strokes), root / "ezhil.png")
