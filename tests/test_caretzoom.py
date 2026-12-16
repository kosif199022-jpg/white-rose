"""اختبارات بوابة film.caretzoom (تكبير مؤشر النص).

عناصر إثبات القلم الحي نفسها (عرض فجر: نقرة بحث
وكتابة استعلام ثم محرر وكتابة تعليق)؛ قاموس
التقرير وهاشاته وSVG والفصول وبيان المناطق معاد
إنتاجها حرفيًا: الجيدة 96594137… والسيئة
c2e2d509… (خطآن) والتحذيرية f15c96e9… (منطقتان
بلا عنوان). PNG الخام 9026531e… وورقة القلم
المنشورة مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import caretzoom, core

PEN_GOOD_SHA = ("9659413774ff3cd06098e359d376b0aa0df3"
                "bccc6eac65f3e626ca60c5f8dbaf")
PEN_BAD_SHA = ("c2e2d5091faa14839e934101a8955fe4968f0"
               "bd4937f4ab936d0cb14b9a7b8bd")
PEN_WARN_SHA = ("f15c96e9f694f7ceadbff4269790d7ae12848"
                "a3558abb64b504bea97decab19d")
PEN_COMPILE_SHA = ("3ab2cd476f9cea2ffc0a3affde2911725d06"
                   "80921ab844fbdcefc70092993b3c")
PEN_BAD_FACTS_SHA = ("af36da618ca2ff7e547362c671231cc0f4"
                     "9c6284667acf411b594c7e31e3c8bf")
PEN_WARN_FACTS_SHA = ("978a174fa746eb48a5b48f4a5a72eeab0c"
                      "b4a88be16f8ba92a3eb8900e2c65a2")
PEN_SVG_SHA = ("9b9c49d8c7673c71131abd3d567ad589c4e8c7"
               "c144ed1132a598767db3e64b3c")
PEN_CHAPTERS_SHA = ("632cd743c17ccaaa2e02140995a930806d5"
                    "8880bc500558c49ef3cb6ae3ce563")
PEN_MANIFEST_SHA = ("1c8661b752375650608549310380da14e62"
                    "4b805f639405fd7a34605bd31e7c5")
PNG_SHA = ("9026531e13cfd9fb2689d5c77d514ac12808728b"
           "345a0c80eacae40c73efbc51")


def events():
    ev = [{"t": 1.0, "kind": "click", "x": 700,
           "y": 300, "label": "search box"}]
    for i in range(7):
        ev.append({"t": 2.0 + i * 0.5, "kind": "type",
                   "x": 720 + i * 43, "y": 300,
                   "label": "type query" if i == 0
                   else ""})
    ev.append({"t": 7.0, "kind": "click", "x": 500,
               "y": 600, "label": "editor"})
    for i in range(7):
        ev.append({"t": 8.0 + i * 0.5, "kind": "type",
                   "x": 520 + i * 57, "y": 620,
                   "label": "type caption" if i == 0
                   else ""})
    return ev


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
            "licence": "MIT", "title": "dawn-demo",
            "events": events(), "duration_s": 14.0,
            "fps": 30, "width": 1920, "height": 1080,
            "zoom": 1.8, "hold_s": 1.2, "ease_s": 0.6,
            "captions": captions(),
            "hide_cursor_typing": True,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = caretzoom.caretzoom_compile(
            data["title"], data["events"],
            data["duration_s"], fps=data["fps"],
            width=data["width"], height=data["height"],
            zoom=data["zoom"], hold_s=data["hold_s"],
            ease_s=data["ease_s"],
            captions=data["captions"],
            hide_cursor_typing=data[
                "hide_cursor_typing"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_bundle():
    ev = events()
    ev[1]["x"] = 2400
    return bundle(licence="GPL-3.0", events=ev)


def warn_bundle():
    ev = events()
    for event in ev:
        event["label"] = ""
    return bundle(events=ev)


def codes(result, severity=None):
    return [f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity]


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class CaretzoomCompileTests(unittest.TestCase):
    def test_pen_proof_good_exact(self):
        report = caretzoom.caretzoom_report(
            caretzoom.caretzoom_plan(bundle()))
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertTrue(report["caretzoom_ready"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_pen_proof_bad_exact(self):
        report = caretzoom.caretzoom_report(
            caretzoom.caretzoom_plan(bad_bundle()))
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(
            codes(report),
            ["caretzoom-licence",
             "caretzoom-event-outside"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertFalse(report["caretzoom_ready"])

    def test_pen_proof_warn_exact(self):
        report = caretzoom.caretzoom_report(
            caretzoom.caretzoom_plan(warn_bundle()))
        self.assertEqual(report_sha(report), PEN_WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(
            codes(report),
            ["caretzoom-unlabelled-region"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)

    def test_compile_regions_and_containment(self):
        req = caretzoom.caretzoom_compile(
            "dawn-demo", events(), 14.0,
            captions=captions())
        self.assertEqual(req["sha256"], PEN_COMPILE_SHA)
        st = req["stats"]
        self.assertEqual(st["regions"], 2)
        self.assertEqual(st["bursts"], 2)
        self.assertEqual(st["frames"], 420)
        self.assertEqual(st["caret_containment"], 1.0)
        self.assertEqual(st["caption_coverage"], 1.0)
        self.assertEqual(st["max_scale"], 1.8)
        self.assertEqual(req["regions"][0]["start_s"],
                         0.4)
        self.assertEqual(req["regions"][0]["end_s"], 6.2)
        self.assertEqual(req["regions"][1]["start_s"],
                         6.4)
        self.assertEqual(req["regions"][1]["end_s"],
                         12.2)
        again = caretzoom.caretzoom_compile(
            "dawn-demo", events(), 14.0,
            captions=captions())
        self.assertEqual(req, again)

    def test_at_typing_exact(self):
        hit = caretzoom.caretzoom_at(
            "dawn-demo", events(), 14.0, 3.5,
            captions=captions())
        self.assertEqual(hit, {
            "time_s": 3.5, "frame": 105, "scale": 1.8,
            "centre": [822.0, 300.02],
            "crop": [288.667, 0.02, 1066.667, 600.0],
            "region": "zoom-1", "typing": True,
            "cursor_visible": False})

    def test_at_refuses_outside(self):
        for bad_t in (-1.0, 14.0, 99.0, "x", True):
            with self.assertRaises(ValueError):
                caretzoom.caretzoom_at(
                    "dawn-demo", events(), 14.0, bad_t,
                    captions=captions())

    def test_camera_measured_and_crop_clamped(self):
        req = caretzoom.caretzoom_compile(
            "dawn-demo", events(), 14.0,
            captions=captions())
        st = req["stats"]
        self.assertEqual(st["zoom_time_s"], 11.6)
        self.assertEqual(st["zoom_coverage"], 0.828571)
        self.assertEqual(st["camera_travel_px"],
                         1795.509)
        self.assertEqual(st["peak_speed_px_s"],
                         1581.076)
        self.assertEqual(st["caret_frames"], 270)
        self.assertEqual(st["typing_frames"], 182)
        self.assertEqual(len(req["samples"]), 421)
        for sample in req["samples"]:
            left, top, w, h = sample["crop"]
            self.assertGreaterEqual(left, 0)
            self.assertGreaterEqual(top, 0)
            self.assertLessEqual(left + w, 1920 + 1e-6)
            self.assertLessEqual(top + h, 1080 + 1e-6)
            if sample["typing"]:
                self.assertFalse(sample["cursor_visible"])

    def test_chapters_from_regions(self):
        chapters = caretzoom.caretzoom_chapters_text(
            "dawn-demo", events(), 14.0,
            captions=captions())
        self.assertIn("zoom-1 0.400..6.200", chapters)
        self.assertIn("zoom-2 6.400..12.200", chapters)

    def test_artifacts_hashes(self):
        png = caretzoom.caretzoom_png_bytes(
            "dawn-demo", events(), 14.0,
            captions=captions())
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)
        for fn, want in (
                (caretzoom.caretzoom_svg_text,
                 PEN_SVG_SHA),
                (caretzoom.caretzoom_chapters_text,
                 PEN_CHAPTERS_SHA),
                (caretzoom.caretzoom_manifest_text,
                 PEN_MANIFEST_SHA)):
            out = fn("dawn-demo", events(), 14.0,
                     captions=captions())
            self.assertEqual(
                hashlib.sha256(out.encode()).hexdigest(),
                want)

    def test_structural_refusals(self):
        bad_kind = events()
        bad_kind[0]["kind"] = "hover"
        for bad in (("", events(), 14.0),
                    ("t", [], 14.0),
                    ("t", events(), 0),
                    ("t", bad_kind, 14.0),
                    ("t", [dict(events()[0], t=99.0)],
                     14.0),
                    ("t", events(), "14")):
            with self.assertRaises(ValueError):
                caretzoom.caretzoom_compile(*bad)
        for kwargs in ({"zoom": 0.5},
                       {"hold_s": -1.0},
                       {"ease_s": 0},
                       {"fps": 0},
                       {"captions": [
                           {"start_s": 5, "end_s": 4,
                            "text": "x"}]}):
            with self.assertRaises(ValueError):
                caretzoom.caretzoom_compile(
                    "t", events(), 14.0, **kwargs)

    def test_caret_lost_and_outside_block(self):
        jump = [{"t": 1.0, "kind": "click", "x": 100,
                 "y": 100, "label": "a"}]
        for i in range(7):
            jump.append({
                "t": 2.0 + i * 0.5, "kind": "type",
                "x": 100 if i % 2 == 0 else 1800,
                "y": 100 if i % 2 == 0 else 950,
                "label": "t" if i == 0 else ""})
        result = caretzoom.caretzoom_check(
            caretzoom.caretzoom_plan(bundle(events=jump)))
        self.assertIn("caretzoom-caret-lost",
                      codes(result, "error"))
        self.assertIn("caretzoom-fast-camera",
                      codes(result, "warning"))
        outside = events()
        outside[1]["x"] = 2400
        result = caretzoom.caretzoom_check(
            caretzoom.caretzoom_plan(
                bundle(events=outside)))
        self.assertIn("caretzoom-event-outside",
                      codes(result, "error"))

    def test_no_typing_and_caption_coverage(self):
        clicks = [e for e in events()
                  if e["kind"] == "click"]
        result = caretzoom.caretzoom_check(
            caretzoom.caretzoom_plan(
                bundle(events=clicks)))
        self.assertIn("caretzoom-no-typing",
                      codes(result, "error"))
        result = caretzoom.caretzoom_check(
            caretzoom.caretzoom_plan(bundle(captions=[])))
        self.assertIn("caretzoom-caption-coverage",
                      codes(result, "error"))

    def test_zoom_and_cursor_warnings(self):
        result = caretzoom.caretzoom_check(
            caretzoom.caretzoom_plan(bundle(zoom=3.5)))
        self.assertIn("caretzoom-excessive-zoom",
                      codes(result, "warning"))
        result = caretzoom.caretzoom_check(
            caretzoom.caretzoom_plan(
                bundle(hide_cursor_typing=False)))
        self.assertIn("caretzoom-cursor-while-typing",
                      codes(result, "warning"))

    def test_no_clicks_and_fast_caption_warn(self):
        bare = [e for e in events()
                if e["kind"] != "click"]
        result = caretzoom.caretzoom_check(
            caretzoom.caretzoom_plan(bundle(events=bare)))
        self.assertIn("caretzoom-no-clicks",
                      codes(result, "warning"))
        fast = captions()
        fast[0]["text"] = " ".join(["word"] * 30)
        result = caretzoom.caretzoom_check(
            caretzoom.caretzoom_plan(
                bundle(captions=fast)))
        self.assertIn("caretzoom-fast-caption",
                      codes(result, "warning"))
        shuffled = events()
        shuffled[0], shuffled[1] = \
            shuffled[1], shuffled[0]
        result = caretzoom.caretzoom_check(
            caretzoom.caretzoom_plan(
                bundle(events=shuffled)))
        self.assertIn("caretzoom-out-of-order",
                      codes(result, "warning"))

    def test_licence_and_board(self):
        result = caretzoom.caretzoom_check(
            caretzoom.caretzoom_plan(
                bundle(board={}, licence="GPL-3.0")))
        self.assertEqual(codes(result, "error")[:2],
                         ["caretzoom-board-undeclared",
                          "caretzoom-licence"])

    def test_status(self):
        for status, code in (
                ("failed", "caretzoom-output-failed"),
                ("running", "caretzoom-status-unknown")):
            result = caretzoom.caretzoom_check(
                caretzoom.caretzoom_plan(
                    bundle(status=status)))
            self.assertIn(code, codes(result, "error"))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(data["rendered"])
        data["rendered"]["title"] = "tampered"
        result = caretzoom.caretzoom_check(
            caretzoom.caretzoom_plan(data))
        self.assertIn("caretzoom-rendered-mismatch",
                      codes(result, "error"))
        data = bundle()
        del data["rendered"]
        result = caretzoom.caretzoom_check(
            caretzoom.caretzoom_plan(data))
        self.assertFalse(result["complete"])
        self.assertFalse(result["caretzoom_ready"])

    def test_invalid_input_finding(self):
        result = caretzoom.caretzoom_check(
            caretzoom.caretzoom_plan(bundle(events=[])))
        self.assertIn("caretzoom-invalid-input",
                      codes(result, "error"))

    def test_accepted_waiver(self):
        data = warn_bundle()
        data["accepted"] = [{
            "code": "caretzoom-unlabelled-region",
            "reason": "chapter added in voiceover"}]
        result = caretzoom.caretzoom_check(
            caretzoom.caretzoom_plan(data))
        self.assertEqual(result["warnings"], 0)
        self.assertEqual(
            result["waived"],
            ["caretzoom-unlabelled-region"])
        data["accepted"] = [{
            "code": "caretzoom-unlabelled-region"}]
        result = caretzoom.caretzoom_check(
            caretzoom.caretzoom_plan(data))
        self.assertIn("caretzoom-accept-no-reason",
                      codes(result, "error"))
        data["accepted"] = [{
            "code": "caretzoom-nope", "reason": "x"}]
        result = caretzoom.caretzoom_check(
            caretzoom.caretzoom_plan(data))
        self.assertIn("caretzoom-accept-unknown-code",
                      codes(result, "error"))

    def test_check_rederives_and_rejects_foreign(self):
        plan = caretzoom.caretzoom_plan(bundle())
        plan["findings"] = [{"code": "fake"}]
        result = caretzoom.caretzoom_check(plan)
        self.assertEqual(result["findings"], [])
        with self.assertRaises(ValueError):
            caretzoom.caretzoom_check(
                {"kind": "springcam"})

    def test_report_text_coverage(self):
        report = caretzoom.caretzoom_report(
            caretzoom.caretzoom_plan(bundle()))
        self.assertEqual(report["by_code"], {})
        self.assertIn(
            "caretzoom_ready=True — SHIPS",
            report["text"])
        coverage = caretzoom.caretzoom_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"][2],
                         "tracked")


class CaretzoomRegistrationTests(unittest.TestCase):
    def test_registered(self):
        # Parent registers film.caretzoom in core;
        # 223 total after integration.
        self.assertIn("film.caretzoom", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 418)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = caretzoom.HANDLERS["film.caretzoom"](
            payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["caretzoom_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = caretzoom.HANDLERS["film.caretzoom"](
            bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.caretzoom")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            caretzoom.HANDLERS["film.caretzoom"](
                {"board": {}})

    def test_demo_file_hash(self):
        with open("examples/caretzoom_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 223)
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
            report_sha(demo["caretzoom_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["caretzoom_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["caretzoom_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["caretzoom_failure"]["errors"], 2)
        self.assertEqual(
            demo["caretzoom_failure"]["warnings"], 0)


if __name__ == "__main__":
    unittest.main()
