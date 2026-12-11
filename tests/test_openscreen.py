"""اختبارات بوابة film.openscreen (تحرير مشروع
التسجيل الشاشي).

عناصر إثبات القلم الحي نفسها (مشروع فجر:
بحث/نشر)؛ قاموس التقرير وهاشاته وSVG والفصول
وبيان المونتاج معاد إنتاجها حرفيًا: الجيدة
017253c1… والسيئة 5ed8d787… (خطآن) والتحذيرية
263bd6fc… (تكبير بلا عنوان). PNG الخام
3b7e077b… وورقة القلم المنشورة مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, openscreen

PEN_GOOD_SHA = ("017253c10aaa0a4e7e445aac4a557c998"
                "ab88e99a7b721988da338065d23a4fe")
PEN_BAD_SHA = ("5ed8d78763cf409535e3fdf93ce636214"
               "8140423ba203d7de9a02a4f42fc73cc")
PEN_WARN_SHA = ("263bd6fcffb515ba6120f5896887ce8f2d"
                "8f2428f0eecffedf07d5a7125d5ab5")
PEN_COMPILE_SHA = ("ed8acdc9ab7c9547fbd856c2c54e592d"
                   "fa82fbecdf0910d7eef72a16c38e9287")
PEN_SVG_SHA = ("9b321bc6aad5e7baa63b02306728da7beab"
               "27c012a62a2bc86177cc6b3d8fc9e")
PEN_CHAPTERS_SHA = ("12bc9816108ebc6b4c1c56ee37e59674"
                    "3ea556cb36446db2d11f5cdad78e88d5")
PEN_MANIFEST_SHA = ("eac493d951dc1a3c8954121dc4545d68"
                    "5b26b6b48534b17a6d12d6f253189ae0")
PNG_SHA = ("3b7e077bd633169aae23656e1aed5b89ead5cb"
           "aceda4fa3be673686a4692b462")


def clips():
    return [
        {"id": "search", "label": "Search",
         "source_start": 2.0, "source_end": 8.0,
         "speed": 1.0,
         "crop": {"x": 0.1, "y": 0.1, "w": 0.8, "h": 0.8},
         "zoom_regions": [
             {"start": 1.0, "end": 3.0, "scale": 1.8,
              "cx": 0.7, "cy": 0.3, "label": "Search"}],
         "cursor": [
             {"t": 0.0, "x": 0.5, "y": 0.5},
             {"t": 1.0, "x": 0.7, "y": 0.3},
             {"t": 2.0, "x": 0.72, "y": 0.32},
             {"t": 4.0, "x": 0.5, "y": 0.6}],
         "caption": "search the dawn board"},
        {"id": "publish", "label": "Publish",
         "source_start": 10.0, "source_end": 14.0,
         "speed": 1.0,
         "crop": {"x": 0.05, "y": 0.05,
                  "w": 0.9, "h": 0.9},
         "zoom_regions": [
             {"start": 0.5, "end": 2.5, "scale": 1.5,
              "cx": 0.5, "cy": 0.5, "label": "Publish"}],
         "cursor": [
             {"t": 0.0, "x": 0.4, "y": 0.5},
             {"t": 1.0, "x": 0.5, "y": 0.5},
             {"t": 2.0, "x": 0.6, "y": 0.55}],
         "caption": "publish the finished edit"}]


def bundle(**over):
    data = {"board": {"name": "dawn-edit"},
            "licence": "MIT",
            "title": "dawn-edit", "clips": clips(),
            "width": 1280, "height": 720, "fps": 30,
            "padding": 48, "corner_radius": 24,
            "background": "#141824",
            "cursor_smoothing": 0.35,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = openscreen.openscreen_compile(
            data["title"], data["clips"], data["width"],
            data["height"], data["fps"], data["padding"],
            data["corner_radius"], data["background"],
            data["cursor_smoothing"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_bundle():
    bad = [dict(c, zoom_regions=[]) for c in clips()]
    return bundle(licence="GPL-3.0", clips=bad)


def warn_bundle():
    quiet = clips()
    quiet[0]["zoom_regions"][0]["label"] = ""
    return bundle(clips=quiet)


def codes(result, severity=None):
    return [f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity]


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class OpenscreenCompileTests(unittest.TestCase):
    def test_pen_proof_good_exact(self):
        report = openscreen.openscreen_report(
            openscreen.openscreen_plan(bundle()))
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertTrue(report["openscreen_ready"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_pen_proof_bad_exact(self):
        report = openscreen.openscreen_report(
            openscreen.openscreen_plan(bad_bundle()))
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 0)
        self.assertIn("openscreen-no-zooms",
                      codes(report))
        self.assertFalse(report["openscreen_ready"])

    def test_pen_proof_warn_exact(self):
        report = openscreen.openscreen_report(
            openscreen.openscreen_plan(warn_bundle()))
        self.assertEqual(report_sha(report), PEN_WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(codes(report),
                         ["openscreen-unlabelled-zoom"])

    def test_compile_project_measured(self):
        req = openscreen.openscreen_compile(
            "dawn-edit", clips())
        self.assertEqual(req["sha256"], PEN_COMPILE_SHA)
        self.assertEqual(req["stats"]["clips"], 2)
        self.assertEqual(req["stats"]["frames"], 300)
        self.assertEqual(req["stats"]["duration_s"], 10.0)
        self.assertEqual(req["stats"]["max_scale"], 1.8)
        self.assertEqual(
            req["stats"]["caption_coverage"], 1.0)
        self.assertLess(
            req["stats"]["cursor_smooth_travel_px"],
            req["stats"]["cursor_raw_travel_px"])
        again = openscreen.openscreen_compile(
            "dawn-edit", clips())
        self.assertEqual(req, again)

    def test_at_zoom_and_cursor(self):
        hit = openscreen.openscreen_at(
            "dawn-edit", clips(), 2.0)
        self.assertEqual(hit["frame"], 60)
        self.assertEqual(hit["clip"], "search")
        self.assertEqual(hit["scale"], 1.8)
        self.assertEqual(hit["zoom_label"], "Search")
        self.assertEqual(hit["source_t"], 4.0)
        self.assertEqual(hit["cursor"],
                         {"x": 0.6225, "y": 0.3915})
        for bad_t in (-1.0, 10.0, "x"):
            with self.assertRaises(ValueError):
                openscreen.openscreen_at(
                    "dawn-edit", clips(), bad_t)

    def test_chapters_from_labelled_zooms(self):
        chapters = openscreen.openscreen_chapters_text(
            "dawn-edit", clips())
        self.assertIn("START=1000", chapters)
        self.assertIn("title=Publish", chapters)

    def test_effective_crop_clamped_every_frame(self):
        req = openscreen.openscreen_compile(
            "dawn-edit", clips())
        by_id = {c["id"]: c for c in req["clips"]}
        for point in req["zoom_path"]:
            base = by_id[point["clip"]]["crop"]
            eff = point["effective_crop"]
            self.assertGreaterEqual(eff["x"],
                                    base["x"] - 1e-6)
            self.assertGreaterEqual(eff["y"],
                                    base["y"] - 1e-6)
            self.assertLessEqual(
                eff["x"] + eff["w"],
                base["x"] + base["w"] + 1e-6)
            self.assertLessEqual(
                eff["y"] + eff["h"],
                base["y"] + base["h"] + 1e-6)

    def test_artifacts_hashes(self):
        png = openscreen.openscreen_png_bytes(
            "dawn-edit", clips())
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)
        for fn, want in (
                (openscreen.openscreen_svg_text,
                 PEN_SVG_SHA),
                (openscreen.openscreen_chapters_text,
                 PEN_CHAPTERS_SHA),
                (openscreen.openscreen_manifest_text,
                 PEN_MANIFEST_SHA)):
            out = fn("dawn-edit", clips())
            self.assertEqual(
                hashlib.sha256(out.encode()).hexdigest(),
                want)

    def test_structural_refusals(self):
        bad_trim = clips()
        bad_trim[0]["source_end"] = 1.0
        bad_zoom = clips()
        bad_zoom[0]["zoom_regions"][0]["scale"] = 0.5
        for bad in (("", clips()), ("t", []),
                    ("t", bad_trim), ("t", bad_zoom),
                    ("t", clips(), 0),
                    ("t", clips(), 1280, 720, 30, 400),
                    ("t", clips(), 1280, 720, 30, 48, 24,
                     "red"),
                    ("t", clips(), 1280, 720, 30, 48, 24,
                     "#141824", 0)):
            with self.assertRaises(ValueError):
                openscreen.openscreen_compile(*bad)

    def test_outside_blocks(self):
        outside = clips()
        outside[0]["crop"] = {"x": 0.5, "y": 0.1,
                              "w": 0.8, "h": 0.8}
        result = openscreen.openscreen_check(
            openscreen.openscreen_plan(
                bundle(clips=outside)))
        self.assertIn("openscreen-crop-outside",
                      codes(result, "error"))
        outside = clips()
        outside[0]["cursor"][0]["x"] = 1.5
        result = openscreen.openscreen_check(
            openscreen.openscreen_plan(
                bundle(clips=outside)))
        self.assertIn("openscreen-cursor-outside",
                      codes(result, "error"))
        outside = clips()
        outside[0]["zoom_regions"][0]["cx"] = 0.99
        result = openscreen.openscreen_check(
            openscreen.openscreen_plan(
                bundle(clips=outside)))
        self.assertIn("openscreen-zoom-outside",
                      codes(result, "error"))

    def test_caption_coverage_blocks(self):
        quiet = clips()
        for clip in quiet:
            clip["caption"] = ""
        result = openscreen.openscreen_check(
            openscreen.openscreen_plan(
                bundle(clips=quiet)))
        self.assertIn("openscreen-caption-coverage",
                      codes(result, "error"))

    def test_framing_warnings(self):
        result = openscreen.openscreen_check(
            openscreen.openscreen_plan(
                bundle(padding=100, corner_radius=2)))
        self.assertIn("openscreen-heavy-padding",
                      codes(result, "warning"))
        self.assertIn("openscreen-sharp-corners",
                      codes(result, "warning"))
        skewed = clips()
        skewed[0]["crop"] = {"x": 0.1, "y": 0.1,
                             "w": 0.4, "h": 0.8}
        skewed[0]["zoom_regions"][0]["cx"] = 0.3
        result = openscreen.openscreen_check(
            openscreen.openscreen_plan(
                bundle(clips=skewed)))
        self.assertIn("openscreen-aspect-distortion",
                      codes(result, "warning"))

    def test_overlap_no_cursor_fast_caption_warn(self):
        stacked = clips()
        stacked[0]["zoom_regions"].append(
            {"start": 2.0, "end": 4.0, "scale": 1.4,
             "cx": 0.5, "cy": 0.5, "label": "Again"})
        for clip in stacked:
            clip["cursor"] = []
        stacked[1]["caption"] = " ".join(["word"] * 20)
        result = openscreen.openscreen_check(
            openscreen.openscreen_plan(
                bundle(clips=stacked)))
        for code in ("openscreen-overlapping-zooms",
                     "openscreen-no-cursor",
                     "openscreen-fast-caption"):
            self.assertIn(code, codes(result, "warning"))

    def test_licence_and_board(self):
        result = openscreen.openscreen_check(
            openscreen.openscreen_plan(
                bundle(board={}, licence="GPL-3.0")))
        self.assertEqual(codes(result, "error")[:2],
                         ["openscreen-board-undeclared",
                          "openscreen-licence"])

    def test_status(self):
        for status, code in (
                ("failed", "openscreen-output-failed"),
                ("running", "openscreen-status-unknown")):
            result = openscreen.openscreen_check(
                openscreen.openscreen_plan(
                    bundle(status=status)))
            self.assertIn(code, codes(result, "error"))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(data["rendered"])
        data["rendered"]["title"] = "tampered"
        result = openscreen.openscreen_check(
            openscreen.openscreen_plan(data))
        self.assertIn("openscreen-rendered-mismatch",
                      codes(result, "error"))
        data = bundle()
        del data["rendered"]
        result = openscreen.openscreen_check(
            openscreen.openscreen_plan(data))
        self.assertFalse(result["complete"])
        self.assertFalse(result["openscreen_ready"])

    def test_invalid_input_finding(self):
        result = openscreen.openscreen_check(
            openscreen.openscreen_plan(bundle(clips=[])))
        self.assertIn("openscreen-invalid-input",
                      codes(result, "error"))

    def test_accepted_waiver(self):
        data = warn_bundle()
        data["accepted"] = [{
            "code": "openscreen-unlabelled-zoom",
            "reason": "chapter added in voiceover"}]
        result = openscreen.openscreen_check(
            openscreen.openscreen_plan(data))
        self.assertEqual(result["warnings"], 0)
        self.assertEqual(result["waived"],
                         ["openscreen-unlabelled-zoom"])
        data["accepted"] = [{
            "code": "openscreen-unlabelled-zoom"}]
        result = openscreen.openscreen_check(
            openscreen.openscreen_plan(data))
        self.assertIn("openscreen-accept-no-reason",
                      codes(result, "error"))
        data["accepted"] = [{
            "code": "openscreen-nope", "reason": "x"}]
        result = openscreen.openscreen_check(
            openscreen.openscreen_plan(data))
        self.assertIn("openscreen-accept-unknown-code",
                      codes(result, "error"))

    def test_check_rederives_and_rejects_foreign(self):
        plan = openscreen.openscreen_plan(bundle())
        plan["findings"] = [{"code": "fake"}]
        result = openscreen.openscreen_check(plan)
        self.assertEqual(result["findings"], [])
        with self.assertRaises(ValueError):
            openscreen.openscreen_check({"kind": "autokast"})

    def test_report_text_coverage(self):
        report = openscreen.openscreen_report(
            openscreen.openscreen_plan(bundle()))
        self.assertEqual(report["by_code"], {})
        self.assertIn(
            "openscreen_ready=True — SHIPS", report["text"])
        coverage = openscreen.openscreen_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"][3],
                         "zoomed")


class OpenscreenRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.openscreen", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 258)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = core.HANDLERS["film.openscreen"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["openscreen_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = core.HANDLERS["film.openscreen"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.openscreen")

    def test_plan_trigger(self):
        plan = core.plan("openscreen project edit")
        self.assertIn("film.openscreen",
                      [s["id"] for s in plan["steps"]])

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.openscreen"]({"board": {}})

    def test_demo_file_hash(self):
        with open("examples/openscreen_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 218)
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
            report_sha(demo["openscreen_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["openscreen_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["openscreen_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
