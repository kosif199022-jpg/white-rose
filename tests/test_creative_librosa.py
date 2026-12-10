import importlib.util
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch

from white_rose import creative_librosa as audio, creative_seven as scene


class LibrosaCreativeTests(unittest.TestCase):
    def test_disabled_dependency_cannot_silently_fall_back(self):
        with patch.dict(sys.modules,{"librosa":None}):
            with self.assertRaisesRegex(ValueError,"requires librosa 0.11.0"):
                audio.analyze([],rate=24000,fps=24,first_frame=12,last_frame=35)

    @unittest.skipUnless(importlib.util.find_spec("librosa"),"optional native Librosa runtime")
    def test_native_peak_moves_with_original_recording(self):
        import numpy as np

        if __import__("librosa").__version__!=audio.TESTED_VERSION:
            self.skipTest("optional runtime version not 0.11.0")
        maker=Path(__file__).resolve().parents[1]/"examples/creative-seven/make_score.py"
        with tempfile.TemporaryDirectory() as root:
            wav=Path(root)/"score.wav"
            runpy.run_path(str(maker))["make"](wav)
            original=scene.soundtrack(wav)
            def analyze(y):
                return audio.analyze(y,rate=24000,fps=24,first_frame=12,last_frame=35)
            checks=(-6000,0,6000)
            marked=[]
            for delay in checks:
                report=analyze(np.roll(original,delay))
                self.assertEqual(report["engine"],"librosa")
                pick=max(report["ticks"],key=lambda q:q["strength"])
                self.assertEqual(pick["sample"]%audio.HOP,0)
                marked.append(pick)
            self.assertEqual([m["frame"] for m in marked],[18,24,30])
            self.assertEqual([marked[i+1]["sample"]-marked[i]["sample"] for i in (0,1)],[6000,6000])
            self.assertEqual(analyze(np.zeros_like(original))["ticks"],[])
