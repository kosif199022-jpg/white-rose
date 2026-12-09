"""اختبارات تحليل الفيديو (white_rose.video_analysis).

كل الفيديوهات تركيبية مولّدة بـ ffmpeg من مصادر lavfi
(ألوان ثابتة و``testsrc2``) داخل الاختبار نفسه — لا وسائط
حقيقية ولا ملفات خارجية.
"""
import os
import shutil
import subprocess
import tempfile
import unittest

from white_rose import video_analysis as va

FFMPEG = shutil.which("ffmpeg") is not None


def _run_ffmpeg(args):
    subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel",
                    "error", "-y"] + args, check=True)


def _color_video(path, color, seconds):
    _run_ffmpeg(["-f", "lavfi", "-i",
                 "color=c=%s:s=160x90:r=10:d=%s" % (color, seconds),
                 "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "10",
                 path])


def _concat_video(path, scenes):
    """فيديو من مشاهد لونية: scenes = [(color, seconds), ...]."""
    inputs = []
    for color, seconds in scenes:
        inputs += ["-f", "lavfi", "-i",
                   "color=c=%s:s=160x90:r=10:d=%s" % (color, seconds)]
    filt = "".join("[%d:v]" % i for i in range(len(scenes)))
    filt += "concat=n=%d:v=1:a=0[v]" % len(scenes)
    _run_ffmpeg(inputs + ["-filter_complex", filt, "-map", "[v]",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p",
                          "-r", "10", path])


@unittest.skipUnless(FFMPEG, "ffmpeg is not on PATH")
class VideoAnalysisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="video_analysis_tests_")
        cls.single = os.path.join(cls.tmp, "single.mp4")
        _color_video(cls.single, "red", 4)
        cls.two = os.path.join(cls.tmp, "two.mp4")
        _concat_video(cls.two, [("red", 2), ("blue", 2)])
        cls.three = os.path.join(cls.tmp, "three.mp4")
        # lime لا green: اسم green في ffmpeg هو (0,128,0) وسطوعه
        # ~75 كالأحمر فيكاد لا يُرى؛ lime (0,255,0) وسطوعه ~150.
        _concat_video(cls.three, [("red", 1), ("lime", 1), ("blue", 2)])
        cls.moving = os.path.join(cls.tmp, "moving.mp4")
        _run_ffmpeg(["-f", "lavfi", "-i",
                     "testsrc2=size=160x90:rate=10:duration=4",
                     "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "10",
                     cls.moving])
        cls.black = os.path.join(cls.tmp, "black.mp4")
        _color_video(cls.black, "black", 2)
        cls.not_video = os.path.join(cls.tmp, "note.txt")
        with open(cls.not_video, "w", encoding="utf-8") as fh:
            fh.write("this is not a video\n")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)


class SingleSceneTests(VideoAnalysisTests):
    def test_single_scene_one_segment_no_cuts(self):
        report = va.analyze_video(self.single)
        self.assertEqual(report["summary"]["segment_count"], 1)
        self.assertEqual(report["summary"]["cut_count"], 0)
        self.assertEqual(report["summary"]["cut_times"], [])
        self.assertEqual(len(report["segments"]), 1)

    def test_single_scene_summary_numbers(self):
        summary = va.analyze_video(self.single)["summary"]
        self.assertEqual(summary["total_duration"], 4.0)
        self.assertEqual(summary["frames_sampled"], 8)
        self.assertEqual(summary["longest_segment_s"], 4.0)
        self.assertEqual(summary["shortest_segment_s"], 4.0)
        self.assertEqual(summary["sample_fps"], 2.0)

    def test_single_scene_brightness_near_red(self):
        # أحمر (255,0,0): إضاءة BT.601 النظرية 76.25؛ yuv420p تقريبية.
        report = va.analyze_video(self.single)
        self.assertAlmostEqual(report["segments"][0]["brightness_mean"],
                               76.25, delta=3.0)
        self.assertAlmostEqual(report["summary"]["mean_brightness"],
                               76.25, delta=3.0)

    def test_static_scene_motion_zero(self):
        report = va.analyze_video(self.single)
        self.assertEqual(report["segments"][0]["motion_index"], 0.0)
        self.assertTrue(all(f["hist_diff"] == 0.0
                            for f in report["frames"]))

    def test_single_scene_frame_timestamps(self):
        frames = va.analyze_video(self.single)["frames"]
        self.assertEqual([f["t"] for f in frames],
                         [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5])
        self.assertTrue(all(f["is_cut"] is False for f in frames))


class TwoSceneTests(VideoAnalysisTests):
    def test_two_scenes_one_cut_at_two_seconds(self):
        report = va.analyze_video(self.two)
        self.assertEqual(report["summary"]["segment_count"], 2)
        self.assertEqual(report["summary"]["cut_count"], 1)
        self.assertEqual(report["summary"]["cut_times"], [2.0])

    def test_two_scenes_segment_boundaries(self):
        segments = va.analyze_video(self.two)["segments"]
        self.assertEqual([(s["start"], s["end"], s["duration"])
                          for s in segments],
                         [(0.0, 2.0, 2.0), (2.0, 4.0, 2.0)])
        self.assertEqual([s["frame_count"] for s in segments], [4, 4])

    def test_two_scenes_segment_brightness(self):
        # أحمر ~76.25 وأزرق (0,0,255) ~29.07 نظريًا.
        segments = va.analyze_video(self.two)["segments"]
        self.assertAlmostEqual(segments[0]["brightness_mean"], 76.25,
                               delta=3.0)
        self.assertAlmostEqual(segments[1]["brightness_mean"], 29.07,
                               delta=3.0)

    def test_two_scenes_mean_brightness(self):
        summary = va.analyze_video(self.two)["summary"]
        self.assertAlmostEqual(summary["mean_brightness"], 52.66,
                               delta=3.0)
        self.assertEqual(summary["longest_segment_s"], 2.0)
        self.assertEqual(summary["shortest_segment_s"], 2.0)

    def test_cut_frame_has_full_hist_diff(self):
        frames = va.analyze_video(self.two)["frames"]
        cut = [f for f in frames if f["is_cut"]]
        self.assertEqual(len(cut), 1)
        self.assertEqual(cut[0]["t"], 2.0)
        self.assertEqual(cut[0]["hist_diff"], 1.0)
        self.assertEqual(cut[0]["cut_score"], 1.0)

    def test_high_threshold_hides_cut(self):
        report = va.analyze_video(self.two, cut_threshold=1.0)
        self.assertEqual(report["summary"]["cut_count"], 0)
        self.assertEqual(report["summary"]["segment_count"], 1)

    def test_sample_fps_changes_frame_count(self):
        report = va.analyze_video(self.two, sample_fps=4.0)
        self.assertEqual(report["summary"]["frames_sampled"], 16)
        self.assertEqual(report["summary"]["segment_count"], 2)
        self.assertEqual(report["summary"]["cut_times"], [2.0])


class ThreeSceneMotionTests(VideoAnalysisTests):
    def test_three_scenes_two_cuts(self):
        report = va.analyze_video(self.three)
        self.assertEqual(report["summary"]["segment_count"], 3)
        self.assertEqual(report["summary"]["cut_count"], 2)
        self.assertEqual(report["summary"]["cut_times"], [1.0, 2.0])
        self.assertEqual([s["duration"] for s in report["segments"]],
                         [1.0, 1.0, 2.0])
        self.assertEqual(report["summary"]["longest_segment_s"], 2.0)
        self.assertEqual(report["summary"]["shortest_segment_s"], 1.0)

    def test_moving_scene_motion_positive_no_cuts(self):
        report = va.analyze_video(self.moving)
        self.assertEqual(report["summary"]["segment_count"], 1)
        self.assertEqual(report["summary"]["cut_count"], 0)
        self.assertGreater(report["segments"][0]["motion_index"], 0.01)
        self.assertTrue(any(f["hist_diff"] > 0.0
                            for f in report["frames"]))

    def test_dark_segment_warns(self):
        report = va.analyze_video(self.black)
        self.assertTrue(report["ok"])
        self.assertTrue(any(f["code"] == "segment-dark"
                            for f in report["findings"]))
        self.assertEqual(report["segments"][0]["brightness_mean"], 0.0)


class ErrorTests(VideoAnalysisTests):
    def test_missing_file_raises_filenotfound(self):
        missing = os.path.join(self.tmp, "does-not-exist.mp4")
        with self.assertRaises(FileNotFoundError):
            va.analyze_video(missing)

    def test_missing_file_message_names_path(self):
        missing = os.path.join(self.tmp, "does-not-exist.mp4")
        with self.assertRaises(FileNotFoundError) as ctx:
            va.analyze_video(missing)
        self.assertIn("does-not-exist.mp4", str(ctx.exception))
        self.assertIn("video_analysis", str(ctx.exception))

    def test_non_video_file_rejected(self):
        with self.assertRaises(ValueError):
            va.analyze_video(self.not_video)

    def test_empty_path_rejected(self):
        with self.assertRaises(ValueError):
            va.analyze_video("")
        with self.assertRaises(ValueError):
            va.analyze_video(None)

    def test_bad_sample_fps_rejected(self):
        with self.assertRaises(ValueError):
            va.analyze_video(self.single, sample_fps=0)
        with self.assertRaises(ValueError):
            va.analyze_video(self.single, sample_fps=-1)

    def test_bad_cut_threshold_rejected(self):
        with self.assertRaises(ValueError):
            va.analyze_video(self.single, cut_threshold=0)
        with self.assertRaises(ValueError):
            va.analyze_video(self.single, cut_threshold=1.5)
        with self.assertRaises(ValueError):
            va.analyze_video(self.single, cut_threshold=-0.1)


class DeterminismReportTests(VideoAnalysisTests):
    def test_analysis_is_deterministic(self):
        first = va.analyze_video(self.two)
        second = va.analyze_video(self.two)
        self.assertEqual(first, second)

    def test_report_shape_and_text(self):
        report = va.analyze_video(self.two)
        self.assertEqual(report["capability"], "visual.video_analysis")
        self.assertTrue(report["ok"])
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["width"], 160)
        self.assertEqual(report["height"], 90)
        self.assertIn("مقطعًا", report["text"])
        self.assertIn("مقطع 0: 0.0s", report["text"])
        self.assertIn("مقطع 1: 2.0s", report["text"])

    def test_handler_registered_and_runs(self):
        result = va.HANDLERS["visual.video_analysis"](
            {"path": self.two})
        self.assertEqual(result["capability"], "visual.video_analysis")
        self.assertEqual(result["summary"]["segment_count"], 2)

    def test_handler_bad_payload_rejected(self):
        with self.assertRaises(ValueError):
            va.HANDLERS["visual.video_analysis"]({})
        with self.assertRaises(ValueError):
            va.HANDLERS["visual.video_analysis"]("not a dict")
        with self.assertRaises(FileNotFoundError):
            va.HANDLERS["visual.video_analysis"](
                {"path": os.path.join(self.tmp, "nope.mp4")})

    def test_info_names_capability(self):
        self.assertIn("visual.video_analysis", va.INFO)
        purpose, inputs = va.INFO["visual.video_analysis"]
        self.assertIn("ffmpeg", purpose)
        self.assertEqual(inputs, "path")

    def test_bad_plan_rejected(self):
        with self.assertRaises(ValueError):
            va.video_analysis_check({"kind": "nope"})
        with self.assertRaises(ValueError):
            va.video_analysis_report({})

    def test_plan_and_report_agree(self):
        plan = va.video_analysis_plan(self.two)
        report = va.video_analysis_report(plan)
        self.assertEqual(report["segments"], plan["segments"])
        self.assertEqual(report["summary"], plan["summary"])
        self.assertEqual(report["frames"], plan["frames"])


if __name__ == "__main__":
    unittest.main()
