"""اختبارات فحص التسليم (white_rose.delivery_check).

تولّد ملفات الاختبار بـ ffmpeg (lavfi) في مجلد مؤقت؛
لا تعتمد على أي ملف خارجي.
"""
import json
import os
import subprocess
import tempfile
import unittest

from white_rose import core
from white_rose import delivery_check as dc


def _ffmpeg(*args):
    done = subprocess.run(["ffmpeg", "-v", "error", "-y", *args],
                          capture_output=True, text=True, timeout=120)
    if done.returncode != 0:
        raise RuntimeError("ffmpeg fixture failed: %s" % done.stderr[:300])


def _tone_wav(path, seconds=2.0, freq=440.0, volume=2.44):
    # نغمة جيبية؛ مصدر sine في lavfi بسعة 1/8، فالحجم 2.44
    # يقيس ≈ -14 LUFS (الهدف الافتراضي)، و0.1 يقيس ≈ -41.8.
    _ffmpeg("-f", "lavfi", "-i",
            "sine=frequency=%g:sample_rate=48000:duration=%g"
            % (freq, seconds),
            "-af", "volume=%g" % volume, path)


def _mp4(path, seconds=2.0, width=252, height=448, fps=20,
         with_audio=True, black_first=False, volume=2.44):
    video = ("color=c=black:s=%dx%d:r=%d:d=%g" % (width, height, fps, seconds)
             if black_first else
             "testsrc=s=%dx%d:r=%d:d=%g" % (width, height, fps, seconds))
    args = ["-f", "lavfi", "-i", video]
    if with_audio:
        wav = path + ".wav"
        _tone_wav(wav, seconds=seconds, volume=volume)
        args += ["-i", wav]
    args += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-t", str(seconds)]
    if with_audio:
        args += ["-c:a", "aac", "-shortest"]
    args.append(path)
    _ffmpeg(*args)


class DeliveryCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def _file(self, name):
        return os.path.join(self.dir, name)

    def test_clean_mp4_with_audio_ships(self):
        path = self._file("clean.mp4")
        _mp4(path)
        plan = dc.delivery_check_plan(path, {"width": 252, "height": 448,
                                             "fps": 20, "duration_s": 2.0})
        self.assertTrue(plan["ok"], plan["findings"])
        self.assertEqual(plan["measured"]["width"], 252)
        self.assertEqual(plan["measured"]["codec"], "h264")
        self.assertTrue(plan["measured"]["audio"])
        self.assertIsNotNone(plan["measured"]["loudness"])
        self.assertIn("input_i", plan["measured"]["loudness"])

    def test_no_audio_is_warning_not_error(self):
        path = self._file("silent.mp4")
        _mp4(path, with_audio=False)
        plan = dc.delivery_check_plan(path)
        self.assertTrue(plan["ok"])
        self.assertTrue(any(f["code"] == "no-audio"
                            for f in plan["findings"]))
        self.assertIsNone(plan["measured"]["loudness"])

    def test_wrong_dimensions_are_error(self):
        path = self._file("wrong.mp4")
        _mp4(path)
        plan = dc.delivery_check_plan(path, {"width": 1080, "height": 1920})
        self.assertFalse(plan["ok"])
        self.assertTrue(any(f["code"] == "width-mismatch"
                            for f in plan["findings"]))
        self.assertTrue(any(f["code"] == "height-mismatch"
                            for f in plan["findings"]))

    def test_black_first_frame_is_error(self):
        path = self._file("black.mp4")
        _mp4(path, black_first=True)
        plan = dc.delivery_check_plan(path)
        self.assertFalse(plan["ok"])
        self.assertTrue(any(f["code"] == "black-first-frame"
                            for f in plan["findings"]))

    def test_loudness_off_target_is_error(self):
        path = self._file("loud.mp4")
        _mp4(path, volume=0.1)
        plan = dc.delivery_check_plan(path, {"loudness_lufs": -14.0,
                                             "loudness_tol": 0.1})
        loud = plan["measured"]["loudness"]
        self.assertIsNotNone(loud)
        # النغمة -20 dBFS بعيدة عن -14 LUFS بأكثر من 0.1.
        self.assertTrue(any(f["code"] == "loudness-off"
                            for f in plan["findings"]))

    def test_missing_file_raises(self):
        with self.assertRaises(ValueError):
            dc.delivery_check_plan(os.path.join(self.dir, "nope.mp4"))

    def test_text_report_names_verdict(self):
        path = self._file("clean.mp4")
        _mp4(path)
        text = dc.delivery_check_text(dc.delivery_check_plan(path))
        self.assertIn("252x448", text)
        self.assertIn("يُسلَّم", text)


class RegistryTests(unittest.TestCase):
    def test_handler_registered_and_runs(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "x.mp4")
            _mp4(path)
            result = core.execute("edit.delivery_check",
                                  {"path": path})
            self.assertEqual(result["capability"], "edit.delivery_check")
            self.assertIn("measured", result["result"])

    def test_plan_selects_capability(self):
        picked = core.plan("افحص ملف التسليم قبل إرساله")
        ids = [s["id"] for s in picked["steps"]]
        self.assertIn("edit.delivery_check", ids)


if __name__ == "__main__":
    unittest.main()
