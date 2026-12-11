import os
from pathlib import Path
import tempfile
import unittest

from living_pen import workforce_proof as proof
from living_pen import workforce_dec5_regional as regional


class Batch8Wa(unittest.TestCase):
    def test_no_profile(self):
        with self.assertRaises(FileNotFoundError):
            regional.geometry("Wa", None, None)

    @unittest.skipUnless(os.environ.get("LIVING_PEN_TEST_WA"), "isolated Wa release required")
    def test_wa_compiled_wasm_renders_in_living_pen(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            strokes, meta = regional.geometry("Wa", root, os.environ["LIVING_PEN_TEST_WA"])
            self.assertEqual([len(s) for s in strokes], [33, 33])
            self.assertEqual(strokes[0][0], [0.12, 0.76])
            self.assertEqual(strokes[0][16], [0.5, 0.325])
            self.assertEqual(strokes[1][-1], [0.88, 0.76])
            self.assertEqual(meta["executed"], "Wa")
            self.assertTrue(meta["native"])
            self.assertFalse(meta["fallback"])
            self.assertEqual(len(meta["wasm_sha256"]), 64)
            proof.write_png(proof.plan_strokes(strokes), root / "wa.png")
