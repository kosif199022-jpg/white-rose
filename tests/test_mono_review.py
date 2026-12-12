import struct
import tempfile
import unittest
import wave
from pathlib import Path
from white_rose import mono_review


class MonoReviewTests(unittest.TestCase):
    def wave_file(self, windows, channels=2):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        p = Path(tmp.name)/"sound.wav"
        with wave.open(str(p), "wb") as f:
            f.setparams((channels, 2, 8000, 0, "NONE", "not compressed"))
            for left, right, frames in windows:
                sample = struct.pack("<hh", left, right) if channels == 2 else struct.pack("<h", left)
                f.writeframes(sample * frames)
        return p

    def test_identifies_inversion_not_hard_pan_or_silence(self):
        p = self.wave_file([(2000,2000,800), (2000,-2000,800), (2000,0,800),
                            (0,0,800), (2000,-2000,100)])
        r = mono_review.audit(p)
        self.assertFalse(r["passed"])
        self.assertEqual([i["status"] for i in r["windows"]],
                         ["ok","cancelled","ok","quiet","cancelled"])
        self.assertEqual(r["loss_ranges_samples"], [[800,1600],[3200,3300]])
        self.assertEqual(r["windows"][0]["fold_change_db"], 0.0)
        self.assertAlmostEqual(r["windows"][2]["fold_change_db"], -3.0103, places=4)
        self.assertIsNone(r["windows"][1]["fold_change_db"])

    def test_finds_heavy_nonzero_loss(self):
        r = mono_review.audit(self.wave_file([(4000,-3800,800)]))
        self.assertEqual(r["windows"][0]["status"], "loss")
        self.assertLess(r["windows"][0]["fold_change_db"], -25)

    def test_requires_a_measurable_stereo_window(self):
        self.assertIsNone(mono_review.audit(self.wave_file([(0,0,800)]))["passed"])
        with self.assertRaisesRegex(ValueError, "stereo"):
            mono_review.audit(self.wave_file([(2000,0,800)], channels=1))

    def test_detects_truncated_file_and_refuses_invalid_window(self):
        p = self.wave_file([(2000,0,800)])
        with self.assertRaisesRegex(ValueError, "window"):
            mono_review.audit(p, window_ms=0)
        p.write_bytes(p.read_bytes()[:-3])
        with self.assertRaisesRegex(ValueError, "truncated"):
            mono_review.audit(p)
