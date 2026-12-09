"""اختبارات إعادة الترميز المتقدمة (white_rose.reencode).

تولّد ملفات الاختبار بـ ffmpeg (lavfi) في مجلد مؤقت؛
لا تعتمد على أي ملف خارجي.
"""
import hashlib
import json
import os
import subprocess
import tempfile
import unittest

from white_rose import reencode as re


def _ffmpeg(*args):
    done = subprocess.run(["ffmpeg", "-v", "error", "-y", *args],
                          capture_output=True, text=True, timeout=180)
    if done.returncode != 0:
        raise RuntimeError("ffmpeg fixture failed: %s" % done.stderr[:300])


def _mp4(path, seconds=2.0, width=252, height=448, fps=20,
         with_audio=True, vcodec="libx264", audio_rate=48000,
         audio_channels=2):
    args = ["-f", "lavfi", "-i",
            "testsrc=s=%dx%d:r=%d:d=%g" % (width, height, fps, seconds)]
    if with_audio:
        args += ["-f", "lavfi", "-i",
                 "sine=frequency=440:sample_rate=%d:duration=%g"
                 % (audio_rate, seconds)]
    args += ["-c:v", vcodec, "-pix_fmt", "yuv420p", "-t", str(seconds)]
    if with_audio:
        args += ["-c:a", "aac", "-ac", str(audio_channels),
                 "-shortest"]
    args.append(path)
    _ffmpeg(*args)


class ReencodeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name
        self.src = os.path.join(self.dir, "src.mp4")
        _mp4(self.src)

    def tearDown(self):
        self.tmp.cleanup()

    def _file(self, name):
        return os.path.join(self.dir, name)

    def _plan(self, name="out.mp4", options=None):
        return re.reencode_plan(self.src, self._file(name), options)

    # ---------------------------------------------------------- الخطة

    def test_default_plan_is_libx264_crf23_audio_copy(self):
        plan = self._plan()
        opts = plan["options"]
        self.assertEqual(opts["video_codec"], "libx264")
        self.assertEqual(opts["codec_name"], "h264")
        self.assertEqual(opts["crf"], 23)
        self.assertIsNone(opts["video_bitrate"])
        self.assertEqual(opts["audio"], "copy")
        self.assertEqual(opts["preset"], "medium")
        self.assertTrue(opts["faststart"])
        self.assertEqual(plan["before"]["video"]["width"], 252)
        self.assertEqual(plan["before"]["video"]["height"], 448)
        self.assertIsNotNone(plan["before"]["audio"])

    def test_plan_rejects_unknown_codec(self):
        with self.assertRaises(ValueError) as ctx:
            self._plan(options={"video_codec": "libx999"})
        self.assertIn("video_codec", str(ctx.exception))

    def test_plan_rejects_crf_out_of_range(self):
        with self.assertRaises(ValueError):
            self._plan(options={"crf": 52})
        with self.assertRaises(ValueError):
            self._plan(options={"crf": -1})

    def test_plan_rejects_crf_and_bitrate_together(self):
        with self.assertRaises(ValueError) as ctx:
            self._plan(options={"crf": 23, "video_bitrate": "2M"})
        self.assertIn("crf", str(ctx.exception))

    def test_plan_rejects_bad_bitrate_format(self):
        with self.assertRaises(ValueError):
            self._plan(options={"video_bitrate": "fast"})

    def test_plan_rejects_odd_dimension(self):
        with self.assertRaises(ValueError):
            self._plan(options={"width": 251})

    def test_plan_rejects_preset_for_vp9(self):
        with self.assertRaises(ValueError):
            self._plan(options={"video_codec": "libvpx-vp9",
                                "preset": "slow"})

    def test_plan_rejects_fill_without_both_dims(self):
        with self.assertRaises(ValueError):
            self._plan(options={"width": 128, "resize_mode": "fill"})

    def test_plan_rejects_aac_audio_without_source_audio(self):
        silent = self._file("silent.mp4")
        _mp4(silent, with_audio=False)
        with self.assertRaises(ValueError) as ctx:
            re.reencode_plan(silent, self._file("o2.mp4"),
                             {"audio": "aac"})
        self.assertIn("no audio", str(ctx.exception))

    def test_plan_missing_source_is_clear_error(self):
        with self.assertRaises(ValueError) as ctx:
            re.reencode_plan(self._file("nope.mp4"),
                             self._file("o.mp4"))
        self.assertIn("no such file", str(ctx.exception))

    def test_plan_output_must_be_new_mp4(self):
        with self.assertRaises(ValueError):
            re.reencode_plan(self.src, self._file("o.webm"))
        existing = self._file("exists.mp4")
        _mp4(existing)
        with self.assertRaises(ValueError) as ctx:
            re.reencode_plan(self.src, existing)
        self.assertIn("already exists", str(ctx.exception))

    def test_plan_command_contains_requested_options(self):
        plan = self._plan(options={"video_codec": "libx265", "crf": 28,
                                   "preset": "slow", "width": 126,
                                   "height": 224, "fps": 10,
                                   "audio": "aac",
                                   "audio_bitrate": "96k",
                                   "audio_rate": 44100,
                                   "audio_channels": 1})
        cmd = re.reencode_command(plan)
        self.assertIn("libx265", cmd)
        self.assertIn("28", cmd)
        self.assertIn("slow", cmd)
        self.assertIn("96k", cmd)
        self.assertIn("44100", cmd)
        self.assertTrue(any("fps=10" in part for part in cmd))
        self.assertIn("aac", cmd)
        self.assertNotIn("copy", cmd)

    # ---------------------------------------------------------- التنفيذ

    def test_reencode_changes_resolution_fit(self):
        out = self._file("small.mp4")
        result = re.reencode(self.src, out,
                             {"width": 126, "height": 224})
        after = result["after"]["video"]
        self.assertEqual((after["width"], after["height"]),
                         (126, 224))
        self.assertEqual(after["codec"], "h264")
        self.assertTrue(result["ok"])
        self.assertTrue(all(result["checks"].values()))

    def test_reencode_fill_pads_to_exact_dims(self):
        out = self._file("fill.mp4")
        result = re.reencode(self.src, out,
                             {"width": 128, "height": 128,
                              "resize_mode": "fill"})
        after = result["after"]["video"]
        self.assertEqual((after["width"], after["height"]),
                         (128, 128))
        self.assertTrue(result["checks"]["resolution"])

    def test_reencode_width_only_keeps_aspect(self):
        out = self._file("wonly.mp4")
        result = re.reencode(self.src, out, {"width": 126})
        after = result["after"]["video"]
        self.assertEqual(after["width"], 126)
        # 252x448 → 126x224 بحفظ النسبة.
        self.assertEqual(after["height"], 224)

    def test_reencode_changes_codec_and_crf(self):
        out = self._file("hevc.mp4")
        result = re.reencode(self.src, out,
                             {"video_codec": "libx265", "crf": 30,
                              "preset": "veryfast"})
        self.assertEqual(result["after"]["video"]["codec"], "hevc")
        self.assertTrue(result["checks"]["video_codec"])

    def test_reencode_vp9(self):
        out = self._file("vp9.mp4")
        result = re.reencode(self.src, out,
                             {"video_codec": "libvpx-vp9", "crf": 36,
                              "cpu_used": 5, "width": 126,
                              "height": 224})
        self.assertEqual(result["after"]["video"]["codec"], "vp9")
        self.assertEqual((result["after"]["video"]["width"],
                          result["after"]["video"]["height"]),
                         (126, 224))

    def test_reencode_bitrate_mode(self):
        out = self._file("abr.mp4")
        result = re.reencode(self.src, out,
                             {"video_bitrate": "800k",
                              "maxrate": "1000k"})
        self.assertEqual(result["after"]["video"]["codec"], "h264")
        self.assertIsNone(result["options"]["crf"])
        self.assertEqual(result["options"]["video_bitrate"], "800k")
        self.assertTrue(result["ok"])

    def test_reencode_changes_fps(self):
        out = self._file("fps10.mp4")
        result = re.reencode(self.src, out, {"fps": 10})
        self.assertAlmostEqual(result["after"]["video"]["fps"], 10.0,
                               places=1)
        self.assertTrue(result["checks"]["fps"])

    def test_audio_copy_keeps_codec_and_payload(self):
        out = self._file("copied.mp4")
        result = re.reencode(self.src, out, {"audio": "copy"})
        self.assertEqual(result["after"]["audio"]["codec"], "aac")
        self.assertTrue(result["checks"]["audio"])
        self.assertTrue(result["checks"]["audio_payload"])
        self.assertEqual(result["source_audio_payload_sha256"],
                         result["output_audio_payload_sha256"])

    def test_audio_aac_reencode_with_options(self):
        out = self._file("aac.mp4")
        result = re.reencode(self.src, out,
                             {"audio": "aac", "audio_bitrate": "96k",
                              "audio_rate": 44100, "audio_channels": 1})
        audio = result["after"]["audio"]
        self.assertEqual(audio["codec"], "aac")
        self.assertEqual(audio["sample_rate"], 44100)
        self.assertEqual(audio["channels"], 1)
        self.assertTrue(result["checks"]["audio_rate"])
        self.assertTrue(result["checks"]["audio_channels"])

    def test_audio_none_drops_stream(self):
        out = self._file("noaudio.mp4")
        result = re.reencode(self.src, out, {"audio": "none"})
        self.assertIsNone(result["after"]["audio"])
        self.assertTrue(result["checks"]["audio"])

    def test_reencode_silent_source_with_copy_warns(self):
        silent = self._file("silent.mp4")
        _mp4(silent, with_audio=False)
        out = self._file("silent-out.mp4")
        result = re.reencode(silent, out, {"audio": "copy"})
        self.assertIsNone(result["after"]["audio"])
        self.assertTrue(result["ok"])
        self.assertTrue(any(f["code"] == "copy-no-source-audio"
                            for f in result["check_findings"]))

    # ---------------------------------------------------------- التقرير

    def test_report_hash_is_deterministic(self):
        out1 = self._file("d1.mp4")
        out2 = self._file("d2.mp4")
        opts = {"width": 126, "height": 224, "crf": 28}
        r1 = re.reencode(self.src, out1, opts)
        r2 = re.reencode(self.src, out2, opts)
        self.assertEqual(r1["report_sha256"], r2["report_sha256"])
        # الهاش من بيانات التقرير لا من بايتات MP4: بايتات الملفين
        # قد تطابق هنا، لكن الهاش لا يعتمد عليها أصلًا.
        from pathlib import Path
        blob1 = hashlib.sha256(Path(out1).read_bytes()).hexdigest()
        blob2 = hashlib.sha256(Path(out2).read_bytes()).hexdigest()
        self.assertEqual(r1["report_sha256"],
                         re.report_sha256(r1["before"], r1["after"],
                                          r1["options"],
                                          r1["checks"]))

    def test_before_probe_matches_source_and_after_matches_output(self):
        out = self._file("probe.mp4")
        result = re.reencode(self.src, out,
                             {"width": 126, "height": 224, "fps": 10})
        before = result["before"]
        self.assertEqual((before["video"]["width"],
                          before["video"]["height"]), (252, 448))
        self.assertAlmostEqual(before["video"]["fps"], 20.0, places=1)
        fresh = re.probe_media(out)
        self.assertEqual(fresh["video"]["width"],
                         result["after"]["video"]["width"])
        self.assertEqual(fresh["video"]["height"],
                         result["after"]["video"]["height"])
        self.assertEqual(fresh["video"]["codec"],
                         result["after"]["video"]["codec"])
        self.assertEqual(fresh["audio"]["codec"],
                         result["after"]["audio"]["codec"])

    def test_report_text_mentions_source_and_output(self):
        out = self._file("txt.mp4")
        result = re.reencode(self.src, out, {"crf": 30})
        self.assertIn("إعادة ترميز", result["text"])
        self.assertIn("libx264", result["text"])
        self.assertIn("30", result["text"])

    def test_handler_runs_via_registry(self):
        out = self._file("handler.mp4")
        result = re.HANDLERS["edit.reencode"](
            {"source": self.src, "output": out,
             "options": {"width": 126, "height": 224}})
        self.assertTrue(result["ok"])
        self.assertEqual(result["capability"], "edit.reencode")
        self.assertIn("edit.reencode", re.INFO)


if __name__ == "__main__":
    unittest.main()
