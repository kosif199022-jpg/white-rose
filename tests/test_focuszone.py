"""اختبارات بوابة film.focuszone (مناطق تركيز
العرض الصامت).

عناصر إثبات القلم الحي نفسها (عرض فجر: مقدمة/
بناء/تفصيل/شحن)؛ قاموس التقرير وهاشاته وSVG
والفصول وبيان الكاميرا معاد إنتاجها حرفيًا:
الجيدة d5fcd45f… والسيئة 991adb93… (خطآن)
والتحذيرية 0ad58c10… (ضربة بلا عنوان/صامتة) —
وهي هاشات facts/التجميع، وهاشات التقرير الكاملة
مثبتة أيضًا. PNG الخام 89a27082… وورقة القلم
المنشورة مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, focuszone

PEN_GOOD_FACTS_SHA = (
    "d5fcd45f11bf15dd6dccf011ad16356ec"
    "81d2333d8b96d77a5f47c0cb371eb9a")
PEN_BAD_FACTS_SHA = (
    "991adb93a8d4c1703efe2599a2fc77cb8"
    "734df1e041757635cd24eb3440728d3")
PEN_WARN_FACTS_SHA = (
    "0ad58c10fa45e96f4e95a177e0438c113"
    "fa58ac949c321483532dc43ba9858ea")
PEN_GOOD_REPORT_SHA = (
    "88dd562f32dce94fc763cd81d264fc845"
    "883892a1edd256e85f99a18b9a41d23")
PEN_BAD_REPORT_SHA = (
    "bc73f0c08ab753cbf4cdf83ff9e85f1ce"
    "4091111681269c540083931235a4f7b")
PEN_WARN_REPORT_SHA = (
    "b0cff5fe049fe726d899e271f1a9652fa"
    "e932fbb136b2bf0a8155fbe331b01e2")
PEN_SVG_SHA = ("b52c77c171d4572575b740354f8f9731cf4"
               "f4669b031093b9981dd90076719f3")
PEN_CHAPTERS_SHA = ("8672c5ee4b4a99437b54830f521ab832"
                    "2aafe025cec6b6d8ebc6ed8de141a15a")
PEN_MANIFEST_SHA = ("57657047f41a67ca3fafc828d936e5e0"
                    "455631569dd2cf5e184b8fe0ddddec1a")
PNG_SHA = ("89a27082c66cd500dac4ffe53f693cc2204bc7"
           "311d813d9ca9c9f9c2a6ca73dc")


def beats():
    return [
        {"id": "intro", "label": "Intro",
         "duration_s": 3.0, "zone": "wide",
         "caption": "welcome to the dawn demo"},
        {"id": "build", "label": "Build",
         "duration_s": 4.0, "zone": "focus",
         "focus_rect": {"x": 600, "y": 300,
                        "w": 480, "h": 270},
         "zoom": 2.0,
         "caption": "build the focus zone here"},
        {"id": "detail", "label": "Detail",
         "duration_s": 4.0, "zone": "focus",
         "focus_rect": {"x": 1100, "y": 350,
                        "w": 400, "h": 240},
         "zoom": 2.2,
         "caption": "check the detail closely now"},
        {"id": "ship", "label": "Ship",
         "duration_s": 3.0, "zone": "wide",
         "caption": "ship the finished demo"}]


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "contract-only",
            "title": "dawn-demo", "beats": beats(),
            "width": 1920, "height": 1080,
            "source_width": 1920,
            "source_height": 1080, "fps": 30,
            "capture_fps": 30, "required_fps": 30,
            "transition_s": 0.6,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = focuszone.focuszone_compile(
            data["title"], data["beats"], data["width"],
            data["height"], data["source_width"],
            data["source_height"], data["fps"],
            data["capture_fps"], data["required_fps"],
            data["transition_s"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_bundle():
    return bundle(licence="GPL-3.0", capture_fps=15)


def warn_bundle():
    quiet = beats()
    quiet[0]["label"] = ""
    quiet[0]["caption"] = ""
    return bundle(beats=quiet)


def codes(result, severity=None):
    return [f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity]


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class FocuszoneCompileTests(unittest.TestCase):
    def test_pen_proof_good_exact(self):
        report = focuszone.focuszone_report(
            focuszone.focuszone_plan(bundle()))
        self.assertEqual(report_sha(report),
                         PEN_GOOD_REPORT_SHA)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertTrue(report["focuszone_ready"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_GOOD_FACTS_SHA)

    def test_pen_proof_bad_exact(self):
        report = focuszone.focuszone_report(
            focuszone.focuszone_plan(bad_bundle()))
        self.assertEqual(report_sha(report),
                         PEN_BAD_REPORT_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(
            codes(report),
            ["focuszone-licence",
             "focuszone-capture-fps"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertFalse(report["focuszone_ready"])

    def test_pen_proof_warn_exact(self):
        report = focuszone.focuszone_report(
            focuszone.focuszone_plan(warn_bundle()))
        self.assertEqual(report_sha(report),
                         PEN_WARN_REPORT_SHA)
        self.assertEqual(report["warnings"], 2)
        self.assertEqual(
            codes(report),
            ["focuszone-unlabelled-beat",
             "focuszone-silent-beat"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)

    def test_compile_beats_measured(self):
        req = focuszone.focuszone_compile(
            "dawn-demo", beats())
        self.assertEqual(req["sha256"],
                         PEN_GOOD_FACTS_SHA)
        self.assertEqual(req["stats"]["beats"], 4)
        self.assertEqual(req["stats"]["focus_beats"], 2)
        self.assertEqual(req["stats"]["wide_beats"], 2)
        self.assertEqual(req["stats"]["frames"], 420)
        self.assertEqual(req["stats"]["duration_s"], 14.0)
        self.assertEqual(req["stats"]["zoom_max"], 2.2)
        self.assertEqual(
            req["stats"]["camera_travel_px"], 967.913)
        self.assertEqual(
            req["stats"]["caption_coverage"], 1.0)
        again = focuszone.focuszone_compile(
            "dawn-demo", beats())
        self.assertEqual(req, again)

    def test_at_transition_exact(self):
        hit = focuszone.focuszone_at(
            "dawn-demo", beats(), 3.3)
        self.assertEqual(hit, {
            "time_s": 3.3, "frame": 99, "beat": "build",
            "label": "Build", "zone": "focus",
            "local_s": 0.3,
            "camera_centre": [900.0, 487.5],
            "scale": 1.5,
            "crop_rect": {"x": 260.0, "y": 127.5,
                          "w": 1280.0, "h": 720.0},
            "focus_rect": {"x": 600.0, "y": 300.0,
                           "w": 480.0, "h": 270.0},
            "transition_factor": 0.5,
            "containment": 1.0,
            "caption": "build the focus zone here"})

    def test_at_settled_wide_and_refusal(self):
        settled = focuszone.focuszone_at(
            "dawn-demo", beats(), 5.0)
        self.assertEqual(settled["scale"], 2.0)
        self.assertEqual(settled["camera_centre"],
                         [840.0, 435.0])
        self.assertEqual(settled["transition_factor"],
                         1.0)
        wide = focuszone.focuszone_at(
            "dawn-demo", beats(), 1.0)
        self.assertEqual(wide["zone"], "wide")
        self.assertEqual(wide["scale"], 1.0)
        self.assertIsNone(wide["focus_rect"])
        for bad_t in (-1.0, 14.0, "x"):
            with self.assertRaises(ValueError):
                focuszone.focuszone_at(
                    "dawn-demo", beats(), bad_t)

    def test_containment_and_margins(self):
        req = focuszone.focuszone_compile(
            "dawn-demo", beats())
        build, detail = req["beats"][1], req["beats"][2]
        self.assertEqual(build["focus_margins"], {
            "left": 240.0, "right": 240.0,
            "top": 135.0, "bottom": 135.0})
        self.assertEqual(detail["focus_margins"], {
            "left": 236.364, "right": 236.363,
            "top": 125.455, "bottom": 125.454})
        self.assertEqual(req["stats"]["min_containment"],
                         1.0)
        for point in req["camera_path"]:
            crop = point["crop_rect"]
            self.assertGreaterEqual(crop["x"], -1e-9)
            self.assertGreaterEqual(crop["y"], -1e-9)
            self.assertLessEqual(crop["x"] + crop["w"],
                                 1920.0 + 1e-9)
            self.assertLessEqual(crop["y"] + crop["h"],
                                 1080.0 + 1e-9)

    def test_capture_fps_hard_fail(self):
        req = focuszone.focuszone_compile(
            "dawn-demo", beats(), capture_fps=15)
        self.assertFalse(req["stats"]["capture_fps_ok"])
        self.assertEqual(
            req["stats"]["capture_fps_deficit"], 15.0)
        result = focuszone.focuszone_check(
            focuszone.focuszone_plan(
                bundle(capture_fps=15)))
        self.assertEqual(codes(result, "error"),
                         ["focuszone-capture-fps"])
        self.assertIn("deficit 15",
                      result["findings"][0]["message"])

    def test_artifacts_hashes_and_chapters(self):
        png = focuszone.focuszone_png_bytes(
            "dawn-demo", beats())
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)
        for fn, want in (
                (focuszone.focuszone_svg_text,
                 PEN_SVG_SHA),
                (focuszone.focuszone_chapters_text,
                 PEN_CHAPTERS_SHA),
                (focuszone.focuszone_manifest_text,
                 PEN_MANIFEST_SHA)):
            out = fn("dawn-demo", beats())
            self.assertEqual(
                hashlib.sha256(out.encode()).hexdigest(),
                want)
        chapters = focuszone.focuszone_chapters_text(
            "dawn-demo", beats())
        self.assertIn("START=3000", chapters)
        self.assertIn("title=Ship", chapters)

    def test_structural_refusals(self):
        no_focus = beats()
        del no_focus[1]["focus_rect"]
        low_zoom = beats()
        low_zoom[1]["zoom"] = 0.5
        bad_zone = beats()
        bad_zone[0]["zone"] = "close"
        gap = beats()
        gap[1]["start_s"] = 9.0
        gap[1]["end_s"] = 13.0
        for bad in (("", beats()), ("t", []),
                    ("t", no_focus), ("t", low_zoom),
                    ("t", bad_zone), ("t", gap),
                    ("t", beats(), 0),
                    ("t", beats(), 1920, 1080, None,
                     None, 30, 0),
                    ("t", beats(), 1920, 1080, None,
                     None, 30, 30, 30, 2.5)):
            with self.assertRaises(ValueError):
                focuszone.focuszone_compile(*bad)

    def test_focus_outside_and_containment_block(self):
        outside = beats()
        outside[1]["focus_rect"] = {
            "x": 1700, "y": 300, "w": 480, "h": 270}
        result = focuszone.focuszone_check(
            focuszone.focuszone_plan(
                bundle(beats=outside)))
        self.assertIn("focuszone-focus-outside",
                      codes(result, "error"))
        huge = beats()
        huge[1]["focus_rect"] = {
            "x": 200, "y": 100, "w": 1500, "h": 800}
        result = focuszone.focuszone_check(
            focuszone.focuszone_plan(bundle(beats=huge)))
        self.assertIn("focuszone-containment",
                      codes(result, "error"))
        self.assertNotIn("focuszone-focus-outside",
                         codes(result, "error"))

    def test_caption_coverage_blocks(self):
        quiet = beats()
        for beat in quiet:
            beat["caption"] = ""
        result = focuszone.focuszone_check(
            focuszone.focuszone_plan(
                bundle(beats=quiet)))
        self.assertIn("focuszone-caption-coverage",
                      codes(result, "error"))

    def test_focus_warnings(self):
        tiny = beats()
        tiny[1]["focus_rect"] = {
            "x": 800, "y": 400, "w": 10, "h": 10}
        result = focuszone.focuszone_check(
            focuszone.focuszone_plan(bundle(beats=tiny)))
        self.assertIn("focuszone-tiny-focus",
                      codes(result, "warning"))
        deep = beats()
        deep[1]["zoom"] = 3.5
        deep[2]["transition_s"] = 0.1
        deep[3]["caption"] = " ".join(["word"] * 20)
        result = focuszone.focuszone_check(
            focuszone.focuszone_plan(bundle(beats=deep)))
        for code in ("focuszone-excessive-zoom",
                     "focuszone-fast-camera",
                     "focuszone-fast-caption"):
            self.assertIn(code, codes(result, "warning"))
        wide = beats()
        for beat in wide:
            beat["zone"] = "wide"
        result = focuszone.focuszone_check(
            focuszone.focuszone_plan(bundle(beats=wide)))
        self.assertIn("focuszone-no-focus-beats",
                      codes(result, "warning"))

    def test_licence_and_board(self):
        result = focuszone.focuszone_check(
            focuszone.focuszone_plan(
                bundle(board={}, licence="MIT")))
        self.assertEqual(codes(result, "error")[:2],
                         ["focuszone-board-undeclared",
                          "focuszone-licence"])

    def test_status(self):
        for status, code in (
                ("failed", "focuszone-output-failed"),
                ("running", "focuszone-status-unknown")):
            result = focuszone.focuszone_check(
                focuszone.focuszone_plan(
                    bundle(status=status)))
            self.assertIn(code, codes(result, "error"))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(data["rendered"])
        data["rendered"]["title"] = "tampered"
        result = focuszone.focuszone_check(
            focuszone.focuszone_plan(data))
        self.assertIn("focuszone-rendered-mismatch",
                      codes(result, "error"))
        data = bundle()
        del data["rendered"]
        result = focuszone.focuszone_check(
            focuszone.focuszone_plan(data))
        self.assertFalse(result["complete"])
        self.assertFalse(result["focuszone_ready"])

    def test_invalid_input_finding(self):
        result = focuszone.focuszone_check(
            focuszone.focuszone_plan(bundle(beats=[])))
        self.assertIn("focuszone-invalid-input",
                      codes(result, "error"))

    def test_accepted_waiver(self):
        data = warn_bundle()
        data["accepted"] = [
            {"code": "focuszone-unlabelled-beat",
             "reason": "chapter added in voiceover"},
            {"code": "focuszone-silent-beat",
             "reason": "silent intro by design"}]
        result = focuszone.focuszone_check(
            focuszone.focuszone_plan(data))
        self.assertEqual(result["warnings"], 0)
        self.assertEqual(
            result["waived"],
            ["focuszone-silent-beat",
             "focuszone-unlabelled-beat"])
        data["accepted"] = [{
            "code": "focuszone-silent-beat"}]
        result = focuszone.focuszone_check(
            focuszone.focuszone_plan(data))
        self.assertIn("focuszone-accept-no-reason",
                      codes(result, "error"))
        data["accepted"] = [{
            "code": "focuszone-nope", "reason": "x"}]
        result = focuszone.focuszone_check(
            focuszone.focuszone_plan(data))
        self.assertIn("focuszone-accept-unknown-code",
                      codes(result, "error"))

    def test_check_rederives_and_rejects_foreign(self):
        plan = focuszone.focuszone_plan(bundle())
        plan["findings"] = [{"code": "fake"}]
        result = focuszone.focuszone_check(plan)
        self.assertEqual(result["findings"], [])
        with self.assertRaises(ValueError):
            focuszone.focuszone_check(
                {"kind": "openscreen"})

    def test_report_text_coverage(self):
        report = focuszone.focuszone_report(
            focuszone.focuszone_plan(bundle()))
        self.assertEqual(report["by_code"], {})
        self.assertIn(
            "focuszone_ready=True — SHIPS", report["text"])
        coverage = focuszone.focuszone_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"][3],
                         "contained")


class FocuszoneRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.focuszone", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 326)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = focuszone.HANDLERS["film.focuszone"](
            payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["focuszone_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_GOOD_FACTS_SHA)

    def test_declared_mode(self):
        out = focuszone.HANDLERS["film.focuszone"](
            bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.focuszone")

    def test_plan_trigger(self):
        plan = core.plan("focuszone beat script")
        self.assertIn("film.focuszone",
                      [s["id"] for s in plan["steps"]])

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            focuszone.HANDLERS["film.focuszone"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/focuszone_demo.json",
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
            PEN_GOOD_FACTS_SHA)
        self.assertEqual(
            report_sha(demo["focuszone_success"]),
            PEN_GOOD_REPORT_SHA)
        self.assertEqual(
            report_sha(demo["focuszone_warnings"]),
            PEN_WARN_REPORT_SHA)
        self.assertEqual(
            report_sha(demo["focuszone_failure"]),
            PEN_BAD_REPORT_SHA)
        self.assertEqual(
            demo["focuszone_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
