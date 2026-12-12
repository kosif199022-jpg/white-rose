"""اختبارات بوابة film.demoreel (ريل السيناريو
المسجّل).

عناصر إثبات القلم الحي نفسها (ريل فجر: فتح/بحث/
نتائج/نشر)؛ قاموس التقرير وهاشاته وSVG والفصول
وبيان المونتاج معاد إنتاجها حرفيًا: الجيدة
d0ea2006… والسيئة 4aa347e0… (خطآن) والتحذيرية
91711476… (مقطع بلا علامة). PNG الخام d14cec4c…
وورقة القلم المنشورة مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, demoreel

PEN_GOOD_SHA = ("d0ea20062afa052c652dd8f7d5d8474f40009"
                "b19baed32cc4b93b2233d695e65")
PEN_BAD_SHA = ("4aa347e0128240909e7a3a9f49fbc3f8cc303"
               "7a28a74bbdd646ea9191799ddf0")
PEN_WARN_SHA = ("91711476c4c8090e6346f2cac19558df6f0f"
                "cf931c6a32b5c08a4775b3eeb6e4")
PEN_COMPILE_SHA = ("1311234d2494640876c63d14190378218c"
                   "e2995bc93fcc996d55c5ab9c6bb472")
PEN_SVG_SHA = ("80f2524034c4ff970ce0a930191780b226e0"
               "d4caca8635a640e687b7db5f9c66")
PEN_CHAPTERS_SHA = ("06e0682028d4451f4297e8d983139472"
                    "f03db6df14e7787fc00cc466cce2d246")
PEN_MANIFEST_SHA = ("899750d5ceb810d71e9be283cfd1dabae"
                    "35472cc249ce45bec5a09de45e0081a")
PNG_SHA = ("d14cec4c3efb457d07ce3c3b249238de164bbae"
           "182b1c537eed2054d842682ac")


def segments():
    return [
        {"id": "open", "source_start": 0.0,
         "source_end": 4.0, "speed": 1.0, "mark": "Open",
         "caption": "we open the dawn board",
         "zoom": [{"at": 0.0, "x": 0.5, "y": 0.5,
                   "scale": 1.0},
                  {"at": 1.0, "x": 0.65, "y": 0.2,
                   "scale": 1.4}],
         "callout": {"text": "the board", "x": 0.5,
                     "y": 0.5}},
        {"id": "search", "source_start": 4.0,
         "source_end": 10.0, "speed": 2.0,
         "mark": "Search",
         "caption": "search runs at double speed",
         "zoom": [{"at": 0.0, "x": 0.75, "y": 0.11,
                   "scale": 1.6},
                  {"at": 1.0, "x": 0.75, "y": 0.11,
                   "scale": 1.6}],
         "callout": {"text": "search box", "x": 0.75,
                     "y": 0.11}},
        {"id": "results", "source_start": 10.0,
         "source_end": 16.0, "speed": 1.5,
         "mark": "Results",
         "caption": "the results show the reel",
         "zoom": [{"at": 0.0, "x": 0.35, "y": 0.45,
                   "scale": 1.3},
                  {"at": 1.0, "x": 0.35, "y": 0.45,
                   "scale": 1.3}],
         "callout": {"text": "results", "x": 0.35,
                     "y": 0.45}},
        {"id": "publish", "source_start": 16.0,
         "source_end": 20.0, "speed": 1.0,
         "mark": "Publish",
         "caption": "and publish the finished reel",
         "zoom": [{"at": 0.0, "x": 0.87, "y": 0.88,
                   "scale": 1.8},
                  {"at": 1.0, "x": 0.87, "y": 0.88,
                   "scale": 1.8}],
         "callout": {"text": "publish", "x": 0.87,
                     "y": 0.88}}]


def bundle(**over):
    data = {"board": {"name": "dawn-reel"},
            "licence": "MIT", "title": "dawn-reel",
            "segments": segments(),
            "width": 1280, "height": 720, "fps": 30,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = demoreel.demoreel_compile(
            data["title"], data["segments"],
            data["width"], data["height"], data["fps"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_bundle():
    bad = segments()
    for seg in bad:
        seg["mark"] = ""
    return bundle(licence="GPL-3.0", segments=bad)


def warn_bundle():
    quiet = segments()
    quiet[2]["mark"] = ""
    return bundle(segments=quiet)


def codes(result, severity=None):
    return [f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity]


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class DemoreelCompileTests(unittest.TestCase):
    def test_pen_proof_good_exact(self):
        report = demoreel.demoreel_report(
            demoreel.demoreel_plan(bundle()))
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertTrue(report["demoreel_ready"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_pen_proof_bad_exact(self):
        report = demoreel.demoreel_report(
            demoreel.demoreel_plan(bad_bundle()))
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(codes(report),
                         ["demoreel-licence",
                          "demoreel-no-marks"])
        self.assertFalse(report["demoreel_ready"])

    def test_pen_proof_warn_exact(self):
        report = demoreel.demoreel_report(
            demoreel.demoreel_plan(warn_bundle()))
        self.assertEqual(report_sha(report), PEN_WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(codes(report),
                         ["demoreel-unmarked"])
        self.assertTrue(report["demoreel_ready"])

    def test_compile_tiles_and_speeds(self):
        req = demoreel.demoreel_compile(
            "dawn-reel", segments(), 1280, 720, 30)
        self.assertEqual(req["sha256"], PEN_COMPILE_SHA)
        self.assertEqual(req["stats"]["segments"], 4)
        self.assertEqual(req["stats"]["duration_s"], 15.0)
        self.assertEqual(
            req["stats"]["source_duration_s"], 20.0)
        self.assertEqual(req["stats"]["frames"], 450)
        self.assertEqual(req["stats"]["marks"], 4)
        again = demoreel.demoreel_compile(
            "dawn-reel", segments(), 1280, 720, 30)
        self.assertEqual(req, again)

    def test_at_maps_source_and_zoom(self):
        hit = demoreel.demoreel_at(
            "dawn-reel", segments(), 5.5, 1280, 720, 30)
        self.assertEqual(hit["segment"], "search")
        self.assertEqual(hit["source_time_s"], 7.0)
        self.assertEqual(hit["frame"], 165)
        self.assertEqual(hit["zoom"]["scale"], 1.6)
        opening = demoreel.demoreel_at(
            "dawn-reel", segments(), 2.0, 1280, 720, 30)
        self.assertEqual(opening["segment"], "open")
        self.assertAlmostEqual(
            opening["zoom"]["x"], 0.575, places=6)
        for bad_t in (-1.0, 15.0, "x"):
            with self.assertRaises(ValueError):
                demoreel.demoreel_at(
                    "dawn-reel", segments(), bad_t,
                    1280, 720, 30)

    def test_marks_and_chapters(self):
        req = demoreel.demoreel_compile(
            "dawn-reel", segments(), 1280, 720, 30)
        self.assertEqual(
            [(m["label"], m["time_s"], m["frame"])
             for m in req["marks"]],
            [("Open", 0.0, 0), ("Search", 4.0, 120),
             ("Results", 7.0, 210),
             ("Publish", 11.0, 330)])
        chapters = demoreel.demoreel_chapters_text(
            "dawn-reel", segments(), 1280, 720, 30)
        self.assertIn("START=4000", chapters)
        self.assertIn("title=Publish", chapters)

    def test_zoom_crop_clamped(self):
        req = demoreel.demoreel_compile(
            "dawn-reel", segments(), 1280, 720, 30)
        for seg in req["segments"]:
            for key in seg["zoom"]:
                crop = key["crop"]
                self.assertGreaterEqual(crop["x"], 0.0)
                self.assertGreaterEqual(crop["y"], 0.0)
                self.assertLessEqual(
                    crop["x"] + crop["w"], 1.000001)
                self.assertLessEqual(
                    crop["y"] + crop["h"], 1.000001)

    def test_artifacts_hashes(self):
        png = demoreel.demoreel_png_bytes(
            "dawn-reel", segments(), 1280, 720, 30)
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)
        for fn, want in (
                (demoreel.demoreel_svg_text, PEN_SVG_SHA),
                (demoreel.demoreel_chapters_text,
                 PEN_CHAPTERS_SHA),
                (demoreel.demoreel_manifest_text,
                 PEN_MANIFEST_SHA)):
            out = fn("dawn-reel", segments(),
                     1280, 720, 30)
            self.assertEqual(
                hashlib.sha256(out.encode()).hexdigest(),
                want)

    def test_structural_refusals(self):
        dup = segments()
        dup[1]["id"] = "open"
        bad_range = segments()
        bad_range[0]["source_end"] = 0.0
        bad_speed = segments()
        bad_speed[0]["speed"] = 0
        bad_zoom = segments()
        bad_zoom[0]["zoom"] = [{"at": 2.0}]
        for bad in (("", segments()), ("t", []),
                    ("t", dup), ("t", bad_range),
                    ("t", bad_speed), ("t", bad_zoom),
                    ("t", segments(), 0)):
            with self.assertRaises(ValueError):
                demoreel.demoreel_compile(*bad)

    def test_overlap_outside_coverage_block(self):
        overlap = segments()
        overlap[1]["source_start"] = 3.0
        result = demoreel.demoreel_check(
            demoreel.demoreel_plan(
                bundle(segments=overlap)))
        self.assertIn("demoreel-source-overlap",
                      codes(result, "error"))
        outside = segments()
        outside[0]["zoom"][0]["x"] = 1.5
        outside[0]["callout"]["x"] = -0.5
        result = demoreel.demoreel_check(
            demoreel.demoreel_plan(
                bundle(segments=outside)))
        self.assertIn("demoreel-zoom-outside",
                      codes(result, "error"))
        self.assertIn("demoreel-callout-outside",
                      codes(result, "error"))
        quiet = segments()
        for seg in quiet:
            seg["caption"] = ""
        result = demoreel.demoreel_check(
            demoreel.demoreel_plan(
                bundle(segments=quiet)))
        self.assertIn("demoreel-caption-coverage",
                      codes(result, "error"))

    def test_gap_speed_long_callout_caption_warn(self):
        segs = segments()
        segs[1]["source_start"] = 5.0
        segs[1]["source_end"] = 11.0
        segs[1]["speed"] = 3.0
        segs[2]["mark"] = "Open"
        segs[3]["callout"] = None
        segs[3]["caption"] = "x" * 200
        result = demoreel.demoreel_check(
            demoreel.demoreel_plan(bundle(segments=segs)))
        warned = codes(result, "warning")
        for code in ("demoreel-duplicate-mark",
                     "demoreel-source-gap",
                     "demoreel-extreme-speed",
                     "demoreel-no-callout",
                     "demoreel-fast-caption"):
            self.assertIn(code, warned)
        long_seg = segments()
        long_seg[0]["source_end"] = 12.0
        for seg in long_seg[1:]:
            seg["source_start"] += 8.0
            seg["source_end"] += 8.0
        result = demoreel.demoreel_check(
            demoreel.demoreel_plan(
                bundle(segments=long_seg)))
        self.assertIn("demoreel-long-segment",
                      codes(result, "warning"))

    def test_licence_and_board(self):
        result = demoreel.demoreel_check(
            demoreel.demoreel_plan(
                bundle(board={}, licence="Apache-2.0")))
        self.assertEqual(codes(result, "error")[:2],
                         ["demoreel-board-undeclared",
                          "demoreel-licence"])

    def test_status(self):
        for status, code in (
                ("failed", "demoreel-output-failed"),
                ("running", "demoreel-status-unknown")):
            result = demoreel.demoreel_check(
                demoreel.demoreel_plan(
                    bundle(status=status)))
            self.assertIn(code, codes(result, "error"))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(data["rendered"])
        data["rendered"]["title"] = "tampered"
        result = demoreel.demoreel_check(
            demoreel.demoreel_plan(data))
        self.assertIn("demoreel-rendered-mismatch",
                      codes(result, "error"))
        data = bundle()
        del data["rendered"]
        result = demoreel.demoreel_check(
            demoreel.demoreel_plan(data))
        self.assertFalse(result["complete"])
        self.assertFalse(result["demoreel_ready"])

    def test_invalid_input_finding(self):
        result = demoreel.demoreel_check(
            demoreel.demoreel_plan(
                bundle(segments=[])))
        self.assertIn("demoreel-invalid-input",
                      codes(result, "error"))

    def test_accepted_waiver(self):
        data = warn_bundle()
        data["accepted"] = [{
            "code": "demoreel-unmarked",
            "reason": "results mark lands in voiceover"}]
        result = demoreel.demoreel_check(
            demoreel.demoreel_plan(data))
        self.assertEqual(result["warnings"], 0)
        self.assertEqual(result["waived"],
                         ["demoreel-unmarked"])
        data["accepted"] = [{"code": "demoreel-unmarked"}]
        result = demoreel.demoreel_check(
            demoreel.demoreel_plan(data))
        self.assertIn("demoreel-accept-no-reason",
                      codes(result, "error"))
        data["accepted"] = [{
            "code": "demoreel-nope", "reason": "x"}]
        result = demoreel.demoreel_check(
            demoreel.demoreel_plan(data))
        self.assertIn("demoreel-accept-unknown-code",
                      codes(result, "error"))

    def test_check_rederives_and_rejects_foreign(self):
        plan = demoreel.demoreel_plan(bundle())
        plan["findings"] = [{"code": "fake"}]
        result = demoreel.demoreel_check(plan)
        self.assertEqual(result["findings"], [])
        with self.assertRaises(ValueError):
            demoreel.demoreel_check({"kind": "aidemo"})

    def test_report_text_coverage(self):
        report = demoreel.demoreel_report(
            demoreel.demoreel_plan(bundle()))
        self.assertEqual(report["by_code"], {})
        self.assertIn(
            "demoreel_ready=True — SHIPS", report["text"])
        coverage = demoreel.demoreel_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"][3],
                         "zoomed")


class DemoreelRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.demoreel", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 342)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = core.HANDLERS["film.demoreel"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["demoreel_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = core.HANDLERS["film.demoreel"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"], "film.demoreel")

    def test_plan_trigger(self):
        plan = core.plan("demoreel scenario reel")
        self.assertIn("film.demoreel",
                      [s["id"] for s in plan["steps"]])

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.demoreel"]({"board": {}})

    def test_demo_file_hash(self):
        with open("examples/demoreel_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 216)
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
            report_sha(demo["demoreel_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["demoreel_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(demo["demoreel_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
