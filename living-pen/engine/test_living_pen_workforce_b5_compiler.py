"""Compiler batch-five qualification and native raster assertions."""
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from living_pen import workforce_b5_compiler as worker


class CompilerBatchFiveTests(unittest.TestCase):
    def test_arbitrary_language_refused_before_subprocess(self):
        with patch.object(worker.subprocess,"run") as run:
            with self.assertRaisesRegex(ValueError,"unknown"):
                worker.geometry("untrusted",Path("/tmp"),None)
            run.assert_not_called()

    def test_missing_trusted_profile_is_not_qualified(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in worker.NAMES:
                with self.subTest(name=name), self.assertRaises(FileNotFoundError):
                    worker.geometry(name,Path(tmp),None)

    @unittest.skipUnless(os.getenv("LIVING_PEN_B5_COMPILER_PROFILE"),
                         "isolated batch-five native compiler profiles absent")
    def test_actual_compilers_render_png(self):
        from PIL import Image
        from living_pen.workforce_proof import plan_points, write_png
        p=Path(os.environ["LIVING_PEN_B5_COMPILER_PROFILE"])
        for name in worker.NAMES:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp)
                points, meta=worker.geometry(name,root,p)
                receipt=write_png(plan_points(points),root/"proof.png")
                self.assertEqual(len(points),33)
                self.assertEqual(meta["executed"],name)
                self.assertFalse(meta["fallback"])
                self.assertEqual(len(meta["compiled_sha256"]),64)
                self.assertEqual(len(receipt["artifact_sha256"]),64)
                with Image.open(root/"proof.png") as image:
                    self.assertEqual(image.size,(256,256))
                    self.assertGreater(len(image.convert("RGB").getcolors(65536)),1)
