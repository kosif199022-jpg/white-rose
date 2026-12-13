import json
import os
from pathlib import Path
import tempfile
import unittest

from living_pen import workforce_dec7_basic256 as adapter, workforce_proof as proof


class Basic256Tests(unittest.TestCase):
    def test_required_profile(self):
        with self.assertRaises(FileNotFoundError):
            adapter.geometry("BASIC-256", None, None)

    def test_runtime_errors_rejected(self):
        with self.assertRaisesRegex(ValueError, "runtime failure"):
            adapter.validate(json.dumps({"pageErrors":["unexpected"],"teardown":""}).encode())

    def test_incomplete_and_bad_coordinates_rejected(self):
        for rows in (["living-pen-basic256-1"], ["living-pen-basic256-1"] +
                     ["0,0"] * 49 + ["living-pen-basic256-complete"]):
            with self.assertRaises(ValueError):
                adapter.validate(json.dumps({"lines":rows,"pageErrors":[],"teardown":""}).encode())

    @unittest.skipUnless(os.environ.get("LIVING_PEN_TEST_BASIC256"), "isolated BASIC-256 profile required")
    def test_native_wasm_to_repeatable_living_pen_png(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            profile = os.environ["LIVING_PEN_TEST_BASIC256"]
            strokes,meta = adapter.geometry("BASIC-256",root,profile)
            second,repeat = adapter.geometry("BASIC-256",root,profile)
            self.assertEqual(meta["geometry_sha256"],repeat["geometry_sha256"])
            self.assertEqual(strokes[0][0],[0.1,0.72])
            self.assertEqual(strokes[0][-1],[0.9,0.65])
            self.assertEqual(meta["points"],49)
            a = proof.write_png(proof.plan_strokes(strokes),root/"a.png")
            b = proof.write_png(proof.plan_strokes(second),root/"b.png")
            self.assertEqual(a["artifact_sha256"],b["artifact_sha256"])
            from PIL import Image
            with Image.open(root/"a.png") as png:
                self.assertEqual(png.size,(256,256))
                self.assertGreater(len(png.getcolors(65536)),8)
