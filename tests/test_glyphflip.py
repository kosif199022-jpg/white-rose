"""اختبارات بوابة film.glyphflip (كل إطار حرف).

مقطع إثبات القلم الحي نفسه (glyphflip-harbour-demo:
3 حركات و20 حرفًا وعرض تقدم 560)؛ حقائق الإثبات
معاد إنتاجها بالهاش: التجميع والبيان وتصدير
JSON بصيغة حزمة القلم (font_licence يعاد تسميته
licence) وCSV ولوحة PNG كلها مطابقة لملفات القلم
المنشورة. السيئة رخصة MIT ومصيّر سحابي،
والتحذيرية خاصة بالوردة (تسامح عظام رخو؛ القلم
لا تحذير عنده) وموثّقتان. blob 8933726e عند
a2cd90b.
"""
import copy
import hashlib
import json
import unittest

from white_rose import glyphflip

GOOD_SHA = "8abf91ba10dd673fa3c335d5fc6054f562b7d0a95313aee5876ebef3b55e2b02"
BAD_SHA = "096545f97d6e07547a445e86ad51ada046aec98b79d931d40d391741f1efc30e"
WARN_SHA = "e09080bd908f8d2a07ddb46e0492c7c185ca5edcf785f80e03f7cf282f30f4c8"
COMPILE_SHA = "69664d1bf54acfce46c963a3d84c713cba0a96f4cadef65a649f6699fa69046a"
MANIFEST_SHA = "69e734b0"
EXPORT_JSON_SHA = "04ab1259"
EXPORT_CSV_SHA = "ffb95979"
PNG_SHA = "b3fff761398f476c7610781221a7895ee73b9d64772ef0837849f8706b8fc7cb"


def bundle(mutate=None):
    data = copy.deepcopy(glyphflip.glyphflip_demo_bundle())
    if mutate is not None:
        mutate(data)
    compiled = glyphflip._glyphflip_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def loose_bones(data):
    data["bone_tolerance"] = 5


def report_of(data):
    return glyphflip.glyphflip_report(
        glyphflip.glyphflip_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class GlyphflipCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["fps"], 24)
        self.assertEqual(out["glyphs"], 20)
        self.assertEqual(out["actions"],
                         {"walk": 8, "wave": 9, "trip": 10})

    def test_units(self):
        data = bundle()
        self.assertEqual(
            sum(len(r) for r in data["rows"].values()), 20)
        self.assertEqual(data["rows"]["walk"],
                         list(range(0xE000, 0xE008)))
        self.assertEqual(
            [ord(c) for c in glyphflip.glyphflip_sequence(
                data, "wave")],
            list(range(0xE008, 0xE00E)))
        self.assertEqual(
            glyphflip.glyphflip_frame_at(
                data, "walk", 9)["frame"], 1)
        self.assertEqual(
            glyphflip.glyphflip_frame_at(
                data, "trip", 7)["frame"], 5)
        timing = glyphflip.glyphflip_timing(data)
        self.assertEqual(timing["wave"]["total_ticks"], 9)
        self.assertEqual(timing["trip"]["duration_s"],
                         0.416667)
        layout = glyphflip.glyphflip_layout(
            data, "the keeper ", "walk", " home")
        self.assertTrue(layout["constant"])
        self.assertEqual(len(set(layout["widths"])), 1)
        self.assertLess(
            max(glyphflip.glyphflip_bone_spread(
                data).values()), 1)

    def test_exports_proof(self):
        data = bundle()
        pen = {k: v for k, v in data.items()
               if k not in ("board", "licence", "rendered",
                            "status", "accepted")}
        pen["licence"] = pen.pop("font_licence")
        pairs = (
            (glyphflip.glyphflip_manifest_text(data),
             MANIFEST_SHA),
            (glyphflip.glyphflip_export_json_text(pen),
             EXPORT_JSON_SHA),
            (glyphflip.glyphflip_export_csv_text(data),
             EXPORT_CSV_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)
        self.assertIn("walk,0,U+E000,1,0",
                      glyphflip.glyphflip_export_csv_text(
                          data))
        self.assertIn("action walk 8 ticks",
                      glyphflip.glyphflip_manifest_text(data))
        self.assertEqual(
            data["outputs"]["fontmap"]["file"],
            "glyph/harbour-walk.glyph.json")

    def test_png_board(self):
        data = bundle()
        png = glyphflip.glyphflip_png_bytes(data)
        self.assertTrue(png.startswith(b"\x89PNG"))
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            glyphflip.glyphflip_compile("", {})
        with self.assertRaises(ValueError):
            glyphflip.glyphflip_plan("nope")

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data["outputs"])
        glyphflip._glyphflip_compile_bundle(data)
        self.assertEqual(data["outputs"], snapshot)


class GlyphflipGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["glyphflip_ready"])

        def cloud(data):
            data["renderer"] = "cloud-glyphflip"
        bad = bundle(cloud)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(loose_bones))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("glyphflip-loose-bones",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_glyphs_advance_timing_block(self):
        def rows(data):
            data["rows"]["walk"] = \
                list(range(0xE100, 0xE108))
        rep = report_of(bundle(rows))
        self.assertIn("glyphflip-glyphs", rep["by_code"])

        def advance(data):
            data["advance"] = 2000
            data["bake_hash"] = \
                glyphflip.glyphflip_bake_hash(data)
            data["outputs"] = \
                glyphflip.glyphflip_outputs(data)
        rep = report_of(bundle(advance))
        self.assertIn("glyphflip-advance", rep["by_code"])

        def timing(data):
            data["timing"]["walk"]["total_ticks"] = 99
        rep = report_of(bundle(timing))
        self.assertIn("glyphflip-timing", rep["by_code"])

    def test_pose_limbs_rebake_block(self):
        def pose(data):
            del data["actions"][0]["frames"][0]["pose"][
                "head"]
            data["outputs"] = \
                glyphflip.glyphflip_outputs(data)
        rep = report_of(bundle(pose))
        self.assertIn("glyphflip-pose", rep["by_code"])

        def limbs(data):
            data["limbs_variant"]["joints"] = \
                data["limbs_variant"]["joints"] + ["head"]
        rep = report_of(bundle(limbs))
        self.assertIn("glyphflip-limbs", rep["by_code"])

        def rebake(data):
            data["proportions"]["leg"] = 500
        rep = report_of(bundle(rebake))
        self.assertIn("glyphflip-rebake", rep["by_code"])
        self.assertFalse(rep["ok"])

    def test_font_licence_local_block(self):
        def bundled(data):
            data["font_licence"]["font_bundled"] = True
            data["remote_font"] = \
                "https://example.invalid/x.woff2"
        rep = report_of(bundle(bundled))
        self.assertIn("glyphflip-font-licence",
                      rep["by_code"])
        self.assertIn("glyphflip-local", rep["by_code"])
        self.assertGreaterEqual(rep["errors"], 2)

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"]["glyphs"] = 99
        rep = report_of(data)
        self.assertIn("glyphflip-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["glyphflip_verified"])

    def test_accepted_waiver(self):
        data = bundle(loose_bones)
        data["accepted"] = [{
            "code": "glyphflip-loose-bones",
            "reason": "loose tolerance accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{
            "code": "glyphflip-loose-bones"}]
        rep = report_of(data)
        self.assertIn("glyphflip-accept-no-reason",
                      rep["by_code"])

    def test_coverage_nine(self):
        cov = glyphflip.glyphflip_coverage()
        self.assertEqual(cov["total"], 9)
        self.assertEqual(cov["enforced"], 9)
        self.assertEqual(cov["guarantees"], [
            "glyphs", "advance", "timing", "pose",
            "limbs", "rebake", "licence", "local",
            "ship"])

    def test_text_and_check(self):
        plan = glyphflip.glyphflip_plan(bundle())
        check = glyphflip.glyphflip_check(plan)
        self.assertTrue(check["ok"])
        text = glyphflip.glyphflip_text(plan)
        self.assertIn("glyphflip_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            glyphflip.glyphflip_check({})
        self.assertEqual(str(ctx.exception),
                         "not a glyphflip_plan dict")

    def test_handler_measure_and_declared(self):
        handler = glyphflip.HANDLERS["film.glyphflip"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["glyphflip_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")
        unwrapped = handler({"bundle": bundle()})
        self.assertEqual(unwrapped["mode"], "declared")
        self.assertTrue(unwrapped["glyphflip_ready"])

    def test_handler_rejects(self):
        handler = glyphflip.HANDLERS["film.glyphflip"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class GlyphflipRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.glyphflip", glyphflip.HANDLERS)
        self.assertIn("film.glyphflip", glyphflip.INFO)

    def test_factory_binding(self):
        self.assertEqual(
            glyphflip.glyphflip_check.__name__,
            "glyphflip_check")
        self.assertEqual(
            glyphflip.glyphflip_check.__module__,
            "white_rose.glyphflip")
        self.assertIn("glyphflip_plan",
                      glyphflip.glyphflip_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/glyphflip_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 377)
        body = {k: v for k, v in demo.items()
                if k != "sha256"}
        digest = hashlib.sha256(json.dumps(
            body, ensure_ascii=False, sort_keys=True,
        ).encode("utf-8")).hexdigest()
        self.assertEqual(demo["sha256"], digest)
        self.assertEqual(
            demo["sample_application"]["compile_hash"],
            COMPILE_SHA)
        self.assertEqual(
            report_sha(demo["glyphflip_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["glyphflip_warnings"]),
            WARN_SHA)
        self.assertEqual(
            report_sha(demo["glyphflip_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
