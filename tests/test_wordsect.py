"""اختبارات بوابة film.wordsect (مقاطع موقّتة بالكلمة).

مقطع إثبات القلم الحي نفسه (wordsect-lantern-demo:
ثلاثة مقاطع و25 كلمة ووصلتان سلسة و14.21 ثانية)؛
حقائق الإثبات معاد إنتاجها بالهاش: التجميع وSVG
والبيان وتصدير JSON بصيغة حزمة القلم وCSV وSRT
ولوحة PNG كلها مطابقة لتشغيل وحدة القلم وملفاته
المنشورة. السيئة رخصة MIT ومزوّد صوت مدفوع،
والتحذيرية خاصة بالوردة (مقطع واحد؛ القلم لا
تحذير عنده) وموثّقتان. هبط run229 أثناء دفعة
النقل فضُمّ بالترتيب ثم جُمّدت الدفعة.
"""
import copy
import hashlib
import json
import unittest

from white_rose import wordsect

GOOD_SHA = "1a239e88efd6acaa8ffe060f92d7b754181c5c14dc53a125e3d2229186e3e9c0"
BAD_SHA = "dbeb16fa0dc650325ccd7a6b7f6b99c5d38f0c543300af65ac695d57e40bbfa9"
WARN_SHA = "d70546d0a6962767a9807a42921d6e24005d6908e8e725957dde6f261f3198e1"
COMPILE_SHA = "10184146c10b9ef6c635da218e9781cf08882b544c7eb59f6cc1b69b512ffc09"
SVG_SHA = "a49b8f2b"
MANIFEST_SHA = "4bc4b725"
EXPORT_JSON_SHA = "04a732f0"
EXPORT_CSV_SHA = "f603d886"
SRT_SHA = "bcaf7173"
PNG_SHA = "2d2ef7bf2b2642233c7a381f251d6784b5c1322767b177e71bad0cc150682270"


def bundle(mutate=None):
    data = copy.deepcopy(wordsect.wordsect_demo_bundle())
    if mutate is not None:
        mutate(data)
    compiled = wordsect._wordsect_compile_bundle(data)
    data["joins"] = compiled["joins"]
    data["compile_hash"] = compiled["compile_hash"]
    data["rendered"] = compiled
    data["status"] = "completed"
    data["accepted"] = []
    return data


def report_of(data):
    return wordsect.wordsect_report(
        wordsect.wordsect_plan(data))


def report_sha(report):
    return hashlib.sha256(json.dumps(
        report, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


class WordsectCompileTests(unittest.TestCase):
    def test_compile_proof(self):
        out = bundle()["rendered"]
        self.assertEqual(out["compile_hash"], COMPILE_SHA)
        self.assertEqual(out["duration_s"], 14.21)
        self.assertEqual(len(out["joins"]), 2)
        self.assertTrue(all(j["seamless"]
                            for j in out["joins"]))

    def test_units(self):
        section = bundle()["sections"][0]
        state = wordsect.wordsect_frame_state(section, 0.0)
        self.assertEqual(state["section"], "hook")
        self.assertEqual(
            wordsect.wordsect_frame_hash(section, 1.0),
            wordsect.wordsect_frame_hash(section, 1.0))
        self.assertEqual(wordsect.WORDSECT_MAX_PAUSE_S, 1.5)

    def test_exports_proof(self):
        data = bundle()
        pen = {k: v for k, v in data.items()
               if k not in ("board", "licence", "rendered",
                            "status", "accepted")}
        pairs = (
            (wordsect.wordsect_svg_text(data), SVG_SHA),
            (wordsect.wordsect_manifest_text(data),
             MANIFEST_SHA),
            (wordsect.wordsect_export_json_text(pen),
             EXPORT_JSON_SHA),
            (wordsect.wordsect_export_csv_text(
                data["sections"]), EXPORT_CSV_SHA),
            (wordsect.wordsect_srt(data), SRT_SHA))
        for text, want in pairs:
            digest = hashlib.sha256(
                text.encode()).hexdigest()
            self.assertTrue(digest.startswith(want), want)

    def test_png_board(self):
        png = wordsect.wordsect_png_bytes(bundle())
        self.assertEqual(hashlib.sha256(png).hexdigest(),
                         PNG_SHA)

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            wordsect.wordsect_compile("", [])

    def test_deepcopy_isolation(self):
        data = bundle()
        snapshot = copy.deepcopy(data["sections"])
        wordsect._wordsect_compile_bundle(data)
        self.assertEqual(data["sections"], snapshot)


class WordsectGateTests(unittest.TestCase):
    def test_good_bad_warn_proof(self):
        good = report_of(bundle())
        self.assertEqual(report_sha(good), GOOD_SHA)
        self.assertTrue(good["wordsect_ready"])

        def paid(data):
            data["providers"]["voice"] = "paid-cloud"
        bad = bundle(paid)
        bad["licence"] = "MIT"
        bad = report_of(bad)
        self.assertEqual(report_sha(bad), BAD_SHA)
        self.assertEqual(bad["errors"], 2)

        def single(data):
            data["sections"] = data["sections"][:1]
        warn = report_of(bundle(single))
        self.assertEqual(report_sha(warn), WARN_SHA)
        self.assertEqual(warn["warnings"], 1)
        self.assertIn("wordsect-single-section",
                      warn["by_code"])
        self.assertTrue(warn["ok"])

    def test_words_cues_sfx_block(self):
        def overlap(data):
            data["sections"][0]["words"][1]["start"] = 0.0
        rep = report_of(bundle(overlap))
        self.assertIn("wordsect-words", rep["by_code"])

        def cue(data):
            data["sections"][0]["cues"][0]["at"] = 99.0
        rep = report_of(bundle(cue))
        self.assertIn("wordsect-cues", rep["by_code"])

        def sfx(data):
            data["sections"][0]["sfx"][0]["at"] = 99.0
        rep = report_of(bundle(sfx))
        self.assertIn("wordsect-sfx", rep["by_code"])

    def test_join_block(self):
        def inherits(data):
            data["sections"][1]["inherits"] = []
        rep = report_of(bundle(inherits))
        self.assertIn("wordsect-join", rep["by_code"])

    def test_licence_block(self):
        data = bundle()
        data["licence"] = "MIT"
        rep = report_of(data)
        self.assertIn("wordsect-licence", rep["by_code"])

    def test_rendered_mismatch_blocks(self):
        data = bundle()
        data["rendered"]["duration_s"] = 99
        rep = report_of(data)
        self.assertIn("wordsect-rendered-mismatch",
                      rep["by_code"])
        self.assertFalse(rep["wordsect_verified"])

    def test_accepted_waiver(self):
        def single(data):
            data["sections"] = data["sections"][:1]
        data = bundle(single)
        data["accepted"] = [{
            "code": "wordsect-single-section",
            "reason": "single section accepted"}]
        rep = report_of(data)
        self.assertEqual(rep["warnings"], 0)
        self.assertEqual(len(rep["waived"]), 1)
        data["accepted"] = [
            {"code": "wordsect-single-section"}]
        rep = report_of(data)
        self.assertIn("wordsect-accept-no-reason",
                      rep["by_code"])

    def test_coverage_seven(self):
        cov = wordsect.wordsect_coverage()
        self.assertEqual(cov["total"], 7)
        self.assertEqual(cov["enforced"], 7)
        self.assertEqual(cov["guarantees"], [
            "words", "cues", "pure", "join", "sfx",
            "local", "ship"])

    def test_text_and_check(self):
        plan = wordsect.wordsect_plan(bundle())
        check = wordsect.wordsect_check(plan)
        self.assertTrue(check["ok"])
        text = wordsect.wordsect_text(plan)
        self.assertIn("wordsect_ready=True", text)
        self.assertIn("SHIPS", text)

    def test_check_refuses_non_plan(self):
        with self.assertRaises(ValueError) as ctx:
            wordsect.wordsect_check({})
        self.assertEqual(str(ctx.exception),
                         "not a wordsect_plan dict")

    def test_handler_measure_and_declared(self):
        handler = wordsect.HANDLERS["film.wordsect"]
        payload = bundle()
        del payload["rendered"]
        measured = handler(payload)
        self.assertEqual(measured["mode"], "measure")
        self.assertTrue(measured["wordsect_ready"])
        self.assertEqual(
            measured["rendered"]["compile_hash"],
            COMPILE_SHA)
        declared = handler(bundle())
        self.assertEqual(declared["mode"], "declared")

    def test_handler_rejects(self):
        handler = wordsect.HANDLERS["film.wordsect"]
        with self.assertRaises(ValueError):
            handler("nope")
        with self.assertRaises(ValueError):
            handler({"title": "x"})


class WordsectRegistryTests(unittest.TestCase):
    def test_registered(self):
        self.assertIn("film.wordsect", wordsect.HANDLERS)
        self.assertIn("film.wordsect", wordsect.INFO)

    def test_factory_binding(self):
        self.assertEqual(wordsect.wordsect_check.__name__,
                         "wordsect_check")
        self.assertEqual(wordsect.wordsect_check.__module__,
                         "white_rose.wordsect")
        self.assertIn("wordsect_plan",
                      wordsect.wordsect_check.__doc__)

    def test_demo_file_hash(self):
        with open("examples/wordsect_demo.json",
                  encoding="utf-8") as fh:
            demo = json.load(fh)
        self.assertEqual(demo["capabilities"], 367)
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
            report_sha(demo["wordsect_success"]), GOOD_SHA)
        self.assertEqual(
            report_sha(demo["wordsect_warnings"]), WARN_SHA)
        self.assertEqual(
            report_sha(demo["wordsect_failure"]), BAD_SHA)


if __name__ == "__main__":
    unittest.main()
