"""اختبارات بوابة film.activeregion (قصّ المنطقة
النشطة) + تدقيق gate-evaluate (run 102).

مستطيلات وتعليقات إثبات القلم الحي نفسها (عرض
فجر: مستطيلا بحث ومستطيل تعليق ومستطيل تصدير)؛
قاموس التقرير وهاشاته وSVG والفصول والبيان
معاد إنتاجها حرفيًا: الجيدة 68d58ce0… والسيئة
1567f1ee… (خطآن) والتحذيرية 6b496a84… (بلا
عناوين). PNG الخام c13d5607… وورقة القلم
المنشورة مركّبة. هاشات تدقيق القلم الفارغة
للمقيّمات الثلاثة معاد إنتاجها حرفيًا أيضًا.
"""
import hashlib
import json
import unittest

from white_rose import activeregion, core
from white_rose.gate_report import gate_evaluate

PEN_GOOD_SHA = ("68d58ce0c160ad7b1e0767eb5328666e"
                "68678f28bf63e87b6e12719a45a151df")
PEN_BAD_SHA = ("1567f1ee00bb543d8055c95d927401697"
               "550721981ebcfffdca341875d5f80e5")
PEN_WARN_SHA = ("6b496a841210cf22b0896ce4d034bcb51"
                "60695f806325eea884387ebec425df5")
PEN_COMPILE_SHA = ("b46dabc75da3a4f292c6a69429a3005"
                   "f4cb59ef803d6e194d2fdc3fc697f8ecf")
PEN_BAD_FACTS_SHA = ("1cb4fcc4d615e7529c754a6fbc16b"
                     "8a96f227b3fde2b8e902a6a4821689bd06c")
PEN_WARN_FACTS_SHA = ("ca7a3bc77b573d72eea99ae9f4038"
                      "4fedace982720b61edfec37a34e1669ad9a")
PEN_SVG_SHA = ("300ef33dfd9a9acd108daa9868f9dc80a"
               "445e5b5e7cbc3bcf903680e5078b0f2")
PEN_CHAPTERS_SHA = ("e4499fca5f67ebaa3e63c5a4cc3f713"
                    "bf062c613ca0a6f5c9a7735cfe8841bcb")
PEN_MANIFEST_SHA = ("a748611bd9a332c8666e67a073249c5"
                    "51a31229de1d6d42f77f98ee9d3506ee7")
PNG_SHA = ("c13d5607f0d27d3cf22d8e908a0030ebca6cb"
           "9a1d75313969c917af022643ce2")
# Pen run-102 audit empty-evaluate hashes.
PEN_EMPTY_SHA = {
    "activeregion":
        "68c3875dfa60289cdb9c8778603c03f1836f2d82b"
        "3b9ab65bd385b9e30340f08",
    "springseg":
        "048fd8b2790f2f179e572938b213d79b00193bd0"
        "1a78f145f2eea120a2c9a992",
    "clickblock":
        "a294251b35d7f592bbdad00859fd5aa2f0427661a"
        "a714db3389116d13712f5a5"}


def samples():
    return [
        {"start_s": 1.0, "end_s": 2.8,
         "x": 430, "y": 180, "w": 560, "h": 280,
         "label": "search"},
        {"start_s": 2.8, "end_s": 4.5,
         "x": 520, "y": 230, "w": 560, "h": 280,
         "label": "search"},
        {"start_s": 5.6, "end_s": 8.5,
         "x": 500, "y": 520, "w": 700, "h": 320,
         "label": "caption"},
        {"start_s": 9.5, "end_s": 12.8,
         "x": 1020, "y": 600, "w": 640, "h": 300,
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
            "samples": samples(),
            "duration_s": 14.0, "fps": 30,
            "width": 1920, "height": 1080,
            "padding": 110, "window_s": 0.6,
            "max_zoom": 2.6, "min_weight": 0.15,
            "smoothing_tau_s": 0.45, "hold_s": 0.8,
            "captions": captions(),
            "status": "completed", "accepted": []}
    data.update(over)
    try:
        data["rendered"] = \
            activeregion.activeregion_compile(
                data["title"], data["samples"],
                data["duration_s"], fps=data["fps"],
                width=data["width"],
                height=data["height"],
                padding=data["padding"],
                window_s=data["window_s"],
                max_zoom=data["max_zoom"],
                min_weight=data["min_weight"],
                smoothing_tau_s=data["smoothing_tau_s"],
                hold_s=data["hold_s"],
                captions=data["captions"])
    except ValueError:
        data["rendered"] = {"stale": True}
    return data


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class ActiveregionCompileTests(unittest.TestCase):
    def compile(self, **kw):
        kw.setdefault("captions", captions())
        return activeregion.activeregion_compile(
            "dawn-demo", samples(), 14.0, **kw)

    def test_pen_compile_sha(self):
        self.assertEqual(self.compile()["sha256"],
                         PEN_COMPILE_SHA)

    def test_stats(self):
        st = self.compile()["stats"]
        self.assertEqual(
            (st["samples"], st["episodes"],
             st["frames"]), (4, 3, 420))
        self.assertEqual(st["active_frames"], 291)
        self.assertEqual(st["hold_frames"], 38)
        self.assertEqual(st["idle_frames"], 35)
        self.assertAlmostEqual(st["containment"],
                               0.998467)
        self.assertAlmostEqual(st["crop_area_ratio"],
                               0.30066)
        self.assertAlmostEqual(st["max_zoom"],
                               2.158519)
        self.assertEqual(st["caption_coverage"], 1.0)

    def test_episodes(self):
        eps = self.compile()["episodes"]
        self.assertEqual(
            [(e["id"], e["label"], e["members"])
             for e in eps],
            [("ep-1", "search", [0, 1]),
             ("ep-2", "caption", [2]),
             ("ep-3", "export", [3])])

    def test_at(self):
        at = activeregion.activeregion_at(
            "dawn-demo", samples(), 14.0, 7.0,
            captions=captions())
        self.assertEqual(at["frame"], 210)
        self.assertEqual(at["state"], "active")
        self.assertEqual(at["active"], ["act-3"])
        self.assertAlmostEqual(at["zoom"], 2.000029)

    def test_at_out_of_range(self):
        with self.assertRaises(ValueError):
            activeregion.activeregion_at(
                "dawn-demo", samples(), 14.0, 14.0)

    def test_t_s_form(self):
        req = activeregion.activeregion_compile(
            "t", [{"t_s": 1.0, "x": 100, "y": 100,
                   "w": 200, "h": 100,
                   "label": "a"}], 4.0)
        self.assertEqual(
            req["declared_samples"][0]["end_s"], 1.5)

    def test_low_weight_excluded(self):
        rows = samples() + [
            {"start_s": 6.0, "end_s": 7.0, "x": 0,
             "y": 0, "w": 100, "h": 100,
             "label": "noise", "weight": 0.05}]
        req = activeregion.activeregion_compile(
            "dawn-demo", rows, 14.0,
            captions=captions())
        self.assertEqual(
            req["stats"]["low_weight_samples"],
            ["act-5"])
        self.assertEqual(req["stats"]["episodes"], 3)

    def test_zoom_clamped_named(self):
        req = activeregion.activeregion_compile(
            "t", [{"start_s": 0.5, "end_s": 2.0,
                   "x": 900, "y": 500, "w": 60,
                   "h": 40, "label": "tiny"}],
            4.0, padding=0)
        self.assertGreater(
            req["stats"]["zoom_clamped_frames"], 0)

    def test_invalid_inputs(self):
        for args in [("", samples(), 14.0),
                     ("t", samples(), 0),
                     ("t", "nope", 14.0),
                     ("t", [{"start_s": 2, "end_s": 1,
                             "x": 0, "y": 0, "w": 1,
                             "h": 1}], 14.0),
                     ("t", samples(), 14.0)]:
            with self.assertRaises(ValueError):
                kw = {"max_zoom": 0.5} \
                    if args[0] == "t" \
                    and args[1] is not samples() \
                    else {}
                if args == ("t", samples(), 14.0):
                    kw = {"smoothing_tau_s": 0}
                activeregion.activeregion_compile(
                    *args, **kw)

    def test_svg_chapters_manifest_png(self):
        svg = activeregion.activeregion_svg_text(
            "dawn-demo", samples(), 14.0,
            captions=captions())
        self.assertEqual(hashlib.sha256(
            svg.encode()).hexdigest(), PEN_SVG_SHA)
        chapters = \
            activeregion.activeregion_chapters_text(
                "dawn-demo", samples(), 14.0,
                captions=captions())
        self.assertEqual(hashlib.sha256(
            chapters.encode()).hexdigest(),
            PEN_CHAPTERS_SHA)
        manifest = \
            activeregion.activeregion_manifest_text(
                "dawn-demo", samples(), 14.0,
                captions=captions())
        self.assertEqual(hashlib.sha256(
            manifest.encode()).hexdigest(),
            PEN_MANIFEST_SHA)
        png = activeregion.activeregion_png_bytes(
            "dawn-demo", samples(), 14.0,
            captions=captions())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        self.assertTrue(png.startswith(b"\x89PNG"))


class ActiveregionGateTests(unittest.TestCase):
    def report(self, **over):
        return activeregion.activeregion_report(
            activeregion.activeregion_plan(
                bundle(**over)))

    def test_good_pen_sha(self):
        report = self.report()
        self.assertTrue(report["activeregion_ready"])
        self.assertEqual(report_sha(report),
                         PEN_GOOD_SHA)

    def test_bad_pen_sha(self):
        rows = samples() + [
            {"start_s": 13.0, "end_s": 13.6,
             "x": 1750, "y": 900, "w": 400, "h": 200,
             "label": "offscreen"}]
        report = self.report(licence="GPL-3.0",
                             samples=rows)
        self.assertEqual(report["errors"], 2)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_BAD_FACTS_SHA)
        self.assertEqual(report_sha(report),
                         PEN_BAD_SHA)

    def test_warn_pen_sha(self):
        rows = [dict(s, label="") for s in samples()]
        report = self.report(samples=rows)
        self.assertEqual(report["warnings"], 1)
        self.assertEqual(report["facts"]["sha256"],
                         PEN_WARN_FACTS_SHA)
        self.assertEqual(report_sha(report),
                         PEN_WARN_SHA)

    def test_board_and_status(self):
        report = self.report(board={}, status="weird")
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("activeregion-board-undeclared",
                      codes)
        self.assertIn("activeregion-status-unknown",
                      codes)

    def test_failed_status(self):
        codes = {f["code"] for f in
                 self.report(status="failed")
                 ["findings"]}
        self.assertIn("activeregion-output-failed",
                      codes)

    def test_no_samples_and_captions(self):
        report = self.report(samples=[], captions=[])
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("activeregion-no-samples", codes)
        self.assertIn("activeregion-caption-coverage",
                      codes)

    def test_tampered_rendered(self):
        data = bundle()
        data["rendered"] = dict(data["rendered"],
                                frames=1)
        report = activeregion.activeregion_report(
            activeregion.activeregion_plan(data))
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("activeregion-rendered-mismatch",
                      codes)
        self.assertFalse(report["complete"]
                         and report["activeregion_verified"])

    def test_waiver_exact_code_reason(self):
        rows = [dict(s, label="") for s in samples()]
        report = self.report(
            samples=rows,
            accepted=[{"code": "activeregion-unlabelled",
                       "reason": "chapters not needed"}])
        self.assertEqual(report["warnings"], 0)
        self.assertEqual(report["waived"],
                         ["activeregion-unlabelled"])

    def test_waiver_without_reason_errors(self):
        rows = [dict(s, label="") for s in samples()]
        report = self.report(
            samples=rows,
            accepted=[{"code":
                       "activeregion-unlabelled"}])
        codes = {f["code"] for f in report["findings"]}
        self.assertIn("activeregion-accept-no-reason",
                      codes)

    def test_check_rejects_foreign_plan(self):
        with self.assertRaises(ValueError):
            activeregion.activeregion_check(
                {"kind": "springseg"})

    def test_coverage_six(self):
        cov = activeregion.activeregion_coverage()
        self.assertEqual((cov["total"],
                          cov["enforced"]), (6, 6))
        self.assertEqual(cov["guarantees"][0],
                         "declared")

    def test_text(self):
        text = activeregion.activeregion_text(
            activeregion.activeregion_plan(bundle()))
        self.assertIn("SHIPS", text)


class GateEvaluateFoldTests(unittest.TestCase):
    """Run-102 fold: shared body, both shapes."""

    def test_pen_empty_hashes(self):
        from white_rose import clickblock, springseg
        for name, module in [
                ("activeregion", activeregion),
                ("springseg", springseg),
                ("clickblock", clickblock)]:
            digest = hashlib.sha256(json.dumps(
                module._evaluate({}),
                sort_keys=True).encode()).hexdigest()
            self.assertEqual(digest,
                             PEN_EMPTY_SHA[name], name)

    def test_direct_shape_non_dict_raises(self):
        raw = lambda d: ([], True, True, {})
        apply_ = lambda r, a: (r, [])
        with self.assertRaises(AttributeError):
            gate_evaluate(raw, apply_, [])

    def test_guard_shape_non_dict_no_waivers(self):
        seen = {}

        def apply_(raw, accepted):
            seen["accepted"] = accepted
            return raw, []

        out = gate_evaluate(
            lambda d: ([], True, False, {}), apply_,
            [], guard_dict=True)
        self.assertEqual(seen["accepted"], [])
        self.assertEqual(out, ([], [], True, False, {}))

    def test_accepted_coerced_to_list(self):
        seen = {}

        def apply_(raw, accepted):
            seen["accepted"] = accepted
            return raw, ["x"]

        gate_evaluate(lambda d: ([], True, True, {}),
                      apply_, {"accepted": "nope"})
        self.assertEqual(seen["accepted"], [])


class ActiveregionRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertEqual(len(core.HANDLERS), 381)
        self.assertIn("film.activeregion",
                      core.HANDLERS)

    def test_plan_selects(self):
        plan = core.plan(
            "قص المنطقة النشطة من مستطيلات نشاط")
        ids = [s["id"] for s in plan["steps"]]
        self.assertIn("film.activeregion", ids)

    def test_measure_mode(self):
        data = bundle()
        del data["rendered"]
        out = activeregion.HANDLERS[
            "film.activeregion"](data)
        self.assertEqual(out["mode"], "measure")
        self.assertTrue(out["activeregion_ready"])
        self.assertEqual(out["rendered"]["sha256"],
                         PEN_COMPILE_SHA)

    def test_declared_mode(self):
        out = activeregion.HANDLERS[
            "film.activeregion"](bundle())
        self.assertEqual(out["mode"], "declared")
        self.assertEqual(out["capability"],
                         "film.activeregion")

    def test_needs_input(self):
        with self.assertRaises(ValueError):
            activeregion.HANDLERS[
                "film.activeregion"]({"board": {}})

    def test_demo_file_hash(self):
        with open("examples/activeregion_demo.json",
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
            report_sha(demo["activeregion_success"]),
            PEN_GOOD_SHA)
        self.assertEqual(
            report_sha(demo["activeregion_warnings"]),
            PEN_WARN_SHA)
        self.assertEqual(
            report_sha(demo["activeregion_failure"]),
            PEN_BAD_SHA)
        self.assertEqual(
            demo["activeregion_failure"]["errors"], 2)


if __name__ == "__main__":
    unittest.main()
