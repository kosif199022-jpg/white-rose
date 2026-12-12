"""اختبارات بوابة film.sourcefreeze (تجميد مصادر موجز).

مقطع إثبات القلم الحي نفسه (sourcefreeze-harbour-demo:
3 مشاهد و3 احتياجات مجمّدة وكلي 21.0s)؛ حقائق
الإثبات معاد إنتاجها بالهاش: التجميع وSVG
والبيان وتصدير JSON بصيغة حزمة القلم وCSV
ولوحة PNG كلها مطابقة لملفات القلم المنشورة.
السيئة رخصة MIT ومصيّر مستضاف، والتحذيرية خاصة
بالوردة (كل المختارين own؛ القلم لا تحذير عنده)
وموثّقتان. دلتا بعد 5e301f3.
"""
import copy
import hashlib
import json
import unittest

from white_rose import sourcefreeze

GOOD_SHA = "b809f2497ba81db09222791c3ded67f08a71f345ae0bc0e59f157587bf20a871"
BAD_SHA = "d14d077c4aad2c3a29461e9472dff4ff093cd13bd16999f5302a2c194df65e21"
WARN_SHA = "649db5cc8f5c278e5d93e52390aa390b29e4a758fdfc22335fdcfa551b1ab8d1"
COMPILE_SHA = "da9368ec279b5824003a0705f55fc4bd0a3e26a907671f90cbec584ec23af101"
SVG_SHA = "17872d51"
MANIFEST_SHA = "d6ed4c14"
EXPORT_JSON_SHA = "20316f34"
EXPORT_CSV_SHA = "f53430a1"
PNG_SHA = "a2ffb0aa7975c23f390c95925e543e6fc0e179f46469ab5e1849fff17ed3b795"


def bundle(mutate=None):
    data = copy.deepcopy(sourcefreeze.sourcefreeze_demo_bundle())
    if mutate is not None:
        mutate(data)
    compiled = sourcefreeze._sourcefreeze_compile_bundle(data)
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def report_of(data):
    return sourcefreeze.sourcefreeze_report(
        sourcefreeze.sourcefreeze_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def all_own(data):
    data["shot_needs"][1]["candidates"][0]["licence"] = "own"
    for need in data["shot_needs"]:
        chosen = [c for c in need["candidates"]
                  if c["file"] == need["chosen"]][0]
        need["freeze_hash"] = \
            sourcefreeze.sourcefreeze_freeze_hash(chosen)


class SourcefreezeCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["scenes"], 3)
        self.assertEqual(out["needs"], 3)
        self.assertEqual(len(out["frozen"]), 3)
        self.assertEqual(out["total_s"], 21.0)

    def test_units(self):
        data = bundle()
        need = data["shot_needs"][0]
        self.assertEqual(
            sourcefreeze.sourcefreeze_best(need)["file"],
            "harbour_a.mp4")
        self.assertAlmostEqual(
            sourcefreeze.sourcefreeze_audition_coverage(
                need["candidates"][0]), 11.0 / 12.0)
        self.assertEqual(
            need["freeze_hash"],
            sourcefreeze.sourcefreeze_freeze_hash(
                need["candidates"][0]))

    def test_exports_proof(self):
        data = bundle()
        pen = {k: v for k, v in data.items()
               if k not in ("board", "licence", "rendered",
                            "status", "accepted")}
        pairs = (
            (sourcefreeze.sourcefreeze_svg_text(data), SVG_SHA),
            (sourcefreeze.sourcefreeze_manifest_text(data),
             MANIFEST_SHA),
            (sourcefreeze.sourcefreeze_export_json_text(pen),
             EXPORT_JSON_SHA),
            (sourcefreeze.sourcefreeze_export_csv_text(data),
             EXPORT_CSV_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)

    def test_png_board(self):
        png = sourcefreeze.sourcefreeze_png_bytes(bundle())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            sourcefreeze.sourcefreeze_compile("", {})

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data["shot_needs"])
        sourcefreeze._sourcefreeze_compile_bundle(data)
        self.assertEqual(data["shot_needs"], snapshot)


class SourcefreezeGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["sourcefreeze_ready"])

        def hosted(data):
            data["renderer"] = "hosted-render"
        bad = bundle(hosted)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        warn = report_of(bundle(all_own))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("sourcefreeze-all-own", warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_brief_candidates_block(self):
        def gap(data):
            data["scenes"][1]["start_s"] = 7.0
        rep = report_of(bundle(gap))
        self.assertIn("sourcefreeze-brief", rep["by_code"])

        def single(data):
            data["shot_needs"][0]["candidates"] = \
                data["shot_needs"][0]["candidates"][:1]
        rep = report_of(bundle(single))
        self.assertIn("sourcefreeze-candidates",
                      rep["by_code"])

        def worse(data):
            need = data["shot_needs"][0]
            need["chosen"] = "harbour_b.mp4"
            need["freeze_hash"] = \
                sourcefreeze.sourcefreeze_freeze_hash(
                    need["candidates"][1])
        rep = report_of(bundle(worse))
        self.assertIn("sourcefreeze-candidates",
                      rep["by_code"])

    def test_licence_frozen_audition_block(self):
        def unknown(data):
            data["shot_needs"][1]["candidates"][0][
                "licence"] = "unknown"
        rep = report_of(bundle(unknown))
        self.assertIn("sourcefreeze-licence", rep["by_code"])

        def unfrozen(data):
            data["shot_needs"][0]["freeze_hash"] = "0" * 64
        rep = report_of(bundle(unfrozen))
        self.assertIn("sourcefreeze-frozen", rep["by_code"])

        def low(data):
            data["shot_needs"][2]["candidates"][0][
                "auditioned_s"] = 5.0
        rep = report_of(bundle(low))
        self.assertIn("sourcefreeze-audition", rep["by_code"])

    def test_licence_block(self):
        data = bundle()
        data["licence"] = "MIT"
        rep = report_of(data)
        self.assertIn("sourcefreeze-licence", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"]["needs"] = 99
        rep = report_of(data)
        self.assertIn("sourcefreeze-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["sourcefreeze_verified"])

    def test_accepted_waiver(self):
        data = bundle(all_own)
        data["accepted"] = [{
            "code": "sourcefreeze-all-own",
            "reason": "all-own accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [{"code": "sourcefreeze-all-own"}]
        rep = report_of(data)
        self.assertIn("sourcefreeze-accept-no-reason",
                      rep["by_code"])

    def test_coverage_seven(self):
        cov = sourcefreeze.sourcefreeze_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(cov["guarantees"], [
            "brief", "candidates", "licence", "frozen",
            "audition", "renderer", "ship"])

    def test_text_and_check(self):
        plan = sourcefreeze.sourcefreeze_plan(bundle())
        check = sourcefreeze.sourcefreeze_check(plan)
        self.assertTrue(check["ok"])
        text = sourcefreeze.sourcefreeze_text(plan)
        self.assertIn("sourcefreeze_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            sourcefreeze.sourcefreeze_check({})
        self.assertEqual(str(ctx.exception),
                         "not a sourcefreeze_plan dict")

    def test_handler_measure_and_declared(self):
        handler = sourcefreeze.HANDLERS["film.sourcefreeze"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["sourcefreeze_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"], COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = sourcefreeze.HANDLERS["film.sourcefreeze"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class SourcefreezeRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.sourcefreeze",
                      sourcefreeze.HANDLERS)
        self.assertIn("film.sourcefreeze", sourcefreeze.INFO)

    def test_factory_binding(self):
        self.assertEqual(
            sourcefreeze.sourcefreeze_check.__name__,
            "sourcefreeze_check")
        self.assertEqual(
            sourcefreeze.sourcefreeze_check.__module__,
            "white_rose.sourcefreeze")
        self.assertIn("sourcefreeze_plan",
                      sourcefreeze.sourcefreeze_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/sourcefreeze_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 371)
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
            report_sha(demo["sourcefreeze_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["sourcefreeze_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["sourcefreeze_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
