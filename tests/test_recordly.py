"""اختبارات بوابة film.recordly (إطار مشروع التسجيل).

عناصر إثبات القلم الحي نفسها (مشروع فجر: مقدمة/
بناء/شحن)؛ قاموس التقرير وهاشاته وSVG والفصول
وبيان الإطارات معاد إنتاجها حرفيًا: الجيدة
3c888aed… والسيئة a14c929f… (خطآن وتحذير)
والتحذيرية 6325979f… (مشهد بلا عنوان). PNG الخام
e841d1ff… وورقة القلم المنشورة مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, recordly

PEN_GOOD_SHA = ("3c888aed9fe3999e7c6f615b3cd5c9bd301"
                "692510df7f60911382a1a5a2067e0")
PEN_BAD_SHA = ("a14c929fbd26f9e3b9e1ab6ee3a002b10b79"
               "075facb4f97c72af54316a7ac5d5")
PEN_WARN_SHA = ("6325979f5eb9b596e353d96a84a8d5b6ae7"
                "e25e762a7a9b4af431c14224248b5")
PEN_COMPILE_SHA = ("9922e223a6b1f43f1e2007fa5d648a2c89"
                   "f2e23f11cf3c412efc61c522b36e31")
PEN_BAD_FACTS_SHA = ("1b1c8d5906ebef5206c600188368905e"
                     "c4cf244848edd9725e381c8f564ac4d2")
PEN_WARN_FACTS_SHA = ("fcfaf1f3cacae19b7dce4b986ff71bb"
                      "d71496fbb9a0fde41c91668b78a2e2a7d")
PEN_SVG_SHA = ("d69f3c747c88005dbb5fabb9a04fe75e804e6"
               "d5887563be877dc9834a1bc3598")
PEN_CHAPTERS_SHA = ("a502de7a53811d50893ec923921d2ed17"
                    "3771910d7bac67e8730e241c32f79dc")
PEN_MANIFEST_SHA = ("2857c56807c324d752f99bef8cf7b84af"
                    "154c96345e2485d8600344147c86277")
PNG_SHA = ("e841d1ff97c1875c220163aa30d24a56c61f37a8"
           "8aa3e7cf3f1a69e5ba3f6584")


def scenes():
    return [
        {"id": "intro", "label": "Intro",
         "duration_s": 4.0,
         "focus": {"x": 0.06, "y": 0.15,
                   "w": 0.5, "h": 0.55},
         "webcam": {"corner": "top-right",
                    "size_frac": 0.18,
                    "shape": "circle"},
         "caption": "welcome to the dawn board"},
        {"id": "build", "label": "Build",
         "duration_s": 4.0,
         "focus": {"x": 0.35, "y": 0.15,
                   "w": 0.55, "h": 0.55},
         "webcam": {"corner": "top-left",
                    "size_frac": 0.2,
                    "shape": "rounded"},
         "caption": "build the framed project layout"},
        {"id": "ship", "label": "Ship",
         "duration_s": 4.0,
         "focus": {"x": 0.08, "y": 0.1,
                   "w": 0.6, "h": 0.6},
         "webcam": {"corner": "top-right",
                    "size_frac": 0.18, "shape": "rect"},
         "caption": "ship the finished frame"}]


def bundle(**over):
    data = {"board": {"name": "dawn-frame"},
            "licence": "contract-only",
            "title": "dawn-frame", "scenes": scenes(),
            "width": 1920, "height": 1080, "fps": 30,
            "padding": 64, "corner_radius": 32,
            "background": "#10141f",
            "webcam_margin": 24,
            "transition_s": 0.6,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = recordly.recordly_compile(
            data["title"], data["scenes"], data["width"],
            data["height"], data["fps"], data["padding"],
            data["corner_radius"], data["background"],
            data["webcam_margin"], data["transition_s"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_bundle():
    bad = scenes()
    for scene in bad:
        scene["webcam"] = {"x": 0.1, "y": 0.15,
                           "size_frac": 0.35,
                           "shape": "rect"}
    return bundle(licence="GPL-3.0", scenes=bad)


def warn_bundle():
    quiet = scenes()
    quiet[0]["label"] = ""
    return bundle(scenes=quiet)


def codes(result, severity=None):
    return [f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity]


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class RecordlyCompileTests(unittest.TestCase):
    def test_pen_proof_good_exact(self):
        report = recordly.recordly_report(
            recordly.recordly_plan(bundle()))
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertTrue(report["recordly_ready"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_pen_proof_bad_exact(self):
        report = recordly.recordly_report(
            recordly.recordly_plan(bad_bundle()))
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(
            codes(report),
            ["recordly-licence",
             "recordly-webcam-occludes-focus",
             "recordly-webcam-occludes-some"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertFalse(report["recordly_ready"])

    def test_pen_proof_warn_exact(self):
        report = recordly.recordly_report(
            recordly.recordly_plan(warn_bundle()))
        self.assertEqual(report_sha(report), PEN_WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(codes(report),
                         ["recordly-unlabelled-scene"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)

    def test_compile_project_measured(self):
        req = recordly.recordly_compile(
            "dawn-frame", scenes())
        self.assertEqual(req["sha256"], PEN_COMPILE_SHA)
        self.assertEqual(req["stats"]["scenes"], 3)
        self.assertEqual(req["stats"]["webcam_scenes"], 3)
        self.assertEqual(req["stats"]["frames"], 360)
        self.assertEqual(req["stats"]["duration_s"], 12.0)
        self.assertEqual(
            req["stats"]["caption_coverage"], 1.0)
        self.assertEqual(
            req["stats"]["webcam_travel_px"], 2808.379)
        self.assertEqual(
            req["content_rect"],
            {"x": 64.0, "y": 64.0, "w": 1792.0,
             "h": 952.0, "corner_radius": 32.0})
        again = recordly.recordly_compile(
            "dawn-frame", scenes())
        self.assertEqual(req, again)

    def test_at_transition_eases_webcam(self):
        hit = recordly.recordly_at(
            "dawn-frame", scenes(), 4.3)
        self.assertEqual(hit["frame"], 129)
        self.assertEqual(hit["scene"], "build")
        self.assertEqual(hit["local_s"], 0.3)
        self.assertEqual(hit["transition_factor"], 0.5)
        self.assertEqual(
            hit["webcam_rect"],
            {"x": 798.72, "y": 88.0, "w": 340.48,
             "h": 262.08})
        self.assertEqual(hit["webcam_shape"], "rounded")
        self.assertEqual(hit["focus_occlusion"], 0.094532)
        self.assertEqual(hit["caption_occlusion"], 0.0)

    def test_at_refuses_outside(self):
        for bad_t in (-1.0, 12.0, "x", True):
            with self.assertRaises(ValueError):
                recordly.recordly_at(
                    "dawn-frame", scenes(), bad_t)

    def test_occlusion_and_padding_measured(self):
        req = recordly.recordly_compile(
            "dawn-frame", scenes())
        self.assertEqual(
            req["caption_zone"],
            {"x": 64.0, "y": 901.76, "w": 1792.0,
             "h": 114.24})
        self.assertEqual(
            req["stats"]["padding_area_fraction"],
            0.177284)
        self.assertEqual(
            req["stats"]["max_focus_occlusion"], 0.0)
        self.assertEqual(
            req["stats"]["max_caption_occlusion"], 0.0)
        self.assertEqual(
            [s["webcam_travel_px"] for s in req["scenes"]],
            [0.0, 1404.822, 1403.556])
        self.assertEqual(len(req["layout_path"]), 360)
        self.assertEqual(
            req["layout_path"][129]["scene"], "build")

    def test_chapters_from_labelled_scenes(self):
        chapters = recordly.recordly_chapters_text(
            "dawn-frame", scenes())
        self.assertIn("START=4000", chapters)
        self.assertIn("title=Ship", chapters)

    def test_artifacts_hashes(self):
        png = recordly.recordly_png_bytes(
            "dawn-frame", scenes())
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)
        for fn, want in (
                (recordly.recordly_svg_text,
                 PEN_SVG_SHA),
                (recordly.recordly_chapters_text,
                 PEN_CHAPTERS_SHA),
                (recordly.recordly_manifest_text,
                 PEN_MANIFEST_SHA)):
            out = fn("dawn-frame", scenes())
            self.assertEqual(
                hashlib.sha256(out.encode()).hexdigest(),
                want)

    def test_structural_refusals(self):
        bad_shape = scenes()
        bad_shape[0]["webcam"]["shape"] = "oval"
        bad_corner = scenes()
        bad_corner[0]["webcam"]["corner"] = "middle"
        bad_size = scenes()
        bad_size[0]["webcam"]["size_frac"] = 0.9
        bad_focus = scenes()
        bad_focus[0]["focus"]["w"] = 0
        for bad in (("", scenes()), ("t", []),
                    ("t", bad_shape), ("t", bad_corner),
                    ("t", bad_size), ("t", bad_focus),
                    ("t", scenes(), 0),
                    ("t", scenes(), 1920, 1080, 30, 600),
                    ("t", scenes(), 1920, 1080, 30, 64, 32,
                     "red"),
                    ("t", scenes(), 1920, 1080, 30, 64, 32,
                     "#10141f", 24, 3.0)):
            with self.assertRaises(ValueError):
                recordly.recordly_compile(*bad)

    def test_focus_and_webcam_outside_block(self):
        outside = scenes()
        outside[0]["focus"] = {"x": 0.8, "y": 0.1,
                               "w": 0.5, "h": 0.5}
        result = recordly.recordly_check(
            recordly.recordly_plan(
                bundle(scenes=outside)))
        self.assertIn("recordly-focus-outside",
                      codes(result, "error"))
        outside = scenes()
        outside[0]["webcam"] = {"x": 0.95, "y": 0.0,
                                "size_frac": 0.2,
                                "shape": "rect"}
        result = recordly.recordly_check(
            recordly.recordly_plan(
                bundle(scenes=outside)))
        self.assertIn("recordly-webcam-outside",
                      codes(result, "error"))

    def test_caption_coverage_and_zone_block(self):
        quiet = scenes()
        for scene in quiet:
            scene["caption"] = ""
        result = recordly.recordly_check(
            recordly.recordly_plan(
                bundle(scenes=quiet)))
        self.assertIn("recordly-caption-coverage",
                      codes(result, "error"))
        blocked = scenes()
        blocked[0]["webcam"] = {"x": 0.1, "y": 0.75,
                                "size_frac": 0.6,
                                "shape": "rect"}
        result = recordly.recordly_check(
            recordly.recordly_plan(
                bundle(scenes=blocked)))
        self.assertIn("recordly-caption-zone-blocked",
                      codes(result, "error"))

    def test_framing_warnings(self):
        result = recordly.recordly_check(
            recordly.recordly_plan(
                bundle(padding=200, corner_radius=2)))
        self.assertIn("recordly-heavy-padding",
                      codes(result, "warning"))
        self.assertIn("recordly-sharp-corners",
                      codes(result, "warning"))
        skewed = scenes()
        skewed[0]["source_aspect"] = 1.0
        result = recordly.recordly_check(
            recordly.recordly_plan(
                bundle(scenes=skewed)))
        self.assertIn("recordly-aspect-distortion",
                      codes(result, "warning"))

    def test_no_webcam_fast_caption_jump_warn(self):
        bare = scenes()
        for scene in bare:
            scene["webcam"] = None
        bare[1]["caption"] = " ".join(["word"] * 20)
        result = recordly.recordly_check(
            recordly.recordly_plan(bundle(scenes=bare)))
        for code in ("recordly-no-webcam",
                     "recordly-fast-caption"):
            self.assertIn(code, codes(result, "warning"))
        result = recordly.recordly_check(
            recordly.recordly_plan(
                bundle(transition_s=0)))
        self.assertIn("recordly-webcam-jump",
                      codes(result, "warning"))

    def test_licence_and_board(self):
        result = recordly.recordly_check(
            recordly.recordly_plan(
                bundle(board={}, licence="GPL-3.0")))
        self.assertEqual(codes(result, "error")[:2],
                         ["recordly-board-undeclared",
                          "recordly-licence"])

    def test_status(self):
        for status, code in (
                ("failed", "recordly-output-failed"),
                ("running", "recordly-status-unknown")):
            result = recordly.recordly_check(
                recordly.recordly_plan(
                    bundle(status=status)))
            self.assertIn(code, codes(result, "error"))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(data["rendered"])
        data["rendered"]["title"] = "tampered"
        result = recordly.recordly_check(
            recordly.recordly_plan(data))
        self.assertIn("recordly-rendered-mismatch",
                      codes(result, "error"))
        data = bundle()
        del data["rendered"]
        result = recordly.recordly_check(
            recordly.recordly_plan(data))
        self.assertFalse(result["complete"])
        self.assertFalse(result["recordly_ready"])

    def test_invalid_input_finding(self):
        result = recordly.recordly_check(
            recordly.recordly_plan(bundle(scenes=[])))
        self.assertIn("recordly-invalid-input",
                      codes(result, "error"))

    def test_accepted_waiver(self):
        data = warn_bundle()
        data["accepted"] = [{
            "code": "recordly-unlabelled-scene",
            "reason": "chapter added in voiceover"}]
        result = recordly.recordly_check(
            recordly.recordly_plan(data))
        self.assertEqual(result["warnings"], 0)
        self.assertEqual(result["waived"],
                         ["recordly-unlabelled-scene"])
        data["accepted"] = [{
            "code": "recordly-unlabelled-scene"}]
        result = recordly.recordly_check(
            recordly.recordly_plan(data))
        self.assertIn("recordly-accept-no-reason",
                      codes(result, "error"))
        data["accepted"] = [{
            "code": "recordly-nope", "reason": "x"}]
        result = recordly.recordly_check(
            recordly.recordly_plan(data))
        self.assertIn("recordly-accept-unknown-code",
                      codes(result, "error"))

    def test_check_rederives_and_rejects_foreign(self):
        plan = recordly.recordly_plan(bundle())
        plan["findings"] = [{"code": "fake"}]
        result = recordly.recordly_check(plan)
        self.assertEqual(result["findings"], [])
        with self.assertRaises(ValueError):
            recordly.recordly_check({"kind": "openscreen"})

    def test_report_text_coverage(self):
        report = recordly.recordly_report(
            recordly.recordly_plan(bundle()))
        self.assertEqual(report["by_code"], {})
        self.assertIn(
            "recordly_ready=True — SHIPS", report["text"])
        coverage = recordly.recordly_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"][2],
                         "webcam")


class RecordlyRegistrationTests(unittest.TestCase):
    def test_registered(self):
        # Parent registers film.recordly (and one more
        # slice) in core; 220 total after integration.
        self.assertIn("film.recordly", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 362)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = recordly.HANDLERS["film.recordly"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["recordly_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = recordly.HANDLERS["film.recordly"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.recordly")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            recordly.HANDLERS["film.recordly"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/recordly_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 220)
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
            report_sha(demo["recordly_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["recordly_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["recordly_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["recordly_failure"]["errors"], 2)
        self.assertEqual(
            demo["recordly_failure"]["warnings"], 1)


if __name__ == "__main__":
    unittest.main()
