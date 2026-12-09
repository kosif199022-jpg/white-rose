"""اختبارات تصدير TikTok HD وطبيب التصدير (white_rose.export_hd).

تولّد ملفات الاختبار بـ ffmpeg (lavfi) في مجلد مؤقت؛
لا تعتمد على أي ملف خارجي.
"""
import os
import subprocess
import tempfile
import unittest

from white_rose import export_hd as hd


def _ffmpeg(*args):
    done = subprocess.run(["ffmpeg", "-v", "error", "-y", *args],
                          capture_output=True, text=True, timeout=300)
    if done.returncode != 0:
        raise RuntimeError("ffmpeg fixture failed: %s" % done.stderr[:300])


def _tone_wav(path, seconds=1.0, freq=440.0):
    _ffmpeg("-f", "lavfi", "-i",
            "sine=frequency=%g:sample_rate=48000:duration=%g"
            % (freq, seconds), path)


def _mp4(path, seconds=1.0, width=252, height=448, fps=20,
         with_audio=True, source="testsrc", audio_seconds=None):
    if source.startswith("color"):
        video = "%s:s=%dx%d:r=%d:d=%g" % (source, width, height, fps,
                                          seconds)
    else:
        video = "%s=s=%dx%d:r=%d:d=%g" % (source, width, height, fps,
                                          seconds)
    args = ["-f", "lavfi", "-i", video]
    if with_audio:
        wav = path + ".wav"
        _tone_wav(wav, seconds=(audio_seconds if audio_seconds
                                is not None else seconds))
        args += ["-i", wav]
    args += ["-c:v", "libx264", "-pix_fmt", "yuv420p",
             "-t", str(seconds)]
    if with_audio:
        args += ["-c:a", "aac"]
        if audio_seconds is None:
            args += ["-shortest"]
    args.append(path)
    _ffmpeg(*args)


def _codes(check):
    return [f["code"] for f in check["findings"]]


class ExportHdPlanTests(unittest.TestCase):
    def test_command_is_tiktok_hd(self):
        cmd = hd.export_hd_command("in.mp4", "out.mp4")
        self.assertEqual(cmd[0], "ffmpeg")
        self.assertIn("libx264", cmd)
        self.assertIn("1080:1920", cmd[cmd.index("-vf") + 1])
        self.assertEqual(cmd[cmd.index("-r") + 1], "60")
        self.assertEqual(cmd[cmd.index("-crf") + 1], "15")
        self.assertEqual(cmd[cmd.index("-profile:v") + 1], "high")
        self.assertEqual(cmd[cmd.index("-level") + 1], "4.2")
        self.assertEqual(cmd[cmd.index("-maxrate") + 1], "15M")
        self.assertEqual(cmd[cmd.index("-preset") + 1], "slow")
        self.assertIn("+faststart", cmd)
        self.assertIn("bt709", cmd[cmd.index("-x264-params") + 1])
        self.assertEqual(cmd[-1], "out.mp4")

    def test_command_with_external_audio_maps_it(self):
        cmd = hd.export_hd_command("in.mp4", "out.mp4", "voice.wav")
        self.assertIn("voice.wav", cmd)
        self.assertIn("-shortest", cmd)
        self.assertEqual(cmd[cmd.index("-ac") + 1], "2")

    def test_plan_carries_size_budget(self):
        plan = hd.export_hd_plan("in.mp4", "out.mp4", duration_s=60.0)
        self.assertEqual(plan["capability"], "edit.export_hd")
        self.assertEqual(plan["spec"]["width"], 1080)
        self.assertEqual(plan["spec"]["height"], 1920)
        self.assertAlmostEqual(plan["size_budget_mbps"],
                               72 * 1024 * 1024 * 8 / 60.0 / 1e6,
                               places=2)

    def test_plan_rejects_bad_duration(self):
        with self.assertRaises(ValueError):
            hd.export_hd_plan("in.mp4", "out.mp4", duration_s=0)


class ExportDoctorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def _file(self, name):
        return os.path.join(self.dir, name)

    def test_end_to_end_export_passes_doctor(self):
        src = self._file("src.mp4")
        _mp4(src, seconds=1.0, width=270, height=480, fps=30)
        out = self._file("hd.mp4")
        plan = hd.export_hd_plan(src, out, duration_s=1.0)
        done = subprocess.run(plan["command"], capture_output=True,
                              text=True, timeout=300)
        self.assertEqual(done.returncode, 0, done.stderr[-500:])
        check = hd.export_doctor_check(out, expect_audio=True,
                                       min_duration_s=0.5)
        self.assertTrue(check["ok"], check["findings"])
        self.assertEqual(check["measured"]["width"], 1080)
        self.assertEqual(check["measured"]["height"], 1920)
        self.assertEqual(check["measured"]["fps"], 60)
        self.assertEqual(check["measured"]["codec"], "h264")
        self.assertEqual(check["measured"]["profile"], "High")
        self.assertTrue(check["checks"]["faststart"])
        self.assertTrue(check["checks"]["color"])
        self.assertTrue(check["checks"]["size_under_72mb"])
        self.assertTrue(check["checks"]["av_duration_match"])
        text = hd.export_doctor_text(check)
        self.assertIn("1080x1920", text)
        self.assertIn("يُسلَّم", text)

    def test_wrong_dimensions_fail_with_reason(self):
        path = self._file("wrong.mp4")
        _mp4(path)
        check = hd.export_doctor_check(path)
        self.assertFalse(check["ok"])
        self.assertIn("resolution-mismatch", _codes(check))
        self.assertFalse(check["checks"]["resolution"])

    def test_black_first_frame_fails(self):
        path = self._file("black.mp4")
        _mp4(path, source="color=c=black")
        check = hd.export_doctor_check(path)
        self.assertFalse(check["ok"])
        self.assertIn("black-first-frame", _codes(check))

    def test_loop_closes_on_constant_frame(self):
        path = self._file("still.mp4")
        _mp4(path, source="color=c=red", fps=30)
        check = hd.export_doctor_check(path, loop=True)
        self.assertTrue(check["checks"]["loop_closes"])
        self.assertEqual(check["measured"]["loop_mean_diff"], 0.0)

    def test_loop_open_on_changing_frames(self):
        path = self._file("moving.mp4")
        _mp4(path, seconds=1.0, fps=30)
        check = hd.export_doctor_check(path, loop=True)
        self.assertFalse(check["checks"]["loop_closes"])
        self.assertIn("loop-open", _codes(check))

    def test_audio_video_duration_mismatch_fails(self):
        path = self._file("mismatch.mp4")
        _mp4(path, seconds=2.0, audio_seconds=1.0)
        check = hd.export_doctor_check(path)
        self.assertIn("av-duration-mismatch", _codes(check))
        self.assertGreater(check["measured"]["av_duration_gap_s"],
                           0.5)

    def test_missing_file_raises(self):
        with self.assertRaises(ValueError):
            hd.export_doctor_check(os.path.join(self.dir, "nope.mp4"))

    def test_handler_doctor_and_plan(self):
        path = self._file("h.mp4")
        _mp4(path)
        result = hd.HANDLERS["edit.export_hd"]({"path": path})
        self.assertIn("text", result)
        self.assertIn("checks", result)
        plan = hd.HANDLERS["edit.export_hd"](
            {"input": "a.mp4", "output": "b.mp4"})
        self.assertEqual(plan["capability"], "edit.export_hd")
        with self.assertRaises(ValueError):
            hd.HANDLERS["edit.export_hd"]({"nope": 1})

    def test_registry_info(self):
        self.assertIn("edit.export_hd", hd.INFO)
        self.assertIn("TikTok HD", hd.INFO["edit.export_hd"][0])


if __name__ == "__main__":
    unittest.main()
