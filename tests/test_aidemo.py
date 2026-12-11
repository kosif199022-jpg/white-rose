"""اختبارات بوابة film.aidemo (إعادة تشغيل الستوري
بورد).

عناصر إثبات القلم الحي نفسها (ديمو فجر: فتح/بحث/
كتابة/نتائج/نشر)؛ قاموس التقرير وهاشاته وSVG وSRT
وبيان إعادة التشغيل معاد إنتاجها حرفيًا: الجيدة
08a714e0… والسيئة ec23fff6… (خطآن) والتحذيرية
f570c710… (خطوة صامتة). PNG الخام 6bcf4e9c…
وورقة القلم المنشورة مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import aidemo, core

PEN_GOOD_SHA = ("08a714e003abcdcf7feba2f88b58e704408e01"
                "a8dfeab3e714bdd6a8939d8d14")
PEN_BAD_SHA = ("ec23fff61f1e67f0f80336dd576ca63fe5d478"
               "d4f96e4b613bd20e89adda84c0")
PEN_WARN_SHA = ("f570c710c05894e99688dd7a6b46ea8eb2ef3"
                "ed97495494d8702803de95cc24d")
PEN_COMPILE_SHA = ("ab1d2f9d286041b7d84cceafcda14156561"
                   "7fc23788260f4f25e6ad5fee5e289")
PEN_SVG_SHA = ("dd7ed730138e94afdb47dfb9359d1cedaa02d0"
               "d3db540768834cf08cc92b923d")
PEN_SRT_SHA = ("28a0ea6387f14d2577762a2a10e6a98068ea48"
               "062d92da7d36b870e0d6b5e352")
PEN_MANIFEST_SHA = ("e437af48e16ffb066ae9f62bf02db546e7"
                    "e58fe7716b7745a47c7cf78497a014")
PNG_SHA = ("6bcf4e9c05b4d9b589526d24bff4d7fd097e3f77ae"
           "949d8758195552dbe5efe1")


def steps():
    return [
        {"id": "open", "action": "goto",
         "url": "https://example.com/app",
         "duration_s": 3.0,
         "narration": "we open the dawn board",
         "caption": "we open the dawn board"},
        {"id": "search", "action": "click",
         "target": {"selector": "#search", "x": 0.65,
                    "y": 0.08, "w": 0.2, "h": 0.06},
         "zoom": 1.6, "duration_s": 3.0,
         "narration": "click the search box",
         "caption": "click the search box"},
        {"id": "type", "action": "type",
         "target": {"selector": "#search", "x": 0.65,
                    "y": 0.08, "w": 0.2, "h": 0.06},
         "text": "dawn reel", "zoom": 1.6,
         "duration_s": 3.0,
         "narration": "type the dawn reel query",
         "caption": "type the dawn reel query"},
        {"id": "results", "action": "assert",
         "target": {"selector": "#results", "x": 0.1,
                    "y": 0.3, "w": 0.5, "h": 0.3},
         "text": "dawn reel", "duration_s": 3.0,
         "narration": "the results show the reel",
         "caption": "the results show the reel"},
        {"id": "publish", "action": "click",
         "target": {"selector": "#publish", "x": 0.8,
                    "y": 0.85, "w": 0.14, "h": 0.07},
         "zoom": 1.8,
         "narration": "and publish the finished demo",
         "caption": "and publish the finished demo"}]


def bundle(**over):
    data = {"board": {"name": "dawn-demo"},
            "licence": "MIT", "title": "dawn-demo",
            "steps": steps(),
            "width": 1280, "height": 720, "fps": 30,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = aidemo.aidemo_compile(
            data["title"], data["steps"], data["width"],
            data["height"], data["fps"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_bundle():
    bad = steps()
    bad[3]["action"] = "wait"
    return bundle(licence="GPL-3.0", steps=bad)


def warn_bundle():
    quiet = steps()
    quiet[4] = dict(quiet[4], narration="",
                    duration_s=2.5)
    return bundle(steps=quiet)


def codes(result, severity=None):
    return [f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity]


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class AidemoCompileTests(unittest.TestCase):
    def test_pen_proof_good_exact(self):
        report = aidemo.aidemo_report(
            aidemo.aidemo_plan(bundle()))
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertTrue(report["aidemo_ready"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_COMPILE_SHA)
        self.assertEqual(report["facts"]["steps"], 5)
        self.assertEqual(report["facts"]["frames"], 435)

    def test_pen_proof_bad_exact(self):
        report = aidemo.aidemo_report(
            aidemo.aidemo_plan(bad_bundle()))
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            aidemo.aidemo_text(
                aidemo.aidemo_plan(bad_bundle())),
            "aidemo: 2 error(s), 0 warning(s), "
            "aidemo_ready=False — BLOCKED\n"
            "[aidemo-licence] licence 'GPL-3.0' "
            "is not MIT\n"
            "[aidemo-no-assertions] replay has no "
            "assert steps")

    def test_pen_proof_warn_exact(self):
        report = aidemo.aidemo_report(
            aidemo.aidemo_plan(warn_bundle()))
        self.assertEqual(report_sha(report), PEN_WARN_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(codes(report, "warning"),
                         ["aidemo-silent-step"])

    def test_compile_tiles_and_derives(self):
        req = aidemo.aidemo_compile(
            "dawn-demo", steps(), 1280, 720, 30)
        self.assertEqual(
            [s["start_s"] for s in req["steps"]],
            [0.0, 3.0, 6.0, 9.0, 12.0])
        self.assertEqual(req["steps"][4]["duration_s"],
                         2.5)
        self.assertTrue(req["steps"][4]["duration_derived"])
        self.assertEqual(req["stats"]["frames"], 435)
        self.assertEqual(req["stats"]["duration_s"], 14.5)
        self.assertEqual(req["stats"]["words"], 24)
        self.assertEqual(req["assertions"], ["results"])
        self.assertEqual(req["sha256"], PEN_COMPILE_SHA)

    def test_cursor_and_crop_measured(self):
        req = aidemo.aidemo_compile(
            "dawn-demo", steps(), 1280, 720, 30)
        search = req["steps"][1]
        self.assertTrue(search["crop"]["contains_target"])
        self.assertEqual(search["crop"]["w"], 0.625)
        self.assertGreater(
            req["stats"]["cursor_travel_px"], 0)

    def test_cursor_at_smoothstep(self):
        hit = aidemo.aidemo_cursor_at(
            "dawn-demo", steps(), 4.5, 1280, 720, 30)
        self.assertEqual(hit["step"], "search")
        self.assertEqual(hit["frame"], 135)
        self.assertEqual(hit["cursor"],
                         {"x": 0.625, "y": 0.305})
        for t in (-1.0, 14.5, 99.0):
            with self.assertRaises(ValueError):
                aidemo.aidemo_cursor_at(
                    "dawn-demo", steps(), t, 1280, 720, 30)

    def test_artifacts_hashes(self):
        for fn, want in (
                (aidemo.aidemo_svg_text, PEN_SVG_SHA),
                (aidemo.aidemo_srt_text, PEN_SRT_SHA),
                (aidemo.aidemo_manifest_text,
                 PEN_MANIFEST_SHA)):
            text = fn("dawn-demo", steps(), 1280, 720, 30)
            self.assertEqual(
                hashlib.sha256(text.encode()).hexdigest(),
                want)
        png = aidemo.aidemo_png_bytes(
            "dawn-demo", steps(), 1280, 720, 30)
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))

    def test_structural_refusals(self):
        good = steps()
        for args in (
                ("", good, 1280, 720, 30),
                ("t", [], 1280, 720, 30),
                ("t", good + good[:1], 1280, 720, 30),
                ("t", [dict(good[0], action="teleport")],
                 1280, 720, 30),
                ("t", [dict(good[1], zoom=0.5)],
                 1280, 720, 30),
                ("t", [dict(good[0], duration_s=0)],
                 1280, 720, 30),
                ("t", good, 1280, 720, 0)):
            with self.assertRaises(ValueError):
                aidemo.aidemo_compile(*args)


class AidemoGateTests(unittest.TestCase):
    def test_missing_target_payload_outside_block(self):
        messy = steps()
        messy[1] = dict(messy[1], target=None)
        messy[0] = dict(messy[0], url="")
        messy[2] = dict(messy[2], target={
            "selector": "#x", "x": 0.95, "y": 0.08,
            "w": 0.2, "h": 0.06})
        result = aidemo.aidemo_check(
            aidemo.aidemo_plan(bundle(steps=messy)))
        for code in ("aidemo-missing-target",
                     "aidemo-missing-payload",
                     "aidemo-target-outside"):
            self.assertIn(code, codes(result, "error"))

    def test_overflow_and_coverage_block(self):
        messy = steps()
        messy[0] = dict(messy[0], duration_s=1.0)
        for i in (1, 2, 3, 4):
            messy[i] = dict(messy[i], caption="",
                            narration="",
                            duration_s=5.0)
        result = aidemo.aidemo_check(
            aidemo.aidemo_plan(bundle(steps=messy)))
        self.assertIn("aidemo-narration-overflow",
                      codes(result, "error"))
        self.assertIn("aidemo-caption-coverage",
                      codes(result, "error"))

    def test_long_tiny_unzoomed_fast_warn(self):
        messy = steps()
        messy[1] = dict(messy[1], zoom=1.0, target={
            "selector": "#tiny", "x": 0.65, "y": 0.08,
            "w": 0.01, "h": 0.06})
        messy[4] = dict(messy[4], duration_s=9.0,
                        caption="x" * 400)
        result = aidemo.aidemo_check(
            aidemo.aidemo_plan(bundle(steps=messy)))
        for code in ("aidemo-long-step",
                     "aidemo-tiny-target",
                     "aidemo-unzoomed-click",
                     "aidemo-fast-caption"):
            self.assertIn(code, codes(result, "warning"))

    def test_licence_and_board(self):
        result = aidemo.aidemo_check(
            aidemo.aidemo_plan(bundle(
                board={}, licence="GPL-3.0")))
        self.assertIn("aidemo-board-undeclared",
                      codes(result, "error"))
        self.assertIn("aidemo-licence",
                      codes(result, "error"))

    def test_status(self):
        for status, code in (
                ("failed", "aidemo-output-failed"),
                ("weird", "aidemo-status-unknown")):
            result = aidemo.aidemo_check(
                aidemo.aidemo_plan(bundle(status=status)))
            self.assertIn(code, codes(result, "error"))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(data["rendered"])
        data["rendered"]["sha256"] = "0" * 64
        result = aidemo.aidemo_check(
            aidemo.aidemo_plan(data))
        self.assertIn("aidemo-rendered-mismatch",
                      codes(result, "error"))
        data = bundle()
        del data["rendered"]
        result = aidemo.aidemo_check(
            aidemo.aidemo_plan(data))
        self.assertFalse(result["complete"])
        self.assertFalse(result["aidemo_ready"])

    def test_invalid_input_finding(self):
        result = aidemo.aidemo_check(
            aidemo.aidemo_plan(bundle(
                steps=[dict(steps()[0], duration_s=0)])))
        self.assertIn("aidemo-invalid-input",
                      codes(result, "error"))

    def test_accepted_waiver(self):
        waived = aidemo.aidemo_check(
            aidemo.aidemo_plan(bundle(
                steps=warn_bundle()["steps"],
                accepted=[{
                    "code": "aidemo-silent-step",
                    "reason": "publish speaks itself"}])))
        self.assertEqual(waived["warnings"], 0)
        self.assertEqual(waived["waived"],
                         ["aidemo-silent-step"])
        bad = aidemo.aidemo_check(
            aidemo.aidemo_plan(bundle(
                steps=warn_bundle()["steps"],
                accepted=[
                    {"code": "aidemo-silent-step"},
                    {"code": "aidemo-nope",
                     "reason": "x"}])))
        self.assertIn("aidemo-accept-no-reason",
                      codes(bad, "error"))
        self.assertIn("aidemo-accept-unknown-code",
                      codes(bad, "error"))

    def test_check_rederives_and_rejects_foreign(self):
        plan = aidemo.aidemo_plan(
            bundle(licence="GPL-3.0"))
        plan["findings"] = []
        self.assertEqual(
            aidemo.aidemo_check(plan)["errors"], 1)
        with self.assertRaises(ValueError):
            aidemo.aidemo_check({"kind": "animatic"})
        with self.assertRaises(ValueError):
            aidemo.aidemo_plan("nope")

    def test_report_text_coverage(self):
        plan = aidemo.aidemo_plan(bundle())
        self.assertEqual(
            aidemo.aidemo_report(plan)["by_code"], {})
        self.assertEqual(
            aidemo.aidemo_text(plan),
            "aidemo: 0 error(s), 0 warning(s), "
            "aidemo_ready=True — SHIPS")
        coverage = aidemo.aidemo_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"][3],
                         "asserted")


class AidemoRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.aidemo", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 268)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = core.HANDLERS["film.aidemo"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["aidemo_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = core.HANDLERS["film.aidemo"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"], "film.aidemo")

    def test_plan_trigger(self):
        plan = core.plan("aidemo replay cursor")
        self.assertIn("film.aidemo",
                      [s["id"] for s in plan["steps"]])

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.aidemo"]({"board": {}})

    def test_demo_file_hash(self):
        with open("examples/aidemo_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 215)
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
            report_sha(demo["aidemo_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["aidemo_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(demo["aidemo_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
