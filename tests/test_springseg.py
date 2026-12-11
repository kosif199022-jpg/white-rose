"""اختبارات بوابة film.springseg (مقاطع نابضة مندمجة).

مقاطع وتعليقات إثبات القلم الحي نفسها (عرض فجر:
مقطعا بحث متجاوران يندمجان ومقطع تعليق ومقطعا
تصدير يندمجان)؛ قاموس التقرير وهاشاته وSVG
والفصول والبيان معاد إنتاجها حرفيًا: الجيدة
d8d0ce9e… والسيئة e5ff34f6… (خطآن وتحذيران)
والتحذيرية 9b45b373… (بلا عناوين). PNG الخام
2009caa5… وورقة القلم المنشورة مركّبة.
"""
import hashlib
import json
import unittest

from white_rose import core, springseg

PEN_GOOD_SHA = ("d8d0ce9edc73d580d34c87e8a298d59b8803"
                "44c8dfe770e160111a600be8c0ad")
PEN_BAD_SHA = ("e5ff34f6267d3ad28546ba9cc07b19fbedb58"
               "9bf54f8553ff89fb7e44256030d")
PEN_WARN_SHA = ("9b45b3736c666e6b8f3e48327761733a9534"
                "a5a76fd24051d57e4de0c6997c32")
PEN_COMPILE_SHA = ("c9192f93fecd43d220aa958766835cba736"
                   "92a8df036544e0c865d171bdb7385")
PEN_BAD_FACTS_SHA = ("4fb746aa6df4093623640a81eadc93399"
                     "86eee3f690525d9a3e869bfe364cb41")
PEN_WARN_FACTS_SHA = ("4ed7c2c8db4d05366446870e6edf7bd028"
                      "b75305a55cf0356d9a2d50a9eabdbe")
PEN_SVG_SHA = ("599b6393d85f756bf51db62f6cd4368f17e74"
               "72230185cf359782f8d8df55b75")
PEN_CHAPTERS_SHA = ("80a3bfe9162c655012fd228435d5a5bdb4a"
                    "b2882e6678bf3a2b1559036997621")
PEN_MANIFEST_SHA = ("fee1bef47ead17e12db123d9994e1d4a016"
                    "f71f7746cdd1b3cedafff3a6bf3b1")
PNG_SHA = ("2009caa5933ed2e58c93aa959dad4695a1bf08f0a"
           "56386be44899f6fce671d41")


def segments():
    return [
        {"start_s": 1.2, "end_s": 3.4,
         "centre": [710, 310], "scale": 2.0,
         "label": "search"},
        {"start_s": 3.5, "end_s": 5.0,
         "centre": [730, 320], "scale": 2.1,
         "label": "search"},
        {"start_s": 6.0, "end_s": 8.5,
         "centre": [785, 680], "scale": 2.2,
         "label": "caption"},
        {"start_s": 10.0, "end_s": 12.4,
         "centre": [1410, 810], "scale": 1.8,
         "label": "export"},
        {"start_s": 12.5, "end_s": 13.2,
         "centre": [1420, 815], "scale": 1.85,
         "label": "export"}]


def captions():
    return [
        {"start_s": 0, "end_s": 4.5,
         "text": "open the dawn panel"},
        {"start_s": 4.5, "end_s": 9,
         "text": "type the caption text"},
        {"start_s": 9, "end_s": 14,
         "text": "publish the reel now"}]


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "MIT",
            "title": "dawn-demo",
            "segments": segments(),
            "duration_s": 14.0, "fps": 30,
            "width": 1920, "height": 1080,
            "merge_gap_s": 0.3, "merge_dist": 260,
            "scale_tol": 0.25, "stiffness": 90,
            "damping_ratio": 1.0,
            "min_zoom": 1.15, "max_zoom": 2.6,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = springseg.springseg_compile(
            data["title"], data["segments"],
            data["duration_s"], fps=data["fps"],
            width=data["width"], height=data["height"],
            merge_gap_s=data["merge_gap_s"],
            merge_dist=data["merge_dist"],
            scale_tol=data["scale_tol"],
            stiffness=data["stiffness"],
            damping_ratio=data["damping_ratio"],
            min_zoom=data["min_zoom"],
            max_zoom=data["max_zoom"],
            captions=data["captions"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_bundle():
    segs = segments() + [
        {"start_s": 13.4, "end_s": 13.9,
         "centre": [2400, 300], "scale": 2.0,
         "label": "offscreen"}]
    return bundle(licence="GPL-3.0", segments=segs)


def warn_bundle():
    segs = segments()
    for seg in segs:
        seg["label"] = ""
    return bundle(segments=segs)


def codes(result, severity=None):
    return [f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity]


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class SpringsegCompileTests(unittest.TestCase):
    def test_pen_proof_good_exact(self):
        report = springseg.springseg_report(
            springseg.springseg_plan(bundle()))
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertTrue(report["springseg_ready"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_COMPILE_SHA)
        self.assertEqual(report["facts"]["segments"], 3)
        self.assertEqual(report["facts"]["raw_segments"],
                         5)

    def test_pen_proof_bad_exact(self):
        report = springseg.springseg_report(
            springseg.springseg_plan(bad_bundle()))
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 2)
        self.assertEqual(
            codes(report, "error"),
            ["springseg-licence",
             "springseg-segment-outside"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertFalse(report["springseg_ready"])

    def test_pen_proof_warn_exact(self):
        report = springseg.springseg_report(
            springseg.springseg_plan(warn_bundle()))
        self.assertEqual(report_sha(report), PEN_WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(codes(report),
                         ["springseg-unlabelled"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)
        self.assertTrue(report["springseg_ready"])

    def test_compile_merge_and_spring(self):
        req = springseg.springseg_compile(
            "dawn-demo", segments(), 14.0,
            captions=captions())
        self.assertEqual(req["sha256"], PEN_COMPILE_SHA)
        st = req["stats"]
        self.assertEqual(st["segments"], 3)
        self.assertEqual(st["merged"], 2)
        self.assertEqual(st["adjacent"], 2)
        self.assertEqual(st["overlaps"], 0)
        self.assertEqual(req["segments"][0]["members"],
                         [0, 1])
        self.assertEqual(req["segments"][0]["labels"],
                         ["search", "search"])
        self.assertEqual(req["segments"][2]["members"],
                         [3, 4])
        self.assertAlmostEqual(st["zoom_coverage"],
                               0.678571)
        self.assertEqual(st["overshoot_pct"], 0.0)
        self.assertEqual(st["containment"], 1.0)
        self.assertEqual(st["segment_frames"], 285)
        self.assertEqual(st["zoom_frames"], 350)
        again = springseg.springseg_compile(
            "dawn-demo", segments(), 14.0,
            captions=captions())
        self.assertEqual(again, req)

    def test_settle_times_measured(self):
        req = springseg.springseg_compile(
            "dawn-demo", segments(), 14.0,
            captions=captions())
        self.assertEqual(
            [s["settle_s"] for s in req["segments"]],
            [0.566667, 0.6, 0.633333])
        self.assertEqual(req["stats"]["settle_max_s"],
                         0.633333)
        self.assertEqual(req["stats"]["unsettled"], [])

    def test_underdamped_overshoots(self):
        req = springseg.springseg_compile(
            "dawn-demo", segments(), 14.0,
            damping_ratio=0.25, captions=captions())
        self.assertGreater(req["stats"]["overshoot_pct"],
                           10.0)
        self.assertEqual(req["stats"]["underdamped"],
                         ["seg-1", "seg-2", "seg-3"])
        result = springseg.springseg_check(
            springseg.springseg_plan(
                bundle(damping_ratio=0.25)))
        self.assertIn("springseg-underdamped",
                      codes(result))
        self.assertIn("springseg-overshoot",
                      codes(result, "error"))

    def test_spring_ratio_blocks_merge(self):
        segs = segments()
        segs[1]["stiffness"] = 300
        req = springseg.springseg_compile(
            "dawn-demo", segs, 14.0, captions=captions())
        self.assertEqual(req["stats"]["segments"], 4)
        self.assertEqual(
            [s["members"] for s in req["segments"]],
            [[0], [1], [2], [3, 4]])

    def test_at_segment_exact(self):
        hit = springseg.springseg_at(
            "dawn-demo", segments(), 14.0, 7.0,
            captions=captions())
        self.assertEqual(hit, {
            "time_s": 7.0, "frame": 210,
            "scale": 2.195755,
            "centre": [785.428, 679.655],
            "velocity": [-2.849, 2.296],
            "crop": [348.221, 433.726, 874.415, 491.858],
            "segment": "seg-2", "labels": ["caption"]})

    def test_at_gap_and_refusal(self):
        gap = springseg.springseg_at(
            "dawn-demo", segments(), 14.0, 9.2,
            captions=captions())
        self.assertIsNone(gap["segment"])
        self.assertLess(gap["scale"], 1.05)
        with self.assertRaises(ValueError):
            springseg.springseg_at(
                "dawn-demo", segments(), 14.0, 14.0,
                captions=captions())
        with self.assertRaises(ValueError):
            springseg.springseg_at(
                "dawn-demo", segments(), 14.0, -1.0,
                captions=captions())

    def test_crop_clamped_and_travel(self):
        req = springseg.springseg_compile(
            "dawn-demo", segments(), 14.0,
            captions=captions())
        for sample in req["samples"]:
            left, top, crop_w, crop_h = sample["crop"]
            self.assertGreaterEqual(left, 0.0)
            self.assertGreaterEqual(top, 0.0)
            self.assertLessEqual(left + crop_w, 1920.001)
            self.assertLessEqual(top + crop_h, 1080.001)
            self.assertGreaterEqual(sample["scale"], 1.0)
        self.assertAlmostEqual(
            req["stats"]["camera_travel_px"], 2159.37)
        self.assertAlmostEqual(
            req["stats"]["peak_speed_px_s"], 2005.191)

    def test_xy_form_and_defaults(self):
        req = springseg.springseg_compile(
            "t", [{"start_s": 0, "end_s": 2,
                   "x": 960, "y": 540}], 4.0)
        self.assertEqual(req["segments"][0]["centre"],
                         [960.0, 540.0])
        self.assertEqual(req["segments"][0]["scale"], 2.0)
        self.assertEqual(
            req["segments"][0]["stiffness"], 90.0)

    def test_artifacts_hashes(self):
        svg = springseg.springseg_svg_text(
            "dawn-demo", segments(), 14.0,
            captions=captions())
        self.assertEqual(
            hashlib.sha256(svg.encode()).hexdigest(),
            PEN_SVG_SHA)
        chapters = springseg.springseg_chapters_text(
            "dawn-demo", segments(), 14.0,
            captions=captions())
        self.assertEqual(
            hashlib.sha256(chapters.encode()).hexdigest(),
            PEN_CHAPTERS_SHA)
        manifest = springseg.springseg_manifest_text(
            "dawn-demo", segments(), 14.0,
            captions=captions())
        self.assertEqual(
            hashlib.sha256(manifest.encode()).hexdigest(),
            PEN_MANIFEST_SHA)
        png = springseg.springseg_png_bytes(
            "dawn-demo", segments(), 14.0,
            captions=captions())
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_structural_refusals(self):
        bad = [
            ("", segments(), 14.0),
            ("dawn-demo", segments(), 0),
            ("dawn-demo", "nope", 14.0),
            ("dawn-demo",
             [{"start_s": 5, "end_s": 4,
               "centre": [1, 1]}], 14.0),
            ("dawn-demo",
             [{"start_s": 0, "end_s": 15,
               "centre": [1, 1]}], 14.0),
            ("dawn-demo",
             [{"start_s": 0, "end_s": 2,
               "centre": [1, 1], "scale": 0.5}], 14.0),
            ("dawn-demo",
             [{"start_s": 0, "end_s": 2,
               "centre": [1, 1], "stiffness": 0}], 14.0),
            ("dawn-demo",
             [{"start_s": 0, "end_s": 2,
               "centre": [1, 1],
               "damping_ratio": -1}], 14.0),
            ("dawn-demo", [42], 14.0),
        ]
        for title, segs, duration in bad:
            with self.assertRaises(ValueError):
                springseg.springseg_compile(
                    title, segs, duration)
        with self.assertRaises(ValueError):
            springseg.springseg_compile(
                "dawn-demo", segments(), 14.0,
                stiffness=0)
        with self.assertRaises(ValueError):
            springseg.springseg_compile(
                "dawn-demo", segments(), 14.0,
                min_zoom=0.5)
        with self.assertRaises(ValueError):
            springseg.springseg_compile(
                "dawn-demo", segments(), 14.0,
                captions=[{"start_s": 0, "end_s": 99,
                           "text": "x"}])


class SpringsegGateTests(unittest.TestCase):
    def test_no_segments_blocks(self):
        result = springseg.springseg_check(
            springseg.springseg_plan(
                bundle(segments=[])))
        self.assertIn("springseg-no-segments",
                      codes(result, "error"))
        self.assertFalse(result["springseg_ready"])

    def test_far_overlap_warns(self):
        segs = segments() + [
            {"start_s": 6.5, "end_s": 7.5,
             "centre": [1700, 200], "scale": 2.0,
             "label": "far"}]
        result = springseg.springseg_check(
            springseg.springseg_plan(
                bundle(segments=segs)))
        self.assertIn("springseg-overlap", codes(result))

    def test_excessive_and_out_of_order_warn(self):
        segs = segments()
        segs[0]["scale"] = 3.5
        result = springseg.springseg_check(
            springseg.springseg_plan(
                bundle(segments=segs)))
        self.assertIn("springseg-excessive-zoom",
                      codes(result))
        result = springseg.springseg_check(
            springseg.springseg_plan(
                bundle(segments=list(
                    reversed(segments())))))
        self.assertIn("springseg-out-of-order",
                      codes(result))

    def test_caption_coverage_blocks(self):
        result = springseg.springseg_check(
            springseg.springseg_plan(bundle(captions=[])))
        self.assertIn("springseg-caption-coverage",
                      codes(result, "error"))

    def test_fast_caption_warns(self):
        result = springseg.springseg_check(
            springseg.springseg_plan(bundle(captions=[
                {"start_s": 0, "end_s": 14,
                 "text": " ".join(["word"] * 100)}])))
        self.assertIn("springseg-fast-caption",
                      codes(result))

    def test_licence_and_board(self):
        result = springseg.springseg_check(
            springseg.springseg_plan(
                bundle(board={}, licence="GPL-3.0")))
        self.assertEqual(
            codes(result, "error"),
            ["springseg-board-undeclared",
             "springseg-licence"])

    def test_status(self):
        result = springseg.springseg_check(
            springseg.springseg_plan(
                bundle(status="failed")))
        self.assertIn("springseg-output-failed",
                      codes(result, "error"))
        result = springseg.springseg_check(
            springseg.springseg_plan(
                bundle(status="weird")))
        self.assertIn("springseg-status-unknown",
                      codes(result, "error"))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                sha256="tampered")
        result = springseg.springseg_check(
            springseg.springseg_plan(data))
        self.assertIn("springseg-rendered-mismatch",
                      codes(result, "error"))
        data = bundle()
        del data["rendered"]
        result = springseg.springseg_check(
            springseg.springseg_plan(data))
        self.assertFalse(result["complete"])
        self.assertFalse(result["springseg_ready"])
        self.assertEqual(result["errors"], 0)

    def test_invalid_input_finding(self):
        result = springseg.springseg_check(
            springseg.springseg_plan(bundle(segments=[
                {"start_s": 5, "end_s": 4,
                 "centre": [1, 1]}])))
        self.assertIn("springseg-invalid-input",
                      codes(result, "error"))

    def test_accepted_waiver(self):
        data = warn_bundle()
        data["accepted"] = [{
            "code": "springseg-unlabelled",
            "reason": "chapters not needed"}]
        result = springseg.springseg_check(
            springseg.springseg_plan(data))
        self.assertEqual(result["findings"], [])
        self.assertEqual(len(result["waived"]), 1)
        self.assertTrue(result["springseg_ready"])
        data["accepted"] = [{
            "code": "springseg-unlabelled"}]
        result = springseg.springseg_check(
            springseg.springseg_plan(data))
        self.assertIn("springseg-accept-no-reason",
                      codes(result))
        data["accepted"] = [{
            "code": "springseg-nope", "reason": "x"}]
        result = springseg.springseg_check(
            springseg.springseg_plan(data))
        self.assertIn("springseg-accept-unknown-code",
                      codes(result))

    def test_check_rederives_and_rejects_foreign(self):
        plan = springseg.springseg_plan(bundle())
        plan["findings"] = [{"code": "fake"}]
        result = springseg.springseg_check(plan)
        self.assertEqual(result["findings"], [])
        with self.assertRaises(ValueError):
            springseg.springseg_check(
                {"kind": "clickblock"})

    def test_report_text_coverage(self):
        report = springseg.springseg_report(
            springseg.springseg_plan(bundle()))
        self.assertEqual(report["by_code"], {})
        self.assertIn("springseg_ready=True — SHIPS",
                      report["text"])
        coverage = springseg.springseg_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"],
                         ["declared", "segmented",
                          "merged", "sprung",
                          "captioned", "rendered"])


class SpringsegRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.springseg", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 282)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = springseg.HANDLERS["film.springseg"](
            payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["springseg_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = springseg.HANDLERS["film.springseg"](
            bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.springseg")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            springseg.HANDLERS["film.springseg"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/springseg_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 229)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_COMPILE_SHA)
        self.assertEqual(
            report_sha(demo["springseg_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["springseg_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["springseg_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["springseg_failure"]["errors"], 2)
        self.assertEqual(
            demo["springseg_failure"]["warnings"], 2)


if __name__ == "__main__":
    unittest.main()
