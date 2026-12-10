"""اختبارات بوابة film.autokast (كاميرا وبقعة ضوء
التسجيل الشاشي).

عناصر إثبات القلم الحي نفسها (تسجيل فجر: فتح/بحث/
كتابة/تمرير/نشر)؛ قاموس التقرير وهاشاته وSVG
والفصول وبيان القصّ معاد إنتاجها حرفيًا: الجيدة
3a9ad6c7… والسيئة afb78019… (خطآن وتحذير)
والتحذيرية 81c4667b… (نقر بلا عنوان). PNG الخام
58203132… وورقة القلم المنشورة مركّبة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import autokast, core

PEN_GOOD_SHA = ("3a9ad6c78936146e13eaab69637b78bfb147"
                "3d2caf6bafe0dd47284d92240e00")
PEN_BAD_SHA = ("afb7801995adbbb4fbf256ce31b7e3eff067"
               "f7e2d5fbc4dbcdc4440ab0af37f3")
PEN_WARN_SHA = ("81c4667be21cebe897d0532d9223b0c0e914"
                "9019e5d6427a16dd56eabca3568b")
PEN_COMPILE_SHA = ("cdc8a7cbc500c8d3c501ad4004d37a35dd"
                   "442414a927861a123ce1906d2ed607")
PEN_SVG_SHA = ("a15ec0f7356b4e40581c8061537a57fb7e595"
               "d001ecdc560f71d1c02777c72e0")
PEN_CHAPTERS_SHA = ("05b03a17c5e416f47a559837d5d819cc9"
                    "2b290c9820bc16c1c6c6d7e8e739de3")
PEN_MANIFEST_SHA = ("48aeb024868559992d154b06bbfb78d20"
                    "6e910adea3c511fa3d55bbec4808151")
PNG_SHA = ("582031321147028232f1cfc148fd8274c5294d7"
           "dfa6ad98df96e9926e2450aca")


def events():
    return [
        {"t": 0.0, "kind": "move", "x": 0.5, "y": 0.5,
         "caption": "we open the dawn board"},
        {"t": 1.0, "kind": "click", "x": 0.75, "y": 0.11,
         "label": "Search",
         "caption": "click the search box"},
        {"t": 2.0, "kind": "key", "x": 0.75, "y": 0.11,
         "key": "dawn",
         "caption": "type the word dawn"},
        {"t": 3.0, "kind": "scroll", "x": 0.5, "y": 0.6,
         "caption": "scroll through the results"},
        {"t": 4.0, "kind": "click", "x": 0.87, "y": 0.88,
         "label": "Publish",
         "caption": "and publish the finished cast"}]


def bundle(**over):
    data = {"board": {"name": "dawn-cast"},
            "licence": "BSD-3-Clause",
            "title": "dawn-cast", "events": events(),
            "width": 1280, "height": 720, "fps": 30,
            "duration_s": 6.0,
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = autokast.autokast_compile(
            data["title"], data["events"], data["width"],
            data["height"], data["fps"],
            data["duration_s"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def bad_bundle():
    bad = [dict(e, kind="move") for e in events()]
    return bundle(licence="GPL-3.0", events=bad)


def warn_bundle():
    quiet = events()
    quiet[1]["label"] = ""
    return bundle(events=quiet)


def codes(result, severity=None):
    return [f["code"] for f in result["findings"]
            if severity is None
            or f["severity"] == severity]


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class AutokastCompileTests(unittest.TestCase):
    def test_pen_proof_good_exact(self):
        report = autokast.autokast_report(
            autokast.autokast_plan(bundle()))
        self.assertEqual(report_sha(report), PEN_GOOD_SHA)
        self.assertEqual(report["errors"], 0)
        self.assertEqual(report["warnings"], 0)
        self.assertTrue(report["autokast_ready"])
        self.assertEqual(report["facts"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_pen_proof_bad_exact(self):
        report = autokast.autokast_report(
            autokast.autokast_plan(bad_bundle()))
        self.assertEqual(report_sha(report), PEN_BAD_SHA)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["warnings"], 1)
        self.assertIn("autokast-no-clicks", codes(report))
        self.assertFalse(report["autokast_ready"])

    def test_pen_proof_warn_exact(self):
        report = autokast.autokast_report(
            autokast.autokast_plan(warn_bundle()))
        self.assertEqual(report_sha(report), PEN_WARN_SHA)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(codes(report),
                         ["autokast-unlabelled-click"])
        self.assertTrue(report["autokast_ready"])

    def test_compile_track_measured(self):
        req = autokast.autokast_compile(
            "dawn-cast", events(), 1280, 720, 30, 6.0)
        self.assertEqual(req["sha256"], PEN_COMPILE_SHA)
        self.assertEqual(req["stats"]["events"], 5)
        self.assertEqual(req["stats"]["clicks"], 2)
        self.assertEqual(req["stats"]["frames"], 180)
        self.assertGreater(req["stats"]["max_scale"], 1.5)
        again = autokast.autokast_compile(
            "dawn-cast", events(), 1280, 720, 30, 6.0)
        self.assertEqual(req, again)

    def test_at_camera_and_ripple(self):
        hit = autokast.autokast_at(
            "dawn-cast", events(), 1.2, 1280, 720, 30, 6.0)
        self.assertEqual(hit["frame"], 36)
        self.assertEqual(hit["ripple"]["label"], "Search")
        self.assertEqual(hit["spotlight"]["radius"], 0.18)
        key_hit = autokast.autokast_at(
            "dawn-cast", events(), 2.5, 1280, 720, 30, 6.0)
        self.assertEqual(
            key_hit["key_overlay"]["key"], "dawn")
        for bad_t in (-1.0, 6.0, "x"):
            with self.assertRaises(ValueError):
                autokast.autokast_at(
                    "dawn-cast", events(), bad_t,
                    1280, 720, 30, 6.0)

    def test_ripples_overlays_chapters(self):
        req = autokast.autokast_compile(
            "dawn-cast", events(), 1280, 720, 30, 6.0)
        self.assertEqual(
            [(r["label"], r["frame"])
             for r in req["ripples"]],
            [("Search", 30), ("Publish", 120)])
        self.assertEqual(req["key_overlays"][0]["key"],
                         "dawn")
        chapters = autokast.autokast_chapters_text(
            "dawn-cast", events(), 1280, 720, 30, 6.0)
        self.assertIn("START=1000", chapters)
        self.assertIn("title=Publish", chapters)

    def test_crop_clamped_every_frame(self):
        req = autokast.autokast_compile(
            "dawn-cast", events(), 1280, 720, 30, 6.0)
        for point in req["camera_path"]:
            crop = point["crop"]
            self.assertGreaterEqual(crop["x"], 0.0)
            self.assertGreaterEqual(crop["y"], 0.0)
            self.assertLessEqual(
                crop["x"] + crop["w"], 1.000001)
            self.assertLessEqual(
                crop["y"] + crop["h"], 1.000001)

    def test_artifacts_hashes(self):
        png = autokast.autokast_png_bytes(
            "dawn-cast", events(), 1280, 720, 30, 6.0)
        self.assertEqual(
            hashlib.sha256(png).hexdigest(), PNG_SHA)
        for fn, want in (
                (autokast.autokast_svg_text, PEN_SVG_SHA),
                (autokast.autokast_chapters_text,
                 PEN_CHAPTERS_SHA),
                (autokast.autokast_manifest_text,
                 PEN_MANIFEST_SHA)):
            out = fn("dawn-cast", events(),
                     1280, 720, 30, 6.0)
            self.assertEqual(
                hashlib.sha256(out.encode()).hexdigest(),
                want)

    def test_structural_refusals(self):
        bad_kind = events()
        bad_kind[0]["kind"] = "hover"
        for bad in (("", events()), ("t", []),
                    ("t", bad_kind),
                    ("t", events(), 0),
                    ("t", events(), 1280, 720, 30, 4.0)):
            with self.assertRaises(ValueError):
                autokast.autokast_compile(*bad)

    def test_outside_and_coverage_block(self):
        outside = events()
        outside[0]["x"] = 1.5
        result = autokast.autokast_check(
            autokast.autokast_plan(
                bundle(events=outside)))
        self.assertIn("autokast-cursor-outside",
                      codes(result, "error"))
        quiet = events()
        for ev in quiet:
            ev["caption"] = ""
        result = autokast.autokast_check(
            autokast.autokast_plan(
                bundle(events=quiet)))
        self.assertIn("autokast-caption-coverage",
                      codes(result, "error"))

    def test_order_idle_fast_keyless_warn(self):
        ev = events()
        ev[1], ev[2] = ev[2], ev[1]
        ev[2]["key"] = ""
        result = autokast.autokast_check(
            autokast.autokast_plan(bundle(events=ev)))
        self.assertIn("autokast-out-of-order",
                      codes(result, "warning"))
        idle = events()
        idle[-1]["t"] = 9.0
        data = bundle(events=idle, duration_s=11.0)
        result = autokast.autokast_check(
            autokast.autokast_plan(data))
        self.assertIn("autokast-idle",
                      codes(result, "warning"))

    def test_licence_and_board(self):
        result = autokast.autokast_check(
            autokast.autokast_plan(
                bundle(board={}, licence="MIT")))
        self.assertEqual(codes(result, "error")[:2],
                         ["autokast-board-undeclared",
                          "autokast-licence"])

    def test_status(self):
        for status, code in (
                ("failed", "autokast-output-failed"),
                ("running", "autokast-status-unknown")):
            result = autokast.autokast_check(
                autokast.autokast_plan(
                    bundle(status=status)))
            self.assertIn(code, codes(result, "error"))

    def test_rendered_mismatch_and_missing(self):
        data = bundle()
        data["rendered"] = copy.deepcopy(data["rendered"])
        data["rendered"]["title"] = "tampered"
        result = autokast.autokast_check(
            autokast.autokast_plan(data))
        self.assertIn("autokast-rendered-mismatch",
                      codes(result, "error"))
        data = bundle()
        del data["rendered"]
        result = autokast.autokast_check(
            autokast.autokast_plan(data))
        self.assertFalse(result["complete"])
        self.assertFalse(result["autokast_ready"])

    def test_invalid_input_finding(self):
        result = autokast.autokast_check(
            autokast.autokast_plan(bundle(events=[])))
        self.assertIn("autokast-invalid-input",
                      codes(result, "error"))

    def test_accepted_waiver(self):
        data = warn_bundle()
        data["accepted"] = [{
            "code": "autokast-unlabelled-click",
            "reason": "chapter added in voiceover"}]
        result = autokast.autokast_check(
            autokast.autokast_plan(data))
        self.assertEqual(result["warnings"], 0)
        self.assertEqual(result["waived"],
                         ["autokast-unlabelled-click"])
        data["accepted"] = [{
            "code": "autokast-unlabelled-click"}]
        result = autokast.autokast_check(
            autokast.autokast_plan(data))
        self.assertIn("autokast-accept-no-reason",
                      codes(result, "error"))
        data["accepted"] = [{
            "code": "autokast-nope", "reason": "x"}]
        result = autokast.autokast_check(
            autokast.autokast_plan(data))
        self.assertIn("autokast-accept-unknown-code",
                      codes(result, "error"))

    def test_check_rederives_and_rejects_foreign(self):
        plan = autokast.autokast_plan(bundle())
        plan["findings"] = [{"code": "fake"}]
        result = autokast.autokast_check(plan)
        self.assertEqual(result["findings"], [])
        with self.assertRaises(ValueError):
            autokast.autokast_check({"kind": "demoreel"})

    def test_report_text_coverage(self):
        report = autokast.autokast_report(
            autokast.autokast_plan(bundle()))
        self.assertEqual(report["by_code"], {})
        self.assertIn(
            "autokast_ready=True — SHIPS", report["text"])
        coverage = autokast.autokast_coverage()
        self.assertEqual(coverage["enforced"], 6)
        self.assertEqual(coverage["guarantees"][3],
                         "spotlight")


class AutokastRegistrationTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.autokast", core.HANDLERS)
        self.assertEqual(len(core.HANDLERS), 220)

    def test_measure_mode(self):
        payload = bundle()
        del payload["rendered"]
        out = core.HANDLERS["film.autokast"](payload)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["autokast_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = core.HANDLERS["film.autokast"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.autokast")

    def test_plan_trigger(self):
        plan = core.plan("autokast screencast camera")
        self.assertIn("film.autokast",
                      [s["id"] for s in plan["steps"]])

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            core.HANDLERS["film.autokast"]({"board": {}})

    def test_demo_file_hash(self):
        with open("examples/autokast_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 217)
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
            report_sha(demo["autokast_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["autokast_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["autokast_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
