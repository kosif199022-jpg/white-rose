"""اختبارات بوابة film.elemzoom (تكبير واعٍ بالعنصر).

عناصر إثبات القلم الحي نفسها (عرض فجر: صندوق بحث
وزر تصدير وحقل تعليق وثلاث نقرات)؛ قاموس التقرير
وهاشاته وSVG والفصول والبيان معاد إنتاجها حرفيًا:
الجيدة 83eb1816… والسيئة 83c245c0… (خطآن)
والتحذيرية 3bb9bc21… (بلا عناوين). PNG الخام
9f2dd6bf… وورقة القلم المنشورة مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, elemzoom

PEN_GOOD_SHA = ("83eb1816dd38dbe20e94a1493f5583fda52d0"
                "39b6c3a3d1517cfd0fe501b02d8")
PEN_BAD_SHA = ("83c245c06f637c604c08e9e78d539232bdbc90"
               "3d6dccd97b9a767680ad4e6641")
PEN_WARN_SHA = ("3bb9bc21e45e17945ca1948e170e6078e725cd"
                "1ca19eab69bdd62366acd303af")
PEN_COMPILE_SHA = ("167f05f4e56dd8ac0d5502f186c57d45c5d7"
                   "e61afb83ebf77cbfbc2d9a047dc8")
PEN_BAD_FACTS_SHA = ("1c763881801ff5f5708300691a8293f7c48"
                     "a0c7a394ccbf2c91e979f137e36bf")
PEN_WARN_FACTS_SHA = ("53c35ccded97fa84ab65acb0db143e091b"
                      "fe1ba961dac6a55d51622ab7bf53ea")
PEN_SVG_SHA = ("aa8a1789478681953cec1b7c8eaeee48c0e43da"
               "4916a33fb0e6e7858dc018129")
PEN_CHAPTERS_SHA = ("257e0e63c4167855323812c676503485b19"
                    "744ccd0a40ca0a6e8842abd4ad382")
PEN_MANIFEST_SHA = ("649539a9dc75d179a79c04010275ca36fef9"
                    "8aa7407558b485704ccf857b4664")
PNG_SHA = ("9f2dd6bfe34bff8e976ebb64a66ef4dff2fb11ab83"
           "d3c4547611fc0424dd340d")


def elements():
    return [
        {"id": "search-box", "label": "Search box",
         "kind": "input", "x": 600, "y": 220, "w": 520,
         "h": 90, "confidence": 0.97},
        {"id": "export-btn", "label": "Export button",
         "kind": "button", "x": 1150, "y": 760,
         "w": 520, "h": 110, "confidence": 0.95},
        {"id": "caption-field", "label": "Caption field",
         "kind": "input", "x": 420, "y": 620,
         "w": 640, "h": 120, "confidence": 0.93}]


def clicks():
    return [{"t": 2.0, "x": 860, "y": 265,
             "label": "search"},
            {"t": 6.5, "x": 1410, "y": 815,
             "label": "export"},
            {"t": 10.5, "x": 740, "y": 680,
             "label": "caption"}]


def captions():
    return [
        {"start_s": 0, "end_s": 4.5,
         "text": "open the dawn panel"},
        {"start_s": 4.5, "end_s": 9,
         "text": "search the export command"},
        {"start_s": 9, "end_s": 14,
         "text": "publish the reel now"}]


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "contract-only",
            "title": "dawn-demo",
            "elements": elements(), "clicks": clicks(),
            "duration_s": 14.0, "fps": 30,
            "width": 1920, "height": 1080,
            "pad_frac": 0.35, "min_zoom": 1.2,
            "max_zoom": 2.5, "hold_s": 1.2,
            "ease_s": 0.6, "min_confidence": 0.6,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = elemzoom.elemzoom_compile(
            data["title"], data["elements"],
            data["clicks"], data["duration_s"],
            fps=data["fps"], width=data["width"],
            height=data["height"],
            pad_frac=data["pad_frac"],
            min_zoom=data["min_zoom"],
            max_zoom=data["max_zoom"],
            hold_s=data["hold_s"],
            ease_s=data["ease_s"],
            min_confidence=data["min_confidence"],
            captions=data["captions"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_bundle():
    els = elements() + [
        {"id": "offscreen", "label": "Offscreen",
         "kind": "panel", "x": 1800, "y": 220, "w": 520,
         "h": 90, "confidence": 0.9}]
    return bundle(licence="GPL-3.0", elements=els)


def warn_bundle():
    els, cks = elements(), clicks()
    for element in els:
        element["label"] = ""
    for click in cks:
        click["label"] = ""
    return bundle(elements=els, clicks=cks)


def codes(result, severity=None):
    return [f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity]


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class ElemzoomCompileTests(unittest.TestCase):
    def test_pen_proof_good_exact(self):
        report = elemzoom.elemzoom_report(
            elemzoom.elemzoom_plan(bundle()))
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertTrue(report["elemzoom_ready"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_pen_proof_bad_exact(self):
        report = elemzoom.elemzoom_report(
            elemzoom.elemzoom_plan(bad_bundle()))
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(
            codes(report),
            ["elemzoom-licence",
             "elemzoom-element-outside"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertFalse(report["elemzoom_ready"])

    def test_pen_proof_warn_exact(self):
        report = elemzoom.elemzoom_report(
            elemzoom.elemzoom_plan(warn_bundle()))
        self.assertEqual(report_sha(report), PEN_WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(codes(report),
                         ["elemzoom-unlabelled"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)

    def test_compile_fit_and_containment(self):
        req = elemzoom.elemzoom_compile(
            "dawn-demo", elements(), clicks(), 14.0,
            captions=captions())
        self.assertEqual(req["sha256"], PEN_COMPILE_SHA)
        st = req["stats"]
        self.assertEqual(st["regions"], 3)
        self.assertEqual(st["elements"], 3)
        self.assertEqual(st["matched_clicks"], 3)
        self.assertEqual(st["frames"], 420)
        self.assertEqual(st["containment"], 1.0)
        self.assertEqual(st["caption_coverage"], 1.0)
        # 520px element + 35% pad each side fills
        # 884px of 1920 -> fitted scale 1920/884.
        self.assertEqual(req["elements"][0]["scale"],
                         round(1920 / 884, 6))
        self.assertEqual(req["regions"][0]["start_s"],
                         1.4)
        self.assertEqual(req["regions"][0]["end_s"], 3.2)
        self.assertEqual(req["regions"][0]["elements"],
                         ["search-box"])
        again = elemzoom.elemzoom_compile(
            "dawn-demo", elements(), clicks(), 14.0,
            captions=captions())
        self.assertEqual(req, again)

    def test_at_element_exact(self):
        hit = elemzoom.elemzoom_at(
            "dawn-demo", elements(), clicks(), 14.0, 2.3,
            captions=captions())
        self.assertEqual(hit, {
            "time_s": 2.3, "frame": 69,
            "scale": 1.972225,
            "centre": [866.081, 281.723],
            "crop": [379.321, 7.92, 973.52, 547.605],
            "region": "zoom-1", "element": "search-box"})

    def test_at_refuses_outside(self):
        for bad_t in (-1.0, 14.0, 99.0, "x", True):
            with self.assertRaises(ValueError):
                elemzoom.elemzoom_at(
                    "dawn-demo", elements(), clicks(),
                    14.0, bad_t, captions=captions())

    def test_camera_measured_and_crop_clamped(self):
        req = elemzoom.elemzoom_compile(
            "dawn-demo", elements(), clicks(), 14.0,
            captions=captions())
        st = req["stats"]
        self.assertEqual(st["zoom_time_s"], 5.4)
        self.assertEqual(st["zoom_coverage"], 0.385714)
        self.assertEqual(st["max_scale"], 2.100744)
        self.assertEqual(st["contained_frames"], 57)
        self.assertEqual(st["hold_frames"], 57)
        self.assertEqual(st["zoom_frames"], 265)
        self.assertEqual(st["camera_travel_px"],
                         2151.101)
        self.assertEqual(st["peak_speed_px_s"],
                         1505.79)
        self.assertEqual(len(req["samples"]), 421)
        for sample in req["samples"]:
            left, top, w, h = sample["crop"]
            self.assertGreaterEqual(left, 0)
            self.assertGreaterEqual(top, 0)
            self.assertLessEqual(left + w, 1920 + 1e-6)
            self.assertLessEqual(top + h, 1080 + 1e-6)

    def test_artifacts_hashes(self):
        png = elemzoom.elemzoom_png_bytes(
            "dawn-demo", elements(), clicks(), 14.0,
            captions=captions())
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)
        for fn, want in (
                (elemzoom.elemzoom_svg_text, PEN_SVG_SHA),
                (elemzoom.elemzoom_chapters_text,
                 PEN_CHAPTERS_SHA),
                (elemzoom.elemzoom_manifest_text,
                 PEN_MANIFEST_SHA)):
            out = fn("dawn-demo", elements(), clicks(),
                     14.0, captions=captions())
            self.assertEqual(
                hashlib.sha256(out.encode()).hexdigest(),
                want)
        chapters = elemzoom.elemzoom_chapters_text(
            "dawn-demo", elements(), clicks(), 14.0,
            captions=captions())
        self.assertIn("zoom-1 1.400..3.200", chapters)
        self.assertIn("zoom-3 9.900..11.700", chapters)

    def test_structural_refusals(self):
        for bad in (("", elements(), clicks(), 14.0),
                    ("t", elements(), clicks(), 0),
                    ("t", [{"id": "x", "x": 0, "y": 0,
                            "w": 0, "h": 10}],
                     clicks(), 14.0),
                    ("t", [{"id": "x", "x": 0, "y": 0,
                            "w": 10, "h": 10,
                            "confidence": 2.0}],
                     clicks(), 14.0),
                    ("t", elements(),
                     [{"t": 99, "x": 1, "y": 1}], 14.0),
                    ("t", elements(),
                     [{"t": 1, "x": float("nan"),
                       "y": 1}], 14.0),
                    ("t", elements(), clicks(), "14")):
            with self.assertRaises(ValueError):
                elemzoom.elemzoom_compile(*bad)
        for kwargs in ({"min_zoom": 3.0, "max_zoom": 2.0},
                       {"pad_frac": -0.1},
                       {"hold_s": -1.0},
                       {"ease_s": 0},
                       {"min_confidence": 1.5},
                       {"captions": [
                           {"start_s": 5, "end_s": 4,
                            "text": "x"}]}):
            with self.assertRaises(ValueError):
                elemzoom.elemzoom_compile(
                    "t", elements(), clicks(), 14.0,
                    **kwargs)

    def test_smallest_containing_and_merge(self):
        els = [
            {"id": "panel", "label": "Panel",
             "kind": "panel", "x": 400, "y": 200,
             "w": 900, "h": 500, "confidence": 0.9},
            {"id": "ok-btn", "label": "OK",
             "kind": "button", "x": 700, "y": 400,
             "w": 300, "h": 100, "confidence": 0.9}]
        cks = [{"t": 2.0, "x": 850, "y": 450,
                "label": "ok"},
               {"t": 3.0, "x": 500, "y": 300,
                "label": "panel"}]
        req = elemzoom.elemzoom_compile(
            "dawn-demo", els, cks, 14.0,
            captions=captions())
        self.assertEqual(req["clicks"][0]["element"],
                         "ok-btn")
        self.assertTrue(req["clicks"][0]["ambiguous"])
        self.assertEqual(req["stats"]["ambiguous_clicks"],
                         [0])
        self.assertEqual(req["stats"]["regions"], 1)
        self.assertEqual(req["regions"][0]["elements"],
                         ["ok-btn", "panel"])
        result = elemzoom.elemzoom_check(
            elemzoom.elemzoom_plan(
                bundle(elements=els, clicks=cks)))
        self.assertIn("elemzoom-ambiguous-click",
                      codes(result, "warning"))

    def test_unmatched_duplicate_and_empty(self):
        cks = clicks() + [{"t": 12.5, "x": 60, "y": 60,
                           "label": "void"}]
        result = elemzoom.elemzoom_check(
            elemzoom.elemzoom_plan(bundle(clicks=cks)))
        self.assertIn("elemzoom-unmatched-click",
                      codes(result, "error"))
        els = elements()
        els[1]["id"] = "search-box"
        result = elemzoom.elemzoom_check(
            elemzoom.elemzoom_plan(bundle(elements=els)))
        self.assertIn("elemzoom-duplicate-id",
                      codes(result, "error"))
        result = elemzoom.elemzoom_check(
            elemzoom.elemzoom_plan(
                bundle(elements=[], clicks=[])))
        self.assertIn("elemzoom-no-elements",
                      codes(result, "error"))
        self.assertIn("elemzoom-no-clicks",
                      codes(result, "error"))

    def test_tiny_lowconf_excessive_warn(self):
        els = elements() + [
            {"id": "dot", "label": "Dot", "kind": "icon",
             "x": 100, "y": 100, "w": 24, "h": 16,
             "confidence": 0.4}]
        result = elemzoom.elemzoom_check(
            elemzoom.elemzoom_plan(bundle(elements=els)))
        self.assertTrue(result["ok"])
        for code in ("elemzoom-low-confidence",
                     "elemzoom-tiny-element",
                     "elemzoom-excessive-zoom"):
            self.assertIn(code, codes(result, "warning"))

    def test_containment_and_caption_block(self):
        big = [{"id": "big", "label": "Big",
                "kind": "panel", "x": 100, "y": 100,
                "w": 900, "h": 500, "confidence": 0.9}]
        result = elemzoom.elemzoom_check(
            elemzoom.elemzoom_plan(bundle(
                elements=big,
                clicks=[{"t": 2.0, "x": 550, "y": 350,
                         "label": "big"}],
                min_zoom=2.5, max_zoom=2.5)))
        self.assertIn("elemzoom-containment",
                      codes(result, "error"))
        result = elemzoom.elemzoom_check(
            elemzoom.elemzoom_plan(bundle(captions=[])))
        self.assertIn("elemzoom-caption-coverage",
                      codes(result, "error"))

    def test_fast_camera_caption_and_order_warn(self):
        els = [
            {"id": "a", "label": "A", "kind": "button",
             "x": 0, "y": 0, "w": 200, "h": 100,
             "confidence": 0.9},
            {"id": "b", "label": "B", "kind": "button",
             "x": 1700, "y": 900, "w": 200, "h": 100,
             "confidence": 0.9}]
        cks = [{"t": 2.0, "x": 100, "y": 50},
               {"t": 2.5, "x": 1800, "y": 950},
               {"t": 3.0, "x": 100, "y": 50}]
        result = elemzoom.elemzoom_check(
            elemzoom.elemzoom_plan(
                bundle(elements=els, clicks=cks)))
        self.assertIn("elemzoom-fast-camera",
                      codes(result, "warning"))
        fast = captions()
        fast[0]["text"] = " ".join(["word"] * 30)
        result = elemzoom.elemzoom_check(
            elemzoom.elemzoom_plan(bundle(captions=fast)))
        self.assertIn("elemzoom-fast-caption",
                      codes(result, "warning"))
        shuffled = clicks()
        shuffled[0], shuffled[1] = \
            shuffled[1], shuffled[0]
        result = elemzoom.elemzoom_check(
            elemzoom.elemzoom_plan(
                bundle(clicks=shuffled)))
        self.assertIn("elemzoom-out-of-order",
                      codes(result, "warning"))

    def test_licence_and_board(self):
        result = elemzoom.elemzoom_check(
            elemzoom.elemzoom_plan(
                bundle(board={}, licence="MIT")))
        self.assertEqual(codes(result, "error")[:2],
                         ["elemzoom-board-undeclared",
                          "elemzoom-licence"])

    def test_status(self):
        for status, code in (
                ("failed", "elemzoom-output-failed"),
                ("running", "elemzoom-status-unknown")):
            result = elemzoom.elemzoom_check(
                elemzoom.elemzoom_plan(
                    bundle(status=status)))
            self.assertIn(code, codes(result, "error"))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(data["rendered"])
        data["rendered"]["sha256"] = "0" * 64
        result = elemzoom.elemzoom_check(
            elemzoom.elemzoom_plan(data))
        self.assertEqual(result["errors"], 1)
        self.assertEqual(codes(result),
                         ["elemzoom-rendered-mismatch"])
        data = bundle()
        del data["rendered"]
        result = elemzoom.elemzoom_check(
            elemzoom.elemzoom_plan(data))
        self.assertFalse(result["complete"])
        self.assertFalse(result["elemzoom_ready"])

    def test_invalid_input_finding(self):
        result = elemzoom.elemzoom_check(
            elemzoom.elemzoom_plan(
                bundle(elements="nope")))
        self.assertIn("elemzoom-invalid-input",
                      codes(result, "error"))

    def test_accepted_waiver(self):
        data = warn_bundle()
        data["accepted"] = [{
            "code": "elemzoom-unlabelled",
            "reason": "chapter added in voiceover"}]
        result = elemzoom.elemzoom_check(
            elemzoom.elemzoom_plan(data))
        self.assertEqual(result["warnings"], 0)
        self.assertEqual(result["waived"],
                         ["elemzoom-unlabelled"])
        # errors_first shape: waiver errors precede
        # the remaining findings.
        data["accepted"] = [{
            "code": "elemzoom-unlabelled"}]
        result = elemzoom.elemzoom_check(
            elemzoom.elemzoom_plan(data))
        self.assertEqual(
            codes(result),
            ["elemzoom-accept-no-reason",
             "elemzoom-unlabelled"])
        self.assertEqual(
            result["findings"][0]["message"],
            "accepted finding without a reason")
        data["accepted"] = [{
            "code": "elemzoom-nope", "reason": "x"}]
        result = elemzoom.elemzoom_check(
            elemzoom.elemzoom_plan(data))
        self.assertEqual(
            codes(result),
            ["elemzoom-accept-unknown-code",
             "elemzoom-unlabelled"])

    def test_check_rederives_and_rejects_foreign(self):
        plan = elemzoom.elemzoom_plan(bundle())
        plan["findings"] = [{"code": "fake"}]
        result = elemzoom.elemzoom_check(plan)
        self.assertEqual(result["findings"], [])
        with self.assertRaises(ValueError):
            elemzoom.elemzoom_check({"kind": "caretzoom"})

    def test_report_text_coverage(self):
        report = elemzoom.elemzoom_report(
            elemzoom.elemzoom_plan(bundle()))
        self.assertEqual(report["by_code"], {})
        self.assertIn("elemzoom_ready=True — SHIPS",
                      report["text"])
        coverage = elemzoom.elemzoom_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"][1],
                         "resolved")
        self.assertEqual(coverage["guarantees"][2],
                         "fitted")


class ElemzoomRegistrationTests(unittest.TestCase):
    def test_registered(self):
        # Parent registers film.elemzoom in core;
        # 224 total after integration.
        self.assertIn("film.elemzoom", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 418)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = elemzoom.HANDLERS["film.elemzoom"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["elemzoom_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = elemzoom.HANDLERS["film.elemzoom"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.elemzoom")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            elemzoom.HANDLERS["film.elemzoom"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/elemzoom_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 224)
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
            report_sha(demo["elemzoom_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["elemzoom_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["elemzoom_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(demo["elemzoom_failure"]["errors"],
                         2)
        self.assertEqual(
            demo["elemzoom_failure"]["warnings"], 0)


if __name__ == "__main__":
    unittest.main()
