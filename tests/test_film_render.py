"""اختبارات رندر الفيلم الفعلي (white_rose.film_render)."""
import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path

from white_rose import film_render as fr

DEMO_PLAN = {
    "width": 240, "height": 426, "fps": 5,
    "shots": [
        {"label": "فجر وردي", "duration_s": 1.0,
         "background": "#0f172a",
         "elements": [
             {"type": "stroke",
              "points": [[20, 300], [120, 200], [220, 300]],
              "color": "#14b8a6", "radius": 4,
              "start": 0.0, "end": 1.0},
             {"type": "circle", "center": [120, 120], "radius": 30,
              "color": "#f8fafc", "fill": True,
              "start": 0.0, "end": 0.6},
             {"type": "text", "text": "صباح الورد",
              "position": [120, 380], "size": 28,
              "color": "#f8fafc", "start": 0.0, "end": 1.0}]},
        {"label": "قلب مطمئن", "duration_s": 1.0,
         "background": "#14b8a6",
         "elements": [
             {"type": "rect", "box": [40, 150, 200, 280],
              "color": "#f8fafc", "fill": False,
              "start": 0.0, "end": 1.0},
             {"type": "line", "points": [[40, 360], [200, 360]],
              "color": "#0f172a", "width": 4,
              "start": 0.2, "end": 0.8},
             {"type": "text", "text": "الطمأنينة",
              "position": [120, 213], "size": 28,
              "color": "#0f172a", "start": 0.0, "end": 1.0}]},
    ],
}


class PlanTests(unittest.TestCase):
    def test_plan_counts(self):
        plan = fr.film_render_plan(DEMO_PLAN)
        self.assertEqual(plan["kind"], fr.RENDER_KIND)
        self.assertEqual(plan["width"], 240)
        self.assertEqual(plan["height"], 426)
        self.assertEqual(plan["fps"], 5)
        self.assertEqual(plan["shot_count"], 2)
        self.assertEqual(plan["total_frames"], 10)
        self.assertEqual(plan["duration_s"], 2.0)
        self.assertEqual(plan["shots"][0]["frames"], 5)
        self.assertEqual(plan["text_elements"], 2)
        self.assertEqual(plan["arabic_text_elements"], 2)
        self.assertTrue(plan["arabic_font"])

    def test_plan_defaults(self):
        plan = fr.film_render_plan(
            {"shots": [{"label": "واحدة", "duration_s": 1.0}]})
        self.assertEqual((plan["width"], plan["height"], plan["fps"]),
                         (480, 854, 10))
        self.assertEqual(plan["total_frames"], 10)

    def test_plan_no_shots_rejected(self):
        with self.assertRaises(ValueError):
            fr.film_render_plan({"shots": []})

    def test_plan_odd_dimensions_rejected(self):
        with self.assertRaises(ValueError):
            fr.film_render_plan({"width": 241, "height": 426,
                                 "shots": DEMO_PLAN["shots"]})
        with self.assertRaises(ValueError):
            fr.film_render_plan({"width": 240, "height": 425,
                                 "shots": DEMO_PLAN["shots"]})

    def test_plan_dimensions_capped(self):
        with self.assertRaises(ValueError):
            fr.film_render_plan({"width": 482, "height": 854,
                                 "shots": DEMO_PLAN["shots"]})

    def test_plan_fps_range(self):
        with self.assertRaises(ValueError):
            fr.film_render_plan({"fps": 0, "shots": DEMO_PLAN["shots"]})
        with self.assertRaises(ValueError):
            fr.film_render_plan({"fps": 31, "shots": DEMO_PLAN["shots"]})

    def test_plan_frame_budget(self):
        with self.assertRaises(ValueError):
            fr.film_render_plan(
                {"width": 240, "height": 426, "fps": 30,
                 "shots": [{"label": "طويلة", "duration_s": 20.0}]})

    def test_plan_bad_color_rejected(self):
        bad = json.loads(json.dumps(DEMO_PLAN))
        bad["shots"][0]["background"] = "red"
        with self.assertRaises(ValueError):
            fr.film_render_plan(bad)

    def test_plan_element_outside_frame_rejected(self):
        bad = json.loads(json.dumps(DEMO_PLAN))
        bad["shots"][0]["elements"][0]["points"] = [[20, 300], [999, 200]]
        with self.assertRaises(ValueError):
            fr.film_render_plan(bad)

    def test_plan_unknown_element_rejected(self):
        bad = json.loads(json.dumps(DEMO_PLAN))
        bad["shots"][0]["elements"].append({"type": "blur"})
        with self.assertRaises(ValueError):
            fr.film_render_plan(bad)

    def test_plan_bad_element_time_rejected(self):
        bad = json.loads(json.dumps(DEMO_PLAN))
        bad["shots"][0]["elements"][0]["end"] = 2.0
        with self.assertRaises(ValueError):
            fr.film_render_plan(bad)


class CheckTests(unittest.TestCase):
    def test_check_ok(self):
        plan = fr.film_render_plan(DEMO_PLAN)
        check = fr.film_render_check(plan)
        self.assertTrue(check["ok"])
        self.assertEqual(check["errors"], 0)

    def test_check_empty_shot_warns(self):
        plan = fr.film_render_plan(
            {"width": 240, "height": 426, "fps": 5,
             "shots": [{"label": "فارغة", "duration_s": 1.0}]})
        check = fr.film_render_check(plan)
        self.assertTrue(check["ok"])
        self.assertTrue(any(f["code"] == "shot-no-elements"
                            for f in check["findings"]))

    def test_check_arabic_without_font_is_error(self):
        plan = fr.film_render_plan(DEMO_PLAN)
        plan = dict(plan, arabic_font=None)
        check = fr.film_render_check(plan)
        self.assertFalse(check["ok"])
        self.assertTrue(any(f["code"] == "arabic-font-missing"
                            for f in check["findings"]))

    def test_report_text(self):
        plan = fr.film_render_plan(DEMO_PLAN)
        report = fr.film_render_report(plan)
        self.assertEqual(report["capability"], "render.film_render")
        self.assertTrue(report["ok"])
        self.assertIn("10 إطار", report["text"])


class RenderTests(unittest.TestCase):
    def test_frames_deterministic(self):
        plan = fr.film_render_plan(DEMO_PLAN)
        with tempfile.TemporaryDirectory() as tmp:
            first = fr.render_frames(plan, os.path.join(tmp, "a"))
            second = fr.render_frames(plan, os.path.join(tmp, "b"))
            self.assertEqual(first["frame_count"], 10)
            self.assertEqual(first["frame_sha256"],
                             second["frame_sha256"])
            self.assertEqual(len(first["frame_files"]), 10)
            from PIL import Image
            with Image.open(os.path.join(tmp, "a", "frame_0001.png")) as im:
                self.assertEqual(im.size, (240, 426))

    def test_frames_change_over_time(self):
        plan = fr.film_render_plan(DEMO_PLAN)
        with tempfile.TemporaryDirectory() as tmp:
            report = fr.render_frames(plan, tmp)
            # أول إطار (ضربة في بدايتها) ≠ آخر إطار في اللقطة الأولى
            self.assertNotEqual(report["frame_sha256"][0],
                                report["frame_sha256"][4])
            # لقطتان بخلفيتين مختلفتين → إطاران مختلفان
            self.assertNotEqual(report["frame_sha256"][0],
                                report["frame_sha256"][5])

    def test_render_rejects_bad_check(self):
        plan = fr.film_render_plan(DEMO_PLAN)
        plan = dict(plan, arabic_font=None)
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                fr.render_frames(plan, tmp)

    def test_full_render_mp4_probed(self):
        plan = fr.film_render_plan(DEMO_PLAN)
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = os.path.join(tmp, "frames")
            mp4 = os.path.join(tmp, "film.mp4")
            result = fr.film_render(plan, out_dir, mp4)
            self.assertTrue(os.path.isfile(mp4))
            self.assertEqual(result["frames"]["frame_count"], 10)
            probe = result["probe"]
            self.assertEqual(probe["codec"], "h264")
            self.assertEqual((probe["width"], probe["height"]), (240, 426))
            self.assertAlmostEqual(probe["fps"], 5.0)
            self.assertEqual(probe["frames"], 10)
            self.assertFalse(probe["audio"])
            self.assertEqual(len(result["render_data_sha256"]), 64)
            # إعادة الرندر تعطي نفس هاش بيانات الرندر
            again = fr.film_render(plan, os.path.join(tmp, "frames2"),
                                   os.path.join(tmp, "film2.mp4"))
            self.assertEqual(result["render_data_sha256"],
                             again["render_data_sha256"])

    def test_mp4_output_must_be_new(self):
        plan = fr.film_render_plan(DEMO_PLAN)
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = os.path.join(tmp, "frames")
            fr.render_frames(plan, out_dir)
            mp4 = os.path.join(tmp, "film.mp4")
            Path(mp4).write_bytes(b"existing")
            with self.assertRaises(ValueError):
                fr.assemble_mp4(plan, out_dir, mp4)

    def test_handler(self):
        self.assertIn("render.film_render", fr.HANDLERS)
        self.assertIn("render.film_render", fr.INFO)
        with tempfile.TemporaryDirectory() as tmp:
            result = fr.HANDLERS["render.film_render"](
                {"plan": DEMO_PLAN, "out_dir": os.path.join(tmp, "f"),
                 "mp4": os.path.join(tmp, "f.mp4")})
            self.assertEqual(result["probe"]["frames"], 10)
        with self.assertRaises(ValueError):
            fr.HANDLERS["render.film_render"]({"plan": DEMO_PLAN})


if __name__ == "__main__":
    unittest.main()
