"""اختبارات بوابة film.demostudio (الستوري بورد
إلى ديمو).

عناصر إثبات القلم الحي نفسها (ديمو فجر: عنوان/
مخطط/لقطة شاشة/كود)؛ قاموس التقرير وهاشاته وSVG
وSRT وبيان concat معاد إنتاجها حرفيًا: الجيدة
14af380c… والسيئة a5a6a990… (خطآن) والتحذيرية
a9ed60cb… (خطوة صامتة). PNG الخام e7d60d1f…
وورقة القلم المنشورة مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, demostudio

PEN_GOOD_SHA = ("14af380c6a72a211f615e7c790819eebf0c9"
                "75538cc72ce96174069ac01bb1d7")
PEN_BAD_SHA = ("a5a6a99098d67863b9d51ae88fc93a819d9"
               "13a8ed6711723650118ee2bf99b62")
PEN_WARN_SHA = ("a9ed60cb4af4b706394aa7a28088793f499"
                "16a16ad0fb90aad258c795b6a9404")
PEN_DEMO_SHA = ("4363cec86dc23e9d4421e7d14c3a48f7f4f"
                "8c01b5a88984287d517b576da4daf")
PEN_SVG_SHA = ("ad38c782aea24a1f2b99f5caa5ffa93f37bf"
               "88f772afc2958593398386622437")
PEN_SRT_SHA = ("ee9b7c6dc3318f6bcb38a29fc4be9661f722"
               "ce0a50dbf88cadf3b6bb852d0f12")
PEN_MANIFEST_SHA = ("7505ad70c1c25faccc23bd15694ded41"
                    "61af1d2b1a4a01ef9056553eb3128cc4")
PNG_SHA = ("e7d60d1f26764e28b64397057e94a97b2a1781c"
           "2e7c7d214d8cf0c02e4c4af80")


def steps():
    return [
        {"id": "intro", "kind": "title",
         "duration_s": 3.0, "heading": "Dawn Demo",
         "narration": "welcome to the dawn demo",
         "caption": "welcome to the dawn demo"},
        {"id": "flow", "kind": "diagram",
         "duration_s": 6.0,
         "narration": "the storyboard drives timing "
                      "layout captions and the render",
         "caption": "storyboard drives the demo",
         "nodes": [{"id": "input", "label": "Input"},
                   {"id": "process",
                    "label": "Process"},
                   {"id": "output", "label": "Output"}],
         "edges": [{"from": "input", "to": "process"},
                   {"from": "process",
                    "to": "output"}],
         "highlight": "process"},
        {"id": "screen", "kind": "screenshot",
         "duration_s": 5.0,
         "narration": "the focus rectangle stays "
                      "inside the shot",
         "caption": "focus stays inside",
         "shot": {"width": 1600, "height": 900,
                  "focus": {"x": 400, "y": 200,
                            "w": 800, "h": 450}}},
        {"id": "code", "kind": "code",
         "narration": "one command renders the "
                      "whole demo",
         "caption": "one command renders it",
         "lines": ["pen demo storyboard.json",
                   "ffmpeg -f concat -i manifest.txt"]}]


def bundle(**over):
    data = {"demo": {"name": "dawn-demo"},
            "licence": "contract-only",
            "title": "dawn-demo", "steps": steps(),
            "width": 1280, "height": 720, "fps": 30,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = demostudio.demostudio_compile(
            data["title"], data["steps"], data["width"],
            data["height"], data["fps"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_bundle():
    bad = steps()
    bad[1]["edges"] = bad[1]["edges"] + [
        {"from": "output", "to": "ghost"}]
    return bundle(licence="GPL-3.0", steps=bad)


def warn_bundle():
    quiet = steps()
    quiet[3] = dict(quiet[3], narration="",
                    duration_s=2.9)
    return bundle(steps=quiet)


def codes(result, severity=None):
    return [f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity]


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class DemostudioCompileTests(unittest.TestCase):
    def test_pen_proof_good_exact(self):
        report = demostudio.demostudio_report(
            demostudio.demostudio_plan(bundle()))
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertTrue(report["demostudio_ready"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_DEMO_SHA)
        self.assertEqual(report["facts"]["steps"], 4)
        self.assertEqual(report["facts"]["frames"], 507)

    def test_pen_proof_bad_exact(self):
        report = demostudio.demostudio_report(
            demostudio.demostudio_plan(bad_bundle()))
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(
            demostudio.demostudio_text(
                demostudio.demostudio_plan(bad_bundle())),
            "demostudio: 2 error(s), 0 warning(s), "
            "demostudio_ready=False — BLOCKED\n"
            "[demostudio-licence] licence 'GPL-3.0' "
            "is not contract-only\n"
            "[demostudio-unknown-ref] diagram "
            "reference(s) unresolved: "
            "['output->ghost']")

    def test_pen_proof_warn_exact(self):
        report = demostudio.demostudio_report(
            demostudio.demostudio_plan(warn_bundle()))
        self.assertEqual(report_sha(report), PEN_WARN_SHA)
        self.assertTrue(report["ok"])
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(codes(report, "warning"),
                         ["demostudio-silent-step"])

    def test_compile_tiles_and_derives(self):
        req = demostudio.demostudio_compile(
            "dawn-demo", steps(), 1280, 720, 30)
        self.assertEqual(
            [s["start_s"] for s in req["steps"]],
            [0.0, 3.0, 9.0, 14.0])
        self.assertEqual(req["steps"][3]["duration_s"],
                         2.9)
        self.assertTrue(
            req["steps"][3]["duration_derived"])
        self.assertEqual(req["stats"]["frames"], 507)
        self.assertEqual(req["stats"]["duration_s"], 16.9)
        self.assertEqual(req["stats"]["words"], 27)
        self.assertEqual(
            req["stats"]["caption_coverage"], 1.0)
        self.assertEqual(req["sha256"], PEN_DEMO_SHA)

    def test_diagram_layout_measured(self):
        req = demostudio.demostudio_compile(
            "dawn-demo", steps(), 1280, 720, 30)
        flow = req["steps"][1]
        self.assertEqual(
            [n["id"] for n in flow["nodes"]],
            ["input", "process", "output"])
        self.assertAlmostEqual(
            flow["edges"][0]["length"], 373.334, places=3)
        self.assertEqual(flow["highlight"], "process")
        self.assertEqual(flow["unknown_refs"], [])

    def test_shot_focus_letterbox_measured(self):
        req = demostudio.demostudio_compile(
            "dawn-demo", steps(), 1280, 720, 30)
        shot = req["steps"][2]["shot"]
        self.assertTrue(shot["focus_inside"])
        self.assertEqual(shot["scale"], 0.8)
        self.assertEqual(shot["letterbox_fraction"], 0.0)

    def test_svg_srt_manifest_png_hashes(self):
        svg = demostudio.demostudio_svg_text(
            "dawn-demo", steps(), 1280, 720, 30)
        self.assertEqual(
            hashlib.sha256(svg.encode()).hexdigest(),
            PEN_SVG_SHA)
        srt = demostudio.demostudio_srt_text(
            "dawn-demo", steps(), 1280, 720, 30)
        self.assertEqual(
            hashlib.sha256(srt.encode()).hexdigest(),
            PEN_SRT_SHA)
        manifest = demostudio.demostudio_manifest_text(
            "dawn-demo", steps(), 1280, 720, 30)
        self.assertEqual(
            hashlib.sha256(
                manifest.encode()).hexdigest(),
            PEN_MANIFEST_SHA)
        png = demostudio.demostudio_png_bytes(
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
                ("t", [dict(good[0], kind="blob")],
                 1280, 720, 30),
                ("t", [dict(good[0], duration_s=0)],
                 1280, 720, 30),
                ("t", [dict(good[1], nodes=[])],
                 1280, 720, 30),
                ("t", [dict(good[2], shot=None)],
                 1280, 720, 30),
                ("t", [dict(good[3], lines=[])],
                 1280, 720, 30),
                ("t", good, 1280, 720, 0)):
            with self.assertRaises(ValueError):
                demostudio.demostudio_compile(*args)


class DemostudioGateTests(unittest.TestCase):
    def test_unknown_ref_and_focus_block(self):
        messy = steps()
        messy[1]["highlight"] = "ghost"
        messy[2]["shot"] = {
            "width": 1600, "height": 900,
            "focus": {"x": 1200, "y": 200, "w": 800,
                      "h": 450}}
        result = demostudio.demostudio_check(
            demostudio.demostudio_plan(
                bundle(steps=messy)))
        self.assertIn("demostudio-unknown-ref",
                      codes(result, "error"))
        self.assertIn("demostudio-focus-outside",
                      codes(result, "error"))

    def test_narration_overflow_and_coverage(self):
        fast = steps()
        fast[0] = dict(fast[0], duration_s=1.0)
        for i in (1, 2, 3):
            fast[i] = dict(fast[i], caption="",
                           narration="",
                           duration_s=5.0)
        result = demostudio.demostudio_check(
            demostudio.demostudio_plan(
                bundle(steps=fast)))
        self.assertIn("demostudio-narration-overflow",
                      codes(result, "error"))
        self.assertIn("demostudio-caption-coverage",
                      codes(result, "error"))

    def test_long_fast_letterbox_code_warn(self):
        messy = steps()
        messy[0] = dict(messy[0], duration_s=20.0,
                        caption="x" * 600)
        messy[2]["shot"] = {
            "width": 400, "height": 1600,
            "focus": {"x": 0, "y": 0, "w": 400,
                      "h": 1600}}
        messy[3]["lines"] = ["y" * 90]
        result = demostudio.demostudio_check(
            demostudio.demostudio_plan(
                bundle(steps=messy)))
        for code in ("demostudio-long-step",
                     "demostudio-fast-caption",
                     "demostudio-heavy-letterbox",
                     "demostudio-long-code-line"):
            self.assertIn(code, codes(result, "warning"))

    def test_licence_and_demo(self):
        result = demostudio.demostudio_check(
            demostudio.demostudio_plan(bundle(
                demo={}, licence="GPL-3.0")))
        self.assertIn("demostudio-demo-undeclared",
                      codes(result, "error"))
        self.assertIn("demostudio-licence",
                      codes(result, "error"))

    def test_status(self):
        for status, code in (
                ("failed", "demostudio-output-failed"),
                ("weird", "demostudio-status-unknown")):
            result = demostudio.demostudio_check(
                demostudio.demostudio_plan(
                    bundle(status=status)))
            self.assertIn(code, codes(result, "error"))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(data["rendered"])
        data["rendered"]["sha256"] = "0" * 64
        result = demostudio.demostudio_check(
            demostudio.demostudio_plan(data))
        self.assertIn("demostudio-rendered-mismatch",
                      codes(result, "error"))
        data = bundle()
        del data["rendered"]
        result = demostudio.demostudio_check(
            demostudio.demostudio_plan(data))
        self.assertFalse(result["complete"])
        self.assertFalse(result["demostudio_ready"])

    def test_invalid_input_finding(self):
        result = demostudio.demostudio_check(
            demostudio.demostudio_plan(bundle(
                steps=[dict(steps()[0],
                            duration_s=0)])))
        self.assertIn("demostudio-invalid-input",
                      codes(result, "error"))

    def test_accepted_waiver(self):
        waived = demostudio.demostudio_check(
            demostudio.demostudio_plan(bundle(
                steps=warn_bundle()["steps"],
                accepted=[{
                    "code": "demostudio-silent-step",
                    "reason": "code speaks for itself"}])))
        self.assertEqual(waived["warnings"], 0)
        self.assertEqual(waived["waived"],
                         ["demostudio-silent-step"])
        bad = demostudio.demostudio_check(
            demostudio.demostudio_plan(bundle(
                steps=warn_bundle()["steps"],
                accepted=[
                    {"code": "demostudio-silent-step"},
                    {"code": "demostudio-nope",
                     "reason": "x"}])))
        self.assertIn("demostudio-accept-no-reason",
                      codes(bad, "error"))
        self.assertIn("demostudio-accept-unknown-code",
                      codes(bad, "error"))

    def test_check_rederives_and_rejects_foreign(self):
        plan = demostudio.demostudio_plan(
            bundle(licence="GPL-3.0"))
        plan["findings"] = []
        self.assertEqual(
            demostudio.demostudio_check(plan)["errors"], 1)
        with self.assertRaises(ValueError):
            demostudio.demostudio_check(
                {"kind": "vertfilm"})
        with self.assertRaises(ValueError):
            demostudio.demostudio_plan("nope")

    def test_report_text_coverage(self):
        plan = demostudio.demostudio_plan(bundle())
        self.assertEqual(
            demostudio.demostudio_report(plan)["by_code"],
            {})
        self.assertEqual(
            demostudio.demostudio_text(plan),
            "demostudio: 0 error(s), 0 warning(s), "
            "demostudio_ready=True — SHIPS")
        coverage = demostudio.demostudio_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"][0],
                         "declared")


class DemostudioRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.demostudio", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 213)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = core.HANDLERS["film.demostudio"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["demostudio_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_DEMO_SHA)

    def test_declared_mode(self):
        out = core.HANDLERS["film.demostudio"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.demostudio")

    def test_plan_trigger(self):
        plan = core.plan("demostudio storyboard demo")
        self.assertIn("film.demostudio",
                      [s["id"] for s in plan["steps"]])

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.demostudio"]({"demo": {}})

    def test_demo_file_hash(self):
        with open("examples/demostudio_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 213)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["sha256"],
            PEN_DEMO_SHA)
        self.assertEqual(
            report_sha(demo["demostudio_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["demostudio_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["demostudio_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
