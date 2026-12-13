"""اختبارات بوابة film.twocut (موجز واحد بقصّتين).

مقطع إثبات القلم الحي نفسه (twocut-demo: 3 مشاهد
تبلط 6 ثوانٍ بأسلوبي nocturne وink-press)؛ حقائق
الإثبات معاد إنتاجها بالهاش: التجميع والجيدة
والسيئة (رخصة MIT وتباين منخفض) وSVG والبيان
وتصدير JSON/CSV وورقة PNG كلها مطابقة لملفات
إثبات القلم المنشورة. التحذيرية خاصة بالوردة
(مقياس خط متطابق؛ القلم لا تحذير عنده) وموثّقة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import core, twocut

GOOD_SHA = "2eb442ca2303fdd233e02bbd5a97e923b22ea04fe2ba33e5904339d94220568e"
BAD_SHA = "b2f70f29c686774ff7b75349a322e04e994b64747b5762918a288df9589435da"
WARN_SHA = "458c352084f873506441b45db863548e3d89c1ba494836e8760b553375417462"
COMPILE_SHA = "53463685696d3181edf42156e735327b4c19a1764230949ebb523428277dc7e4"
SVG_SHA = "7725f0c6"
MANIFEST_SHA = "8f47d319"
EXPORT_JSON_SHA = "10b8995e"
EXPORT_CSV_SHA = "c024c999"
PNG_SHA = "e69dd3cdd31eed365f0a57966519ee26932b2d6b39418193cce4bf75893f1751"

SCENES = [
    {"id": "hook", "start_s": 0.0, "end_s": 2.0,
     "text": "One brief", "value": 3},
    {"id": "proof", "start_s": 2.0, "end_s": 5.0,
     "text": "Two cuts, same truth", "value": 7},
    {"id": "close", "start_s": 5.0, "end_s": 6.0,
     "text": "Pick your look", "value": 5}]
STYLES = [
    {"name": "nocturne", "bg": [18, 20, 38],
     "fg": [240, 240, 235], "accent": [230, 170, 60],
     "scale": 1.0},
    {"name": "ink-press", "bg": [244, 238, 226],
     "fg": [24, 22, 20], "accent": [170, 40, 40],
     "scale": 1.15}]


def bundle(licence="contract-only", scenes=None, styles=None):
    scenes = copy.deepcopy(SCENES if scenes is None else scenes)
    styles = copy.deepcopy(STYLES if styles is None else styles)
    return {"board": {"name": "twocut-demo"},
            "licence": licence, "title": "twocut-demo",
            "scenes": scenes, "styles": styles,
            "rendered": twocut.twocut_compile(
                "twocut-demo", scenes, styles),
            "status": "completed", "accepted": []}


def report_of(data):
    return twocut.twocut_report(twocut.twocut_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class TwocutCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = twocut.twocut_compile(
            "twocut-demo", copy.deepcopy(SCENES),
            copy.deepcopy(STYLES))
        self.assertEqual(out["sha256"], COMPILE_SHA)
        st = out["stats"]
        self.assertTrue(st["ship_ready"])
        self.assertTrue(st["same_content"])
        self.assertTrue(st["renders_differ"])
        self.assertEqual(st["duration_s"], 6.0)
        self.assertEqual(out["cuts"][0]["content_hash"],
                         out["cuts"][1]["content_hash"])
        self.assertNotEqual(out["cuts"][0]["render_sha256"],
                            out["cuts"][1]["render_sha256"])

    def test_contrast(self):
        self.assertGreater(
            twocut.twocut_contrast([0, 0, 0], [255, 255, 255]),
            20)
        out = twocut.twocut_compile(
            "twocut-demo", copy.deepcopy(SCENES),
            copy.deepcopy(STYLES))
        self.assertTrue(all(c["contrast"] >= 4.5
                            for c in out["cuts"]))

    def test_exports_proof(self):
        args = ("twocut-demo", copy.deepcopy(SCENES),
                copy.deepcopy(STYLES))
        cases = (
            (twocut.twocut_svg_text, SVG_SHA),
            (twocut.twocut_manifest_text, MANIFEST_SHA),
            (twocut.twocut_export_json_text, EXPORT_JSON_SHA),
            (twocut.twocut_export_csv_text, EXPORT_CSV_SHA))
        for fn, want in cases:
            digest = hashlib.sha256(
                fn(*args).encode()).hexdigest()
            self.assertTrue(digest.startswith(want), fn)

    def test_png_sheet(self):
        png = twocut.twocut_png_bytes(
            "twocut-demo", copy.deepcopy(SCENES),
            copy.deepcopy(STYLES))
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)
        cut = twocut.twocut_render_cut_png_bytes(
            "twocut-demo", copy.deepcopy(SCENES),
            copy.deepcopy(STYLES[0]))
        self.assertEqual(cut[:8], b"\x89PNG\r\n\x1a\n")

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            twocut.twocut_compile("", SCENES, STYLES)
        with self.assertRaises(ValueError):
            twocut.twocut_compile("x", [], STYLES)
        with self.assertRaises(ValueError):
            twocut.twocut_compile("x", SCENES, "nope")
        with self.assertRaises(ValueError):
            twocut.twocut_png_bytes("x", SCENES, STYLES[:1])

    def test_deepcopy_isolation(self):
        scenes = copy.deepcopy(SCENES)
        styles = copy.deepcopy(STYLES)
        snapshot = copy.deepcopy((scenes, styles))
        twocut.twocut_compile("twocut-demo", scenes, styles)
        self.assertEqual((scenes, styles), snapshot)


class TwocutGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["twocut_ready"])

        styles = copy.deepcopy(STYLES)
        styles[0]["fg"] = [40, 42, 60]
        bad = report_of(bundle(licence="MIT", styles=styles))
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        styles = copy.deepcopy(STYLES)
        styles[1]["scale"] = 1.0
        warn = report_of(bundle(styles=styles))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertTrue(warn["ok"])

    def test_gap_and_similar_styles_block(self):
        scenes = copy.deepcopy(SCENES)
        scenes[1]["start_s"] = 2.5
        styles = copy.deepcopy(STYLES)
        styles[1]["bg"] = [22, 24, 42]
        styles[1]["fg"] = [240, 240, 235]
        rep = report_of(bundle(scenes=scenes, styles=styles))
        self.assertIn("twocut-tiling", rep["by_code"])
        self.assertIn("twocut-styles-too-similar",
                      rep["by_code"])

    def test_not_two_styles_blocks(self):
        rep = report_of(bundle(styles=STYLES[:1]))
        self.assertIn("twocut-not-two-styles", rep["by_code"])

    def test_empty_text_blocks(self):
        scenes = copy.deepcopy(SCENES)
        scenes[0]["text"] = ""
        rep = report_of(bundle(scenes=scenes))
        self.assertIn("twocut-empty-text", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"] = {"stale": True}
        rep = report_of(data)
        self.assertIn("twocut-rendered-mismatch", rep["by_code"])
        self.assertFalse(rep["twocut_verified"])

    def test_accepted_waiver(self):
        styles = copy.deepcopy(STYLES)
        styles[1]["scale"] = 1.0
        data = bundle(styles=styles)
        data["accepted"] = [{
            "code": "twocut-identical-scale",
            "reason": "colour-only reviewed"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)

    def test_coverage_eight(self):
        cov = twocut.twocut_coverage()
        self.assertEqual(cov["total"], 8)
        self.assertEqual(cov["enforced"], 8)
        self.assertEqual(cov["guarantees"],
                         ["declared", "same-brief", "two-styles",
                          "contrast", "tiling", "fit",
                          "rendered", "ship"])

    def test_text_and_check(self):
        plan = twocut.twocut_plan(bundle())
        check = twocut.twocut_check(plan)
        self.assertTrue(check["ok"])
        text = twocut.twocut_text(plan)
        self.assertIn("twocut_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            twocut.twocut_check({})
        self.assertEqual(str(ctx.exception),
                         "not a twocut_plan dict")

    def test_handler_measure_and_declared(self):
        handler = twocut.HANDLERS["film.twocut"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["twocut_ready"])
        self.assertEqual(measured["rendered"]["sha256"],
                         COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = twocut.HANDLERS["film.twocut"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class TwocutRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.twocut", twocut.HANDLERS)
        self.assertIn("film.twocut", twocut.INFO)
        self.assertEqual(len(core.HANDLERS), 399)
        plan_dict = core.plan(
            "موجز واحد قصتين twocut contrast styles")
        ids = [s["id"] for s in plan_dict["steps"]]
        self.assertIn("film.twocut", ids)

    def test_factory_binding(self):
        self.assertEqual(twocut.twocut_check.__name__,
                         "twocut_check")
        self.assertEqual(twocut.twocut_check.__module__,
                         "white_rose.twocut")
        self.assertIn("twocut_plan",
                      twocut.twocut_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/twocut_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 349)
        body = {k: v for k, v in demo.items() if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(demo["sample_application"]["sha256"],
                         COMPILE_SHA)
        self.assertEqual(report_sha(demo["twocut_success"]),
                         GOOD_SHA)
        self.assertEqual(report_sha(demo["twocut_warnings"]),
                         WARN_SHA)
        self.assertEqual(report_sha(demo["twocut_failure"]),
                         BAD_SHA)


if __name__ == "__main__":
    unittest.main()
